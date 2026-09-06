import marimo

__generated_with = "0.24.0"
app = marimo.App()

with app.setup:
    # Celula de setup: roda antes de todas as outras, e o que esta aqui fica visivel em
    # qualquer celula sem precisar ser devolvido. E o lugar dos imports.
    import marimo as mo

    from datalab.analise import custo, para_duckdb, q, q_arquivo


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Laboratório

    **Onde cada coisa roda:** `q()`, `q_arquivo()` e `custo()` executam no **BigQuery** e
    trazem só o resultado. Célula SQL e `para_duckdb()` são **locais**. Polars é local.

    Caminhos relativos (`sql/`, `data/`) resolvem contra a raiz do repositório, então
    valem no VS Code, no navegador e no `nbconvert`.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 1. Estimar antes de rodar

    `custo()` faz *dry run*: devolve os bytes que a query leria, sem executar e sem
    cobrar. É o hábito que substitui qualquer trava.
    """)
    return


@app.cell
def _():
    SQL = """
    SELECT sigla_uf, rede, ROUND(AVG(ideb), 2) AS ideb_medio
    FROM `basedosdados.br_inep_ideb.municipio`
    WHERE ano = 2025 AND anos_escolares = 'finais (6-9)'
    GROUP BY sigla_uf, rede
    """
    f"{custo(SQL) / 1024**2:.1f} MB seriam lidos"
    return (SQL,)


@app.cell
def _(SQL):
    q(SQL)  # executa no BigQuery, devolve polars
    return


@app.cell
def _():
    # Consulta que vale a pena vira arquivo em sql/, com nome e histórico no git.
    q_arquivo("sql/ideb_por_uf.sql")
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## 2. Materializar e iterar de graça

    `para_duckdb()` traz em lotes para `data/datalab.duckdb`. Pagou a leitura uma vez;
    daqui em diante a iteração é local.
    """)
    return


@app.cell
def _(SQL):
    para_duckdb(SQL, tabela="ideb_uf")
    return


@app.cell
def _():
    import duckdb

    from datalab.analise import DUCKDB_PADRAO, caminho_do_projeto

    # DETACH antes: o marimo pode reexecutar a célula, e sem isto o ATTACH falha.
    local = duckdb.connect()
    local.execute("DETACH DATABASE IF EXISTS lab")
    local.execute(f"ATTACH '{caminho_do_projeto(DUCKDB_PADRAO)}' AS lab (READ_ONLY)")
    return (local,)


@app.cell
def _(local):
    # Célula SQL do marimo: realce de sintaxe de verdade, DuckDB local por baixo.
    resultado = mo.sql(
        f"""
        SELECT rede, COUNT(*) AS ufs, ROUND(AVG(ideb_medio), 2) AS media
        FROM lab.ideb_uf
        GROUP BY rede
        ORDER BY media DESC
        """,
        engine=local,
    )
    return (resultado,)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Por que a célula SQL não aponta para o BigQuery

    `mo.sql(query, engine=...)` aceita conexão SQLAlchemy, inclusive de BigQuery — mas
    chama `engine.execute(query)` direto, **sem passar pelo `custo()` nem pelo
    `teto_gb`**. Seria um `SELECT *` numa tabela de bilhões de linhas a um Ctrl+Enter de
    distância.

    Por isso: **SQL para o DuckDB local, Python para o BigQuery.**

    ### Dois comandos da paleta que valem saber

    - **Run stale cells** — com `on_cell_change = "lazy"` no `pyproject`, editar não
      reexecuta nada; as células ficam marcadas e você manda rodar quando quiser.
    - **Create setup cell** — a célula do topo deste arquivo, que roda antes de todas e
      dispensa devolver os imports célula a célula.
    """)
    return


if __name__ == "__main__":
    app.run()
