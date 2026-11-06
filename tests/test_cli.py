"""Testes dos comandos do CLI.

Foco no `pull`, que escreve arquivo: e o unico comando capaz de destruir dado local.
"""

from __future__ import annotations

import pytest

from datalab import secrets
from datalab.cli import main

ENV_COM_SEGREDO = "DATALAB_API_KEY=unica-copia-desta-chave\nGOOGLE_CLOUD_PROJECT=datalab-io\n"
NUVEM_CHEIA = {"datalab-api-key": "da-nuvem", "datalab-oauth-client": '{"installed": {}}'}


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """Um diretorio de trabalho limpo, com a fonte do Secret Manager desligada."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DATALAB_SECRETS_BACKEND", "env")
    return tmp_path


def _nuvem(monkeypatch, conteudo: dict[str, str | None]):
    monkeypatch.setattr(secrets, "ler", lambda sid, projeto, versao="latest": conteudo.get(sid))


def test_pull_offline_nao_destroi_o_env_local(repo, monkeypatch, capsys):
    """O bug que a revisao pegou: ler e escrever no mesmo laco.

    ler() devolve None tanto para "nao existe" quanto para "sem rede". Escrevendo
    durante o laco, um pull offline gravava um .env sem segredo nenhum por cima do
    bom -- e podia ser a unica copia da chave.
    """
    (repo / ".env").write_text(ENV_COM_SEGREDO, encoding="utf-8")
    _nuvem(monkeypatch, {})  # offline: tudo None

    codigo = main(["secrets", "pull", "--force"])

    assert codigo == 1
    assert (repo / ".env").read_text(encoding="utf-8") == ENV_COM_SEGREDO, "o .env foi mexido"
    assert not (repo / ".env.bak").exists(), "nem devia ter chegado a fazer backup"
    assert "abortado" in capsys.readouterr().err


def test_pull_parcial_escreve_mesmo_faltando(repo, monkeypatch):
    """A saida explicita, para quando a ausencia e legitima."""
    (repo / ".env").write_text(ENV_COM_SEGREDO, encoding="utf-8")
    _nuvem(monkeypatch, {"datalab-api-key": "da-nuvem"})  # falta o oauth

    assert main(["secrets", "pull", "--force", "--parcial"]) == 0
    escrito = (repo / ".env").read_text(encoding="utf-8")
    assert "DATALAB_API_KEY=da-nuvem" in escrito
    assert "# OAUTH_CLIENT_SECRETS_JSON=" in escrito, "a ausencia tem que ficar registrada"


def test_pull_nao_sobrescreve_backup_anterior(repo, monkeypatch):
    """Dois pulls seguidos apagavam a copia de seguranca do primeiro."""
    (repo / ".env").write_text(ENV_COM_SEGREDO, encoding="utf-8")
    _nuvem(monkeypatch, NUVEM_CHEIA)

    assert main(["secrets", "pull", "--force"]) == 0
    assert main(["secrets", "pull", "--force"]) == 0

    assert (repo / ".env.bak").read_text(encoding="utf-8") == ENV_COM_SEGREDO
    assert (repo / ".env.bak.1").exists(), "o segundo backup precisa de nome proprio"


def test_pull_materializa_o_cliente_oauth_em_secrets(repo, monkeypatch):
    _nuvem(monkeypatch, NUVEM_CHEIA)

    assert main(["secrets", "pull"]) == 0

    destino = repo / ".secrets" / "oauth_client.json"
    assert destino.exists(), "o JSON do cliente tem que sair em .secrets/"
    assert not (repo / "docs" / "oauth_client.json").exists(), "nao pode voltar para docs/"
    assert "GOOGLE_OAUTH_CLIENT_SECRETS=.secrets/oauth_client.json" in (repo / ".env").read_text(
        encoding="utf-8"
    )


def test_pull_sem_force_recusa_env_existente(repo, monkeypatch, capsys):
    (repo / ".env").write_text(ENV_COM_SEGREDO, encoding="utf-8")
    _nuvem(monkeypatch, NUVEM_CHEIA)

    assert main(["secrets", "pull"]) == 1
    assert (repo / ".env").read_text(encoding="utf-8") == ENV_COM_SEGREDO
    assert "--force" in capsys.readouterr().err


def test_push_dry_run_nao_escreve_na_nuvem(repo, monkeypatch, capsys):
    (repo / ".env").write_text(ENV_COM_SEGREDO, encoding="utf-8")

    def explode(*args, **kwargs):
        raise AssertionError("dry-run nao pode escrever")

    monkeypatch.setattr(secrets, "escrever", explode)

    assert main(["secrets", "push", "--dry-run"]) == 0
    assert "enviaria" in capsys.readouterr().out


def test_push_usa_ambiente_antes_do_dotenv(repo, monkeypatch):
    """O `.env` nao pode vencer a variavel exportada na hora de subir para a nuvem.

    A ordem errada (dotenv primeiro) fazia o push gravar no Secret Manager o valor
    velho do arquivo -- e, a partir daí, ele venceria o ambiente em toda maquina.
    """
    from datalab.cli import _valor_para_push
    from datalab.config import Settings
    from datalab.secrets import POR_CAMPO

    (repo / ".env").write_text("DATALAB_API_KEY=valor-velho-do-dotenv\n", encoding="utf-8")
    monkeypatch.setenv("DATALAB_API_KEY", "valor-do-ambiente")
    do_env = {"DATALAB_API_KEY": "valor-velho-do-dotenv"}

    valor = _valor_para_push(POR_CAMPO["datalab_api_key"], do_env, Settings())

    assert valor == "valor-do-ambiente"


def test_permissao_negada_vira_mensagem_e_nao_traceback(tmp_path, monkeypatch, capsys):
    """O `check` existe para diagnosticar; nao pode morrer com traceback cru."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DATALAB_SECRETS_BACKEND", raising=False)
    from google.api_core import exceptions as gexc

    def negado(*args, **kwargs):
        raise gexc.PermissionDenied("sem secretAccessor")

    monkeypatch.setattr(secrets, "ler", negado)

    codigo = main(["config"])

    assert codigo == 1
    erro = capsys.readouterr().err
    assert "PermissionDenied" in erro
    assert "secretAccessor" in erro


def test_sql_com_arquivo(tmp_path, monkeypatch, capsys):
    """`datalab sql -f sql/x.sql` roda a consulta versionada."""
    from datalab import analise

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DATALAB_SECRETS_BACKEND", "env")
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
    monkeypatch.setenv("DATALAB_SECRETS_BACKEND", "env")

    assert main(["sql"]) == 1
    assert "-f" in capsys.readouterr().err
