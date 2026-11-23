"""Testes do mapeador de catalogo. Nenhum toca a rede: o cliente e dublado."""

from __future__ import annotations

import csv

from google.api_core import exceptions as gexc

from datalab import catalogo
from datalab.catalogo import (
    Dataset,
    Tabela,
    escrever_csv,
    escrever_favoritos_markdown,
    escrever_markdown,
)
from datalab.config import GIB


class _Item:
    def __init__(self, table_id: str, table_type: str = "TABLE"):
        self.table_id = table_id
        self.table_type = table_type


class _TabelaFalsa:
    """O que o BigQuery devolve em get_table(): so os metadados que interessam."""

    def __init__(self, num_rows: int, num_bytes: int):
        self.num_rows = num_rows
        self.num_bytes = num_bytes


class _ClienteFalso:
    """Imita o BigQuery: dataset aberto, negado (403), expirado (401), instavel (503) e view."""

    NEGADO = "br_fechado"
    TRANSIENTE = "br_instavel"
    NAO_AUTORIZADO = "br_401"
    SEM_TABLES = "br_sem_tables_view"  # consultavel, mas __TABLES__ da 403
    COM_VIEW = "br_com_view"

    def __init__(self):
        self.get_table_chamado = 0

    def list_tables(self, ref):
        if self.TRANSIENTE in ref:
            raise gexc.ServiceUnavailable("backend fora do ar")
        if self.COM_VIEW in ref:
            return [_Item("visao", table_type="VIEW")]
        return [_Item("municipio"), _Item("uf")]

    def get_table(self, ref):
        self.get_table_chamado += 1
        return _TabelaFalsa(num_rows=10, num_bytes=100)

    def query(self, sql, job_config=None):
        if self.NEGADO in sql:
            raise gexc.Forbidden("Forbidden")
        if self.NAO_AUTORIZADO in sql:
            raise gexc.Unauthorized("token expirado")
        if self.TRANSIENTE in sql:
            raise gexc.ServiceUnavailable("backend fora do ar")
        if "__TABLES__" in sql:
            if self.SEM_TABLES in sql:
                raise gexc.Forbidden("__TABLES__ negado")
            if self.COM_VIEW in sql:
                return _Resultado([("visao", 0, 0)])
            return _Resultado([("municipio", 5570, 1_048_576), ("uf", 27, 4096)])
        return _Resultado([])


class _Resultado:
    def __init__(self, linhas):
        self._linhas = linhas

    def result(self):
        return self._linhas


def test_dataset_aberto_ganha_linhas_e_bytes():
    cli = _ClienteFalso()

    ds = catalogo._mapear_dataset(cli, "basedosdados", "br_inep_ideb")

    assert ds.consultavel is True
    assert ds.erro is None
    assert [t.tabela for t in ds.tabelas] == ["municipio", "uf"]
    assert ds.tabelas[0].linhas == 5570
    assert ds.tabelas[0].bytes_ == 1_048_576


def test_dataset_negado_fica_marcado_e_sem_tamanho():
    """A pergunta "e gratuito?" e respondida por dry run, nao por suposicao."""
    cli = _ClienteFalso()

    ds = catalogo._mapear_dataset(cli, "basedosdados", _ClienteFalso.NEGADO)

    assert ds.consultavel is False
    assert ds.erro is None, "403 e fato medido, nao erro de varredura"
    assert [t.tabela for t in ds.tabelas] == ["municipio", "uf"]
    assert all(t.linhas is None for t in ds.tabelas), "sem acesso, nao ha como saber o tamanho"


def test_unauthorized_401_vira_erro_e_nao_sem_acesso():
    """401 significa token expirado; nao pode gravar o catalogo como 'sem acesso'."""
    cli = _ClienteFalso()

    ds = catalogo._mapear_dataset(cli, "basedosdados", _ClienteFalso.NAO_AUTORIZADO)

    assert ds.erro is not None
    assert "Unauthorized" in ds.erro
    assert ds.tabelas == []


def test_view_com_zeros_vira_tamanho_vazio():
    cli = _ClienteFalso()

    ds = catalogo._mapear_dataset(cli, "basedosdados", _ClienteFalso.COM_VIEW)

    assert ds.erro is None
    assert ds.tabelas[0].tipo == "view"
    assert ds.tabelas[0].linhas is None
    assert ds.tabelas[0].bytes_ is None


