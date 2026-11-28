---
tags:
  - arquitetura
  - ambiente
  - referencia
---

# Ambiente e arquitetura

Resumo técnico do `datalab` voltado para estudo e análise de dados em computadores Windows 11 com **8 GB de RAM**.

## Princípio de processamento

Em máquinas de 8 GB de RAM, o trabalho pesado acontece na nuvem e a iteração acontece localmente:

1. **Estime antes de rodar:** `custo()` e `datalab sql --custo` fazem *dry run* gratuito no BigQuery.
2. **Agregue no BigQuery:** traga apenas o recorte ou o agregado final com `q()` e `q_arquivo()`.
3. **Materialize no DuckDB local:** `para_duckdb()` faz streaming em lotes Arrow com `memory_limit='2GB'` por padrão, permitindo iterar sem custo adicional e com *spill* em disco.
4. **Células SQL do marimo apenas no DuckDB local:** consultas ao BigQuery passam sempre por Python (`q()`, `q_arquivo()`, `custo()`), mantendo os tetos de custo ativos.

## Stack principal

| Camada | Ferramentas |
|---|---|
| Nuvem e consultas | `google-cloud-bigquery[bqstorage]`, `google-auth`, `google-api-core` |
| Dados locais | `duckdb`, `polars`, `pyarrow`, `rapidfuzz`, `tzdata` (Windows) |
| Notebooks | `marimo[sql]` (arquivos `.py` limpos no `git diff`, modo `lazy` por padrão) |
| Qualidade | `ruff`, `sqruff`, `prek`, `pytest` |
| Publicação estática (grupo `docs`) | `mkdocs` 1.6, `mkdocs-material` (`9.8.x`), `mkdocs-marimo`, `mkdocstrings[python]`, `git-revision-date-localized`, `glightbox`, `llmstxt` |
| ML tabular (grupo `ml`) | `scikit-learn`, `lightgbm` (zero-`pandas`, Narwhals + Polars/Arrow nativo) |
| Ferramentas isoladas (`uv tool`) | `modal`, `scrapling` (fora do `.venv`) |

## Comandos da CLI

```powershell
uv run datalab config                              # mostra projeto e teto de bytes
uv run datalab check                               # valida ADC e testa SELECT 1
uv run datalab sql --custo -f sql/ideb_por_uf.sql  # estima leitura sem cobrar
uv run datalab sql -f sql/ideb_por_uf.sql          # executa consulta versionada
uv run datalab catalogo                            # atualiza catalogo/basedosdados e favoritos
```

## Proteções configuradas

- **Teto padrão no servidor:** `BIGQUERY_MAXIMO_BYTES` em **100 GiB** (`Settings.bigquery_maximo_bytes`).
- **Teto por consulta:** parâmetro `teto_gb` / `--teto-gb` com validação prévia via dry run.
- **Travas do marimo no `pyproject.toml`:** `on_cell_change = "lazy"`, `auto_instantiate = false` e `default_sql_output = "native"`.
- **Qualidade contínua:** `ruff`, `sqruff`, `prek` e `pytest` executam no `git commit` e no GitHub Actions (`.github/workflows/ci.yml`).
