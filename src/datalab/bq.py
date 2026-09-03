"""Ponte opcional com o BigQuery.

Instale o grupo antes de usar:

    uv sync --group bq
    gcloud auth application-default login

Depois:

    from datalab.bq import bq
    bq("SELECT name, SUM(number) AS total "
       "FROM `bigquery-public-data.usa_names.usa_1910_2013` "
       "GROUP BY name ORDER BY total DESC LIMIT 10")
"""

import os

import pandas as pd

PROJETO_PADRAO = os.environ.get("GOOGLE_CLOUD_PROJECT", "datalab-io")

_ERRO_IMPORT = (
    "google-cloud-bigquery nao esta instalado.\n"
    "Rode: uv sync --group bq   (e depois: gcloud auth application-default login)"
)


def client(project: str | None = None):
    """Devolve um cliente BigQuery autenticado com as credenciais do gcloud."""
    try:
        from google.cloud import bigquery
    except ImportError as exc:  # pragma: no cover - depende do grupo opcional
        raise ImportError(_ERRO_IMPORT) from exc
    return bigquery.Client(project=project or PROJETO_PADRAO)


def bq(sql: str, project: str | None = None, dry_run: bool = False) -> pd.DataFrame:
    """Roda uma query no BigQuery e devolve um DataFrame.

    Com dry_run=True nada e cobrado: o retorno e so a estimativa de bytes lidos,
    util para conferir o custo antes de rodar de verdade.
    """
    from google.cloud import bigquery

    cli = client(project)
    if dry_run:
        config = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
        job = cli.query(sql, job_config=config)
        gib = job.total_bytes_processed / 1024**3
        return pd.DataFrame([{"bytes_estimados": job.total_bytes_processed, "gib": round(gib, 4)}])
    return cli.query(sql).to_dataframe()


def para_duckdb(sql: str, tabela: str, project: str | None = None) -> int:
    """Traz o resultado de uma query do BigQuery para uma tabela local no DuckDB."""
    from datalab.db import connect

    df = bq(sql, project)
    with connect() as con:
        con.register("_tmp_bq", df)
        con.execute(f"CREATE OR REPLACE TABLE {tabela} AS SELECT * FROM _tmp_bq")
        con.unregister("_tmp_bq")
    return len(df)
