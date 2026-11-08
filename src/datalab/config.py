"""Configuracao do datalab.

Precedencia, da maior para a menor:

    argumentos do construtor > variaveis de ambiente > .env > default

O acesso ao Google vem do ADC (`gcloud auth application-default login`), nao daqui:
nenhum valor abaixo e segredo, e o .env e opcional.
"""

from __future__ import annotations

from functools import cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuracao efetiva do laboratorio."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    google_cloud_project: str = "datalab-io"

    # Teto de bytes faturados, aplicado pelo Google: ele RECUSA a query antes de
    # executar e nao cobra. Nao e a mesma coisa que o teto_gb do analise.py, que e do
    # lado do cliente e opcional. 100 GiB e folgado de proposito -- no trabalho normal
    # (um dataset por vez) fica em poucos GiB e isto nunca dispara; barra so o SELECT *
    # acidental nas tabelas de centenas de GiB, como br_ms_sia (2,17 TiB). O prefixo
    # br_inep inteiro, com ENEM e SAEB, soma ~147 GiB e seria barrado -- de proposito.
    bigquery_maximo_bytes: int = 100 * 1024**3


@cache
def settings() -> Settings:
    """Settings do processo, lido uma vez so."""
    return Settings()
