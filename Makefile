# Atalhos do laboratorio. Rode `make` para ver a lista.
.DEFAULT_GOAL := help
.PHONY: help setup seed sql shell tables test lint fmt check bq nb clean

help:  ## mostra esta ajuda
	@grep -E '^[a-z-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-8s\033[0m %s\n", $$1, $$2}'

setup:  ## instala o ambiente com uv (.venv)
	uv sync

seed:  ## gera os dados sinteticos e carrega no DuckDB
	uv run datalab seed

sql:  ## roda um arquivo .sql  -- uso: make sql FILE=sql/01_fundamentos.sql
	@test -n "$(FILE)" || (echo "uso: make sql FILE=sql/01_fundamentos.sql" && exit 1)
	uv run datalab run $(FILE)

shell:  ## abre um prompt SQL interativo no DuckDB
	uv run datalab shell

tables:  ## lista as tabelas do banco
	uv run datalab tables

test:  ## roda os testes (inclui rodar todas as licoes de SQL)
	uv run pytest -q

lint:  ## checa estilo e imports
	uv run ruff check .

fmt:  ## formata o codigo
	uv run ruff format .
	uv run ruff check --fix .

check: lint test  ## lint + testes, o que a CI roda

bq:  ## instala as dependencias do BigQuery
	uv sync --group bq
	@echo "Agora rode: gcloud auth application-default login"

nb:  ## abre o JupyterLab
	uv run --group nb jupyter lab --no-browser --port 8888

clean:  ## apaga banco, dados gerados e caches
	rm -rf data/*.duckdb data/*.duckdb.wal data/raw/*.csv
	rm -rf .pytest_cache .ruff_cache
	find . -type d -name __pycache__ -not -path "./.venv/*" -exec rm -rf {} +
