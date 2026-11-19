"""Isolamento comum a toda a suite.

A credencial e o cliente da Storage API ficam de fora: sem isto, cada teste de
`para_duckdb` chamava o `gcloud` de verdade e gastava ~8 s, a maior parte da suite.
"""

from __future__ import annotations

import pytest

from datalab import analise, gcp
from datalab.config import settings


@pytest.fixture(autouse=True)
def _sem_nuvem(monkeypatch):
    falso = lambda: object()  # noqa: E731
    monkeypatch.setattr(gcp, "credencial", falso)
    monkeypatch.setattr(analise, "credencial", falso)
    monkeypatch.setattr(analise, "_leitor_rapido", lambda: None)
    settings.cache_clear()
    yield
    settings.cache_clear()
