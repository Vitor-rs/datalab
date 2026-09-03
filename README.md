# datalab

Laboratório de dados sobre o projeto **`datalab-io`** no Google Cloud.
Projeto base `uv`, sem exercícios e sem automação — só o ambiente pronto.

## Começando

```bash
uv sync
```

Autenticação (uma vez por máquina):

```bash
gcloud config configurations activate datalab
gcloud auth application-default login
```

Copie `.env.example` para `.env` e preencha as chaves.

## O que vem instalado

| Área | Pacotes |
|---|---|
| Google Cloud | `google-cloud-bigquery[bqstorage,pandas]`, `google-cloud-storage`, `google-genai` |
| Dados | `duckdb`, `polars` (+ `pandas`/`pyarrow` via BigQuery) |
| API | `fastapi`, `uvicorn` |
| Config | `pydantic-settings` |
| Dev | `pytest`, `ruff` |

## Projeto no GCP

| Recurso | Valor |
|---|---|
| Project ID | `datalab-io` |
| Project number | `605860173974` |
| Região | `southamerica-east1` |
| Service account | `datalab-service-acc@datalab-io.iam.gserviceaccount.com` |
| Cliente OAuth | `datalab-client` |
| Chaves de API | `datalab-api`, `datalab-gemini-api`, `datalab-agent_platform-api` |

## Conectores MCP

`.mcp.json` registra dois servidores, ambos autenticados pelo **ADC** (`gcloud auth
application-default login`) — sem OAuth, sem chave de API, sem token que expira.

- **bigquery** — [MCP Toolbox for Databases](https://github.com/googleapis/genai-toolbox)
  do Google, config `--prebuilt bigquery`. 9 ferramentas: `list_dataset_ids`,
  `get_dataset_info`, `list_table_ids`, `get_table_info`, `execute_sql`,
  `analyze_contribution`, `ask_data_insights`, `search_catalog`, `forecast`.
- **cloud-run** — servidor oficial `@google-cloud/cloud-run-mcp` via `npx`.
  8 ferramentas: `list_projects`, `create_project`, `list_services`, `get_service`,
  `get_service_log`, `deploy_local_folder`, `deploy_file_contents`, `deploy_container_image`.

O `execute_sql` do BigQuery **pode escrever** (DML/DDL), não só consultar.

## Consultando o BigQuery

```python
from google.cloud import bigquery

cliente = bigquery.Client()  # usa o ADC, projeto datalab-io
cliente.query("SELECT 1 AS ok").to_dataframe()
```

Custo: o BigQuery cobra pelos **bytes lidos**, não pelas linhas retornadas — `LIMIT` não
reduz a conta. Use `dry_run` antes de qualquer query grande.

## Em outro computador

O que **não** vem pelo git (e por isso precisa ser refeito): `.env`, `docs/` e `.venv/`.
Todo o resto — inclusive o `uv.lock` — viaja no repositório.

### 1. Pré-requisitos

```powershell
winget install --id astral-sh.uv -e
winget install --id Google.CloudSDK -e
winget install --id OpenJS.NodeJS.LTS -e
winget install --id Git.Git -e
npm install -g @toolbox-sdk/server
```

Feche e reabra o terminal depois — o PATH só atualiza em sessão nova.
O `uv` baixa o Python 3.13 sozinho; não precisa instalar Python à parte.

### 2. Repositório

```bash
git clone https://github.com/Vitor-rs/datalab.git
cd datalab
uv sync
```

### 3. Credenciais do Google

```bash
gcloud config configurations create datalab
gcloud config set project datalab-io
gcloud config set compute/region southamerica-east1
gcloud config set billing/quota_project datalab-io
gcloud auth login
gcloud auth application-default login
gcloud auth application-default set-quota-project datalab-io
```

O `set-quota-project` não é opcional: sem ele as bibliotecas Python avisam a cada
chamada e algumas APIs recusam a requisição.

### 4. Segredos

```bash
cp .env.example .env
```

Preencha as chaves em **Console > APIs e serviços > Credenciais**. Se for usar OAuth
de usuário (Drive, Sheets), baixe de novo o JSON do cliente Desktop para `docs/`.

### 5. Conferir

```bash
toolbox --version
uv run python -c "from google.cloud import bigquery; print(bigquery.Client().query('SELECT 1 AS ok').to_dataframe())"
```

Rode o `toolbox --version` **antes** de abrir o Claude: a primeira execução baixa o
binário, e o Claude derruba um servidor MCP que demore mais de 30 segundos para subir.
Depois disso os dois conectores sobem sozinhos.
