"""Testes da sincronizacao de skills. Nenhum toca a extensao real."""

from __future__ import annotations

import pytest

from datalab import skills


def _extensao_falsa(base, versao: str, nomes: tuple[str, ...], corpo: str = "conteudo"):
    """Monta uma arvore igual a da extensao do VS Code."""
    d = base / f"googlecloudtools.datacloud-{versao}" / "antigravity" / "skills"
    for nome in nomes:
        (d / nome).mkdir(parents=True, exist_ok=True)
        (d / nome / "SKILL.md").write_text(f"---\nname: {nome}\n---\n{corpo}\n", encoding="utf-8")
        (d / nome / "OWNERS").write_text("google\n", encoding="utf-8")
    return d


def test_origem_pega_a_versao_mais_nova(tmp_path):
    """O nome da pasta carrega a versao: caminho fixo quebraria no proximo update."""
    _extensao_falsa(tmp_path, "0.9.0", ("bigquery-sql",))
    _extensao_falsa(tmp_path, "0.10.0", ("bigquery-sql",))

    achada = skills.origem(base=tmp_path)

    assert achada is not None
    assert "0.10.0" in str(achada)


def test_origem_ausente_devolve_none(tmp_path):
    assert skills.origem(base=tmp_path) is None


def test_sync_sem_extensao_da_erro_acionavel(tmp_path):
    with pytest.raises(FileNotFoundError, match="Data Agent Kit"):
        skills.sincronizar(base=tmp_path, raiz=tmp_path)


def test_sync_copia_so_as_curadas(tmp_path):
    """A extensao traz 30; o projeto usa uma selecao. Nao copiar o resto e o ponto."""
    _extensao_falsa(tmp_path, "0.10.0", (*skills.CURADAS, "gcp-dataflow", "gcp-spark"))

    skills.sincronizar(base=tmp_path, raiz=tmp_path)

    destino = tmp_path / skills.DESTINO
    instaladas = {p.name for p in destino.iterdir() if p.is_dir()}
    assert instaladas == set(skills.CURADAS)
    assert "gcp-dataflow" not in instaladas, "orquestracao nao entra"


def test_sync_descarta_o_OWNERS(tmp_path):
    """OWNERS e arquivo interno do Google, sem uso aqui."""
    _extensao_falsa(tmp_path, "0.10.0", skills.CURADAS)

    skills.sincronizar(base=tmp_path, raiz=tmp_path)

    alvo = tmp_path / skills.DESTINO / skills.CURADAS[0]
    assert (alvo / "SKILL.md").is_file()
    assert not (alvo / "OWNERS").exists()


def test_sync_relata_so_o_que_mudou(tmp_path):
    _extensao_falsa(tmp_path, "0.10.0", skills.CURADAS, corpo="v1")
    assert set(skills.sincronizar(base=tmp_path, raiz=tmp_path)) == set(skills.CURADAS)

    # Segunda passada sem mudanca na origem: nada a relatar.
    assert skills.sincronizar(base=tmp_path, raiz=tmp_path) == []

    # Google publicou versao nova de uma delas.
    _extensao_falsa(tmp_path, "0.10.0", (skills.CURADAS[0],), corpo="v2")
    assert skills.sincronizar(base=tmp_path, raiz=tmp_path) == [skills.CURADAS[0]]


def test_estado_distingue_em_dia_de_desatualizada(tmp_path):
    _extensao_falsa(tmp_path, "0.10.0", skills.CURADAS, corpo="v1")
    skills.sincronizar(base=tmp_path, raiz=tmp_path)
    _extensao_falsa(tmp_path, "0.10.0", (skills.CURADAS[0],), corpo="v2")

    situacoes = dict(skills.estado(base=tmp_path, raiz=tmp_path))

    assert situacoes[skills.CURADAS[0]] == "desatualizada"
    assert situacoes[skills.CURADAS[1]] == "em dia"
