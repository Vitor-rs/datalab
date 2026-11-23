"""Mapeia os datasets e tabelas de um projeto publico do BigQuery.

Feito para a Base dos Dados (`basedosdados`), que publica centenas de datasets como
tabelas publicas. Nao ha scraping nem API a parte: o proprio BigQuery se descreve, e o
ADC que voce ja tem basta.

    uv run datalab catalogo

Gera os arquivos a partir da MESMA varredura:

    catalogo/basedosdados.csv   uma linha por tabela -- e o dado, versionado no git
    catalogo/basedosdados.md    o mesmo, agrupado para leitura
    catalogo/favoritos.md       cruzamento com catalogo/favoritos.csv (se existir)

O CSV vai para o git de proposito. Quando a Base dos Dados renomeia um dataset ou uma
tabela -- ainda que por uma letra -- o `git diff` mostra exatamente o que mudou, que e
justamente o que nao da para perceber olhando o site.

Custo: `list_datasets`, `list_tables`, `get_table`, `__TABLES__` e dry run sao gratuitos.
Ja `INFORMATION_SCHEMA.COLUMNS` tem cobranca minima de 10 MiB por consulta (coberta pela
franquia gratuita mensal de 1 TiB).

Nem todo dataset e consultavel com uma credencial comum: alguns respondem Forbidden.
A coluna `consultavel` registra isso, medido por dry run em vez de suposto.

Falha que NAO e falta de acesso (401, 503, quota, timeout) nao pode virar
"nao consultavel" calado: ela e registrada em `Dataset.erro` e o comando se recusa a
sobrescrever o catalogo versionado, para uma queda de rede ou token expirado nao virar
um fato falso no git.
"""

from __future__ import annotations

import csv
import io
import os
import tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from datalab.config import GIB, Settings
from datalab.gcp import cliente_bigquery

PROJETO_PADRAO = "basedosdados"
SAIDA_PADRAO = Path("catalogo")
PARALELISMO = 8
_MIB = 1024**2


@dataclass
class Tabela:
    dataset: str
    tabela: str
    tipo: str
    consultavel: bool
    colunas: int | None = None
    linhas: int | None = None
    bytes_: int | None = None

    def como_linha(self) -> dict[str, Any]:
        return {
            "dataset": self.dataset,
            "tabela": self.tabela,
            "tipo": self.tipo,
            "consultavel": "sim" if self.consultavel else "nao",
            "colunas": self.colunas if self.colunas is not None else "",
            "linhas": self.linhas if self.linhas is not None else "",
            "bytes": self.bytes_ if self.bytes_ is not None else "",
            "referencia": f"{self.dataset}.{self.tabela}",
        }


@dataclass
class Dataset:
    nome: str
    tabelas: list[Tabela] = field(default_factory=list)
    consultavel: bool = False
    # Falha que NAO e falta de acesso (401, transiente, quota, erro inesperado).
    # Quando preenchida, o cmd_catalogo aborta antes de regravar os arquivos.
    erro: str | None = None


def _e_falta_de_acesso(exc: BaseException) -> bool:
    """403 previstos em acervo publico: e o fato medido, nao defeito do scan.

    401 Unauthorized NAO entra aqui: token expirado ou revogado deve abortar a
    varredura em vez de gravar datasets inteiros como 'sem acesso'.
    """
    from google.api_core import exceptions as gexc

    return isinstance(exc, gexc.Forbidden | gexc.PermissionDenied)


def _listar_datasets(cli: Any, projeto: str) -> list[str]:
    return sorted(d.dataset_id for d in cli.list_datasets(project=projeto))


def _consultavel(cli: Any, projeto: str, dataset: str, tabela: str) -> bool:
    """Dry run: descobre se da para ler, sem executar nem cobrar.

    Falta de acesso responde False (e o dado que o catalogo registra). Qualquer outro
    erro sobe: transformar um 503 em "nao consultavel" seria gravar suposicao no git.
    """
    from google.cloud import bigquery

    cfg = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
    try:
        cli.query(f"SELECT 1 FROM `{projeto}.{dataset}.{tabela}` LIMIT 0", job_config=cfg)
    except Exception as exc:
        if _e_falta_de_acesso(exc):
            return False
        raise
    return True


