"""Clientes do Google Cloud, todos autenticados por ADC.

Nenhuma chave de API aqui: `gcloud auth application-default login` basta para
BigQuery, Storage e Vertex AI. Ver README, secao "Chaves de API".
"""

from __future__ import annotations

from typing import Any

from datalab.config import Settings, settings


def cliente_bigquery(s: Settings | None = None) -> Any:
    from google.cloud import bigquery

    s = s or settings()
    return bigquery.Client(project=s.google_cloud_project, location=s.bigquery_location)


def cliente_storage(s: Settings | None = None) -> Any:
    from google.cloud import storage

    s = s or settings()
    return storage.Client(project=s.google_cloud_project)


def cliente_genai(s: Settings | None = None) -> Any:
    """Cliente Gemini apontado para o Vertex AI, autenticado por ADC.

    Com vertexai=True o SDK chama google.auth.default() e ignora chave de API.
    """
    from google import genai

    s = s or settings()
    if not s.google_genai_use_vertexai:
        raise RuntimeError(
            "google_genai_use_vertexai=False exige uma chave da Gemini Developer API.\n"
            "Este projeto usa Vertex AI com ADC; deixe a flag em True."
        )
    # enterprise= e o nome atual do parametro; vertexai= continua funcionando, mas o
    # proprio SDK o documenta como "Legacy flag for enterprise" (google/genai/client.py).
    return genai.Client(
        enterprise=True,
        project=s.google_cloud_project,
        location=s.google_cloud_location,
    )


def fluxo_oauth(scopes: list[str], s: Settings | None = None) -> Any:
    """Monta o fluxo OAuth de usuario direto do Secret Manager, sem passar por disco.

    A doc do Secret Manager pede para evitar entregar segredo a aplicacao pelo sistema
    de arquivos. A API classica (`from_client_secrets_file`) obrigaria a um caminho;
    `from_client_config` aceita o dict, entao o JSON do cliente vai do Secret Manager
    para a memoria e nada e escrito. O arquivo em .secrets/ que o `secrets pull` gera
    existe so para ferramenta de terceiro que insista em caminho.

    Devolve o fluxo CONFIGURADO, nao autenticado: quem chama roda
    `flow.run_local_server(port=0)`, que abre o navegador. Autenticar e ato do usuario,
    nao efeito colateral de montar um objeto.

        from datalab.gcp import fluxo_oauth

        fluxo = fluxo_oauth(["https://www.googleapis.com/auth/drive.readonly"])
        credenciais = fluxo.run_local_server(port=0)
    """
    import json

    from google_auth_oauthlib.flow import InstalledAppFlow

    s = s or settings()
    bruto = s.oauth_client_secrets_json
    if bruto is None:
        raise RuntimeError(
            "o JSON do cliente OAuth nao esta disponivel.\n"
            "Rode: uv run datalab secrets pull   (ou confira `datalab config`)"
        )
    return InstalledAppFlow.from_client_config(json.loads(bruto.get_secret_value()), scopes)
