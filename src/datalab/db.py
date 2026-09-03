"""Conexao com o DuckDB e atalhos para rodar SQL.

Uso tipico dentro de um script ou notebook:

    from datalab.db import q
    q("SELECT COUNT(*) AS pedidos FROM pedidos")
"""

from pathlib import Path

import duckdb
import pandas as pd

from datalab.paths import DB_PATH


def connect(
    db_path: Path | str | None = None, read_only: bool = False
) -> duckdb.DuckDBPyConnection:
    """Abre (e cria, se preciso) o banco DuckDB do laboratorio."""
    path = Path(db_path) if db_path else DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(path), read_only=read_only)


def q(sql: str, db_path: Path | str | None = None) -> pd.DataFrame:
    """Roda uma query e devolve o resultado como DataFrame."""
    with connect(db_path) as con:
        return con.sql(sql).df()


def run_file(path: Path | str, db_path: Path | str | None = None) -> list[pd.DataFrame]:
    """Executa um arquivo .sql e devolve o resultado de cada comando que retorna linhas.

    Os comandos sao separados por ';'. Comandos sem retorno (CREATE, INSERT...)
    entram na lista como um DataFrame vazio.
    """
    sql_text = Path(path).read_text(encoding="utf-8")
    statements = [s.strip() for s in sql_text.split(";") if s.strip()]

    results: list[pd.DataFrame] = []
    with connect(db_path) as con:
        for stmt in statements:
            rel = con.sql(stmt)
            results.append(rel.df() if rel is not None else pd.DataFrame())
    return results


def tables(db_path: Path | str | None = None) -> pd.DataFrame:
    """Lista as tabelas disponiveis no banco."""
    return q("SELECT table_name, estimated_size AS linhas FROM duckdb_tables() ORDER BY 1", db_path)