def _tamanhos(cli: Any, projeto: str, dataset: str, itens: list[Any]) -> dict[str, tuple[int, int]]:
    """Linhas e bytes por tabela, via __TABLES__. Vazio se o dataset nao permitir.

    Em alguns datasets consultaveis o `__TABLES__` responde 403 mesmo com o dado
    legivel (o ACL publico deles nao cobre esse caminho de metadado). Nesse caso cai
    para `get_table()` por tabela, que devolve os mesmos num_rows/num_bytes de graca --
    era o que deixava 51 linhas com tamanho em branco no catalogo.
    """
    try:
        linhas = cli.query(
            f"SELECT table_id, row_count, size_bytes FROM `{projeto}.{dataset}.__TABLES__`"
        ).result()
        return {r[0]: (r[1], r[2]) for r in linhas}
    except Exception as exc:
        if not _e_falta_de_acesso(exc):
            raise

    medidas: dict[str, tuple[int, int]] = {}
    for item in itens:
        try:
            t = cli.get_table(f"{projeto}.{dataset}.{item.table_id}")
        except Exception as exc:
            if _e_falta_de_acesso(exc):
                continue
            raise
        if t.num_rows is not None:
            medidas[item.table_id] = (t.num_rows, t.num_bytes or 0)
    return medidas


def _colunas(cli: Any, projeto: str, dataset: str) -> dict[str, int]:
    """Quantas colunas por tabela. Funciona ate em dataset que nega leitura de dados:
    INFORMATION_SCHEMA descreve o esquema mesmo sem permissao de consultar o conteudo."""
    try:
        linhas = cli.query(
            f"SELECT table_name, COUNT(*) FROM `{projeto}.{dataset}.INFORMATION_SCHEMA.COLUMNS` "
            "GROUP BY 1"
        ).result()
        return {r[0]: r[1] for r in linhas}
    except Exception as exc:
        if _e_falta_de_acesso(exc):
            return {}
        raise


def _mapear_dataset(cli: Any, projeto: str, dataset: str) -> Dataset:
    ds = Dataset(nome=dataset)
    try:
        itens = list(cli.list_tables(f"{projeto}.{dataset}"))
    except Exception as exc:
        if _e_falta_de_acesso(exc):
            return ds
        ds.erro = f"list_tables: {type(exc).__name__}: {str(exc)[:120]}"
        return ds
    if not itens:
        return ds

    # Uma sonda por dataset basta: o acesso e concedido no nivel do dataset.
    try:
        consultavel = _consultavel(cli, projeto, dataset, itens[0].table_id)
        tamanhos = _tamanhos(cli, projeto, dataset, itens) if consultavel else {}
        colunas = _colunas(cli, projeto, dataset)
    except Exception as exc:
        ds.erro = f"{type(exc).__name__}: {str(exc)[:120]}"
        return ds
    ds.consultavel = consultavel

    for item in itens:
        tipo = (item.table_type or "").lower()
        linhas, bytes_ = tamanhos.get(item.table_id, (None, None))
        # Views no BigQuery devolvem 0 linhas / 0 bytes como marcador sem tamanho proprio.
        if tipo == "view" and linhas == 0 and bytes_ == 0:
            linhas, bytes_ = None, None
        ds.tabelas.append(
            Tabela(
                dataset=dataset,
                tabela=item.table_id,
                tipo=tipo,
                consultavel=ds.consultavel,
                colunas=colunas.get(item.table_id),
                linhas=linhas,
                bytes_=bytes_,
            )
        )
    return ds


