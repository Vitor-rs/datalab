# datalab

Laboratório de dados sobre o projeto **`datalab-io`** no Google Cloud.
Projeto base `uv`, sem exercícios e sem automação — ambiente pronto, catálogo da Base
dos Dados e um notebook de partida.

**Para estudar:** [Onde processar](#onde-processar-nuvem-disco-ou-memória) · [Consultando o BigQuery](#consultando-o-bigquery) · [Catálogo](#catálogo-da-base-dos-dados) · [Notebooks](#notebooks-marimo-e-consultas-versionadas)

**Infraestrutura:** [Projeto no GCP](#projeto-no-gcp) · [Autenticação](#autenticação) · [Modal](#gpu-no-modal-quando-precisar) · [MCP](#conectores-mcp) · [Editor](#editor) · [Em outro computador](#em-outro-computador)

## Começando

```bash
uv sync
```

Autenticação (uma vez por máquina):

```bash
gcloud config configurations activate datalab
gcloud auth application-default login
```

Depois, confira:

```bash
uv run datalab check
```

O `check` confirma que a credencial existe e que o BigQuery responde.

## O que vem instalado

| Área | Pacotes |
|---|---|
| Google Cloud | `google-cloud-bigquery[bqstorage]` |
| Dados | `duckdb`, `polars` (+ `pyarrow` via BigQuery) |
| Config | `pydantic-settings` |
| Dev | `pytest`, `ruff` |
| Notebook | `marimo[sql]` (com `sqlglot`, para as dependências entre células SQL) |

## Onde processar: nuvem, disco ou memória

A pergunta certa não é "qual engine aguenta 50 milhões de linhas" — é **nunca deixar as 50
milhões chegarem na RAM**. Três camadas, nesta ordem:

1. **Agregue no BigQuery** e traga só o resultado (`q`, `q_arquivo`). Resolve a maioria.
2. **Materialize um recorte** com `para_duckdb()` e itere local de graça.
3. **Só então** out-of-core — e aqui há uma diferença que importa: o DuckDB documenta
   *spilling to disk* para `GROUP BY`, `JOIN`, `ORDER BY` e window; o streaming do Polars
   ainda **não** cobre group-by, join e sort. Maior que a RAM hoje é trabalho do DuckDB.

### O hábito que mais economiza

Medido em `basedosdados.br_ms_sim.microdados` (36,7 M linhas, 10,15 GiB, particionada por ano):

| Query | Bytes lidos |
|---|---:|
| `SELECT *` | 10,148 GiB |
| `SELECT * LIMIT 1000` | 10,148 GiB — **`LIMIT` não desconta nada** |
| 4 colunas, todos os anos | 1,044 GiB |
| 4 colunas + `WHERE ano=2023` | 0,042 GiB — **243x mais barato** |
| `COUNT(*)` | 0 bytes (só metadado) |

Rode `custo()` antes. É grátis e responde em segundos.

### Três armadilhas medidas neste projeto

`para_duckdb()` traz em lotes via `to_arrow_iterable`, não `to_arrow`. Materializar tudo em
memória antes de gravar anularia a função: ela só aceitaria o que já cabia na RAM.

E o resultado vazio precisa de tratamento próprio: com `total_rows` None (DDL, script) o SDK
devolve `_EmptyRowIterator`, cujo lote tem **zero colunas** — e o DuckDB recusa registrar
tabela sem coluna. Hoje `para_duckdb()` cria a tabela vazia a partir do schema do job e, se
não houver schema nenhum (DDL puro), levanta `ValueError` explicando que não há o que
materializar. A carga roda numa transação: falha no meio faz rollback e preserva a tabela
anterior.

E `to_arrow_iterable` **não** cria o cliente da BigQuery Storage API sozinho — `to_arrow`
cria, ele não. Sem passar na mão, cai na paginação REST: medido, 3,87 M linhas levaram
302,1s sem o cliente e 19,4s com ele. Quinze vezes, em silêncio.

### O que não adotamos, e por quê

**Ibis** é de fato o adaptador unificado pronto, cobre BigQuery, DuckDB e Polars. Ficou de
fora por um motivo específico: ele esconde o SQL, e é o SQL que determina a conta — para
quem está estudando, esconder é justamente o contrário do que se quer. **bigframes** existe
e é sério, mas puxa dependências pesadas e cobra além da query. **DataFusion** e **Daft**
cobrem terreno que o DuckDB já cobre.

Parquet e Arrow são a cola entre as três engines — é por isso que um adaptador caseiro não
faz falta. O `q()` já faz `pl.from_arrow(...)` e o `para_duckdb()` registra Arrow direto.

## Consultando o BigQuery

```python
from datalab.analise import q, custo, para_duckdb

custo("SELECT * FROM `bigquery-public-data.usa_names.usa_1910_2013`")  # bytes, sem rodar
q("SELECT name, SUM(number) AS total FROM ... GROUP BY name")  # polars.DataFrame
para_duckdb("SELECT ...", tabela="nomes")  # baixa para o DuckDB
```

Pela linha de comando — **aspas simples**, porque o backtick do BigQuery vira substituição
de comando dentro de aspas duplas no bash:

```bash
uv run datalab sql --custo 'SELECT * FROM `bigquery-public-data.usa_names.usa_1910_2013`'
uv run datalab sql 'SELECT name, SUM(number) AS t FROM ... GROUP BY name LIMIT 5'
```

`custo()` usa *dry run*: estima os bytes sem executar e sem cobrar. O teto (`teto_gb`, ou
`--teto-gb`) é opcional e vem desligado — travar exploração custaria mais do que a conta
que evitaria. `para_duckdb()` existe para parar de pagar leitura repetida: puxe uma vez,
itere localmente à vontade.

**Nenhum cliente fixa região.** Não é descuido: `bigquery-public-data` e `basedosdados`
vivem na multirregião `US`, e um cliente preso em `southamerica-east1` responde
`Forbidden ... or perhaps it does not exist` — que parece falta de permissão e manda você
caçar IAM à toa. Sem `location`, o BigQuery infere a região das tabelas citadas. Para
**criar** dataset seu, passe a região: `cliente_bigquery(location="southamerica-east1")`.

Custo: o BigQuery cobra pelos **bytes lidos**, não pelas linhas retornadas — `LIMIT` não
reduz a conta. Use `dry_run` antes de qualquer query grande.

## Catálogo da Base dos Dados

```bash
uv run datalab catalogo          # varre e regrava catalogo/
```

A Base dos Dados publica tudo como dataset público no BigQuery, então **não é preciso API
nem scraping**: o próprio BigQuery se descreve, e o ADC que você já tem basta. A varredura
usa só chamadas de metadados e *dry runs* — custo zero.

Saem dois arquivos da mesma varredura:

| Arquivo | Para quê |
|---|---|
| `catalogo/basedosdados.csv` | o dado — o git compara, o DuckDB consulta |
| `catalogo/basedosdados.md` | o mesmo, agrupado por órgão, para ler |

**O CSV é versionado de propósito.** Quando a Base dos Dados renomeia um dataset ou uma
tabela — ainda que por uma letra — o `git diff` mostra exatamente o que mudou. É o que não
dá para perceber olhando o site.

Por isso a varredura é conservadora: erro que **não** é falta de acesso (503, quota,
timeout) não vira "não consultável" no arquivo. O comando lista os datasets que falharam,
sai com código 1 e não sobrescreve o catálogo anterior; os dois arquivos são gravados de
forma atômica (temporário + `os.replace`). `--forcar` grava mesmo assim, se você aceitar o
buraco.

Escolhi CSV e não XLSX porque planilha é binária: o git não faz diff dela, e era justamente
o diff que você queria. E o Markdown é gerado, não mantido à mão.

```sql
-- o catálogo é uma tabela: consulte com DuckDB, sem baixar nada
SELECT dataset, COUNT(*) tabelas, SUM(linhas) linhas
FROM read_csv_auto('catalogo/basedosdados.csv')
WHERE dataset LIKE '%inep%' GROUP BY 1 ORDER BY 3 DESC;
```

Nem todo dataset é consultável: a coluna `consultavel` registra isso, medido por dry run em
vez de suposto. Na varredura de referência (06/11/2026), **317 dos 321** datasets
responderam — o acervo é quase todo aberto. Os 4 que negam leitura ficam sem tamanho no
CSV de propósito: ausência de acesso não é zero. Dataset sem nenhuma tabela não entra no
catálogo — não há linha para representar, e hoje são 4.

### Favoritos e o mapeamento pessoal

O acervo inteiro é uma coisa; o recorte que **você** usa é outra. O BigQuery não expõe as
estrelas do Explorer por API, então os prints em [`resources/Captures/`](../resources/Captures/)
são a fonte da verdade: um OCR + leitura dos pixels da estrela montou o mapa uma vez
(o script não está no repositório: atualizar agora é editar os CSV), cruzado com metadados do BigQuery e com o histórico de jobs (coluna
`ultima_utilizacao` = última consulta executada, não a última visita ao console).

| arquivo | para quê |
|---|---|
| `catalogo/favoritos.csv` | uma linha por tabela, com `favorito` (sim/nao/desconhecido), `print`, `ultima_utilizacao`, linhas, bytes e colunas |
| `catalogo/favoritos-datasets.csv` | uma linha por dataset, com totais |
| `catalogo/favoritos.json` | o mesmo, aninhado, para código |
| `catalogo/favoritos.md` | a leitura: favoritos, tabelas de cada um e pendências |

```python
import polars as pl

favoritos = pl.read_csv("catalogo/favoritos.csv")
favoritos.filter(pl.col("favorito") == "sim").sort("dataset", "tabela")
```

O que ficou fora fica explícito: dataset com a estrela coberta pelo tooltip, ou que não
entrou em nenhum print, vira `desconhecido` — o mapa diz isso em vez de fingir que são
"não favoritos", e os totais estão em `catalogo/favoritos.md`. Ver o README da pasta de
capturas para a metodologia e as limitações.

## Notebooks (marimo) e consultas versionadas

```
notebooks/00_comeco.py       ponto de partida — .py puro, não JSON
notebooks/inep_dados.py      exploração da primeira infância (Base dos Dados)
sql/ideb_por_uf.sql          IDEB por UF e rede, dado do INEP
sql/custo_colunas.sql        a lição de custo, na sua fonte principal
```

Os notebooks são **marimo**, não Jupyter. O arquivo é `.py` de verdade: o `git diff` mostra
código, não JSON com saída embutida. O Ruff linta os notebooks e ignora quatro regras que
o serializador do marimo desfaz a cada save: `F541` (a célula SQL sempre vira f-string),
`F841` (o resultado da célula SQL vira variável quando ninguém a consome), `I001` (ordem
dos imports da célula de setup) e `E501` (célula de prosa `mo.md` é serializada como uma
linha só). O **formatador** fica desligado para `notebooks/*.py` pelo mesmo motivo — com
`engine=local` o marimo escreve sem vírgula final e o `ruff format` a recoloca, criando um
laço. Nenhum desses ignores esconde defeito em código que você escreve.

Abra pela extensão `marimo-team.vscode-marimo` (já nas recomendadas). No navegador:

```bash
uv run marimo edit notebooks/00_comeco.py
```

### A célula SQL — e a regra que evita fatura

Marimo tem célula SQL **com realce de sintaxe de verdade**, porque a extensão marca a
célula com a linguagem `sql` nativa do editor. É exatamente o que a Microsoft respondeu que
não faria para `%%sql` no Jupyter. No arquivo ela vira `mo.sql(...)`, e por baixo roda
DuckDB — que consulta tanto o `data/datalab.duckdb` (via `ATTACH`) quanto um DataFrame
polars que esteja na memória do notebook.

**A regra: célula SQL para o DuckDB local, célula Python para o BigQuery.**

Não é preferência. `mo.sql(query, engine=...)` aceita conexão SQLAlchemy — inclusive de
BigQuery — e chama `engine.execute(query)` direto. Lendo o fonte do marimo (`_sql/sql.py` e
`_sql/engines/`), não há uma ocorrência de `dry_run`, `billed` ou `estimate`: uma célula SQL
apontada ao BigQuery **não passa pelo `custo()` nem pelo `teto_gb`**. Seria um `SELECT *`
numa tabela de bilhões de linhas a um Ctrl+Enter de distância, sem estimativa.

### Três travas no `pyproject.toml`

```toml
[tool.marimo.runtime]
on_cell_change = "lazy"        # não reexecuta célula sozinha
auto_instantiate = false       # não roda tudo ao abrir
default_sql_output = "native"  # relação preguiçosa, não materializa na RAM
```

As duas primeiras existem porque o marimo é **reativo**: por padrão, mexer numa célula
reroda as que dependem dela. Num notebook em que uma célula chama `q()`, isso tem preço em
bytes lidos. Com `lazy`, a célula fica marcada como desatualizada e espera você mandar
rodar. A terceira é por causa dos 8 GB de RAM.

**Atenção a um buraco:** `marimo run` (modo app, só leitura) **força autorun** e ignora o
`lazy`. No `kernel_lifecycle.py` do marimo o comentário é literal — *"Run mode forces
autorun"*. Se um dia você servir o notebook como app, todas as células executam, inclusive
as que consultam o BigQuery. Para editar, use `marimo edit`.

### O que a lição de custo mede

`sql/custo_colunas.sql` consulta `br_inep_censo_escolar.escola`, que tem **455 colunas**.
Rode com `--custo`, troque a lista de colunas por `*`, rode de novo. A diferença aparece na
hora, e a estimativa é gratuita.

Duas âncoras para calibrar: varrer o **ENEM inteiro** (todos os datasets `br_inep_enem*`,
66,25 GiB) custa **~US$ 0,40** e cabe **~15 vezes** no free tier mensal de 1 TiB — dinheiro
não é sua restrição. Já um `SELECT *` em `br_ms_sia.producao_ambulatorial` são **2,17 TiB**,
o dobro da franquia numa query só.

### Teto de bytes, aplicado pelo Google

`Settings.bigquery_maximo_bytes` (100 GiB) vira `maximum_bytes_billed` no cliente. O Google
**recusa a query antes de executar e não cobra** — diferente do `teto_gb` do `analise.py`,
que é do lado do cliente e opcional. Testado: aquele `SELECT *` de 2,17 TiB volta como
`bytesBilledLimitExceeded`. No trabalho normal nunca dispara: um dataset por vez fica em
poucos GiB. O prefixo `br_inep*` inteiro, com ENEM (66,25 GiB) e SAEB, soma **~147 GiB** —
uma varredura ampla assim seria barrada pelo teto, que é exatamente o que ele existe para
fazer.

### Dois comandos da paleta do marimo

- **Run stale cells** — com `on_cell_change = "lazy"`, editar não reexecuta nada; as
  células ficam marcadas e você manda rodar.
- **Create setup cell** — cria a célula do topo, que roda antes de todas e dispensa
  devolver os imports célula a célula. O `00_comeco.py` já usa.

## Projeto no GCP

| Recurso | Valor |
|---|---|
| Project ID | `datalab-io` |
| Project number | `605860173974` |
| Região (dados) | `southamerica-east1` |
| Service account | `datalab-service-acc@datalab-io.iam.gserviceaccount.com` |

## Autenticação

Só ADC: `gcloud auth application-default login`, uma vez por máquina. Nenhum segredo viaja
entre máquinas, porque nenhum código do laboratório lê segredo.

As chaves de API criadas no Console continuam lá, sem uso aqui: se a requisição já leva um
access token OAuth 2.0 do mesmo projeto, o Google **ignora** a chave, e o ADC entrega
exatamente esse token.

Os dois segredos antigos (`datalab-api-key` e `datalab-oauth-client`) seguem guardados no
Secret Manager do projeto. Se um dia precisar do cliente OAuth para Drive ou Sheets:

```bash
gcloud secrets versions access latest --secret=datalab-oauth-client --project=datalab-io
```

Vale guardar: desde 2025 o Google armazena o `client_secret.json` com hash e ele só pode
ser baixado **uma vez** do Console. Perdeu o segredo, rotaciona.

## GPU no Modal, quando precisar

O BigQuery resolve dado grande; ele não resolve GPU. Para treino, inferência ou estatística
pesada, o caminho é o Modal — e ele entra **sem uma linha no `pyproject.toml`**:

```bash
uv tool install modal    # isolado, fora do projeto
modal setup              # uma vez, se ~/.modal.toml não existir
modal run nuvem/exemplo_gpu.py
```

A imagem remota é declarada dentro do próprio arquivo com `modal.Image`, então `torch` e
companhia são instalados no container do Modal, **nunca** no seu laptop. Verificado:

```
GPU remota: {'gpu': 'Tesla T4, 15360 MiB'}
```

A pasta chama-se `nuvem/` e não `modal/` de propósito: uma pasta com esse nome sombrearia
o pacote `modal` no import.

**No Windows, exporte `PYTHONIOENCODING=utf-8` antes do `modal run`.** O CLI do Modal
imprime `✓` e o console em cp1252 derruba o comando com `charmap codec can't encode`.

O padrão para este projeto: **agregue no BigQuery, treine no Modal**. O SQL reduz bilhões
de linhas ao recorte que interessa e só o recorte atravessa a rede. Mandar tabela bruta para
lá é pagar leitura e transferência para fazer na GPU um filtro que o SQL faz de graça.

## Conectores MCP

`.mcp.json` registra um servidor, autenticado pelo **ADC** (`gcloud auth
application-default login`) — sem OAuth, sem chave de API, sem token que expira.

- **bigquery** — [MCP Toolbox for Databases](https://github.com/googleapis/genai-toolbox)
  do Google, config `--prebuilt bigquery`. 9 ferramentas: `list_dataset_ids`,
  `get_dataset_info`, `list_table_ids`, `get_table_info`, `execute_sql`,
  `analyze_contribution`, `ask_data_insights`, `search_catalog`, `forecast`.

O `execute_sql` do toolbox **escreve**: `BIGQUERY_WRITE_MODE=allowed` no `.mcp.json` —
que é também o default do prebuilt — deixa DML e DDL passarem com a sua credencial ADC.
É escolha consciente, para não travar exploração. O `BIGQUERY_MAXIMUM_BYTES_BILLED` fica
como trava de custo, agora em 100 GiB (era 1 GB, que barraria consulta legítima do INEP).

Se um dia quiser apertar: `protected` confina a escrita ao dataset temporário da sessão
(ainda dá `CREATE TEMP TABLE`), e `blocked` deixa só `SELECT`.

### Onde fica o `.mcp.json`

Na **raiz do repositório**, e é lá que deve ficar: é a convenção de MCP com escopo de
projeto do Claude Code, que o carrega ao abrir a pasta. No VS Code, o Copilot usa um
arquivo próprio (`.vscode/mcp.json`, quando você o configurar) — ferramenta diferente,
arquivo diferente. Não duplique.

Só o conector `bigquery` continua registrado. O `cloud-run` saiu: não respondeu uma vez
sequer, e o Modal ocupou o lugar dele. E o `BIGQUERY_LOCATION` foi removido do bloco — ele
prendia a região e faria o conector falhar justamente na Base dos Dados, que vive na
multirregião `US`. Mesma armadilha que o `cliente_bigquery()` já tinha corrigido no código.

### Sobre MCP de Modal e de Colab

**Não existe MCP oficial do Modal** — confirmado na org `modal-labs` no GitHub e no registro
oficial de MCP (busca na web afirma que existe; é falso). O que eles têm de primeira parte
para agentes é `modal skills install --claude`, que instala Agent Skills, não MCP.

O [colab-mcp](https://github.com/googlecolab/colab-mcp) é real e oficial do `googlecolab`,
mas é um *proxy*: expõe uma ferramenta só, e as de notebook chegam pelo frontend do Colab
por websocket depois que você conecta uma aba à mão. Há falha reportada no Windows
(`WinError 10013`). Não instalado.

## Editor

O repositório versiona a configuração do VS Code em `.vscode/`, mais um
`datalab.code-workspace` fino. A divisão é de propósito: abrir a pasta já cria um
workspace no VS Code, e num multi-root **só settings de escopo *resource* sobrevivem** —
os que afetam o editor inteiro são descartados em silêncio. Então a configuração real
mora em `.vscode/` (vale abrindo a pasta ou o arquivo de workspace) e o `.code-workspace`
guarda só o que é de exibição.

O que vem pronto: Ruff como formatador com organize-imports no save, pytest ligado, e
perfis de depuração para a CLI (`datalab: config`, ou escolhendo argumentos) e para o
pytest. Extensões sugeridas em `.vscode/extensions.json`, incluindo a do marimo.

Repare no que **não** está lá: `python.defaultInterpreterPath`. Esse setting quer o
interpretador, não a pasta do ambiente — apontá-lo para `.venv` faz a extensão do Ruff
tentar executar um diretório, falhar com `ENOENT` e cair no `ruff` de outro projeto que
estiver aberto no editor, lintando este repositório com uma versão que não é a do
`pyproject`. A extensão acha o `.venv` da raiz sozinha.

### Por que não há workspace do uv

Porque o workspace não entrega o que ele parece prometer. A doc do uv o define para
*"multiple interconnected packages within a single repository"* e avisa que ele tem
**um** `.venv` e um `requires-python` único para todos os membros — e que *"uv can't
ensure that packages don't import dependencies declared by another workspace member"*.
Projeto de estudo independente quer justamente o contrário: requisitos que podem
divergir e ambiente separado. Medido: `uv sync --package` desinstala as dependências do
outro membro ao trocar de projeto. Para separar dependência sem workspace, use
`[dependency-groups]`, que este `pyproject.toml` já usa (`dev`).

Se um dia existir um segundo pacote de verdade —
o caminho é: `[tool.uv.workspace] members = ["packages/*"]` na raiz, um `pyproject.toml`
por membro, e a dependência entre eles declarada com `[tool.uv.sources]` e
`{ workspace = true }`. Aí o `.code-workspace` passa a listar uma pasta por membro, mais a
raiz — que precisa entrar na lista, porque o único `.venv` está nela.

## Em outro computador

O que **não** vem pelo git (e por isso precisa ser refeito): `.venv/`,
`data/`, `notebooks/__marimo__/` e o material de apoio em `docs/`. O guia é a exceção
versionada de `docs/` (`docs/guide.md`); o resto da pasta é print e rascunho.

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

### 4. Conferir

```bash
toolbox --version
uv run datalab check
```

O `check` confere o ADC e o BigQuery.

Rode o `toolbox --version` **antes** de abrir o Claude: ele confirma que o binário está
instalado e no PATH (o `npm install -g @toolbox-sdk/server` já traz o binário da
plataforma; não há download na primeira execução). Depois disso o conector sobe sozinho.
