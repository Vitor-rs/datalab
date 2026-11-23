"""Testes dos comandos do CLI."""

from __future__ import annotations

import pyarrow as pa
import pytest
from google.api_core import exceptions as gexc

from datalab import catalogo
from datalab.cli import main
from datalab.config import GIB


def test_config_mostra_o_projeto_e_sub_gib(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "projeto-x")
    monkeypatch.setenv("BIGQUERY_MAXIMO_BYTES", str(GIB // 2))

    assert main(["config"]) == 0
    saida = capsys.readouterr().out
    assert "projeto-x" in saida
    assert "0.50 GiB" in saida


def test_check_sem_credencial_pula_bigquery(tmp_path, monkeypatch, capsys):
    """O `check` existe para diagnosticar; nao pode morrer com traceback cru."""
    from datalab import gcp

    def sem_adc():
        raise RuntimeError("sem ADC nesta maquina")

    def nao_chama_bq(*a, **k):
        raise AssertionError("nao deve testar BigQuery se o ADC ja falhou")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(gcp, "credencial", sem_adc)
    monkeypatch.setattr(gcp, "cliente_bigquery", nao_chama_bq)

    assert main(["check"]) == 1
    assert "FALHA ADC" in capsys.readouterr().out


def test_sql_com_arquivo(tmp_path, monkeypatch, capsys):
    """`datalab sql -f sql/x.sql` roda a consulta versionada."""
    from datalab import analise

    monkeypatch.chdir(tmp_path)
    alvo = tmp_path / "consulta.sql"
    alvo.write_text("SELECT 1\n", encoding="utf-8")

    class _Job:
        total_bytes_processed = 42

        def result(self):
            return self

        def to_arrow(self):
            return pa.table({"n": [1]})

    class _Cliente:
        def query(self, sql, job_config=None):
            return _Job()

    monkeypatch.setattr(analise, "cliente_bigquery", lambda *a, **k: _Cliente())

    assert main(["sql", "-f", str(alvo)]) == 0
    assert "shape" in capsys.readouterr().out


def test_sql_custo_none_orienta_sem_erro(tmp_path, monkeypatch, capsys):
    from datalab import analise

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(analise, "custo", lambda *a, **k: None)

    assert main(["sql", "--custo", "SELECT * FROM tabela_rls"]) == 0
    assert "dry run" in capsys.readouterr().out


def test_sql_arquivo_inexistente_retorna_1(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    assert main(["sql", "-f", "nao_existe_em_lugar_nenhum.sql"]) == 1
    assert "nao encontrado" in capsys.readouterr().err


def test_sql_rejeita_query_e_arquivo_juntos():
    with pytest.raises(SystemExit) as exc:
        main(["sql", "SELECT 1", "-f", "x.sql"])
    assert exc.value.code == 2


def test_sql_sem_query_nem_arquivo_orienta(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    assert main(["sql"]) == 1
    assert "-f" in capsys.readouterr().err


def test_catalogo_erro_nao_escreve_em_stdout(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        catalogo,
        "mapear",
        lambda *a, **k: [catalogo.Dataset("x", [], False, "503")],
    )

    assert main(["catalogo", "--saida", str(tmp_path)]) == 1
    capturado = capsys.readouterr()
    assert capturado.out == ""
    assert "NAO foi sobrescrito" in capturado.err


@pytest.mark.parametrize(
    ("max_bytes", "esperado"),
    [
        (100 * GIB, "100 GiB"),
        (GIB, "1 GiB"),
        (int(1.5 * GIB), "1.50 GiB"),
        (GIB // 2, "0.50 GiB"),
    ],
)
def test_config_formata_gib_inteiro_e_fracionario(
    tmp_path, monkeypatch, capsys, max_bytes, esperado
):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "projeto-x")
    monkeypatch.setenv("BIGQUERY_MAXIMO_BYTES", str(max_bytes))

    assert main(["config"]) == 0
    saida = capsys.readouterr().out
    assert f"teto por query: {esperado}" in saida


@pytest.mark.parametrize(
    ("erro", "mensagem"),
    [
        (gexc.BadRequest("sintaxe invalida"), "sintaxe invalida"),
        (gexc.Forbidden("dataset privado"), "dataset privado"),
        (gexc.NotFound("tabela inexistente"), "tabela inexistente"),
    ],
)
def test_sql_custo_trata_erros_bq_sem_traceback(tmp_path, monkeypatch, capsys, erro, mensagem):
    from datalab import analise

    monkeypatch.chdir(tmp_path)

    def falha(*a, **k):
        raise erro

    monkeypatch.setattr(analise, "custo", falha)

    assert main(["sql", "--custo", "SELECT * FROM x"]) == 1
    capturado = capsys.readouterr()
    assert capturado.out == ""
    assert mensagem in capturado.err


@pytest.mark.parametrize(
    ("erro", "mensagem"),
    [
        (gexc.BadRequest("sql invalido"), "sql invalido"),
        (gexc.Forbidden("acesso negado"), "acesso negado"),
        (gexc.NotFound("nao encontrada"), "nao encontrada"),
        (ValueError("teto excedido"), "teto excedido"),
    ],
)
def test_sql_execucao_trata_erros_bq_sem_traceback(tmp_path, monkeypatch, capsys, erro, mensagem):
    from datalab import analise

    monkeypatch.chdir(tmp_path)

    def falha(*a, **k):
        raise erro

    monkeypatch.setattr(analise, "q", falha)

    assert main(["sql", "SELECT * FROM x"]) == 1
    capturado = capsys.readouterr()
    assert capturado.out == ""
    assert mensagem in capturado.err


def test_catalogo_forcar_nao_conta_dataset_vazio_ou_com_erro_como_aberto(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.chdir(tmp_path)
    datasets = [
        catalogo.Dataset("br_ok", [catalogo.Tabela("br_ok", "t", "table", True, 2, 10, 100)], True),
        catalogo.Dataset("br_vazio", [], True),
        catalogo.Dataset("br_erro", [], True, "503"),
        catalogo.Dataset("br_fechado", [catalogo.Tabela("br_fechado", "t", "table", False)], False),
    ]
    monkeypatch.setattr(catalogo, "mapear", lambda *a, **k: datasets)

    assert main(["catalogo", "--saida", str(tmp_path), "--forcar"]) == 0
    saida = capsys.readouterr().out
    assert "2 datasets" in saida
    assert "1 datasets consultaveis com a sua credencial" in saida
