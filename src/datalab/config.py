"""Configuracao do datalab.

Precedencia, da maior para a menor:

    argumentos do construtor > variaveis de ambiente > Secret Manager > .env > default

O Secret Manager fica ACIMA do .env de proposito: ele e a fonte da verdade e o .env
e o espelho offline. Sem essa ordem um .env velho, deixado para tras numa maquina,
venceria silenciosamente a chave que voce acabou de rotacionar na nuvem.

Variaveis de ambiente continuam vencendo tudo, que e o que voce quer na hora de
depurar ou de rodar um teste com valor fixo.

Para desligar o Secret Manager (avioes, demos offline, CI sem credencial):

    DATALAB_SECRETS_BACKEND=env
"""

from __future__ import annotations

import os
from functools import cache
from typing import Any

from pydantic import Field, SecretStr
from pydantic.fields import FieldInfo
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, SettingsConfigDict

from datalab import secrets
from datalab.secrets import POR_CAMPO, PROJETO_PADRAO


def _campo_secreto(campo: str) -> Any:
    """Campo cujo valor mora no Secret Manager, com o id vindo do registro unico."""
    return Field(default=None, json_schema_extra={"secret_id": POR_CAMPO[campo].secret_id})


def secret_manager_ligado() -> bool:
    return os.environ.get("DATALAB_SECRETS_BACKEND", "auto").strip().lower() != "env"


class FonteSecretManager(PydanticBaseSettingsSource):
    """Le do Secret Manager os campos marcados com json_schema_extra={"secret_id": ...}.

    Campos nao marcados sao ignorados: config publica (projeto, regiao) nao tem por que
    custar uma chamada de rede.

    Por que nao usar a GoogleSecretManagerSettingsSource que o pydantic-settings ja
    traz: ela e uma EnvSettingsSource que casa nome de campo com nome de secret, entao
    procuraria "datalab_api_key" enquanto os secrets aqui se chamam "datalab-api-key";
    ela dispara um access_secret_version por campo do modelo, nao so pelos marcados; e
    ela levanta quando nao consegue resolver o projeto ou criar o cliente, em vez de
    degradar para o .env — que e justamente a propriedade que este laboratorio precisa
    para funcionar offline. Medido na auditoria de 03/09/2026 contra este mesmo Settings.
    """

    def __init__(
        self,
        settings_cls: type[BaseSettings],
        projeto_do_arquivo: str | None = None,
        ativa: bool = True,
    ) -> None:
        super().__init__(settings_cls)
        self._projeto_do_arquivo = projeto_do_arquivo
        self._ativa = ativa
        self._projeto = PROJETO_PADRAO

    def _resolver_projeto(self) -> str:
        """De qual projeto ler, na ordem certa.

        1. current_state: o que as fontes de prioridade MAIOR ja resolveram. E o que
           faz Settings(google_cloud_project=...) redirecionar a busca de segredos.
        2. o .env: precisa ser lido a parte porque a fonte dele roda DEPOIS desta,
           e current_state so enxerga fonte anterior.
        3. o default do projeto.
        """
        do_estado = self.current_state.get("google_cloud_project")
        if do_estado:
            return str(do_estado)
        return self._projeto_do_arquivo or PROJETO_PADRAO

    def get_field_value(self, field: FieldInfo, field_name: str) -> tuple[Any, str, bool]:
        extra = field.json_schema_extra if isinstance(field.json_schema_extra, dict) else None
        secret_id = extra.get("secret_id") if extra else None
        if not secret_id or not self._ativa:
            return None, field_name, False
        return secrets.ler(str(secret_id), self._projeto), field_name, False

    def __call__(self) -> dict[str, Any]:
        if not self._ativa:
            return {}
        self._projeto = self._resolver_projeto()
        valores: dict[str, Any] = {}
        for nome, field in self.settings_cls.model_fields.items():
            # current_state so enxerga as fontes de prioridade MAIOR (init e ambiente).
            # Se uma delas ja resolveu o campo, consultar a nuvem seria rede jogada
            # fora -- e, pior, um PermissionDenied no Secret Manager derrubaria um
            # Settings() que ja tinha o valor completo vindo do ambiente.
            if self.current_state.get(nome) is not None:
                continue
            valor, chave, _ = self.get_field_value(field, nome)
            if valor is not None:
                valores[chave] = valor
        return valores


def _projeto_no_dotenv(dotenv_settings: PydanticBaseSettingsSource) -> str | None:
    """Le do .env so o projeto, para a fonte do Secret Manager saber onde procurar.

    A fonte do .env roda DEPOIS da do Secret Manager, entao ela nao aparece no
    current_state; sem esta leitura antecipada, um projeto definido apenas no .env
    seria ignorado na hora de buscar segredo.
    """
    try:
        do_arquivo = dotenv_settings()
    except Exception:
        return None
    for chave in ("google_cloud_project", "GOOGLE_CLOUD_PROJECT"):
        valor = do_arquivo.get(chave)
        if valor:
            return str(valor)
    return None


class Settings(BaseSettings):
    """Configuracao efetiva do laboratorio."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # --- publico: mora no .env.example e no guia, nao e segredo ---
    google_cloud_project: str = PROJETO_PADRAO

    # Location do Vertex/GenAI -- NAO e a mesma coisa que bigquery_location.
    # "global" e obrigatorio, nao preferencia: southamerica-east1 so serve a familia
    # Gemini 2.5, que se aposentou em 20/10/2026. Testado contra datalab-io em 03/09/2026:
    # gemini-3.5-flash-lite, gemini-3.1-flash-lite e gemini-3.5-flash devolvem 404 em
    # southamerica-east1 e respondem em global. O dado continua no Brasil (ver
    # bigquery_location); o que sai da regiao e so a inferencia.
    google_cloud_location: str = "global"
    google_cloud_project_number: str | None = None
    bigquery_location: str = "southamerica-east1"

    # Teto de bytes faturados, aplicado pelo Google: ele RECUSA a query antes de
    # executar e nao cobra. Nao e a mesma coisa que o teto_gb do analise.py, que e do
    # lado do cliente e opcional. 100 GiB e folgado de proposito -- no trabalho normal
    # (um dataset por vez) fica em poucos GiB e isto nunca dispara; barra so o SELECT *
    # acidental nas tabelas de centenas de GiB, como br_ms_sia (2,17 TiB). O prefixo
    # br_inep inteiro, com ENEM e SAEB, soma ~147 GiB e seria barrado -- de proposito.
    bigquery_maximo_bytes: int = 100 * 1024**3
    datalab_service_account: str | None = None

    # Vertex usa ADC; a Gemini Developer API exigiria chave. Por isso o default e Vertex.
    google_genai_use_vertexai: bool = True

    # --- segredo: Secret Manager, com o .env como espelho offline ---
    datalab_api_key: SecretStr | None = _campo_secreto("datalab_api_key")
    oauth_client_secrets_json: SecretStr | None = _campo_secreto("oauth_client_secrets_json")

    # Caminho local do client_secret*.json, quando voce prefere o arquivo ao segredo.
    google_oauth_client_secrets: str | None = None

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        fonte_sm = FonteSecretManager(
            settings_cls,
            projeto_do_arquivo=_projeto_no_dotenv(dotenv_settings),
            ativa=secret_manager_ligado(),
        )
        return (init_settings, env_settings, fonte_sm, dotenv_settings, file_secret_settings)


@cache
def settings() -> Settings:
    """Settings do processo, lido uma vez so."""
    return Settings()
