"""Testes da precedencia de configuracao.

A ordem que importa e: ambiente > Secret Manager > .env > default.
Cada teste roda num diretorio temporario para nao enxergar o .env real do repo.
"""

from __future__ import annotations

import pytest

from datalab import secrets
from datalab.config import FonteSecretManager, Settings, secret_manager_ligado

DOTENV = "DATALAB_API_KEY=veio-do-dotenv\nGOOGLE_CLOUD_PROJECT=projeto-do-dotenv\n"


@pytest.fixture(autouse=True)
def _isolado(tmp_path, monkeypatch):
    """Roda num diretorio limpo, sem variaveis do datalab herdadas do shell."""
    monkeypatch.chdir(tmp_path)
    for chave in ("DATALAB_API_KEY", "GOOGLE_CLOUD_PROJECT", "DATALAB_SECRETS_BACKEND"):
        monkeypatch.delenv(chave, raising=False)
    secrets.limpar_cache()
    yield
    secrets.limpar_cache()


def _secret_manager_devolve(monkeypatch, valor: str | None):
    monkeypatch.setattr(secrets, "ler", lambda *a, **k: valor)


def test_default_quando_nao_ha_nada(monkeypatch):
    _secret_manager_devolve(monkeypatch, None)
    s = Settings()
    assert s.datalab_api_key is None
    assert s.google_cloud_project == "datalab-io"
    # global, nao southamerica-east1: Sao Paulo nao serve Gemini 3.x (ver config.py)
    assert s.google_cloud_location == "global"
    assert s.bigquery_location == "southamerica-east1"


def test_dotenv_quando_o_secret_manager_esta_mudo(tmp_path, monkeypatch):
    (tmp_path / ".env").write_text(DOTENV, encoding="utf-8")
    _secret_manager_devolve(monkeypatch, None)
    s = Settings()
    assert s.datalab_api_key.get_secret_value() == "veio-do-dotenv"


def test_secret_manager_vence_o_dotenv(tmp_path, monkeypatch):
    """O ponto central do desenho: um .env velho nao pode vencer a nuvem."""
    (tmp_path / ".env").write_text(DOTENV, encoding="utf-8")
    _secret_manager_devolve(monkeypatch, "veio-do-secret-manager")
    s = Settings()
    assert s.datalab_api_key.get_secret_value() == "veio-do-secret-manager"


def test_ambiente_vence_o_secret_manager(tmp_path, monkeypatch):
    (tmp_path / ".env").write_text(DOTENV, encoding="utf-8")
    _secret_manager_devolve(monkeypatch, "veio-do-secret-manager")
    monkeypatch.setenv("DATALAB_API_KEY", "veio-do-ambiente")
    s = Settings()
    assert s.datalab_api_key.get_secret_value() == "veio-do-ambiente"


def test_backend_env_desliga_o_secret_manager(tmp_path, monkeypatch):
    (tmp_path / ".env").write_text(DOTENV, encoding="utf-8")
    monkeypatch.setenv("DATALAB_SECRETS_BACKEND", "env")

    def nao_deveria_ser_chamado(*a, **k):
        raise AssertionError("o Secret Manager foi consultado com backend=env")

    monkeypatch.setattr(secrets, "ler", nao_deveria_ser_chamado)
    assert secret_manager_ligado() is False
    assert Settings().datalab_api_key.get_secret_value() == "veio-do-dotenv"


def test_fonte_so_le_campos_marcados(monkeypatch):
    """Config publica (projeto, regiao) nao pode custar uma chamada de rede."""
    pedidos = []

    def espiao(secret_id, projeto, versao="latest"):
        pedidos.append(secret_id)
        return None

    monkeypatch.setattr(secrets, "ler", espiao)
    FonteSecretManager(Settings, projeto_do_arquivo="datalab-io")()

    assert set(pedidos) == {"datalab-api-key", "datalab-oauth-client"}


