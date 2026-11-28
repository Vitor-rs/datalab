---
hide:
  - navigation
---

# datalab

Laboratório pessoal para estudar, documentar e publicar **engenharia, análise e ciência de dados** usando **BigQuery**, **DuckDB**, **Polars**, **marimo** e **scikit-learn / LightGBM**.

## Arquitetura do fluxo de estudo e publicação

```mermaid
flowchart LR
    BQ[BigQuery / Base dos Dados] -->|custo + q / para_duckdb| LOCAL[DuckDB + Polars locais]
    LOCAL --> NB[Notebooks marimo .py]
    NB -->|Snapshot HTML ou recorte agregado| SITE[site_docs/ + MkDocs Material]
    MD[Apontamentos Markdown + SQL] --> SITE
    SRC[src/datalab docstrings] -->|mkdocstrings AST| SITE
    SITE -->|GitHub Actions| PAGES[GitHub Pages]
```

## O que você encontra aqui

<div class="grid cards" markdown>

-   :material-chart-box-outline:{ .lg .middle } **Estudos interativos**

    ---

    Análises, equações KaTeX e simuladores construídos com **marimo** rodando direto no navegador via WebAssembly, sem depender de backend nem de credenciais GCP.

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

    Resumo da stack pensada para máquinas Windows 11 com **8 GB de RAM**: agregação na nuvem, iteração *out-of-core* local e qualidade automatizada.

    [:octicons-arrow-right-24: Ver referência](referencia/ambiente.md)

-   :fontawesome-brands-python:{ .lg .middle } **API Python (`datalab`)**

    ---

    Documentação automática dos 6 módulos de `src/datalab/` gerada a partir das docstrings do código via `mkdocstrings[python]`.

    [:octicons-arrow-right-24: Explorar API](referencia/api/index.md)

-   :material-radar:{ .lg .middle } **Radar de ferramentas & Tags**

    ---

    Auditoria de 144 ferramentas frente às restrições do laboratório e índice completo por assunto para navegar por stack.

    [:octicons-arrow-right-24: Ver radar](referencia/radar-ferramentas.md) · [:material-tag-outline: Índice de tags](tags.md)

</div>

## Comandos rápidos e índice para agentes

```powershell
# Servir este site localmente com recarga automática
uv run --group docs mkdocs serve

# Validar o build completo em modo estrito (mesmo portão do GitHub Actions)
uv run --group docs mkdocs build --strict
```

Os arquivos `/llms.txt` e `/llms-full.txt` também são gerados automaticamente no build para consumo direto por agentes e ferramentas de IA.
