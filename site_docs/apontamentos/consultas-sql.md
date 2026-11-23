---
tags:
  - sql
  - bigquery
  - apontamentos
---

# Consultas SQL versionadas

As consultas abaixo são incluídas diretamente dos arquivos em `sql/` via `pymdownx.snippets` (sem cópia manual). Qualquer alteração validada pelo `sqruff` no repositório aparece automaticamente no site.

## IDEB médio por UF e rede (`sql/ideb_por_uf.sql`)

Consulta sobre `basedosdados.br_inep_ideb.municipio` (INEP) nos anos finais do ensino fundamental. A tabela não é particionada, então **selecionar apenas as colunas necessárias** é o que reduz os bytes cobrados.

```sql title="sql/ideb_por_uf.sql"
--8<-- "ideb_por_uf.sql"
```

Como testar o custo antes de rodar:

```powershell
uv run datalab sql --custo -f sql/ideb_por_uf.sql
uv run datalab sql -f sql/ideb_por_uf.sql
```

## Experimento de poda de colunas (`sql/custo_colunas.sql`)

Demonstração prática na tabela de escolas do Censo Escolar (`455 colunas`): `LIMIT` reduz apenas o volume retornado para o terminal, **não** os bytes lidos pelo BigQuery.

```sql title="sql/custo_colunas.sql"
--8<-- "custo_colunas.sql"
```

Como comparar no terminal:

```powershell
uv run datalab sql --custo -f sql/custo_colunas.sql
```
