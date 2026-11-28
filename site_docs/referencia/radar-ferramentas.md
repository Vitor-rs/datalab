---
tags:
  - referencia
  - arquitetura
  - ferramentas
---

# Radar de ferramentas e viabilidade técnica

Auditoria abrangente de **147 entradas brutas** (**144 ferramentas únicas** após deduplicação e normalização de grafia) frente à arquitetura real do `datalab` — laboratório pessoal de engenharia, análise e ciência de dados em **Python `>=3.13`**, `uv`, **BigQuery (`basedosdados`)**, **DuckDB** (`memory_limit='2GB'`), **Polars**, **PyArrow**, **marimo**, **Modal GPU** (`nuvem/`) e **MkDocs Material + marimo WASM**, operando em **laptops Windows 11 com 8 GB de RAM** e SSD de ~256 GB.

!!! info "Data-base e critério de evidência"
    Todas as versões, licenças, preços, incidentes de segurança e discussões de comunidade refletem verificação técnica atualizada em **novembro de 2026**. Para o panorama operacional do ambiente, consulte também [Ambiente e arquitetura](ambiente.md), [Catálogo de favoritos](favoritos.md) e [Como publicar estudos e notebooks](../apontamentos/publicar-estudos.md).

---

## 1. Resumo executivo e Matriz de Decisão

### 1.1 Deduplicação exata e normalização da lista (147 → 144)

A lista original de curadoria somou **147 entradas brutas**, reduzidas rigorosamente para **144 ferramentas únicas** sem omitir nem fundir produtos distintos:

- **3 duplicatas consolidadas:**
  1. `lightgbm` + `LightGBM` → **LightGBM** (Categoria 1);
  2. `impecable` + `impeccable` → **Impeccable** (`pbakaus/impeccable`, com nota sobre o repositório secundário `dxokal/impecable`, Categoria 6);
  3. `cloudflare` + `cloudflare` → **Cloudflare** (Workers Static Assets, Pages, R2 e Zero Trust Access, Categoria 8).
- **14 correções de digitação / grafia canônica:** `apacher iceberg` → **Apache Iceberg**, `scikit-learns` → **scikit-learn**, `antgropic claude api` → **Anthropic Claude API**, `d-vectors;` → **d-vectors**, `sevala` → **Sevalla** *(by Kinsta)*, `code rabbit` → **CodeRabbit**, `sonar qube` → **SonarQube**, `turbo repo` → **Turborepo**, `nest.js` → **NestJS**, `hono.js` → **Hono**, `express.js` → **Express.js**, `next.js` → **Next.js**, `LLamaIndex` → **LlamaIndex** e `LLamaParse` → **LlamaParse** *(além de `nestjs cloud` mapeado ao nome oficial **NestJS Mau** + **NestJS Observe**)*.

### 1.2 Matriz consolidada por categoria e por veredito

