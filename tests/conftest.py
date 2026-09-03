"""Fixtures compartilhadas pelos testes."""

import pytest

from datalab.seed import main as seed


@pytest.fixture(scope="session")
def banco(tmp_path_factory):
    """Um DuckDB populado uma unica vez, isolado do banco de trabalho."""
    db = tmp_path_factory.mktemp("db") / "teste.duckdb"
    seed(db_path=db)
    return db
