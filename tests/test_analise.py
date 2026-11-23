"""Testes da camada de analise.

Sem rede: o cliente BigQuery e dublado. O DuckDB e local e roda de verdade.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pyarrow as pa
import pytest

from datalab import analise, gcp
from datalab.config import Settings

TABELA = pa.table({"nome": ["Michael", "David"], "total": [422555, 364313]})

# Guardada antes do conftest dublar `gcp.credencial`; __wrapped__ pula o cache.
_credencial_real = gcp.credencial.__wrapped__


class _Job:
    def __init__(self, bytes_lidos: int | None):
        self.total_bytes_processed = bytes_lidos
        self.usou_stream = False
        self.usou_to_arrow = False
        self.leitor = None

    def result(self):
        return self

    def to_arrow(self):
        self.usou_to_arrow = True
        return TABELA

    def to_arrow_iterable(self, bqstorage_client=None):
        """Como o cliente real: entrega em lotes, nao de uma vez."""
        self.usou_stream = True
        self.leitor = bqstorage_client
        yield from TABELA.to_batches(max_chunksize=1)


class _ClienteFalso:
    """Guarda o que foi pedido, para o teste conferir dry run, location e job_config."""

    def __init__(self, bytes_lidos: int | None = 1024):
        self.bytes_lidos = bytes_lidos
        self.dry_runs = 0
        self.execucoes = 0
        self.ultimo_sql: str | None = None
        self.ultimo_job_config = None

    def query(self, sql, job_config=None):
        self.ultimo_sql = sql
        if job_config is not None and getattr(job_config, "dry_run", False):
            self.dry_runs += 1
        else:
            self.execucoes += 1
            self.ultimo_job_config = job_config
        return _Job(self.bytes_lidos)


@pytest.fixture
def cliente(monkeypatch):
    falso = _ClienteFalso()
    monkeypatch.setattr(analise, "cliente_bigquery", lambda *a, **k: falso)
    return falso


def test_cliente_bigquery_nao_fixa_regiao(tmp_path, monkeypatch):
    """O bug que impedia consultar qualquer dataset publico.

    bigquery-public-data e basedosdados vivem na multirregiao US; um cliente preso em
    southamerica-east1 respondia Forbidden "or perhaps it does not exist" -- que parece
    falta de permissao. Sem location, o BigQuery infere a regiao das tabelas citadas.
    """
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("GOOGLE_CLOUD_PROJECT", raising=False)
    monkeypatch.delenv("BIGQUERY_MAXIMO_BYTES", raising=False)
    capturado = {}

    class _BQFalso:
        @staticmethod
        def Client(**kwargs):  # noqa: N802 - imita google.cloud.bigquery.Client
            capturado.update(kwargs)
            return object()

    monkeypatch.setattr("google.cloud.bigquery.Client", _BQFalso.Client)
    gcp.cliente_bigquery(Settings())

    assert capturado["location"] is None, "location fixa quebra dataset publico"
    assert capturado["project"] == "datalab-io"


def _proibe_default(*args, **kwargs):
    raise AssertionError("foi pelo google.auth.default, que abre o gcloud")


def test_credencial_le_o_arquivo_sem_abrir_o_gcloud(monkeypatch, tmp_path):
    """`google.auth.default()` abre um subprocesso gcloud: ~7,6 s medidos, por cliente."""
    (tmp_path / "application_default_credentials.json").write_text(
        json.dumps(
            {
                "type": "authorized_user",
                "client_id": "id",
                "client_secret": "segredo",
                "refresh_token": "token",
                "quota_project_id": "datalab-io",
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("GOOGLE_APPLICATION_CREDENTIALS", "")
    monkeypatch.setenv("CLOUDSDK_CONFIG", str(tmp_path))
    monkeypatch.setattr("google.auth.default", _proibe_default)

    assert _credencial_real().quota_project_id == "datalab-io"


def test_credencial_sem_arquivo_cai_no_default(monkeypatch, tmp_path):
    esperada = object()
    monkeypatch.delenv("GOOGLE_APPLICATION_CREDENTIALS", raising=False)
    monkeypatch.setenv("CLOUDSDK_CONFIG", str(tmp_path))
    monkeypatch.setattr("google.auth.default", lambda: (esperada, "projeto"))

    assert _credencial_real() is esperada


def test_credencial_arquivo_nao_authorized_user_cai_no_default(monkeypatch, tmp_path):
    (tmp_path / "application_default_credentials.json").write_text(
        '{"type": "service_account"}', encoding="utf-8"
    )
    esperada = object()
    monkeypatch.delenv("GOOGLE_APPLICATION_CREDENTIALS", raising=False)
    monkeypatch.setenv("CLOUDSDK_CONFIG", str(tmp_path))
    monkeypatch.setattr("google.auth.default", lambda: (esperada, "projeto"))

    assert _credencial_real() is esperada


def test_credencial_de_service_account_nao_pega_o_atalho(monkeypatch, tmp_path):
    """Com GOOGLE_APPLICATION_CREDENTIALS definida, quem resolve e o google.auth.default."""
    (tmp_path / "application_default_credentials.json").write_text("{}", encoding="utf-8")
    esperada = object()
    monkeypatch.setenv("GOOGLE_APPLICATION_CREDENTIALS", str(tmp_path / "sa.json"))
    monkeypatch.setenv("CLOUDSDK_CONFIG", str(tmp_path))
    monkeypatch.setattr("google.auth.default", lambda: (esperada, "projeto"))

    assert _credencial_real() is esperada


def test_arquivo_adc_windows_com_appdata_vazio(monkeypatch):
    if os.name != "nt":
        pytest.skip("caminho especifico do Windows")
    monkeypatch.delenv("CLOUDSDK_CONFIG", raising=False)
    monkeypatch.setenv("APPDATA", "")

    assert (
        gcp._arquivo_adc()
        == Path.home() / "AppData" / "Roaming" / "gcloud" / "application_default_credentials.json"
    )


def test_custo_usa_dry_run_e_nao_executa(cliente):
    lidos = analise.custo("SELECT 1")

    assert lidos == 1024
    assert cliente.dry_runs == 1
    assert cliente.execucoes == 0, "dry run nao pode rodar a query"


def test_custo_devolve_none_em_rls_ou_ddl(monkeypatch):
    falso = _ClienteFalso(bytes_lidos=None)
    monkeypatch.setattr(analise, "cliente_bigquery", lambda *a, **k: falso)

    assert analise.custo("SELECT * FROM tabela_com_rls") is None


def test_q_devolve_polars(cliente):
    import polars as pl

    df = analise.q("SELECT 1")

    assert isinstance(df, pl.DataFrame)
    assert df.shape == (2, 2)
    assert df["nome"].to_list() == ["Michael", "David"]


def test_sem_teto_nao_gasta_dry_run(cliente):
    """O teto e opcional: sem ele, nao paga uma chamada a mais."""
    analise.q("SELECT 1")

    assert cliente.dry_runs == 0
    assert cliente.execucoes == 1


def test_teto_recusa_antes_de_rodar(monkeypatch):
    caro = _ClienteFalso(bytes_lidos=5 * analise.GIB)
    monkeypatch.setattr(analise, "cliente_bigquery", lambda *a, **k: caro)

    with pytest.raises(ValueError, match="acima do teto"):
        analise.q("SELECT *", teto_gb=1.0)

    assert caro.execucoes == 0, "recusou depois de rodar, o que ja teria custado"


def test_teto_invalido_recusa_antes_de_rodar(cliente):
    for invalido in (0, -1.5):
        with pytest.raises(ValueError, match="maior que zero"):
            analise.q("SELECT 1", teto_gb=invalido)
    assert cliente.execucoes == 0


def test_teto_com_dry_run_none_aplica_limite_no_servidor(monkeypatch):
    falso = _ClienteFalso(bytes_lidos=None)
    monkeypatch.setattr(analise, "cliente_bigquery", lambda *a, **k: falso)

    df = analise.q("SELECT * FROM rls", teto_gb=2.0)

    assert df.shape == (2, 2)
    assert falso.ultimo_job_config.maximum_bytes_billed == 2 * analise.GIB


def test_teto_acima_de_100gb_repassa_maximum_bytes_billed(cliente):
    analise.q("SELECT 1", teto_gb=200.0)

    assert cliente.execucoes == 1
    assert cliente.ultimo_job_config.maximum_bytes_billed == 200 * analise.GIB


def test_teto_deixa_passar_query_barata(cliente):
    assert analise.q("SELECT 1", teto_gb=1.0).shape == (2, 2)
    assert cliente.execucoes == 1


def test_para_duckdb_grava_tabela_local(cliente, tmp_path):
    import duckdb

    destino = tmp_path / "lab.duckdb"
    linhas = analise.para_duckdb("SELECT 1", "nomes", caminho=destino)

    assert linhas == 2
    con = duckdb.connect(str(destino))
    try:
        assert con.execute("SELECT COUNT(*) FROM nomes").fetchone()[0] == 2
    finally:
        con.close()


def test_para_duckdb_aceita_palavra_reservada_entre_aspas(cliente, tmp_path):
    import duckdb

    destino = tmp_path / "lab.duckdb"
    linhas = analise.para_duckdb("SELECT 1", "select", caminho=destino)

    assert linhas == 2
    con = duckdb.connect(str(destino))
    try:
        assert con.execute('SELECT COUNT(*) FROM "select"').fetchone()[0] == 2
    finally:
        con.close()


def test_para_duckdb_recusa_nomes_e_parametros_invalidos(cliente, tmp_path):
    destino = tmp_path / "x.duckdb"
    for nome in ("nomes; DROP TABLE x", "123abc", "2025_ideb", "tabela²", ""):
        with pytest.raises(ValueError, match="invalido"):
            analise.para_duckdb("SELECT 1", nome, caminho=destino)

    with pytest.raises(ValueError, match="memoria"):
        analise.para_duckdb("SELECT 1", "ok", caminho=destino, memoria="4XB")

    for threads in (0, -1, True):
        with pytest.raises(ValueError, match="threads"):
            analise.para_duckdb("SELECT 1", "ok", caminho=destino, threads=threads)


def test_conectar_duckdb_aplica_memoria_e_threads(tmp_path):
    destino = tmp_path / "local.duckdb"
    con = analise.conectar_duckdb(destino, memoria="512MB", threads=2)
    try:
        threads = con.execute("SELECT current_setting('threads')").fetchone()[0]
        assert int(threads) == 2
        mem = str(con.execute("SELECT current_setting('memory_limit')").fetchone()[0])
        assert mem
    finally:
        con.close()


def test_q_arquivo_roda_sql_versionado_e_remove_bom(cliente, tmp_path):
    """Consulta que vale a pena vira arquivo em sql/, com historico no git."""
    alvo = tmp_path / "consulta.sql"
    alvo.write_bytes("\ufeff-- comentario\nSELECT 1\n".encode())

    df = analise.q_arquivo(alvo)

    assert df.shape == (2, 2)
    assert cliente.execucoes == 1
    assert not cliente.ultimo_sql.startswith("\ufeff")


def test_para_duckdb_traz_em_lotes_e_fecha_transport(monkeypatch, tmp_path):
    """O furo que a revisao achou: materializar tudo em RAM anula a funcao.

    para_duckdb existe para trazer o que NAO cabe na memoria. Se ela chamasse
    to_arrow(), so aceitaria o que ja cabia -- nao levaria a lugar nenhum novo.
    """
    jobs = []

    class _Cli:
        def query(self, sql, job_config=None):
            j = _Job(1024)
            jobs.append(j)
            return j

    class _Transport:
        def __init__(self):
            self.fechado = False

        def close(self):
            self.fechado = True

    class _Leitor:
        def __init__(self):
            self._transport = _Transport()

    monkeypatch.setattr(analise, "cliente_bigquery", lambda *a, **k: _Cli())
    leitor = _Leitor()
    monkeypatch.setattr(analise, "_leitor_rapido", lambda: leitor)

    linhas = analise.para_duckdb("SELECT 1", "t", caminho=tmp_path / "x.duckdb")

    assert linhas == 2
    assert jobs[-1].usou_stream is True, "tem que usar to_arrow_iterable"
    assert jobs[-1].usou_to_arrow is False, "nao pode materializar tudo de uma vez"
    assert jobs[-1].leitor is leitor, "sem o cliente Storage cai no REST: 302 s contra 19 s"
    assert leitor._transport.fechado is True, "canal gRPC do BigQueryReadClient deve ser fechado"


def test_para_duckdb_resultado_vazio_cria_tabela_com_esquema(monkeypatch, tmp_path):
    """`_EmptyRowIterator` (DDL/script, total_rows None) entrega lote de ZERO colunas.

    O DuckDB recusa registrar tabela sem coluna, entao o fallback antigo nem rodava.
    Com schema no job, a tabela vazia tem que sair com as colunas certas.
    """
    import duckdb
    from google.cloud.bigquery import SchemaField

    class _JobVazio:
        total_bytes_processed = 0
        schema = [SchemaField("nome", "STRING"), SchemaField("total", "INTEGER")]

        def result(self):
            return self

        def to_arrow_iterable(self, bqstorage_client=None):
            yield pa.record_batch([])

    class _Cli:
        def query(self, sql, job_config=None):
            return _JobVazio()

    monkeypatch.setattr(analise, "cliente_bigquery", lambda *a, **k: _Cli())

    destino = tmp_path / "vazio.duckdb"
    linhas = analise.para_duckdb("SELECT 1 WHERE 1=0", "vazia", caminho=destino)

    assert linhas == 0
    con = duckdb.connect(str(destino))
    try:
        assert con.execute("SELECT COUNT(*) FROM vazia").fetchone()[0] == 0
        colunas = [r[0] for r in con.execute("DESCRIBE vazia").fetchall()]
        assert colunas == ["nome", "total"]
    finally:
        con.close()


def test_para_duckdb_ddl_sem_esquema_da_erro_claro(monkeypatch, tmp_path):
    """DDL puro nao tem resultado tabular: erro explicito, nao InvalidInputException."""

    class _JobDDL:
        total_bytes_processed = 0
        schema: list = []

        def result(self):
            return self

        def to_arrow_iterable(self, bqstorage_client=None):
            yield pa.record_batch([])

    class _Cli:
        def query(self, sql, job_config=None):
            return _JobDDL()

    monkeypatch.setattr(analise, "cliente_bigquery", lambda *a, **k: _Cli())

    with pytest.raises(ValueError, match="DDL ou script"):
        analise.para_duckdb("CREATE VIEW x AS SELECT 1", "x", caminho=tmp_path / "x.duckdb")


def test_tabela_vazia_schema_incompativel_levanta_erro_proprio(monkeypatch, tmp_path):
    from google.cloud.bigquery import SchemaField, _pandas_helpers

    class _JobSchema:
        total_bytes_processed = 0
        schema = [SchemaField("estranho", "STRING")]

        def result(self):
            return self

        def to_arrow_iterable(self, bqstorage_client=None):
            yield pa.record_batch([])

    class _Cli:
        def query(self, sql, job_config=None):
            return _JobSchema()

    monkeypatch.setattr(analise, "cliente_bigquery", lambda *a, **k: _Cli())
    monkeypatch.setattr(_pandas_helpers, "bq_to_arrow_schema", lambda campos: None)

    with pytest.raises(ValueError, match="convertido para Arrow"):
        analise.para_duckdb("SELECT estranho FROM t WHERE 1=0", "x", caminho=tmp_path / "x.duckdb")


def test_para_duckdb_falha_no_meio_nao_destroi_tabela_anterior(monkeypatch, tmp_path):
    """A carga inteira roda numa transacao: erro no meio faz rollback."""
    import duckdb

    destino = tmp_path / "lab.duckdb"
    con = duckdb.connect(str(destino))
    con.execute("CREATE TABLE nomes AS SELECT 'antigo' AS nome")
    con.close()

    class _JobQueCai:
        total_bytes_processed = 0

        def result(self):
            return self

        def to_arrow_iterable(self, bqstorage_client=None):
            yield TABELA.to_batches(max_chunksize=1)[0]
            raise RuntimeError("a rede caiu no meio do download")

    class _Cli:
        def query(self, sql, job_config=None):
            return _JobQueCai()

    monkeypatch.setattr(analise, "cliente_bigquery", lambda *a, **k: _Cli())

    with pytest.raises(RuntimeError, match="rede caiu"):
        analise.para_duckdb("SELECT 1", "nomes", caminho=destino)

    con = duckdb.connect(str(destino))
    try:
        assert con.execute("SELECT nome FROM nomes").fetchall() == [("antigo",)]
    finally:
        con.close()


def test_caminho_relativo_nao_depende_do_cwd(tmp_path, monkeypatch):
    """A armadilha que so apareceu executando o notebook headless.

    A extensao do marimo roda o notebook a partir da pasta DELE. Com caminho resolvido
    pelo cwd, caminho relativo de um notebook em notebooks/ quebraria com
    FileNotFoundError -- e so o VS Code estava configurado para contornar isso.
    """
    monkeypatch.chdir(tmp_path)

    resolvido = analise.caminho_do_projeto("pyproject.toml")

    assert resolvido.is_absolute()
    assert resolvido.exists(), "tem que achar o arquivo do repo, nao do cwd"
    assert (analise.raiz_do_projeto() / "pyproject.toml").is_file()


def test_caminho_absoluto_passa_intacto(tmp_path):
    alvo = tmp_path / "outro.sql"
    assert analise.caminho_do_projeto(alvo) == alvo


@pytest.mark.parametrize(
    "invalido",
    [0, -1.5, float("nan"), float("inf"), float("-inf"), True, False, 1e-12],
)
def test_teto_invalido_recusa_antes_de_chamar_bigquery(monkeypatch, invalido):
    def nao_chama_bq(*a, **k):
        raise AssertionError("nao deve abrir cliente BigQuery com teto_gb invalido")

    monkeypatch.setattr(analise, "cliente_bigquery", nao_chama_bq)

    with pytest.raises(ValueError, match="maior que zero"):
        analise.q("SELECT 1", teto_gb=invalido)


def test_teto_sub_byte_informa_limite_minimo(monkeypatch):
    def nao_chama_bq(*a, **k):
        raise AssertionError("nao deve abrir cliente BigQuery com teto_gb menor que 1 byte")

    monkeypatch.setattr(analise, "cliente_bigquery", nao_chama_bq)

    with pytest.raises(ValueError, match="ao menos 1 byte"):
        analise.q("SELECT 1", teto_gb=1e-12)


def test_para_duckdb_falha_no_lock_antes_de_consultar_bigquery(monkeypatch, tmp_path):
    def bq_proibido(*a, **k):
        raise AssertionError("nao deve consultar BigQuery se o DuckDB nao abriu")

    def duck_travado(*a, **k):
        raise OSError("arquivo .duckdb travado por outro processo")

    monkeypatch.setattr(analise, "cliente_bigquery", bq_proibido)
    monkeypatch.setattr(analise, "conectar_duckdb", duck_travado)

    with pytest.raises(OSError, match="travado"):
        analise.para_duckdb("SELECT 1", "nomes", caminho=tmp_path / "travado.duckdb")


@pytest.mark.parametrize(
    "invalido",
    [0, -1.0, float("nan"), float("inf"), float("-inf"), True, 1e-12],
)
def test_para_duckdb_teto_invalido_nao_abre_duckdb_nem_bigquery(monkeypatch, tmp_path, invalido):
    destino = tmp_path / "nao_criado.duckdb"

    def proibido(*a, **k):
        raise AssertionError("nao deve abrir DuckDB nem BigQuery com teto_gb invalido")

    monkeypatch.setattr(analise, "conectar_duckdb", proibido)
    monkeypatch.setattr(analise, "cliente_bigquery", proibido)

    with pytest.raises(ValueError, match="maior que zero"):
        analise.para_duckdb("SELECT 1", "nomes", caminho=destino, teto_gb=invalido)

    assert not destino.exists()


def test_para_duckdb_fecha_duckdb_quando_resultado_falha(monkeypatch, tmp_path):
    fechada = False

    class _ConFalsa:
        def close(self):
            nonlocal fechada
            fechada = True

    monkeypatch.setattr(analise, "conectar_duckdb", lambda *a, **k: _ConFalsa())

    def resultado_falha(*a, **k):
        raise RuntimeError("falha no BigQuery")

    monkeypatch.setattr(analise, "_resultado", resultado_falha)

    with pytest.raises(RuntimeError, match="falha no BigQuery"):
        analise.para_duckdb("SELECT 1", "nomes", caminho=tmp_path / "x.duckdb")

    assert fechada is True


def test_para_duckdb_nao_vaza_lock_quando_teto_recusa(monkeypatch, tmp_path):
    import duckdb

    caro = _ClienteFalso(bytes_lidos=5 * analise.GIB)
    monkeypatch.setattr(analise, "cliente_bigquery", lambda *a, **k: caro)
    destino = tmp_path / "liberado.duckdb"

    with pytest.raises(ValueError, match="acima do teto"):
        analise.para_duckdb("SELECT *", "nomes", caminho=destino, teto_gb=1.0)

    assert caro.execucoes == 0
    con = duckdb.connect(str(destino))
    con.close()


def test_rapidfuzz_reconcilia_nomes_municipios_br():
    from rapidfuzz import fuzz, process

    referencias = ["São Paulo", "Naviraí", "Rio de Janeiro", "Belo Horizonte"]

    sp = process.extractOne("Sao Paulo", referencias, scorer=fuzz.WRatio)
    nv = process.extractOne("Navirai", referencias, scorer=fuzz.WRatio)

    assert sp is not None
    assert sp[0] == "São Paulo"
    assert sp[1] >= 85
    assert nv is not None
    assert nv[0] == "Naviraí"
    assert nv[1] >= 80


def test_ml_tabular_polars_sem_pandas():
    pytest.importorskip("sklearn")
    pytest.importorskip("lightgbm")
    import polars as pl
    from lightgbm import LGBMRegressor
    from sklearn.ensemble import HistGradientBoostingRegressor

    df = pl.DataFrame(
        {
            "x1": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0],
            "x2": [2.0, 4.0, 1.0, 3.0, 5.0, 7.0],
        }
    )
    y = pl.Series("y", [3.0, 6.0, 4.0, 7.0, 10.0, 13.0])

    modelo_sk = HistGradientBoostingRegressor(max_iter=10, min_samples_leaf=1).fit(df, y)
    pred_sk = modelo_sk.predict(df)
    assert len(pred_sk) == len(df)

    modelo_lgbm = LGBMRegressor(n_estimators=10, min_child_samples=1, verbose=-1).fit(df, y)
    pred_lgbm = modelo_lgbm.predict(df)
    assert len(pred_lgbm) == len(df)
    assert "pandas" not in sys.modules
