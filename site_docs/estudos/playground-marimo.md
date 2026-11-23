---
tags:
  - marimo
  - estudos
  - playground
---

# Playground marimo embarcado

Além das ilhas inline (`{marimo}`), o plugin `mkdocs-marimo` permite embutir notebooks completos em um `<iframe>` interativo do [marimo playground](https://marimo.app/) sem precisar executar o arquivo durante o `mkdocs build`.

## 1. Embutindo um arquivo `.py` versionado (`marimo-embed-file`)

O bloco abaixo carrega diretamente [`notebooks/publicos/simulador_custo_bq.py`](https://github.com/Vitor-rs/datalab/blob/main/notebooks/publicos/simulador_custo_bq.py), um notebook autocontido que também pode ser aberto localmente com `uv run marimo edit notebooks/publicos/simulador_custo_bq.py`:

/// marimo-embed-file
    filepath: notebooks/publicos/simulador_custo_bq.py
    height: 520px
    mode: read
    include_code: false
    show_source: true
///

## 2. Embutindo um trecho rápido inline (`marimo-embed`)

Para pequenos experimentos em Python direto no Markdown (sem criar um `.py` separado):

/// marimo-embed
    height: 280px
    mode: read
    include_code: false
    app_width: medium

```python
@app.cell
def _():
    import marimo as mo

    limite_gib = mo.ui.slider(
        10,
        200,
        value=100,
        step=10,
        label="Teto por query (GiB)",
        show_value=True,
    )
    limite_gib
    return limite_gib, mo


@app.cell
def _(limite_gib, mo):
    bytes_max = limite_gib.value * (1024**3)
    mo.md(
        f"Configuração equivalente no `.env`: `BIGQUERY_MAXIMO_BYTES={bytes_max}` "
        f"(**{limite_gib.value} GiB**)."
    )
    return
```
///

!!! note "Atenção às opções reais do `mkdocs-marimo 0.2.1` + `marimo.app`"
    - `mode` aceita apenas **`read`** ou **`edit`** (não use `run`, que aparece por engano em exemplos antigos do README upstream).
    - `app_width` deve usar um valor aceito pelo `marimo.App`: **`medium`**, **`full`**, **`compact`**, **`normal`** ou **`columns`**. O padrão upstream **`wide`** do `mkdocs-marimo 0.2.1` quebra o `marimo.app` (`Invalid enum value 'wide'`); o hook local corrige o padrão para `medium` e mapeia `wide` legado para `medium`.
    - Em blocos `marimo-embed`, retorne `mo` da célula que importa `marimo as mo` (evitando erro de definição múltipla entre células no marimo).
    - O hook `src/datalab/mkdocs_hooks.py` corrige a leitura UTF-8 no Windows (`cp1252`), escapa `%` literal para o endpoint `/e` do `marimo.app`, aceita `show_source: true`/`false` como booleano YAML com syntax highlighting Python, desembrulha `<p><marimo-island>` para HTML5 válido e bloqueia caminhos em pastas sensíveis (`docs/`, `.env`, `.secrets/`).
