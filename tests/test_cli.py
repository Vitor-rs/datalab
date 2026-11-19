"""Testes dos comandos do CLI."""

from __future__ import annotations

import pyarrow as pa
import pytest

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
