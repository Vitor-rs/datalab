"""Testes do mapeador de catalogo. Nenhum toca a rede: o cliente e dublado."""

from __future__ import annotations

import csv

from datalab import catalogo
from datalab.catalogo import Dataset, Tabela, escrever_csv, escrever_markdown


class _Item:
    def __init__(self, table_id: str, table_type: str = "TABLE"):
        self.table_id = table_id
        self.table_type = table_type


class _ClienteFalso:
    """Imita o BigQuery: um dataset aberto e um que nega leitura."""

    NEGADO = "br_fechado"

    def list_tables(self, ref):
        return [_Item("municipio"), _Item("uf")]

    def query(self, sql, job_config=None):
        if self.NEGADO in sql:
            raise PermissionError("Forbidden")
        if "__TABLES__" in sql:
            return _Resultado([("municipio", 5570, 1_048_576), ("uf", 27, 4096)])
        return _Resultado([])


class _Resultado:
    def __init__(self, linhas):
        self._linhas = linhas

    def result(self):
        return self._linhas


def test_dataset_aberto_ganha_linhas_e_bytes(monkeypatch):
    monkeypatch.setattr(catalogo, "cliente_bigquery", lambda *a, **k: _ClienteFalso())
    cli = _ClienteFalso()

    ds = catalogo._mapear_dataset(cli, "basedosdados", "br_inep_ideb")

    assert ds.consultavel is True
    assert [t.tabela for t in ds.tabelas] == ["municipio", "uf"]
    assert ds.tabelas[0].linhas == 5570
    assert ds.tabelas[0].bytes_ == 1_048_576


def test_dataset_negado_fica_marcado_e_sem_tamanho():
    """A pergunta "e gratuito?" e respondida por dry run, nao por suposicao."""
    cli = _ClienteFalso()

    ds = catalogo._mapear_dataset(cli, "basedosdados", _ClienteFalso.NEGADO)

    assert ds.consultavel is False
    assert [t.tabela for t in ds.tabelas] == ["municipio", "uf"]
    assert all(t.linhas is None for t in ds.tabelas), "sem acesso, nao ha como saber o tamanho"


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
