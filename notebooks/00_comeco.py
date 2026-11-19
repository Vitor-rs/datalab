import marimo

__generated_with = "0.24.0"
app = marimo.App()

with app.setup:
    # Célula de setup: roda antes de todas as outras, e o que está aqui fica visível em
    # qualquer célula sem precisar ser devolvido. É o lugar dos imports.
    import marimo as mo

    from datalab.analise import (
        caminho_do_projeto,
        conectar_duckdb,
        custo,
        para_duckdb,
        q,
        q_arquivo,
    )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Laboratório

    **Onde cada coisa roda:** `q()`, `q_arquivo()` e `custo()` executam no **BigQuery** e
    trazem só o resultado. Célula SQL e `para_duckdb()` são **locais**. Polars é local.

    Caminhos relativos (`sql/`, `data/`) resolvem contra a raiz do repositório, então
    valem no VS Code, no `marimo edit` e rodando o `.py` direto.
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
    sql_ideb = caminho_do_projeto("sql/ideb_por_uf.sql").read_text(encoding="utf-8-sig")
    lidos = custo(sql_ideb)
    (
        f"{lidos / 1024**2:.1f} MiB seriam lidos"
        if lidos is not None
        else "Estimativa indisponível no dry run (RLS ou DDL)"
    )
    return (sql_ideb,)


@app.cell
def _(sql_ideb):
    q(sql_ideb)  # executa no BigQuery e devolve polars.DataFrame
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
    daqui em diante a iteração é local (e `conectar_duckdb()` já aplica limite de 2 GB
    para caber com folga em 8 GB de RAM).
    """)
    return


@app.cell
def _(sql_ideb):
    linhas_ideb = para_duckdb(sql_ideb, tabela="ideb_uf")
    return (linhas_ideb,)


@app.cell
def _(linhas_ideb):
    _ = linhas_ideb
    local = conectar_duckdb()
    return (local,)


@app.cell
def _(local):
    # Célula SQL do marimo: realce de sintaxe de verdade, DuckDB local por baixo.
    resultado = mo.sql(
        f"""
        SELECT rede, COUNT(*) AS ufs, ROUND(AVG(ideb_medio), 2) AS media
        FROM ideb_uf
        GROUP BY rede
        ORDER BY media DESC
        """,
        engine=local
    )
    return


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
