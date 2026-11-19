"""Configuracao e resolucao de caminhos do datalab.

Precedencia, da maior para a menor:

    argumentos do construtor > variaveis de ambiente > .env > default

O acesso ao Google vem do ADC (`gcloud auth application-default login`), nao daqui:
nenhum valor abaixo e segredo, e o .env e opcional.
"""

from __future__ import annotations

from functools import cache
from pathlib import Path
from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

GIB = 1024**3


def raiz_do_projeto(a_partir_de: Path | None = None) -> Path:
    """Sobe procurando o pyproject.toml. Se nao achar, devolve o diretorio atual.

    Existe porque depender do cwd e uma armadilha silenciosa: a extensao do marimo
    pode rodar o notebook fora da raiz do repo, quebrando caminhos relativos como
    sql/, data/ e .env.
    """
    inicio = (a_partir_de or Path(__file__)).resolve()
    if inicio.is_file():
        inicio = inicio.parent
    for pasta in (inicio, *inicio.parents):
        if (pasta / "pyproject.toml").is_file():
            return pasta
    return Path.cwd()


def caminho_do_projeto(caminho: Path | str) -> Path:
    """Resolve um caminho relativo contra a raiz do projeto; absoluto passa direto."""
    p = Path(caminho).expanduser()
    return p if p.is_absolute() else raiz_do_projeto() / p


def _resolver_env_file() -> Path:
    """Resolve o .env pela raiz do repo quando o cwd esta dentro dele (ex: notebooks/).

    Quando o cwd esta fora do repositorio (ex: pytest em tmp_path), devolve
    cwd / '.env' para nao vazar configuracao local do dono em testes isolados.
    """
    cwd = Path.cwd()
    local = cwd / ".env"
    if local.is_file():
        return local
    raiz = raiz_do_projeto()
    if cwd.resolve().is_relative_to(raiz.resolve()):
        return raiz / ".env"
    return local


class Settings(BaseSettings):
    """Configuracao efetiva do laboratorio."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8-sig",
        extra="ignore",
        case_sensitive=False,
    )

    google_cloud_project: str = "datalab-io"

    # Teto de bytes faturados, aplicado pelo Google: ele RECUSA a query antes de
    # executar e nao cobra. Nao e a mesma coisa que o teto_gb do analise.py, que e do
    # lado do cliente e opcional. 100 GiB e folgado de proposito -- no trabalho normal
    # (um dataset por vez) fica em poucos GiB e isto nunca dispara; barra so o SELECT *
    # acidental nas tabelas de centenas de GiB, como br_ms_sia (2,17 TiB).
    bigquery_maximo_bytes: int = Field(default=100 * GIB, gt=0)

    def __init__(self, **kwargs: Any) -> None:
        if "_env_file" not in kwargs:
            kwargs["_env_file"] = _resolver_env_file()
        super().__init__(**kwargs)


@cache
def settings() -> Settings:
    """Settings do processo, lido uma vez so."""
    return Settings()
