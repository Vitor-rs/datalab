import marimo

__generated_with = "0.24.0"
app = marimo.App(auto_download=["html"])


@app.cell
def _():
    import marimo as mo

    from datalab.analise import q
    return mo, q


@app.cell
def _(mo):
    mo.md("""
    # Consulta à Base dos Dados

    Tabela: `basedosdados.br_abrinq_oca.municipio_primeira_infancia`

    Como a tabela é grande, o fluxo abaixo consulta primeiro o **esquema** e depois baixa apenas uma amostra filtrada.
    """)
    return


@app.cell
def _(mo):
    carregar_esquema = mo.ui.run_button(label="Consultar esquema")
    carregar_esquema
    return (carregar_esquema,)


@app.cell
def _(carregar_esquema, mo, q):
    mo.stop(
        not carregar_esquema.value,
        mo.md("Clique em **Consultar esquema** para listar as colunas."),
    )

    esquema_primeira_infancia = q("""
        SELECT
          ordinal_position,
          column_name,
          data_type,
          is_nullable
        FROM `basedosdados.br_abrinq_oca.INFORMATION_SCHEMA.COLUMNS`
        WHERE table_name = 'municipio_primeira_infancia'
        ORDER BY ordinal_position
    """)
    esquema_primeira_infancia
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Amostra filtrada

    Use o código IBGE de 7 dígitos do município. A cobertura informada no catálogo da tabela é de 2010 a 2019.
    """)
    return


@app.cell
def _(mo):
    municipio_ibge = mo.ui.text(
        value="2211001",
        label="Código IBGE do município",
        full_width=True,
    )
    periodo_anos = mo.ui.range_slider(
        start=2010,
        stop=2019,
        value=(2010, 2019),
        step=1,
        label="Intervalo de anos",
        full_width=True,
    )
    limite_linhas = mo.ui.slider(
        start=10,
        stop=5000,
        value=500,
        step=10,
        label="Máximo de linhas",
        full_width=True,
    )
    executar_amostra = mo.ui.run_button(label="Consultar amostra")
    mo.vstack([
        municipio_ibge,
        periodo_anos,
        limite_linhas,
        executar_amostra,
    ])
    return executar_amostra, limite_linhas, municipio_ibge, periodo_anos


@app.cell
def _(executar_amostra, limite_linhas, mo, municipio_ibge, periodo_anos, q):
    mo.stop(
        not executar_amostra.value,
        mo.md("Defina os filtros e clique em **Consultar amostra**."),
    )

    _codigo_municipio = municipio_ibge.value.strip()
    mo.stop(
        len(_codigo_municipio) != 7 or not _codigo_municipio.isdigit(),
        mo.md("O código IBGE deve conter exatamente 7 dígitos."),
    )

    _ano_inicial, _ano_final = (int(ano) for ano in periodo_anos.value)
    _limite = int(limite_linhas.value)

    amostra_primeira_infancia = q(f"""
        SELECT *
        FROM `basedosdados.br_abrinq_oca.municipio_primeira_infancia`
        WHERE id_municipio = '{_codigo_municipio}'
          AND SAFE_CAST(ano AS INT64) BETWEEN {_ano_inicial} AND {_ano_final}
        ORDER BY SAFE_CAST(ano AS INT64)
        LIMIT {_limite}
    """)
    amostra_primeira_infancia
    return


if __name__ == "__main__":
    app.run()
