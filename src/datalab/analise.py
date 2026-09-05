"""Consultas ao BigQuery prontas para estudo.

O caminho curto, sem boilerplate:

    from datalab.analise import q, custo

    custo("SELECT * FROM `bigquery-public-data.usa_names.usa_1910_2013`")  # bytes, nao roda
    q("SELECT name, SUM(number) AS total FROM ... GROUP BY name")          # polars.DataFrame

O BigQuery cobra pelos bytes LIDOS, nao pelas linhas devolvidas -- `LIMIT` nao reduz a
conta. Quem reduz e filtrar a coluna de particao e evitar `SELECT *`. Por isso `custo()`
existe e e gratuito: ele usa dry run, que estima sem executar.

O teto de bytes e opcional (`teto_gb`), nao um bloqueio ligado por padrao: atrapalhar
exploracao seria pior que a conta que ele evita. Use quando for mexer em tabela grande.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from datalab.config import Settings
from datalab.gcp import cliente_bigquery

DUCKDB_PADRAO = Path("data/datalab.duckdb")
GIB = 1024**3


def custo(sql: str, s: Settings | None = None) -> int:
    """Bytes que a query leria. Dry run: nao executa e nao cobra nada."""
    from google.cloud import bigquery

    cli = cliente_bigquery(s)
    cfg = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
    return cli.query(sql, job_config=cfg).total_bytes_processed


def _resultado(sql: str, s: Settings | None, teto_gb: float | None) -> Any:
    if teto_gb is not None:
        lidos = custo(sql, s)
        if lidos > teto_gb * GIB:
            raise ValueError(
                f"a query leria {lidos / GIB:.2f} GiB, acima do teto de {teto_gb} GiB. "
                "filtre a coluna de particao, evite SELECT *, ou suba o teto."
            )
    return cliente_bigquery(s).query(sql).result()


def q(sql: str, s: Settings | None = None, teto_gb: float | None = None) -> Any:
    """Roda a query e devolve um polars.DataFrame."""
    import polars as pl

    return pl.from_arrow(_resultado(sql, s, teto_gb).to_arrow())


def q_arquivo(caminho: Path | str, s: Settings | None = None, teto_gb: float | None = None) -> Any:
    """Roda um .sql versionado e devolve polars.

    Consulta que valeu a pena merece virar arquivo em sql/, com nome e historico no
    git, em vez de morrer numa celula de notebook. O caminho e relativo ao diretorio
    atual -- dentro do VS Code isso e a raiz do repo, graças a jupyter.notebookFileRoot
    em .vscode/settings.json.
    """
    return q(Path(caminho).read_text(encoding="utf-8"), s, teto_gb)


def para_pandas(sql: str, s: Settings | None = None, teto_gb: float | None = None) -> Any:
    """Mesmo que `q`, mas devolvendo pandas -- util com bibliotecas que so falam pandas."""
    return _resultado(sql, s, teto_gb).to_dataframe()


def para_duckdb(
    sql: str,
    tabela: str,
    caminho: Path | str = DUCKDB_PADRAO,
    s: Settings | None = None,
    teto_gb: float | None = None,
) -> int:
    """Traz o resultado da nuvem para uma tabela local no DuckDB. Devolve as linhas.

    Serve para parar de pagar leitura repetida: puxe uma vez, itere localmente a vontade.
    O arquivo fica em data/, que nao vai para o git.
    """
    import duckdb

    if not tabela.replace("_", "").isalnum():
        raise ValueError(f"nome de tabela invalido: {tabela!r}")

    arrow = _resultado(sql, s, teto_gb).to_arrow()
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(caminho))
    try:
        con.register("_bq", arrow)
        con.execute(f"CREATE OR REPLACE TABLE {tabela} AS SELECT * FROM _bq")
        con.unregister("_bq")
    finally:
        con.close()
    return arrow.num_rows