def mapear(
    projeto: str = PROJETO_PADRAO,
    paralelismo: int = PARALELISMO,
    progresso: Any = None,
    s: Settings | None = None,
) -> list[Dataset]:
    """Varre o projeto inteiro. Devolve os datasets, cada um com suas tabelas."""
    cli = cliente_bigquery(s)
    nomes = _listar_datasets(cli, projeto)
    if progresso:
        progresso(f"{len(nomes)} datasets em `{projeto}`")

    resultado: list[Dataset] = []
    with ThreadPoolExecutor(max_workers=paralelismo) as pool:
        for i, ds in enumerate(pool.map(lambda n: _mapear_dataset(cli, projeto, n), nomes), 1):
            resultado.append(ds)
            if progresso and i % 25 == 0:
                progresso(f"  {i}/{len(nomes)} datasets")
    return resultado


# ------------------------------------------------------------------------- saidas


def _escrever_atomico(caminho: Path, texto: str) -> None:
    """Grava num temporario da MESMA pasta e troca por `os.replace`.

    O catalogo e versionado: uma falha no meio da escrita nao pode deixar um CSV
    truncado que o git registraria como mudanca real. O replace e atomico no mesmo
    sistema de arquivos.
    """
    caminho.parent.mkdir(parents=True, exist_ok=True)
    descritor, temporario = tempfile.mkstemp(
        dir=caminho.parent, prefix=f".{caminho.name}.", suffix=".tmp"
    )
    try:
        with os.fdopen(descritor, "w", encoding="utf-8", newline="") as arquivo:
            arquivo.write(texto)
        Path(temporario).replace(caminho)
    except BaseException:
        Path(temporario).unlink(missing_ok=True)
        raise


def _ptbr(texto_en: str) -> str:
    return texto_en.replace(",", "_").replace(".", ",").replace("_", ".")


def _formatar_inteiro(valor: int | None) -> str:
    if valor is None:
        return "—"
    return f"{valor:,}".replace(",", ".")


def _formatar_bytes(valor: int | None) -> str:
    if valor is None:
        return "—"
    if valor == 0:
        return "0 B"
    if valor < 0.05 * _MIB:
        return "< 0,1 MiB"
    if valor < GIB:
        return f"{_ptbr(f'{valor / _MIB:,.1f}')} MiB"
    return f"{_ptbr(f'{valor / GIB:,.2f}')} GiB"


def escrever_csv(datasets: list[Dataset], caminho: Path) -> int:
    """Uma linha por tabela. E o formato do dado: o git faz diff, o DuckDB consulta."""
    campos = [
        "dataset",
        "tabela",
        "tipo",
        "consultavel",
        "colunas",
        "linhas",
        "bytes",
        "referencia",
    ]
    linhas = [t.como_linha() for ds in datasets for t in ds.tabelas]
    linhas.sort(key=lambda linha: (linha["dataset"], linha["tabela"]))
    buffer = io.StringIO(newline="")
    escritor = csv.DictWriter(buffer, fieldnames=campos, lineterminator="\n")
    escritor.writeheader()
    escritor.writerows(linhas)
    _escrever_atomico(caminho, buffer.getvalue())
    return len(linhas)


def _tema(dataset: str) -> str:
    """Agrupa por prefixo: br_inep_censo_escolar -> br_inep."""
    partes = dataset.split("_")
    return "_".join(partes[:2]) if len(partes) > 2 else dataset


