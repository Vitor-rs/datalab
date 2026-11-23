"""Consultas ao BigQuery prontas para estudo.

O caminho curto, sem boilerplate:

    from datalab.analise import q, custo

    custo("SELECT * FROM `basedosdados.br_inep_ideb.municipio`")   # bytes, nao roda
    q("SELECT sigla_uf, AVG(ideb) AS media FROM ... GROUP BY 1")   # polars.DataFrame

O BigQuery cobra pelos bytes LIDOS, nao pelas linhas devolvidas -- `LIMIT` nao reduz a
conta. Quem reduz e filtrar a coluna de particao e evitar `SELECT *`. Por isso `custo()`
existe e e gratuito: ele usa dry run, que estima sem executar.

O teto de bytes e opcional (`teto_gb`), nao um bloqueio ligado por padrao: atrapalhar
exploracao seria pior que a conta que ele evita. Use quando for mexer em tabela grande.
"""

from __future__ import annotations

import contextlib
import math
import re
import warnings
from pathlib import Path
from typing import Any

from datalab.config import GIB, Settings, caminho_do_projeto, raiz_do_projeto
from datalab.gcp import cliente_bigquery, credencial

__all__ = [
    "DUCKDB_PADRAO",
    "GIB",
    "caminho_do_projeto",
    "conectar_duckdb",
    "custo",
    "para_duckdb",
    "q",
    "q_arquivo",
    "raiz_do_projeto",
]

DUCKDB_PADRAO = Path("data/datalab.duckdb")

_RE_IDENTIFICADOR = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_RE_MEMORIA = re.compile(r"^\d+(?:\.\d+)?\s*(?:B|KB|MB|GB|TB|KIB|MIB|GIB|TIB)$", re.IGNORECASE)


def _custo_com_cliente(cli: Any, sql: str) -> int | None:
    """Dry run com um cliente ja aberto.

    Pode devolver None em DDL/scripts ou em tabelas com Row-Level Access Policy
    (onde o BigQuery omite `totalBytesProcessed` no dry run).
    """
    from google.cloud import bigquery

    cfg = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
    return cli.query(sql, job_config=cfg).total_bytes_processed


def custo(sql: str, s: Settings | None = None) -> int | None:
    """Bytes que a query leria, ou None se o BigQuery nao informar (RLS/DDL).

    Usa dry run: nao executa e nao cobra nada.
    """
    return _custo_com_cliente(cliente_bigquery(s), sql)


def _teto_em_bytes(teto_gb: float) -> int:
    if (
        isinstance(teto_gb, bool)
        or not isinstance(teto_gb, int | float)
        or not math.isfinite(teto_gb)
        or teto_gb <= 0
    ):
        raise ValueError("teto_gb precisa ser maior que zero")
    teto_bytes = int(teto_gb * GIB)
    if teto_bytes < 1:
        raise ValueError("teto_gb precisa ser maior que zero (ao menos 1 byte)")
    return teto_bytes


def _resultado(sql: str, s: Settings | None, teto_gb: float | None) -> Any:
    teto_bytes = _teto_em_bytes(teto_gb) if teto_gb is not None else None
    cli = cliente_bigquery(s)
    if teto_bytes is not None:
        lidos = _custo_com_cliente(cli, sql)
        if lidos is not None and lidos > teto_bytes:
            raise ValueError(
                f"a query leria {lidos / GIB:.2f} GiB, acima do teto de {teto_gb} GiB. "
                "filtre a coluna de particao, evite SELECT *, ou suba o teto."
            )
        from google.cloud import bigquery

        cfg = bigquery.QueryJobConfig(maximum_bytes_billed=teto_bytes)
        return cli.query(sql, job_config=cfg).result()
    return cli.query(sql).result()


def q(sql: str, s: Settings | None = None, teto_gb: float | None = None) -> Any:
    """Roda a query e devolve um polars.DataFrame."""
    import polars as pl

    return pl.from_arrow(_resultado(sql, s, teto_gb).to_arrow())


def q_arquivo(caminho: Path | str, s: Settings | None = None, teto_gb: float | None = None) -> Any:
    """Roda um .sql versionado e devolve polars.

    Consulta que valeu a pena merece virar arquivo em sql/, com nome e historico no
    git, em vez de morrer numa celula de notebook. Caminho relativo e resolvido contra
    a RAIZ do projeto, nao contra o diretorio atual: assim o mesmo notebook funciona no
    VS Code, no `marimo edit` e rodando o .py direto, que podem ter cwd diferentes.
    """
    return q(caminho_do_projeto(caminho).read_text(encoding="utf-8-sig"), s, teto_gb)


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

        return bigquery_storage.BigQueryReadClient(credentials=credencial())
    except Exception as exc:
        warnings.warn(
            f"BigQuery Storage API indisponivel ({type(exc).__name__}: {exc}); "
            "usando paginacao REST mais lenta.",
            RuntimeWarning,
            stacklevel=2,
        )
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
    from google.cloud.bigquery import _pandas_helpers

    arrow_schema = _pandas_helpers.bq_to_arrow_schema(campos)
    if arrow_schema is None:
        raise ValueError(
            "a query devolveu schema no BigQuery, mas algum tipo de coluna nao pode ser "
            "convertido para Arrow em resultado vazio."
        )
    return pa.Table.from_batches([], schema=arrow_schema)


