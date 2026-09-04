"""Isolamento comum a toda a suite.

Nenhum teste fala com o Secret Manager de verdade. Sem esta trava, um `Settings()`
construido dentro de um teste dispara leitura real, porque a FonteSecretManager varre
todos os campos marcados mesmo quando o valor ja veio pelo construtor. O estrago era
concreto: a suite gastava 12 dos seus 12,6 segundos em rede, baixava a chave de API e o
cliente OAuth reais do projeto, e so ficava verde numa maquina que tivesse o papel
secretAccessor -- em qualquer outra, quebrava sem haver bug nenhum.

Quem precisa de Secret Manager no teste dubla `secrets.ler` ou `secrets._cliente`, que
sobrescrevem esta trava, ou desliga a fonte com DATALAB_SECRETS_BACKEND=env.
"""

from __future__ import annotations

import pytest

from datalab import secrets
from datalab.config import settings


@pytest.fixture(autouse=True)
def _sem_nuvem(monkeypatch):
    def _proibido(*args, **kwargs):
        raise AssertionError(
            "teste tentou falar com o Secret Manager de verdade.\n"
            "Duble secrets.ler ou secrets._cliente, ou use DATALAB_SECRETS_BACKEND=env."
        )

    monkeypatch.setattr(secrets, "_cliente", _proibido)
    secrets.limpar_cache()
    settings.cache_clear()
    yield
    secrets.limpar_cache()
    settings.cache_clear()
