---
tags:
  - mkdocs
  - marimo
  - github-pages
  - apontamentos
---

# Como publicar estudos e notebooks

Este site usa **MkDocs 1.6** + **Material for MkDocs** + plugin **`mkdocs-marimo`**, com deploy automático no **GitHub Pages** via GitHub Actions (`.github/workflows/pages.yml`).

## 1. Visualizar localmente antes de publicar

As dependências do site ficam isoladas no grupo opcional `docs` do `pyproject.toml` para manter o `uv sync` padrão leve em máquinas de 8 GB de RAM:

```powershell
# Instalar uma vez por máquina (ou sempre que atualizar o uv.lock)
uv sync --group docs

# Servidor local com recarga automática em http://127.0.0.1:8000/datalab/
uv run --group docs mkdocs serve

# Validar o build completo sem avisos (mesma checagem do GitHub Actions)
uv run --group docs mkdocs build --strict
```

## 2. Onde criar novos textos e estudos

Escreva sempre dentro de **`site_docs/`** e registre a página em `nav:` no [`mkdocs.yml`](https://github.com/Vitor-rs/datalab/blob/main/mkdocs.yml).

!!! danger "Nunca use `docs/` como origem do site"
    A pasta `docs/` possui `docs/*` no `.gitignore` (exceto `!docs/guide.md`) porque guarda arquivos locais sensíveis (chaves, credenciais, capturas). Por segurança:

    1. `mkdocs.yml` fixa `docs_dir: site_docs` (nunca `docs/` nem `.`) e restringe `pymdownx.snippets` apenas a `sql/` e `catalogo/`.
    2. `src/datalab/mkdocs_hooks.py` aborta o build se `docs_dir` apontar para `docs/` ou `.`, exige `base_path` explícito e seguro em `pymdownx.snippets` (falhando fechado se omitido ou vazio) e confina `!marimo_file` e `marimo-embed-file` a uma lista explícita de pastas públicas (`notebooks/publicos/` e `site_docs/`), bloqueando `docs/`, `.`, `.env`, `.secrets/`, `.modal.toml` e outros arquivos sensíveis.
    3. A pasta gerada `site/` fica no `.gitignore` e só é publicada pelo GitHub Actions a partir de arquivos versionados no Git.

## 3. Como integrar notebooks marimo (3 caminhos)

Escolha o formato conforme o notebook depende ou não do BigQuery:

=== "Ilhas inline (`{marimo}`)"

    Ideal para apontamentos com pequenas simulações interativas no meio do texto (como o [Simulador de custo BigQuery](../estudos/simulador-custo-bigquery.md)).

    ````markdown
    ```python {marimo}
    import marimo as mo
    valor = mo.ui.slider(1, 10, value=4, label="Fator")
    valor
    ```

    ```python {marimo}
    mo.md(f"Resultado: **{valor.value * 10}**")
    ```
    ````

    - Executa localmente no `mkdocs build` para pré-renderizar o resultado inicial e hidrata no navegador via Pyodide (WASM).
    - **Não coloque chamadas de BigQuery** (`q()`, `custo()`) dentro de blocos `{marimo}`: o runner do GitHub Actions não tem ADC.

=== "Playground embarcado (`marimo-embed` / `marimo-embed-file`)"

    Ideal para embutir um notebook `.py` **autocontido** (sem BigQuery) salvo em `notebooks/publicos/`:

    ```markdown
    /// marimo-embed-file
        filepath: notebooks/publicos/simulador_custo_bq.py
        height: 520px
        mode: read
        show_source: true
    ///
    ```

    - Gera um `<iframe>` do `marimo.app` em WASM sem executar Python no build.
    - Use `mode: read` ou `mode: edit` (não use `run`).

=== "Notebooks com BigQuery (`notebooks/*.py`)"

    Para análises reais sobre o BigQuery (como `notebooks/00_comeco.py` e `notebooks/primeira_infancia.py`), o notebook roda **no seu PC com ADC**, nunca no CI nem no navegador. Há três formas limpas de publicar o resultado:

    1. **Snapshot HTML estático local** (~40–200 KB, cabe com folga no limite de 1 MB do `prek`):
       ```powershell
       uv run marimo export html notebooks/meu_estudo.py -o site_docs/relatorios/meu_estudo.html
       ```
       Depois linke ou embuta o HTML na página Markdown (`<iframe src="../relatorios/meu_estudo.html" ...></iframe>`).
    2. **Recorte agregado + notebook WASM (recomendado para interatividade):** agregue no BigQuery, salve um resumo pequeno (ex.: CSV/JSON de dezenas de KB) em `site_docs/dados/` e crie um notebook autocontido em `notebooks/publicos/` que lê apenas esse recorte.
    3. **Artigo Markdown legível e buscável:**
       ```powershell
       uv run marimo export md notebooks/meu_estudo.py -o site_docs/estudos/meu_estudo.md
       ```
       Revise e publique como texto/código pesquisável pelo motor de busca do Material.

## 4. Ativar o GitHub Pages no repositório

O workflow [`.github/workflows/pages.yml`](https://github.com/Vitor-rs/datalab/blob/main/.github/workflows/pages.yml) usa deploy nativo por artefato (`actions/deploy-pages`), **sem criar branch `gh-pages`**.

Para ativar na primeira vez:

1. No GitHub, abra **Settings → Pages**.
2. Em **Build and deployment → Source**, selecione **GitHub Actions**.
3. Envie o commit para `main` (ou dispare manualmente em **Actions → Publicar site no GitHub Pages → Run workflow**).

!!! warning "Repositório privado no GitHub"
    O repositório `Vitor-rs/datalab` está configurado como **privado**. No plano **GitHub Free**, o GitHub Pages exige repositório **público** (repositórios privados só têm Pages em planos **GitHub Pro / Team / Enterprise**).

    Antes de eventualmente tornar o repositório público, revise os arquivos rastreados (`git ls-files`) e confirme que nenhuma credencial ou dado sensível entrou no histórico do Git.

## 5. Nota sobre o ciclo de vida do MkDocs / Material

O `pyproject.toml` trava `mkdocs>=1.6,<2` porque o **MkDocs 2.0** removeu o sistema de plugins 1.x e quebrou a compatibilidade com o **Material for MkDocs** e o **`mkdocs-marimo`**.

A linha **Material for MkDocs 9.x** recebe correções críticas e atualizações de segurança até **5 de maio de 2027**. O sucessor oficial mantido pelo mesmo time é o **[Zensical](https://zensical.org/)**, projetado para ler o mesmo `mkdocs.yml` quando houver suporte equivalente aos plugins.
