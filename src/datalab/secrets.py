"""Segredos do datalab no Google Secret Manager.

O Secret Manager e a fonte da verdade; o .env local e so o espelho offline.
Como o ADC ja funciona em toda maquina onde voce roda `gcloud auth application-default
login`, nao existe segredo-raiz para transportar: a leitura se autentica sozinha.

    uv run datalab secrets push    # .env  -> Secret Manager
    uv run datalab secrets pull    # Secret Manager -> .env
    uv run datalab secrets list    # o que existe la, com as versoes

Ausencia e indisponibilidade degradam em silencio: sem rede, sem a lib instalada ou
com o segredo ainda inexistente, `ler()` devolve None e quem chamou cai no .env.
Configuracao errada NAO degrada: permissao negada, versao do topo desabilitada e
credencial invalida sobem. Cair calado nesses casos faria um .env velho vencer
justamente quando a leitura da nuvem quebrou -- ver `_erros_transitorios`.
"""

from __future__ import annotations

from dataclasses import dataclass

PROJETO_PADRAO = "datalab-io"

_ERRO_IMPORT = (
    "google-cloud-secret-manager nao esta instalado.\n"
    "Rode: uv sync   (a dependencia ja esta no pyproject)"
)


@dataclass(frozen=True)
class SegredoGerenciado:
    """Um segredo que viaja entre maquinas pelo Secret Manager.

    campo     nome do campo em Settings (e, em maiuscula, a chave no .env)
    secret_id nome do secret no Secret Manager
    arquivo   quando preenchido, `pull` tambem grava o valor neste caminho
    """

    campo: str
    secret_id: str
    descricao: str
    arquivo: str | None = None

    @property
    def chave_env(self) -> str:
        return self.campo.upper()


SEGREDOS: tuple[SegredoGerenciado, ...] = (
    SegredoGerenciado(
        campo="datalab_api_key",
        secret_id="datalab-api-key",
        descricao="Chave de API das APIs de ferramentas (Drive, Sheets, Storage)",
    ),
    SegredoGerenciado(
        campo="oauth_client_secrets_json",
        secret_id="datalab-oauth-client",
        descricao="Conteudo do client_secret*.json do cliente OAuth Desktop",
        arquivo=".secrets/oauth_client.json",
    ),
)

POR_CAMPO = {s.campo: s for s in SEGREDOS}


def _cliente():
    try:
        from google.cloud import secretmanager
    except ImportError as exc:  # pragma: no cover - depende da dependencia opcional
        raise ImportError(_ERRO_IMPORT) from exc
    return secretmanager.SecretManagerServiceClient()


def _erros_transitorios() -> tuple[type[BaseException], ...]:
    """Falhas que significam "sem Secret Manager AGORA": offline, sem credencial, fora do ar.

    So estas autorizam cair para o .env em silencio. A tentacao e capturar
    GoogleAPIError inteiro, mas PermissionDenied, FailedPrecondition (versao do topo
    desabilitada) e Unauthenticated sao subclasses dele — engoli-las faria o .env velho
    vencer justamente quando a leitura da nuvem quebrou, que e o cenario que este
    desenho existe para evitar. Ver o docstring de config.py.
    """
    erros: list[type[BaseException]] = [ImportError, OSError]
    try:
        from google.api_core import exceptions as gexc

        erros += [
            gexc.ServiceUnavailable,
            gexc.DeadlineExceeded,
            gexc.TooManyRequests,
            gexc.RetryError,
        ]
    except ImportError:  # pragma: no cover
        pass
    try:
        from google.auth import exceptions as aexc

        erros += [aexc.DefaultCredentialsError, aexc.TransportError]
    except ImportError:  # pragma: no cover
        pass
    return tuple(erros)


def _erros_de_ausencia() -> tuple[type[BaseException], ...]:
    """Segredo que nao existe e ausencia de valor, nao falha: vale cair para o .env."""
    try:
        from google.api_core import exceptions as gexc

        return (gexc.NotFound,)
    except ImportError:  # pragma: no cover
        return ()


def _conferir_checksum(dados: bytes, esperado: int, secret_id: str) -> None:
    """Confere o CRC32C que o Secret Manager manda junto do payload.

    O sample oficial em Python faz esta checagem. Aqui ela pesa mais que o normal:
    `secrets pull` grava o valor lido em disco (.env e .secrets/), entao
    um byte trocado viraria arquivo persistente e passaria a ser a verdade local.
    Corrupcao nao e "sem Secret Manager agora" — por isso levanta, nao devolve None.
    """
    if not esperado:  # o campo e opcional no proto; ausente vem como 0
        return
    import google_crc32c

    checksum = google_crc32c.Checksum()
    checksum.update(dados)
    if int(checksum.hexdigest(), 16) != esperado:
        raise ValueError(f"payload do secret {secret_id} corrompido em transito (CRC32C nao bate)")


_CACHE: dict[tuple[str, str, str], str] = {}


def ler(secret_id: str, projeto: str = PROJETO_PADRAO, versao: str = "latest") -> str | None:
    """Le uma versao do secret.

    Devolve None em dois casos, e so nesses: o segredo nao existe, ou o Secret Manager
    esta inalcancavel agora. Erro de permissao, versao desabilitada ou credencial
    invalida SOBEM — sao configuracao errada, e falhar calado ali faria o .env velho
    vencer sem ninguem perceber.

    So o acerto entra no cache: uma queda de rede nao pode envenenar o processo
    inteiro com um None, o que quebraria uma app de vida longa que so reconectou
    depois de subir.
    """
    chave = (projeto, secret_id, versao)
    if chave in _CACHE:
        return _CACHE[chave]
    try:
        cli = _cliente()
        nome = f"projects/{projeto}/secrets/{secret_id}/versions/{versao}"
        resposta = cli.access_secret_version(request={"name": nome})
    except _erros_de_ausencia():
        return None
    except _erros_transitorios():
        return None
    _conferir_checksum(resposta.payload.data, resposta.payload.data_crc32c, secret_id)
    valor = resposta.payload.data.decode("utf-8")
    _CACHE[chave] = valor
    return valor


def limpar_cache() -> None:
    """Esquece o que ja foi lido. Use depois de escrever uma versao nova."""
    _CACHE.clear()


def escrever(secret_id: str, valor: str, projeto: str = PROJETO_PADRAO) -> str:
    """Cria o secret se preciso e adiciona uma versao. Devolve o nome da versao.

    Ao contrario de `ler`, aqui o erro sobe: se o push falhou voce precisa saber.
    """
    from google.api_core import exceptions as gexc

    cli = _cliente()
    pai = f"projects/{projeto}"
    try:
        cli.create_secret(
            request={
                "parent": pai,
                "secret_id": secret_id,
                "secret": {"replication": {"automatic": {}}},
            }
        )
    except gexc.AlreadyExists:
        pass

    versao = cli.add_secret_version(
        request={
            "parent": f"{pai}/secrets/{secret_id}",
            "payload": {"data": valor.encode("utf-8")},
        }
    )
    limpar_cache()
    return versao.name


def listar(projeto: str = PROJETO_PADRAO) -> list[tuple[str, int]]:
    """Devolve [(secret_id, numero de versoes habilitadas)] do projeto."""
    cli = _cliente()
    saida = []
    for secret in cli.list_secrets(request={"parent": f"projects/{projeto}"}):
        secret_id = secret.name.rsplit("/", 1)[-1]
        versoes = cli.list_secret_versions(request={"parent": secret.name})
        habilitadas = sum(1 for v in versoes if v.state.name == "ENABLED")
        saida.append((secret_id, habilitadas))
    return saida