def _validar_parametros_duckdb(memoria: str, threads: int) -> tuple[str, int]:
    mem = memoria.strip() if isinstance(memoria, str) else ""
    if not _RE_MEMORIA.fullmatch(mem):
        raise ValueError(f"limite de memoria invalido: {memoria!r}")
    if isinstance(threads, bool) or not isinstance(threads, int) or threads < 1:
        raise ValueError(f"numero de threads invalido: {threads!r}")
    return mem, threads


def conectar_duckdb(
    caminho: Path | str = DUCKDB_PADRAO,
    *,
    somente_leitura: bool = False,
    memoria: str = "2GB",
    threads: int = 4,
) -> Any:
    """Abre o DuckDB local ja com limite de RAM e threads adequado para 8 GB."""
    import duckdb

    mem, n_threads = _validar_parametros_duckdb(memoria, threads)
    destino = caminho_do_projeto(caminho)
    if not somente_leitura:
        destino.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(destino), read_only=somente_leitura)
    try:
        con.execute(f"SET memory_limit='{mem}'")
        con.execute(f"SET threads={n_threads}")
    except BaseException:
        con.close()
        raise
    return con


def para_duckdb(
    sql: str,
    tabela: str,
    caminho: Path | str = DUCKDB_PADRAO,
    s: Settings | None = None,
    teto_gb: float | None = None,
    memoria: str = "2GB",
    threads: int = 4,
) -> int:
    """Traz o resultado da nuvem para uma tabela local no DuckDB. Devolve as linhas.

    Serve para parar de pagar leitura repetida: puxe uma vez, itere localmente a vontade.
    O arquivo fica em data/, que nao vai para o git.

    Traz em LOTES, nao de uma vez. `to_arrow_iterable` devolve RecordBatch aos pedacos,
    entao o resultado pode ser maior que a RAM -- que e justamente o motivo de baixar
    para o DuckDB numa maquina apertada.

    Resultado vazio (0 linhas) cria a tabela com o esquema. DDL/script, que nao tem
    resultado tabular, levanta ValueError em vez de tentar gravar tabela sem coluna.

    `memoria` (padrao 2GB) e `threads` existem porque o default do DuckDB e 80% da RAM,
    demais para uma maquina Windows 11 de 8 GB compartilhada com editor e navegador.
    """
    import pyarrow as pa

    if not _RE_IDENTIFICADOR.fullmatch(tabela):
        raise ValueError(f"nome de tabela invalido: {tabela!r}")
    mem, n_threads = _validar_parametros_duckdb(memoria, threads)
    if teto_gb is not None:
        _teto_em_bytes(teto_gb)

    con = conectar_duckdb(caminho, memoria=mem, threads=n_threads)
    leitor: Any = None
    total = 0
    criada = False
    tabela_sql = f'"{tabela}"'
    try:
        resultado = _resultado(sql, s, teto_gb)
        leitor = _leitor_rapido()
        # Uma transacao para o caso de falha no meio do download: sem ela, o
        # CREATE OR REPLACE ja teria apagado a tabela anterior e o erro deixaria
        # uma tabela parcial. Com ela, o rollback devolve o estado de antes.
        con.execute("BEGIN TRANSACTION")
        try:
            for lote in resultado.to_arrow_iterable(bqstorage_client=leitor):
                bloco = pa.Table.from_batches([lote])
                if bloco.num_columns == 0:
                    # _EmptyRowIterator (DDL/script): lote sem esquema, tratado abaixo.
                    continue
                con.register("_lote", bloco)
                if not criada:
                    con.execute(f"CREATE OR REPLACE TABLE {tabela_sql} AS SELECT * FROM _lote")
                    criada = True
                else:
                    con.execute(f"INSERT INTO {tabela_sql} SELECT * FROM _lote")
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
                con.execute(f"CREATE OR REPLACE TABLE {tabela_sql} AS SELECT * FROM _lote")
                con.unregister("_lote")
            con.execute("COMMIT")
        except BaseException:
            with contextlib.suppress(Exception):
                con.execute("ROLLBACK")
            raise
    finally:
        transport = getattr(leitor, "_transport", None)
        fechar = getattr(transport, "close", None)
        if callable(fechar):
            with contextlib.suppress(Exception):
                fechar()
        con.close()
    return total
