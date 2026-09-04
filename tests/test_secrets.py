"""Testes do registro de segredos e do acesso ao Secret Manager.

Nenhum teste toca a rede: o cliente e sempre dublado.
"""

from __future__ import annotations

import pytest

from datalab import secrets
from datalab.config import Settings
from datalab.secrets import SEGREDOS


@pytest.fixture(autouse=True)
def _cache_limpo():
    secrets.limpar_cache()
    yield
    secrets.limpar_cache()


def test_registro_bate_com_os_campos_do_settings():
    """Cada segredo do registro tem um campo em Settings marcado com o mesmo secret_id.

    E o teste que pega a deriva: renomear um campo sem atualizar o registro
    faria o Secret Manager ser consultado por um campo que nao existe mais.
    """
    campos = Settings.model_fields
    for seg in SEGREDOS:
        assert seg.campo in campos, f"{seg.campo} nao e campo de Settings"
        extra = campos[seg.campo].json_schema_extra
        assert isinstance(extra, dict)
        assert extra.get("secret_id") == seg.secret_id


def test_secret_ids_sao_unicos():
    ids = [seg.secret_id for seg in SEGREDOS]
    assert len(ids) == len(set(ids))


def test_chave_env_e_o_campo_em_maiuscula():
    for seg in SEGREDOS:
        assert seg.chave_env == seg.campo.upper()


def test_ler_devolve_none_quando_o_cliente_falha(monkeypatch):
    def explode():
        raise OSError("sem rede")

    monkeypatch.setattr(secrets, "_cliente", explode)
    assert secrets.ler("datalab-api-key", "projeto-x") is None


def test_erro_inesperado_sobe_em_vez_de_virar_none(monkeypatch):
    """Falha de rede vira None; bug de programacao tem que estourar."""

    def explode():
        raise ValueError("isto e bug, nao falta de rede")

    monkeypatch.setattr(secrets, "_cliente", explode)
    with pytest.raises(ValueError):
        secrets.ler("datalab-api-key", "projeto-x")


def test_cache_guarda_acerto_e_nao_guarda_falha(monkeypatch):
    """Uma queda de rede nao pode envenenar o processo com um None permanente."""
    chamadas = {"n": 0}

    def falhando():
        raise OSError("sem rede")

    monkeypatch.setattr(secrets, "_cliente", falhando)
    assert secrets.ler("s", "p") is None

    monkeypatch.setattr(secrets, "_cliente", _cliente_falso(b"valor-real", chamadas))
    assert secrets.ler("s", "p") == "valor-real"
    assert secrets.ler("s", "p") == "valor-real"
    assert chamadas["n"] == 1, "a segunda leitura devia sair do cache"


def _cliente_falso(dados: bytes, chamadas: dict | None = None, crc: int | None = None):
    """Dubla o cliente com um payload que carrega CRC32C coerente, como o real."""
    import google_crc32c

    if crc is None:
        c = google_crc32c.Checksum()
        c.update(dados)
        crc = int(c.hexdigest(), 16)

    class _Payload:
        def __init__(self):
            self.data = dados
            self.data_crc32c = crc

    class _Resposta:
        def __init__(self):
            self.payload = _Payload()

    class _Cliente:
        def access_secret_version(self, request):
            if chamadas is not None:
                chamadas["n"] = chamadas.get("n", 0) + 1
            return _Resposta()

    return _Cliente


def _erro_google(nome: str):
    from google.api_core import exceptions as gexc

    return getattr(gexc, nome)


def test_permissao_negada_sobe_em_vez_de_cair_para_o_dotenv(monkeypatch):
    """O achado grave da auditoria: PermissionDenied e subclasse de GoogleAPIError.

    Engolir isso faria o .env velho vencer exatamente quando a nuvem parou de responder
    — o cenario que a precedencia existe para evitar.
    """
    negado = _erro_google("PermissionDenied")

    class _Cliente:
        def access_secret_version(self, request):
            raise negado("sem secretAccessor")

    monkeypatch.setattr(secrets, "_cliente", _Cliente)
    with pytest.raises(negado):
        secrets.ler("datalab-api-key", "projeto-x")


def test_versao_desabilitada_sobe(monkeypatch):
    """latest aponta para o maior numero de versao; desabilitar o topo quebra o alias."""
    falha = _erro_google("FailedPrecondition")

    class _Cliente:
        def access_secret_version(self, request):
            raise falha("version is in DISABLED state")

    monkeypatch.setattr(secrets, "_cliente", _Cliente)
    with pytest.raises(falha):
        secrets.ler("datalab-api-key", "projeto-x")


def test_secret_inexistente_devolve_none(monkeypatch):
    """Ausencia e legitima: antes do primeiro push nao ha nada na nuvem."""
    nao_achou = _erro_google("NotFound")

    class _Cliente:
        def access_secret_version(self, request):
            raise nao_achou("secret nao existe")

    monkeypatch.setattr(secrets, "_cliente", _Cliente)
    assert secrets.ler("datalab-api-key", "projeto-x") is None


def test_servico_fora_do_ar_devolve_none(monkeypatch):
    indisponivel = _erro_google("ServiceUnavailable")

    class _Cliente:
        def access_secret_version(self, request):
            raise indisponivel("503")

    monkeypatch.setattr(secrets, "_cliente", _Cliente)
    assert secrets.ler("datalab-api-key", "projeto-x") is None


def test_checksum_divergente_levanta(monkeypatch):
    """Corrupcao nao pode virar arquivo em disco via secrets pull."""
    monkeypatch.setattr(secrets, "_cliente", _cliente_falso(b"valor-real", crc=12345))
    with pytest.raises(ValueError, match="corrompido"):
        secrets.ler("datalab-api-key", "projeto-x")
