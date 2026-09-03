"""Caminhos do projeto, resolvidos a partir da raiz do repositorio."""

import os
from pathlib import Path

# src/datalab/paths.py -> src/datalab -> src -> raiz do repo
ROOT = Path(os.environ.get("DATALAB_HOME", Path(__file__).resolve().parents[2]))

DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
SQL_DIR = ROOT / "sql"
DB_PATH = Path(os.environ.get("DATALAB_DB", DATA_DIR / "datalab.duckdb"))
