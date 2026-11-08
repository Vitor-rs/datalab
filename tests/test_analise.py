"""Testes da camada de analise.

Sem rede: o cliente BigQuery e dublado. O DuckDB e local e roda de verdade.
"""

from __future__ import annotations

import json

import pyarrow as pa
import pytest

from datalab import analise, gcp
from datalab.config import Settings

TABELA = pa.table({"nome": ["Michael", "David"], "total": [422555, 364313]})

# Guardada antes do conftest dublar `gcp.credencial`; __wrapped__ pula o cache.
_credencial_real = gcp.credencial.__wrapped__


class _Job:
    def __init__(self, bytes_lidos: int):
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
    """Guarda o que foi pedido, para o teste conferir dry run e location."""

    def __init__(self, bytes_lidos: int = 1024):
        self.bytes_lidos = bytes_lidos
        self.dry_runs = 0
        self.execucoes = 0

    def query(self, sql, job_config=None):
        if job_config is not None and getattr(job_config, "dry_run", False):
            self.dry_runs += 1
        else:
            self.execucoes += 1
        return _Job(self.bytes_lidos)


@pytest.fixture
def cliente(monkeypatch):
    falso = _ClienteFalso()
    monkeypatch.setattr(analise, "cliente_bigquery", lambda *a, **k: falso)
    return falso


def test_cliente_bigquery_nao_fixa_regiao(monkeypatch):
    """O bug que impedia consultar qualquer dataset publico.

    bigquery-public-data e basedosdados vivem na multirregiao US; um cliente preso em
    southamerica-east1 respondia Forbidden "or perhaps it does not exist" -- que parece
    falta de permissao. Sem location, o BigQuery infere a regiao das tabelas citadas.
    """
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
    monkeypatch.delenv("GOOGLE_APPLICATION_CREDENTIALS", raising=False)
    monkeypatch.setenv("CLOUDSDK_CONFIG", str(tmp_path))
    monkeypatch.setattr("google.auth.default", _proibe_default)

    assert _credencial_real().quota_project_id == "datalab-io"


def test_credencial_sem_arquivo_cai_no_default(monkeypatch, tmp_path):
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


def test_custo_usa_dry_run_e_nao_executa(cliente):
    lidos = analise.custo("SELECT 1")

    assert lidos == 1024
    assert cliente.dry_runs == 1
    assert cliente.execucoes == 0, "dry run nao pode rodar a query"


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


def test_para_duckdb_recusa_nome_de_tabela_estranho(cliente, tmp_path):
    """O nome vai para dentro de um CREATE TABLE: nao da para parametrizar."""
    with pytest.raises(ValueError, match="invalido"):
        analise.para_duckdb("SELECT 1", "nomes; DROP TABLE x", caminho=tmp_path / "x.duckdb")


def test_q_arquivo_roda_sql_versionado(cliente, tmp_path):
    """Consulta que vale a pena vira arquivo em sql/, com historico no git."""
    alvo = tmp_path / "consulta.sql"
    alvo.write_text("-- comentario\nSELECT 1\n", encoding="utf-8")

    df = analise.q_arquivo(alvo)

    assert df.shape == (2, 2)
    assert cliente.execucoes == 1


def test_para_duckdb_traz_em_lotes_e_nao_de_uma_vez(monkeypatch, tmp_path):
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

    monkeypatch.setattr(analise, "cliente_bigquery", lambda *a, **k: _Cli())
    leitor = object()
    monkeypatch.setattr(analise, "_leitor_rapido", lambda: leitor)

    linhas = analise.para_duckdb("SELECT 1", "t", caminho=tmp_path / "x.duckdb")

    assert linhas == 2
    assert jobs[-1].usou_stream is True, "tem que usar to_arrow_iterable"
    assert jobs[-1].usou_to_arrow is False, "nao pode materializar tudo de uma vez"
    assert jobs[-1].leitor is leitor, "sem o cliente Storage cai no REST: 302 s contra 19 s"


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

    with pytest.raises(ValueError, match="esquema"):
        analise.para_duckdb("CREATE VIEW x AS SELECT 1", "x", caminho=tmp_path / "x.duckdb")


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
    pelo cwd, q_arquivo("sql/x.sql") de um notebook em notebooks/ quebra com
    FileNotFoundError -- e so o VS Code esta configurado para contornar isso.
    """
    monkeypatch.chdir(tmp_path)

    resolvido = analise.caminho_do_projeto("sql/ideb_por_uf.sql")

    assert resolvido.is_absolute()
    assert resolvido.exists(), "tem que achar o arquivo do repo, nao do cwd"
    assert (analise.raiz_do_projeto() / "pyproject.toml").is_file()


def test_caminho_absoluto_passa_intacto(tmp_path):
    alvo = tmp_path / "outro.sql"
    assert analise.caminho_do_projeto(alvo) == alvo
