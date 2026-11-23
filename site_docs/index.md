# datalab

Laboratório pessoal para estudar, documentar e publicar **engenharia, análise e ciência de dados** usando **BigQuery**, **DuckDB**, **Polars** e **marimo**.

## Arquitetura do fluxo de estudo e publicação

```mermaid
flowchart LR
    BQ[BigQuery / Base dos Dados] -->|custo + q / para_duckdb| LOCAL[DuckDB + Polars locais]
    LOCAL --> NB[Notebooks marimo .py]
    NB -->|Snapshot HTML ou recorte agregado| SITE[site_docs/ + MkDocs Material]
    MD[Apontamentos Markdown + SQL] --> SITE
    SITE -->|GitHub Actions| PAGES[GitHub Pages]
```

## O que você encontra aqui

<div class="grid cards" markdown>

-   :material-chart-box-outline:{ .lg .middle } **Estudos interativos**

    ---

    Análises e simuladores construídos com **marimo** rodando direto no navegador via WebAssembly, sem depender de backend nem de credenciais GCP.

    [:octicons-arrow-right-24: Abrir estudos](estudos/index.md)

-   :material-notebook-edit-outline:{ .lg .middle } **Apontamentos técnicos**

    ---

    Anotações sobre consultas SQL versionadas no BigQuery, controle de custos e o guia prático para publicar novos estudos e notebooks.

    [:octicons-arrow-right-24: Abrir apontamentos](apontamentos/index.md)

-   :material-database-search-outline:{ .lg .middle } **Catálogo de favoritos**

    ---

    Recorte atualizado dos datasets da [Base dos Dados](https://basedosdados.org) gerado automaticamente por `uv run datalab catalogo`.

    [:octicons-arrow-right-24: Consultar favoritos](referencia/favoritos.md)

-   :material-laptop:{ .lg .middle } **Ambiente e arquitetura**

    ---

    Resumo da stack pensada para máquinas Windows 11 com **8 GB de RAM**: agregação na nuvem, iteração out-of-core local e qualidade automatizada.

    [:octicons-arrow-right-24: Ver referência](referencia/ambiente.md)

</div>

## Comandos rápidos

```powershell
# Servir este site localmente com recarga automática
uv run --group docs mkdocs serve

# Validar o build completo em modo estrito (mesmo portão do GitHub Actions)
uv run --group docs mkdocs build --strict
```
