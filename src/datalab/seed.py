"""Gera um dataset sintetico de e-commerce e carrega no DuckDB.

Os dados sao deterministicos (seed fixa), entao todo mundo que rodar
`make seed` chega exatamente nos mesmos numeros dos exercicios.

O dataset tem imperfeicoes de proposito -- clientes sem pedido, pedidos
cancelados, cidade nula -- porque e justamente isso que se aprende a
tratar em SQL de verdade.
"""

import csv
import random
from datetime import date, timedelta

from datalab.db import connect
from datalab.paths import RAW_DIR

SEED = 42

CIDADES = [
    ("Sao Paulo", "SP"), ("Campinas", "SP"), ("Rio de Janeiro", "RJ"),
    ("Belo Horizonte", "MG"), ("Uberlandia", "MG"), ("Curitiba", "PR"),
    ("Porto Alegre", "RS"), ("Florianopolis", "SC"), ("Salvador", "BA"),
    ("Recife", "PE"), ("Fortaleza", "CE"), ("Goiania", "GO"),
    ("Campo Grande", "MS"), ("Brasilia", "DF"), ("Manaus", "AM"),
]

NOMES = ["Ana", "Bruno", "Carla", "Diego", "Elisa", "Felipe", "Gabriela", "Heitor",
         "Isabela", "Joao", "Karina", "Lucas", "Mariana", "Nathan", "Olivia",
         "Paulo", "Renata", "Samuel", "Tatiana", "Vitor"]
SOBRENOMES = ["Silva", "Santos", "Oliveira", "Souza", "Rodrigues", "Ferreira",
              "Almeida", "Costa", "Gomes", "Martins", "Araujo", "Barbosa"]

SEGMENTOS = ["varejo", "atacado", "corporativo"]
CANAIS = ["site", "app", "marketplace", "loja_fisica"]
STATUS = ["entregue", "entregue", "entregue", "entregue", "em_transito", "cancelado"]

# nome -> preco de tabela em reais (valores plausiveis, para os numeros
# dos exercicios fazerem sentido de negocio)
CATALOGO = {
    "eletronicos": [
        ("Fone Bluetooth", 249.90), ("Teclado Mecanico", 389.00),
        ("Mouse Sem Fio", 129.90), ("Monitor 24", 899.00),
        ("Webcam HD", 219.00), ("SSD 1TB", 449.00),
        ("Hub USB-C", 159.90), ("Carregador Rapido", 99.90),
    ],
    "casa": [
        ("Cafeteira", 329.00), ("Liquidificador", 199.00),
        ("Jogo de Panelas", 549.00), ("Aspirador Portatil", 399.00),
        ("Luminaria de Mesa", 119.90), ("Ventilador", 179.00),
    ],
    "escritorio": [
        ("Cadeira Ergonomica", 1490.00), ("Mesa Ajustavel", 2190.00),
        ("Suporte de Notebook", 89.90), ("Organizador de Cabos", 39.90),
        ("Agenda 2026", 59.90),
    ],
    "esporte": [
        ("Tapete de Yoga", 129.00), ("Halter 5kg", 149.00),
        ("Garrafa Termica", 89.90), ("Corda de Pular", 49.90),
        ("Tenis de Corrida", 459.00),
    ],
    "livros": [
        ("SQL para Analistas", 119.00), ("Python para Dados", 139.00),
        ("Estatistica Basica", 99.00), ("Engenharia de Dados", 179.00),
        ("Visualizacao de Dados", 149.00),
    ],
}

DATA_INICIO = date(2024, 1, 1)
DATA_FIM = date(2025, 12, 31)


def _write_csv(nome: str, header: list[str], linhas: list[tuple]) -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    with open(RAW_DIR / f"{nome}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(linhas)


def gerar_csvs(n_clientes: int = 300, n_pedidos: int = 3000) -> None:
    """Gera os quatro CSVs em data/raw/."""
    rng = random.Random(SEED)

    # --- clientes ---
    clientes = []
    for i in range(1, n_clientes + 1):
        nome = f"{rng.choice(NOMES)} {rng.choice(SOBRENOMES)}"
        cidade, uf = rng.choice(CIDADES)
        # ~3% dos clientes sem cidade preenchida (para exercitar NULL / COALESCE)
        if rng.random() < 0.03:
            cidade, uf = "", ""
        cadastro = DATA_INICIO + timedelta(days=rng.randint(0, 500))
        email = f"{nome.lower().replace(' ', '.')}{i}@exemplo.com"
        clientes.append((i, nome, email, cidade, uf, rng.choice(SEGMENTOS), cadastro.isoformat()))
    _write_csv("clientes", ["cliente_id", "nome", "email", "cidade", "uf",
                            "segmento", "data_cadastro"], clientes)

    # --- produtos ---
    produtos = []
    pid = 0
    for categoria, itens in CATALOGO.items():
        for item, preco_tabela in itens:
            pid += 1
            preco = round(preco_tabela * rng.uniform(0.97, 1.03), 2)
            custo = round(preco * rng.uniform(0.45, 0.72), 2)
            produtos.append((pid, item, categoria, preco, custo))
    _write_csv("produtos", ["produto_id", "nome", "categoria",
                            "preco_unitario", "custo_unitario"], produtos)

    # --- pedidos ---
    # so 85% dos clientes compram: o resto vira exercicio de LEFT JOIN / anti-join
    compradores = rng.sample(range(1, n_clientes + 1), int(n_clientes * 0.85))
    dias = (DATA_FIM - DATA_INICIO).days
    pedidos = []
    for i in range(1, n_pedidos + 1):
        cliente_id = rng.choice(compradores)
        data_pedido = DATA_INICIO + timedelta(days=rng.randint(0, dias))
        pedidos.append((i, cliente_id, data_pedido.isoformat(),
                        rng.choice(CANAIS), rng.choice(STATUS)))
    _write_csv("pedidos", ["pedido_id", "cliente_id", "data_pedido",
                           "canal", "status"], pedidos)

    # --- itens_pedido ---
    itens = []
    item_id = 0
    for pedido_id, *_ in pedidos:
        for produto_id in rng.sample(range(1, len(produtos) + 1), rng.randint(1, 4)):
            item_id += 1
            preco_base = produtos[produto_id - 1][3]
            desconto = round(rng.choice([0, 0, 0, 0.05, 0.1, 0.15]), 2)
            itens.append((item_id, pedido_id, produto_id,
                          rng.randint(1, 5), preco_base, desconto))
    _write_csv("itens_pedido", ["item_id", "pedido_id", "produto_id",
                                "quantidade", "preco_unitario", "desconto"], itens)


def carregar_duckdb(db_path=None) -> dict[str, int]:
    """Cria as tabelas no DuckDB a partir dos CSVs de data/raw/."""
    contagens = {}
    with connect(db_path) as con:
        for tabela in ("clientes", "produtos", "pedidos", "itens_pedido"):
            csv_path = (RAW_DIR / f"{tabela}.csv").as_posix()
            con.execute(
                f"CREATE OR REPLACE TABLE {tabela} AS "
                f"SELECT * FROM read_csv_auto('{csv_path}')"
            )
            contagens[tabela] = con.sql(f"SELECT COUNT(*) FROM {tabela}").fetchone()[0]
    return contagens


def main(db_path=None) -> dict[str, int]:
    gerar_csvs()
    return carregar_duckdb(db_path)


if __name__ == "__main__":
    for tabela, n in main().items():
        print(f"{tabela:>14}: {n:>6} linhas")
