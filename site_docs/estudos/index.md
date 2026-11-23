---
tags:
  - estudos
  - marimo
---

# Estudos

Esta seção reúne análises, experimentos e demonstrações interativas criadas com **marimo** dentro do `datalab`.

## Dois tipos de notebook no repositório

| Pasta / origem | Onde executa | Como publicar no site |
|---|---|---|
| `notebooks/publicos/*.py` e blocos `{marimo}` | Navegador (**WebAssembly / Pyodide**), sem credenciais | Embutido direto via `mkdocs-marimo` (`{marimo}`, `/// marimo-embed`, `/// marimo-embed-file`) |
| `notebooks/*.py` com BigQuery (`00_comeco.py`, `primeira_infancia.py`) | Localmente no seu PC (usa **ADC** do GCP) | Snapshot estático (`marimo export html`), artigo Markdown (`marimo export md`) ou recorte pequeno agregado + notebook público |

!!! warning "Por que notebooks com BigQuery não rodam no GitHub Actions nem no navegador"
    Os notebooks `notebooks/00_comeco.py` e `notebooks/primeira_infancia.py` dependem de credenciais locais do Google Cloud (ADC) e consultam o BigQuery sob demanda. O build do GitHub Pages e o navegador do visitante não possuem essas credenciais — e não devem disparar consultas pagas automaticamente.

## Estudos disponíveis

- **[Simulador de custo no BigQuery](simulador-custo-bigquery.md)** — blocos reativos **marimo islands** embutidos diretamente na prosa Markdown.
- **[Playground marimo embarcado](playground-marimo.md)** — notebook `.py` autocontido (`notebooks/publicos/simulador_custo_bq.py`) e snippet interativo embutidos com `pymdownx.blocks`.
