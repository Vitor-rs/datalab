---
tags:
  - bigquery
  - custos
  - marimo
  - estudos
---

# Simulador de custo no BigQuery

Este estudo usa **marimo islands** (` ```python {marimo} `) para demonstrar, de forma interativa no navegador, o impacto da **poda de colunas** e do **filtro de partição** no modelo *on-demand* do BigQuery.

Os números-base foram medidos no `datalab` sobre `basedosdados.br_ms_sim.microdados` (**36,7 milhões de linhas**, **10,148 GiB**, particionada por `ano`):

| Consulta medida | Bytes lidos | Fator de redução |
|---|---:|---:|
| `SELECT *` ou `SELECT * LIMIT 1000` | 10,148 GiB | 1,0x |
| 4 colunas, todos os anos | 1,044 GiB | 9,7x |
| 4 colunas + `WHERE ano = 2023` | 0,042 GiB | **241,6x** |

!!! info "Modelo matemático usado na estimativa"
    Com \(c\) colunas selecionadas de \(C\) totais, \(a\) anos consultados de \(A\) partições e \(n\) consultas no mês, o volume mensal \(V_{\text{mês}}\) e o custo excedente acima da franquia gratuita de \(1\text{ TiB} = 1024\text{ GiB}\) seguem:

    $$
    V_{\text{consulta}} = V_{\text{total}} \cdot \frac{c}{C} \cdot \frac{a}{A}, \qquad
    \text{Custo (USD)} = 6{,}25 \cdot \max\!\left(0,\; \frac{n \cdot V_{\text{consulta}} - 1024}{1024}\right)
    $$

!!! tip "Interaja com os controles abaixo"
    Na primeira interação, o navegador baixa o runtime WebAssembly do marimo (Pyodide) para recalcular os valores ao vivo, sem servidor Python e sem consultar o BigQuery.

```python {marimo}
import marimo as mo

colunas_selecionadas = mo.ui.slider(
    start=1,
    stop=40,
    value=4,
    step=1,
    label="Colunas selecionadas (de 40 colunas típicas)",
    show_value=True,
    full_width=True,
)
anos_consultados = mo.ui.slider(
    start=1,
    stop=25,
    value=1,
    step=1,
    label="Anos lidos (partições)",
    show_value=True,
    full_width=True,
)
consultas_por_mes = mo.ui.slider(
    start=5,
    stop=300,
    value=40,
    step=5,
    label="Consultas por mês",
    show_value=True,
    full_width=True,
)
mo.vstack([colunas_selecionadas, anos_consultados, consultas_por_mes])
```

```python {marimo}
tabela_total_gib = 10.148
total_colunas = 40
total_anos = 25

fracao_colunas = colunas_selecionadas.value / total_colunas
fracao_anos = anos_consultados.value / total_anos
gib_por_consulta = tabela_total_gib * fracao_colunas * fracao_anos
gib_mensal = gib_por_consulta * consultas_por_mes.value
pct_franquia = (gib_mensal / 1024.0) * 100.0
fator_economia = tabela_total_gib / gib_por_consulta
excedente_tib = max(0.0, (gib_mensal - 1024.0) / 1024.0)
custo_usd = excedente_tib * 6.25

mo.md(
    f"""
    ### Estimativa calculada

    - **Leitura por consulta:** `{gib_por_consulta:.3f} GiB` (**{fator_economia:.1f}x** menor que `SELECT *`)
    - **Volume mensal ({consultas_por_mes.value} consultas):** `{gib_mensal:.2f} GiB`
    - **Consumo da franquia gratuita (1 TiB/mês):** `{pct_franquia:.2f}%`
    - **Custo excedente estimado (US$ 6,25/TiB):** `US$ {custo_usd:.2f}`
    """
)
```

## O que observar ao criar novas ilhas

1. Os blocos `{marimo}` são executados durante `mkdocs build` para pré-renderizar o estado inicial e depois hidratam no navegador via Pyodide.
2. Mantenha nesses blocos apenas código **rápido, determinístico e sem rede/BigQuery** (Python puro, pequenos dados agregados ou bibliotecas suportadas pelo Pyodide).
3. Se quiser mostrar também o código Python da ilha, adicione `display_code=true` no cabeçalho do bloco: ```` ```python {marimo display_code=true} ````.