def test_metadados_caem_para_get_table_quando_tables_nega():
    """O furo que deixava 51 linhas sem tamanho: __TABLES__ da 403 em alguns datasets."""
    cli = _ClienteFalso()

    ds = catalogo._mapear_dataset(cli, "basedosdados", _ClienteFalso.SEM_TABLES)

    assert ds.erro is None
    assert ds.consultavel is True
    assert cli.get_table_chamado == 2, "uma chamada por tabela, so no fallback"
    assert [t.linhas for t in ds.tabelas] == [10, 10]
    assert [t.bytes_ for t in ds.tabelas] == [100, 100]


def test_erro_transiente_nao_vira_dataset_fechado():
    """503 nao pode ser gravado no git como "sem acesso"."""
    cli = _ClienteFalso()

    ds = catalogo._mapear_dataset(cli, "basedosdados", _ClienteFalso.TRANSIENTE)

    assert ds.erro is not None
    assert "ServiceUnavailable" in ds.erro
    assert ds.tabelas == []


def test_catalogo_nao_sobrescreve_arquivo_com_varredura_falha(tmp_path, monkeypatch):
    """O catalogo e versionado: varredura com erro nao pode virar diff no git."""
    from datalab.cli import main

    alvo = tmp_path / "basedosdados.csv"
    alvo.write_text("conteudo-bom\n", encoding="utf-8")
    monkeypatch.setattr(catalogo, "mapear", lambda *a, **k: [Dataset("x", [], False, "503")])

    codigo = main(["catalogo", "--saida", str(tmp_path)])

    assert codigo == 1
    assert alvo.read_text(encoding="utf-8") == "conteudo-bom\n"
    assert not (tmp_path / "basedosdados.md").exists()


def test_csv_tem_uma_linha_por_tabela_ordena_e_usa_lf(tmp_path):
    datasets = [
        Dataset("b_ds", [Tabela("b_ds", "z", "table", True, 1, 2)], True),
        Dataset("a_ds", [Tabela("a_ds", "y", "table", True, 3, 4)], True),
    ]
    alvo = tmp_path / "cat.csv"

    n = escrever_csv(datasets, alvo)

    assert n == 2
    assert b"\r" not in alvo.read_bytes(), "CSV versionado deve usar LF puro no Windows"
    with alvo.open(encoding="utf-8", newline="") as f:
        linhas = list(csv.DictReader(f))
    assert [linha["dataset"] for linha in linhas] == ["a_ds", "b_ds"], "ordenado, para o diff"
    assert linhas[0]["referencia"] == "a_ds.y"


def test_csv_deixa_vazio_o_que_nao_da_para_medir(tmp_path):
    """Zero e um numero; ausencia de acesso nao e zero."""
    datasets = [Dataset("x", [Tabela("x", "t", "table", False)], False)]
    alvo = tmp_path / "cat.csv"

    escrever_csv(datasets, alvo)

    with alvo.open(encoding="utf-8", newline="") as f:
        linha = next(csv.DictReader(f))
    assert linha["linhas"] == ""
    assert linha["consultavel"] == "nao"


def test_markdown_marca_sem_acesso_usa_projeto_e_formata_ptbr(tmp_path):
    datasets = [
        Dataset(
            "br_aberto",
            [
                Tabela("br_aberto", "t_zero", "table", True, 1, 0, 0),
                Tabela("br_aberto", "t_peq", "table", True, 2, 10, 1024),
                Tabela("br_aberto", "t_mib", "table", True, 3, 2000, 1024**2),
                Tabela("br_aberto", "t_gib", "table", True, 4, 5000, int(1.5 * GIB)),
            ],
            True,
        ),
        Dataset("br_fechado", [Tabela("br_fechado", "t", "table", False)], False),
    ]
    alvo = tmp_path / "meu_proj.md"

    escrever_markdown(datasets, alvo, "meu_proj")

    texto = alvo.read_text(encoding="utf-8")
    assert "sem acesso" in texto
    assert "`br_aberto`" in texto
    assert "**1** datasets consultáveis" in texto
    assert "`meu_proj.csv`" in texto
    assert "| 0 B |" in texto
    assert "| < 0,1 MiB |" in texto
    assert "| 1,0 MiB |" in texto
    assert "| 1,50 GiB |" in texto


