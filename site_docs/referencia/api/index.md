# API Python (`datalab`)

Documentação de referência gerada estaticamente pelo `mkdocstrings[python]` (AST via `griffelib`, sem importar nem conectar ao BigQuery durante o build) diretamente a partir do pacote `src/datalab` (`v0.1.0`).

## Arquitetura interna dos módulos

```mermaid
flowchart LR
    CLI[datalab.cli] --> ANALISE[datalab.analise]
    CLI --> CATALOGO[datalab.catalogo]
    CLI --> CONFIG[datalab.config]
    CLI --> GCP[datalab.gcp]
    ANALISE --> CONFIG
    ANALISE --> GCP
    CATALOGO --> CONFIG
    CATALOGO --> GCP
    GCP --> CONFIG
    HOOKS[datalab.mkdocs_hooks] --> CONFIG
```

## Módulos do pacote

<div class="grid cards" markdown>

-   :material-chart-areaspline:{ .lg .middle } **`datalab.analise`**

    ---

    Camada principal de consulta (`custo()`, `q()`, `q_arquivo()`), DuckDB local (`conectar_duckdb()`) e streaming Arrow transacional (`para_duckdb()`).

    [:octicons-arrow-right-24: Abrir referência](analise.md)

-   :material-table-large:{ .lg .middle } **`datalab.catalogo`**

    ---

    Varredor paralelo do BigQuery (`mapear`), fallback `__TABLES__` / `get_table`, escrita atômica e geração de `catalogo/*.csv` e `*.md`.

    [:octicons-arrow-right-24: Abrir referência](catalogo.md)

-   :material-console:{ .lg .middle } **`datalab.cli`**

    ---

    Interface de linha de comando `datalab` (`config`, `check`, `sql`, `catalogo`) com proteção UTF-8 para terminais Windows.

    [:octicons-arrow-right-24: Abrir referência](cli.md)

-   :material-cog-outline:{ .lg .middle } **`datalab.config`**

    ---

    `Settings` via `pydantic-settings`, resolução da raiz independente de `cwd` e teto padrão de `100 GiB` no servidor.

    [:octicons-arrow-right-24: Abrir referência](config.md)

-   :material-google-cloud:{ .lg .middle } **`datalab.gcp`**

    ---

    Leitura rápida do ADC em disco (`credencial()`) e construção do cliente BigQuery (`cliente_bigquery(location=None)`).

    [:octicons-arrow-right-24: Abrir referência](gcp.md)

-   :material-shield-lock-outline:{ .lg .middle } **`datalab.mkdocs_hooks`**

    ---

    Travas fail-closed de segurança para `docs_dir` e `pymdownx.snippets`, allowlist de embeds e correções/otimização para `mkdocs-marimo`.

    [:octicons-arrow-right-24: Abrir referência](mkdocs-hooks.md)

</div>
