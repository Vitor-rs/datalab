"""Mapeia os datasets e tabelas de um projeto publico do BigQuery.

Feito para a Base dos Dados (`basedosdados`), que publica centenas de datasets como
tabelas publicas. Nao ha scraping nem API a parte: o proprio BigQuery se descreve, e o
ADC que voce ja tem basta.

    uv run datalab catalogo

Gera dois arquivos a partir da MESMA varredura:

    catalogo/basedosdados.csv   uma linha por tabela -- e o dado, versionado no git
    catalogo/basedosdados.md    o mesmo, agrupado para leitura

O CSV vai para o git de proposito. Quando a Base dos Dados renomeia um dataset ou uma
tabela -- ainda que por uma letra -- o `git diff` mostra exatamente o que mudou, que e
justamente o que nao da para perceber olhando o site.

Custo: zero. `list_datasets` e `list_tables` sao chamadas de metadados, o dry run que
testa acesso nao executa nada, e `__TABLES__` e metadado tambem.

Nem todo dataset e consultavel com uma credencial comum: alguns respondem Forbidden.
A coluna `consultavel` registra isso, medido por dry run em vez de suposto.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from datalab.gcp import cliente_bigquery

PROJETO_PADRAO = "basedosdados"
SAIDA_PADRAO = Path("catalogo")
PARALELISMO = 8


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


def _listar_datasets(cli: Any, projeto: str) -> list[str]:
    return sorted(d.dataset_id for d in cli.list_datasets(project=projeto))


def _consultavel(cli: Any, projeto: str, dataset: str, tabela: str) -> bool:
    """Dry run: descobre se da para ler, sem executar nem cobrar."""
    from google.cloud import bigquery

    cfg = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
    try:
        cli.query(f"SELECT * FROM `{projeto}.{dataset}.{tabela}` LIMIT 1", job_config=cfg)
    except Exception:
        return False
    return True


def _tamanhos(cli: Any, projeto: str, dataset: str) -> dict[str, tuple[int, int]]:
    """Linhas e bytes por tabela, via __TABLES__. Vazio se o dataset nao permitir."""
    try:
        linhas = cli.query(
            f"SELECT table_id, row_count, size_bytes FROM `{projeto}.{dataset}.__TABLES__`"
        ).result()
        return {r[0]: (r[1], r[2]) for r in linhas}
    except Exception:
        return {}


def _colunas(cli: Any, projeto: str, dataset: str) -> dict[str, int]:
    """Quantas colunas por tabela. Funciona ate em dataset que nega leitura de dados:
    INFORMATION_SCHEMA descreve o esquema mesmo sem permissao de consultar o conteudo."""
    try:
        linhas = cli.query(
            f"SELECT table_name, COUNT(*) FROM `{projeto}.{dataset}.INFORMATION_SCHEMA.COLUMNS` "
            "GROUP BY 1"
        ).result()
        return {r[0]: r[1] for r in linhas}
    except Exception:
        return {}


def _mapear_dataset(cli: Any, projeto: str, dataset: str) -> Dataset:
    ds = Dataset(nome=dataset)
    try:
        itens = list(cli.list_tables(f"{projeto}.{dataset}"))
    except Exception:
        return ds
    if not itens:
        return ds

    # Uma sonda por dataset basta: o acesso e concedido no nivel do dataset.
    ds.consultavel = _consultavel(cli, projeto, dataset, itens[0].table_id)
    tamanhos = _tamanhos(cli, projeto, dataset) if ds.consultavel else {}
    colunas = _colunas(cli, projeto, dataset)

    for item in itens:
        linhas, bytes_ = tamanhos.get(item.table_id, (None, None))
        ds.tabelas.append(
            Tabela(
                dataset=dataset,
                tabela=item.table_id,
                tipo=(item.table_type or "").lower(),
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
) -> list[Dataset]:
    """Varre o projeto inteiro. Devolve os datasets, cada um com suas tabelas."""
    cli = cliente_bigquery()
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


def escrever_csv(datasets: list[Dataset], caminho: Path) -> int:
    """Uma linha por tabela. E o formato do dado: o git faz diff, o DuckDB consulta."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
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
    with caminho.open("w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(linhas)
    return len(linhas)


def _tema(dataset: str) -> str:
    """Agrupa por prefixo: br_inep_censo_escolar -> br_inep."""
    partes = dataset.split("_")
    return "_".join(partes[:2]) if len(partes) > 2 else dataset


def escrever_markdown(datasets: list[Dataset], caminho: Path, projeto: str) -> None:
    """A mesma varredura, agrupada para leitura humana."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    com_tabelas = [ds for ds in datasets if ds.tabelas]
    total_tab = sum(len(ds.tabelas) for ds in com_tabelas)
    abertos = [ds for ds in com_tabelas if ds.consultavel]

    linhas = [
        f"# Catálogo `{projeto}`",
        "",
        "Gerado por `uv run datalab catalogo` — não edite à mão.",
        "",
        f"- **{len(com_tabelas)}** datasets, **{total_tab}** tabelas",
        f"- **{len(abertos)}** datasets consultáveis com credencial comum; "
        f"{len(com_tabelas) - len(abertos)} negam leitura",
        "",
        "O dado está em `basedosdados.csv`, ao lado deste arquivo — é ele que o git "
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
                n = f"{t.linhas:,}".replace(",", ".") if t.linhas is not None else "—"
                tam = f"{t.bytes_ / 1024**2:,.1f} MB" if t.bytes_ else "—"
                col = t.colunas if t.colunas is not None else "—"
                linhas.append(f"| `{t.tabela}` | {col} | {n} | {tam} |")
            linhas.append("")
    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")
