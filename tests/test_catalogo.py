"""Testes do mapeador de catalogo. Nenhum toca a rede: o cliente e dublado."""

from __future__ import annotations

import csv

from google.api_core import exceptions as gexc

from datalab import catalogo
from datalab.catalogo import Dataset, Tabela, escrever_csv, escrever_markdown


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
    """Imita o BigQuery: um dataset aberto, um que nega e um que cai."""

    NEGADO = "br_fechado"
    TRANSIENTE = "br_instavel"
    SEM_TABLES = "br_sem_tables_view"  # consultavel, mas __TABLES__ da 403

    def __init__(self):
        self.get_table_chamado = 0

    def list_tables(self, ref):
        if self.TRANSIENTE in ref:
            raise gexc.ServiceUnavailable("backend fora do ar")
        return [_Item("municipio"), _Item("uf")]

    def get_table(self, ref):
        self.get_table_chamado += 1
        return _TabelaFalsa(num_rows=10, num_bytes=100)

    def query(self, sql, job_config=None):
        if self.NEGADO in sql:
            raise gexc.Forbidden("Forbidden")
        if self.TRANSIENTE in sql:
            raise gexc.ServiceUnavailable("backend fora do ar")
        if "__TABLES__" in sql:
            if self.SEM_TABLES in sql:
                raise gexc.Forbidden("__TABLES__ negado")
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


def test_metadados_caem_para_get_table_quando_tables_nega():
    """O furo que deixava 51 linhas sem tamanho: __TABLES__ da 403 em alguns datasets.

    get_table() devolve num_rows/num_bytes pelo mesmo preco (metadado) e preenche o
    que o catalogo versionado registra como medido.
    """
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


def test_csv_tem_uma_linha_por_tabela_e_ordena(tmp_path):
    datasets = [
        Dataset("b_ds", [Tabela("b_ds", "z", "table", True, 1, 2)], True),
        Dataset("a_ds", [Tabela("a_ds", "y", "table", True, 3, 4)], True),
    ]
    alvo = tmp_path / "cat.csv"

    n = escrever_csv(datasets, alvo)

    assert n == 2
    linhas = list(csv.DictReader(alvo.open(encoding="utf-8")))
    assert [linha["dataset"] for linha in linhas] == ["a_ds", "b_ds"], "ordenado, para o diff"
    assert linhas[0]["referencia"] == "a_ds.y"


def test_csv_deixa_vazio_o_que_nao_da_para_medir(tmp_path):
    """Zero e um numero; ausencia de acesso nao e zero."""
    datasets = [Dataset("x", [Tabela("x", "t", "table", False)], False)]
    alvo = tmp_path / "cat.csv"

    escrever_csv(datasets, alvo)

    linha = next(csv.DictReader(alvo.open(encoding="utf-8")))
    assert linha["linhas"] == ""
    assert linha["consultavel"] == "nao"


def test_markdown_marca_dataset_sem_acesso(tmp_path):
    datasets = [
        Dataset("br_aberto", [Tabela("br_aberto", "t", "table", True, 10, 1024)], True),
        Dataset("br_fechado", [Tabela("br_fechado", "t", "table", False)], False),
    ]
    alvo = tmp_path / "cat.md"

    escrever_markdown(datasets, alvo, "basedosdados")

    texto = alvo.read_text(encoding="utf-8")
    assert "sem acesso" in texto
    assert "`br_aberto`" in texto
    assert "1 datasets consultáveis" in texto or "consultáveis" in texto


def test_tema_agrupa_por_orgao():
    assert catalogo._tema("br_inep_censo_escolar") == "br_inep"
    assert catalogo._tema("br_ms_sia") == "br_ms"
    assert catalogo._tema("mundo_kaggle") == "mundo_kaggle"
