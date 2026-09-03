# datalab

Laboratório pessoal para estudar **Python** e **SQL** aplicados a dados.
Um banco local com DuckDB, um dataset de e-commerce gerado por script e
lições de SQL que rodam de verdade — mais uma ponte opcional para o BigQuery.

Sem servidor, sem Docker, sem cadastro. Três comandos e você está consultando dados.

---

## Começando

Pré-requisitos: [uv](https://docs.astral.sh/uv/) e Python 3.12+ (o `uv` instala o Python se faltar).

```bash
git clone https://github.com/Vitor-rs/datalab.git
cd datalab
make setup      # cria o .venv e instala tudo
make seed       # gera os dados e monta o banco
make sql FILE=sql/01_fundamentos.sql
```

Para explorar por conta própria:

```bash
make shell      # prompt SQL interativo
```

```
sql> SELECT categoria, COUNT(*) FROM produtos GROUP BY 1;
```

---

## Comandos

| Comando | O que faz |
|---|---|
| `make setup` | instala o ambiente com `uv sync` |
| `make seed` | gera os CSVs e (re)cria o banco DuckDB |
| `make sql FILE=...` | executa um arquivo `.sql` e imprime cada resultado |
| `make shell` | abre um prompt SQL interativo |
| `make tables` | lista as tabelas do banco |
| `make test` | roda os testes (incluindo todas as lições de SQL) |
| `make lint` / `make fmt` | checa e formata o código com ruff |
| `make bq` | instala as dependências do BigQuery |
| `make nb` | abre o JupyterLab |
| `make clean` | apaga banco, dados gerados e caches |

Tudo também funciona direto pela CLI: `uv run datalab seed`, `uv run datalab sql "SELECT 1"`,
`uv run datalab run sql/02_joins.sql`.

---

## O dataset

Uma loja online fictícia, gerada com semente fixa (`SEED = 42`) — todo mundo que rodar
`make seed` chega exatamente nos mesmos números.

```
clientes (300) ──< pedidos (3.000) ──< itens_pedido (7.571) >── produtos (29)
```

| Tabela | Colunas principais |
|---|---|
| `clientes` | `cliente_id`, `nome`, `cidade`, `uf`, `segmento`, `data_cadastro` |
| `produtos` | `produto_id`, `nome`, `categoria`, `preco_unitario`, `custo_unitario` |
| `pedidos` | `pedido_id`, `cliente_id`, `data_pedido`, `canal`, `status` |
| `itens_pedido` | `item_id`, `pedido_id`, `produto_id`, `quantidade`, `preco_unitario`, `desconto` |

O dataset tem **imperfeições de propósito**, porque é justamente isso que se aprende
a tratar em SQL de verdade:

- ~15% dos clientes nunca compraram → exercita `LEFT JOIN` e anti-join
- alguns clientes sem cidade preenchida → exercita `IS NULL` e `COALESCE`
- pedidos com status `cancelado` → obriga a decidir o que entra na métrica
- descontos por item → o faturamento nunca é só `quantidade * preço`

Os CSVs em `data/raw/` e o arquivo `.duckdb` **não vão para o git**: são artefatos,
recriados com `make seed` a qualquer momento.

---

## Trilha de estudo

Cada arquivo é uma lição executável: explicação em comentário, query que roda,
e um bloco de **desafios** no fim para você escrever as suas.

| Arquivo | Assunto |
|---|---|
| [`sql/01_fundamentos.sql`](sql/01_fundamentos.sql) | `SELECT`, `WHERE`, `ORDER BY`, `NULL`, `COALESCE`, `CASE` |
| [`sql/02_joins.sql`](sql/02_joins.sql) | `INNER`/`LEFT JOIN`, anti-join, `NOT EXISTS`, cuidado com o grão |
| [`sql/03_agregacoes.sql`](sql/03_agregacoes.sql) | `GROUP BY`, `HAVING`, série temporal, ticket médio, `FILTER` |
| [`sql/04_ctes_e_janelas.sql`](sql/04_ctes_e_janelas.sql) | `WITH`, `ROW_NUMBER`, `LAG`, soma acumulada, média móvel, `NTILE` |
| [`sql/bigquery/01_datasets_publicos.sql`](sql/bigquery/01_datasets_publicos.sql) | datasets públicos, partições, `ARRAY`/`UNNEST`, custo |

Sugestão de método: rode a lição inteira, leia a saída, depois abra o arquivo e
responda os desafios escrevendo a query você mesmo antes de olhar qualquer resposta.

---

## BigQuery (opcional)

```bash
make bq
gcloud auth application-default login
```

```python
from datalab.bq import bq, para_duckdb

bq("SELECT name, SUM(number) AS total "
   "FROM `bigquery-public-data.usa_names.usa_1910_2013` "
   "GROUP BY name ORDER BY total DESC LIMIT 10")

# estima o custo sem rodar (e sem cobrar)
bq("SELECT * FROM `bigquery-public-data.usa_names.usa_1910_2013`", dry_run=True)

# traz um resultado da nuvem para o banco local
para_duckdb("SELECT name, gender, number FROM `bigquery-public-data.usa_names.usa_1910_2013`",
            tabela="nomes_eua")
```

**Custo.** No BigQuery você paga pelos *bytes lidos*, não pelas linhas retornadas —
`LIMIT` não reduz a conta. O free tier é 1 TB por mês, o suficiente para estudar à vontade
desde que você tome dois cuidados: evitar `SELECT *` e filtrar a coluna de partição.
Medido neste projeto, na tabela `google_trends.top_terms`:

| Query | Bytes lidos |
|---|---|
| com filtro `refresh_date = ...` | 46 MB |
| sem o filtro | 1,64 GB (**35x mais caro**) |

Use `dry_run=True` (ou `bq query --dry_run`) antes de rodar qualquer coisa grande.

---

## Estrutura

```
datalab/
├── src/datalab/        # o pacote Python
│   ├── cli.py          # comandos: seed, run, sql, shell, tables
│   ├── db.py           # conexão DuckDB e atalhos (q, run_file)
│   ├── seed.py         # gerador do dataset sintético
│   ├── bq.py           # ponte opcional com o BigQuery
│   └── paths.py        # caminhos do projeto
├── sql/                # as lições
├── tests/              # garantem que o dataset e as lições continuam válidos
├── data/               # gerado por make seed (fora do git)
└── Makefile
```

---

## Adicionando a sua própria lição

1. Crie `sql/05_seu_tema.sql` seguindo o formato dos outros (comentário, query, desafios).
2. Rode `make sql FILE=sql/05_seu_tema.sql`.
3. Rode `make test` — a suíte executa **todo** arquivo `.sql` da pasta e falha se algum
   quebrar ou não retornar nada. É a rede de segurança que mantém as lições corretas
   conforme o dataset evolui.

Para mudar o dataset (mais linhas, novas colunas, outro domínio), edite
[`src/datalab/seed.py`](src/datalab/seed.py) e rode `make seed` de novo.

---

## Qualidade

`make check` roda ruff + pytest, o mesmo que a CI executa a cada push
([`.github/workflows/check.yml`](.github/workflows/check.yml)).
