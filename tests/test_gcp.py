"""Testes dos clientes do Google Cloud.

Nada de rede: o fluxo OAuth e montado a partir de um Settings construido na mao.
"""

from __future__ import annotations

import json

import pytest
from pydantic import SecretStr

from datalab.config import Settings
from datalab.gcp import fluxo_oauth
from datalab.secrets import SEGREDOS

CLIENTE_FALSO = {
    "installed": {
        "client_id": "abc.apps.googleusercontent.com",
        "client_secret": "s3cr3t",
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "redirect_uris": ["http://localhost"],
    }
}
ESCOPO = ["https://www.googleapis.com/auth/drive.readonly"]


def test_fluxo_oauth_sai_do_segredo_sem_tocar_disco(tmp_path, monkeypatch):
    """O JSON vai do Secret Manager direto para a memoria.

    A doc do Secret Manager pede para nao entregar segredo pelo sistema de arquivos;
    from_client_config aceita dict, entao nao ha caminho envolvido. O chdir para um
    diretorio vazio garante que nenhum arquivo local esta sendo lido por acidente.
    """
    monkeypatch.chdir(tmp_path)
    # A fonte do Secret Manager varre todo campo marcado, mesmo os que o construtor ja
    # resolveu -- sem desligar, este teste sairia buscando datalab-api-key na nuvem.
    monkeypatch.setenv("DATALAB_SECRETS_BACKEND", "env")
    s = Settings(oauth_client_secrets_json=SecretStr(json.dumps(CLIENTE_FALSO)))

    fluxo = fluxo_oauth(ESCOPO, s)

    assert fluxo.client_config["client_id"] == "abc.apps.googleusercontent.com"
    assert fluxo.oauth2session.scope == ESCOPO
    assert not list(tmp_path.iterdir()), "nao pode ter escrito nada em disco"


def test_fluxo_oauth_sem_segredo_da_erro_acionavel(tmp_path, monkeypatch):
    """Falta de credencial tem que dizer o que fazer, nao estourar um AttributeError.

    Roda num diretorio vazio: aqui nao ha `.env` com GOOGLE_OAUTH_CLIENT_SECRETS nem
    arquivo local, entao a mensagem tem que apontar o caminho de conserto.
    """
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DATALAB_SECRETS_BACKEND", "env")
    s = Settings(oauth_client_secrets_json=None, google_oauth_client_secrets=None)

    with pytest.raises(RuntimeError, match="secrets pull"):
        fluxo_oauth(ESCOPO, s)


def test_fluxo_oauth_cai_para_o_arquivo_quando_o_segredo_falta(tmp_path, monkeypatch):
    """O campo `google_oauth_client_secrets` existia mas era ignorado pelo fluxo.

    Offline (ou com backend=env) o JSON do arquivo tem que servir -- e a mensagem de
    erro antiga mandava rodar `secrets pull` mesmo com o arquivo ja materializado.
    """
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DATALAB_SECRETS_BACKEND", "env")
    caminho = tmp_path / "oauth_client.json"
    caminho.write_text(json.dumps(CLIENTE_FALSO), encoding="utf-8")
    s = Settings(oauth_client_secrets_json=None, google_oauth_client_secrets=str(caminho))

    fluxo = fluxo_oauth(ESCOPO, s)

    assert fluxo.client_config["client_id"] == "abc.apps.googleusercontent.com"


def test_fluxo_oauth_arquivo_inexistente_explica(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DATALAB_SECRETS_BACKEND", "env")
    s = Settings(
        oauth_client_secrets_json=None,
        google_oauth_client_secrets=str(tmp_path / "nao-existe.json"),
    )

    with pytest.raises(RuntimeError, match="nao consegui ler"):
        fluxo_oauth(ESCOPO, s)


def test_credencial_materializada_nao_mora_em_docs():
    """docs/ e pasta de print e rascunho; uma faxina la nao pode derrubar credencial."""
    for seg in SEGREDOS:
        if seg.arquivo:
            assert seg.arquivo.startswith(".secrets/"), seg.arquivo
