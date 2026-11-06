"""Sincroniza as skills do Google que este projeto usa.

O Google publica Agent Skills dentro da extensao `googlecloudtools.datacloud` do VS Code
(Google Cloud Data Agent Kit). O formato delas -- `SKILL.md` com frontmatter YAML -- e o
mesmo do Claude Code, entao funcionam aqui sem adaptacao.

    uv run datalab skills          # o que esta instalado e o que mudou na origem
    uv run datalab skills --sync   # recopia a selecao a partir da extensao

As copias vivem em .claude/skills/ do PROJETO, nao em ~/.claude/skills/, para viajarem no
git entre maquinas. Sao um retrato de uma versao: quando a extensao atualiza, elas nao
mudam sozinhas -- dai este comando.

A selecao e curta de proposito. A extensao traz 36 skills; a maioria e de orquestracao
(Composer, Airflow, Dataflow, Spark) ou pressupoe Dataform/dbt, que este projeto nao usa.
O criterio e o mesmo do resto do repositorio: entra o que serve a SQL e Polars sobre a
Base dos Dados. Ver .claude/skills/NOTICE.md para a lista do que ficou de fora e por que.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from datalab.analise import raiz_do_projeto

# Selecao curada. Acrescentar uma skill e acrescentar o nome aqui e rodar --sync.
CURADAS = (
    "bigquery-sql",
    "discovering-gcp-data-assets",
    "accidental-data-loss-prevention",
    "schema-mapping",
    "google-cloud-auth-verification",
)

DESTINO = Path(".claude/skills")
PADRAO_EXTENSAO = "googlecloudtools.datacloud-*/antigravity/skills"


def _versao(caminho: Path) -> tuple[int, ...]:
    """Versao da extensao como numeros, para ordenar direito.

    Ordenar por TEXTO poe 0.9.0 depois de 0.10.0, porque compara caractere a caractere
    -- e ai o sync puxaria a versao velha se as duas estivessem instaladas. O nome da
    pasta e googlecloudtools.datacloud-0.10.0[-plataforma].
    """
    nome = caminho.parents[1].name  # .../datacloud-X.Y.Z/antigravity/skills
    bruto = nome.split("datacloud-", 1)[-1]
    numeros = []
    for parte in bruto.split("-")[0].split("."):
        if not parte.isdigit():
            break
        numeros.append(int(parte))
    return tuple(numeros)


def origem(base: Path | None = None) -> Path | None:
    """Pasta de skills da extensao instalada, versao mais nova. None se nao houver.

    O nome da pasta carrega a versao, entao o caminho nao pode ser fixo em lugar nenhum.
    """
    base = base or (Path.home() / ".vscode" / "extensions")
    achados = sorted(base.glob(PADRAO_EXTENSAO), key=_versao)
    return achados[-1] if achados else None


def _destino(raiz: Path | None = None) -> Path:
    return (raiz or raiz_do_projeto()) / DESTINO


def estado(base: Path | None = None, raiz: Path | None = None) -> list[tuple[str, str]]:
    """Situacao de cada skill curada: instalada, desatualizada, ausente na origem."""
    de = origem(base)
    para = _destino(raiz)
    saida: list[tuple[str, str]] = []
    for nome in CURADAS:
        local = para / nome / "SKILL.md"
        remoto = (de / nome / "SKILL.md") if de else None
        if not local.is_file():
            saida.append((nome, "faltando aqui"))
        elif remoto is None or not remoto.is_file():
            saida.append((nome, "instalada (origem nao encontrada)"))
        elif local.read_bytes() != remoto.read_bytes():
            saida.append((nome, "desatualizada"))
        else:
            saida.append((nome, "em dia"))
    return saida


def sincronizar(base: Path | None = None, raiz: Path | None = None) -> list[str]:
    """Recopia as skills curadas a partir da extensao. Devolve as que mudaram."""
    de = origem(base)
    if de is None:
        raise FileNotFoundError(
            "extensao googlecloudtools.datacloud nao encontrada em ~/.vscode/extensions. "
            "Instale o Google Cloud Data Agent Kit no VS Code."
        )
    para = _destino(raiz)
    para.mkdir(parents=True, exist_ok=True)

    mudadas = []
    for nome in CURADAS:
        fonte = de / nome
        if not (fonte / "SKILL.md").is_file():
            continue
        alvo = para / nome
        antes = (alvo / "SKILL.md").read_bytes() if (alvo / "SKILL.md").is_file() else None
        shutil.rmtree(alvo, ignore_errors=True)
        shutil.copytree(fonte, alvo)
        # OWNERS e arquivo interno do Google, sem uso aqui.
        (alvo / "OWNERS").unlink(missing_ok=True)
        if antes != (alvo / "SKILL.md").read_bytes():
            mudadas.append(nome)
    return mudadas