def test_ambiente_completo_nao_consulta_o_secret_manager(monkeypatch):
    """Se o ambiente resolveu os dois campos, nao ha razao para ir a rede.

    O bug era concreto: um `DATALAB_API_KEY` exportado vencia o valor final, mas o
    `Settings()` ainda buscava no Secret Manager -- e um PermissionDenied ali derrubava
    uma configuracao que ja estava completa.
    """
    pedidos = []

    def espiao(secret_id, projeto="datalab-io", versao="latest"):
        pedidos.append(secret_id)
        return None

    monkeypatch.setattr(secrets, "ler", espiao)
    monkeypatch.setenv("DATALAB_API_KEY", "do-ambiente")
    monkeypatch.setenv("OAUTH_CLIENT_SECRETS_JSON", '{"installed": {}}')

    s = Settings()

    assert s.datalab_api_key.get_secret_value() == "do-ambiente"
    assert pedidos == [], "nenhuma chamada ao Secret Manager era necessaria"


def test_ambiente_em_um_campo_consulta_so_o_outro(monkeypatch):
    pedidos = []

    def espiao(secret_id, projeto="datalab-io", versao="latest"):
        pedidos.append(secret_id)
        return None

    monkeypatch.setattr(secrets, "ler", espiao)
    monkeypatch.setenv("DATALAB_API_KEY", "do-ambiente")

    Settings()

    assert pedidos == ["datalab-oauth-client"]


def test_projeto_do_dotenv_orienta_a_busca_de_segredos(tmp_path, monkeypatch):
    """Ovo e galinha: o projeto sai do .env antes de o Settings existir."""
    (tmp_path / ".env").write_text("GOOGLE_CLOUD_PROJECT=outro-projeto\n", encoding="utf-8")
    vistos = []

    def espiao(secret_id, projeto, versao="latest"):
        vistos.append(projeto)
        return None

    monkeypatch.setattr(secrets, "ler", espiao)
    Settings()
    assert vistos and set(vistos) == {"outro-projeto"}


def test_projeto_do_construtor_redireciona_a_busca(monkeypatch):
    """Settings(google_cloud_project=...) tem que mudar onde os segredos sao buscados.

    Sai do current_state, que so existe porque a fonte de init roda antes desta.
    """
    vistos = []

    def espiao(secret_id, projeto, versao="latest"):
        vistos.append(projeto)
        return None

    monkeypatch.setattr(secrets, "ler", espiao)
    Settings(google_cloud_project="projeto-do-construtor")
    assert vistos and set(vistos) == {"projeto-do-construtor"}


def test_dotenv_entende_semantica_de_shell(tmp_path):
    """Os dois casos que a auditoria reproduziu contra o parser caseiro antigo.

    O pydantic-settings delega ao python-dotenv; o CLI precisa enxergar o mesmo
    arquivo que o Settings, senao `secrets push` sobe valor sujo ou pula o segredo.
    """
    from datalab.cli import _ler_dotenv

    alvo = tmp_path / ".env"
    alvo.write_text(
        "export DATALAB_API_KEY=chave-com-export\n"
        "BIGQUERY_LOCATION=southamerica-east1  # nao faz parte do valor\n"
        'GOOGLE_CLOUD_PROJECT="com-aspas"\n',
        encoding="utf-8",
    )
    lido = _ler_dotenv(alvo)

    assert lido["DATALAB_API_KEY"] == "chave-com-export", "export nao pode virar parte da chave"
    assert lido["BIGQUERY_LOCATION"] == "southamerica-east1", "comentario nao entra no valor"
    assert lido["GOOGLE_CLOUD_PROJECT"] == "com-aspas", "aspas nao entram no valor"


def test_dotenv_bate_com_o_que_o_settings_enxerga(tmp_path, monkeypatch):
    """A propriedade que importa: CLI e Settings leem o MESMO arquivo do mesmo jeito."""
    from datalab.cli import _ler_dotenv

    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text("export DATALAB_API_KEY=via-export\n", encoding="utf-8")
    monkeypatch.setenv("DATALAB_SECRETS_BACKEND", "env")

    do_cli = _ler_dotenv()["DATALAB_API_KEY"]
    do_settings = Settings().datalab_api_key.get_secret_value()
    assert do_cli == do_settings == "via-export"
