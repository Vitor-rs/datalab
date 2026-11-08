"""Testes dos comandos do CLI."""

from __future__ import annotations

from datalab.cli import main


def test_config_mostra_o_projeto(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "projeto-x")

    assert main(["config"]) == 0
    assert "projeto-x" in capsys.readouterr().out


def test_check_sem_credencial_falha_com_mensagem(tmp_path, monkeypatch, capsys):
    """O `check` existe para diagnosticar; nao pode morrer com traceback cru."""
    from datalab import gcp

    def sem_adc():
        raise RuntimeError("sem ADC nesta maquina")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(gcp, "credencial", sem_adc)

    assert main(["check"]) == 1
    assert "FALHA ADC" in capsys.readouterr().out


def test_sql_com_arquivo(tmp_path, monkeypatch, capsys):
    """`datalab sql -f sql/x.sql` roda a consulta versionada."""
    from datalab import analise

    monkeypatch.chdir(tmp_path)
    alvo = tmp_path / "consulta.sql"
    alvo.write_text("SELECT 1\n", encoding="utf-8")

    import pyarrow as pa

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


def test_sql_sem_query_nem_arquivo_orienta(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    assert main(["sql"]) == 1
    assert "-f" in capsys.readouterr().err
