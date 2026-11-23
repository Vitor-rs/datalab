"""Clientes do Google Cloud, todos autenticados por ADC.

Nenhuma chave de API aqui: `gcloud auth application-default login` basta. Ver
docs/guide.md, secoes "Começando" e "Segredos e chaves de API entre dois PCs".
"""

from __future__ import annotations

import os
from functools import cache
from pathlib import Path
from typing import Any

from datalab.config import Settings, settings


def _arquivo_adc() -> Path:
    """Onde o `gcloud auth application-default login` grava a credencial."""
    if config := os.environ.get("CLOUDSDK_CONFIG"):
        return Path(config) / "application_default_credentials.json"
    if os.name == "nt":
        appdata = os.environ.get("APPDATA")
        raiz = Path(appdata) if appdata else Path.home() / "AppData" / "Roaming"
    else:
        raiz = Path.home() / ".config"
    return raiz / "gcloud" / "application_default_credentials.json"


@cache
def credencial() -> Any:
    """Credencial ADC do processo, lida uma vez so.

    Sem `credentials=`, cada cliente do Google chama `google.auth.default()`, e com ADC de
    usuario isso abre um subprocesso `gcloud` so para descobrir o projeto -- que aqui ja
    vem do Settings. Medido: ~7,6 s POR CLIENTE; lendo o arquivo direto, 0,001 s.

    `google.auth.load_credentials_from_file` faria o mesmo, mas esta deprecated. Service
    account, ou ADC de outro tipo, segue o caminho normal do `google.auth.default()`.

    Trocou de conta com o processo aberto (notebook)? Reinicie: a credencial fica em cache.
    """
    import google.auth
    from google.oauth2.credentials import Credentials

    arquivo = _arquivo_adc()
    if not os.environ.get("GOOGLE_APPLICATION_CREDENTIALS") and arquivo.is_file():
        try:
            return Credentials.from_authorized_user_file(str(arquivo))
        except ValueError:  # o arquivo e de outro tipo de ADC
            pass
    return google.auth.default()[0]


def cliente_bigquery(s: Settings | None = None, location: str | None = None) -> Any:
    """Cliente BigQuery por ADC. Sem regiao fixa, de proposito.

    Fixar location=southamerica-east1 aqui impedia consultar qualquer dataset
    publico: bigquery-public-data e basedosdados vivem na multirregiao US, e um job
    preso numa regiao nao enxerga tabela de outra. Pior, o BigQuery reporta isso como
    Forbidden "or perhaps it does not exist", que parece falta de permissao e manda
    voce cacar IAM a toa. Medido: com southamerica-east1 da Forbidden, com US e com
    None responde.

    Sem location, o BigQuery infere a regiao das tabelas referenciadas -- que e o que
    se quer ao consultar. Passe location explicitamente ao CRIAR dataset seu.
    """
    from google.cloud import bigquery

    s = s or settings()
    return bigquery.Client(
        project=s.google_cloud_project,
        credentials=credencial(),
        location=location,
        default_query_job_config=bigquery.QueryJobConfig(
            maximum_bytes_billed=s.bigquery_maximo_bytes
        ),
    )
