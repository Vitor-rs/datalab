"""Testes da precedencia de configuracao.

A ordem que importa e: construtor > ambiente > .env > default.
Cada teste roda num diretorio temporario para nao enxergar o .env real do repo.
"""

from __future__ import annotations

import pytest

from datalab.config import Settings

DOTENV = "GOOGLE_CLOUD_PROJECT=projeto-do-dotenv\n"


@pytest.fixture(autouse=True)
def _isolado(tmp_path, monkeypatch):
    """Roda num diretorio limpo, sem variaveis do datalab herdadas do shell."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("GOOGLE_CLOUD_PROJECT", raising=False)


def test_default_quando_nao_ha_nada():
    assert Settings().google_cloud_project == "datalab-io"


def test_dotenv_vence_o_default(tmp_path):
    (tmp_path / ".env").write_text(DOTENV, encoding="utf-8")
    assert Settings().google_cloud_project == "projeto-do-dotenv"


def test_ambiente_vence_o_dotenv(tmp_path, monkeypatch):
    (tmp_path / ".env").write_text(DOTENV, encoding="utf-8")
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "projeto-do-ambiente")
    assert Settings().google_cloud_project == "projeto-do-ambiente"


def test_construtor_vence_o_ambiente(monkeypatch):
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "projeto-do-ambiente")
    assert Settings(google_cloud_project="projeto-x").google_cloud_project == "projeto-x"


def test_env_antigo_com_chaves_removidas_nao_quebra(tmp_path):
    """O .env de antes da limpeza ainda traz segredos e campos que sairam do Settings."""
    (tmp_path / ".env").write_text(
        "DATALAB_API_KEY=x\nGOOGLE_OAUTH_CLIENT_SECRETS=y\nGOOGLE_CLOUD_LOCATION=global\n",
        encoding="utf-8",
    )
    assert Settings().google_cloud_project == "datalab-io"