def test_escrever_favoritos_markdown_cruza_catalogo_e_marca_bloqueado(tmp_path):
    cat_csv = tmp_path / "basedosdados.csv"
    fav_csv = tmp_path / "favoritos.csv"
    fav_md = tmp_path / "favoritos.md"

    escrever_csv(
        [
            Dataset("br_abrinq_oca", [Tabela("br_abrinq_oca", "v", "view", True, 6, 0, 0)], True),
            Dataset(
                "br_bcb_taxa_cambio", [Tabela("br_bcb_taxa_cambio", "t", "table", False, 10)], False
            ),
            Dataset(
                "br_me_siconfi",
                [Tabela("br_me_siconfi", "t", "table", True, 5, 100, 2 * 1024**2)],
                True,
            ),
        ],
        cat_csv,
    )
    fav_csv.write_text(
        "dataset,status,ultima_utilizacao\n"
        "br_abrinq_oca,favorito,2026-09-07 16:34:24\n"
        "br_bcb_taxa_cambio,favorito,\n"
        "br_observatorio_crianca_indicadores,favorito,\n"
        "br_me_siconfi,verificar,\n",
        encoding="utf-8",
    )

    n = escrever_favoritos_markdown(cat_csv, fav_csv, fav_md)
    texto = fav_md.read_text(encoding="utf-8")

    assert n == 3
    assert "`br_bcb_taxa_cambio` | 🔒 sem acesso" in texto
    assert "`br_observatorio_crianca_indicadores` | sem tabelas | — | 0 | — | —" in texto
    assert "| `v` | view | 6 | — | — |" in texto
    assert "## Pendentes de verificação" in texto
    assert "`br_me_siconfi`" in texto


def test_erro_parcial_em_tamanhos_deixa_consultavel_falso():
    class _CliFalhaTamanhos(_ClienteFalso):
        def query(self, sql, job_config=None):
            if "__TABLES__" in sql:
                raise gexc.ServiceUnavailable("timeout em __TABLES__")
            return _Resultado([])

    ds = catalogo._mapear_dataset(_CliFalhaTamanhos(), "basedosdados", "br_parcial")

    assert ds.consultavel is False
    assert ds.erro is not None
    assert "ServiceUnavailable" in ds.erro
    assert ds.tabelas == []


def test_erro_parcial_em_colunas_deixa_consultavel_falso():
    class _CliFalhaColunas(_ClienteFalso):
        def query(self, sql, job_config=None):
            if "INFORMATION_SCHEMA.COLUMNS" in sql:
                raise gexc.ServiceUnavailable("timeout em INFORMATION_SCHEMA")
            return super().query(sql, job_config=job_config)

    ds = catalogo._mapear_dataset(_CliFalhaColunas(), "basedosdados", "br_inep_ideb")

    assert ds.consultavel is False
    assert ds.erro is not None
    assert "ServiceUnavailable" in ds.erro
    assert ds.tabelas == []


def test_markdown_sanitiza_dois_pontos_no_csv_e_termina_com_lf_unico(tmp_path):
    datasets = [
        Dataset("ds_a", [Tabela("ds_a", "t", "table", True, 1, 10, 100)], True),
    ]
    alvo = tmp_path / "dominio.com_proj.md"

    escrever_markdown(datasets, alvo, "dominio.com:proj")

    texto = alvo.read_text(encoding="utf-8")
    assert "# Catálogo `dominio.com:proj`" in texto
    assert "`dominio.com_proj.csv`" in texto
    assert "`dominio.com:proj.csv`" not in texto
    assert texto.endswith("\n")
    assert not texto.endswith("\n\n")
    assert "\r" not in texto


def test_carregar_csv_e_favoritos_com_bom_utf8(tmp_path):
    cat_csv = tmp_path / "basedosdados.csv"
    fav_csv = tmp_path / "favoritos.csv"
    fav_md = tmp_path / "favoritos.md"

    cat_csv.write_bytes(
        "\ufeffdataset,tabela,tipo,consultavel,colunas,linhas,bytes,referencia\n"
        "br_inep_ideb,municipio,table,sim,12,5570,1048576,br_inep_ideb.municipio\n".encode()
    )
    fav_csv.write_bytes(
        "\ufeffdataset,status,ultima_utilizacao\nbr_inep_ideb,favorito,2026-10-01\n".encode()
    )

    por_dataset = catalogo._carregar_tabelas_csv(cat_csv)
    assert list(por_dataset) == ["br_inep_ideb"]
    assert por_dataset["br_inep_ideb"][0].tabela == "municipio"

    n = escrever_favoritos_markdown(cat_csv, fav_csv, fav_md)
    texto = fav_md.read_text(encoding="utf-8")
    assert n == 1
    assert "`br_inep_ideb` | ok | 2026-10-01 | 1 |" in texto
