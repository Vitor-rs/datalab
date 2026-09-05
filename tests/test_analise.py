"""Testes da camada de analise.

Sem rede: o cliente BigQuery e dublado. O DuckDB e local e roda de verdade.
"""

from __future__ import annotations

import pyarrow as pa
import pytest

from datalab import analise, gcp
from datalab.config import Settings

TABELA = pa.table({"nome": ["Michael", "David"], "total": [422555, 364313]})


class _Job:
    def __init__(self, bytes_lidos: int):
        self.total_bytes_processed = bytes_lidos
        self.usou_stream = False
        self.usou_to_arrow = False

    def result(self):
        return self

    def to_arrow(self):
        self.usou_to_arrow = True
        return TABELA

    def to_arrow_iterable(self, bqstorage_client=None):
        """Como o cliente real: entrega em lotes, nao de uma vez."""
        self.usou_stream = True
        yield from TABELA.to_batches(max_chunksize=1)

    def to_dataframe(self):
        return TABELA.to_pandas()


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
    monkeypatch.setenv("DATALAB_SECRETS_BACKEND", "env")  # Settings() nao vai a nuvem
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

    linhas = analise.para_duckdb("SELECT 1", "t", caminho=tmp_path / "x.duckdb")

    assert linhas == 2
    assert jobs[-1].usou_stream is True, "tem que usar to_arrow_iterable"
    assert jobs[-1].usou_to_arrow is False, "nao pode materializar tudo de uma vez"


def test_caminho_relativo_nao_depende_do_cwd(tmp_path, monkeypatch):
    """A armadilha que so apareceu executando o notebook headless.

    O Jupyter roda o notebook a partir da pasta DELE. Com caminho resolvido pelo cwd,
    q_arquivo("sql/x.sql") de um notebook em notebooks/ quebrava com FileNotFoundError
    -- e so o VS Code estava configurado para contornar isso.
    """
    monkeypatch.chdir(tmp_path)

    resolvido = analise.caminho_do_projeto("sql/nomes_california.sql")

    assert resolvido.is_absolute()
    assert resolvido.exists(), "tem que achar o arquivo do repo, nao do cwd"
    assert (analise.raiz_do_projeto() / "pyproject.toml").is_file()


def test_caminho_absoluto_passa_intacto(tmp_path):
    alvo = tmp_path / "outro.sql"
    assert analise.caminho_do_projeto(alvo) == alvo