def escrever_markdown(datasets: list[Dataset], caminho: Path, projeto: str) -> None:
    """A mesma varredura, agrupada para leitura humana."""
    com_tabelas = [ds for ds in datasets if ds.tabelas]
    total_tab = sum(len(ds.tabelas) for ds in com_tabelas)
    abertos = [ds for ds in com_tabelas if ds.consultavel]

    nome_csv = f"{projeto.replace(':', '_')}.csv"
    linhas = [
        f"# Catálogo `{projeto}`",
        "",
        "Gerado por `uv run datalab catalogo` — não edite à mão.",
        "",
        f"- **{len(com_tabelas)}** datasets, **{total_tab}** tabelas",
        f"- **{len(abertos)}** datasets consultáveis com credencial comum; "
        f"{len(com_tabelas) - len(abertos)} negam leitura",
        "",
        f"O dado está em `{nome_csv}`, ao lado deste arquivo — é ele que o git "
        "compara quando um nome muda.",
        "",
    ]

    por_tema: dict[str, list[Dataset]] = defaultdict(list)
    for ds in com_tabelas:
        por_tema[_tema(ds.nome)].append(ds)

    for tema in sorted(por_tema):
        linhas.append(f"## {tema}")
        linhas.append("")
        for ds in sorted(por_tema[tema], key=lambda d: d.nome):
            marca = "" if ds.consultavel else "  🔒 *sem acesso*"
            linhas.append(f"### `{ds.nome}`{marca}")
            linhas.append("")
            linhas.append("| tabela | colunas | linhas | tamanho |")
            linhas.append("|---|---:|---:|---:|")
            for t in sorted(ds.tabelas, key=lambda x: x.tabela):
                col = t.colunas if t.colunas is not None else "—"
                linhas.append(
                    f"| `{t.tabela}` | {col} | {_formatar_inteiro(t.linhas)} | "
                    f"{_formatar_bytes(t.bytes_)} |"
                )
            linhas.append("")
    _escrever_atomico(caminho, "\n".join(linhas))


def _carregar_tabelas_csv(catalogo_csv: Path) -> dict[str, list[Tabela]]:
    por_dataset: dict[str, list[Tabela]] = defaultdict(list)
    with catalogo_csv.open(encoding="utf-8-sig", newline="") as arquivo:
        for row in csv.DictReader(arquivo):
            tipo = (row.get("tipo") or "").lower()
            colunas = int(row["colunas"]) if row.get("colunas") else None
            linhas = int(row["linhas"]) if row.get("linhas") else None
            bytes_ = int(row["bytes"]) if row.get("bytes") else None
            if tipo == "view" and linhas == 0 and bytes_ == 0:
                linhas, bytes_ = None, None
            ds = row["dataset"]
            por_dataset[ds].append(
                Tabela(
                    dataset=ds,
                    tabela=row["tabela"],
                    tipo=tipo,
                    consultavel=row.get("consultavel") == "sim",
                    colunas=colunas,
                    linhas=linhas,
                    bytes_=bytes_,
                )
            )
    for tabs in por_dataset.values():
        tabs.sort(key=lambda t: t.tabela)
    return por_dataset


def _status_acesso(tabs: list[Tabela]) -> str:
    if not tabs:
        return "sem tabelas"
    if all(t.consultavel for t in tabs):
        return "ok"
    if any(t.consultavel for t in tabs):
        return "parcial"
    return "🔒 sem acesso"


def _somar_opcional(valores: list[int | None]) -> int | None:
    presentes = [v for v in valores if v is not None]
    return sum(presentes) if presentes else None


