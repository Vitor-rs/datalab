import marimo

__generated_with = "0.24.0"
app = marimo.App()


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Laboratório

    Ponto de partida. Os caminhos relativos (`sql/`, `data/`) são resolvidos contra a
    raiz do repositório por `caminho_do_projeto()`, então funcionam independentemente
    de onde o marimo foi iniciado.

    **Regra de ouro deste notebook:** BigQuery só em célula Python, via `q()` e
    `q_arquivo()`. Célula SQL só para o DuckDB local. O porquê está na última seção.
    """)
    return


@app.cell
def _():
    from datalab.analise import custo, para_duckdb, q, q_arquivo

    SQL = """
    SELECT name, SUM(number) AS total
    FROM `bigquery-public-data.usa_names.usa_1910_2013`
    WHERE state = 'CA'
    GROUP BY name ORDER BY total DESC LIMIT 10
    """

    # Sempre barato: estima sem rodar e sem cobrar.
    f"{custo(SQL) / 1024**2:.1f} MB seriam lidos"
    return SQL, para_duckdb, q, q_arquivo


@app.cell
def _(SQL, q):
    q(SQL)  # polars.DataFrame
    return


@app.cell
def _(q_arquivo):
    # Consulta que vale a pena vira arquivo em sql/, versionado.
    q_arquivo("sql/nomes_california.sql")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Do BigQuery para o DuckDB local

    `para_duckdb` traz em lotes e grava em `data/datalab.duckdb`. Pagou a leitura uma
    vez; a partir daqui a iteração é local e de graça.
    """)
    return


@app.cell
def _(SQL, para_duckdb):
    para_duckdb(SQL, tabela="nomes_ca")
    return


@app.cell
def _():
    import duckdb

    from datalab.analise import DUCKDB_PADRAO, caminho_do_projeto

    # DETACH antes de ATTACH: o marimo pode reexecutar a célula, e sem isto o
    # segundo ATTACH falha dizendo que o banco já está anexado.
    local = duckdb.connect()
    local.execute("DETACH DATABASE IF EXISTS lab")
    local.execute(f"ATTACH '{caminho_do_projeto(DUCKDB_PADRAO)}' AS lab (READ_ONLY)")
    return (local,)


@app.cell
def _(local, mo):
    # ESTA é a célula SQL do marimo: no editor ela ganha realce de verdade, porque a
    # extensão marca a célula com a linguagem `sql` nativa do VS Code.
    resultado = mo.sql(
        """
        SELECT name, total
        FROM lab.nomes_ca
        ORDER BY total DESC
        LIMIT 5
        """,
        engine=local,
    )
    return (resultado,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Por que a célula SQL não fala com o BigQuery aqui

    `mo.sql(query, engine=...)` aceita conexão SQLAlchemy — inclusive de BigQuery. Só
    que ela chama `engine.execute(query)` direto: **não passa pelo `custo()` nem pelo
    `teto_gb`**. Uma célula SQL apontada ao BigQuery é um `SELECT *` numa tabela de
    bilhões de linhas a um Ctrl+Enter de distância, sem estimativa de bytes.

    Por isso a divisão: **SQL para o DuckDB local, Python para o BigQuery.** O escudo
    de custo mora no `datalab.analise`, e só o caminho Python passa por ele.
    """)
    return


if __name__ == "__main__":
    app.run()