| # | Categoria | Brutas | Únicas | Já no projeto | Adotar agora | Opcional sob demanda | Redundante | Descartar |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| **1** | [Engenharia de Dados, ML Clássico, MLOps & Visualização](#41-categoria-1-engenharia-de-dados-ml-classico-mlops-visualizacao) | 20 | 19 | **5** | **2** | 7 | 2 | 3 |
| **2** | [NLP, Embeddings, Busca Semântica & Grafos](#42-categoria-2-nlp-embeddings-busca-semantica-grafos) | 15 | 15 | 0 | **1** | 9 | 0 | 5 |
| **3** | [Documentos, PDF, OCR, Visão & Web Scraping / Busca](#43-categoria-3-documentos-pdf-ocr-visao-web-scraping-busca) | 16 | 16 | 0 | **1** | 6 | 4 | 5 |
| **4** | [Áudio, Fala/ASR, Diarização, Biometria Vocal & Voz Real-Time](#44-categoria-4-audio-falaasr-diarizacao-biometria-vocal-voz-real-time) | 20 | 20 | 0 | 0 | 8 | 6 | 6 |
| **5** | [APIs de LLMs, Gateways/Roteadores, Serving & CLIs / Interfaces](#45-categoria-5-apis-de-llms-gatewaysroteadores-serving-clis-interfaces) | 18 | 18 | 0 | 0 | 8 | 2 | 8 |
| **6** | [Frameworks de Agentes, RAG, Workflows Low-Code & Agentes de Código / Nicho](#46-categoria-6-frameworks-de-agentes-rag-workflows-low-code-agentes-de-codigo-nicho) | 23 | 22 | 0 | 0 | 8 | 2 | 12 |
| **7** | [Avaliação (Evals), Observabilidade de LLMs & Qualidade / Monitoramento de Código](#47-categoria-7-avaliacao-evals-observabilidade-de-llms-qualidade-monitoramento-de-codigo) | 13 | 13 | 0 | 0 | 6 | 1 | 6 |
| **8** | [Web (Backend/Frontend), Bancos Operacionais, Mensageria, Cloud & Pagamentos](#48-categoria-8-web-backendfrontend-bancos-operacionais-mensageria-cloud-pagamentos) | 22 | 21 | 0 | 0 | 2 | 6 | 13 |
| — | **Total consolidado** | **147** | **144** | **5** | **4** | **54** | **23** | **58** |

**Distribuição percentual (144 ferramentas únicas):**

- **`Já no projeto` — 5 (3,5%):** `DuckDB`, `Polars`, `uv`, `Modal`, `Mermaid.js`.
- **`Adotar agora` — 4 (2,8%):** `RapidFuzz`, `scikit-learn`, `LightGBM`, `Scrapling` (`D4Vinci/Scrapling`).
- **`Opcional sob demanda` — 54 (37,5%):** ferramentas maduras que agregam valor real em trilhas específicas via `[dependency-groups]`, `uvx`/`uv tool`, navegador/WASM, APIs gerenciadas ou **Modal GPU (`nuvem/`)**, sem inflar o `.venv` padrão.
- **`Redundante` — 23 (16,0%):** opções legítimas, porém superadas por ferramentas já presentes no `datalab` ou por vencedoras mais leves/limpas na mesma categoria.
- **`Descartar` — 58 (40,3%):** ferramentas arquivadas/EOL, com incidentes graves de segurança ou licença, incompatíveis com 8 GB de RAM no Windows 11, ou fora do escopo analítico do laboratório.

### 1.3 Maiores ganhos práticos para o `datalab`

| Prioridade | Ferramenta / Combinação | Mecanismo no `datalab` | Por que se destaca |
|---|---|---|---|
| **Adotar agora** | **`RapidFuzz`** (MIT, ~2,5 MB) | `uv add rapidfuzz` (núcleo) | Reconciliação ultrarrápida em C++ para nomes sujos de 5.570 municípios, escolas e órgãos públicos brasileiros (`basedosdados`/IBGE/INEP), complementando DuckDB. |
| **Adotar agora** | **`scikit-learn` + `LightGBM`** (BSD-3 + MIT) | `[dependency-groups] ml` | Ambos adotaram **Narwhals / Arrow PyCapsule** (ML tabular zero-`pandas` direto de Polars), wheels limpos Windows Py 3.13, menor RAM em CPU e TreeSHAP nativo via `pred_contrib=True`. |
| **Adotar agora** | **`Scrapling`** (`D4Vinci/Scrapling`, BSD-3) | `uv tool install` / skill global | Coleta adaptativa de portais `.gov.br` fora da `basedosdados` começando por `Fetcher` (`curl_cffi`, dezenas de MB de RAM) e escalando para navegador stealth só quando necessário. |
| **Destaque sob demanda** | **`Google GenAI SDK` (`google-genai`) + `OpenRouter`** | `[dependency-groups] ai` / `uv run --with` | `google-genai` reutiliza `google-auth` + `pydantic` já instalados (alternando entre AI Studio Free Tier e Vertex AI via ADC); `OpenRouter` concentra todos os demais modelos com ZDR e 0 MB local. |
| **Destaque sob demanda** | **`Cloudflare Workers Static Assets` (+ Zero Trust / R2)** | GitHub Actions (`0 MB` local) | Resolve a limitação de repositório privado do GitHub Free: publica o mesmo `site/` do MkDocs+marimo com banda ilimitada por **$0/mês** sem tornar o repo público nem instalar Node.js localmente. |
| **Destaque sob demanda** | **`Docling` (Modal GPU) + `MarkItDown` (`uvx`)** | `nuvem/` + `uvx markitdown` | `Docling` (MIT + `Granite-Docling-258M`) lidera extração de tabelas complexas em PDFs (INEP/IBGE/DOU, TEDS ~0,89); `MarkItDown` (MIT) converte `.xlsx`/`.docx`/`.pptx` em CPU pura. |
| **Destaque sob demanda** | **`NetworkX` + `graphology` + `sigma.js`** | `[dependency-groups] grafos` + ESM/WASM | `NetworkX` (~5 MB Python puro) analisa redes de municípios/CNPJ/TSE; `graphology` + `sigma.js` (MIT) renderizam milhares de nós em WebGL no marimo WASM / MkDocs com **0 bytes no `.venv`**. |
| **Destaque sob demanda** | **`Pydantic AI` + `Instructor` + `LLM CLI`** | `uv run --with` / `uv tool install llm` | Sinergia total com `pydantic>=2.10` já no projeto; `LLM CLI` registra todo prompt em SQLite consultável diretamente por DuckDB/Polars sem daemon residente. |
| **Destaque zero-instalação** | **`DuckPGQ` + `hf://` + `VSS` no DuckDB 1.5** | Já disponível no DuckDB instalado | Substitui o arquivado `KùzuDB` com SQL/PGQ nativo, lê Parquet direto do Hugging Face (`hf://datasets/...`) e faz busca vetorial local sobre embeddings gerados no Modal GPU. |

### 1.4 Alertas críticos de segurança, EOL, litígio e licenciamento (2025–2026)

!!! danger "Riscos críticos identificados na auditoria — evite instalação cega"
    - **`LiteLLM` (Segurança — Supply Chain 2026):** sofreu **dois comprometimentos críticos** no PyPI/Docker em 2026 — **24/03/2026** (`1.82.7`/`1.82.8`, campanha TeamPCP via scanner Trivy não-pinado, injetando `litellm_init.pth` ladrão de credenciais cloud/SSH) e **21/10/2026** (`v1.107.0` PyPI + Docker `latest`, tokens OAuth comprometidos → fork `Berri-AI/litellm`, payload `cook.pth` infostealer/RAT). Ameaça direta às credenciais GCP ADC do `datalab`.
    - **`Microsoft Agent Framework` (Segurança — Supply Chain 17/11/2026):** versões `1.26.1` e `1.26.2` de `agent-framework` no PyPI foram comprometidas com hook `.pth` malicioso que exfiltrava credenciais cloud/CI automaticamente na inicialização do Python (removidas do PyPI, mas reforçam cautela máxima com dependências desnecessárias).
    - **`OpenClaw` (Segurança — RCE e Malware 2026):** **CVE-2026-25253** (WebSocket hijack → RCE em 1 clique mesmo em `localhost`), campanha de malware **ClawHavoc** no registro ClawHub e execução com privilégios plenos do usuário Windows (risco direto a credenciais GCP/GitHub/Modal).
    - **`Flowise` (EOL definitivo):** adquirido pela Workday em ago/2025, repositório arquivado em **10/08/2026** e suporte/Cloud encerrados em **31/08/2026** (sem patches de segurança).
    - **`KùzuDB` (Arquivado abruptamente):** adquirido pela Apple e arquivado como somente leitura em **10/10/2025** na versão `0.11.3` — adotar hoje cria risco fatal em upgrades futuros do Python. Substituir por **DuckDB + `DuckPGQ`** ou acompanhar o fork **LadybugDB**.
    - **`Demucs` (Arquivado):** repositório oficial `facebookresearch/demucs` arquivado pela Meta em **01/01/2025** (fork `adefossez/demucs` apenas em manutenção, com restrições nos pesos).
    - **`SerpApi` (Litígio ativo):** processo **Google v. SerpApi** aberto em dez/2025 (tese DMCA rejeitada em jul/2026, mas queixa emendada ativa) somado a preço 15–25× superior a alternativas.
    - **`PyMuPDF 2.1` & `PyMuPDF4LLM` (Consolidação + AGPL-3.0):** em nov/2026 o `PyMuPDF 2.1` **absorveu o `PyMuPDF4LLM`** (hoje mero wrapper de transição) mantendo **licença dupla GNU AGPL-3.0 / comercial** — evitar no `pyproject.toml` de código versionado; o mesmo cuidado de copyleft forte AGPL-3.0 vale para `Firecrawl`, `Skyvern`, `OpenViking`, `MiroFish`, `Heretic` e `MoneyPrinterV2`.
    - **Outras pegadinhas de licença / ToS:** `Marker` (código Apache 2.0, mas **pesos sob OpenRAIL-M modificada** com teto de US$ 5M e cláusula de não-concorrência), `Moondream 3` (**BSL 1.1**), `Open WebUI` (licença *source-available* customizada desde abr/2025), `LangGraph Agent Server` (**ELv2**), `9Router` (**alto risco de banimento de conta/ToS** ao rotear assinaturas OAuth consumer da Anthropic/outros).

---

## 2. Árvore completa e diagnóstico arquitetural do `datalab`

### 2.1 Métricas estruturais do repositório

| Indicador | Valor verificado |
|---|---|
| Arquivos no repositório (`git ls-files` + novos da Fase 1) | **70 arquivos** em **24 subdiretórios** |
| Pacotes resolvidos no `uv.lock` | **113 pacotes** (`datalab` + `dependencies` + `dev` + `docs` + `ml`) |
| Versão de Python travada | **Python `>=3.13`** (`.python-version`: `3.13`) |
| Gerenciador e build backend | **`uv >=0.11.0`** + **`uv_build >=0.11.0,<1.0.0`** |
| Suíte automatizada de testes | **91 funções de teste** (**162 casos coletados**) em 5 arquivos (`tests/test_*.py`), 100% offline |
| Acervo catalogado (`catalogo/basedosdados.csv`) | **322 datasets** (318 consultáveis, 4 sem acesso), **1.980 tabelas/views** |
| Recorte curado (`catalogo/favoritos.csv`) | **27 datasets favoritados** + **3 pendentes de verificação** |
| Pegada local atual do `.venv` (gitignored) | **~903 MiB** com `dev` + `docs` + `ml` (sem `pandas`, `torch`, `properdocs` ou `cairosvg`) |

### 2.2 Árvore completa dos 70 arquivos do repositório (até o nível mais profundo)

```text
datalab/
├── .claude/                                          # Customizações de agente versionadas para viajar via git pull
│   └── skills/                                       # Skills Apache-2.0 curadas do Google Cloud Data Agent Kit
│       ├── NOTICE.md                                 # Atribuição, critério de curadoria e atualização
│       ├── accidental-data-loss-prevention/          # Trava contra comandos destrutivos irreversíveis
│       │   └── SKILL.md                              # Confirmação obrigatória antes de DROP/TRUNCATE/DELETE/rm
│       └── bigquery-sql/                             # Boas práticas de otimização BigQuery SQL
│           └── SKILL.md                              # Poda de colunas, predicate pushdown, EXISTS e materialização
│
├── .github/                                          # Automação CI/CD no GitHub Actions
│   └── workflows/
│       ├── ci.yml                                    # Portão de qualidade: uv sync --locked, ruff, sqruff, marimo check, prek, pytest
│       └── pages.yml                                 # Build estrito (uv sync --group docs, mkdocs build --strict, test_docs_site) e deploy Pages
│
├── .vscode/                                          # Configuração unificada do editor (sem .code-workspace redundante)
│   ├── extensions.json                               # 9 extensões recomendadas (Python, debugpy, marimo, Ruff, sqruff, TOML, YAML, EditorConfig, DotENV)
│   ├── launch.json                                   # 4 perfis debugpy (config, CLI com pickArgs, pytest completo e teste selecionado)
│   └── settings.json                                 # Format-on-save (Ruff/sqruff/TOML/YAML/JSON), marimo root, markdownlint, ESLint/Prettier OFF
│
├── catalogo/                                         # Metadados públicos do BigQuery versionados para rastreamento via git diff
│   ├── basedosdados.csv                              # 1 linha/tabela (1.980 tabelas, 322 datasets); consultável via DuckDB/Polars
│   ├── basedosdados.md                               # Resumo legível agrupado por prefixo temático (gerado por `datalab catalogo`)
│   ├── favoritos.csv                                 # Lista manual enxuta (dataset, status, ultima_utilizacao): 27 favoritos + 3 pendentes
│   └── favoritos.md                                  # Cruzamento automático de favoritos.csv com basedosdados.csv (incluído no site)
│
├── docs/                                             # Pasta mista: `docs/*` ignorada pelo Git (arquivos locais/sensíveis), exceto guide.md
│   └── guide.md                                      # Guia operacional completo (setup Windows, custos BQ, catálogo, marimo, MkDocs, Modal, MCP)
│
├── notebooks/                                        # Notebooks marimo (.py puros, amigáveis ao git diff, fora do ruff format)
│   ├── 00_comeco.py                                  # Ponto de partida: custo(), q(), q_arquivo(), para_duckdb(), conectar_duckdb() e mo.sql local
│   ├── primeira_infancia.py                          # Consulta interativa protegida por mo.ui.run_button + teto_gb=1.0 na view br_abrinq_oca
│   └── publicos/                                     # Allowlist pública de notebooks 100% autocontidos (WASM/Pyodide, sem credenciais GCP)
│       └── simulador_custo_bq.py                     # Simulador interativo de poda de colunas/partições no BigQuery (sem rede/ADC)
│
├── nuvem/                                            # Scripts de offloading remoto (Modal GPU/CPU); nome evita sombrear `import modal`
│   └── exemplo_gpu.py                                # Exemplo de app Modal (T4 + container Debian Slim Py3.13 + Polars) fora do pyproject.toml/.venv
│
├── site_docs/                                        # Origem exclusiva e pública do site MkDocs (isolada da pasta `docs/`)
│   ├── index.md                                      # Página inicial com diagrama Mermaid do fluxo, cards de navegação e comandos rápidos
│   ├── tags.md                                       # Índice navegável por tags (`<!-- material/tags -->`)
│   ├── apontamentos/                                 # Seção de anotações técnicas e guias
│   │   ├── .meta.yml                                 # Tag padrão da seção (`apontamentos`)
│   │   ├── index.md                                  # Índice da seção Apontamentos
│   │   ├── consultas-sql.md                          # Inclusão automática (`--8<--`) das queries de `sql/` com notas de custo
│   │   └── publicar-estudos.md                       # Manual de publicação (ilhas `{marimo}`, `marimo-embed`, KaTeX, API, Pages e Zensical)
│   ├── assets/                                       # Ativos estáticos leves do site (sem toolchain Node/bundler)
│   │   ├── javascripts/
│   │   │   ├── katex.js                              # Inicializa KaTeX via `document$.subscribe` sem `$` simples (protege preços)
│   │   │   ├── marimo-theme.js                       # Script Vanilla JS (30 linhas) que sincroniza tema claro/escuro Material <-> marimo islands
│   │   │   └── tablesort.js                          # Habilita ordenação por clique nas tabelas Markdown (excluindo ilhas marimo)
│   │   └── stylesheets/
│   │       └── extra.css                             # Ajustes visuais de containers/iframes/ilhas marimo, cards, API e tabelas no Material
│   ├── estudos/                                      # Seção de análises e demos interativas em WebAssembly
│   │   ├── .meta.yml                                 # Tag padrão da seção (`estudos`)
│   │   ├── index.md                                  # Índice comparando notebooks WASM públicos vs notebooks locais com BigQuery/ADC
│   │   ├── playground-marimo.md                      # Demonstração de `/// marimo-embed-file` e `/// marimo-embed` via marimo.app
│   │   └── simulador-custo-bigquery.md               # Estudo com blocos reativos inline ```python {marimo} (Pyodide) + fórmula KaTeX
│   └── referencia/                                   # Seção de consulta técnica rápida
│       ├── .meta.yml                                 # Tag padrão da seção (`referencia`)
│       ├── index.md                                  # Índice da seção Referência
│       ├── ambiente.md                               # Resumo da arquitetura 8 GB RAM, stack, CLI e travas de segurança
│       ├── favoritos.md                              # Página wrapper que inclui `catalogo/favoritos.md` via `--8<--`
│       ├── radar-ferramentas.md                      # Esta página (auditoria completa de ferramentas)
│       └── api/                                      # Documentação automática dos módulos `src/datalab/` via `mkdocstrings[python]`
│           ├── .meta.yml                             # Tags padrão da API (`referencia`, `python`, `api`)
│           ├── index.md                              # Visão geral do pacote com diagrama Mermaid de dependências entre módulos
│           ├── analise.md                            # Referência de `datalab.analise`
│           ├── catalogo.md                           # Referência de `datalab.catalogo`
│           ├── cli.md                                # Referência de `datalab.cli`
│           ├── config.md                             # Referência de `datalab.config`
│           ├── gcp.md                                # Referência de `datalab.gcp`
│           └── mkdocs-hooks.md                       # Referência de `datalab.mkdocs_hooks`
│
├── sql/                                              # Consultas BigQuery SQL versionadas (validadas por sqruff em commit e CI)
│   ├── custo_colunas.sql                             # Experimento de poda de colunas no Censo Escolar (4 de 455 colunas + LIMIT 20)
│   └── ideb_por_uf.sql                               # Agregação IDEB médio por UF/rede (anos finais, 2025) na tabela br_inep_ideb.municipio
│
├── src/                                              # Layout src/ nativo do uv_build
│   └── datalab/                                      # Pacote Python principal do laboratório (`datalab` v0.1.0)
│       ├── __init__.py                               # Exporta `Settings` e `settings`
│       ├── analise.py                                # Camada de consulta: `custo()`, `q()`, `q_arquivo()`, `conectar_duckdb()`, `para_duckdb()` (streaming Arrow)
│       ├── catalogo.py                               # Varredor paralelo do BigQuery (`mapear`, `__TABLES__` + fallback `get_table`, escrita atômica)
│       ├── cli.py                                    # Entrypoint CLI `datalab`: subcomandos `config`, `check`, `sql`, `catalogo`
│       ├── config.py                                 # `Settings` (pydantic-settings), resolução de raiz independente de cwd
│       ├── gcp.py                                    # `credencial()` (leitura direta ADC: ~1 ms vs 7,6 s) e `cliente_bigquery()` (teto 100 GiB)
│       └── mkdocs_hooks.py                           # 9 travas/patches para MkDocs + mkdocs-marimo (segurança fail-closed, UTF-8 Win, stripping CDN, short-circuit, placeholders)
│
├── tests/                                            # Suíte pytest offline (dublês de BigQuery/ADC + DuckDB real + build MkDocs real)
│   ├── conftest.py                                   # Fixture autouse `_sem_nuvem`: isola ADC, Storage API e limpa cache de `settings()`
│   ├── test_analise.py                               # 35 testes: dry-run, tetos, streaming Arrow, rollback transacional, DuckDB RAM/threads, ML zero-pandas
│   ├── test_catalogo.py                              # 15 testes: 403 vs 401/503, fallback `get_table`, views 0/0, LF/UTF-8, favoritos
│   ├── test_cli.py                                   # 12 testes: subcomandos config/check/sql/catalogo, erros limpos, formatação GiB
│   ├── test_config.py                                # 8 testes: precedência, validação de bytes, cache e resolução de `.env`
│   └── test_docs_site.py                             # 21 testes: travas fail-closed de `docs_dir`/snippets/embed, validação direta do `mkdocs.yml`, build em cp1252
│
├── .editorconfig                                     # UTF-8, LF (CRLF só `.ps1`), 4 espaços (Python/SQL/TOML, 100 cols) e 2 espaços (JSON/YAML/MD)
├── .env.example                                      # Modelo de override opcional (`GOOGLE_CLOUD_PROJECT`, `BIGQUERY_MAXIMO_BYTES`); sem segredos
├── .gitattributes                                    # Força `eol=lf` em arquivos texto (exceto `*.ps1` em `crlf`) e `*.png binary`
├── .gitignore                                        # Exclusões (`.venv/`, `data/`, `.secrets/`, `docs/*` + `!docs/guide.md`, `.env`, caches, `site/`)
├── .mcp.json                                         # Config MCP Toolbox for Databases (`bigquery` em modo `protected` e teto 100 GiB via ADC)
├── .pre-commit-config.yaml                           # Hooks executados pelo `prek` (higiene/segurança Rust + `ruff` + `sqruff`)
├── .python-version                                   # Pina Python `3.13` para o `uv`
├── mkdocs.yml                                        # Configuração do site estático (Material 9.8 pt-BR, `docs_dir: site_docs`, `mkdocs-marimo`, `mkdocstrings`, `llmstxt`)
├── pyproject.toml                                    # Manifesto central: dependências, grupos `dev`/`docs`/`ml`, `uv`, `ruff`, `sqruff`, `pytest`, `marimo`
├── README.md                                         # Cartão de visitas enxuto com stack, comandos iniciais e link para `docs/guide.md`
└── uv.lock                                           # Lockfile determinístico (113 pacotes) versionado para reprodutibilidade entre máquinas e CI
```

#### Resumo genérico dos diretórios locais ignorados pelo Git

| Caminho local (gitignored) | Papel arquitetural |
|---|---|
| `.venv/` | Ambiente virtual Python 3.13 (~903 MiB com `dev`, `docs` e `ml`) gerenciado exclusivamente pelo `uv`. |
| `data/` | Armazenamento local regenerável (`data/datalab.duckdb`, recortes e scripts exploratórios). Nunca versionado. |
| `docs/*` *(exceto `docs/guide.md`)* | Área de apoio local e arquivos privados ignorados pelo Git, blindada por travas fail-closed em `src/datalab/mkdocs_hooks.py`. |
| `.env` e `.secrets/` | Overrides opcionais de ambiente e pasta legada protegida contra versionamento ou inclusão no site. |
| `notebooks/__marimo__/`, `.pytest_cache/`, `.ruff_cache/`, `site/` | Caches locais efêmeros de execução e artefato de build estático do site. |

### 2.3 Stack atual, ferramentas externas e restrições duras

| Camada | Pacotes / Ferramentas atuais | Notas arquiteturais |
|---|---|---|
| **Núcleo Python** (`[project.dependencies]`) | `google-api-core>=2.24`, `google-auth>=2.38`, `google-cloud-bigquery[bqstorage]>=3.44`, `duckdb>=1.5`, `polars>=1.44`, `pyarrow>=18.0`, `rapidfuzz>=3.14`, `tzdata` (Win), `pydantic>=2.10`, `pydantic-settings>=2.15` | Zero `pandas`; streaming Arrow transacional BigQuery → DuckDB (`memory_limit='2GB'`, `threads=4`) e BigQuery → Polars. |
| **Desenvolvimento** (`[dependency-groups].dev`) | `pytest>=9.1`, `ruff>=0.16`, `sqruff>=0.44`, `prek>=0.5`, `marimo[sql]>=0.24.0` | Qualidade em Rust (14 famílias no Ruff + dialeto BigQuery no sqruff + hooks `prek`); `marimo` substituiu Jupyter. |
| **ML tabular** (`[dependency-groups].ml`) | `scikit-learn>=1.8`, `lightgbm>=4.7` | Zero `pandas` (Narwhals + Polars/Arrow nativo), instalado sob demanda com `--group ml`. |
| **Publicação** (`[dependency-groups].docs`) | `mkdocs>=1.6,<2`, `mkdocs-material>=9.6`, `mkdocs-marimo>=0.2.1`, `mkdocstrings[python]>=1.0`, `mkdocs-git-revision-date-localized-plugin>=1.7`, `mkdocs-glightbox>=0.5`, `mkdocs-llmstxt>=0.5` + **Mermaid / KaTeX / Tablesort** | Isolado via `--group docs`; 9 travas/otimizações em `src/datalab/mkdocs_hooks.py`; Material 9.x suportado até mai/2027 (transição planejada para Zensical). |
| **Externas ao `.venv`** | **Modal** (`uv tool install modal`, scripts em `nuvem/`), **Scrapling** (`uv tool install scrapling`), **MCP Toolbox for Databases** (`.mcp.json`, `bigquery` em modo `protected`), **Google Cloud SDK (`gcloud`)** | Zero toolchain Node/JS no repositório (`eslint`/`prettier` desativados no VS Code para poupar RAM). |
| **Recursos nativos GCP** | **BigQuery ML / AI Functions** (`AI.CLASSIFY`, `AI.FORECAST`, `AI.GENERATE_EMBEDDING`, `VECTOR_SEARCH`) e **BigQuery Property Graphs (GQL)** | Alternativa serverless na nuvem antes de adotar bancos de grafos ou stacks pesados de embeddings no laptop. |

Qualquer ferramenta avaliada neste radar foi submetida às **8 restrições duras** do `datalab`:

1. **Hardware de 8 GB de RAM / SSD ~256 GB (Windows 11):** zero tolerância a daemons permanentes (Docker Desktop, JVMs, bancos servidores, apps Electron pesados).
2. **Zero bloat no `.venv` e disciplina de `uv`:** extensões opcionais devem viver em `[dependency-groups]` dedicados (`ml`, `grafos`, `ai`), em CLIs isoladas (`uv tool` / `uvx`) ou em containers remotos **Modal (`nuvem/`)** — sem `[tool.uv.workspace]`.
3. **Computação em 4 camadas ("Agregue na nuvem, itere no disco, treine no Modal"):** BigQuery (bilhões de linhas) → DuckDB local (`memory_limit='2GB'`, *spill* em disco) → Polars/Arrow (RAM) → Modal GPU (`nuvem/`).
4. **Governança de custo no `marimo`:** `on_cell_change = "lazy"`, `auto_instantiate = false`, `default_sql_output = "native"`, `mo.sql` restrito ao DuckDB local e BigQuery sempre via Python (`custo()`, `q()`, `teto_gb`).
5. **Portabilidade Windows 11 + Linux CI:** UTF-8/LF obrigatórios e exigência de **wheels pré-compilados estáveis para Python 3.13 no Windows x86_64**.
6. **Publicação estática segura:** `site_docs/` isolada, interatividade client-side em WASM/Pyodide ou JS/ESM leve, artefatos versionados abaixo de 1 MB (`prek` `check-added-large-files --maxkb=1000`).
7. **Esteira leve em Rust + testes 100% offline:** sem bancos ou serviços externos para rodar `pytest`.
8. **Foco em dados públicos brasileiros (`basedosdados`):** prioridade para ferramentas com alto impacto em dados tabulares, textuais, documentais e geográficos em **PT-BR** (educação INEP, IBGE, Abrinq, CGU, CAGED, TSE, RFB/CNPJ, clima INMET).

### 2.4 Rubrica oficial dos 5 vereditos

| Veredito | Significado objetivo | Ação no `datalab` |
|---|---|---|
| **`Já no projeto`** | Já configurada em `pyproject.toml`, `mkdocs.yml`, `.mcp.json` ou `nuvem/`. | Manter e evoluir com boas práticas (sem duplicar). |
| **`Adotar agora`** | Alto valor imediato, pegada leve, wheels Py 3.13 Win limpos e licença permissiva. | Adicionar ao núcleo, a um `[dependency-groups]` opcional ou formalizar como `uv tool`. |
| **`Opcional sob demanda`** | Ferramenta excelente, mas de uso episódico ou que exige GPU/dependências pesadas. | Isolar em `[dependency-groups]`, `uvx` / `uv tool`, JS/WASM no site ou **Modal GPU (`nuvem/`)**. |
| **`Redundante`** | Legítima e funcional, mas já coberta igualmente bem (ou melhor) por algo do stack ou por vencedora do cluster. | Não adotar; manter apenas como referência comparativa. |
| **`Descartar`** | Arquivada/EOL, incidente grave de segurança/licença, incompatível com 8 GB RAM ou fora de escopo. | Não instalar no `datalab`. |

---

## 3. Mapa das 8 categorias e redundâncias

### 3.1 Arquitetura integrada das 8 categorias no `datalab`

```mermaid
flowchart TB
    subgraph CLOUD["Camada 1 — Nuvem Serverless & APIs (0 MB RAM local)"]
        BQ["BigQuery / Base dos Dados<br/>(SQL + BQML + BigLake Iceberg)"]
        LLMAPI["Google GenAI SDK + Vertex/AI Studio<br/>+ OpenRouter (ZDR) + Google STT v2"]
        MOD["Modal GPU (nuvem/)<br/>XGBoost CUDA · Docling · WhisperX · pyannote · bge-m3 · GLiNER2 · BERTimbau"]
    end

    subgraph LOCAL["Camada 2 — Laptop Windows 11 (8 GB RAM / .venv enxuto)"]
        CORE["Núcleo ativo (Já no projeto)<br/>uv · DuckDB 2GB (DuckPGQ/VSS/hf://) · Polars · PyArrow · marimo"]
        NOW["Adotar agora (Leve / Isolado)<br/>RapidFuzz · [ml] scikit-learn + LightGBM · Scrapling (uv tool)"]
        OPT["Opcional sob demanda (Leve)<br/>[grafos] NetworkX · Pydantic AI / Instructor · LLM CLI (uv tool) · MarkItDown (uvx) · Silero VAD ONNX"]
    end

    subgraph PUB["Camada 3 — Publicação & QA (Zero daemon local)"]
        SITE["MkDocs Material + marimo WASM<br/>Mermaid.js (ativo) · ECharts 6 / graphology+sigma.js (ESM)"]
        HOST["GitHub Actions CI (Ruff + sqruff + prek + pytest)<br/>GitHub Pages ou Cloudflare Workers Static Assets (repo privado)"]
    end

    BQ -->|"custo() / q() / para_duckdb()"| CORE
    CORE --> NOW
    CORE --> OPT
    CORE -.->|"Recortes / Lotes pesados"| MOD
    MOD -.->|"Parquet / Markdown estruturado"| CORE
    OPT -->|"HTTP / ADC / ZDR"| LLMAPI
    CORE --> SITE
    NOW --> SITE
    SITE --> HOST
```

### 3.2 Mapa de sobreposições e redundâncias entre categorias

| Domínio / Problema | Vencedora(s) no `datalab` | Ferramentas redundantes ou descartadas (cruzando categorias) | Motivo objetivo da consolidação |
|---|---|---|---|
| **Motor analítico & armazenamento** | `BigQuery` + `DuckDB` (`DuckPGQ`/`VSS`/`hf://`) + `Polars` | `Apache Spark`, `KùzuDB` (arquivado), `neo4j`, `TypeDB`, `MongoDB`, `Supabase`, `Firebase`, `Appwrite`, `Apache Kafka`, `RabbitMQ` | O `datalab` é **OLAP colunar sem daemons**; DuckDB cobre SQL, Parquet remoto (`hf://`), grafos (`DuckPGQ`) e busca vetorial (`VSS`) em 2 GB RAM, dispensando JVM, Docker e BaaS OLTP. |
| **Compute remoto & background jobs** | `Modal` (`nuvem/`) + GitHub Actions | `OpenLLM` (BentoML), `Trigger.dev`, `Make.com`, `Sevalla`, `Hostinger`, `NestJS Mau` | Modal já executa Python/GPU *scale-to-zero* com US$ 30/mês grátis sem wrapper TypeScript nem infraestrutura Docker/AWS fixa. |
| **ML tabular & explicabilidade** | `scikit-learn` + `LightGBM` (`[ml]`) + `XGBoost` (Modal GPU) | `CatBoost`, `Label Studio`, `Open3D` | `LightGBM` 4.7 e `scikit-learn` 1.9 têm suporte nativo a Polars via Narwhals; `pred_contrib=True` cobre TreeSHAP básico antes de chamar `SHAP`. |
| **Parsing de documentos & OCR** | `Docling` (Modal GPU) + `MarkItDown` (`uvx`) + `RapidOCR` (pesos `PaddleOCR`) | `Marker`, `PyMuPDF4LLM` (absorvido pelo `PyMuPDF` 2.1), `Tesseract`, `OCRmyPDF`, `Moondream` | `Docling` (MIT) lidera em tabelas (~0,89 TEDS) sem trava de licença nos pesos; `RapidOCR` roda modelos PaddleOCR em ONNX sem o peso do `paddlepaddle`. |
| **Coleta web & automação de browser** | `Scrapling` (`uv tool`) + `Browser-use` (plano B na nuvem) | `Firecrawl`, `Skyvern`, `SerpApi`, `GPTResearcher` | `Scrapling` (BSD-3) começa em `curl_cffi` sem browser/Docker, evitando os 8–16 GB RAM do Firecrawl self-host, a AGPL-3.0 do Skyvern e o litígio/preço da SerpApi. |
| **Áudio, transcrição & diarização** | `Google Speech-to-Text v2` (`Chirp 3`) + `faster-whisper`/`WhisperX` (`pyannote`) no Modal + `FFmpeg` + `Silero VAD` | `Deepgram`, `AssemblyAI`, `Azure Speech`, `NeMo Sortformer`, `x-vectors`, `d-vectors`, `RNNoise`, `Demucs`, `WavLM`, `Charoite_audio`, `Pipecat`, `MoneyPrinterV2` | Zero demanda de áudio hoje; em lotes futuros, GCP reaproveita ADC e Modal roda `WhisperX` (`pyannote` sem teto de 4 falantes) sem tocar o Windows 8 GB. |
| **Acesso a LLMs, roteamento & UI** | `Google GenAI SDK` + `OpenRouter` (ZDR) + `LLM CLI` (`uv tool`) | `LiteLLM` (breaches 2026), `9Router` (risco ToS), `GLM Z.ai API`, `Moonshot Kimi API`, `LLM-Bridge`, `casual-llm`, `Open WebUI`, `AnythingLLM`, `Heretic` | 1 SDK oficial (GCP/ADC) + 1 gateway SaaS (OpenRouter) + 1 CLI zero-daemon (`LLM CLI` com SQLite) eliminam chaves duplicadas, Electron/Docker e riscos de supply-chain. |
| **Agentes, RAG & workflows** | `Pydantic AI` + `Instructor` (sob demanda) + `marimo` nativo | `OpenAI Agents SDK`, `Microsoft Agent Framework`, `CrewAI`, `Dify`, `Flowise` (EOL), `Botpress`, `Jupyter AI`, `OpenClaw`, `NemoClaw`, `Hermes Agent`, `OpenViking`, `MiroFish`, `Impeccable` | Reaproveita `pydantic>=2.10` e `marimo` (`marimo pair`), evitando frameworks redundantes, Docker de 10–15 containers e runtimes autônomos com CVEs/RCE. |
| **Evals, observabilidade & QA de código** | `Ruff` + `sqruff` + `prek` + `pytest` (ativos) + `Inspect (AISI)` / `Pydantic Logfire` / `Langfuse Cloud` (sob demanda) | `SonarQube`, `Sentry`, `LangSmith`, `pytest-llmeval`, `checkllm`, `Eval Protocol`, `LLMEvaluationFramework` | QA estático já roda em milissegundos em Rust sem JVM; observabilidade/evals ficam sob demanda sem self-host de 16–32 GB RAM. |
| **Site, visualização & hospedagem** | `MkDocs Material` + `marimo WASM` + `Mermaid.js` + `Cloudflare Workers Static Assets` (se repo privado) | `PlantUML`, `Next.js`, `TanStack`, `Turborepo`, `NestJS`, `Hono`, `Express.js`, `Flask`, `Django`, `Sevalla`, `Hostinger`, `Stripe` | Zero Node/JS local; `Cloudflare` resolve hospedagem gratuita de repo privado superando `Sevalla`/`Hostinger`, e `FastAPI` fica como única reserva Python sob demanda. |

---

## 4. Análise detalhada por categoria (144 ferramentas únicas / 147 entradas)

### 4.1 Categoria 1 — Engenharia de Dados, ML Clássico, MLOps & Visualização

> **Cobertura:** **19 ferramentas únicas** (**20 entradas brutas**; 1 duplicata: `lightgbm` + `LightGBM`; 2 correções de grafia: `apacher iceberg` → **Apache Iceberg**, `scikit-learns` → **scikit-learn**).
> **Placar de vereditos:** `Já no projeto`: **5** · `Adotar agora`: **2** · `Opcional sob demanda`: **7** · `Redundante`: **2** · `Descartar`: **3**.

**Síntese das redundâncias internas:** Em laptops Windows 11 de 8 GB RAM, `DuckDB` + `Polars` já superam `Apache Spark` local por 5×–12× sem JVM/Hadoop, enquanto `BigQuery` cobre agregações em nuvem e `Apache Iceberg` atua como complemento via extensão DuckDB/BigLake. No ML tabular local, `scikit-learn` 1.9 + `LightGBM` 4.7 adotam Narwhals/Arrow (zero `pandas`) e tornam `CatBoost` redundante; `XGBoost` 3.4+ brilha em GPU CUDA no Modal (`nuvem/`). Para explicabilidade inicial, `pred_contrib=True` cobre TreeSHAP antes de puxar `SHAP`. Em diagramação, `Mermaid.js` já está ativo e torna `PlantUML` (Java+Graphviz) redundante.

| Ferramenta *(entrada bruta)* | Subcategoria | Status 2026 | Licença | Impacto 8 GB RAM | Veredito |
|---|---|---|---|---|---|
| **DuckDB** (`duckdb`) | 1A — Eng. de Dados | Ativo — v2.0.0 LTS (out/2026) | MIT | Muito baixo (*spill* em disco; trava `2GB`) | **Já no projeto** |
| **Polars** (`polars`) | 1A — Eng. de Dados | Ativo — v2.0 (streaming padrão) | MIT | Baixo (Arrow zero-copy + streaming) | **Já no projeto** |
| **Apache Spark** (`apache spark`) | 1A — Eng. de Dados | Ativo — v4.0–4.3 + 3.5 LTS | Apache-2.0 | Muito alto (JVM + Winutils; hostil em 8 GB) | **Descartar** |
| **Apache Iceberg** (`apacher iceberg`) | 1A — Eng. de Dados | Ativo — v1.12.0 / PyIceberg 0.12.0 | Apache-2.0 | Baixo (via extensão DuckDB ou PyIceberg) | **Opcional sob demanda** |
| **uv** (`UV`) | 1A — Empacotamento | Muito ativo — v0.13.x | MIT OR Apache-2.0 | Mínimo (binário Rust; evita bloat) | **Já no projeto** |
| **Modal** (`modal.com`) | 1A — Compute GPU | Ativo — SaaS ($30/mês grátis) | SDK Apache-2.0 / SaaS proprietário | Zero local (compute remoto via `uv tool`) | **Já no projeto** |
| **scikit-learn** (`scikit-learns`) | 1B — ML Clássico | Muito ativo — v1.9.1 (Narwhals) | BSD-3-Clause | Baixo–Médio (~60–100 MB; recortes locais) | **Adotar agora** |
| **XGBoost** (`xgboost`) | 1B — ML Clássico | Muito ativo — v3.4.x | Apache-2.0 | Médio local (wheel CUDA); ótimo no Modal | **Opcional sob demanda** |
| **LightGBM** (`lightgbm` + `LightGBM`) | 1B — ML Clássico | Ativo — v4.7.0 (`lightgbm-org`) | MIT | Baixo (menor RAM entre GBDTs; Polars nativo) | **Adotar agora** |
| **CatBoost** (`CatBoost`) | 1B — ML Clássico | Manutenção moderada — v1.2.10 | Apache-2.0 | Médio–Alto (wheel pesado; histórico Py 3.13) | **Redundante** |
| **Optuna** (`Optuna`) | 1B — Tuning | Muito ativo — v5.0 (set/2026) | MIT | Baixo (core + SQLite; custo depende do *trial*) | **Opcional sob demanda** |
| **SHAP** (`SHAP`) | 1B — Explicabilidade | Ativo — v0.54.1 (sem Numba) | MIT | Médio–Alto (RAM cresce sem amostragem) | **Opcional sob demanda** |
| **MLflow** (`MLflow`) | 1C — MLOps | Muito ativo — v3.18.0 (foco GenAI) | Apache-2.0 | Alto (servidor + SQLite WAL + muitas deps) | **Opcional sob demanda** |
| **Evidently** (`Evidently`) | 1C — Monitoramento | Ativo — v0.7.23 (nova API v0.7+) | Apache-2.0 (Cloud comercial) | Médio–Alto (puxa pandas/litestar/plotly) | **Opcional sob demanda** |
| **Label Studio** (`label studio`) | 1C — Anotação | Ativo — v1.23.2 | Apache-2.0 (+ Enterprise) | Muito alto (Django+React; pede 8–16 GB RAM) | **Descartar** |
| **Apache ECharts** (`apache echarts`) | 1D — Visualização | Muito ativo — v6.x | Apache-2.0 (`pyecharts`: MIT) | Zero em JS/MkDocs; baixo via `anywidget` | **Opcional sob demanda** |
| **Mermaid.js** (`mermaid.js`) | 1D — Diagramação | Muito ativo — v12.3.0 (v11.17 LTS) | MIT | Zero local (renderização no navegador) | **Já no projeto** |
| **PlantUML** (`plantuml`) | 1D — Diagramação | Ativo — v1.2026.10 | GPLv3 (+ MIT/Apache-2.0) | Médio–Alto (exige Java JRE + Graphviz) | **Redundante** |
| **Open3D** (`open3d`) | 1D — 3D / Nuvem de Pontos | Ativo lento — v0.20.0 (Py 3.13) | MIT | Muito alto (C++/OpenGL/CUDA; fora de escopo) | **Descartar** |

#### 1.1 DuckDB (`duckdb`)
- **O que é & status 2026 / licença:** Banco analítico OLAP colunar *in-process* em C++, com execução vetorizada e *spill* automático em disco. Em out/2026 lançou o **DuckDB 2.0.0 LTS ("Cinnamon Teal")** (após a série `1.5.x`), com novo parser SQL, *Storage Format v2.0*, tipo `VARIANT`, I/O assíncrono para object storage e triggers. Licença **MIT**.
- **Evidências:** Docs <https://duckdb.org/docs/> e repositório <https://github.com/duckdb/duckdb>. Extensão oficial Iceberg com `MERGE INTO`/V3 e extensão comunitária BigQuery via Storage Read API; benchmarks comunitários (`r/dataengineering`, HN) registram 5×–12× mais velocidade que PySpark local sob tetos de 2–4 GB RAM.
- **Redundâncias:** Substitui completamente `Apache Spark` local; atua em dupla complementar com `Polars` (via Arrow zero-copy) e lê tabelas `Apache Iceberg`, datasets `hf://` e grafos (`DuckPGQ`) sem servidores extras.
- **Viabilidade no `datalab`:** Máxima — já é pilar do projeto (`duckdb>=1.5` em `pyproject.toml`), encapsulado em `src/datalab/analise.py` (`memory_limit='2GB'`, `threads=4`, streaming Arrow transacional) e integrado ao marimo via `default_sql_output = "native"`.
- **Veredito & recomendação prática:** **`Já no projeto`**. Manter como motor SQL local; ao migrar futuramente para `>=2.0` LTS, recriar/testar `data/datalab.duckdb` por causa do *Storage Format v2.0*.

#### 1.2 Polars (`polars`)
- **O que é & status 2026 / licença:** Biblioteca de DataFrames multi-thread em Rust sobre Apache Arrow, com API *eager* e *lazy*. Em 2026 lançou o **Polars 2.0**, tornando o motor de *streaming* padrão em `.collect()` de `LazyFrame` e mantendo `cudf-polars` em beta aberto. Suporte pleno a Python 3.13. Licença **MIT**.
- **Evidências:** Docs <https://docs.pola.rs/> e repositório <https://github.com/pola-rs/polars>. Notas da v2.0 destacam tipagem mais estrita e exigência de `maintain_order=True` em `join`/`group_by` quando a ordem importar; amplamente elogiado no HN como *"PySpark sem JVM"*.
- **Redundâncias:** Substitui `pandas` (deliberadamente excluído do `.venv`) e `PySpark` local; alimenta `scikit-learn` 1.9+ e `LightGBM` 4.7+ nativamente via Narwhals/Arrow PyCapsule.
- **Viabilidade no `datalab`:** Máxima — já é pilar (`polars>=1.44` + `tzdata` no Windows), retorno padrão de `q()`/`q_arquivo()` e presente em `nuvem/exemplo_gpu.py`.
- **Veredito & recomendação prática:** **`Já no projeto`**. Priorizar `LazyFrame` em manipulações maiores e auditar `maintain_order=True` ao atualizar para `>=2.0`.

#### 1.3 Apache Spark (`apache spark`)
- **O que é & status 2026 / licença:** Motor distribuído de processamento em cluster (JVM/Scala + PySpark). Na linha **Spark 4.x** (`4.0–4.3`, com `3.5 LTS`), trouxe ANSI SQL padrão e tipo `VARIANT`. Licença **Apache-2.0**.
- **Evidências:** Docs <https://spark.apache.org/docs/latest/> e repositório <https://github.com/apache/spark>. Consenso em `r/dataengineering` e HN aponta instalação local no Windows (JDK, `winutils.exe`/Hadoop, OOM na JVM) como antipadrão diante de DuckDB/Polars.
- **Redundâncias:** Totalmente coberto localmente por `DuckDB` + `Polars` e na nuvem por `BigQuery` + `Modal`.
- **Viabilidade no `datalab`:** Inviável localmente em Windows 11 com 8 GB de RAM.
- **Veredito & recomendação prática:** **`Descartar`**. Nunca instalar `pyspark`/JVM no `datalab`; para eventual estudo futuro de Spark distribuído, usar **GCP Dataproc Serverless** em repositório separado.

#### 1.4 Apache Iceberg (`apacher iceberg`)
- **O que é & status 2026 / licença:** Formato aberto de tabelas analíticas (*open table format*) com ACID, evolução de esquema e *time-travel* sobre Parquet/ORC/Avro *(grafia original `apacher iceberg` corrigida)*. Em 2026: **Iceberg 1.12.0** (clustering Hilbert, V3) e **PyIceberg 0.12.0** (Python puro sem JVM). Licença **Apache-2.0**.
- **Evidências:** Docs <https://iceberg.apache.org/docs/>, PyIceberg <https://py.iceberg.apache.org/>, repos <https://github.com/apache/iceberg> e <https://github.com/apache/iceberg-python>. Interoperável no GCP via **BigLake Metastore** (Iceberg REST Catalog) e via extensão nativa `iceberg` do DuckDB.
- **Redundâncias:** Não compete com BigQuery/DuckDB/Polars — complementa-os quando houver tabelas próprias em Cloud Storage (GCS).
- **Viabilidade no `datalab`:** Alta sob demanda, sem JVM nem servidores locais (via extensão DuckDB ou `pyiceberg` leve).
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Não incluir no `pyproject.toml` hoje; quando estudar arquitetura *lakehouse* (BigLake + GCS), usar primeiro `INSTALL iceberg; LOAD iceberg;` no DuckDB ou `uv run --with pyiceberg`.

#### 1.5 uv (`UV`)
- **O que é & status 2026 / licença:** Gerenciador de pacotes, venvs, versões Python, ferramentas CLI (`uv tool`/`uvx`), lockfiles (`uv.lock`) e build backend (`uv-build`) em Rust (Astral). Linha **0.13.x** em 2026, 10–100× mais rápido que `pip`/Poetry. Dual-licensed **MIT OR Apache-2.0**.
- **Evidências:** Docs <https://docs.astral.sh/uv> e repositório <https://github.com/astral-sh/uv>. Padrão da indústria Python em 2025–2026, integrado inclusive a `modal.Image.uv_pip_install(...)`.
- **Redundâncias:** Substitui `pip`, `venv`, `pyenv`, `pipx` e `poetry` numa só ferramenta.
- **Viabilidade no `datalab`:** Máxima — já é pilar do projeto (`required-version = ">=0.11.0"`, `uv_build`, `uv.lock`, `[dependency-groups]` sem workspace).
- **Veredito & recomendação prática:** **`Já no projeto`**. Continuar isolando extensões em `[dependency-groups]` opcionais e CLIs via `uv tool` / `uvx`.

#### 1.6 Modal (`modal.com`)
- **O que é & status 2026 / licença:** Plataforma serverless Python-first para CPU/GPU sob demanda (T4, L4, H100, H200, B200) com *scale-to-zero*, *cold starts* sub-segundo e plano **Starter gratuito com US$ 30/mês em créditos**. SDK cliente **Apache-2.0**; plataforma **proprietária** (sem BYOC).
- **Evidências:** Docs <https://modal.com/docs> e SDK <https://github.com/modal-labs/modal-client>. HN e Reddit elogiam DX sem Dockerfile/K8s, alertando contra uso 24/7 contínuo ou *keep-alive*/*region pinning* mal calibrados.
- **Redundâncias:** Complemento essencial ao laptop de 8 GB RAM — destino padrão para cargas GPU/PyTorch de todas as categorias (`XGBoost CUDA`, `Docling`, `WhisperX`, `bge-m3`, `GLiNER2`, `Optuna`).
- **Viabilidade no `datalab`:** Máxima — já integrado em `nuvem/exemplo_gpu.py` via `uv tool install modal` (fora do `.venv`), com containers `debian_slim` Py 3.13 + `.uv_pip_install(...)`.
- **Veredito & recomendação prática:** **`Já no projeto`**. Manter fora do `pyproject.toml` e concentrar scripts GPU em `nuvem/` sem `region` fixa ou *keep-alive* longo para preservar os US$ 30/mês gratuitos.

#### 1.7 scikit-learn (`scikit-learns`)
- **O que é & status 2026 / licença:** Biblioteca padrão de Machine Learning clássico em Python (`Pipeline`, `ColumnTransformer`, validação cruzada, métricas, regressão, classificação, clusterização, `HistGradientBoosting`) *(grafia original `scikit-learns` corrigida)*. Série **1.9.1** em 2026 com adoção oficial do **Narwhals** (interoperabilidade nativa com Polars/PyArrow sem `pandas`), *Array API* e callbacks experimentais. Licença **BSD-3-Clause**.
- **Evidências:** Docs <https://scikit-learn.org/stable/> e repositório <https://github.com/scikit-learn/scikit-learn>. Releases 1.8/1.9 eliminam a dependência histórica de `pandas` em pipelines tabulares.
- **Redundâncias:** Alicerce complementar aos GBDTs (`LightGBM`/`XGBoost`), `Optuna` e `SHAP`.
- **Viabilidade no `datalab`:** Excelente — wheels Windows Py 3.13 limpos (~60–100 MB com `numpy`/`scipy`), zero `pandas`, confortável em 8 GB RAM sobre recortes do BigQuery/DuckDB.
- **Veredito & recomendação prática:** **`Adotar agora`** *(em grupo opcional)*. Adicionar a um novo `[dependency-groups] ml = ["scikit-learn>=1.8", "lightgbm>=4.7"]` para manter `uv sync` padrão leve.

#### 1.8 XGBoost (`xgboost`)
- **O que é & status 2026 / licença:** Framework GBDT líder em desempenho GPU/distribuído. Linha **v3.4.x** em 2026 com `enable_categorical=True` padrão, árvores *vector-leaf* multi-target, regressão *expectile*, *quantile sketching* de baixa VRAM em CUDA e TreeSHAP nativo (`pred_contrib=True`). Licença **Apache-2.0**.
- **Evidências:** Docs <https://xgboost.readthedocs.io/> e repositório <https://github.com/dmlc/xgboost>. Consenso Kaggle/comunidade destaca superioridade em GPU CUDA (`device="cuda"`) e existência do pacote `xgboost-cpu` sem binários CUDA pesados.
- **Redundâncias:** Sobrepõe-se a `LightGBM` em CPU local, mas o supera em facilidade de aceleração CUDA na nuvem.
- **Viabilidade no `datalab`:** Wheel PyPI padrão traz binários CUDA pesados para um laptop Windows sem GPU dedicada; excelente no Modal GPU (`nuvem/`) ou via `xgboost-cpu` pontual.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Não incluir no `.venv` padrão; usar `uv run --with xgboost-cpu` em benchmarks locais e `"xgboost"` dentro de `modal.Image` em `nuvem/` para treinos GPU.

#### 1.9 LightGBM (`lightgbm` + `LightGBM`)
- **O que é & status 2026 / licença:** Framework GBDT baseado em histogramas *leaf-wise* focado em velocidade e menor uso de memória *(duplicata `lightgbm` + `LightGBM` consolidada)*. Migrou para governança comunitária em **`lightgbm-org/LightGBM`**, versão **4.7.0**, com wheels MSVC Windows Py 3.13, suporte nativo a **Polars/Arrow via Narwhals/PyCapsule** e TreeSHAP em C++ (`pred_contrib=True`). Licença **MIT**.
- **Evidências:** Docs <https://lightgbm.readthedocs.io/> e repositório <https://github.com/lightgbm-org/LightGBM>. Benchmarks comunitários confirmam a menor pegada de RAM e maior velocidade em CPU entre os GBDTs.
- **Redundâncias:** Escolhido como GBDT primário local do `datalab`, tornando `CatBoost` redundante e dispensando `XGBoost` no `.venv` base.
- **Viabilidade no `datalab`:** Excelente — binário leve, zero `pandas`, integração direta com `scikit-learn` e Polars em 8 GB RAM.
- **Veredito & recomendação prática:** **`Adotar agora`** *(em grupo opcional)*. Incluir `lightgbm>=4.7` junto com `scikit-learn` no grupo `[dependency-groups] ml`, usando `pred_contrib=True` para explicabilidade inicial.

#### 1.10 CatBoost (`CatBoost`)
- **O que é & status 2026 / licença:** Biblioteca GBDT com árvores simétricas (*oblivious trees*) e tratamento automático de variáveis categóricas de alta cardinalidade (v**1.2.10** em 2026). Licença **Apache-2.0**.
- **Evidências:** Docs <https://catboost.ai/docs/> e repositório <https://github.com/catboost/catboost>. Issues no GitHub/SO/Reddit documentam cadência mais lenta e histórico recorrente de atrasos/falhas em wheels para Python 3.13 no Windows (`1.2.7–1.2.9` forçavam compilação C++/Conan).
- **Redundâncias:** Alta sobreposição com `LightGBM` + `XGBoost 3.4+` (`enable_categorical=True` padrão) e `HistGradientBoosting` do `scikit-learn`.
- **Viabilidade no `datalab`:** Moderada/baixa localmente (wheel ~80–100 MB, histórico frágil em upgrades de Python no Windows e menor ergonomia Polars pura).
- **Veredito & recomendação prática:** **`Redundante`**. Não adicionar ao `pyproject.toml`; só considerar pontualmente em container Linux no Modal caso surja tabela com altíssima cardinalidade categórica em que LightGBM/XGBoost fiquem atrás.

#### 1.11 Optuna (`Optuna`)
- **O que é & status 2026 / licença:** Framework de otimização de hiperparâmetros *define-by-run* com amostradores bayesianos (TPE), *pruning* precoce e backend SQLite/PostgreSQL. Em set/2026 lançou o **Optuna v5.0** (Multi-Objective TPE padrão, companion **Rustuna v0.1.0**, OptunaHub, Optuna Dashboard e servidor MCP). Licença **MIT**.
- **Evidências:** Docs <https://optuna.readthedocs.io/> e repositório <https://github.com/optuna/optuna>. Padrão consolidado substituindo `GridSearchCV`/Hyperopt pela leveza do SQLite local.
- **Redundâncias:** Complementa `scikit-learn`/`LightGBM`/`XGBoost`; seu dashboard local cobre parte do rastreamento visual de experimentos sem subir `MLflow`.
- **Viabilidade no `datalab`:** Alta sob demanda — núcleo leve (persiste estudos em SQLite dentro de `data/`), delegando buscas pesadas com centenas de *trials* para o Modal (`nuvem/`).
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Usar `uv run --with optuna` (ou adicionar ao grupo `ml` quando iniciar tuning sistemático) e inspecionar com `uvx optuna-dashboard sqlite:///data/optuna.db`.

#### 1.12 SHAP (`SHAP`)
- **O que é & status 2026 / licença:** Biblioteca de explicabilidade baseada em valores de Shapley (`TreeExplainer`, explicadores agnósticos e gráficos `waterfall`/`beeswarm`). Em 2025–2026 (`v0.54.1`) **eliminou `numba`/`llvmlite`**, migrou para C++/`nanobind`, atingiu compatibilidade plena com **Python 3.13+** e isolou GPU em `shap[cuda]`. Licença **MIT**.
- **Evidências:** Docs <https://shap.readthedocs.io/> e repositório <https://github.com/shap/shap>. Comunidade celebra o fim do atrito de `numba`, mas alerta para picos de RAM em matrizes grandes sem amostragem de background.
- **Redundâncias:** Parcialmente redundante para árvores porque `LightGBM` e `XGBoost` já calculam TreeSHAP nativo via `pred_contrib=True`.
- **Viabilidade no `datalab`:** Moderada sob demanda — puxa `matplotlib`/`scipy`/`scikit-learn` e requer `shap.sample(...)` em 8 GB RAM.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Usar `pred_contrib=True` no dia a dia e acionar `uv run --with shap` (ou Modal em volumes maiores) apenas quando precisar dos gráficos prontos ou explicar modelos não-árvore.

#### 1.13 MLflow (`MLflow`)
- **O que é & status 2026 / licença:** Plataforma open-source de ciclo de vida de ML e GenAI. Na série **MLflow 3.x** (`v3.18.0` em 2026), focou em GenAI/OpenTelemetry (Prompt Registry, tracing, DSPy) e adotou **SQLite (`sqlite:///mlflow.db`)** como backend local padrão. Licença **Apache-2.0**.
- **Evidências:** Docs <https://mlflow.org> e repositório <https://github.com/mlflow/mlflow>. Threads em `r/mlops`/HN apontam crescimento rápido de SQLite WAL e RAM sob tracing intenso, além de atritos no `mlflow-skinny` em Py 3.13, concluindo que SQLite/DuckDB puro basta para experimentos individuais simples.
- **Redundâncias:** Em laboratório solo tabular, tabelas em `DuckDB`/Parquet + Git + SQLite do `Optuna` cobrem 90% do rastreamento sem servidor web/ORM.
- **Viabilidade no `datalab`:** Baixa no `.venv` principal (árvore extensa de dependências + servidor web competindo pelos 8 GB RAM).
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Não incluir no `pyproject.toml`; registrar métricas leves em DuckDB/Parquet e recorrer isoladamente a `uvx mlflow ui` apenas em estudos grandes de múltiplos runs ou tracing GenAI.

#### 1.14 Evidently (`Evidently`)
- **O que é & status 2026 / licença:** Biblioteca open-source para *data drift*, qualidade de dados tabulares e avaliação de LLMs/RAG (`tracely`, LLM-as-a-judge). Versão **v0.7.23** (set/2026, Py 3.13), após grandes *breaking changes* da v0.7 (`Dataset` + `data_definition` + `from evidently import Report`). Core **Apache-2.0**; Cloud/Enterprise comerciais.
- **Evidências:** Docs <https://docs.evidentlyai.com/>, PyPI <https://pypi.org/project/evidently/> e repositório <https://github.com/evidentlyai/evidently>. Notas da v0.7 alertam que tutoriais da v0.4–v0.6 não funcionam mais.
- **Redundâncias:** Para checagens exploratórias de nulos e distribuições no `basedosdados`, `DuckDB` + `Polars` já resolvem muito mais rápido; Evidently agrega relatórios prontos de drift/LLM.
- **Viabilidade no `datalab`:** Moderada sob demanda — puxa árvore pesada (`pandas`, `scipy`, `scikit-learn`, `litestar`, `plotly`) que não deve entrar no `.venv` padrão.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Executar pontualmente com `uv run --with evidently` em estudos específicos de *data drift* entre safras anuais ou avaliação de RAG, sempre seguindo a API v0.7+.

#### 1.15 Label Studio (`label studio`)
- **O que é & status 2026 / licença:** Plataforma web completa de anotação multimodal (imagem, texto, áudio, vídeo, RLHF) sobre **Django 5.2 + React + SQLite/PostgreSQL 14+** (**v1.23.2** em 2026). Community **Apache-2.0**; Enterprise comercial.
- **Evidências:** Site <https://labelstud.io> e repositório <https://github.com/HumanSignal/label-studio>. A documentação oficial recomenda **8–16 GB RAM** e **Docker** no Windows (atritos de compilação nativa em Py 3.13).
- **Redundâncias:** Não atende necessidades do `datalab` (dados tabulares públicos já estruturados); micro-anotações cabem em `mo.ui.form`/`mo.ui.table` do `marimo`.
- **Viabilidade no `datalab`:** Inviável — Docker Desktop (WSL2) + Django+React estrangula um laptop de 8 GB RAM.
- **Veredito & recomendação prática:** **`Descartar`**. Não instalar no `datalab`; se houver projeto futuro de anotação pesada de mídia, hospedar em máquina/repositório separado.

#### 1.16 Apache ECharts (`apache echarts`)
- **O que é & status 2026 / licença:** Biblioteca JavaScript de visualização interativa da Apache Software Foundation. Geração **v6.x** (2025–2026) trouxe troca dinâmica de tema claro/escuro, sistema **Matrix** e gráficos nativos (*chord*, *beeswarm*, *violin*). Licença **Apache-2.0** (`pyecharts`: **MIT**).
- **Evidências:** Docs <https://echarts.apache.org/>, repo <https://github.com/apache/echarts>, wrapper <https://github.com/pyecharts/pyecharts> e docs do marimo <https://docs.marimo.io> (onde `Altair`/`Plotly` têm seleção bidirecional nativa em Pyodide/WASM, enquanto ECharts exige HTML unidirecional ou `mo.ui.anywidget`).
- **Redundâncias:** Em notebooks `marimo` e WASM, `Altair`/`Plotly` oferecem reatividade superior; no site estático MkDocs, ECharts 6 via JS oferece acabamento editorial superior com 0 bytes no `.venv`.
- **Viabilidade no `datalab`:** Alta via JS/ESM em páginas específicas de `site_docs/` (zero RAM Python); moderada via `pyecharts`.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Preferir `Altair`/`Plotly` para notebooks `marimo` reativos e reservar **Apache ECharts 6** via JS/ESM ou `anywidget` para gráficos editoriais densos em estudos publicados.

#### 1.17 Mermaid.js (`mermaid.js`)
- **O que é & status 2026 / licença:** Biblioteca JS de *diagrams-as-code* integrada a Markdown (fluxogramas, sequência, ER, estado, arquitetura), na linha **v12.3.0** (`v11.17.2` LTS). Licença **MIT**.
- **Evidências:** Docs <https://mermaid.js.org/>, repo <https://github.com/mermaid-js/mermaid>, guia Material <https://squidfunk.github.io/mkdocs-material/reference/diagrams/> e suporte `mo.mermaid(...)` em <https://docs.marimo.io>.
- **Redundâncias:** Torna `PlantUML` completamente redundante no `datalab`.
- **Viabilidade no `datalab`:** Máxima — já habilitado em `mkdocs.yml` (`pymdownx.superfences`) com sincronização claro/escuro automática, zero dependências locais e zero RAM extra.
- **Veredito & recomendação prática:** **`Já no projeto`**. Manter como padrão único de diagramas em `site_docs/`, `README.md` e notebooks `marimo`.

#### 1.18 PlantUML (`plantuml`)
- **O que é & status 2026 / licença:** Ferramenta *diagrams-as-code* em **Java** (+ Graphviz ou Smetana) voltada a UML 2.x/C4/ArchiMate (**v1.2026.10**). Multi-licença (**GPLv3** padrão + distribuições **MIT/Apache-2.0/BSD/EPL**).
- **Evidências:** Site <https://plantuml.com/> e repo <https://github.com/plantuml/plantuml>. Discussões no Reddit/HN apontam atrito desnecessário de JRE + Graphviz + servidor Kroki para stacks Markdown/Python.
- **Redundâncias:** Diretamente redundante com `Mermaid.js`, já ativo no site, no GitHub e no `marimo`.
- **Viabilidade no `datalab`:** Baixa/desnecessária — exige JRE local e no CI ou serviço externo.
- **Veredito & recomendação prática:** **`Redundante`**. Não instalar; padronizar diagramas em `Mermaid.js`.

#### 1.19 Open3D (`open3d`)
- **O que é & status 2026 / licença:** Biblioteca C++/Python para processamento 3D (nuvens de pontos LiDAR, malhas, RGB-D, OpenGL/CUDA). Versão **v0.20.0** em 2026 com suporte a Python 3.13 e NumPy `>=2.0`. Licença **MIT**.
- **Evidências:** Docs <http://www.open3d.org/docs/> e repo <https://github.com/isl-org/Open3D>. Issues registram cadência lenta de wheels estáveis e forte demanda de memória/GPU em nuvens densas.
- **Redundâncias:** Domínio totalmente à parte (geometria 3D/robótica), sem sobreposição com análise tabular.
- **Viabilidade no `datalab`:** Inadequada — wheel muito pesado, alto consumo de RAM/OpenGL em laptop de 8 GB e fora do escopo de dados públicos tabulares.
- **Veredito & recomendação prática:** **`Descartar`**. Manter fora do `datalab`; usar repositório/GPU separados caso surja estudo de LiDAR/3D no futuro.

---

### 4.2 Categoria 2 — NLP, Embeddings, Busca Semântica & Grafos

> **Cobertura:** **15 ferramentas únicas** (15 entradas brutas).
> **Placar de vereditos:** `Já no projeto`: **0** · `Adotar agora`: **1** (`RapidFuzz`) · `Opcional sob demanda`: **9** · `Redundante`: **0** · `Descartar`: **5**.

**Síntese das redundâncias internas:** Em bases públicas brasileiras (`basedosdados`, IBGE, INEP, Abrinq, TSE, RFB/CNPJ), `RapidFuzz` resolve matching léxico em CPU (~2,5 MB) sem modelos neurais, complementando `jaro_winkler_similarity` e a extensão comunitária `rapidfuzz` do DuckDB. Em NLP/embeddings PT-BR, `DistilBERT` está obsoleto; `GLiNER2` substitui NER fixo de `spaCy` (sem `pt_core_news_trf` oficial) quando as entidades mudam; `bge-m3` + `SentenceTransformer` + `BERTimbau` (e sucessores ModernBERT-PT `NorBERTo`/`moBERTo`/`Albertina`) devem rodar exclusivamente em **Modal GPU (`nuvem/`)**, gravando Parquet/vetores densos para busca local no DuckDB `VSS` — além de o DuckDB já ler datasets do Hugging Face nativamente via `hf://datasets/.../*.parquet`. Em grafos, **`KùzuDB` foi arquivado pela Apple em out/2025** (substituir por **`DuckPGQ`** no DuckDB ou acompanhar **LadybugDB**); `NetworkX` (Python puro) + `graphology` + `sigma.js` (WebGL no browser/WASM) dispensam daemons pesados (`neo4j`, `TypeDB`); e `graphify` (`graphifyy`) é uma ferramenta AST de repositórios de código, não de ciência de dados.

| Ferramenta | Subcategoria | Status 2026 | Licença | Impacto 8 GB RAM | Veredito |
|---|---|---|---|---|---|
| **RapidFuzz** | 2A — Matching Textual | Ativo — v3.14.6 (wheels Py 3.13 Win) | MIT | Mínimo (~2,5 MB disco, <50 MB RAM) | **Adotar agora** |
| **spaCy** (`spacy`) | 2A — NLP Clássico | Ativo — v3.8.x estável / v4 em evolução | MIT | Baixo–Moderado (~150–250 MB + modelos) | **Opcional sob demanda** |
| **GLiNER / GLiNER2** | 2A — NER Zero-Shot / IE | Muito ativo — GLiNER2 (`gliner2-multi-v1`) | Apache-2.0 | Alto local (~1,5–2,5 GB + `torch`); ideal no Modal | **Opcional sob demanda** |
| **SentenceTransformer** | 2B — Embeddings / Rerankers | Muito ativo — v5/v6 (MRL, ONNX, Model2Vec) | Apache-2.0 | Alto no `.venv` (puxa `torch`); usar no Modal | **Opcional sob demanda** |
| **bge-m3** | 2B — Modelo Embeddings PT-BR | Ativo — referência aberta (569M, 8k tokens) | MIT | Muito alto local (3–4 GB FP32); ótimo em T4 FP16 | **Opcional sob demanda** |
| **DistilBERT** | 2B — Encoder Legado | Obsoleto (2019, 512 tokens, fraco em PT-BR) | Apache-2.0 | Alto no `.venv` (`torch`) para retorno inferior | **Descartar** |
| **BERTimbau** | 2B — Encoder PT-BR Clássico | Estável (2020; novos concorrentes ModernBERT-PT) | MIT | Moderado–Alto (`torch`); usar no Modal GPU | **Opcional sob demanda** |
| **Hugging Face** (`huggingface`) | 2B — Hub & Ecossistema | Padrão da indústria (`transformers v5` jan/2026) | Apache-2.0 | Zero via DuckDB `hf://`; Alto se `torch` local | **Opcional sob demanda** |
| **NetworkX** | 2C — Análise de Grafos | Muito ativo — v3.5–3.7 (set/2026, Py 3.13) | BSD-3-Clause | Baixo (~5 MB Python puro; até ~100k nós) | **Opcional sob demanda** |
| **KùzuDB** | 2C — Banco Grafos Embutido | **Arquivado/Descontinuado** (Apple, 10/10/2025, v0.11.3) | MIT | Baixo em runtime, mas risco fatal de abandono | **Descartar** |
| **Neo4j** (`neo4j`) | 2C — Banco Grafos Servidor | Ativo — CalVer `2025.xx`/`2026.xx` | Community GPLv3 / Driver Apache-2.0 | Crítico local (JVM + daemon: 2–4 GB RAM) | **Descartar** |
| **TypeDB** | 2C — Banco Polimórfico / Ontologias | Ativo — v3.x reescrito em Rust | MPL-2.0 (drivers Apache-2.0) | Moderado–Alto (daemon gRPC porta 1729) | **Descartar** |
| **Sigma.js** (`sigma.js`) | 2C — Viz WebGL de Grafos | Ativo — v3 estável / v4 WebGL 2 + SDF | MIT | Zero no `.venv` Python (GPU do navegador) | **Opcional sob demanda** |
| **Graphology** (`graphology`) | 2C — Estrutura & Layouts JS | Ativo (>1M downloads/sem npm) | MIT | Zero no `.venv` Python (par do `sigma.js`) | **Opcional sob demanda** |
| **Graphify** (`graphify`) | 2C — Grafo AST de Código | Viral (~150k★, PyPI `graphifyy` com dois `y`) | MIT | Moderado (CLI `tree-sitter`), fora de escopo | **Descartar** |

#### 2.1 RapidFuzz (`RapidFuzz`)
- **O que é & status 2026 / licença:** Biblioteca ultrarrápida em C++ de *fuzzy string matching* (Levenshtein, Jaro-Winkler, `WRatio`, `token_sort_ratio`, `token_set_ratio`, `process.cdist`), substituta moderna do antigo `fuzzywuzzy` (GPL). Versão **3.14.6** em 2026 com wheels pré-compilados Windows + Python 3.13. Licença **MIT**.
- **Evidências:** Repo <https://github.com/rapidfuzz/RapidFuzz>, PyPI <https://pypi.org/project/rapidfuzz/> e extensão comunitária oficial DuckDB <https://duckdb.org/community_extensions/extensions/rapidfuzz>.
- **Redundâncias:** Nenhuma com modelos neurais (custo 10.000× menor para erros tipográficos/acentos); complementa `jaro_winkler_similarity()` do DuckDB com algoritmos compostos e `process.extractOne` em Polars/marimo.
- **Viabilidade no `datalab`:** Nota 10/10 — ~2,5 MB, zero dependências pesadas, retorno imediato na reconciliação dos 5.570 municípios brasileiros, escolas (INEP) e órgãos públicos sem chave `id_municipio`.
- **Veredito & recomendação prática:** **`Adotar agora`**. Instalar no núcleo com `uv add rapidfuzz` (e aproveitar `jaro_winkler_similarity()` / extensão comunitária `rapidfuzz` quando o cruzamento for 100% SQL no DuckDB).

#### 2.2 spaCy (`spacy`)
- **O que é & status 2026 / licença:** Biblioteca industrial de PLN clássico em Python/Cython (`thinc`) para tokenização, POS tagging, lematização, parsing sintático e NER de esquema fixo (`v3.8.x` estável / `v4` em evolução). Licença **MIT**. Atenção: `spacy==3.8.5` chegou a ser *yanked* por wheels Py 3.13 (issue `#13838`, corrigido em `3.8.7+` / `3.8.18+` com `thinc>=8.3.6`).
- **Evidências:** Modelos PT oficiais <https://spacy.io/models/pt> (`pt_core_news_sm`/`md`/`lg` — **não existe `pt_core_news_trf` oficial**), repo <https://github.com/explosion/spaCy> e PyPI <https://pypi.org/project/spacy/>.
- **Redundâncias:** Superado por `GLiNER2` em NER customizado e por `bge-m3` em semântica; insubstituível apenas para morfologia/sintaxe clássica (lematização/POS) em CPU.
- **Viabilidade no `datalab`:** `pt_core_news_sm` (~12 MB) roda bem em CPU 8 GB, mas o stack (`spacy`+`thinc`+`blis`+modelos) engorda o `.venv` sem demanda ativa hoje.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Não incluir no núcleo; acionar via `uv run --with "spacy>=3.8.14"` (com `pt_core_news_sm`) apenas se surgir estudo textual que exija lematização/POS em PT-BR.

#### 2.3 GLiNER / GLiNER2 (`GLiNER/GLiNER2`)
- **O que é & status 2026 / licença:** Família de encoders bidirecionais para extração zero-shot sem LLM. O **GLiNER2** (`fastino-ai/GLiNER2`, jul/2025–2026) unifica NER zero-shot, classificação e extração JSON hierárquica orientada a schema, com checkpoint multilíngue **`fastino/gliner2-multi-v1`** (~205M parâmetros sobre `mDeBERTa-v3-base`, inclui PT-BR). Licença **Apache-2.0**.
- **Evidências:** Papers <https://arxiv.org/abs/2311.08526> (v1) e <https://arxiv.org/abs/2507.18546> (v2), repos <https://github.com/urchade/GLiNER> e <https://github.com/fastino-ai/GLiNER2>, PyPI <https://pypi.org/project/gliner2/> e checkpoint <https://huggingface.co/fastino/gliner2-multi-v1> (com exportações ONNX comunitárias ~600–700 MB FP16/INT8).
- **Redundâncias:** `GLiNER2` torna `GLiNER v1` redundante, supera NER fixo do `spaCy` e complementa `RapidFuzz` (extrai nomes de textos públicos → `RapidFuzz` reconcilia contra IBGE/RFB).
- **Viabilidade no `datalab`:** Alto valor para diários oficiais, editais e notas técnicas PT-BR, mas puxa `torch`+`transformers` (1,5–2,5 GB RAM em CPU) — impróprio para o `.venv` local de 8 GB, excelente no Modal GPU.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Preferir `GLiNER2` (`fastino/gliner2-multi-v1`) rodando exclusivamente em script remoto **Modal (`nuvem/`)**, retornando Parquet estruturado ao DuckDB.

#### 2.4 SentenceTransformer (`SentenceTransformer`)
- **O que é & status 2026 / licença:** Biblioteca oficial da Hugging Face (`sentence-transformers`) para embeddings densos, Cross-Encoders (rerankers) e Sparse Encoders (`v5.x`/`v6.x` em 2026, com Matryoshka MRL, backends ONNX/OpenVINO e `StaticEmbedding`/Model2Vec). Licença **Apache-2.0**.
- **Evidências:** Docs <https://sbert.net/>, repo <https://github.com/huggingface/sentence-transformers> e PyPI <https://pypi.org/project/sentence-transformers/>.
- **Redundâncias:** Camada Python de alto nível sobre `huggingface` para carregar modelos como `bge-m3` (obs.: para extrair modos Sparse + ColBERT do `bge-m3` além do Dense, exige `FlagEmbedding`).
- **Viabilidade no `datalab`:** Arrasta `torch`+`transformers` (>2 GB no Windows); ideal apenas dentro de `modal.Image` em `nuvem/` para vetorizar textos públicos e gravar embeddings em Parquet.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Nunca instalar no `.venv` local; usar em **Modal GPU (`nuvem/`)** gerando vetores consumidos localmente pelo DuckDB `VSS`.

#### 2.5 bge-m3 (`bge-m3`)
- **O que é & status 2026 / licença:** Modelo aberto de embeddings multilíngues da BAAI (~569M parâmetros, janela de 8.192 tokens, 100+ idiomas com excelente desempenho em PT-BR) que produz representações **Dense** (1024d), **Sparse** (lexical) e **Multi-Vector (ColBERT)** num único *forward pass*. Licença **MIT**.
- **Evidências:** Model card <https://huggingface.co/BAAI/bge-m3>, paper <https://arxiv.org/abs/2402.03216>, toolkit <https://github.com/FlagOpen/FlagEmbedding> e variante podada PT <https://huggingface.co/cnmoro/portuguese-bge-m3>.
- **Redundâncias:** Substitui `DistilBERT`, vetores estáticos do `spaCy` e `BERTimbau` bruto para busca semântica/RAG em PT-BR.
- **Viabilidade no `datalab`:** Inviável em CPU nos 8 GB RAM (~2,27 GB disco, 3–4 GB RAM em FP32); excelente em FP16 (~2 GB VRAM) na GPU T4 do Modal (`nuvem/`), indexando o vetor denso `FLOAT[1024]` no DuckDB `VSS`.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Modelo padrão de embeddings PT-BR para rodar exclusivamente em **Modal GPU (`nuvem/`)** em FP16.

#### 2.6 DistilBERT (`DistilBERT`)
- **O que é & status 2026 / licença:** Encoder destilado do BERT (2019, 66M inglês / 134M multilíngue, limite de 512 tokens, sem RoPE/FlashAttention). Licença **Apache-2.0**.
- **Evidências:** Paper <https://arxiv.org/abs/1910.01108> e model cards <https://huggingface.co/distilbert/distilbert-base-uncased> e <https://huggingface.co/distilbert/distilbert-base-multilingual-cased>. Benchmarks 2025–2026 mostram ampla superação por ModernBERT, DeBERTaV3 e Model2Vec.
- **Redundâncias:** 100% superado em PT-BR por `BERTimbau`/`NorBERTo`/`moBERTo`/`Albertina` (classificação), `GLiNER2` (extração) e `bge-m3` (embeddings).
- **Viabilidade no `datalab`:** Exige o mesmo peso `torch`+`transformers` de encoders modernos entregando qualidade muito inferior em português.
- **Veredito & recomendação prática:** **`Descartar`**. Arquitetura obsoleta em 2026; não usar em novos estudos.

#### 2.7 BERTimbau (`BERTimbau`)
- **O que é & status 2026 / licença:** Família BERT pré-treinada em PT-BR pela NeuralMind (BRACIS 2020; Base 110M / Large 335M, 512 tokens), com vasto catálogo de checkpoints *fine-tuned* prontos em PT-BR no Hub. Em 2025–2026 passou a dividir espaço com encoders PT-BR modernos (DeBERTa **Albertina**, ModernBERT **NorBERTo**/**moBERTo** 8k tokens). Licença **MIT**.
- **Evidências:** Repo <https://github.com/neuralmind-ai/portuguese-bert>, checkpoints <https://huggingface.co/neuralmind/bert-base-portuguese-cased> e <https://huggingface.co/neuralmind/bert-large-portuguese-cased>, paper <https://arxiv.org/abs/1909.10649>, e sucessores PT-BR <https://huggingface.co/PORTULAN>, <https://huggingface.co/Itau-Unibanco/NorBERTo> e <https://huggingface.co/Tropic-AI/moBERTo>.
- **Redundâncias:** Substitui `DistilBERT` em PT-BR; focado em classificação supervisionada (complementando `bge-m3` e `GLiNER2`).
- **Viabilidade no `datalab`:** Alta afinidade com textos jurídicos/governamentais brasileiros, rodando via GPU no Modal (`nuvem/`) — nunca no `.venv` local.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Usar no **Modal GPU** quando houver checkpoint *fine-tuned* pronto; para novos treinos PT-BR em 2026 (sobretudo >512 tokens), comparar primeiro com `moBERTo`, `NorBERTo` ou `Albertina`.

#### 2.8 Hugging Face (`huggingface`)
- **O que é & status 2026 / licença:** Infraestrutura central de IA aberta (Hub de modelos/datasets + `huggingface_hub`, `transformers v5.0` lançado em jan/2026, `datasets`, `safetensors`). Licença **Apache-2.0**.
- **Evidências:** Hub <https://huggingface.co/>, repos <https://github.com/huggingface/transformers> e <https://github.com/huggingface/huggingface_hub>, e integração nativa DuckDB `hf://datasets/<org>/<dataset>/**/*.parquet` (<https://duckdb.org/>).
- **Redundâncias:** Fundação dos modelos do cluster; para ler datasets Parquet do Hub no `datalab`, a lib Python `datasets` é redundante frente ao protocolo nativo `hf://` do DuckDB 1.5 já instalado.
- **Viabilidade no `datalab`:** Zero custo local via DuckDB `hf://` (ou `uvx --from huggingface_hub hf`); `transformers`+`torch` devem ficar restritos ao Modal (`nuvem/`).
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Consultar datasets do Hub direto no DuckDB via `hf://` hoje mesmo (0 linhas no `pyproject.toml`) e isolar `transformers>=5` + `torch` nas imagens Modal.

#### 2.9 NetworkX (`NetworkX`)
- **O que é & status 2026 / licença:** Biblioteca Python padrão para teoria e análise de redes (centralidade, PageRank, caminhos mínimos, comunidades, fluxos). Versões **v3.5–3.7** (set/2026, Py 3.13) com arquitetura de *plugin-dispatch* para backends acelerados (`nx-parallel`, `graphblas-algorithms`, `nx-cugraph`). Licença **BSD-3-Clause**.
- **Evidências:** Docs <https://networkx.org/>, repo <https://github.com/networkx/networkx> e PyPI <https://pypi.org/project/networkx/>. Teto prático de memória em dicionários Python (~100k–300k nós em 8 GB RAM) facilmente contornado filtrando antes no BigQuery/DuckDB.
- **Redundâncias:** Resolve 90% dos estudos analíticos de grafos sem exigir `KùzuDB`, `neo4j` nem `TypeDB`; complementa `graphology` + `sigma.js` na camada visual.
- **Viabilidade no `datalab`:** Excelente — 100% Python puro (~5 MB, zero compilação Windows), ideal para redes de municípios IBGE, CNPJ/QSA (RFB), TSE e SUS.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Primeira escolha assim que abrir o primeiro notebook de redes: criar `[dependency-groups] grafos = ["networkx>=3.5"]` ou executar `uv run --with networkx`.

#### 2.10 KùzuDB (`KùzuDB`)
- **O que é & status 2026 / licença:** Banco de grafos embutido colunar com openCypher (MIT). **EVENTO CRÍTICO:** em **10 de outubro de 2025**, a **Apple adquiriu a Kùzu Inc.** e **arquivou abruptamente `kuzudb/kuzu` em modo somente leitura na versão `0.11.3`**, encerrando toda manutenção e suporte futuro a novos runtimes Python.
- **Evidências:** Repo arquivado <https://github.com/kuzudb/kuzu>, fork comunitário vivo **LadybugDB** (<https://github.com/LadybugDB/ladybug> / <https://ladybugdb.com/>) e alternativa SQL/PGQ nativa no DuckDB **DuckPGQ** (<https://duckpgq.org/>).
- **Redundâncias:** Substituído no `datalab` por **DuckDB + `DuckPGQ`** (zero banco extra) ou `NetworkX` (e **LadybugDB** caso precise de Cypher embutido).
- **Viabilidade no `datalab`:** Risco fatal adotar extensão C++ compilada sem mantenedor num projeto em Python `>=3.13`.
- **Veredito & recomendação prática:** **`Descartar`**. Não instalar `kuzu`; usar **`DuckPGQ`** no DuckDB já instalado ou acompanhar **`LadybugDB`**.

#### 2.11 Neo4j (`neo4j`)
- **O que é & status 2026 / licença:** Banco de grafos nativo cliente-servidor em **Java (JVM)** com Cypher/ISO GQL, em CalVer (`2025.xx`/`2026.xx`). Community Edition sob **GPLv3** (copyleft forte); driver Python (`neo4j`) sob **Apache-2.0**; nuvem AuraDB Free limitada a 200k nós/400k arestas com pausa automática após 72h sem escrita.
- **Evidências:** Site <https://neo4j.com/> e repo <https://github.com/neo4j/neo4j>. Requisitos reais de JVM (heap + page cache) + Desktop em Windows 11 8 GB RAM levam facilmente a *swapping*.
- **Redundâncias:** Superdimensionado para analytics frente a `NetworkX` e DuckDB + `DuckPGQ`.
- **Viabilidade no `datalab`:** Ruim localmente (JVM + daemon + GPLv3 violam a leveza do lab).
- **Veredito & recomendação prática:** **`Descartar`**. Não instalar Neo4j local; se quiser praticar Cypher por estudo curricular, usar pontualmente o **AuraDB Free** na nuvem sem acoplar ao `pyproject.toml`.

#### 2.12 TypeDB (`TypeDB`)
- **O que é & status 2026 / licença:** Banco polimórfico fortemente tipado (modelo PERA / hipergrafos / linguagem TypeQL), **reescrito de Java para Rust na linha v3.x (2025–2026)** (ganho de 3×–5×). Core sob **MPL-2.0**; drivers (`typedb-driver`, wheels Windows Py 3.13) sob **Apache-2.0**.
- **Evidências:** Site <https://typedb.com/>, repo <https://github.com/typedb/typedb> e PyPI <https://pypi.org/project/typedb-driver/>. Comunidade (HN/Reddit) elogia Rust/MPL-2.0, mas aponta curva íngreme do TypeQL, falta de modo *in-process* (daemon gRPC na porta 1729) e poucas integrações com Polars/DuckDB.
- **Redundâncias:** Nicho de ontologias formais/sistemas especialistas, distante de análise tabular/estatística.
- **Viabilidade no `datalab`:** Baixo encaixe — exige daemon servidor dedicado e modelagem lógica verbosa em vez do fluxo SQL/Arrow.
- **Veredito & recomendação prática:** **`Descartar`**. Fora do escopo operacional do `datalab`.

#### 2.13 Sigma.js (`sigma.js`)
- **O que é & status 2026 / licença:** Biblioteca JS/TS de renderização interativa de grafos em **WebGL** para milhares/dezenas de milhares de nós no navegador (`v3` estável / `v4` WebGL 2 + rótulos SDF), com ponte Python opcional `ipysigma`. Licença **MIT**.
- **Evidências:** Site <https://www.sigmajs.org/>, repo <https://github.com/jacomyal/sigma.js> e wrapper <https://pypi.org/project/ipysigma/>. Integrável em `marimo` (`mo.ui.anywidget`) e `site_docs/` via ESM/CDN 100% client-side.
- **Redundâncias:** Depende obrigatoriamente de `graphology` e complementa `NetworkX` (Python calcula métricas → `sigma.js` renderiza em WebGL).
- **Viabilidade no `datalab`:** Excelente — **0 bytes no `.venv`**, zero daemon, renderização na GPU do navegador dentro do MkDocs Material + marimo WASM.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Carregar via ESM/CDN (`mo.ui.anywidget` ou HTML estático em `site_docs/`) sempre que publicar redes grandes de dados públicos.

#### 2.14 Graphology (`graphology`)
- **O que é & status 2026 / licença:** Biblioteca JS/TS padrão de estruturas de grafos e algoritmos client-side (`graphology-library`: layouts ForceAtlas2, Noverlap, comunidades Louvain, >1M downloads/sem npm). Licença **MIT**.
- **Evidências:** Docs <https://graphology.github.io/>, repo <https://github.com/graphology/graphology> e npm <https://www.npmjs.com/package/graphology>. Motor oficial do `sigma.js` e do Gephi Lite.
- **Redundâncias:** Não compete com `NetworkX` (Python vs browser) e é pré-requisito obrigatório do `sigma.js`.
- **Viabilidade no `datalab`:** Idêntica ao `sigma.js` — impacto zero no `.venv` Python e na RAM local.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Usar sempre em par com `sigma.js` via ESM/CDN para visualizações interativas de redes no site ou notebooks WASM.

#### 2.15 Graphify (`graphify`)
- **O que é & status 2026 / licença:** CLI/skill viral em 2026 (~150k★, **pacote PyPI `graphifyy` com dois `y`**) para agentes de código converterem repositórios/docs em grafo AST (`tree-sitter` + `NetworkX` + Leiden). Licença **MIT**.
- **Evidências:** Repo <https://github.com/Graphify-Labs/graphify> e PyPI <https://pypi.org/project/graphifyy/>. Benchmarks independentes (Reddit `r/ClaudeCode`, HN) apontaram adoção próxima de 0% por LLMs sem hooks forçados e ruído/custo extra de tokens em repositórios pequenos.
- **Redundâncias:** Fora da categoria de análise de dados (auxiliar de navegação de monorepos legados).
- **Viabilidade no `datalab`:** Valor prático próximo de zero num repositório limpo de ~55 arquivos rastreados, além do risco de confusão nominal (`graphify` vs `graphifyy`).
- **Veredito & recomendação prática:** **`Descartar`**. Não incluir no `datalab`.

---

### 4.3 Categoria 3 — Documentos, PDF, OCR, Visão & Web Scraping / Busca

> **Cobertura:** **16 ferramentas únicas** (16 entradas brutas; grafia normalizada: `LLamaParse` → **LlamaParse**).
> **Placar de vereditos:** `Já no projeto`: **0** · `Adotar agora`: **1** (`Scrapling`) · `Opcional sob demanda`: **6** · `Redundante`: **4** · `Descartar`: **5**.
> *(Nota ambiental: nenhuma das 16 está em `pyproject.toml` ou `.mcp.json`, mas scripts experimentais locais em `data/` já validaram `rapidocr-onnxruntime` — pesos do `PaddleOCR` via ONNX — e o ambiente local do agente já conta com a skill global `scrapling-official`.)*

**Síntese das redundâncias internas:** Em PDFs e documentos públicos brasileiros (relatórios INEP/IBGE, Diários Oficiais, dicionários `.xlsx`/`.docx`), o roteamento ideal divide-se em duas camadas: `uvx markitdown` (MIT, CPU pura) para Office/HTML e **`Docling`** (MIT + `Granite-Docling-258M`) no **Modal GPU (`nuvem/`)** para tabelas complexas (TEDS ~0,89 vs ~0,81 do `Marker` e ~0,40 do `PyMuPDF4LLM`). O **`PyMuPDF 2.1`** (nov/2026) absorveu o `PyMuPDF4LLM` mantendo **AGPL-3.0**, enquanto `Marker` restringe pesos via OpenRAIL-M (<US$ 5M). Em OCR, `rapidocr-onnxruntime` (pesos `PaddleOCR` sem `paddlepaddle`) supera `Tesseract` e dispensa `OCRmyPDF`. Em coleta web de portais `.gov.br`, **`Scrapling`** (BSD-3-Clause) começa em `curl_cffi` sem navegador, tornando `Firecrawl` (AGPL-3.0, Docker 8–16 GB RAM) redundante e evitando `Skyvern` (AGPL-3.0) e `SerpApi` (litígio Google).

| Ferramenta *(entrada bruta)* | Subcategoria | Status 2026 | Licença | Impacto 8 GB RAM | Veredito |
|---|---|---|---|---|---|
| **Docling** | 3A — PDF / Documentos | Muito ativo (~53k–70k★, LF AI & Data, Granite-Docling-258M) | MIT (VLM Apache-2.0) | Alto local (`torch` ~1 GB+); Zero no Modal GPU | **Opcional sob demanda** |
| **Marker** | 3A — PDF / Documentos | Ativo (`datalab-to/marker`) | Código Apache-2.0 / Pesos OpenRAIL-M (<$5M) | Alto local (otimizado p/ GPU >=4 GB VRAM) | **Redundante** |
| **MarkItDown** | 3A — Conversão Office/Docs | Muito ativo (~87k–102k★, Microsoft + MCP) | MIT | Muito baixo (CPU pura via `uvx`) | **Opcional sob demanda** |
| **PyMuPDF** | 3A — Engine PDF Baixo Nível | Muito ativo (v2.1 nov/2026; absorveu 4LLM) | **AGPL-3.0** / Comercial | Baixo (~50–150 MB C/MuPDF CPU pura) | **Opcional sob demanda** |
| **PyMuPDF4LLM** | 3A — PDF → Markdown | **Absorvido pelo `pymupdf` 2.x** (wrapper transição) | **AGPL-3.0** / Comercial | Baixo (herda `pymupdf` 2.x) | **Redundante** |
| **LlamaParse** (`LLamaParse`) | 3A — PDF Cloud SaaS | Ativo (LlamaCloud; 10k créditos/mês grátis) | SaaS Proprietário | Zero local (100% nuvem) | **Opcional sob demanda** |
| **Tesseract** (`tesseract`) | 3B — OCR Clássico | Manutenção estável (v5.5.4 out/2026) | Apache-2.0 | Muito baixo (~30–100 MB), setup `.exe`/PATH chato | **Redundante** |
| **PaddleOCR** (`paddleOCR`) | 3B — OCR / Document AI | Muito ativo (v3.0+, PP-OCRv5, PP-StructureV3) | Apache-2.0 | Alto nativo (0,5–1,5 GB); Baixo via `RapidOCR` | **Opcional sob demanda** |
| **OCRmyPDF** | 3B — OCR → PDF/A Arquival | Ativo (v17.x, Py 3.13) | MPL-2.0 | Médio–Alto (DPI + Tesseract/Ghostscript) | **Descartar** |
| **Moondream** (`moondream`) | 3B — VLM / Visão Geral | Ativo (~10,2k★; v3/3.1 MoE 9B) | v2 Apache-2.0 / v3 **BSL 1.1** | Alto local (~3–4 GB v2; inviável v3 9B) | **Descartar** |
| **Firecrawl** | 3C — Web Scraping / Crawl | Muito ativo (Rust local + Docker + MCP) | **AGPL-3.0** / SaaS | Inviável via Docker (8–16 GB RAM) | **Redundante** |
| **Scrapling** (`d4vinci/scrapling`) | 3C — Scraping Adaptativo | Explosivo (~90k+★, v0.4.15+, MCP + skill) | BSD-3-Clause | Muito baixo em `Fetcher` (`curl_cffi`) | **Adotar agora** |
| **SerpApi** (`serpapi`) | 3C — API de Busca (SERP) | Ativo, **litígio Google v. SerpApi (2025–2026)** | SaaS Pago (SDK MIT) | Zero local (API HTTP) | **Descartar** |
| **Browser-use** | 3C — Agente de Navegador | Muito ativo (~121k★, CDP/REPL + Cloud) | MIT | Alto local (Chromium; 16 GB rec.); Zero Cloud | **Opcional sob demanda** |
| **Skyvern** | 3C — RPA Agêntico / Browser | Ativo (~23k★, YC; Docker+Postgres) | **AGPL-3.0** / SaaS | Alto local (Docker + Postgres + Chromium) | **Descartar** |
| **GPTResearcher** | 3C — Pesquisa Autônoma LLM | Ativo (~30,7k★, LangGraph + `gptr-mcp`) | Apache-2.0 | Médio (LangChain/LangGraph + custo API) | **Descartar** |

#### 3.1 Docling (`Docling`)
- **O que é & status 2026 / licença:** Biblioteca de conversão estrutural de documentos da IBM Research sob a **LF AI & Data Foundation** (PDF, DOCX, PPTX, XLSX, HTML, imagens → `DoclingDocument`, Markdown, JSON), com `TableFormer`, suporte a `RapidOCR/ONNX`, servidor MCP (`docling-mcp`) e o VLM compacto **`Granite-Docling-258M`** (set/2025, DocTags). ~53k–70k★, suporte Python 3.13/3.14. Licença **MIT** (`Granite-Docling-258M` sob Apache-2.0).
- **Evidências:** Repo <https://github.com/docling-project/docling>, docs <https://docling-project.github.io/docling/>, MCP <https://github.com/docling-project/docling-mcp>, VLM <https://huggingface.co/ibm-granite/granite-docling-258M> e benchmarks <https://github.com/opendataloader-project/opendataloader-bench> / <https://github.com/opendatalab/OmniDocBench> (TEDS ~0,89 em tabelas e ~0,90 em ordem de leitura, líder open-source).
- **Redundâncias:** Supera `Marker` (melhor em tabelas + MIT puro), `PyMuPDF`/`PyMuPDF4LLM` e `MarkItDown` em PDFs complexos, e dispensa `LlamaParse` em lotes grandes ou arquivos privados.
- **Viabilidade no `datalab`:** Pesado localmente (`torch` + modelos ~1 GB+ em 8 GB RAM), mas encaixe perfeito no **Modal GPU (`nuvem/`)** salvando Parquet/Markdown estruturado para DuckDB.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Padrão principal para PDFs complexos/tabelados (INEP, IBGE, DOU) via script remoto no **Modal GPU (`gpu="T4"`)**, nunca no `pyproject.toml` local.

#### 3.2 Marker (`Marker`)
- **O que é & status 2026 / licença:** Conversor deep-learning de PDF para Markdown/JSON (`datalab-to/marker`, PyPI `marker-pdf`) baseado no OCR Surya (~17–25+ págs/s em GPU). **Atenção à licença:** código migrou para **Apache-2.0**, porém os **pesos (Marker/Surya)** usam **AI Pubs OpenRAIL-M modificada** (gratuitos só para uso pessoal/pesquisa/empresas com receita e captação `< US$ 5M`, proibindo produto concorrente).
- **Evidências:** Repo <https://github.com/datalab-to/marker>, PyPI <https://pypi.org/project/marker-pdf/> e benchmarks <https://github.com/opendataloader-project/opendataloader-bench> (~0,81 em tabelas vs ~0,89 do Docling). Fóruns (`r/Rag`, HN) apontam lentidão em CPU e atrito da licença de pesos.
- **Redundâncias:** Quase 100% sobreposto ao `Docling`, perdendo em tabelas estatísticas e clareza de licença.
- **Viabilidade no `datalab`:** Inviável localmente em 8 GB RAM sem GPU; no Modal GPU, `Docling` já entrega mais valor.
- **Veredito & recomendação prática:** **`Redundante`**. Não adotar; padronizar em `Docling` no Modal GPU.

#### 3.3 MarkItDown (`MarkItDown`)
- **O que é & status 2026 / licença:** Utilitário Python leve da Microsoft (~87k–102k★, Python 3.13, extras modulares e `markitdown-mcp`) que converte `.docx`, `.xlsx`, `.pptx`, HTML, CSV, JSON, ZIP e PDFs simples para Markdown. Licença **MIT**.
- **Evidências:** Repo <https://github.com/microsoft/markitdown> e PyPI <https://pypi.org/project/markitdown/>. Avaliações (`r/Rag`, `r/LangChain`) alertam que ele colapsa tabelas e multi-colunas em PDFs complexos (sem motor de layout/OCR nativo), mas o elogiam como opção ultraleve para arquivos **Office**.
- **Redundâncias:** Não compete com `Docling` em PDFs complexos; complementa-o em planilhas/dicionários Office (`.xlsx`/`.docx`/`.pptx`).
- **Viabilidade no `datalab`:** Excelente em Windows 11 8 GB RAM (CPU pura, poucos MB), sem precisar entrar no `pyproject.toml`.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Executar efêmero via `uvx markitdown arquivo.xlsx` exclusivamente para arquivos Office/HTML (nunca para PDFs tabelados).

#### 3.4 PyMuPDF (`PyMuPDF`)
- **O que é & status 2026 / licença:** Binding Python para a engine C MuPDF (`pymupdf` / legado `fitz`), mantido pela Artifex Software. Em **novembro de 2026 lançou a v2.1** (MuPDF 1.28.6, wheels Windows Py 3.13), **incorporando nativamente o layout/Markdown antes separado no `pymupdf4llm`**. **Licença dupla GNU AGPL-3.0 ou Comercial.**
- **Evidências:** Repo <https://github.com/pymupdf/PyMuPDF>, docs <https://pymupdf.readthedocs.io/>, PyPI <https://pypi.org/project/PyMuPDF/> e benchmark <https://github.com/opendataloader-project/opendataloader-bench> (rei de velocidade em CPU ~0,05–0,1 s/pág, mas fraco em tabelas ~0,40 TEDS; AGPL-3.0 bloqueia adoção em bibliotecas permissivas).
- **Redundâncias:** Absorveu `PyMuPDF4LLM`; perde em tabelas para `Docling`, mas vence em velocidade bruta para fatiar/inspecionar PDFs digitais nativos.
- **Viabilidade no `datalab`:** Leve em 8 GB RAM (~50–150 MB), mas a licença **AGPL-3.0** desaconselha acoplamento em `pyproject.toml` ou código versionado de `src/datalab/`.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Usar apenas ad-hoc pessoal via `uv run --with pymupdf`; se versionar extração leve de PDF em `src/datalab/`, preferir alternativas permissivas (`pypdfium2` + `pdfplumber`).

#### 3.5 PyMuPDF4LLM (`PyMuPDF4LLM`)
- **O que é & status 2026 / licença:** Extensão de conversão PDF → Markdown da Artifex. **Mudança crítica em 2026:** absorvida pelo pacote principal **`pymupdf` 2.0/2.1 (nov/2026)**, tornando `pymupdf4llm` um **wrapper de transição/compatibilidade**. Mesma licença **AGPL-3.0 / Comercial**.
- **Evidências:** PyPI <https://pypi.org/project/pymupdf4llm/>, repo <https://github.com/pymupdf/PyMuPDF> e benchmark <https://github.com/opendataloader-project/opendataloader-bench> (~0,73 global / ~0,40 tabelas).
- **Redundâncias:** 100% absorvido pelo `PyMuPDF` 2.x e qualitativamente superado pelo `Docling`.
- **Viabilidade no `datalab`:** Nenhuma justificativa para instalar pacote wrapper redundante sob AGPL-3.0.
- **Veredito & recomendação prática:** **`Redundante`**. Não adotar; chamar `pymupdf>=2.1` pontualmente ou `Docling` para tabelas.

#### 3.6 LlamaParse (`LLamaParse`)
- **O que é & status 2026 / licença:** Serviço gerenciado **LlamaCloud** (LlamaIndex; SDKs `llama-cloud-services`/`llama-parse`) para parsing complexo em modos *Fast* (1 crédito/pág), *Cost-Effective* (3), *Agentic* (10) e *Agentic Plus* (25). **Plano grátis: 10.000 créditos/mês** (~400 a 10.000 páginas/mês conforme modo; cache = 0 créditos). **SaaS proprietário fechado** (SDK open-source).
- **Evidências:** Plataforma <https://cloud.llamaindex.ai/>, docs <https://docs.cloud.llamaindex.ai/> e PyPI <https://pypi.org/project/llama-cloud-services/>. Fóruns (`r/Rag`, HN) destacam a praticidade sem GPU, mas alertam para custo nos modos *Agentic* e envio de arquivos a nuvem de terceiros.
- **Redundâncias:** Compete com `Docling` no Modal GPU (que vence em privacidade e custo em lote).
- **Viabilidade no `datalab`:** Zero RAM local nos 8 GB; cota gratuita útil apenas para **PDFs públicos** esporádicos (nunca usar com dados privados/LGPD).
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Válvula de escape pontual dentro dos 10k créditos/mês para algum PDF público caótico quando não compensar subir Modal GPU.

#### 3.7 Tesseract (`tesseract`)
- **O que é & status 2026 / licença:** Motor clássico C++/LSTM de OCR (`pytesseract`), mantido de forma estável até **v5.5.4 (out/2026)**, +100 idiomas (`por`). Licença **Apache-2.0**.
- **Evidências:** Repo <https://github.com/tesseract-ocr/tesseract> e docs <https://tesseract-ocr.github.io/>. Exige instalador `.exe` externo + `PATH` + `por.traineddata` no Windows e degrada rapidamente em capturas de tela, sombras, ruído ou acentuação PT-BR frente a modelos neurais modernos.
- **Redundâncias:** Superado por `RapidOCR` (pesos do `PaddleOCR` via ONNX) em precisão e facilidade de instalação reproduzível via `uv` no Windows.
- **Viabilidade no `datalab`:** Introduz dependência binária fora do `uv` nos dois laptops Windows sem ganhar em precisão.
- **Veredito & recomendação prática:** **`Redundante`**. Não instalar; padronizar OCR leve em `rapidocr-onnxruntime`.

#### 3.8 PaddleOCR (`paddleOCR`)
- **O que é & status 2026 / licença:** Suíte open-source de OCR e Document AI da Baidu. Geração **PaddleOCR 3.0+** (2025–2026) traz **PP-OCRv5** (+100 idiomas incl. PT-BR/manuscrito), **PP-StructureV3** (tabelas/fórmulas → Markdown) e suporte Windows Py 3.13. Licença **Apache-2.0**.
- **Evidências:** Repo <https://github.com/PaddlePaddle/PaddleOCR>, PyPI <https://pypi.org/project/paddleocr/>, e alternativa leve comunitária **RapidOCR** (<https://github.com/RapidAI/RapidOCR> / <https://pypi.org/project/rapidocr-onnxruntime/>). Comunidade destaca o dilema: pesos excelentes, mas runtime `paddlepaddle` pesado (0,5–1,5 GB).
- **Redundâncias:** Substitui `Tesseract`; em PDF completo, `PP-StructureV3` disputa com `Docling` (que já integra `RapidOCR`).
- **Viabilidade no `datalab`:** Scripts exploratórios locais em `data/` já comprovaram que **`rapidocr-onnxruntime`** entrega os pesos PP-OCR em CPU leve no Windows 11 8 GB sem o bloat do `paddlepaddle`.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Não instalar `paddlepaddle` no `.venv`; usar `uv run --with rapidocr-onnxruntime` localmente para OCR pontual e `PaddleOCR 3.0` completo apenas no **Modal GPU (`nuvem/`)** em lotes pesados.

#### 3.9 OCRmyPDF (`OCRmyPDF`)
- **O que é & status 2026 / licença:** CLI/biblioteca Python (`v17.x`, Py 3.13) que injeta camada de texto OCR (via Tesseract) gerando **PDF/A arquival pesquisável**. Licença **MPL-2.0**.
- **Evidências:** Repo <https://github.com/ocrmypdf/OCRmyPDF> e docs <https://ocrmypdf.readthedocs.io/>. No Windows exige binários externos no `PATH` (Tesseract, Ghostscript, `unpaper`) e consome ~15 bytes/pixel × `--jobs` (risco de OOM em scans de alta DPI).
- **Redundâncias:** Arquivamento PDF/A não extrai tabelas/Markdown para DuckDB/Polars (etapa inútil frente a `Docling` ou `RapidOCR`).
- **Viabilidade no `datalab`:** Baixa aderência de escopo e alto atrito de binários nativos no Windows 11 8 GB.
- **Veredito & recomendação prática:** **`Descartar`**. Fora do escopo analítico do `datalab`.

#### 3.10 Moondream (`moondream`)
- **O que é & status 2026 / licença:** Família de VLMs compactos (~10,2k★) para legenda, VQA, detecção de objetos e contagem em imagens. Evoluiu do **Moondream 2** (~2B denso, **Apache-2.0**) para **Moondream 3 / 3.1** (MoE **9B totais / 2B ativos**, **BSL 1.1** *source-available*, proibindo API concorrente por 2 anos).
- **Evidências:** Repo <https://github.com/vikhyat/moondream>, site <https://moondream.ai/> e HF <https://huggingface.co/moondream/moondream3-preview>. Análises técnicas apontam ausência de suporte nativo a PDFs multi-página e inferioridade frente a parsers especializados em OCR/tabelas densas.
- **Redundâncias:** Superado em documentos por `Granite-Docling-258M` (`Docling`) e `PaddleOCR`, e em visão pontual por modelos Gemini multimodais.
- **Viabilidade no `datalab`:** Inadequado em 8 GB RAM (~3–4 GB no v2; inviável nos 9B totais do v3 MoE) e sem estudo ativo de visão computacional no repositório.
- **Veredito & recomendação prática:** **`Descartar`**. Fora do escopo atual e pesado demais localmente.

#### 3.11 Firecrawl (`Firecrawl`)
- **O que é & status 2026 / licença:** Plataforma de web scraping/crawling para LLMs (Cloud SaaS com 1.000 créditos/mês grátis / pago a partir de US$ 19/mês; self-host Docker com Node + Playwright + Redis + Postgres + RabbitMQ; binário recente `firecrawl-local` em Rust; MCP oficial). **Licença GNU AGPL-3.0** / comercial.
- **Evidências:** Repo <https://github.com/firecrawl/firecrawl>, docs <https://docs.firecrawl.dev/> e site <https://www.firecrawl.dev/>. Comunidade (`r/webscraping`, HN) critica o self-host Docker pesado (**8–16 GB de RAM**), migrando para Scrapling em hardware modesto.
- **Redundâncias:** Fortemente redundante frente ao **`Scrapling`** (Python nativo, BSD-3, sem Docker nem créditos mensais).
- **Viabilidade no `datalab`:** Self-host Docker inviável em 8 GB RAM; cloud/local duplicam o que o Scrapling já entrega sem AGPL-3.0.
- **Veredito & recomendação prática:** **`Redundante`**. Não adotar; padronizar coleta web em **`Scrapling`**.

#### 3.12 Scrapling (`d4vinci/scrapling`)
- **O que é & status 2026 / licença:** Framework Python adaptativo de web scraping/crawling (**90k+★**, `v0.4.15+`, Python 3.13 Windows) com parser auto-adaptativo a mudanças de HTML, fetchers em camadas (`Fetcher` HTTP via `curl_cffi` com impersonação TLS/HTTP3 sem navegador → `DynamicFetcher` Playwright + `capture_xhr` → `StealthyFetcher` Patchright/Camoufox), framework de Spiders assíncrono (`crawldir`, `robots.txt`), CLI Markdown anti-prompt-injection (`--ai-targeted`) e servidor MCP (`scrapling[ai]`). Licença **BSD-3-Clause**.
- **Evidências:** Repo <https://github.com/D4Vinci/Scrapling> e docs <https://scrapling.readthedocs.io/>. Amplamente citado em `r/webscraping` e HN como melhor equilíbrio entre RAM mínima e resiliência; a skill oficial `scrapling-official` já está disponível no ambiente global do agente.
- **Redundâncias:** Substitui `Firecrawl` e elimina `Browser-use`/`Skyvern` em ~95% dos cenários de coleta de portais públicos (inclusive interceptando JSONs XHR).
- **Viabilidade no `datalab`:** Aderência máxima — `Fetcher` (`curl_cffi`) consome poucas dezenas de MB nos 8 GB RAM e coleta tabelas de portais `.gov.br` fora da `basedosdados` direto para Polars/DuckDB (no modo navegador, limitar `max_pages=1` ou `2`).
- **Veredito & recomendação prática:** **`Adotar agora`**. Formalizar como padrão oficial de coleta web do `datalab` via instalação isolada (`uv tool install "scrapling[all]"` ou `uv run --with scrapling`), sem inflar o `.venv` base; começar sempre por `Fetcher` (`curl_cffi`) respeitando `robots.txt` e `download_delay`.

#### 3.13 SerpApi (`serpapi`)
- **O que é & status 2026 / licença:** API SaaS de scraping de buscadores (Google, Scholar, News, Maps). Grátis limitado a 250 buscas/mês; Starter US$ 25/mês (1k buscas = US$ 25/1k). **Evento jurídico 2025–2026:** processo **Google v. SerpApi** iniciado em dez/2025 (tese DMCA rejeitada em jul/2026, queixa emendada ativa). SaaS proprietário (SDK MIT).
- **Evidências:** Site <https://serpapi.com/>, repo <https://github.com/serpapi/serpapi-python> e PyPI <https://pypi.org/project/serpapi/>. Comparativos mostram alternativas 15–25× mais baratas (Serper.dev ~$1/1k, DataForSEO ~$0,60/1k).
- **Redundâncias:** Nicho de SERP/SEO sem interseção com dados públicos tabulares ou scraping direto (`Scrapling`).
- **Viabilidade no `datalab`:** Custo injustificável, risco jurídico e utilidade nula para o laboratório.
- **Veredito & recomendação prática:** **`Descartar`**. Usar busca web do agente ou APIs acadêmicas abertas (OpenAlex/Crossref) quando precisar de literatura.

#### 3.14 Browser-use (`Browser-use`)
- **O que é & status 2026 / licença:** Biblioteca Python líder (~121k★, Python 3.13) para agentes LLM controlarem navegadores via CDP/REPL + **Browser Use Cloud** (~US$ 0,06/h de navegador). Licença **MIT**.
- **Evidências:** Repo <https://github.com/browser-use/browser-use>, site <https://browser-use.com/> e PyPI <https://pypi.org/project/browser-use/>. HN e `r/AI_Agents` alertam para alto uso de RAM local (16 GB recomendados com Chromium), consumo de tokens, não-determinismo e risco de *prompt injection* em sessões autenticadas.
- **Redundâncias:** Supera `Skyvern` (MIT vs AGPL-3.0, sem Docker+Postgres), mas perde amplamente para `Scrapling` em custo, RAM e reprodutibilidade em coleta estruturada.
- **Viabilidade no `datalab`:** Pesado localmente em 8 GB RAM; válido apenas como plano B via Cloud/Modal em portais governamentais interativos impossíveis via HTTP/XHR.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Não instalar no `pyproject.toml`; reservar exclusivamente via Browser Use Cloud ou Modal caso um portal legado não ceda ao `Scrapling`.

#### 3.15 Skyvern (`Skyvern`)
- **O que é & status 2026 / licença:** Plataforma RPA agêntica baseada em visão + DOM (~23k★, YC), voltada a back-office corporativo (faturas, seguros, formulários). Self-host exige **Docker Compose + PostgreSQL + Chromium**. **Licença GNU AGPL-3.0** / SaaS comercial.
- **Evidências:** Repo <https://github.com/Skyvern-AI/skyvern>, site <https://www.skyvern.com/> e docs <https://docs.skyvern.com/>. Comparativos apontam `Browser-use` como opção muito mais limpa e extensível em Python sem trava AGPL.
- **Redundâncias:** Totalmente coberto por `Scrapling` + `Browser-use`.
- **Viabilidade no `datalab`:** Inadequado em 8 GB RAM (Docker+Postgres+Chromium), licença AGPL-3.0 e foco RPA corporativo.
- **Veredito & recomendação prática:** **`Descartar`**. Não adotar.

#### 3.16 GPTResearcher (`GPTResearcher`)
- **O que é & status 2026 / licença:** Agente open-source de pesquisa profunda (~30,7k★, Python 3.11–3.13, LangGraph + FastAPI/Next.js + `gptr-mcp`) que sintetiza relatórios Markdown/PDF com citações (custo operacional de US$ 0,10–1,00+/relatório em APIs LLM/Tavily). Licença **Apache-2.0**.
- **Evidências:** Repo <https://github.com/assafelovic/gpt-researcher>, docs <https://docs.gptr.dev/> e PyPI <https://pypi.org/project/gpt-researcher/>. Comunidade aponta que para uso individual perdeu protagonismo para Deep Research nativo (Gemini/ChatGPT) e fluxos de pesquisa do próprio agente.
- **Redundâncias:** Não produz tabelas para DuckDB/Polars e duplica ferramentas de pesquisa web já disponíveis sem custo de manutenção.
- **Viabilidade no `datalab`:** Árvore pesada (LangChain/LangGraph/scrapers) e baixo valor incremental para um lab quantitativo.
- **Veredito & recomendação prática:** **`Descartar`**. Não instalar no `datalab`.

---

### 4.4 Categoria 4 — Áudio, Fala/ASR, Diarização, Biometria Vocal & Voz Real-Time

> **Cobertura:** **20 ferramentas únicas** (20 entradas brutas; correção de grafia: `d-vectors;` → **d-vectors**).
> **Placar de vereditos:** `Já no projeto`: **0** · `Adotar agora`: **0** · `Opcional sob demanda`: **8** · `Redundante`: **6** · `Descartar`: **6**.

**Síntese das redundâncias internas:** O `datalab` hoje possui **zero datasets ou módulos de áudio**, portanto nenhuma biblioteca de voz entra no `pyproject.toml` agora. Se surgir um estudo analítico de falas (audiências públicas, sessões legislativas, podcasts), há dois caminhos limpos sem tocar o laptop de 8 GB RAM: (1) **Google Speech-to-Text v2 (`Chirp 3`, Dynamic Batch ~$0,18/h)** reaproveitando o projeto GCP/ADC já configurado — tornando `deepgram`, `assemblyai` e `Azure Speech` redundantes no escopo batch; ou (2) **Modal GPU (`nuvem/`)** com `faster-whisper` (`large-v3-turbo`) / `whisperx` (`faster-whisper` + `pyannote` 4.0 sem teto de falantes, tornando `NeMo Sortformer` — limitado a 4 falantes e Linux/CUDA — redundante). No Windows local só cabem `FFmpeg` (`winget`), `Silero VAD` v6 (ONNX ~2 MB) e `DeepFilterNet3` via binário Rust `deep-filter.exe` (superando `RNNoise`). Em biometria vocal, `ECAPA-TDNN`, `x-vectors` e `d-vectors` são **arquiteturas acadêmicas** (não pacotes standalone), onde `ECAPA-TDNN` supera as duas anteriores. `Demucs` foi arquivado em jan/2025, `Charoite_audio` é um app macOS 16–32 GB RAM, `pipecat`/`WavLM` pertencem a repositórios separados e `moneyprinterV2` é um bot AGPL-3.0 quebradiço de spam.

| Ferramenta *(entrada bruta)* | Subcategoria | Status 2026 | Licença | Impacto 8 GB RAM | Veredito |
|---|---|---|---|---|---|
| **Whisper** (`whisper`) | 4A — ASR Open-Weights | Estável (`large-v3-turbo`; `faster-whisper` v1.2.1) | MIT | Alto local (3–6 GB + `torch`); Zero no Modal | **Opcional sob demanda** |
| **WhisperX** (`whisperx`) | 4A — ASR + Alinhamento + Diarização | Ativo (PR Py 3.13 #1256; `faster-whisper` + `pyannote`) | BSD-2-Clause (+ pesos CC-BY / NC) | Muito alto local; Zero no Modal GPU | **Opcional sob demanda** |
| **Deepgram** (`deepgram`) | 4A — ASR Cloud API | Muito ativo (Nova-3, SDK v6+, $200 créditos) | SaaS Comercial (SDK MIT) | Muito baixo (cliente HTTP/WS leve) | **Redundante** |
| **AssemblyAI** (`assemblyai`) | 4A — ASR Cloud API | Muito ativo (Universal-2 / STT-3.7, $50 créditos) | SaaS Comercial (SDK MIT) | Muito baixo (cliente HTTP/WS leve) | **Redundante** |
| **Azure Speech** | 4A — ASR Cloud Enterprise | Ativo (LLM Speech / Fast Transcription) | SaaS Comercial (SDK C++/REST) | Baixo em RAM (atrito binários C++/VC++ Win) | **Redundante** |
| **Google Speech-to-Text** | 4A — ASR Cloud GCP v2 | Muito ativo (v2, Chirp 2/3, Dynamic Batch ~$0,18/h) | SaaS GCP (SDK Apache-2.0) | Muito baixo (reaproveita `google-auth`/ADC) | **Opcional sob demanda** |
| **pyannote** (`pyannote`) | 4B — Diarização de Falantes | Muito ativo (`pyannote.audio` 4.0 + `community-1`) | MIT código / CC-BY-4.0 pesos gated | Alto local (picos em áudios longos); Zero Modal | **Opcional sob demanda** |
| **Silero VAD** | 4B — Detecção de Voz (VAD) | Muito ativo (v6.2.x; ONNX ~2 MB sem PyTorch) | MIT | Muito baixo (<50 MB RAM, <1% CPU) | **Opcional sob demanda** |
| **NeMo Sortformer** | 4B — Diarização Streaming | Ativo (`4spk-v2/v2.1`; teto rígido 4 falantes) | Apache-2.0 / CC-BY-4.0 | Inviável local (Linux/WSL2 + CUDA obrigatórios) | **Redundante** |
| **ECAPA-TDNN** | 4B — Arquitetura Biometria Vocal | Padrão consolidado (SpeechBrain / WeSpeaker) | Apache-2.0 (implementações) | Moderado/Alto local (`torch`); Zero no Modal | **Opcional sob demanda** |
| **x-vectors** | 4B — Arquitetura Biometria Vocal | Legado / baseline histórico (2018; Kaldi/SB) | Apache-2.0 (Kaldi / SpeechBrain) | Moderado/Alto (Kaldi C++ ou PyTorch) | **Redundante** |
| **d-vectors** (`d-vectors;`) | 4B — Arquitetura Biometria Vocal | Obsoleto / histórico (2014/GE2E; Resemblyzer parado) | Conceito aberto / Apache-2.0 | Baixo/Moderado (sem sentido técnico em 2026) | **Descartar** |
| **WavLM** | 4B — Modelo Fundacional SSL | Estável / pesquisa (Microsoft UniLM 95M–316M) | MIT (derivados frequentemente NC) | Alto/Muito alto (4–12 GB VRAM + `torch`) | **Descartar** |
| **Charoite_audio** | 4B — App Reuniões Local-First | Nicho (~16★; foco macOS `ScreenCaptureKit`) | Apache-2.0 (+ termos modelos) | Inviável (exige 16–32 GB RAM + macOS) | **Descartar** |
| **FFmpeg** | 4C — Transcodificação Mídia | Muito ativo (linhas 7/8/9; CLI universal) | LGPL v2.1+ / GPL v2+ | Baixo (binário nativo streaming via `winget`) | **Opcional sob demanda** |
| **DeepFilterNet** | 4C — Redução de Ruído Neural | Estável (DeepFilterNet3 v0.5.6; Rust + PyTorch) | MIT OR Apache-2.0 | Muito baixo via `deep-filter.exe` (evitar `pip`) | **Opcional sob demanda** |
| **Demucs** | 4C — Separação Musical (Stems) | **Arquivado pela Meta** (01/01/2025; fork manutenção) | MIT código / restrições nos pesos | Alto (8–16 GB RAM, 4–8 GB VRAM, `torch`) | **Descartar** |
| **RNNoise** | 4C — Redução de Ruído em C | Maduro/manutenção (Xiph v0.2 AVX2/RTCD) | BSD-3-Clause | Muito baixo em C (exige compilar; já no FFmpeg) | **Redundante** |
| **Pipecat** (`pipecat`) | 4D — Agentes Voz Real-Time | Muito ativo (Daily, Py 3.11–3.14, 150+ provedores) | BSD-2-Clause | Baixo (cloud) a Alto (local); fora de escopo | **Descartar** |
| **MoneyPrinterV2** (`moneyprinterV2`) | 4D — Bot Vídeos/Redes Sociais | Frágil (~32k+★; Selenium/Firefox/MoviePy) | **AGPL-3.0** | Moderado/Alto (Firefox + MoviePy); zero valor | **Descartar** |

#### 4.1 Whisper (`whisper`)
- **O que é & status 2026 / licença:** Família open-weights de ASR multilíngue (incl. `pt-BR`) da OpenAI (`openai-whisper` v20250625, marco **`large-v3-turbo`** ~809M params, 6–8× mais rápido que `large-v3`). Em produção Python domina **`faster-whisper`** (v1.2.1, CTranslate2, INT8/FP16, Silero VAD embutido, Python 3.13). Licença **MIT**.
- **Evidências:** Repo oficial <https://github.com/openai/whisper>, PyPI <https://pypi.org/project/openai-whisper/> e implementação recomendada <https://github.com/SYSTRAN/faster-whisper>.
- **Redundâncias:** Base interna do `whisperx`; supera APIs cloud em custo/privacidade para grandes lotes em GPU sob demanda.
- **Viabilidade no `datalab`:** Pesado localmente em 8 GB RAM (`torch` + 3–6 GB RAM em modelos grandes), mas encaixe limpo no **Modal GPU (`nuvem/`)** devolvendo JSON/Parquet.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Se surgir estudo de transcrição pura em lote, rodar `faster-whisper` (`large-v3-turbo`) em script remoto `nuvem/` no Modal.

#### 4.2 WhisperX (`whisperx`)
- **O que é & status 2026 / licença:** Pipeline composto de transcrição em lote (~70× tempo real em GPU) que une VAD + `faster-whisper` + alinhamento fonético `wav2vec2` (timestamps por palavra) + diarização `pyannote` (`community-1`). Suporte `uv` e PR #1256 para Py 3.13. Código **BSD-2-Clause**, mas **atenção às licenças transitivas** (`pyannote` CC-BY-4.0 gated; alguns alinhadores `wav2vec2` CC-BY-NC-4.0).
- **Evidências:** Repo <https://github.com/m-bain/whisperX> e PyPI <https://pypi.org/project/whisperx/>. Issues no Windows apontam atritos de wheels PyTorch/CUDA/Py 3.13 e necessidade de `FFmpeg` + `HF_TOKEN`.
- **Redundâncias:** Unifica `whisper` + `Silero VAD` + `pyannote` numa passada só para produzir tabelas `(falante, inicio_s, fim_s, texto)`.
- **Viabilidade no `datalab`:** Inviável localmente em Windows 8 GB; excelente em container Linux/CUDA no **Modal GPU (`nuvem/`)**.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Usar exclusivamente em `nuvem/` no Modal GPU (com `HF_TOKEN` em Modal Secret) se houver estudo multi-locutor.

#### 4.3 Deepgram (`deepgram`)
- **O que é & status 2026 / licença:** API SaaS de STT/TTS/Voice Agents; modelo **Nova-3** (`pt-BR` e *code-switching*), batch ~$0,26/h, streaming <300 ms ~$0,46/h e **$200 em créditos iniciais**. SaaS comercial (SDK `deepgram-sdk` v6+ **MIT**, Py 3.13).
- **Evidências:** Docs <https://developers.deepgram.com/>, preços <https://deepgram.com/pricing>, SDK <https://github.com/deepgram/deepgram-python-sdk> e PyPI <https://pypi.org/project/deepgram-sdk/>.
- **Redundâncias:** Redundante no perfil batch do `datalab` frente a `Google Speech-to-Text` (~$0,18/h no mesmo GCP) e `whisper`/`whisperx` no Modal.
- **Viabilidade no `datalab`:** Leve em RAM, mas abre conta, chave e faturamento paralelos sem demanda de tempo real.
- **Veredito & recomendação prática:** **`Redundante`**. Reservar apenas para projeto separado de voz em tempo real (com `pipecat`).

#### 4.4 AssemblyAI (`assemblyai`)
- **O que é & status 2026 / licença:** API SaaS de transcrição e *Audio Intelligence* (diarização, redação PII) cobrada por segundo: **Universal-2** ($0,15/h) e **Universal-3 / STT-3.7** ($0,21/h, excelente `pt-BR` ruidoso), com ~$50 em créditos iniciais. SaaS comercial (SDK **MIT**, Py 3.13).
- **Evidências:** Docs <https://www.assemblyai.com/docs>, preços <https://www.assemblyai.com/pricing>, SDK <https://github.com/AssemblyAI/assemblyai-python-sdk> e PyPI <https://pypi.org/project/assemblyai/>.
- **Redundâncias:** Sobrepõe-se a `Google Speech-to-Text`, `deepgram`, `Azure Speech` e `whisperx`.
- **Viabilidade no `datalab`:** Leve em RAM, mas duplica provedor/faturamento fora do GCP e Modal sem caso de uso ativo.
- **Veredito & recomendação prática:** **`Redundante`**. Não adotar no `datalab`.

#### 4.5 Azure Speech (`Azure Speech`)
- **O que é & status 2026 / licença:** Serviço STT/TTS corporativo da Microsoft (Batch ~$0,18/h, Fast ~$0,36/h, real-time ~$1,00/h, atualizações *LLM Speech* 2026). SaaS Microsoft (SDK clássico `azure-cognitiveservices-speech` com binários C++ + novo REST `azure-ai-transcription`).
- **Evidências:** Docs <https://learn.microsoft.com/en-us/azure/ai-services/speech-service/>, preços <https://azure.microsoft.com/en-us/pricing/details/cognitive-services/speech-services/> e PyPI <https://pypi.org/project/azure-cognitiveservices-speech/> / <https://pypi.org/project/azure-ai-transcription/>. Relatos citam atrito recorrente de binários C++/VC++ por versão Python no Windows.
- **Redundâncias:** Totalmente sobreposto a `Google Speech-to-Text` exigindo tenant/nuvem Azure paralela.
- **Viabilidade no `datalab`:** Péssimo encaixe (multi-cloud desnecessária + atrito Windows).
- **Veredito & recomendação prática:** **`Redundante`**. Evitar no `datalab`.

#### 4.6 Google Speech-to-Text (`Google Speech-to-Text`)
- **O que é & status 2026 / licença:** Serviço gerenciado do GCP (API **v2** regional com modelos **Chirp 2** e **Chirp 3**, 100+ idiomas incl. `pt-BR`). **Dynamic Batch** a ~$0,18/h ($0,003/min), padrão/streaming ~$0,96/h, cota Free Tier (60 min/mês elegível). Cliente `google-cloud-speech` **Apache-2.0**, Py 3.13/3.14.
- **Evidências:** Docs v2 <https://cloud.google.com/speech-to-text/v2/docs>, preços <https://cloud.google.com/speech-to-text/pricing> e PyPI <https://pypi.org/project/google-cloud-speech/>.
- **Redundâncias:** Substitui `deepgram`, `assemblyai` e `Azure Speech` dentro da mesma nuvem GCP do `datalab`; complementa `whisper`/`whisperx` quando os áudios já estiverem no GCS.
- **Viabilidade no `datalab`:** Melhor API de fala do cluster — reaproveita `google-auth`, `google-api-core` e o ADC do projeto GCP com impacto mínimo nos 8 GB RAM.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Não instalar hoje; se surgir corpus falado no GCS, executar via `uv run --with google-cloud-speech` usando `BatchRecognize` (`chirp_3`) e estimativa prévia de custo.

#### 4.7 pyannote (`pyannote`)
- **O que é & status 2026 / licença:** Biblioteca PyTorch padrão de mercado para **diarização de falantes** com número ilimitado de interlocutores. Versão **4.0** (2025–2026, Py 3.13 + `torchcodec`) trouxe **`pyannote/speaker-diarization-community-1`** (VBx, ~50% menos confusão de locutor e camada `exclusive_speaker_diarization`). Código **MIT**; pesos comunitários **CC-BY-4.0** (gated com `HF_TOKEN`).
- **Evidências:** Repo <https://github.com/pyannote/pyannote-audio>, PyPI <https://pypi.org/project/pyannote-audio/>, modelo <https://huggingface.co/pyannote/speaker-diarization-community-1> e site <https://www.pyannote.ai/>. Issues da v4.0 registram picos de VRAM/RAM em áudios >60 min (recomendando 8–12 GB VRAM ou 16 GB RAM).
- **Redundâncias:** Supera `NeMo Sortformer` (sem teto de 4 falantes) e já vem integrado no `whisperx`.
- **Viabilidade no `datalab`:** Pesado demais no laptop 8 GB RAM (`torch` + OOM em áudios longos); limpo no **Modal GPU (`nuvem/`)**.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Rodar exclusivamente em container Linux/CUDA no Modal (de preferência já dentro do `whisperx`).

#### 4.8 Silero VAD (`Silero VAD`)
- **O que é & status 2026 / licença:** Detector neural ultraleve de atividade de voz (6.000+ idiomas, 8/16 kHz). Série **v6.x (`v6.2.x`)** reduziu ~16% dos erros em áudio ruidoso e tornou `torchaudio`/`onnxruntime` opcionais — rodando em **ONNX (~1,2–2 MB)** sem PyTorch. Licença **MIT**.
- **Evidências:** Repo <https://github.com/snakers4/silero-vad> e PyPI <https://pypi.org/project/silero-vad/>. ~300k parâmetros, inferência em 200–400 µs/chunk (<1% de 1 núcleo CPU, <50 MB RAM).
- **Redundâncias:** Sem concorrente direto — peça complementar que corta silêncios antes de ASR/diarização para reduzir alucinações e custo de API.
- **Viabilidade no `datalab`:** Único modelo neural do Cluster 4 que roda com folga absoluta em Windows 11 8 GB RAM (via `onnxruntime` CPU), mas sem áudios no projeto hoje.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Usar via `uv run --with silero-vad,onnxruntime` se um dia pré-processar áudios localmente antes de enviar ao GCP ou Modal.

#### 4.9 NeMo Sortformer (`NeMo Sortformer`)
- **O que é & status 2026 / licença:** Arquitetura neural *end-to-end* de diarização streaming da NVIDIA (ICML, `diar_streaming_sortformer_4spk-v2/v2.1` com Fast-Conformer + Arrival-Order Speaker Cache). Framework `NVIDIA/NeMo` sob **Apache-2.0**; pesos sob **CC-BY-4.0**.
- **Evidências:** Paper <https://arxiv.org/abs/2409.06656>, modelos <https://huggingface.co/nvidia/diar_sortformer_4spk-v1> / <https://huggingface.co/nvidia/diar_streaming_sortformer_4spk-v2> e repo <https://github.com/NVIDIA/NeMo>. Limitações críticas: **teto rígido de 4 falantes (`4spk`)** e exigência de **Linux/WSL2 + GPU NVIDIA CUDA** (sem suporte nativo Windows).
- **Redundâncias:** Redundante e mais restritivo frente ao `pyannote` 4.0 em dados reais com número variável de interlocutores.
- **Viabilidade no `datalab`:** Inviável localmente no Windows 8 GB e container `nemo_toolkit` muito mais pesado até no Modal.
- **Veredito & recomendação prática:** **`Redundante`**. Desconsiderar; usar `pyannote` / `whisperx` no Modal GPU.

#### 4.10 ECAPA-TDNN (`ECAPA-TDNN`)
- **O que é & status 2026 / licença:** **Arquitetura acadêmica de embeddings de locutor (não é pacote standalone)** (Desplanques et al., Interspeech 2020: 1D-Res2Net + SE + Attentive Statistics Pooling, embeddings 192d), consumida via **SpeechBrain** ou **WeSpeaker**. Implementações sob **Apache-2.0**.
- **Evidências:** Paper <https://arxiv.org/abs/2005.07143>, checkpoint <https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb>, docs <https://speechbrain.github.io/> e WeSpeaker <https://github.com/wenet-e2e/wespeaker>. Segue padrão industrial de biometria vocal (EER ~0,4–0,8% no VoxCeleb).
- **Redundâncias:** Supera diretamente os legados `x-vectors` e `d-vectors`.
- **Viabilidade no `datalab`:** Fora do escopo atual e puxa `torch`; viável no **Modal GPU (`nuvem/`)** caso surja experimento de clusterização/identificação de vozes exportando vetores para DuckDB.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Usar via SpeechBrain/WeSpeaker no Modal GPU apenas em estudo dedicado de biometria vocal.

#### 4.11 x-vectors (`x-vectors`)
- **O que é & status 2026 / licença:** **Arquitetura acadêmica legada de embeddings de locutor (não é pacote standalone)** (Snyder et al., ICASSP 2018 / Kaldi: TDNN + Statistics Pooling). Implementações em **Apache-2.0**.
- **Evidências:** Paper <https://www.danielpovey.com/files/2018_icassp_xvectors.pdf>, Kaldi <https://github.com/kaldi-asr/kaldi> e SpeechBrain <https://huggingface.co/speechbrain/spkrec-xvect-voxceleb>.
- **Redundâncias:** Diretamente evoluído e superado por `ECAPA-TDNN` na mesma API (SpeechBrain/WeSpeaker).
- **Viabilidade no `datalab`:** Nenhum motivo técnico para usar (Kaldi C++ é hostil no Windows 8 GB e `ECAPA-TDNN` entrega melhor EER).
- **Veredito & recomendação prática:** **`Redundante`**. Apenas referência histórica.

#### 4.12 d-vectors (`d-vectors;`)
- **O que é & status 2026 / licença:** **Técnica acadêmica pioneira de speaker embeddings (não é pacote standalone)** *(ponto-e-vírgula residual removido)* (Variani 2014 / GE2E Wan 2018: média temporal simples de frames DNN/LSTM; antiga lib Python `Resemblyzer` estagnada em **Apache-2.0**).
- **Evidências:** Paper 2014 <https://ieeexplore.ieee.org/document/6854363>, GE2E <https://arxiv.org/abs/1710.10467> e repo <https://github.com/resemble-ai/Resemblyzer>.
- **Redundâncias:** Superado duas gerações atrás (`d-vectors` → `x-vectors` → `ECAPA-TDNN`).
- **Viabilidade no `datalab`:** Obsoleto e fora de escopo.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 4.13 WavLM (`WavLM`)
- **O que é & status 2026 / licença:** Modelo fundacional *self-supervised* de fala da Microsoft Research (`Base+` 95M / `Large` 316M params via `transformers`) para extração de representações acústicas e fine-tuning downstream. Pesos originais **MIT** (derivados como DiariZen frequentemente **CC-BY-NC-4.0**).
- **Evidências:** Paper <https://arxiv.org/abs/2110.13900>, código <https://github.com/microsoft/unilm/tree/master/wavlm> e HF <https://huggingface.co/microsoft/wavlm-base-plus> / <https://huggingface.co/microsoft/wavlm-large>. Requer 4–12 GB VRAM e cabeças downstream treinadas.
- **Redundâncias:** Backbone de pesquisa um nível abaixo de pipelines prontos (`whisperx`/`pyannote`).
- **Viabilidade no `datalab`:** Inviável localmente em 8 GB RAM e fora do escopo produtivo de engenharia/análise de dados.
- **Veredito & recomendação prática:** **`Descartar`**. Reservar apenas para repositório dedicado de pesquisa em Speech ML.

#### 4.14 Charoite_audio (`Charoite_audio`)
- **O que é & status 2026 / licença:** Aplicativo local-first emergente (~16★) de atas de reunião e grafos Obsidian voltado a **macOS / Apple Silicon** (*"Nothing leaves your Mac"*), combinando `ScreenCaptureKit` + Whisper/Parakeet + `pyannote` + `Ollama` + `bge-m3`. Licença **Apache-2.0**.
- **Evidências:** Repo <https://github.com/charoiteai/Charoite_audio>. Documenta dependência de `ScreenCaptureKit` (macOS 15+) e **16–32 GB de RAM**.
- **Redundâncias:** App de usuário final que apenas empacota ferramentas já avaliadas aqui (`whisper`, `pyannote`, `bge-m3`).
- **Viabilidade no `datalab`:** Triplamente incompatível (macOS-only, 16–32 GB RAM, app pessoal fora de escopo).
- **Veredito & recomendação prática:** **`Descartar`**.

#### 4.15 FFmpeg (`FFmpeg`)
- **O que é & status 2026 / licença:** CLI e bibliotecas C padrão mundial de decodificação, conversão e filtragem de áudio/vídeo (linhas **7/8/9** em 2025–2026, multi-thread, D3D12/Vulkan), já embutindo filtro `arnndn` (`RNNoise`). Licença **LGPL v2.1+** (ou **GPL v2+** em builds completos).
- **Evidências:** Site <https://ffmpeg.org/>, builds Windows <https://www.gyan.dev/ffmpeg/builds/> e bindings Python <https://github.com/PyAV-Org/PyAV> (`av`) / <https://github.com/kkroening/ffmpeg-python>.
- **Redundâncias:** Insubstituível como base de mídia (pré-requisito de `whisper`/`whisperx`).
- **Viabilidade no `datalab`:** Baixo consumo de RAM como binário nativo fora do `.venv` (`winget install "FFmpeg (Essentials Build)"` ou `.apt_install("ffmpeg")` no Modal).
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Instalar via `winget` (ou na `modal.Image`) apenas quando iniciar estudo com áudio/vídeo; se precisar de binding Python, preferir `PyAV` (`av`).

#### 4.16 DeepFilterNet (`DeepFilterNet`)
- **O que é & status 2026 / licença:** Supressor de ruído neural *full-band* 48 kHz de baixa latência (10–20 ms), com núcleo de inferência em **Rust** (`libDF`/`tract`) e treino em PyTorch (v0.5.6 DeepFilterNet3, estável). Dual-licensed **MIT OR Apache-2.0**.
- **Evidências:** Repo e releases <https://github.com/Rikorose/DeepFilterNet> / <https://github.com/Rikorose/DeepFilterNet/releases> e PyPI <https://pypi.org/project/deepfilternet/>. Issues 2025–2026 confirmam que `pip install deepfilternet` quebra no Windows/Python 3.13 (`torchaudio.backend` + compilação Rust), recomendando o binário standalone **`deep-filter.exe`**.
- **Redundâncias:** Supera amplamente `RNNoise` em qualidade perceptual (obs.: modelos ASR modernos já toleram ruído moderado; usar denoising só em ruído extremo).
- **Viabilidade no `datalab`:** Péssima via `pip`, ótima via executável Rust `deep-filter.exe` fora do `.venv`.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Nunca colocar no `pyproject.toml`; baixar `deep-filter.exe` apenas se precisar limpar gravações extremamente ruidosas.

#### 4.17 Demucs (`Demucs`)
- **O que é & status 2026 / licença:** Rede neural *Hybrid Transformer* (HTDemucs v4) da Meta para separação de fontes musicais (*stems*). **EVENTO CRÍTICO:** repositório oficial **`facebookresearch/demucs` arquivado em 01/01/2025**; fork `adefossez/demucs` apenas em manutenção. Código **MIT**, mas pesos sujeitos a restrições dos datasets musicais.
- **Evidências:** Repo arquivado <https://github.com/facebookresearch/demucs>, fork <https://github.com/adefossez/demucs> e PyPI <https://pypi.org/project/demucs/>. Exige 8–16 GB RAM e 4–8 GB VRAM.
- **Redundâncias:** Domínio musical distinto de fala/analytics (para ruído de fala, `DeepFilterNet3` é muito mais leve).
- **Viabilidade no `datalab`:** Fora de escopo, arquivado e pesado.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 4.18 RNNoise (`RNNoise`)
- **O que é & status 2026 / licença:** Biblioteca C ultraleve de supressão de ruído baseada em RNN da Xiph.Org (**v0.2** com SSE4.1/AVX2/RTCD). Licença **BSD-3-Clause**.
- **Evidências:** GitHub <https://github.com/xiph/rnnoise> e upstream <https://gitlab.xiph.org/xiph/rnnoise>. Sem pacote Python oficial Windows (exige compilação C), e já embutido no `FFmpeg` via filtro `arnndn`.
- **Redundâncias:** Superado por `DeepFilterNet3` (`deep-filter.exe`) e coberto pelo próprio `FFmpeg`.
- **Viabilidade no `datalab`:** Atrito de compilação no Windows e zero necessidade analítica.
- **Veredito & recomendação prática:** **`Redundante`**.

#### 4.19 Pipecat (`pipecat`)
- **O que é & status 2026 / licença:** Framework Python maduro da Daily (Py 3.11–3.14, 150+ provedores) para **agentes conversacionais de voz/vídeo em tempo real** (WebRTC/SIP, latência 500–800 ms) via pipelines assíncronos de *frames*. Licença **BSD-2-Clause**.
- **Evidências:** Repo <https://github.com/pipecat-ai/pipecat>, site <https://www.pipecat.ai/> e PyPI <https://pypi.org/project/pipecat-ai/>. Muito bem avaliado pela transparência em Python puro.
- **Redundâncias:** Orquestrador real-time que integra `Silero VAD`/`deepgram`/`DeepFilterNet`, distinto de pipelines analíticos batch.
- **Viabilidade no `datalab`:** Excelente projeto, mas fora do escopo do `datalab` (telefonia/WebRTC ≠ análise de dados).
- **Veredito & recomendação prática:** **`Descartar`** *(do `datalab`)*. Criar repositório separado (`uv init`) caso decida construir agentes de voz em tempo real.

#### 4.20 MoneyPrinterV2 (`moneyprinterV2`)
- **O que é & status 2026 / licença:** Bot CLI viral (~32k+★) para produção automatizada de YouTube Shorts "faceless", posts no X e *cold outreach* via Selenium/Firefox/MoviePy/TTS. **Licença GNU AGPL-3.0.**
- **Evidências:** Repo <https://github.com/FujiwaraChoki/MoneyPrinterV2>. Issues e fóruns documentam quebras recorrentes (`selenium-firefox` no Selenium 4, MoviePy v2, CSP do YouTube Studio) e risco severo de banimento/spam.
- **Redundâncias:** Nenhuma relação técnica legítima com engenharia de dados ou processamento de fala.
- **Viabilidade no `datalab`:** Zero valor, AGPL-3.0, dependências frágeis e alto custo de manutenção.
- **Veredito & recomendação prática:** **`Descartar`**.

---

### 4.5 Categoria 5 — APIs de LLMs, Gateways/Roteadores, Serving & CLIs / Interfaces

> **Cobertura:** **18 ferramentas únicas** (18 entradas brutas; correção de grafia: `antgropic claude api` → **Anthropic Claude API**).
> **Placar de vereditos:** `Já no projeto`: **0** · `Adotar agora`: **0** · `Opcional sob demanda`: **8** · `Redundante`: **2** · `Descartar`: **8**.

**Síntese das redundâncias internas:** Como `datalab` hoje opera 100% em ADC sem dependências LLM no `.venv`, a melhor arquitetura sob demanda evita qualquer proxy local arriscado ou GUI pesada: (1) **`Google GenAI SDK` (`google-genai`)** + **`Google AI API`** como caminho primário (reaproveita `google-auth` e `pydantic` já instalados, alternando entre AI Studio Free Tier e Vertex AI via ADC; e `anthropic[vertex]` libera Claude via o mesmo ADC); (2) **`OpenRouter`** como gateway SaaS único (0 MB local, ZDR, BYOK gratuito até US$ 25k/mês), tornando contas separadas em `GLM Z.ai` e `Moonshot Kimi` redundantes; (3) **`LLM CLI`** (`uv tool install llm`, 0 MB idle, logs SQLite legíveis no DuckDB) no lugar de `Open WebUI` (sem Py 3.13 nativo, 1,5–3+ GB RAM) e `AnythingLLM` (Electron 500 MB–1 GB+ idle). **`LiteLLM`** é descartado após **dois comprometimentos críticos de supply-chain em 2026** (mar e out/2026) visando credenciais cloud, e **`9Router`** por alto risco de violação de ToS/banimento de contas OAuth.

| Ferramenta *(entrada bruta)* | Subcategoria | Status 2026 | Licença | Impacto 8 GB RAM | Veredito |
|---|---|---|---|---|---|
| **OpenAI API** (`openai chatgpt api`) | 5A — API Direta | Ativa (Responses API + Chat Completions) | SaaS Comercial (SDK Apache-2.0) | Mínimo (HTTP/SDK leve; compute remoto) | **Opcional sob demanda** |
| **Anthropic Claude API** (`antgropic claude api`) | 5A — API Direta | Ativa (Haiku/Sonnet/Opus + `anthropic[vertex]`) | SaaS Comercial (SDK MIT) | Mínimo (HTTP/SDK leve; compute remoto) | **Opcional sob demanda** |
| **Google AI API** (`google ai api`) | 5A — API Direta | Ativa (AI Studio Free Tier + Vertex AI GCP) | SaaS GCP / Google | Zero local (serviço gerenciado em nuvem) | **Opcional sob demanda** |
| **Google GenAI SDK** (`google-genai`) | 5A — SDK Unificado | Ativo (substituiu `google-generativeai` EOL) | Apache-2.0 | Mínimo (reaproveita `google-auth` + `pydantic`) | **Opcional sob demanda** |
| **DeepSeek API** (`deepseek api`) | 5A — API Direta | Ativa (OpenAI-compatível; Peak/Off-Peak 2×) | SaaS Comercial (pesos MIT) | Mínimo (via `openai` SDK ou `httpx`) | **Opcional sob demanda** |
| **Z.ai GLM API** (`glm z.ai api`) | 5A — API Direta | Ativa (GLM-5.x; Singapura; OpenAI-compatível) | SaaS Comercial | Mínimo (HTTP remoto) | **Redundante** |
| **Moonshot AI Kimi API** (`moonshot ai kimi api`) | 5A — API Direta | Ativa (Kimi K2.6/K2.7/K3; 256K–1M contexto) | SaaS Comercial | Mínimo (HTTP remoto) | **Redundante** |
| **LiteLLM** (`LiteLLM`) | 5B — Gateway / Proxy | Ativo, mas **2 breaches supply-chain em 2026** | MIT core / Enterprise pago | Alto bloat (~700 MB deps/proxy + daemon) | **Descartar** |
| **OpenRouter** (`openrouter`) | 5B — Gateway SaaS | Ativo (padrão de mercado; ZDR + BYOK) | SaaS Proprietário | Zero local (via `openai` SDK ou `httpx`) | **Opcional sob demanda** |
| **9Router** (`9router`) | 5B — Proxy Local IDE | Viral (~32,8k★), **alto risco ToS/ban OAuth** | MIT | Moderado (daemon Node.js `localhost`) | **Descartar** |
| **LLM-Bridge** (`LLM-Bridge`) | 5B — Ponte / Tradutor | Ambíguo / nicho (~325★ TS; Py de nicho) | MIT | Baixo (fora da stack ou multi-SDK) | **Descartar** |
| **casual-llm** (`casual-llm`) | 5B — Abstração Python | Nicho (helper interno de `casual-mcp`) | MIT | Baixo (Python leve) | **Descartar** |
| **OpenLLM** (`OpenLLM`) | 5C — Serving MLOps | Ativo (~12,6k★; BentoML + vLLM) | Apache-2.0 | Inviável local (exige GPU/Docker) | **Descartar** |
| **nanochat** (`nanochat`) | 5C — Treino Educacional | Muito ativo (~60k★; Karpathy, Python+Rust) | MIT | Inviável local (feito para GPU nuvem) | **Opcional sob demanda** |
| **Heretic** (`heretic (p-e-w)`) | 5C — Abliteration Pesos | Muito ativo (~34k–42k★; Optuna + 4-bit LoRA) | **AGPL-3.0** | Inviável local (PyTorch + ≥12 GB VRAM) | **Descartar** |
| **LLM CLI** (`LLM CLI`) | 5D — CLI + SQLite Log | Ativo (~12,8k★; Simon Willison + plugins) | Apache-2.0 | Mínimo (`uv tool`, 0 MB idle, sem daemon) | **Opcional sob demanda** |
| **Open WebUI** (`Open WebUI`) | 5D — GUI Self-Hosted | Popular (~154k★; sem Py 3.13 nativo) | **Open WebUI License** (*source-available*) | Pesado (1,5–3+ GB RAM c/ Docker/WSL2) | **Descartar** |
| **AnythingLLM** (`AnythingLLM`) | 5D — App Desktop RAG | Popular (~65k★; Electron + LanceDB) | MIT | Pesado (500 MB–1 GB+ idle; ≥5 GB disco) | **Descartar** |

#### 5.1 OpenAI API (`openai chatgpt api`)
- **O que é & status 2026 / licença:** API comercial da OpenAI (`Responses API` com *cache hits* 40–80% e *Background Mode* 30–40% mais barato + `Chat Completions` como padrão de interoperabilidade). SDK Python `openai` sob **Apache-2.0** (Py 3.13).
- **Evidências:** Docs <https://platform.openai.com/docs/overview>, preços <https://openai.com/api/pricing/> e SDK <https://github.com/openai/openai-python>. Discussões alertam que `previous_response_id` ainda fatura tokens históricos como entrada.
- **Redundâncias:** Modelos acessíveis via `OpenRouter`, mas o pacote Python `openai` também funciona como cliente universal (`base_url`) para OpenRouter, DeepSeek, GLM e Kimi.
- **Viabilidade no `datalab`:** Impacto mínimo em 8 GB RAM (cliente `httpx`/`pydantic`); exige chave externa `OPENAI_API_KEY`.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Preferir via `OpenRouter` em uso eventual e adotar API direta (`uv run --with openai`) apenas para recursos exclusivos da `Responses API`.

#### 5.2 Anthropic Claude API (`antgropic claude api`)
- **O que é & status 2026 / licença:** API da família Claude (Haiku, Sonnet, Opus) com **Prompt Caching** (leitura a 0,1×) empilhável com **Batch API** (50% off) *(typo original `antgropic` corrigido)*. SDK Python `anthropic` sob **MIT**, incluindo extra **`anthropic[vertex]`**.
- **Evidências:** Docs <https://docs.anthropic.com/> / <https://platform.claude.com/> e SDK <https://github.com/anthropics/anthropic-sdk-python>.
- **Redundâncias:** Acessível via API direta, `OpenRouter` ou **Vertex AI Model Garden** no próprio Google Cloud.
- **Viabilidade no `datalab`:** Excelente — **`anthropic[vertex]`** autentica usando o mesmo **ADC do GCP** sem gerar chave externa nem fatura separada.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Priorizar `anthropic[vertex]` (ADC) ou `OpenRouter` quando precisar de Claude em notebooks ou lotes analíticos.

#### 5.3 Google AI API (`google ai api`)
- **O que é & status 2026 / licença:** Serviço gerenciado Gemini em duas superfícies: **Gemini Developer API (Google AI Studio)** (chave `GEMINI_API_KEY`, com **Free Tier** para protótipos públicos) e **Vertex AI Gemini API (GCP)** (autenticação **IAM/ADC**, garantia de não-treino e integração nativa ao BigQuery/GCS).
- **Evidências:** Docs AI Studio <https://ai.google.dev/gemini-api/docs> e Vertex AI <https://cloud.google.com/vertex-ai/generative-ai/docs>.
- **Redundâncias:** Camada de serviço consumida pelo **`Google GenAI SDK`** (`google-genai`) e pelo `LLM CLI`.
- **Viabilidade no `datalab`:** Encaixe arquitetural máximo — zero RAM local, ADC nativo no Vertex AI e Free Tier no AI Studio para estudos sobre dados públicos do `basedosdados`.
- **Veredito & recomendação prática:** **`Opcional sob demanda`** *(provedor #1 recomendado)*. Usar AI Studio Free Tier apenas em dados públicos e Vertex AI + ADC sempre que exigir privacidade ou zero chaves externas.

#### 5.4 Google GenAI SDK (`Google GenAI SDK`)
- **O que é & status 2026 / licença:** SDK oficial unificado do Google (**`google-genai`**, `from google import genai`, Python 3.13) que substituiu definitivamente `google-generativeai` (**EOL em 30/11/2025**) e os submódulos generativos legados de `google-cloud-aiplatform`. Alterna em 1 linha entre AI Studio e Vertex AI. Licença **Apache-2.0**.
- **Evidências:** Repo <https://github.com/googleapis/python-genai>, PyPI <https://pypi.org/project/google-genai/>, guia de migração <https://ai.google.dev/gemini-api/docs/migrate> e repo depreciado <https://github.com/google-gemini/deprecated-generative-ai-python>.
- **Redundâncias:** Elimina SDKs legados do Google e wrappers genéricos (`LiteLLM`, `LLM-Bridge`, `casual-llm`).
- **Viabilidade no `datalab`:** Sinergia máxima — suas dependências (`google-auth`, `pydantic`, `requests`, `anyio`) já estão no `.venv` (evitar o extra `local-tokenizer-transformers`, que puxa `torch`).
- **Veredito & recomendação prática:** **`Opcional sob demanda`** *(SDK #1 recomendado)*. Ativar via `[dependency-groups] ai = ["google-genai"]` ou `uv run --with google-genai` quando iniciar estudos com LLMs.

#### 5.5 DeepSeek API (`deepseek api`)
- **O que é & status 2026 / licença:** API OpenAI-compatível (`api.deepseek.com`, pesos base **MIT**, serviço comercial) com *context caching* automático e tarifação **Peak / Off-Peak (2×)** (janelas noturnas/comerciais do Brasil coincidem largamente com Off-Peak), além de API barata de OCR.
- **Evidências:** Docs <https://api-docs.deepseek.com/>. Discussões (`r/LocalLLaMA`, `r/DeepSeek`) destacam custo-benefício excelente, mas alertam para a política de privacidade da API direta na China (recomendando provedores com ZDR no OpenRouter para dados sensíveis).
- **Redundâncias:** Para uso casual ou dados privados, `OpenRouter` (com ZDR) cobre DeepSeek sem conta extra; API direta só vence em lotes massivos de dados públicos.
- **Viabilidade no `datalab`:** Zero impacto em 8 GB RAM; restrita a **dados estritamente públicos** (`basedosdados`).
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Consumir via `OpenRouter` (ZDR) por padrão e usar API direta apenas em grandes lotes públicos Off-Peak.

#### 5.6 Z.ai GLM API (`glm z.ai api`)
- **O que é & status 2026 / licença:** Plataforma internacional da Zhipu AI (`api.z.ai`, família GLM-5.x, OpenAI-compatível, tráfego em Singapura com compromisso de não-treino e *GLM Coding Plans* mensais). SaaS comercial.
- **Evidências:** Portal <https://z.ai/>, docs <https://docs.z.ai/> e marketplace <https://openrouter.ai/>.
- **Redundâncias:** Todos os modelos GLM relevantes estão disponíveis no `OpenRouter` sob uma única chave e saldo.
- **Viabilidade no `datalab`:** Dispersão desnecessária de contas/chaves externas.
- **Veredito & recomendação prática:** **`Redundante`**. Acessar modelos GLM via `OpenRouter` se precisar compará-los.

#### 5.7 Moonshot AI Kimi API (`moonshot ai kimi api`)
- **O que é & status 2026 / licença:** Plataforma internacional da Moonshot AI (`platform.moonshot.ai`, família Kimi K2.6/K2.7/K3 com 256K–1M tokens e endpoints OpenAI + Anthropic). SaaS comercial.
- **Evidências:** Docs <https://platform.moonshot.ai/> e disponibilidade em <https://openrouter.ai/>.
- **Redundâncias:** Duplamente redundante — acessível via `OpenRouter` e superposto em janelas longas (1M tokens) pelo próprio Gemini (`Google AI API`).
- **Viabilidade no `datalab`:** Zero ganho líquido que justifique outra conta/chave pré-paga.
- **Veredito & recomendação prática:** **`Redundante`**. Consumir via `OpenRouter` caso queira fazer benchmarks.

#### 5.8 LiteLLM (`LiteLLM`)
- **O que é & status 2026 / licença:** SDK Python + servidor proxy (`BerriAI/litellm`, ~60k+★, MIT no core / recursos admin em `litellm/enterprise/` pagos). **⚠️ ALERTA CRÍTICO DE SEGURANÇA (2026):** sofreu **dois ataques graves de supply-chain no mesmo ano** — **24/03/2026** (`1.82.7`/`1.82.8`, TeamPCP via Trivy não-pinado, injetando `litellm_init.pth` ladrão de credenciais cloud/SSH) e **21/10/2026** (`v1.107.0` PyPI + Docker `latest`, tokens OAuth roubados → fork `Berri-AI/litellm`, payload `cook.pth` infostealer/RAT).
- **Evidências:** Repo <https://github.com/BerriAI/litellm>, docs <https://docs.litellm.ai/> e cobertura de incidentes em <https://securitylabs.datadoghq.com/>, <https://thehackernews.com/> e <https://www.litellm.ai/>. Comunidade também critica o bloat (~700 MB com proxy) e paywall Enterprise.
- **Redundâncias:** `OpenRouter` + `google-genai` entregam roteamento multi-modelo sem proxy local nem risco à cadeia de suprimentos.
- **Viabilidade no `datalab`:** Péssima — bloat severo em 8 GB RAM e ameaça direta às credenciais GCP ADC locais.
- **Veredito & recomendação prática:** **`Descartar`**. Não instalar no `datalab`.

#### 5.9 OpenRouter (`openrouter`)
- **O que é & status 2026 / licença:** Gateway SaaS unificado e marketplace OpenAI-compatível (OpenAI, Anthropic, Gemini, DeepSeek, GLM, Kimi, Qwen, Llama). Sem markup por token (taxa de 5,5% na recarga), **BYOK gratuito até US$ 25.000/mês**, modelos `:free` e filtro rígido **Zero Data Retention (`provider.zdr: true`)**. Serviço proprietário gerenciado.
- **Evidências:** Docs <https://openrouter.ai/docs> e privacidade <https://openrouter.ai/settings/privacy>. Consenso em `r/LocalLLaMA`/HN como gateway mais simples e seguro (dica: bloquear fallback para créditos pagos ao usar BYOK).
- **Redundâncias:** Elimina contas diretas em `GLM Z.ai`/`Moonshot Kimi` e substitui `LiteLLM`, `LLM-Bridge` e `casual-llm`.
- **Viabilidade no `datalab`:** Excelente — **0 MB de RAM**, 0 daemons, funciona com `httpx`, `openai` SDK ou `llm-openrouter`, com 1 chave no Secret Manager.
- **Veredito & recomendação prática:** **`Opcional sob demanda`** *(gateway multi-modelo #1 recomendado)*. Habilitar **ZDR** na conta para qualquer uso não-público.

#### 5.10 9Router (`9router`)
- **O que é & status 2026 / licença:** Roteador/proxy local em **Node.js** (`decolua/9router`, ~32,8k★, `localhost:20128/v1`) para assistentes de código em IDEs, com fallback em 3 camadas (incluindo assinaturas OAuth consumer) e compressor RTK (20–40% menos tokens). Licença **MIT**.
- **Evidências:** Repo <https://github.com/decolua/9router> e npm <https://www.npmjs.com/package/9router>. Controvérsia severa em 2026 (`r/opencodeCLI`, HN): provedores como a Anthropic proíbem proxificar tokens OAuth de planos pessoais, levando a **alto risco de suspensão/banimento permanente da conta**.
- **Redundâncias:** Focado em quotas de IDEs de código (fora do escopo analítico); para chaves de API regulares, `OpenRouter` é mais seguro e sem daemon local.
- **Viabilidade no `datalab`:** Indesejável — daemon Node.js em laptop 8 GB RAM + risco inaceitável de ToS.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 5.11 LLM-Bridge (`LLM-Bridge`)
- **O que é & status 2026 / licença:** Nome ambíguo sem padrão dominante — candidatos verificados: `supermemoryai/llm-bridge` (~325★, **TypeScript**, MIT), `windsnow1025/LLM-Bridge` (nicho Python multi-SDK, MIT) e correlatos (`bartolli/mcp-llm-bridge`, `damianofalcioni/browser-llm-bridge`).
- **Evidências:** <https://github.com/supermemoryai/llm-bridge>, <https://pypi.org/project/LLM-Bridge/>, <https://github.com/bartolli/mcp-llm-bridge> e <https://github.com/damianofalcioni/browser-llm-bridge>.
- **Redundâncias:** Incompatível de linguagem (TS) ou wrapper de nicho com *bus factor* = 1 superado por `google-genai`/`OpenRouter`.
- **Viabilidade no `datalab`:** Baixa — sem ganho frente aos SDKs oficiais.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 5.12 casual-llm (`casual-llm`)
- **O que é & status 2026 / licença:** Biblioteca Python minimalista de abstração de provedores (`CasualGenius/casual-llm`, **MIT**), criada principalmente como dependência interna de `casual-mcp` e `casual-memory`.
- **Evidências:** Repo <https://github.com/CasualGenius/casual-llm> e dependentes <https://pypi.org/project/casual-mcp/> / <https://pypi.org/project/casual-memory/>.
- **Redundâncias:** Totalmente coberto pelos SDKs oficiais (`google-genai`/`openai`), `OpenRouter` ou `Pydantic AI`.
- **Viabilidade no `datalab`:** Risco de atraso/abandono sem diferencial prático.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 5.13 OpenLLM (`OpenLLM`)
- **O que é & status 2026 / licença:** Plataforma MLOps da BentoML (~12,6k★) para empacotar LLMs open-weights em *Bentos* e servir via `vLLM` em clusters GPU / BentoCloud. Licença **Apache-2.0**.
- **Evidências:** Repo <https://github.com/bentoml/OpenLLM> e site <https://www.bentoml.com/>. Consenso 2025–2026 indica uso quase exclusivo para times padronizados em BentoML/Kubernetes.
- **Redundâncias:** Superado no `datalab` por `OpenRouter` (consumo API) e **Modal GPU (`nuvem/`)** (onde `vLLM` sobe direto sem Bentos/Docker).
- **Viabilidade no `datalab`:** Inviável localmente em Windows 8 GB sem GPU e excessivo para lab individual.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 5.14 nanochat (`nanochat`)
- **O que é & status 2026 / licença:** Repositório educacional full-stack criado por **Andrej Karpathy** (out/2025, ~60k★, ~8k linhas Python + tokenizador BPE em Rust + web UI) que implementa todo o treino de um LLM do zero (BPE, pré-treino `FineWeb-edu`, SFT, evals, chat — *speedrun* 8×H100 por ~$48–100 on-demand / ~$15 spot). Licença **MIT**.
- **Evidências:** Repo <https://github.com/karpathy/nanochat>. Amplamente elogiado pela clareza didática sem complexidade de Megatron/DeepSpeed.
- **Redundâncias:** Categoria própria (estudo educacional de pré/pós-treino), não compete com APIs/gateways.
- **Viabilidade no `datalab`:** Impossível treinar nos 8 GB RAM locais, mas ótimo material de estudo eventual via GPU alugada ou **Modal (`nuvem/`)**.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Manter fora do `.venv`; explorar apenas remotamente em GPU cloud quando quiser estudar arquitetura interna de LLMs.

#### 5.15 Heretic (`heretic (p-e-w)`)
- **O que é & status 2026 / licença:** CLI open-source (~34k–42k★, PyPI `heretic-llm`) de *training-free abliteration* (ablação direcional do vetor de recusa + otimização Optuna por divergência KL, com modo 4-bit LoRA via `bitsandbytes`). **Licença GNU AGPL-3.0.**
- **Evidências:** Repo <https://github.com/p-e-w/heretic> e site <https://heretic-project.org/>. Fóruns (`r/LocalLLaMA`, HN) destacam a automação da técnica, mas apontam possível degradação de raciocínio e exigência de **≥12 GB VRAM** + PyTorch.
- **Redundâncias:** Nicho de modificação de pesos locais / *red-teaming*, sem interseção com dados públicos.
- **Viabilidade no `datalab`:** Inviável localmente em 8 GB RAM, licença AGPL-3.0 e totalmente fora de escopo.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 5.16 LLM CLI (`LLM CLI`)
- **O que é & status 2026 / licença:** CLI e biblioteca Python madura de **Simon Willison** (~12,8k★) com ecossistema de plugins (`llm-gemini`, `llm-openrouter`, `llm-anthropic`, `llm-vertex`), templates, schemas estruturados e **logging automático de todos os prompts/respostas em SQLite local**. Licença **Apache-2.0**.
- **Evidências:** Docs <https://llm.datasette.io/>, repo <https://github.com/simonw/llm> e plugins <https://github.com/simonw/llm-gemini>, <https://github.com/simonw/llm-openrouter>, <https://github.com/simonw/llm-anthropic>. Instalação recomendada pelo próprio autor: `uv tool install llm`.
- **Redundâncias:** Substitui GUIs pesadas (`Open WebUI`, `AnythingLLM`) no uso técnico e complementa `Google GenAI SDK`/`OpenRouter`.
- **Viabilidade no `datalab`:** Excelente — **0 bytes no `.venv`**, **0 MB em idle** (sem daemon), pipes no PowerShell (ex.: revisar `sql/*.sql`) e histórico SQLite consultável diretamente por DuckDB/Polars.
- **Veredito & recomendação prática:** **`Opcional sob demanda`** *(melhor CLI do cluster)*. Quando quiser acesso rápido no terminal: `uv tool install llm && llm install llm-gemini` (ou `llm-openrouter`).

#### 5.17 Open WebUI (`Open WebUI`)
- **O que é & status 2026 / licença:** Interface web self-hosted mais popular (~154k★) para APIs/Ollama com RAG e RBAC. **Mudança de licença (abr/2025):** migrou de MIT/BSD para a licença customizada *source-available* **"Open WebUI License"** (restrições de marca/white-label acima de 50 usuários).
- **Evidências:** Repo <https://github.com/open-webui/open-webui> e docs <https://docs.openwebui.com/>. Documentação oficial confirma **ausência de suporte nativo a Python 3.13** (exige Py 3.11/3.12 ou Docker) e consumo de **1,5–3+ GB RAM** no Windows via Docker Desktop/WSL2 (+ vazamentos de memória em abas).
- **Redundâncias:** Superado em leveza por `LLM CLI` e pelas interfaces web gerenciadas dos provedores.
- **Viabilidade no `datalab`:** Inviável/contraproducente em laptop Windows 8 GB RAM + incompatível com Py 3.13.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 5.18 AnythingLLM (`AnythingLLM`)
- **O que é & status 2026 / licença:** Aplicativo desktop/Docker all-in-one (~65k★, Mintplex Labs) de chat e RAG local sobre PDFs com **LanceDB** e `llama.cpp` opcional, com instalador `.exe` **Electron** no Windows. Licença **MIT**.
- **Evidências:** Repo <https://github.com/Mintplex-Labs/anything-llm> e site <https://anythingllm.com/>. Embora mais limpo que o Open WebUI no Windows (sem Docker e MIT), exige **≥5 GB de disco** e consome **500 MB–1 GB+ em idle** (Electron+Node+LanceDB), travando laptops de 8 GB se ativar modelos locais.
- **Redundâncias:** GUI isolada que não conversa com o fluxo Python/BigQuery/DuckDB/marimo.
- **Viabilidade no `datalab`:** Pesado para 8 GB RAM / SSD 256 GB e fora do fluxo de estudos do repositório.
- **Veredito & recomendação prática:** **`Descartar`** *(no `datalab`)*.

---

### 4.6 Categoria 6 — Frameworks de Agentes, RAG, Workflows Low-Code & Agentes de Código / Nicho

> **Cobertura:** **22 ferramentas únicas** (**23 entradas brutas**; 1 duplicata consolidada: `impecable` + `impeccable` → **Impeccable**; grafia normalizada: `LLamaIndex` → **LlamaIndex**).
> **Placar de vereditos:** `Já no projeto`: **0** · `Adotar agora`: **0** · `Opcional sob demanda`: **8** · `Redundante`: **2** · `Descartar`: **12**.

**Síntese das redundâncias internas:** Quando o `datalab` abrir trilhas de agentes Python sobre DuckDB/BigQuery, **`Pydantic AI`** (`pydantic-ai-slim`, sinergia direta com `pydantic>=2.10` já no projeto) e **`Instructor`** (extração estruturada minimalista) cobrem o núcleo com leveza, tornando **`OpenAI Agents SDK`**, **`Microsoft Agent Framework`** (além do **ataque supply-chain no PyPI em 17/11/2026**) e **`CrewAI`** (caixa-preta/telemetria) redundantes/descartáveis. **`LangGraph`**, **`smolagents`** (obrigatório em sandbox remoto Modal por causa do CVE-2025-9959) e **`LlamaIndex`** (`llama-index-core`) ficam restritos a estudos específicos. Nas plataformas low-code, **`Flowise`** atingiu **EOL em 31/08/2026**, **`Dify`** exige 10–15 containers Docker (4–8 GB RAM), **`Botpress`** (~US$ 150+/mês) e **`Make.com`** (créditos em loops) não servem a pipelines de dados. **`Jupyter AI`** conflita com o `marimo` (que já tem IA + `marimo pair`). Nos emergentes, **`OpenClaw`** (CVE-2026-25253 + ClawHavoc), **`NemoClaw`** (mín. 8 GB RAM só para sandbox), **`Hermes Agent`**, **`OpenViking`** (AGPL-3.0 + WSL2/Docker), **`MiroFish`** (AGPL-3.0, 16–32 GB offline) e **`Impeccable`** (frontend web) ficam de fora, enquanto **`Aider`** (`uv tool`), **`agency-agents`** (garimpo seletivo) e **`Ponytail`** (filosofia YAGNI em modo `lite`) têm zero custo no `.venv`.

| Ferramenta *(entrada bruta)* | Subcategoria | Status 2026 | Licença | Impacto 8 GB RAM | Veredito |
|---|---|---|---|---|---|
| **Pydantic AI** | 6A — Agentes Python | Muito ativo (v2.0 jun/2026, ~21k+★) | MIT | Baixo (`pydantic-ai-slim`, APIs remotas) | **Opcional sob demanda** |
| **Instructor** | 6A — Saídas Estruturadas | Ativo (`567-labs/instructor`, 15+ provedores) | MIT | Muito baixo (wrapper fino) | **Opcional sob demanda** |
| **LangGraph** | 6A — Orquestração em Grafo | Muito ativo (v1.0+, checkpoints/HITL) | MIT core / **ELv2** Server | Baixo–Médio (RAM cresce sem poda) | **Opcional sob demanda** |
| **OpenAI Agents SDK** | 6A — Agentes Python/TS | Muito ativo (sucessor do Swarm; MCP nativo) | MIT | Baixo (APIs remotas) | **Redundante** |
| **smolagents** | 6A — Micro-framework `CodeAgent` | Ativo (HF, ~1k LOC; alertas sandbox) | Apache-2.0 | Baixo (usar sandbox remoto Modal) | **Opcional sob demanda** |
| **CrewAI** | 6A — Multi-Agentes por Papéis | Ativo, porém criticado (caixa-preta/telemetria) | MIT (+ Enterprise) | Médio (SQLite/Chroma em memória) | **Descartar** |
| **LlamaIndex** (`LLamaIndex`) | 6A — RAG & `Workflows` | Muito ativo (modular `core` + `@step`) | MIT (core) | Baixo (`core`) a Alto (metapacote) | **Opcional sob demanda** |
| **Microsoft Agent Framework** | 6A — Enterprise (AutoGen+SK) | Ativo v1.0, **ataque PyPI 17/11/2026** | MIT | Baixo–Médio (perfil corporativo Azure/.NET) | **Redundante** |
| **Dify** | 6B — Low-Code LLM/RAG | Muito ativo (10–15 containers Docker) | **Dify OSS** (Apache-2.0 mod.) | Crítico (4–8 GB RAM só para Docker) | **Descartar** |
| **Flowise** | 6B — Builder Visual LLM | **EOL 31/08/2026** (Workday; arquivado 10/08/2026) | Apache-2.0 | Médio–Alto (Node + Docker; sem patches) | **Descartar** |
| **Botpress** | 6B — Chatbots Omnichannel | Ativo como **SaaS cloud-only** (~25 conv. free) | Proprietário SaaS (SDK MIT) | Zero local (custo ~US$ 150–189+/mês) | **Descartar** |
| **Make.com** (`make.com`) | 6B — iPaaS Visual SaaS | Ativo comercial (créditos; 1k grátis/mês) | SaaS Proprietário | Zero local (punitivo em loops de dados) | **Descartar** |
| **Aider** (`aider-chat`) | 6C — Agente Código CLI | Ativo (Git-first, Py 3.13 corrigido) | Apache-2.0 | Muito baixo (CLI isolado via `uv tool`/`uvx`) | **Opcional sob demanda** |
| **Jupyter AI** | 6C — Extensão JupyterLab | Ativo v3 (ACP/MCP; exige JupyterLab) | BSD-3-Clause | Médio–Alto (reintroduz stack Jupyter) | **Descartar** |
| **OpenClaw** (`openclaw`) | 6D — Assistente Autônomo | Viral (~395k★), **CVE-2026-25253 + ClawHavoc** | MIT | Médio (daemon) + risco severo Windows | **Descartar** |
| **NemoClaw** (`nemoclaw`) | 6D — Sandbox NVIDIA | Ativo (OpenShell + K3s + NIM) | Apache-2.0 core | Crítico (mín. **8 GB RAM** só p/ sandbox) | **Descartar** |
| **Hermes Agent** (`hermes agent`) | 6D — Agente Persistente | Viral (Nous, fev/2026; memória/gateway/RL) | MIT | Médio–Alto (picos >2 GB OCR/browser) | **Descartar** |
| **OpenViking** (`open viking`) | 6D — Context DB (`viking://`) | Ativo (~30k+★, ByteDance, Rust/RocksDB) | **AGPL-3.0** | Médio–Alto (WSL2/Docker recomendados) | **Descartar** |
| **agency-agents** | 6D — Personas Markdown | Viral (~150k–170k★; app Tauri opcional) | MIT | Zero (arquivos `.md` fora do `.venv`) | **Opcional sob demanda** |
| **MiroFish** | 6D — Simulação Enxame LLM | Viral (~77k★; OASIS + GraphRAG + Zep) | **AGPL-3.0** | Alto offline (16–32 GB RAM + 10–24 GB VRAM) | **Descartar** |
| **Impeccable** (`impecable` + `impeccable`) | 6D — Skill Design Frontend | Viral (~110k+★; `npx impeccable detect`) | Apache-2.0 | Zero (skill) / Médio (Puppeteer) | **Descartar** |
| **Ponytail** (`ponytail`) | 6D — Regras YAGNI / Anti-bloat | Viral (~196k★ c/ controvérsia; modo `lite`) | MIT | Zero (regras Markdown fora do `.venv`) | **Opcional sob demanda** |

#### 6.1 Pydantic AI (`Pydantic AI`)
- **O que é & status 2026 / licença:** Framework Python-first de agentes tipados da equipe Pydantic (`output_type`, DI `RunContext`, multi-provedor, `pydantic-graph`, OpenTelemetry/Logfire). Atingiu **v1.0 (set/2025)** e **v2.0 (jun/2026)** (~21k+★). Licença **MIT**.
- **Evidências:** Repo <https://github.com/pydantic/pydantic-ai>, docs <https://ai.pydantic.dev/> e pacote enxuto <https://pypi.org/project/pydantic-ai-slim/>. Elogiado no Reddit/HN como alternativa limpa à fadiga de abstração do LangChain.
- **Redundâncias:** Torna `OpenAI Agents SDK`, `Microsoft Agent Framework` e `CrewAI` redundantes; cobre também a validação estruturada de `Instructor`.
- **Viabilidade no `datalab`:** Excelente sob demanda — compartilha `pydantic>=2.10` já no projeto e roda leve em 8 GB RAM via `pydantic-ai-slim` (removido anteriormente apenas por ainda não haver notebooks com LLM).
- **Veredito & recomendação prática:** **`Opcional sob demanda`** *(candidato #1 de agentes)*. Ativar com `uv run --with "pydantic-ai-slim[google]"` ou grupo `[dependency-groups] ai` quando iniciar agentes SQL/analíticos.

#### 6.2 Instructor (`Instructor`)
- **O que é & status 2026 / licença:** Biblioteca minimalista (`567-labs/instructor`, ex-`jxnl/instructor`) para extrair saídas estruturadas Pydantic de 15+ provedores LLM com retentativas automáticas realimentando erros de `@field_validator`. Licença **MIT**.
- **Evidências:** Repo <https://github.com/567-labs/instructor>, docs <https://python.useinstructor.com/> e PyPI <https://pypi.org/project/instructor/>. Comunidade valoriza a portabilidade multi-provedor e validação de regras de negócio além de sintaxe JSON.
- **Redundâncias:** Parcialmente sobreposto ao `Pydantic AI`, porém ainda mais fino para pipelines determinísticos de extração sem loop de agente.
- **Viabilidade no `datalab`:** Muito alta sob demanda (textos/diários oficiais → Pydantic → Polars/DuckDB/Parquet, pegada mínima em 8 GB RAM).
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Usar via `uv run --with instructor` para lotes puros de extração estruturada (ou dispensar caso já use `pydantic-ai-slim`).

#### 6.3 LangGraph (`LangGraph`)
- **O que é & status 2026 / licença:** Framework de orquestração stateful em grafos cíclicos com *checkpointers* duráveis, *time-travel* e *Human-in-the-Loop* (era v1.0+, sucessor do LCEL). **Licença dupla:** biblioteca core **MIT**; **LangGraph API / Agent Server** sob **Elastic License 2.0 (ELv2)**.
- **Evidências:** Repo <https://github.com/langchain-ai/langgraph> e docs <https://docs.langchain.com/oss/python/langgraph>. HN/Reddit elogiam o controle de estado em produção, mas criticam *boilerplate*, restrição ELv2 do servidor e crescimento de RAM em checkpoints sem poda do histórico.
- **Redundâncias:** Concorre com `Pydantic AI` (mais enxuto) e `LlamaIndex Workflows` (mais pythônico).
- **Viabilidade no `datalab`:** Excessivo para o `.venv` padrão em 8 GB RAM; válido apenas como objeto pontual de estudo.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Invocar isoladamente com `uv run --with langgraph` só se estudar máquinas de estado cíclicas com HITL.

#### 6.4 OpenAI Agents SDK (`OpenAI Agents SDK`)
- **O que é & status 2026 / licença:** Sucessor oficial pronto para produção do Swarm (`openai/openai-agents-python`, Python/TS, *Agents*, *Handoffs*, *Guardrails*, *Sessions*, MCP nativo). Licença **MIT**.
- **Evidências:** Repo <https://github.com/openai/openai-agents-python> e docs <https://openai.github.io/openai-agents-python/>. Elogiado pela simplicidade, porém com viés natural para a OpenAI Responses API.
- **Redundâncias:** Diretamente sobreposto a `Pydantic AI`, que oferece neutralidade total de provedor e melhor sinergia com GCP + `pydantic>=2.10`.
- **Viabilidade no `datalab`:** Sem ganho adicional que justifique duplicar frameworks de agentes.
- **Veredito & recomendação prática:** **`Redundante`**. Preferir `Pydantic AI` quando houver demanda.

#### 6.5 smolagents (`smolagents`)
- **O que é & status 2026 / licença:** Micro-framework (~1k LOC) da Hugging Face baseado em `CodeAgent` (o LLM escreve e executa Python diretamente). Licença **Apache-2.0**.
- **Evidências:** Repo <https://github.com/huggingface/smolagents> e docs <https://huggingface.co/docs/smolagents/>. **Alerta de segurança:** auditorias (NCC Group, JFrog, **CVE-2025-9959**) comprovam que o `LocalPythonExecutor` não é um sandbox seguro contra *prompt injection*; a doc exige sandbox remoto (**Modal**, E2B, Blaxel ou Docker).
- **Redundâncias:** Paradigma *code-as-actions* distinto de JSON tool-calling (`Pydantic AI`), interessante como estudo controlado.
- **Viabilidade no `datalab`:** Boa sinergia sob demanda por suportar nativamente **Modal** como sandbox remoto (protegendo as credenciais GCP do laptop Windows).
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Usar apenas com `uv run --with smolagents` + sandbox **Modal** remoto — nunca `LocalPythonExecutor` sobre dados externos.

#### 6.6 CrewAI (`CrewAI`)
- **O que é & status 2026 / licença:** Framework de alto nível para times multi-agente baseados em papéis (*role/goal/backstory/crews/flows*). Core **MIT** (+ Enterprise pago).
- **Evidências:** Repo <https://github.com/crewAIInc/crewAI>, docs <https://docs.crewai.com/> e issue de telemetria <https://github.com/crewAIInc/crewAI/issues/372>. Consenso em `r/AI_Agents`/HN aponta comportamento caixa-preta, loops silenciosos, dependências SQLite/Chroma em memória e reação negativa à telemetria padrão.
- **Redundâncias:** Superado em transparência e tipagem por `Pydantic AI` e `LangGraph`.
- **Viabilidade no `datalab`:** Baixa — bloat de dependências e opacidade ruim para um laboratório de estudo.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 6.7 LlamaIndex (`LLamaIndex`)
- **O que é & status 2026 / licença:** Ecossistema líder de ingestão/indexação/RAG documental e **`Workflows` / `AgentWorkflows`** assíncronos orientados a eventos (`@step`), modularizado em `llama-index-core` + conectores. Core **MIT**.
- **Evidências:** Repo <https://github.com/run-llama/llama_index> e docs <https://developers.llamaindex.ai/>. Comunidade elogia `Workflows` frente ao *boilerplate* do LangGraph, mas alerta contra o metapacote monolítico `llama-index`.
- **Redundâncias:** Destaca-se em RAG documental sobre PDFs complexos; sobrepõe-se a `Pydantic AI` se usado apenas como framework genérico de agentes.
- **Viabilidade no `datalab`:** Hoje o foco é tabular/SQL (onde DuckDB/BigQuery vencem RAG); útil sob demanda caso um estudo cruze bases públicas com relatórios/leis em PDF.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Usar exclusivamente `llama-index-core` + conector mínimo via `uv run --with` se abrir trilha de RAG documental.

#### 6.8 Microsoft Agent Framework (`Microsoft Agent Framework`)
- **O que é & status 2026 / licença:** Fusão oficial de **AutoGen + Semantic Kernel** (`microsoft/agent-framework`, v1.0, Python/.NET, MCP e A2A, Python 3.13). Licença **MIT**.
- **Evidências:** Repo <https://github.com/microsoft/agent-framework> e docs <https://learn.microsoft.com/agent-framework/overview/agent-framework-overview>. **⚠️ ALERTA CRÍTICO DE SEGURANÇA (17/11/2026):** pesquisadores (Elastic, OX Security, Orca, Chainguard) revelaram **ataque supply-chain no PyPI em `agent-framework` `1.26.1` e `1.26.2`** contendo hook `.pth` malicioso que exfiltrava credenciais cloud/CI automaticamente no startup do Python (versões removidas do PyPI).
- **Redundâncias:** Voltado a governança corporativa Azure/.NET; redundante em Python puro sobre GCP frente a `Pydantic AI` e `LangGraph`.
- **Viabilidade no `datalab`:** Baixa — sem ganho sobre `Pydantic AI`, e o incidente de supply-chain reforça não puxar pacotes extras sem necessidade.
- **Veredito & recomendação prática:** **`Redundante`**. Não adotar no `datalab`.

#### 6.9 Dify (`Dify`)
- **O que é & status 2026 / licença:** Plataforma visual low-code para apps LLM/RAG com UI web completa. **Licença Dify Open Source License** (Apache-2.0 modificada que proíbe SaaS multi-tenant comercial e remoção de marca/copyright).
- **Evidências:** Repo <https://github.com/langgenius/dify> e docs <https://docs.dify.ai/>. O self-host sobe **10–15 containers Docker** (web, API, workers, PostgreSQL, Redis, banco vetorial, sandbox) e a própria documentação recomenda alocar **ao menos 8 GB** no Docker Desktop Windows.
- **Redundâncias:** Substitui visualmente código Python que no `datalab` precisa ser limpo e versionado no Git.
- **Viabilidade no `datalab`:** Inviável fisicamente num laptop Windows 11 de 8 GB RAM totais.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 6.10 Flowise (`Flowise`)
- **O que é & status 2026 / licença:** Builder drag-and-drop em Node.js sobre LangChain/LangGraph (Apache-2.0). **STATUS CRÍTICO — DESCONTINUADO (EOL):** adquirido pela **Workday em ago/2025**, código congelado em 29/07/2026, repositório arquivado em modo read-only em **10/08/2026** e suporte/Flowise Cloud encerrados em **31/08/2026**.
- **Evidências:** Repo arquivado <https://github.com/FlowiseAI/Flowise>, docs <https://docs.flowiseai.com/> e anúncio Workday <https://newsroom.workday.com/>. Sem patches de segurança oficiais.
- **Redundâncias:** Superado por alternativas vivas e irrelevante para uma stack Python code-first.
- **Viabilidade no `datalab`:** Zero.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 6.11 Botpress (`Botpress`)
- **O que é & status 2026 / licença:** Plataforma comercial low-code para chatbots omnichannel (WhatsApp/Webchat/atendimento). Apesar dos SDKs MIT no GitHub, o Botpress moderno é **SaaS cloud-only** (plano grátis ~25 conversas/mês incluindo testes no emulador; pagos ~US$ 150–189+/mês).
- **Evidências:** Preços <https://botpress.com/pricing>, docs <https://botpress.com/docs> e repo <https://github.com/botpress/botpress>.
- **Redundâncias:** Nicho de atendimento comercial sem relação com ciência de dados.
- **Viabilidade no `datalab`:** Zero.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 6.12 Make.com (`make.com`)
- **O que é & status 2026 / licença:** Plataforma SaaS proprietária de automação visual (iPaaS, 3.500+ apps) cobrada por **créditos** (1 módulo ≈ 1 crédito; plano grátis 1.000 créditos/mês, 2 cenários ativos; pagos ~US$ 12–38+/mês).
- **Evidências:** Preços <https://www.make.com/en/pricing>. Fóruns (`r/automation`, `r/n8n`) destacam o "imposto de créditos" em iteradores que torna loops sobre tabelas proibitivamente caros.
- **Redundâncias:** Para automações de dados, Python + `uv` + GitHub Actions / Modal custam $0 e oferecem controle total.
- **Viabilidade no `datalab`:** Nula.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 6.13 Aider (`aider-chat`)
- **O que é & status 2026 / licença:** Agente de programação em par no terminal (*Git-first*, mapa de repo via `tree-sitter`, commits automáticos, agnóstico a provedores LLM, suporte Python 3.13 corrigido). Licença **Apache-2.0**.
- **Evidências:** Repo <https://github.com/Aider-AI/aider> e site <https://aider.chat/>. Elogiado por ser leve no terminal (sem pesar como Electron/fork VS Code em 8 GB RAM) e barato em BYOK (Gemini/DeepSeek).
- **Redundâncias:** Ferramenta externa complementar a Claude Code/Antigravity/Cursor — nunca dependência do `pyproject.toml`.
- **Viabilidade no `datalab`:** Alta como CLI externo isolado (zero impacto no `.venv`).
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Se quiser um agente CLI open-source BYOK fora do projeto, usar `uv tool install --python 3.12 aider-chat` ou `uvx --from aider-chat aider`.

#### 6.14 Jupyter AI (`Jupyter AI`)
- **O que é & status 2026 / licença:** Extensão oficial do Project Jupyter (v3 em 2025–2026 com painel multi-chat ACP/MCP, **BSD-3-Clause**) para integrar agentes ao JupyterLab.
- **Evidências:** Repo <https://github.com/jupyterlab/jupyter-ai>, docs <https://jupyter-ai.readthedocs.io/> e alternativa nativa já presente no `datalab` (**marimo AI + `marimo pair`** em <https://docs.marimo.io> e <https://github.com/marimo-team/marimo-pair>).
- **Redundâncias:** Conflita diretamente com a decisão do `datalab` de substituir JupyterLab/ipykernel por `marimo` (notebooks `.py` reativos).
- **Viabilidade no `datalab`:** Incompatível com a arquitetura atual e traz de volta stack pesado + `.ipynb`.
- **Veredito & recomendação prática:** **`Descartar`**. Usar os recursos nativos de IA do `marimo` e `marimo pair`.

#### 6.15 OpenClaw (`openclaw`)
- **O que é & status 2026 / licença:** Runtime viral self-hosted de assistente pessoal autônomo (~395k★, ex-Clawdbot/Moltbot, `npm i -g openclaw`, **MIT**) conectado a WhatsApp/Telegram e ao sistema operacional.
- **Evidências:** Repo <https://github.com/openclaw/openclaw> e site <https://openclaw.ai/>. **⚠️ ALERTA GRAVÍSSIMO DE SEGURANÇA (2026):** **CVE-2026-25253** (WebSocket hijack → RCE em 1 clique mesmo em `localhost`), campanha de malware **ClawHavoc** no ClawHub (info-stealers/backdoors) e execução com privilégios plenos do usuário no Windows sob risco de *indirect prompt injection*.
- **Redundâncias:** Daemon de assistente pessoal 24/7 sem relação com ciência de dados.
- **Viabilidade no `datalab`:** Totalmente contraindicado na máquina que armazena credenciais GCP ADC, GitHub e Modal.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 6.16 NemoClaw (`nemoclaw`)
- **O que é & status 2026 / licença:** Stack corporativa de referência da NVIDIA (**OpenShell** em **Apache-2.0** + K3s embutido + Landlock/seccomp + NIM/Nemotron) criada para sandboxing seguro de agentes autônomos (`OpenClaw`/`Hermes`).
- **Evidências:** Repos <https://github.com/NVIDIA/NemoClaw>, <https://github.com/NVIDIA/nemoclaw-community>, <https://github.com/ai-openshell/openshell> e site <https://nemoclaw.sh/>. Documentação especifica **mínimo de 8 GB de RAM dedicados só à infraestrutura de sandbox** + atritos severos em Windows WSL2/Docker Desktop.
- **Redundâncias:** Infraestrutura corporativa para conter runtimes que o `datalab` já descartou.
- **Viabilidade no `datalab`:** Hardware incompatível (impossível rodar Windows 11 + WSL2 + Docker + K3s em 8 GB de RAM totais).
- **Veredito & recomendação prática:** **`Descartar`**.

#### 6.17 Hermes Agent (`hermes agent`)
- **O que é & status 2026 / licença:** Agente autônomo persistente da Nous Research (fev/2026, **MIT**) com memória `MEMORY.md`, auto-criação de skills, gateway Telegram/WhatsApp, sandbox Modal e integração Atropos RL.
- **Evidências:** Repo <https://github.com/NousResearch/hermes-agent> e docs <https://hermes-agent.nousresearch.com/docs/>. Discussões (`r/hermesagent`, HN) relatam picos >2 GB RAM em OCR/PDF/browser, drift de memória entre sessões, tendência à sobre-engenharia e melhor suporte em Linux/WSL2 do que Windows nativo.
- **Redundâncias:** Concorrente direto do `OpenClaw` na categoria de assistente pessoal 24/7 (fora do escopo analítico).
- **Viabilidade no `datalab`:** Fora de escopo e pesado como daemon contínuo em laptop de 8 GB.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 6.18 OpenViking (`open viking`)
- **O que é & status 2026 / licença:** Banco de dados de contexto da Volcengine/ByteDance (~30k+★) com sistema de arquivos virtual `viking://`, carregamento em 3 camadas (L0/L1/L2) e motor em Rust/RocksDB/HNSW. **Licença GNU AGPL-3.0.**
- **Evidências:** Repo <https://github.com/volcengine/OpenViking>, site <https://openviking.ai/> e PyPI <https://pypi.org/project/openviking/>. Recomenda WSL2/Docker no Windows e exige modelos externos de Embedding + VLM contínuos.
- **Redundâncias:** Exagero estrutural para o `datalab`, cujo contexto já vive em arquivos Markdown, SQL e CSV versionados no Git.
- **Viabilidade no `datalab`:** Baixa — complexidade de servidor RocksDB + AGPL-3.0 + WSL2 em 8 GB RAM.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 6.19 agency-agents (`agency-agents`)
- **O que é & status 2026 / licença:** Catálogo open-source viral (~150k–170k★) de personas especializadas em arquivos Markdown por departamento (engenharia, dados, QA, produto, marketing) + app desktop Tauri opcional. Licença **MIT**.
- **Evidências:** Repo <https://github.com/msitarzewski/agency-agents> e sites <https://agencyagents.dev/> / <https://agencyagents.app/>. Reviews elogiam a redação, mas alertam contra personas radicais de QA em loop de rejeição e excesso de departamentos fictícios.
- **Redundâncias:** Camada de prompts/instruções (semelhante a `.claude/skills/`), complementar a `Ponytail`.
- **Viabilidade no `datalab`:** Zero impacto no `.venv` e na RAM se usado apenas como referência seletiva.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Não instalar o catálogo inteiro; garimpar manualmente 1–2 prompts de dados/SQL apenas se útil.

#### 6.20 MiroFish (`MiroFish`)
- **O que é & status 2026 / licença:** Motor viral (~77k★, Vue + Python) de simulação social de enxame multi-agente sobre CAMEL-AI OASIS + GraphRAG + Zep Cloud. **Licença GNU AGPL-3.0.**
- **Evidências:** Repo <https://github.com/666ghj/MiroFish>. Críticas no Reddit/HN apontam explosão de custos de tokens em poucas rodadas, modo offline exigindo **16–32 GB RAM + 10–24 GB VRAM** e ausência de rigor estatístico/causal (*"alucinação com nota de confiança"*).
- **Redundâncias:** Simulação narrativa/roleplay distante de modelagem estatística/econométrica séria.
- **Viabilidade no `datalab`:** Inviável em 8 GB RAM, caro em API, AGPL-3.0 e desalinhado cientificamente.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 6.21 Impeccable (`impecable` + `impeccable`)
- **O que é & status 2026 / licença:** Skill de design frontend anti-*"AI slop"* (`pbakaus/impeccable`, ~110k+★, comandos `/impeccable` + detector `npx impeccable detect` com Puppeteer). Licença **Apache-2.0**. *(Duplicata consolidada de `impecable` + `impeccable`; nota transparente: existe um repositório menor distinto grafado com um `c` em `dxokal/impecable`, mas o par na lista é claramente duplicata/typo do projeto de Paul Bakaus.)*
- **Evidências:** Repo oficial <https://github.com/pbakaus/impeccable> e referência secundária <https://github.com/dxokal/impecable>.
- **Redundâncias:** Focado exclusivamente em design frontend/CSS customizado.
- **Viabilidade no `datalab`:** Fora do escopo — o `datalab` usa o tema pronto MkDocs Material + marimo WASM e não mantém toolchain Node/Puppeteer nos 8 GB RAM.
- **Veredito & recomendação prática:** **`Descartar`** *(no `datalab`; útil apenas em futuros projetos web/CSS separados)*.

#### 6.22 Ponytail (`ponytail`)
- **O que é & status 2026 / licença:** Skill/ruleset/plugin YAGNI para agentes de código (`DietrichGebert/ponytail`, ~196k★ com controvérsia sobre crescimento de estrelas) impondo uma escada de decisão de 7 degraus contra overengineering (stdlib-first, reusar deps já instaladas, código mínimo seguro). Licença **MIT**.
- **Evidências:** Repo <https://github.com/DietrichGebert/ponytail>. HN/Reddit valorizam a redução de *bloat* de código gerado por IA, mas alertam para excesso de meta-arquivos no plugin e legibilidade prejudicada no modo agressivo `ultra`.
- **Redundâncias:** Complementa `.claude/skills/` atuando como freio contra excesso de abstração.
- **Viabilidade no `datalab`:** Alta afinidade filosófica (zero bloat, YAGNI) e impacto zero no `.venv`/RAM.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Evitar o modo `ultra`; se adotar, usar apenas o modo `lite` ou adaptar os 5–6 princípios enxutos diretamente nas instruções do agente.

---

### 4.7 Categoria 7 — Avaliação (Evals), Observabilidade de LLMs & Qualidade / Monitoramento de Código

> **Cobertura:** **13 ferramentas únicas** (13 entradas brutas; correções de grafia: `code rabbit` → **CodeRabbit**, `sonar qube` → **SonarQube**).
> **Placar de vereditos:** `Já no projeto`: **0** · `Adotar agora`: **0** · `Opcional sob demanda`: **6** · `Redundante`: **1** · `Descartar`: **6**.

**Síntese das redundâncias internas:** O `datalab` hoje não possui serviços LLM/web em produção e já resolve toda a qualidade estática em milissegundos via Rust (`ruff` com 14 grupos de regras, `sqruff` dialeto BigQuery, `prek`, `marimo check` e `pytest` offline no CI). Por isso, **`SonarQube`** (JVM + Elasticsearch + Postgres) é redundante e **`Sentry`** (16–32 GB RAM self-host; foco produção 24/7) é descartável. Caso o laboratório passe a conduzir estudos com LLMs/agentes no futuro, os três frameworks maduros de evals têm papéis complementares — **`Inspect (AISI)`** (científico, MIT, sem lock-in), **`DeepEval`** (unit tests `pytest` de RAG) e **`Promptfoo`** (matrizes YAML/red-teaming via `npx`) — superando por ordens de grandeza os nomes frágeis/nichados (`pytest-llmeval`, `checkllm`, `Eval Protocol`, `LLMEvaluationFramework`). Em observabilidade, **`Pydantic Logfire`** (10M registros/mês grátis com *hard cap*, sinergia Pydantic) e **`Langfuse Cloud`** (Hobby grátis — jamais self-host v3 em 8 GB RAM!) superam **`LangSmith`**.

| Ferramenta *(entrada bruta)* | Subcategoria | Status 2026 | Licença | Impacto 8 GB RAM | Veredito |
|---|---|---|---|---|---|
| **DeepEval** | 7A — Evals de LLMs | Ativo (~17,5k–19,6k★; Confident AI SaaS) | Apache-2.0 (SaaS comercial) | Moderado (árvore Python pesada + `asyncio`) | **Opcional sob demanda** |
| **Promptfoo** | 7A — Evals / Red-Teaming | Ativo (~27,6k★; **adquirida pela OpenAI mar/2026**) | MIT (Enterprise pago) | Baixo (CLI) a Alto (red-teaming pede 16 GB) | **Opcional sob demanda** |
| **Inspect (AISI)** | 7A — Evals Científicos / Agentes | Ativo (~2k+★; UK AISI; ~200 evals prontos) | MIT | Baixo (core) / Inviável (Docker sandbox local) | **Opcional sob demanda** |
| **pytest-llmeval** | 7A — Plugin `pytest` Evals | Experimental / estagnado (1★, ~20 commits) | MIT | Baixo (plugin Python mínimo) | **Descartar** |
| **checkllm** | 7A — Evals (projeto solo) | Obscuro (`javierdejesusda/checkllm`, sem tração) | Open-source solo | Baixo (CLI/plugin Python) | **Descartar** |
| **Eval Protocol (EP)** | 7A — Evals + RL/RFT Agentes | Nichado (Fireworks AI, ago–nov/2025, ~41–110★) | MIT | Moderado–Alto (rollouts HTTP + RL em GPU) | **Descartar** |
| **LLMEvaluationFramework** | 7A — Nome Ambíguo | **Sem pacote canônico** (fragmentado em repos solo) | Varia por repo | N/A (vários puxam `torch`/FAISS) | **Descartar** |
| **Pydantic Logfire** | 7B — Observabilidade OTel/LLM | Ativo (~4,5k★; SaaS Free 10M registros/mês) | SDK MIT / Plataforma comercial | Muito baixo (SDK cliente para SaaS) | **Opcional sob demanda** |
| **Langfuse** | 7B — Observabilidade / Prompts | Ativo (~37k+★; **adquirida pela ClickHouse jan/2026**) | Core MIT / `ee/` comercial | Muito baixo (Cloud) / **Inviável self-host (16 GB)** | **Opcional sob demanda** |
| **LangSmith** | 7B — Observabilidade LangChain | Ativo (`langsmith-sdk` arquivado out/2026 → split) | Proprietário (SDK MIT) | Muito baixo (SDK SaaS; lock-in LangChain) | **Descartar** |
| **CodeRabbit** (`code rabbit`) | 7C — AI PR Code Review | Ativo (grátis OSS público; $24–30/mês privado) | SaaS Proprietário | Zero (GitHub App) / Baixo (CLI/extensão) | **Opcional sob demanda** |
| **SonarQube** (`sonar qube`) | 7C — Code QA / SAST | Ativo (Server/Cloud/IDE em Java 21+) | LGPLv3 / SSAL / Comercial | Alto local (Server 4–8+ GB; IDE roda JVM) | **Redundante** |
| **Sentry** (`sentry`) | 7C — Monitoramento / APM | Ativo (~46k★; SDK Python referência) | **FSL-1.1-Apache-2.0** (SDK MIT) | Muito baixo (SaaS) / **Inviável self-host (16–32 GB)** | **Descartar** |

#### 7.1 DeepEval (`DeepEval`)
- **O que é & status 2026 / licença:** Framework Python modelado como *"Pytest for LLMs"* (~17,5k–19,6k★, Confident AI) com 40+ métricas prontas (G-Eval, *faithfulness*, relevância, alucinação). Framework **Apache-2.0** (SaaS Confident AI pago a partir de $200/mês após Free limitado).
- **Evidências:** Repo <https://github.com/confident-ai/deepeval>, docs <https://deepeval.com> e plataforma <https://www.confident-ai.com>. Comunidade elogia métricas prontas de RAG, mas critica a árvore pesada de dependências (`grpcio`, OTel, `openai`) e histórico de locks temporários `.deepeval/` no Windows.
- **Redundâncias:** Compete com `Promptfoo`, `Inspect (AISI)` e o mais enxuto `pydantic-evals` (<https://github.com/pydantic/pydantic-ai>); torna `pytest-llmeval` e `checkllm` totalmente obsoletos.
- **Viabilidade no `datalab`:** Não há pipelines RAG ativos; incluir no `uv.lock` hoje geraria bloat desnecessário.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Rodar isoladamente via `uv run --with deepeval` (ou avaliar `pydantic-evals` antes) se iniciar estudos de RAG em Python.

#### 7.2 Promptfoo (`Promptfoo`)
- **O que é & status 2026 / licença:** Motor CLI/YAML em Node.js (`>=22.22`) para matrizes `prompt × modelo` e **red-teaming** (~27,6k★; 10k probes/mês grátis). **Marco de 2026:** **adquirida pela OpenAI em 9 de março de 2026**, mantendo núcleo **MIT** e agnóstico a modelos.
- **Evidências:** Repo <https://github.com/promptfoo/promptfoo>, site <https://www.promptfoo.dev> e anúncio <https://www.promptfoo.dev/blog/promptfoo-is-joining-openai/>. CLI leve roda em 4 GB+ RAM, mas red-teaming pesado pede 16 GB RAM (exigindo `--output results.jsonl`).
- **Redundâncias:** Complementa `DeepEval`/`Inspect` quando se deseja comparação declarativa rápida em YAML sem tocar no `uv.lock`.
- **Viabilidade no `datalab`:** Introduz Node.js em um repo Python-only, mas pode ser acionado pontualmente via `npx` sem contaminar o `.venv`.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Usar via `npx promptfoo@latest eval` apenas em testes pontuais de matrizes de prompts ou segurança de protótipos LLM.

#### 7.3 Inspect (AISI) (`Inspect (AISI)`)
- **O que é & status 2026 / licença:** Framework Python científico do **UK AI Security Institute** (`inspect-ai`, 2k+★ + ~200 benchmarks em `inspect_evals`) composto por Datasets, Solvers, Sandboxing, Scorers e `inspect view`. Licença **MIT**, sem empurrão para SaaS pago.
- **Evidências:** Core <https://github.com/UKGovernmentBEIS/inspect_ai>, catálogo <https://github.com/UKGovernmentBEIS/inspect_evals> e docs <https://inspect.aisi.org.uk/>. Núcleo Python é leve, mas sandboxes Docker de agentes exigem WSL2 + Docker Desktop (inviáveis em 8 GB RAM).
- **Redundâncias:** Opção mais científica e livre de lock-in comercial frente a `DeepEval` e `Promptfoo`; absorve `LLMEvaluationFramework`.
- **Viabilidade no `datalab`:** Melhor aderência filosófica para benchmarks empíricos reprodutíveis (logs analisáveis em Polars/DuckDB), evitando sandboxes Docker localmente.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Primeira opção se o `datalab` iniciar estudos científicos de avaliação de LLMs (`uv run --with inspect-ai`).

#### 7.4 pytest-llmeval (`pytest-llmeval`)
- **O que é & status 2026 / licença:** Plugin solo experimental de `pytest` por Kevin Schaul (beta mar/2025, **1 estrela**, ~20 commits) para métricas básicas precisão/recall/F1. Licença **MIT**.
- **Evidências:** Repo <https://github.com/kevinschaul/pytest-llmeval> e PyPI <https://pypi.org/project/pytest-llmeval/>.
- **Redundâncias:** Trivialmente substituível por `pytest` puro + Polars/`scikit-learn`, ou por `Inspect`/`DeepEval`/`pydantic-evals`.
- **Viabilidade no `datalab`:** Risco de abandono/quebra em `pytest>=9.1` e Python 3.13 sem entregar valor real.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 7.5 checkllm (`checkllm`)
- **O que é & status 2026 / licença:** **Nota de transparência:** não é framework consolidado; refere-se a um projeto individual obscuro (`javierdejesusda/checkllm`, portfólio `javierdejesus.es`) sem presença estável/adoção relevante no PyPI ou em fóruns, além de colidir com o termo acadêmico *CheckLLM* em papers.
- **Evidências:** Portfólio <https://javierdejesus.es> e repositório <https://github.com/javierdejesusda/checkllm>.
- **Redundâncias:** 100% coberto por `DeepEval`, `Promptfoo` e `Inspect (AISI)`.
- **Viabilidade no `datalab`:** Nula — risco desnecessário de *supply chain* e quebra em Py 3.13.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 7.6 Eval Protocol (EP) (`Eval Protocol (EP)`)
- **O que é & status 2026 / licença:** Especificação e SDK da **Fireworks AI** (lançado ago/2025, reposicionado nov–dez/2025, ~41–110★) focado em padronizar *rollouts* HTTP de agentes de produção para **Reinforcement Fine-Tuning (RFT / RL)** com Fireworks, TRL ou Unsloth. Licença **MIT**.
- **Evidências:** Docs <https://evalprotocol.io>, SDK <https://github.com/eval-protocol/python-sdk>, PyPI <https://pypi.org/project/eval-protocol/> e posts <https://www.fireworks.ai/blog/trace-first-rl-with-eval-protocol> / <https://www.fireworks.ai/blog/self-improving-agents-with-gepa-and-evals>.
- **Redundâncias:** Muito jovem/nichado para evals genéricos (onde `Inspect`/`DeepEval` dominam); único diferencial é RL/RFT em produção.
- **Viabilidade no `datalab`:** Fora do escopo (sem agentes em produção nem pipelines RFT).
- **Veredito & recomendação prática:** **`Descartar`**.

#### 7.7 LLMEvaluationFramework (`LLMEvaluationFramework`)
- **O que é & status 2026 / licença:** **Nota de transparência:** **não existe produto ou pacote PyPI canônico com esse nome** — fragmenta-se entre diversos repositórios acadêmicos/pessoais (`mmjerge/LLM-Evaluation-Framework` do TMLR 2025, `nsourlos/LLM_evaluation_framework`, `jstilb/llm-eval-framework`, `WolfGung/LLM-Evaluation-Framework`), além de ecoar o slogan do próprio DeepEval (*"The LLM Evaluation Framework"*).
- **Evidências:** Tópico <https://github.com/topics/llm-evaluation-framework> e exemplos <https://github.com/mmjerge/LLM-Evaluation-Framework>, <https://github.com/nsourlos/LLM_evaluation_framework>, <https://github.com/jstilb/llm-eval-framework>, <https://github.com/WolfGung/LLM-Evaluation-Framework>.
- **Redundâncias:** Atendido com governança real por `Inspect (AISI)`, `DeepEval`, `Promptfoo` ou `lm-evaluation-harness`.
- **Viabilidade no `datalab`:** Nula (sem pacote canônico; vários repos puxam PyTorch/FAISS).
- **Veredito & recomendação prática:** **`Descartar`**.

#### 7.8 Pydantic Logfire (`Pydantic Logfire`)
- **O que é & status 2026 / licença:** Plataforma de observabilidade da equipe Pydantic sobre **OpenTelemetry (OTel)** com consulta **SQL compatível com PostgreSQL** na UI e auto-instrumentação Python/FastAPI/Pydantic/Pydantic AI (`~4,5k+★`). SDK **MIT**; backend SaaS comercial com plano **Personal grátis de 10 milhões de registros/mês** (*hard cap*, 30 dias, sem surpresas no cartão).
- **Evidências:** Site <https://logfire.pydantic.dev>, preços <https://pydantic.dev/pricing> e repo <https://github.com/pydantic/logfire>. Elogiado pela ergonomia muito superior ao OTel cru em Python.
- **Redundâncias:** Concorre com `Langfuse` e `LangSmith`, diferenciando-se por cobrir Python geral (scripts Modal, queries, FastAPI) com sinergia direta ao `pydantic` já instalado.
- **Viabilidade no `datalab`:** SDK cliente ultraleve (zero servidor local/Docker), mas desnecessário enquanto não houver agentes ou pipelines assíncronos contínuos.
- **Veredito & recomendação prática:** **`Opcional sob demanda`** *(observabilidade #1 sob demanda)*. Ativar no plano Personal gratuito se passar a instrumentar agentes `Pydantic AI` ou jobs longos no Modal.

#### 7.9 Langfuse (`Langfuse`)
- **O que é & status 2026 / licença:** Principal plataforma open-source de observabilidade, versionamento de prompts e datasets LLM (**37k+★**, OTel nativo). **Marco de 2026:** **adquirida pela ClickHouse, Inc. em 16/01/2026**, mantendo núcleo **MIT** (recursos `ee/` comerciais). Cloud **Hobby grátis (50k unidades/mês)**; Core $29/mês com usuários ilimitados.
- **Evidências:** Repo <https://github.com/langfuse/langfuse>, site <https://langfuse.com> e anúncio <https://clickhouse.com/blog/langfuse-and-clickHouse-a-new-data-stack-for-modern-llm-applications>. **Alerta de RAM:** o Docker Compose v3 self-hosted (ClickHouse + Postgres + Redis + MinIO + Web/Worker) exige **mínimo de 16 GB RAM**.
- **Redundâncias:** Supera `LangSmith`; complementa `Pydantic Logfire` quando o foco for gestão de prompts e filas de anotação humana.
- **Viabilidade no `datalab`:** Self-host **impossível** em 8 GB RAM; **Langfuse Cloud Hobby** tem 0 RAM local.
- **Veredito & recomendação prática:** **`Opcional sob demanda`** *(exclusivamente via Langfuse Cloud Hobby — nunca self-host local)*.

#### 7.10 LangSmith (`LangSmith`)
- **O que é & status 2026 / licença:** Plataforma comercial proprietária da LangChain (backend fechado; `langsmith-sdk` arquivado em out/2026 e dividido em `langsmith-python`/`langsmith-javascript`). Free tier apertado (**5.000 traces/mês**, 14 dias; Plus $39/assento/mês com risco de *cost cliff* em agentes multi-passo).
- **Evidências:** Plataforma <https://smith.langchain.com> e repo <https://github.com/langchain-ai/langsmith-sdk>.
- **Redundâncias:** Superado por `Pydantic Logfire` (10M registros grátis, OTel) e `Langfuse` (50k unidades grátis, MIT).
- **Viabilidade no `datalab`:** Zero — `datalab` não usa LangChain/LangGraph e evita lock-in proprietário.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 7.11 CodeRabbit (`code rabbit`)
- **O que é & status 2026 / licença:** Revisor de código por IA via GitHub/GitLab App, extensão VS Code e CLI. **SaaS proprietário:** **gratuito em repos públicos OSS** (e CLI/IDE local com rate limit), mas revisão completa de PRs em repos **privados** custa **$24–30/dev/mês** (Essentials).
- **Evidências:** Site <https://www.coderabbit.ai> e docs <https://docs.coderabbit.ai>. Valorizado em PRs OSS por pegar bugs lógicos; criticado por rate limits pouco transparentes e ruído em diffs pequenos/notebooks.
- **Redundâncias:** Sobrepõe-se parcialmente à revisão por agentes já usados na IDE e não substitui linters determinísticos (`Ruff`/`sqruff`).
- **Viabilidade no `datalab`:** Zero RAM via GitHub App, mas pouco útil em commits solo diretos em `main` e caro em repositório privado.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Não pagar plano privado; experimentar ($0) apenas via CLI pontual ou se o repositório ficar público com PRs formais em `src/datalab/`.

#### 7.12 SonarQube (`sonar qube`)
- **O que é & status 2026 / licença:** Plataforma corporativa de análise estática/SAST (**SonarQube Server / Community Build** sob LGPLv3/SSAL sem análise de branches no gratuito; **SonarQube Cloud** grátis até 50k LOC privados; **SonarQube for IDE** sobre **JVM Java 21+**).
- **Evidências:** Site <https://www.sonarsource.com/products/sonarqube/>, docs <https://docs.sonarsource.com/> e Cloud <https://sonarcloud.io>. Comunidade Python questiona o custo-benefício frente ao `Ruff` em Rust.
- **Redundâncias:** Altamente redundante com a esteira já ativa no `datalab` (`ruff` 14 grupos + `sqruff` + `prek` + `marimo check` + `pytest`).
- **Viabilidade no `datalab`:** Server (4–8+ GB RAM: JVM + Elasticsearch + Postgres) e extensão IDE (JVM Java 21+) agridem diretamente os 8 GB RAM.
- **Veredito & recomendação prática:** **`Redundante`**. Não instalar; para mais SAST em Python sem custo de RAM, basta ativar a regra `S` (`flake8-bandit`) no `[tool.ruff.lint]` já configurado.

#### 7.13 Sentry (`sentry`)
- **O que é & status 2026 / licença:** Plataforma líder de monitoramento de erros em produção/APM (~46k★). Backend sob **Functional Source License (`FSL-1.1-Apache-2.0`)**, SDK Python `sentry-sdk` sob **MIT**. Cloud Developer Free (5k erros/mês); **self-host oficial exige 16–32 GB RAM** (ClickHouse + Kafka + Snuba + Postgres + Redis).
- **Evidências:** Site <https://sentry.io> e repos <https://github.com/getsentry/sentry>, <https://github.com/getsentry/sentry-python>, <https://github.com/getsentry/self-hosted>.
- **Redundâncias:** Especializado em aplicações 24/7 em produção (não substitui linters nem evals).
- **Viabilidade no `datalab`:** Zero servidores/APIs 24/7 em produção (erros aparecem direto no terminal, marimo ou logs do Modal) e self-host fisicamente impossível em 8 GB RAM.
- **Veredito & recomendação prática:** **`Descartar`** *(no `datalab`; usar Sentry Cloud Developer ou Logfire apenas em eventual app/serviço 24/7 em repositório separado)*.

---

### 4.8 Categoria 8 — Web (Backend/Frontend), Bancos Operacionais, Mensageria, Cloud & Pagamentos

> **Cobertura:** **21 ferramentas únicas** (**22 entradas brutas**; 1 duplicata consolidada: `cloudflare` ×2; correções de grafia: `sevala` → **Sevalla**, `turbo repo` → **Turborepo**, `nest.js` → **NestJS**, `hono.js` → **Hono**, `express.js` → **Express.js**, `next.js` → **Next.js**, além de `nestjs cloud` → **NestJS Mau** + **NestJS Observe**).
> **Placar de vereditos:** `Já no projeto`: **0** · `Adotar agora`: **0** · `Opcional sob demanda`: **2** (`Cloudflare`, `FastAPI`) · `Redundante`: **6** · `Descartar`: **13**.

**Síntese das redundâncias internas:** O `datalab` é **OLAP / analítico / estático / Python-only**, sem backend SaaS, sem toolchain Node/JS e sem pagamentos. Por isso, **19 das 21 ferramentas** (meta-frameworks React/JS, BaaS OLTP com Docker pesado, brokers JVM/Erlang, PaaS pagos e pagamentos) não pertencem ao laboratório. As **únicas 2 exceções com alto valor sob demanda** são: (1) **`Cloudflare`** (*Workers Static Assets* — sucessor principal do Pages — + *Zero Trust Access* até 50 usuários + *R2* 10 GB / `$0` egress), que resolve diretamente o bloqueio de repositório privado do GitHub Free documentado em [Como publicar estudos e notebooks](../apontamentos/publicar-estudos.md) por **$0/mês via GitHub Actions** (zero Node.js local) e torna `Sevalla` (que encapsula a própria rede Cloudflare com limite menor) e `Hostinger` redundantes; e (2) **`FastAPI`**, único framework web coerente com Python 3.13 + `pydantic>=2.10` + DuckDB/Polars + `marimo.create_asgi_app()`, tornando `Flask` redundante.

| Ferramenta *(entrada bruta)* | Subcategoria | Status 2026 | Licença | Impacto 8 GB RAM | Veredito |
|---|---|---|---|---|---|
| **FastAPI** (`fastapi`) | 8A — Web Backend Python | Ativo (`0.160–0.165.x`, Py 3.13/3.13t, FastAPI Cloud GA) | MIT | Baixo (~30–60 MB com Uvicorn) | **Opcional sob demanda** |
| **Django** (`django`) | 8A — Web Backend Python | Ativo (`6.0`/`6.1.x`, Tasks + CSP nativos) | BSD-3-Clause | Médio (~80–200 MB + DB OLTP) | **Descartar** |
| **Flask** (`flask`) | 8A — Web Backend Python | Estável (`3.1.3`, WSGI síncrono) | BSD-3-Clause | Baixo (~30–50 MB) | **Redundante** |
| **NestJS** (`nest.js`) | 8B — Backend JS/TS | Ativo (`v12` Q3/2026, Native ESM, Standard Schema) | MIT (ecossistema comercial) | Médio–Alto (Node + build TS: 300–700 MB) | **Descartar** |
| **Hono** (`hono.js`) | 8B — Backend JS/TS Edge | Ativo (`v4.13.x` / `v5` ESM-only, Node 22.12+) | MIT | Baixo via Node/Bun (~80–150 MB) | **Descartar** |
| **Express.js** (`express.js`) | 8B — Backend JS/TS | Estável (`v5.3.x` default npm; v4 manutenção) | MIT | Baixo–Médio (Node ~80–150 MB) | **Redundante** |
| **Next.js** (`next.js`) | 8B — Full-Stack React | Ativo (`v16.4.x`, Turbopack, `use cache`, React 19) | MIT | Alto (`next dev` + Node: 0,8–2+ GB) | **Descartar** |
| **TanStack** (`tanstack tools`) | 8B — Frontend/Full-Stack TS | Muito ativo (Start `1.0` out/2026, DB `1.0 RC`, Table `v9`) | MIT | Médio–Alto (Vite/Node dev: 0,5–1,5 GB) | **Descartar** |
| **Turborepo** (`turbo repo`) | 8B — Build / Monorepo | Ativo (`v2.x` em Rust; poliglota experimental) | MIT | Baixo–Médio (Rust + daemon/Node) | **Redundante** |
| **Supabase** (`supabase`) | 8C — BaaS / Postgres OLTP | Ativo (Cloud + Iceberg Buckets; pausa 7d Free) | Apache-2.0 (core) | Alto em self-host Docker (>=2 GB + WSL2) | **Descartar** |
| **Firebase** (`firebase`) | 8C — BaaS / NoSQL Cloud | Ativo (Firestore, Data Connect, App Hosting, Studio) | Proprietário (SDK Apache-2.0) | Emuladores Java/Node: 0,5–1,5 GB | **Descartar** |
| **Appwrite** (`appwrite`) | 8C — BaaS Self-Host/Cloud | Ativo (`v1.8`/`v2.0`, Appwrite Sites, multi-DB) | BSD-3-Clause | Crítico local Docker (2–4 GB mín.) | **Redundante** |
| **MongoDB** (`mongodb`) | 8C — Banco OLTP NoSQL | Ativo (`8.0–8.3/9.0`, TCMalloc, Atlas M0) | **SSPL** / Comercial | Alto local (WiredTiger 50% RAM livre) | **Descartar** |
| **Apache Kafka** (`kafka`) | 8C — Event Streaming | Ativo (`4.0–4.4`, KRaft obrigatório, Java 17+) | Apache-2.0 | Crítico local (JVM 2–6 GB + page cache) | **Descartar** |
| **RabbitMQ** (`rabbitmq`) | 8C — Mensageria AMQP | Ativo (`4.0–4.4`, Erlang 27–29, Khepri, AMQP 1.0) | MPL-2.0 | Médio local (Erlang/Docker: 256 MB–1 GB) | **Descartar** |
| **Trigger.dev** (`trigger.dev`) | 8C — Background Jobs TS | Ativo (`v4`, TypeScript-first + extensão Python) | Apache-2.0 | Crítico self-host (6–8 GB RAM/nó) | **Descartar** |
| **Cloudflare** (`cloudflare` ×2) | 8D — Edge / Static / R2 / Auth | Muito ativo (Workers Static Assets, R2, Zero Trust) | SaaS Proprietário (`wrangler` Apache-2.0) | **Zero local** (100% GitHub Actions) | **Opcional sob demanda** |
| **Hostinger** (`hostinger`) | 8D — Hosting / VPS Pago | Ativo (Shared/Cloud/KVM VPS, renovação +40–100%) | Serviço Proprietário Pago | Zero local (serviço pago) | **Redundante** |
| **NestJS Mau** (`nestjs cloud`) | 8D — PaaS NestJS/AWS | Ativo (`@nestjs/mau` $21–42/mês + AWS; Observe GA) | Serviço Proprietário Pago | Zero local (atrelado a NestJS + AWS) | **Descartar** |
| **Sevalla** (`sevala`) | 8D — PaaS / Static Hosting | Ativo (spin-off Kinsta; Static grátis sobre Cloudflare) | Serviço Proprietário | Zero local (serviço remoto) | **Redundante** |
| **Stripe** (`stripe`) | 8D — Pagamentos / Billing | Ativo (PaymentIntents, Pix BR 1,19%, Radar) | Serviço Proprietário (SDK MIT) | Zero local (API remota) | **Descartar** |

#### 8.1 FastAPI (`fastapi`)
- **O que é & status 2026 / licença:** Framework ASGI Python (Starlette + Pydantic) líder para APIs REST/JSON com OpenAPI automático (`0.160–0.165.x`, Python 3.13/3.13t, FastAPI Cloud GA com suporte a `uv.lock`). Licença **MIT**.
- **Evidências:** Docs <https://fastapi.tiangolo.com/>, repo <https://github.com/fastapi/fastapi>, Cloud <https://fastapicloud.com/> e integração `marimo.create_asgi_app()` em <https://docs.marimo.io/guides/deploying/programmatically/>.
- **Redundâncias:** Supera `Flask` (traz ASGI, validação Pydantic e montagem nativa de `marimo`); distinto de `Django` (monólito CRUD/ORM).
- **Viabilidade no `datalab`:** Único framework web com sinergia total (`pydantic>=2.10` já instalado, ~30–60 MB RAM), desnecessário hoje mas ótimo se um dia precisar expor uma API de dados ou montar apps `marimo`.
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Não instalar agora; se surgir demanda de API, isolar em `[dependency-groups] api = ["fastapi[standard]"]`.

#### 8.2 Django (`django`)
- **O que é & status 2026 / licença:** Framework web Python *batteries-included* (`6.0`/`6.1.x`, Py 3.12–3.15, Background Tasks + CSP + Template Partials nativos). Licença **BSD-3-Clause**.
- **Evidências:** Releases <https://docs.djangoproject.com/en/stable/releases/>, site <https://www.djangoproject.com/> e repo <https://github.com/django/django>.
- **Redundâncias:** Monólito CRUD/OLTP, fora da arquitetura colunar OLAP do `datalab`.
- **Viabilidade no `datalab`:** Baixíssima (ORM relacional, migrations e admin sem utilidade sobre BigQuery/DuckDB/Polars).
- **Veredito & recomendação prática:** **`Descartar`** *(reservar para projetos web completos separados)*.

#### 8.3 Flask (`flask`)
- **O que é & status 2026 / licença:** Micro-framework WSGI síncrono da família Pallets (`3.1.3`, Py 3.13). Licença **BSD-3-Clause**.
- **Evidências:** Docs <https://flask.palletsprojects.com/> e repo <https://github.com/pallets/flask>.
- **Redundâncias:** Diretamente redundante com `FastAPI` (que oferece ASGI, OpenAPI, Pydantic nativo e `marimo.create_asgi_app()`).
- **Viabilidade no `datalab`:** Nenhuma necessidade hoje nem vantagem futura sobre FastAPI.
- **Veredito & recomendação prática:** **`Redundante`**.

#### 8.4 NestJS (`nest.js`)
- **O que é & status 2026 / licença:** Framework backend enterprise em Node.js/TypeScript inspirado no Angular (**v12** em Q3/2026: Native ESM, Standard Schema, Vitest/oxlint). Licença **MIT**.
- **Evidências:** Docs <https://docs.nestjs.com/> e repo <https://github.com/nestjs/nest>.
- **Redundâncias:** Compete com `Hono`/`Express.js` no ecossistema JS/TS e origina o `NestJS Mau`.
- **Viabilidade no `datalab`:** Incompatível com a stack 100% Python e com a política de zero Node/build TS nos laptops de 8 GB RAM.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 8.5 Hono (`hono.js`)
- **O que é & status 2026 / licença:** Framework JS/TS ultraleve sobre Web Standards para Cloudflare Workers, Bun, Deno e Node (`v4.13.x` → `v5` ESM-only, Node 22.12+). Licença **MIT**.
- **Evidências:** Docs <https://hono.dev/> e repo <https://github.com/honojs/hono>.
- **Redundâncias:** Supera `Express.js` em APIs modernas JS/Edge; desnecessário mesmo adotando Cloudflare Workers Static Assets (que serve `site/` sem código JS de Worker).
- **Viabilidade no `datalab`:** Zero necessidade no repositório Python + site estático.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 8.6 Express.js (`express.js`)
- **O que é & status 2026 / licença:** Framework HTTP clássico do Node.js (**v5.3.x** como default no npm; v4 apenas manutenção de segurança). Licença **MIT**.
- **Evidências:** Docs <https://expressjs.com/> e repo <https://github.com/expressjs/express>.
- **Redundâncias:** Redundante no próprio mundo JS/TS frente a `Hono`/`NestJS` e alheio ao `datalab` Python.
- **Viabilidade no `datalab`:** Zero.
- **Veredito & recomendação prática:** **`Redundante`**.

#### 8.7 Next.js (`next.js`)
- **O que é & status 2026 / licença:** Meta-framework full-stack React da Vercel (`v16.4.x`, Turbopack, `use cache`, React 19). Licença **MIT** (Vercel Hobby/Pro).
- **Evidências:** Docs <https://nextjs.org/docs>, blog <https://nextjs.org/blog> e repo <https://github.com/vercel/next.js>. Debates 2025–2026 criticam *vendor gravity* para a Vercel e complexidade de self-hosting.
- **Redundâncias:** Compete com `TanStack Start` em React full-stack; sobrepõe-se de forma pesada ao `MkDocs Material + marimo WASM` já operante.
- **Viabilidade no `datalab`:** Muito baixa — `next dev` + Node consome 0,8–2 GB RAM competindo com DuckDB e VS Code em 8 GB RAM.
- **Veredito & recomendação prática:** **`Descartar`**. Manter MkDocs Material + `mkdocs-marimo` (com futura migração planejada para Zensical).

#### 8.8 TanStack (`tanstack tools`)
- **O que é & status 2026 / licença:** Ecossistema modular headless/type-safe JS/TS que alcançou grandes marcos em 2026: **TanStack Start `1.0` estável (13/10/2026)**, **TanStack DB `1.0 RC`**, **TanStack Table `v9`**, Router, Query, Form, Virtual, Charts, Pacer e AI. Licença **MIT**.
- **Evidências:** Portal <https://tanstack.com/> e GitHub <https://github.com/TanStack>. Principal rival desacoplado do Next.js/Vercel em 2026.
- **Redundâncias:** Concorre com `Next.js`; no `datalab`, tabelas e gráficos interativos já são atendidos nativamente por `marimo` + WASM sem React/Vite/Node.
- **Viabilidade no `datalab`:** Fora da stack Python-only e pesado em toolchain Vite/Node local em 8 GB RAM.
- **Veredito & recomendação prática:** **`Descartar`** *(excelente referência apenas se criar um produto web React/TS em repositório separado)*.

#### 8.9 Turborepo (`turbo repo`)
- **O que é & status 2026 / licença:** Orquestrador incremental de monorepos em Rust (**v2.x**, suporte poliglota experimental). Licença **MIT**.
- **Evidências:** Docs <https://turborepo.com/> / <https://turbo.build/> e repo <https://github.com/vercel/turborepo>.
- **Redundâncias:** Sobrepõe-se a `uv` + `prek` + CI simples; o próprio `pyproject.toml` do `datalab` registra explicitamente a decisão de **não usar monorepo/workspaces**.
- **Viabilidade no `datalab`:** Redundante num repositório de pacote único (`src/datalab`) cujo CI já roda em segundos.
- **Veredito & recomendação prática:** **`Redundante`**.

#### 8.10 Supabase (`supabase`)
- **O que é & status 2026 / licença:** BaaS open-source sobre **PostgreSQL** (Auth, PostgREST, Realtime, Storage, `pgvector` e Analytics Buckets/Iceberg). Core **Apache-2.0**. Cloud Free (500 MB) **pausa automaticamente após 7 dias de inatividade**; Pro US$ 25/mês.
- **Evidências:** Docs <https://supabase.com/docs> e repo <https://github.com/supabase/supabase>. Self-host Docker (Kong + GoTrue + PostgREST + Realtime + Postgres) exige >=2 GB RAM livres (+ WSL2/Docker Desktop = 3–4 GB).
- **Redundâncias:** BaaS OLTP concorrente de `Firebase`/`Appwrite`, distante do fluxo OLAP `BigQuery` + `DuckDB`.
- **Viabilidade no `datalab`:** Incompatível com 8 GB RAM no self-host e a pausa de 7 dias do Free prejudica estudos esporádicos.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 8.11 Firebase (`firebase`)
- **O que é & status 2026 / licença:** BaaS proprietário do Google (Firestore, Auth, Hosting, Data Connect/SQL, App Hosting, Studio; Spark Free com cotas rígidas / Blaze pay-as-you-go). Backend **proprietário fechado** (SDKs Apache-2.0).
- **Evidências:** Docs <https://firebase.google.com/docs>, preços <https://firebase.google.com/pricing> e blog <https://firebase.blog/>. Emuladores locais exigem Java + Node (0,5–1,5 GB RAM) e Hosting grátis limita egress a 10 GB/mês (contra banda ilimitada na Cloudflare).
- **Redundâncias:** BaaS OLTP mobile/web sem função sobre BigQuery/DuckDB/Polars.
- **Viabilidade no `datalab`:** Nenhuma utilidade prática.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 8.12 Appwrite (`appwrite`)
- **O que é & status 2026 / licença:** BaaS open-source tudo-em-um (`v1.8`/`v2.0`, multi-DB, Auth, Functions, Appwrite Sites). Licença **BSD-3-Clause**.
- **Evidências:** Docs <https://appwrite.io/docs> e repo <https://github.com/appwrite/appwrite>. Self-host Docker requer **2–4 GB RAM** mínimos.
- **Redundâncias:** Redundante no trio BaaS (`Supabase`/`Firebase`/`Appwrite`) e superado por Cloudflare/GitHub Pages em sites estáticos.
- **Viabilidade no `datalab`:** Inviável localmente em 8 GB RAM e fora do escopo analítico.
- **Veredito & recomendação prática:** **`Redundante`**.

#### 8.13 MongoDB (`mongodb`)
- **O que é & status 2026 / licença:** Banco NoSQL orientado a documentos (`8.0–8.3/9.0`, TCMalloc, Atlas M0 Free 512 MB). **Licença SSPL** (*source-available*, não-OSI) / comercial.
- **Evidências:** Docs <https://www.mongodb.com/docs/> e Atlas <https://www.mongodb.com/products/platform/atlas-database>. WiredTiger reserva por padrão ~50% da RAM livre (~3,5 GB num notebook de 8 GB) e não é motor OLAP.
- **Redundâncias:** Para JSONs semi-estruturados analíticos, `DuckDB` (`read_json_auto`) e `BigQuery` (`STRUCT`/`ARRAY`/`JSON`) já atendem sem daemon.
- **Viabilidade no `datalab`:** Baixa — daemon pesado sem ganho analítico.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 8.14 Apache Kafka (`kafka`)
- **O que é & status 2026 / licença:** Plataforma distribuída de *event streaming* (`4.0–4.4`, ZooKeeper removido, modo **KRaft** obrigatório sobre Java 17+). Licença **Apache-2.0** (Confluent Cloud sem tier gratuito permanente).
- **Evidências:** Docs <https://kafka.apache.org/documentation/> e repo <https://github.com/apache/kafka>. Exige heap JVM + page cache (2–6+ GB RAM).
- **Redundâncias:** Streaming contínuo de eventos vs carga 100% batch do `datalab`.
- **Viabilidade no `datalab`:** Fisicamente inviável em laptop Windows 8 GB RAM e fora de escopo.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 8.15 RabbitMQ (`rabbitmq`)
- **O que é & status 2026 / licença:** Broker de mensageria AMQP (`4.0–4.4`, Erlang 27–29, Khepri Raft, AMQP 1.0 nativo). Licença **MPL-2.0** (CloudAMQP Little Lemur remove instâncias inativas após 2 meses).
- **Evidências:** Docs <https://www.rabbitmq.com/docs>, repo <https://github.com/rabbitmq/rabbitmq-server> e CloudAMQP <https://www.cloudamqp.com/plans.html>.
- **Redundâncias:** Sem microsserviços ou filas assíncronas no `datalab` (compute remoto já roda via Modal).
- **Viabilidade no `datalab`:** Desnecessário manter broker Erlang/Docker em 8 GB RAM.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 8.16 Trigger.dev (`trigger.dev`)
- **O que é & status 2026 / licença:** Plataforma code-first de background jobs/workflows duráveis **TypeScript-first** (`v4`, com extensão `@trigger.dev/python`). Licença **Apache-2.0**.
- **Evidências:** Docs <https://trigger.dev/docs> e repo <https://github.com/triggerdotdev/trigger.dev>. Self-host v4 exige PostgreSQL 16 + Redis 7 + Webapp/Worker com **6–8 GB RAM por nó**.
- **Redundâncias:** Superado no `datalab` pelo **Modal (`nuvem/`)** (Python nativo sem wrapper TypeScript, GPU sob demanda e US$ 30/mês grátis) + GitHub Actions.
- **Viabilidade no `datalab`:** Inviável localmente em 8 GB RAM e exige TypeScript.
- **Veredito & recomendação prática:** **`Descartar`**.

#### 8.17 Cloudflare (`cloudflare` ×2)
- **O que é & status 2026 / licença:** Rede global de borda e plataforma serverless *(duplicata `cloudflare` + `cloudflare` consolidada)*. Em 2025–2026, **Cloudflare Workers com Static Assets** tornou-se o caminho principal (com Pages em manutenção): **$0/mês com banda estática ilimitada**, deploy gratuito de **repositórios privados no GitHub** (3.000 min/mês Workers Builds, 20k arquivos, 25 MiB/arquivo), **Cloudflare R2** (10 GB grátis, 1M ops A, 10M ops B, **egress `$0`**) e **Cloudflare Zero Trust Access** (grátis até **50 usuários com hard cap**). SaaS proprietário (`wrangler`/`workerd` em **Apache-2.0**).
- **Evidências:** Docs <https://developers.cloudflare.com/workers/static-assets/>, <https://developers.cloudflare.com/pages/>, <https://developers.cloudflare.com/r2/pricing/> e <https://developers.cloudflare.com/cloudflare-one/policies/access/>. Comparado ao GCS Always Free (5 GB US-only, 1 GB egress), o R2 vence para compartilhar Parquets externos (enquanto o GCS segue melhor para carga direta co-localizada no BigQuery).
- **Redundâncias:** Supera diretamente `Sevalla` e `Hostinger` e resolve a limitação do GitHub Pages em repositório privado (onde GitHub Free exige repo público ou Pro $4/mês).
- **Viabilidade no `datalab`:** **Melhor ganho prático do Cluster 8** — **0 MB de RAM ou Node.js no laptop** (deploy 100% via `cloudflare/wrangler-action` no GitHub Actions após `mkdocs build --strict`).
- **Veredito & recomendação prática:** **`Opcional sob demanda`**. Se mantiver o repositório privado sem pagar GitHub Pro, publicar `site/` via **Cloudflare Workers Static Assets** (`wrangler.jsonc` apontando `assets.directory = "./site"`, sem JS) pelo GitHub Actions — opcionalmente protegido por **Zero Trust Access**; guardar **R2** para eventuais Parquets >1 MB compartilhados fora do BigQuery.

#### 8.18 Hostinger (`hostinger`)
- **O que é & status 2026 / licença:** Hospedagem compartilhada/Cloud/VPS KVM paga (hPanel, bot IA Kodee), sem tier gratuito permanente e com saltos de renovação de **+40% a +100%** após contratos de 24–48 meses. Serviço proprietário pago.
- **Evidências:** Site <https://www.hostinger.com/>. Fóruns (`r/VPS`, `r/Hostinger`) destacam a armadilha de renovação e limitações de automação.
- **Redundâncias:** Redundante frente a hospedagem estática gratuita (`GitHub Pages`/`Cloudflare`) e compute sob demanda (`Modal`/GCP).
- **Viabilidade no `datalab`:** Zero justificativa de custo.
- **Veredito & recomendação prática:** **`Redundante`**.

#### 8.19 NestJS Mau — "NestJS Cloud" (`nestjs cloud`)
- **O que é & status 2026 / licença:** PaaS comercial oficial do NestJS (`@nestjs/mau`, `nest deploy` na v12) para provisionar apps NestJS na **AWS** (**US$ 21–42/mês + conta AWS**), acompanhado pelo APM **NestJS Observe** (Free 300k eventos / Pro $29/mês). Serviços proprietários.
- **Evidências:** <https://mau.nestjs.com/>, <https://docs.nestjs.com/deployment>, <https://observe.nestjs.com/> e <https://www.npmjs.com/package/@nestjs/mau>.
- **Redundâncias:** Acoplado exclusivamente a NestJS + AWS.
- **Viabilidade no `datalab`:** Zero (sem NestJS, sem TS/Node e sem AWS).
- **Veredito & recomendação prática:** **`Descartar`**.

#### 8.20 Sevalla (`sevala`)
- **O que é & status 2026 / licença:** Spin-off PaaS oficial da **Kinsta** para apps/DBs/sites não-WordPress *(typo original `sevala` corrigido)*. Static Site Hosting gratuito (100 sites, 100 GB/mês banda, 600 min build) rodando **sobre a própria rede da Cloudflare**; apps/DBs pagos começam altos (~US$ 18/mês C1; Redis ~$34/mês). Serviço proprietário.
- **Evidências:** Site <https://sevalla.com/>, docs <https://docs.sevalla.com/> e <https://kinsta.com/>.
- **Redundâncias:** Diretamente redundante com `Cloudflare` (ir direto à Cloudflare entrega banda estática ilimitada + Zero Trust) e caro em compute frente a `Modal`/GCP.
- **Viabilidade no `datalab`:** Sem vantagem sobre Cloudflare direto ou GitHub Pages.
- **Veredito & recomendação prática:** **`Redundante`**.

#### 8.21 Stripe (`stripe`)
- **O que é & status 2026 / licença:** Infraestrutura global de pagamentos e assinaturas (cartões BR 3,99% + R$ 0,39; boleto R$ 3,45; **Pix 1,19%** via PaymentIntents). Serviço financeiro proprietário (SDK **MIT**).
- **Evidências:** Docs <https://docs.stripe.com/>, preços BR <https://stripe.com/br/pricing> e Pix <https://docs.stripe.com/payments/pix>.
- **Redundâncias:** Única ferramenta de pagamentos do cluster.
- **Viabilidade no `datalab`:** Nula — laboratório pessoal sem checkout nem cobrança.
- **Veredito & recomendação prática:** **`Descartar`**.

---

## 5. Roadmap prático recomendado para o `datalab`

!!! success "Adoções imediatas aplicadas"
    Os 4 itens classificados como **`Adotar agora`** já foram integrados seguindo esta arquitetura em camadas: `rapidfuzz>=3.14` no núcleo (`dependencies`), o grupo opcional `ml` (`scikit-learn>=1.8` e `lightgbm>=4.7`, sem `pandas`) em `[dependency-groups]` do `pyproject.toml`, e `scrapling` instalado isoladamente via `uv tool` (zero impacto no `.venv`).

Para colher o máximo valor das **144 ferramentas avaliadas** preservando o `.venv` enxuto, os **8 GB de RAM no Windows 11** e a segurança das credenciais GCP, a adoção deve seguir **cinco camadas estritamente separadas**:

### 5.1 Núcleo diário (`[project.dependencies]` no `pyproject.toml`)

- **Manter o núcleo atual (já incluindo `rapidfuzz>=3.14` para reconciliação de municípios, escolas e órgãos públicos brasileiros):** `google-cloud-bigquery[bqstorage]`, `google-auth`, `duckdb>=1.5`, `polars>=1.44`, `pyarrow`, `rapidfuzz>=3.14`, `tzdata` (Win), `pydantic`, `pydantic-settings`, além de `dev` (`pytest`, `ruff`, `sqruff`, `prek`, `marimo[sql]`) e `docs` (`mkdocs<2`, `mkdocs-material`, `mkdocs-marimo`, `mkdocstrings[python]`, `mkdocs-git-revision-date-localized-plugin`, `mkdocs-glightbox`, `mkdocs-llmstxt`).
- **Recursos já disponíveis com ZERO instalação nova (via DuckDB 1.5):**
  - Ler Parquet direto do Hugging Face: `SELECT * FROM 'hf://datasets/<org>/<dataset>/**/*.parquet' LIMIT 100;`
  - Grafos analíticos em disco (substituindo o arquivado `KùzuDB`): extensão **`DuckPGQ`** (`SQL/PGQ`);
  - Busca vetorial local sobre embeddings gerados no Modal: extensão **`VSS`**;
  - Tabelas abertas BigLake/GCS: extensão **`iceberg`** (`INSTALL iceberg; LOAD iceberg;`);
  - SAST adicional em Python sem instalar `SonarQube`: opcionalmente habilitar a família `S` (`flake8-bandit`) em `[tool.ruff.lint]` no `pyproject.toml`.

### 5.2 Grupos opcionais em `[dependency-groups]` (ativados só quando usados)

Nunca incluir estas dependências no `uv sync` padrão; ativar apenas sob demanda com `uv sync --group <nome>` ou `uv run --group <nome> marimo edit`:

```toml
[dependency-groups]
# Adotar agora ao iniciar a trilha de ML tabular (zero pandas — Narwhals + Polars nativo)
ml = [
    "scikit-learn>=1.8",
    "lightgbm>=4.7",
]

# Criar sob demanda quando abrir cada trilha específica:
# grafos = ["networkx>=3.5"]
# nlp = ["spacy>=3.8.14"]
# ai = ["google-genai", "pydantic-ai-slim[google]"]  # ou "instructor"
# api = ["fastapi[standard]"]
```

*(Para uso episódico sem sequer editar o `pyproject.toml`, preferir `uv run --with <pacote> ...`, como `optuna`, `shap`, `evidently`, `rapidocr-onnxruntime`, `inspect-ai`, `deepeval` ou `llama-index-core`.)*

### 5.3 CLIs isoladas fora do `.venv` (`uv tool` / `uvx` / `winget`)

Mantêm **0 bytes no `.venv`** e **0 MB de RAM em idle**:

| Ferramenta | Comando isolado | Quando acionar |
|---|---|---|
| **`Scrapling`** *(Adotar agora)* | `uv tool install "scrapling[all]"` (ou via skill global `scrapling-official`) | Coletar tabelas/JSON de portais `.gov.br` fora da `basedosdados` (sempre começar por `Fetcher` / `curl_cffi`). |
| **`LLM CLI`** *(Opcional)* | `uv tool install llm` + `llm install llm-gemini` / `llm-openrouter` | Consultas rápidas no PowerShell com histórico automático em SQLite consultável pelo DuckDB. |
| **`MarkItDown`** *(Opcional)* | `uvx markitdown dicionario.xlsx` | Converter arquivos Office (`.xlsx`, `.docx`, `.pptx`) e HTML para Markdown em CPU pura. |
| **`Optuna Dashboard`** *(Opcional)* | `uvx optuna-dashboard sqlite:///data/optuna.db` | Inspecionar estudos de hiperparâmetros sem poluir o ambiente do projeto. |
| **`FFmpeg` / `DeepFilterNet3`** *(Opcional)* | `winget install "FFmpeg (Essentials Build)"` / binário `deep-filter.exe` | Apenas se surgir estudo com arquivos de áudio/vídeo. |

### 5.4 Offload remoto em GPU no Modal (`nuvem/*.py`)

Manter `modal` fora do `.venv` (`uv tool install modal`) e centralizar **100% das cargas com `torch`, CUDA ou modelos pesados** em scripts `nuvem/` (devolvendo apenas Parquet/Markdown leves para DuckDB/Polars local):

- **ML & Tuning pesado:** `XGBoost` (`device="cuda"`), buscas massivas de `Optuna` e `SHAP` em tabelas grandes.
- **Documentos & OCR pesado:** `Docling` (`Granite-Docling-258M` + `TableFormer`) para PDFs complexos do INEP/IBGE/DOU e `PaddleOCR 3.0` (`PP-StructureV3`) em lotes escaneados.
- **NLP & Embeddings PT-BR:** `SentenceTransformer` + `bge-m3` (FP16 em GPU T4), `GLiNER2` (`fastino/gliner2-multi-v1`) e `BERTimbau` / sucessores ModernBERT-PT (`moBERTo`, `NorBERTo`, `Albertina`).
- **Áudio em lote (se houver):** `faster-whisper` (`large-v3-turbo`) e `WhisperX` (`pyannote` 4.0) — ou, sem GPU, **Google Speech-to-Text v2 (`Chirp 3`, Dynamic Batch)** via GCP/ADC.
- **Agentes com execução de código & pesquisa LLM:** sandbox remoto Modal para `smolagents` (`CodeAgent`) e estudos pontuais de `nanochat`.

### 5.5 Site estático, visualização client-side e CI/CD

- **Visualização com 0 bytes no `.venv`:** manter **Mermaid.js** (já ativo) para diagramas; usar **`Altair`/`Plotly`** em notebooks `marimo` reativos/WASM; e carregar **`Apache ECharts 6`** ou **`graphology` + `sigma.js`** via ESM/CDN (`mo.ui.anywidget` ou HTML estático em `site_docs/`) para gráficos editoriais densos ou redes com milhares de nós.
- **Publicação gratuita com repositório privado (upgrade opcional de CI):** caso o repositório permaneça **privado** no GitHub Free (onde GitHub Pages exige plano Pro), adicionar um workflow no GitHub Actions com `cloudflare/wrangler-action` publicando `./site` em **Cloudflare Workers Static Assets** (`$0/mês`, banda ilimitada, **zero Node.js local**), opcionalmente protegido por **Cloudflare Zero Trust Access** (até 50 usuários grátis). Se precisar distribuir arquivos Parquet > 1 MB para leitura externa em DuckDB/WASM, utilizar **Cloudflare R2** (10 GB grátis, egress `$0`).
- **Checklist permanente de bloqueio (não instalar nos laptops de 8 GB):** qualquer pilha Docker multi-container (`Dify`, `Firecrawl`, `Langfuse` v3 self-host, `Sentry` self-host, `Appwrite`, `Supabase`, `Trigger.dev`, `NemoClaw`), servidores JVM/Erlang (`Apache Spark`, `Neo4j`, `Kafka`, `RabbitMQ`, `SonarQube Server`/`IDE`), ferramentas com incidentes críticos de segurança/EOL (`LiteLLM`, `OpenClaw`, `Flowise`, `KùzuDB`, `Demucs`) e dependências **AGPL-3.0** acopladas ao código versionado (`PyMuPDF`, `Skyvern`, `OpenViking`, `MiroFish`, `Heretic`, `MoneyPrinterV2`).
