"""Testes de fumaca: o dataset carrega e todas as licoes de SQL rodam."""

import pytest

from datalab.db import q, run_file
from datalab.paths import SQL_DIR

LICOES = sorted(SQL_DIR.glob("*.sql"))


def test_tabelas_carregadas(banco):
    contagens = {
        linha.tabela: linha.linhas
        for linha in q(
            "SELECT table_name AS tabela, estimated_size AS linhas FROM duckdb_tables()",
            db_path=banco,
        ).itertuples()
    }
    assert contagens == {"clientes": 300, "produtos": 29, "pedidos": 3000, "itens_pedido": 7571}


def test_dataset_tem_os_casos_de_estudo(banco):
    """Clientes sem pedido, cidade nula e pedidos cancelados existem de proposito."""
    sem_pedido = q(
        "SELECT COUNT(*) AS n FROM clientes c "
        "WHERE NOT EXISTS (SELECT 1 FROM pedidos p WHERE p.cliente_id = c.cliente_id)",
        db_path=banco,
    ).n[0]
    sem_cidade = q("SELECT COUNT(*) AS n FROM clientes WHERE cidade IS NULL", db_path=banco).n[0]
    cancelados = q(
        "SELECT COUNT(*) AS n FROM pedidos WHERE status = 'cancelado'", db_path=banco
    ).n[0]

    assert sem_pedido > 0
    assert sem_cidade > 0
    assert cancelados > 0


def test_integridade_referencial(banco):
    orfaos = q(
        "SELECT COUNT(*) AS n FROM itens_pedido i "
        "LEFT JOIN pedidos p ON p.pedido_id = i.pedido_id WHERE p.pedido_id IS NULL",
        db_path=banco,
    ).n[0]
    assert orfaos == 0


@pytest.mark.parametrize("licao", LICOES, ids=lambda p: p.name)
def test_licao_roda_sem_erro(licao, banco):
    """Cada arquivo de sql/ precisa executar do inicio ao fim."""
    resultados = run_file(licao, db_path=banco)
    assert any(not df.empty for df in resultados), f"{licao.name} nao retornou nenhuma linha"
