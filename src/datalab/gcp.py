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
