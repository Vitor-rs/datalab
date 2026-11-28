# datalab

Laboratório pessoal de engenharia, análise e ciência de dados sobre o projeto **`datalab-io`** no Google Cloud.

**Estudo:** [Onde processar](#onde-processar-nuvem-disco-ou-memória) · [Consultando o BigQuery](#consultando-o-bigquery) · [Catálogo e favoritos](#catálogo-e-favoritos) · [Notebooks e SQL](#notebooks-marimo-e-consultas-versionadas) · [Site estático (GitHub Pages)](#site-estático-e-github-pages)

**Infraestrutura:** [Começando](#começando) · [Segredos entre PCs](#segredos-e-chaves-de-api-entre-dois-pcs) · [GPU no Modal](#gpu-no-modal-quando-precisar) · [MCP](#conectores-mcp) · [Linting](#linting-e-qualidade-automáticos) · [Editor](#editor) · [Em outro computador](#em-outro-computador)

## Começando

```powershell
uv sync
uv run prek install
gcloud config configurations activate datalab
gcloud auth application-default login
gcloud auth application-default set-quota-project datalab-io
uv run datalab check
```

O `set-quota-project` é obrigatório para que as bibliotecas Python atribuam cota ao projeto certo sem avisos ou recusas. O `check` valida primeiro o ADC e, se estiver ativo, testa `SELECT 1` no BigQuery.

### O que vem instalado

Requisitos mínimos do ambiente: `Python >= 3.13` (fixado em [`.python-version`](../.python-version)), `uv >= 0.11.0` e build backend `uv_build` (`>=0.11.0,<1.0.0`).

| Área | Pacotes |
|---|---|
| Google Cloud | `google-cloud-bigquery[bqstorage]`, `google-auth`, `google-api-core` |
| Dados locais | `duckdb`, `polars`, `pyarrow`, `rapidfuzz`, `tzdata` (Windows) |
| Config | `pydantic`, `pydantic-settings` |
| Dev e notebooks | `pytest`, `ruff`, `sqruff`, `prek`, `marimo[sql]` (traz `sqlglot[c]`) |
| Site estático (grupo opcional `docs`) | `mkdocs` (`<2`), `mkdocs-material`, `mkdocs-marimo` |
| ML tabular (grupo opcional `ml`) | `scikit-learn`, `lightgbm` (via `uv sync --group ml`, sem `pandas`) |
| Ferramentas isoladas (`uv tool`) | `modal`, `scrapling` (fora do `.venv`, sem inflar o ambiente local) |

## Onde processar: nuvem, disco ou memória

Em máquinas de **8 GB de RAM**, o objetivo não é forçar dezenas de milhões de linhas para a memória — é evitar que elas cheguem até lá:

1. **Agregue no BigQuery** (`q`, `q_arquivo`) e traga só o resultado reduzido.
2. **Materialize um recorte** no DuckDB local com `para_duckdb()` (streaming por lotes Arrow, `memory_limit='2GB'` por padrão) e itere sem custo.
3. **Out-of-core local:** para `GROUP BY`, `JOIN` e `ORDER BY` maiores que a RAM disponível, prefira o DuckDB (que faz *spill* em disco) usando `conectar_duckdb()`.

## Consultando o BigQuery

```python
from datalab.analise import custo, q, q_arquivo, para_duckdb, conectar_duckdb

custo("SELECT sigla_uf, AVG(ideb) FROM `basedosdados.br_inep_ideb.municipio` GROUP BY 1")
df = q("SELECT sigla_uf, AVG(ideb) AS media FROM `basedosdados.br_inep_ideb.municipio` GROUP BY 1")
df_sql = q_arquivo("sql/ideb_por_uf.sql")
para_duckdb(
    "SELECT * FROM `basedosdados.br_inep_ideb.municipio` WHERE ano = 2025", tabela="ideb_2025"
)
con = conectar_duckdb()
```

Pela CLI (no PowerShell, use aspas simples para proteger os backticks `` ` ``):

```powershell
uv run datalab config
uv run datalab sql --custo 'SELECT * FROM `basedosdados.br_inep_ideb.municipio`'
uv run datalab sql -f sql/ideb_por_uf.sql
```

### Controle de custos e limites

O BigQuery cobra pelos **bytes das colunas lidas**, não pelas linhas devolvidas — `LIMIT` não reduz a cobrança; poda de colunas (`SELECT col1, col2`) e filtros em colunas particionadas reduzem. Medido em `basedosdados.br_ms_sim.microdados` (36,7 M linhas, 10,15 GiB, particionada por ano):

| Query | Bytes lidos |
|---|---:|
| `SELECT *` ou `SELECT * LIMIT 1000` | 10,148 GiB |
| 4 colunas, todos os anos | 1,044 GiB |
| 4 colunas + `WHERE ano = 2023` | 0,042 GiB (**241,6x menor**) |
| `COUNT(*)` | 0 bytes (metadado) |

- **`custo()` / `--custo`:** usa *dry run* gratuito antes de executar. Em tabelas com **Row-Level Security (RLS)** ou DDL (como `basedosdados.br_ms_sia.producao_ambulatorial`), o BigQuery pode devolver `None` em `total_bytes_processed` no dry run — nesse caso o comando avisa sem quebrar.
- **Teto no servidor (`BIGQUERY_MAXIMO_BYTES`):** padrão de **100 GiB** (`Settings.bigquery_maximo_bytes`, configurável via `.env`). O Google recusa antes de executar se a consulta passar desse limite.
- **Teto por consulta (`teto_gb` / `--teto-gb`):** opcional e por chamada; valida o dry run e aplica `maximum_bytes_billed` específico na execução (inclusive permitindo subir acima de 100 GiB quando desejado).
- **Sem região fixa:** `cliente_bigquery()` deixa `location=None` para o BigQuery inferir a região das tabelas referenciadas (`basedosdados` e `bigquery-public-data` vivem em `US`; fixar `southamerica-east1` geraria erro `Forbidden`). Ao **criar** um dataset seu, passe `cliente_bigquery(location="southamerica-east1")`.

## Catálogo e favoritos

```powershell
uv run datalab catalogo
```

Varre o projeto público `basedosdados` usando chamadas de metadados (`list_datasets`, `list_tables`, `__TABLES__`, `get_table`) e dry runs de leitura (`SELECT 1 ... LIMIT 0`). *Observação:* consultas a `INFORMATION_SCHEMA.COLUMNS` têm cobrança mínima de 10 MiB cada (cobertas pela franquia gratuita mensal de 1 TiB).

Arquivos gerados e versionados em `catalogo/`:

| Arquivo | Papel |
|---|---|
| [`catalogo/basedosdados.csv`](../catalogo/basedosdados.csv) | 1 linha por tabela; fonte consultável no DuckDB/Polars e rastreável por `git diff` |
| [`catalogo/basedosdados.md`](../catalogo/basedosdados.md) | Resumo agrupado por prefixo para leitura |
| [`catalogo/favoritos.csv`](../catalogo/favoritos.csv) | Lista enxuta editável (`dataset,status,ultima_utilizacao`) com seus 27 favoritos e 3 pendências |
| [`catalogo/favoritos.md`](../catalogo/favoritos.md) | Cruzamento automático de `favoritos.csv` com `basedosdados.csv` (gerado ao rodar `datalab catalogo`) |

Falhas que não são `403 Forbidden` (como `401 Unauthorized` por token expirado ou erros de rede `503`) abortam a sobrescrita para não gravar falsos negativos no repositório.

## Notebooks (marimo) e consultas versionadas

```text
notebooks/00_comeco.py           ponto de partida: custo, q_arquivo, para_duckdb e mo.sql
notebooks/primeira_infancia.py   consulta interativa com botões na view br_abrinq_oca
sql/ideb_por_uf.sql              IDEB por UF e rede (INEP)
sql/custo_colunas.sql            experimento de poda de colunas no Censo Escolar (455 cols)
```

Os notebooks usam **marimo** (arquivos `.py` limpos para o `git diff`):

```powershell
uv run marimo edit notebooks/00_comeco.py
```

### Regras de segurança nos notebooks

1. **Célula SQL (`mo.sql`) apenas para o DuckDB local; células Python (`q()`, `q_arquivo()`) para o BigQuery.** O `mo.sql` executa direto no engine sem passar por `custo()` ou `teto_gb`.
2. **Travas em `pyproject.toml` (`[tool.marimo.runtime]`):** `on_cell_change = "lazy"` (não reexecuta células dependentes automaticamente), `auto_instantiate = false` (não roda tudo ao abrir no editor) e `default_sql_output = "native"` (retorna relação preguiçosa no DuckDB para poupar os 8 GB de RAM).
3. **Atenção ao `marimo run`:** o modo app força execução automática de todas as células, ignorando `lazy` — prefira `marimo edit` ou proteja consultas pesadas com `mo.ui.run_button` (como em `notebooks/primeira_infancia.py`).

## Site estático e GitHub Pages

Os estudos, apontamentos e análises publicáveis ficam em [`site_docs/`](../site_docs/), configurados em [`mkdocs.yml`](../mkdocs.yml) com **MkDocs 1.6**, **Material for MkDocs (`9.8.x`)**, **`mkdocs-marimo`**, **`mkdocstrings[python]`**, **`git-revision-date-localized`**, **`glightbox`** e **`mkdocs-llmstxt`**, com deploy automatizado em [`.github/workflows/pages.yml`](../.github/workflows/pages.yml) (`actions/deploy-pages`, sem branch `gh-pages`).

```powershell
uv sync --group docs                  # instala o grupo opcional de documentacao
uv run --group docs mkdocs serve      # previa local em http://127.0.0.1:8000/datalab/
uv run --group docs mkdocs build --strict
```

- **Segurança de `docs/` e velocidade de build:** `docs_dir` aponta para `site_docs/` (e `pymdownx.snippets` fica restrito a `sql/` e `catalogo/`) — nunca para `docs/` nem `.`, que guardam arquivos locais sensíveis ignorados pelo Git (`docs/*`). O hook [`src/datalab/mkdocs_hooks.py`](../src/datalab/mkdocs_hooks.py) bloqueia qualquer tentativa de apontar `docs_dir` ou `pymdownx.snippets` para `docs/`, `.` ou pastas sensíveis (falhando fechado se `pymdownx.snippets.base_path` for omitido ou vazio), confina `!marimo_file` e `marimo-embed-file` às pastas públicas (`notebooks/publicos/` e `site_docs/`), corrige a leitura UTF-8 no Windows (`cp1252`), destaca código Python com Pygments, desembrulha `<p><marimo-island>`, remove o bundle CDN de páginas sem ilhas e aplica *short-circuit* em páginas sem `{marimo}`. A suíte `tests/test_docs_site.py` também valida o `mkdocs.yml` diretamente em disco (sem depender só de `hooks:`), preparando eventual migração futura para o [Zensical](https://zensical.org/) antes do fim do suporte de segurança do Material 9.x em **5 de maio de 2027**.
- **Fórmulas, API e tags:** equações KaTeX usam `\(...\)` e `$$...$$` (sem `$` simples para preservar preços); `mkdocstrings` gera a referência de `src/datalab/` por AST estática; e `site_docs/tags.md` indexa as páginas por assunto (`<!-- material/tags -->`).
- **Notebooks com BigQuery vs. WebAssembly:** blocos `{marimo}` e arquivos em `notebooks/publicos/` rodam no navegador (WASM) sem credenciais GCP; notebooks que consultam o BigQuery (`notebooks/00_comeco.py`, `notebooks/primeira_infancia.py`) continuam rodando localmente com ADC e podem ser publicados como snapshot estático (`uv run marimo export html ... -o site_docs/relatorios/...html`), artigo Markdown (`marimo export md`) ou a partir de um recorte agregado pequeno.
- **Ativação no GitHub:** em **Settings → Pages → Source**, escolha **GitHub Actions**. Como `Vitor-rs/datalab` está privado, lembre-se de que no plano GitHub Free o Pages exige repositório público (repositórios privados exigem Pro/Team/Enterprise).

## Projeto no GCP

| Recurso | Valor |
|---|---|
| Project ID | `datalab-io` |
| Project number | `605860173974` |
| Região padrão (dados próprios) | `southamerica-east1` |
| Service account | `datalab-service-acc@datalab-io.iam.gserviceaccount.com` |

## Segredos e chaves de API entre dois PCs

No estado atual, o `datalab` usa **apenas ADC** (`gcloud auth application-default login`) — nenhuma chave de API é necessária para BigQuery, DuckDB, Polars, marimo ou MCP. O arquivo `.env` local (ignorado pelo Git) é opcional e aceita apenas `GOOGLE_CLOUD_PROJECT` e `BIGQUERY_MAXIMO_BYTES`.

Quando você passar a usar chaves externas (Kaggle, HuggingFace, Gemini, OpenAI, etc.) nos dois computadores (`Vitor-pc` e `ASUS-Wizard-Navirai`), evite enviar `.env` para o GitHub ou tentar ler de **GitHub Actions Secrets** (eles são *write-only* para uso local: depois de salvos, não podem ser lidos de volta).

**Caminhos recomendados:**

1. **GCP Secret Manager no próprio `datalab-io` (já ativo, grátis até 6 versões ativas, usa o mesmo ADC):**
   ```powershell
   # Enviar seu .env local no PC principal
   gcloud secrets versions add datalab-env --data-file=.env --project=datalab-io

   # Puxar no outro PC após git pull
   gcloud secrets versions access latest --secret=datalab-env --project=datalab-io | Set-Content -Encoding utf8 .env
   ```
   *(Crie o segredo uma única vez com `gcloud secrets create datalab-env --replication-policy=automatic --project=datalab-io`.)*
2. **Cofre cross-projeto (se quiser gerenciar chaves de vários repositórios):** **Bitwarden Secrets Manager**, **Infisical** ou **Doppler** injetam variáveis direto em memória (`infisical run -- ...` / `doppler run -- ...`) nos dois Windows sem arquivo em texto puro no disco.
3. **Criptografado no próprio Git (100% offline/sem SaaS):** **`dotenvx`** ou **`SOPS + age`**, versionando `.env.enc` no repositório e copiando apenas uma chave mestra entre os dois PCs.

## GPU no Modal, quando precisar

O diretório `nuvem/` guarda scripts remotos sem adicionar `modal` ou `torch` ao `.venv` local de 8 GB:

```powershell
uv tool install modal
modal setup
$env:PYTHONIOENCODING = "utf-8"; modal run nuvem/exemplo_gpu.py
```

Defina `$env:PYTHONIOENCODING = "utf-8"` no PowerShell para o CLI do Modal não falhar em cp1252 ao imprimir `✓`. Padrão de trabalho: agregue no BigQuery primeiro, envie apenas o recorte ao Modal.

## Conectores MCP

[`.mcp.json`](../.mcp.json) registra o servidor `bigquery` via [MCP Toolbox for Databases](https://github.com/googleapis/mcp-toolbox) autenticado pelo mesmo ADC, com `BIGQUERY_MAXIMUM_BYTES_BILLED` em `107374182400` (100 GiB) e `BIGQUERY_WRITE_MODE` em `protected` (permite `SELECT` e tabelas temporárias de sessão sem risco de escrita acidental em datasets permanentes). Se precisar criar tabelas permanentes via agente, altere temporariamente para `allowed`.

## Linting e qualidade automáticos

O repositório é **Python + SQL (BigQuery)** — sem toolchain Node/JS nem `package.json` (há apenas um pequeno script estático de sincronização de tema do site em [`site_docs/assets/javascripts/marimo-theme.js`](../site_docs/assets/javascripts/marimo-theme.js)). Por isso, **ESLint e Prettier não são necessários aqui**: no Python, o **Ruff** já acumula lint (papel do ESLint) e formatação (papel do Prettier) em um único binário Rust; no SQL, o **sqruff** faz o mesmo para BigQuery; e o **prek** (também em Rust, compatível com `.pre-commit-config.yaml`) automatiza os ganchos do Git sem criar ambientes virtuais extras.

As verificações rodam automaticamente em **três camadas**:

1. **No VS Code (tempo real e ao salvar com `Ctrl+S`):** Ruff formata, organiza imports e corrige `.py` (com `force-exclude = true` no `pyproject.toml`, preservando a serialização própria do marimo em `notebooks/`); `Quary.sqruff` formata `.sql`; `even-better-toml` formata `.toml` (alinhado a 4 espaços e 100 colunas); `redhat.vscode-yaml` valida e formata `.yml`/`.yaml`; JSON/JSONC usam o formatador nativo do VS Code; e [`.editorconfig`](../.editorconfig) padroniza `LF` e indentação. `eslint.enable` e `prettier.enable` ficam `false` **apenas neste workspace** para poupar RAM nos PCs de 8 GB sem afetar seus outros projetos JS/TS.
2. **No `git commit` (`prek`):** [`.pre-commit-config.yaml`](../.pre-commit-config.yaml) executa checagens de higiene/segurança nativas em Rust (`check-merge-conflict`, `check-toml`, `check-yaml`, `check-json`, `check-added-large-files`, `detect-private-key`, `check-case-conflict`, `check-illegal-windows-names`, `fix-byte-order-marker`, `mixed-line-ending`, `trailing-whitespace`, `end-of-file-fixer`) seguidas de `ruff check --fix`, `ruff format`, `sqruff fix` e `sqruff lint` (para barrar também violações SQL não auto-corrigíveis antes do push) usando exatamente as versões travadas em `uv.lock`. Ative uma vez por computador com `uv run prek install`.
3. **No GitHub (CI):** [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) valida `ruff check`, `ruff format --check`, `sqruff lint`, `marimo check`, higiene do `prek` e `pytest` em todo push ou pull request para `main`.

Para rodar manualmente a qualquer momento:

```powershell
uv run ruff check .
uv run ruff format --check .
uv run sqruff lint sql/
uv run marimo check notebooks/
uv run prek run --all-files
uv run pytest -q
```

## Editor

As configurações do VS Code ficam unificadas em `.vscode/` (sem `.code-workspace` redundante), complementadas por [`.editorconfig`](../.editorconfig):

- [`.vscode/settings.json`](../.vscode/settings.json): Ruff (`filesystemFirst`) no `Ctrl+S`, `sqruff` em SQL, `even-better-toml` em TOML (4 espaços/100 colunas), `redhat.vscode-yaml` em YAML, formatador nativo em JSON/JSONC, `eslint.enable` e `prettier.enable` desabilitados neste workspace, `markdownlint.configFile`/`configPointer` apontando para `[tool.markdownlint-cli2]` no `pyproject.toml` (ignora catálogos/skills), `files.eol` em `LF`, `pytest` ativo e `marimo.notebookFileRoot` na raiz. Não declaramos `python.defaultInterpreterPath` para que a extensão encontre o `.venv` da raiz de forma portátil.
- [`.vscode/extensions.json`](../.vscode/extensions.json): 9 extensões recomendadas (`Python`, `debugpy`, `marimo`, `Ruff`, `sqruff`, `Even Better TOML`, `YAML`, `EditorConfig` e `DotENV`).
- [`.vscode/launch.json`](../.vscode/launch.json): 4 perfis `debugpy` (`datalab: config`, `datalab: escolher argumentos`, `pytest: suite inteira` e `pytest: teste selecionado`).

## Em outro computador

O que **não** viaja no Git: `.venv/`, `data/`, `site/`, `notebooks/__marimo__/`, `.obsidian/`, `.env` e arquivos locais em `docs/` (apenas `docs/guide.md` é versionado).

1. Instale os pré-requisitos no Windows (e reinicie o terminal para atualizar o `PATH`):
   ```powershell
   winget install --id astral-sh.uv -e
   winget install --id Google.CloudSDK -e
   winget install --id OpenJS.NodeJS.LTS -e
   winget install --id Git.Git -e
   npm install -g @toolbox-sdk/server
   ```
2. Clone, crie o ambiente e autentique o GCP:
   ```powershell
   git clone https://github.com/Vitor-rs/datalab.git
   cd datalab
   uv sync
   uv run prek install
   gcloud config configurations create datalab
   gcloud config set project datalab-io
   gcloud config set compute/region southamerica-east1
   gcloud config set billing/quota_project datalab-io
   gcloud auth login
   gcloud auth application-default login
   gcloud auth application-default set-quota-project datalab-io
   ```
3. Valide tudo:
   ```powershell
   toolbox --version
   uv run datalab check
   ```
4. Manutenção de disco (útil em SSDs de ~256 GB): execute `uv cache prune` ocasionalmente para limpar rodas antigas em `%LOCALAPPDATA%\uv\cache`.
