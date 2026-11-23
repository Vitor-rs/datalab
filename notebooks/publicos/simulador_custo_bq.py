import marimo

__generated_with = "0.24.0"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _():
    import marimo as mo

    mo.md(r"""
    # Simulador de leitura no BigQuery (autocontido)

    Notebook **100% autocontido** (sem credenciais GCP nem acesso ao BigQuery) criado
    para demonstrar a publicação interativa em WebAssembly no site do `datalab`.

    Os valores de referência vêm das medições reais na tabela
    `basedosdados.br_ms_sim.microdados` (36,7 milhões de linhas, 10,148 GiB totais,
    particionada por ano).
    """)
    return (mo,)


@app.cell
def _(mo):
    cenario = mo.ui.dropdown(
        options={
            "SELECT * (todas as colunas, todos os anos)": 10.148,
            "4 colunas, todos os anos": 1.044,
            "4 colunas + WHERE ano = 2023 (poda de partição)": 0.042,
        },
        value="4 colunas + WHERE ano = 2023 (poda de partição)",
        label="Cenário medido no br_ms_sim.microdados",
        full_width=True,
    )
    consultas_mes = mo.ui.slider(
        start=1,
        stop=200,
        value=30,
        step=1,
        label="Consultas por mês",
        show_value=True,
        full_width=True,
    )
    mo.vstack([cenario, consultas_mes])
    return cenario, consultas_mes


@app.cell
def _(cenario, consultas_mes, mo):
    gib_por_consulta = cenario.value
    gib_mensal = gib_por_consulta * consultas_mes.value
    franquia_gib = 1024.0  # 1 TiB gratuito por mes no BigQuery on-demand
    pct_franquia = (gib_mensal / franquia_gib) * 100
    fator_reducao = 10.148 / gib_por_consulta
    excedente_tib = max(0.0, (gib_mensal - franquia_gib) / 1024.0)
    custo_estimado_usd = excedente_tib * 6.25

    mo.md(f"""
    ### Resultado estimado

    | Métrica | Valor |
    |---|---:|
    | Leitura por consulta | **{gib_por_consulta:.3f} GiB** |
    | Redução frente ao `SELECT *` | **{fator_reducao:.1f}x** |
    | Volume mensal ({consultas_mes.value} consultas) | **{gib_mensal:.2f} GiB** |
    | Uso da franquia gratuita (1 TiB/mês) | **{pct_franquia:.1f}%** |
    | Custo excedente estimado (US$ 6,25/TiB) | **US$ {custo_estimado_usd:.2f}** |
    """)
    return


if __name__ == "__main__":
    app.run()
