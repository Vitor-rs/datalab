"""Consultas ao BigQuery prontas para estudo.

O caminho curto, sem boilerplate:

    from datalab.analise import q, custo

    custo("SELECT * FROM `bigquery-public-data.usa_names.usa_1910_2013`")  # bytes, nao roda
    q("SELECT name, SUM(number) AS total FROM ... GROUP BY name")          # polars.DataFrame

O BigQuery cobra pelos bytes LIDOS, nao pelas linhas devolvidas -- `LIMIT` nao reduz a
conta. Quem reduz e filtrar a coluna de particao e evitar `SELECT *`. Por isso `custo()`
existe e e gratuito: ele usa dry run, que estima sem executar.

O teto de bytes e opcional (`teto_gb`), nao um bloqueio ligado por padrao: atrapalhar
exploracao seria pior que a conta que ele evita. Use quando for mexer em tabela grande.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from datalab.config import Settings
from datalab.gcp import cliente_bigquery

GIB = 1024**3


def raiz_do_projeto(a_partir_de: Path | None = None) -> Path:
    """Sobe procurando o pyproject.toml. Se nao achar, devolve o diretorio atual.

    Existe porque depender do cwd e uma armadilha silenciosa: o Jupyter roda o
    notebook a partir da pasta DELE, nao da raiz do repo. Um notebook em notebooks/
    entao nao acharia sql/ nem data/. Da para consertar isso no VS Code com
    jupyter.notebookFileRoot, mas so no VS Code -- no navegador e no nbconvert
    continuava quebrando. Resolver aqui vale em todo lugar.
    """
    inicio = (a_partir_de or Path(__file__)).resolve()
    for pasta in (inicio, *inicio.parents):
        if (pasta / "pyproject.toml").is_file():
            return pasta
    return Path.cwd()


def caminho_do_projeto(caminho: Path | str) -> Path:
    """Resolve um caminho relativo contra a raiz do projeto; absoluto passa direto."""
    p = Path(caminho)
    return p if p.is_absolute() else raiz_do_projeto() / p


DUCKDB_PADRAO = Path("data/datalab.duckdb")


def custo(sql: str, s: Settings | None = None) -> int:
    """Bytes que a query leria. Dry run: nao executa e nao cobra nada."""
    from google.cloud import bigquery

    cli = cliente_bigquery(s)
    cfg = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
    return cli.query(sql, job_config=cfg).total_bytes_processed


def _resultado(sql: str, s: Settings | None, teto_gb: float | None) -> Any:
    if teto_gb is not None:
        lidos = custo(sql, s)
        if lidos > teto_gb * GIB:
            raise ValueError(
                f"a query leria {lidos / GIB:.2f} GiB, acima do teto de {teto_gb} GiB. "
                "filtre a coluna de particao, evite SELECT *, ou suba o teto."
            )
    return cliente_bigquery(s).query(sql).result()


def q(sql: str, s: Settings | None = None, teto_gb: float | None = None) -> Any:
    """Roda a query e devolve um polars.DataFrame."""
    import polars as pl

    return pl.from_arrow(_resultado(sql, s, teto_gb).to_arrow())


def q_arquivo(caminho: Path | str, s: Settings | None = None, teto_gb: float | None = None) -> Any:
    """Roda um .sql versionado e devolve polars.

    Consulta que valeu a pena merece virar arquivo em sql/, com nome e historico no
    git, em vez de morrer numa celula de notebook. Caminho relativo e resolvido contra
    a RAIZ do projeto, nao contra o diretorio atual: assim o mesmo notebook funciona no
    VS Code, no Jupyter do navegador e no nbconvert, que rodam com cwd diferentes.
    """
    return q(caminho_do_projeto(caminho).read_text(encoding="utf-8"), s, teto_gb)


def para_pandas(sql: str, s: Settings | None = None, teto_gb: float | None = None) -> Any:
    """Mesmo que `q`, mas devolvendo pandas -- util com bibliotecas que so falam pandas."""
    return _resultado(sql, s, teto_gb).to_dataframe()


def _leitor_rapido() -> Any:
    """Cliente da BigQuery Storage API, ou None se nao der para criar.

    Nao e detalhe de performance: e a diferenca entre 19s e 5 minutos. Medido aqui
    baixando 3,87 milhoes de linhas -- 19,4s com este cliente, 302,1s sem ele.

    A pegadinha e que `to_arrow()` tem `create_bqstorage_client=True` e cria um
    sozinho, mas `to_arrow_iterable()` NAO tem esse parametro: sem passar na mao, ele
    cai na paginacao REST e fica 15x mais lento, calado.
    """
    try:
        from google.cloud import bigquery_storage

        return bigquery_storage.BigQueryReadClient()
    except Exception:
        return None


def _tabela_vazia(resultado: Any) -> Any:
    """Tabela Arrow de 0 linhas com o esquema do job, ou None se nao houver esquema.

    `QueryJob.result()` devolve `_EmptyRowIterator` quando `total_rows` e None (DDL,
    script). Esse iterador entrega um RecordBatch de ZERO colunas, e o DuckDB recusa
    registrar tabela sem coluna -- era o que quebrava `para_duckdb` em resultado vazio.
    Quando o job expoe o schema, da para criar a tabela vazia de verdade; quando nao
    expoe (DDL puro), nao ha schema para preservar e quem chamou recebe erro claro.
    """
    import pyarrow as pa

    campos = getattr(resultado, "schema", None)
    if not campos:
        return None
    try:
        from google.cloud.bigquery import _pandas_helpers

        return pa.Table.from_batches([], schema=_pandas_helpers.bq_to_arrow_schema(campos))
    except Exception:
        return None


def para_duckdb(
    sql: str,
    tabela: str,
    caminho: Path | str = DUCKDB_PADRAO,
    s: Settings | None = None,
    teto_gb: float | None = None,
    memoria: str = "4GB",
    threads: int = 4,
) -> int:
    """Traz o resultado da nuvem para uma tabela local no DuckDB. Devolve as linhas.

    Serve para parar de pagar leitura repetida: puxe uma vez, itere localmente a vontade.
    O arquivo fica em data/, que nao vai para o git.

    Traz em LOTES, nao de uma vez. `to_arrow_iterable` devolve RecordBatch aos pedacos,
    entao o resultado pode ser maior que a RAM -- que e justamente o motivo de baixar
    para o DuckDB numa maquina apertada. A versao anterior fazia `.to_arrow()`, que
    materializa tudo em memoria antes de gravar: ela so aceitava o que ja cabia, ou
    seja, nao levava a lugar nenhum que voce ja nao pudesse ir.

    Resultado vazio (0 linhas) cria a tabela com o esquema. DDL/script, que nao tem
    resultado tabular, levanta ValueError em vez de tentar gravar tabela sem coluna.

    `memoria` e `threads` existem porque o default do DuckDB e 80% da RAM, demais para
    uma maquina de 8 GB; a doc dele recomenda baixar quando ha OOM. E o arquivo precisa
    estar em SSD -- em HD a doc avisa que o desempenho despenca.
    """
    import duckdb
    import pyarrow as pa

    if not tabela.replace("_", "").isalnum():
        raise ValueError(f"nome de tabela invalido: {tabela!r}")

    caminho = caminho_do_projeto(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    resultado = _resultado(sql, s, teto_gb)

    con = duckdb.connect(str(caminho))
    total = 0
    criada = False
    try:
        # Uma transacao para o caso de falha no meio do download: sem ela, o
        # CREATE OR REPLACE ja teria apagado a tabela anterior e o erro deixaria
        # uma tabela parcial. Com ela, o rollback devolve o estado de antes.
        con.execute("BEGIN TRANSACTION")
        try:
            con.execute(f"SET memory_limit='{memoria}'")
            con.execute(f"SET threads={threads}")
            for lote in resultado.to_arrow_iterable(bqstorage_client=_leitor_rapido()):
                bloco = pa.Table.from_batches([lote])
                if bloco.num_columns == 0:
                    # _EmptyRowIterator (DDL/script): lote sem esquema, tratado abaixo.
                    continue
                con.register("_lote", bloco)
                if not criada:
                    con.execute(f"CREATE OR REPLACE TABLE {tabela} AS SELECT * FROM _lote")
                    criada = True
                else:
                    con.execute(f"INSERT INTO {tabela} SELECT * FROM _lote")
                con.unregister("_lote")
                total += bloco.num_rows
            if not criada:
                vazia = _tabela_vazia(resultado)
                if vazia is None:
                    raise ValueError(
                        "a query nao devolveu esquema nem linhas (DDL ou script?): "
                        f"nada para materializar em {tabela!r}"
                    )
                con.register("_lote", vazia)
                con.execute(f"CREATE OR REPLACE TABLE {tabela} AS SELECT * FROM _lote")
                con.unregister("_lote")
            con.execute("COMMIT")
        except BaseException:
            try:
                con.execute("ROLLBACK")
            except Exception:
                pass
            raise
    finally:
        con.close()
    return total