def escrever_favoritos_markdown(
    catalogo_csv: Path,
    favoritos_csv: Path,
    saida_md: Path,
) -> int:
    """Cruza `favoritos.csv` com `basedosdados.csv` e gera `favoritos.md`."""
    por_dataset = _carregar_tabelas_csv(catalogo_csv)
    with favoritos_csv.open(encoding="utf-8-sig", newline="") as arquivo:
        registros = list(csv.DictReader(arquivo))

    favoritos = sorted(
        (r for r in registros if r.get("status") == "favorito"),
        key=lambda r: r["dataset"],
    )
    verificar = sorted(
        (r for r in registros if r.get("status") == "verificar"),
        key=lambda r: r["dataset"],
    )

    linhas = [
        "# Catálogo de favoritos — Base dos Dados",
        "",
        "Gerado a partir de `favoritos.csv` + `basedosdados.csv` via `uv run datalab catalogo`.",
        "",
        "## Resumo",
        "",
        f"- **{len(por_dataset)}** datasets com tabelas em `basedosdados.csv`",
        f"- **{len(favoritos)}** datasets favoritados em `favoritos.csv`",
        f"- **{len(verificar)}** datasets pendentes de verificação (`verificar`)",
        "",
        "## Favoritos",
        "",
        "| dataset | acesso | última consulta | tabelas | linhas | tamanho |",
        "|---|---|---|---:|---:|---:|",
    ]

    for reg in favoritos:
        ds = reg["dataset"]
        tabs = por_dataset.get(ds, [])
        acesso = _status_acesso(tabs)
        ultima = (reg.get("ultima_utilizacao") or "").strip() or "—"
        n_linhas = _somar_opcional([t.linhas for t in tabs])
        n_bytes = _somar_opcional([t.bytes_ for t in tabs])
        linhas.append(
            f"| `{ds}` | {acesso} | {ultima} | {len(tabs)} | "
            f"{_formatar_inteiro(n_linhas)} | {_formatar_bytes(n_bytes)} |"
        )

    linhas.extend(["", "## Tabelas dos favoritos", ""])
    for reg in favoritos:
        ds = reg["dataset"]
        tabs = por_dataset.get(ds, [])
        ultima = (reg.get("ultima_utilizacao") or "").strip()
        marca = "  🔒 *sem acesso*" if tabs and not any(t.consultavel for t in tabs) else ""
        linhas.append(f"### `{ds}`{marca}")
        if ultima:
            linhas.append("")
            linhas.append(f"_Última consulta registrada: {ultima}_")
        linhas.append("")
        if not tabs:
            linhas.append("_Dataset sem tabelas ou views listadas em `basedosdados.csv`._")
            linhas.append("")
            continue
        linhas.append("| tabela | tipo | colunas | linhas | tamanho |")
        linhas.append("|---|---|---:|---:|---:|")
        for t in tabs:
            col = t.colunas if t.colunas is not None else "—"
            linhas.append(
                f"| `{t.tabela}` | {t.tipo or '—'} | {col} | "
                f"{_formatar_inteiro(t.linhas)} | {_formatar_bytes(t.bytes_)} |"
            )
        linhas.append("")

    if verificar:
        linhas.extend(
            [
                "## Pendentes de verificação",
                "",
                "Datasets com status `verificar` em `favoritos.csv` "
                "(estrela obstruída nas capturas originais):",
                "",
                "| dataset | acesso | tabelas | tamanho |",
                "|---|---|---:|---:|",
            ]
        )
        for reg in verificar:
            ds = reg["dataset"]
            tabs = por_dataset.get(ds, [])
            n_bytes = _somar_opcional([t.bytes_ for t in tabs])
            linhas.append(
                f"| `{ds}` | {_status_acesso(tabs)} | {len(tabs)} | {_formatar_bytes(n_bytes)} |"
            )
        linhas.append("")

    linhas.extend(
        [
            "## Consultas úteis",
            "",
            "```sql",
            "-- DuckDB: cruzar favoritos com metadados do catálogo",
            "SELECT f.dataset, f.ultima_utilizacao, COUNT(b.tabela) AS tabelas,",
            "       SUM(TRY_CAST(b.bytes AS BIGINT)) AS bytes",
            "FROM read_csv_auto('catalogo/favoritos.csv') f",
            "LEFT JOIN read_csv_auto('catalogo/basedosdados.csv') b USING (dataset)",
            "WHERE f.status = 'favorito'",
            "GROUP BY 1, 2",
            "ORDER BY bytes DESC NULLS LAST;",
            "```",
            "",
            "```python",
            "import polars as pl",
            "",
            'favs = pl.read_csv("catalogo/favoritos.csv").filter(pl.col("status") == "favorito")',
            'cat = pl.read_csv("catalogo/basedosdados.csv")',
            'favs.join(cat, on="dataset", how="left")',
            "```",
            "",
        ]
    )

    _escrever_atomico(saida_md, "\n".join(linhas))
    return len(favoritos)
