"""Testes da publicacao estatica (MkDocs + Material + marimo) e travas de seguranca."""

from __future__ import annotations

import html
import importlib.util
import os
import re
import subprocess
import sys
import urllib.parse
from types import SimpleNamespace

import pytest

from datalab import mkdocs_hooks
from datalab.config import raiz_do_projeto


def test_validar_docs_dir_rejeita_pasta_docs_privada_e_ancestrais(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "sub").mkdir()
    (tmp_path / "site_docs").mkdir()

    for proibido in [tmp_path / "docs", tmp_path / "docs" / "sub", "docs", ".", tmp_path]:
        with pytest.raises(ValueError, match="docs/"):
            mkdocs_hooks._validar_docs_dir_seguro(proibido, raiz=tmp_path)

    mkdocs_hooks._validar_docs_dir_seguro(tmp_path / "site_docs", raiz=tmp_path)
    mkdocs_hooks._validar_docs_dir_seguro("site_docs", raiz=tmp_path)


def test_validar_snippets_seguro_rejeita_raiz_e_pastas_restritas(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "sql").mkdir()
    (tmp_path / "catalogo").mkdir()

    for cfg_ruim in [
        {"base_path": ["."], "restrict_base_path": True},
        {"base_path": ["docs"], "restrict_base_path": True},
        {"base_path": [".secrets"], "restrict_base_path": True},
        {"base_path": ["__marimo__"], "restrict_base_path": True},
        {"base_path": [".."], "restrict_base_path": True},
        {"base_path": ["sql"], "restrict_base_path": False},
    ]:
        fake_cfg = SimpleNamespace(mdx_configs={"pymdownx.snippets": cfg_ruim})
        with pytest.raises(ValueError, match=r"pymdownx\.snippets"):
            mkdocs_hooks._validar_snippets_seguro(fake_cfg, raiz=tmp_path)

    fake_ok = SimpleNamespace(
        mdx_configs={
            "pymdownx.snippets": {
                "base_path": ["sql", "catalogo"],
                "restrict_base_path": True,
            }
        }
    )
    mkdocs_hooks._validar_snippets_seguro(fake_ok, raiz=tmp_path)


@pytest.mark.parametrize(
    "fake_cfg",
    [
        SimpleNamespace(mdx_configs={"pymdownx.snippets": {}}, markdown_extensions=[]),
        SimpleNamespace(
            mdx_configs={"pymdownx.snippets": {"restrict_base_path": True}},
            markdown_extensions=["pymdownx.snippets"],
        ),
        SimpleNamespace(
            mdx_configs={"pymdownx.snippets": {"base_path": []}},
            markdown_extensions=["pymdownx.snippets"],
        ),
        SimpleNamespace(
            mdx_configs={"pymdownx.snippets": {"base_path": None}},
            markdown_extensions=["pymdownx.snippets"],
        ),
        SimpleNamespace(
            mdx_configs={"pymdownx.snippets": {"base_path": ""}},
            markdown_extensions=["pymdownx.snippets"],
        ),
        SimpleNamespace(mdx_configs={"pymdownx.snippets": None}, markdown_extensions=[]),
        SimpleNamespace(mdx_configs={}, markdown_extensions=["pymdownx.snippets"]),
        SimpleNamespace(mdx_configs={}, markdown_extensions=[{"pymdownx.snippets": None}]),
        SimpleNamespace(mdx_configs={}, markdown_extensions=[{"pymdownx.snippets": {}}]),
    ],
)
def test_validar_snippets_seguro_falha_fechado_sem_base_path(tmp_path, fake_cfg):
    with pytest.raises(ValueError, match=r"pymdownx\.snippets"):
        mkdocs_hooks._validar_snippets_seguro(fake_cfg, raiz=tmp_path)


def test_validar_snippets_seguro_ignora_quando_extensao_desativada(tmp_path):
    fake_sem_snippets = SimpleNamespace(
        mdx_configs={}, markdown_extensions=["tables", "admonition"]
    )
    mkdocs_hooks._validar_snippets_seguro(fake_sem_snippets, raiz=tmp_path)


def test_snippets_config_real_bloqueia_docs_e_env():
    markdown = pytest.importorskip("markdown")
    snippets_mod = pytest.importorskip("pymdownx.snippets")

    md = markdown.Markdown(
        extensions=["pymdownx.snippets"],
        extension_configs={
            "pymdownx.snippets": {
                "base_path": ["sql", "catalogo"],
                "check_paths": True,
                "restrict_base_path": True,
            }
        },
    )
    for proibido in ["docs/APIs.txt", "../docs/APIs.txt", ".env", "../.env"]:
        with pytest.raises(snippets_mod.SnippetMissingError):
            md.convert(f'--8<-- "{proibido}"')

    assert "br_inep_ideb" in md.convert('--8<-- "ideb_por_uf.sql"')


def test_desembrulhar_ilhas_de_paragrafo_remove_p_invalido():
    html_quebrado = (
        "<p>Intro</p>"
        "<p><marimo-island data-app-id=main><marimo-cell-output><div>ok</div>"
        "</marimo-cell-output></marimo-island></p>"
        "<p>Fim</p>"
    )
    corrigido = mkdocs_hooks._desembrulhar_ilhas_de_paragrafo(html_quebrado)
    assert "<p><marimo-island" not in corrigido
    assert "</marimo-island></p>" not in corrigido
    assert "<p>Intro</p><marimo-island" in corrigido
    assert "</marimo-island><p>Fim</p>" in corrigido


def test_marimo_file_directive_bloqueia_traversal_para_docs_e_env():
    pytest.importorskip("mkdocs_marimo")
    from mkdocs_marimo.plugin import MarimoPlugin

    mkdocs_hooks._patch_marimo_file_directive()
    plugin = MarimoPlugin()
    raiz = raiz_do_projeto()
    pagina_fake = SimpleNamespace(
        file=SimpleNamespace(abs_src_path=str(raiz / "site_docs" / "index.md"))
    )

    for caminho in ["../docs/guide.md", "../docs/APIs.txt", "../.env"]:
        with pytest.raises(ValueError, match=r"(nao permitido|nao pode ser embutido)"):
            plugin.resolve_marimo_file_path(caminho, pagina_fake, str(raiz / "site_docs"))


@pytest.mark.parametrize(
    "caminho_proibido",
    [
        "",
        "   ",
        "docs/APIs.txt",
        "docs/client_secret_123.json",
        "docs/guide.md",
        ".env",
        ".env.local",
        ".modal.toml",
        ".claude/settings.local.json",
        ".secrets/token.json",
        ".obsidian/workspace.json",
        "data/datalab.duckdb",
        "notebooks/00_comeco.py",
        "src/datalab/gcp.py",
        "notebooks/publicos/client_secret.py",
        "notebooks/publicos/credentials.py",
        "notebooks/publicos/chave.pem",
        "notebooks/publicos/.modal.toml",
        "notebooks/publicos/teste.duckdb",
        "notebooks/publicos/teste.duckdb.wal",
        "notebooks/publicos/__marimo__/session.json",
        "site_docs/.obsidian/workspace.json",
        "../fora_do_repo.py",
    ],
)
def test_resolver_caminho_embed_bloqueia_sensiveis_e_traversal(tmp_path, caminho_proibido):
    (tmp_path / "docs").mkdir(exist_ok=True)
    (tmp_path / "docs" / "APIs.txt").write_text("segredo", encoding="utf-8")
    (tmp_path / "docs" / "client_secret_123.json").write_text("{}", encoding="utf-8")
    (tmp_path / "docs" / "guide.md").write_text("# guia", encoding="utf-8")
    (tmp_path / ".env").write_text("SECRET=1", encoding="utf-8")
    (tmp_path / ".env.local").write_text("SECRET=1", encoding="utf-8")
    (tmp_path / ".modal.toml").write_text("token_secret = 'x'", encoding="utf-8")
    (tmp_path / ".claude").mkdir(exist_ok=True)
    (tmp_path / ".claude" / "settings.local.json").write_text("{}", encoding="utf-8")
    (tmp_path / ".secrets").mkdir(exist_ok=True)
    (tmp_path / ".secrets" / "token.json").write_text("{}", encoding="utf-8")
    (tmp_path / ".obsidian").mkdir(exist_ok=True)
    (tmp_path / ".obsidian" / "workspace.json").write_text("{}", encoding="utf-8")
    (tmp_path / "data").mkdir(exist_ok=True)
    (tmp_path / "data" / "datalab.duckdb").write_text("", encoding="utf-8")
    (tmp_path / "src" / "datalab").mkdir(parents=True, exist_ok=True)
    (tmp_path / "src" / "datalab" / "gcp.py").write_text("", encoding="utf-8")
    (tmp_path / "notebooks" / "publicos" / "__marimo__").mkdir(parents=True, exist_ok=True)
    (tmp_path / "notebooks" / "00_comeco.py").write_text("", encoding="utf-8")
    (tmp_path / "notebooks" / "publicos" / "client_secret.py").write_text("", encoding="utf-8")
    (tmp_path / "notebooks" / "publicos" / "credentials.py").write_text("", encoding="utf-8")
    (tmp_path / "notebooks" / "publicos" / "chave.pem").write_text("", encoding="utf-8")
    (tmp_path / "notebooks" / "publicos" / ".modal.toml").write_text("", encoding="utf-8")
    (tmp_path / "notebooks" / "publicos" / "teste.duckdb").write_text("", encoding="utf-8")
    (tmp_path / "notebooks" / "publicos" / "teste.duckdb.wal").write_text("", encoding="utf-8")
    (tmp_path / "notebooks" / "publicos" / "__marimo__" / "session.json").write_text(
        "{}", encoding="utf-8"
    )
    (tmp_path / "site_docs" / ".obsidian").mkdir(parents=True, exist_ok=True)
    (tmp_path / "site_docs" / ".obsidian" / "workspace.json").write_text("{}", encoding="utf-8")

    with pytest.raises(ValueError, match=r"(File path|nao permitido|nao pode ser embutido)"):
        mkdocs_hooks._resolver_caminho_embed_seguro(caminho_proibido, raiz=tmp_path)


def test_resolver_caminho_embed_aceita_pastas_publicas_e_rejeita_inexistente(tmp_path):
    alvo_nb = tmp_path / "notebooks" / "publicos" / "demo.py"
    alvo_nb.parent.mkdir(parents=True)
    alvo_nb.write_text("import marimo\n", encoding="utf-8")

    alvo_site = tmp_path / "site_docs" / "estudos" / "demo.py"
    alvo_site.parent.mkdir(parents=True)
    alvo_site.write_text("import marimo\n", encoding="utf-8")

    assert (
        mkdocs_hooks._resolver_caminho_embed_seguro("notebooks/publicos/demo.py", raiz=tmp_path)
        == alvo_nb.resolve()
    )
    assert (
        mkdocs_hooks._resolver_caminho_embed_seguro("site_docs/estudos/demo.py", raiz=tmp_path)
        == alvo_site.resolve()
    )

    with pytest.raises(ValueError, match="File not found"):
        mkdocs_hooks._resolver_caminho_embed_seguro(
            "notebooks/publicos/nao_existe.py", raiz=tmp_path
        )


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        (True, True),
        (False, False),
        ("true", True),
        ("TRUE", True),
        ("false", False),
        ("False", False),
    ],
)
def test_coercionar_show_source(entrada, esperado):
    assert mkdocs_hooks._coercionar_show_source(entrada) is esperado


def test_coercionar_show_source_rejeita_invalido():
    with pytest.raises(ValueError, match="show_source"):
        mkdocs_hooks._coercionar_show_source("talvez")


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        ("medium", "medium"),
        ("full", "full"),
        ("compact", "compact"),
        ("normal", "normal"),
        ("columns", "columns"),
        ("wide", "medium"),
        ("WIDE", "medium"),
    ],
)
def test_coercionar_app_width(entrada, esperado):
    assert mkdocs_hooks._coercionar_app_width(entrada) == esperado


def test_coercionar_app_width_rejeita_invalido():
    with pytest.raises(ValueError, match="app_width"):
        mkdocs_hooks._coercionar_app_width("enorme")


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        ("```python\nimport marimo as mo\nmo.md('ok')\n```", "import marimo as mo\nmo.md('ok')"),
        ("```py\n    x = 1\n    y = x + 2\n```", "x = 1\ny = x + 2"),
        (
            "````python\ntexto = '''\n```sql\nSELECT 1\n```\n'''\n````",
            "texto = '''\n```sql\nSELECT 1\n```\n'''",
        ),
        ("    x = 1\n    if x:\n        y = 2\n", "x = 1\nif x:\n    y = 2"),
        ("```python\n```", ""),
        ("```python\n\n```", ""),
        ("", ""),
        (None, ""),
        ("```python\nx = 1\ny = 123", "```python\nx = 1\ny = 123"),
        ("````python\nx = 123\n```", "````python\nx = 123\n```"),
    ],
)
def test_extrair_codigo_bloco_embed_trata_cercas_com_seguranca(entrada, esperado):
    assert mkdocs_hooks._extrair_codigo_bloco_embed(entrada) == esperado


def test_preparar_codigo_para_marimo_app_escapa_percentual():
    codigo = 'mo.md(f"100% -> {x:.1f}%")'
    preparado = mkdocs_hooks._preparar_codigo_para_marimo_app(codigo)
    assert preparado == 'mo.md(f"100%25 -> {x:.1f}%25")'
    assert urllib.parse.unquote(preparado) == codigo


def test_limpar_cabecalho_ilhas_preserva_so_paginas_com_marimo_island():
    cabecalho = '<script src="https://cdn.jsdelivr.net/npm/@marimo-team/islands@0.24.0"></script>'
    pagina_markdown = f"<html><head><title>Doc</title>{cabecalho}\n</head><body>Oi</body></html>"
    pagina_com_tags_extras = (
        f"<html><head><title>Doc</title>{cabecalho}\n"
        '<meta name="custom" content="1">\n'
        '<link rel="stylesheet" href="extra.css">\n'
        "</head><body>Oi</body></html>"
    )
    pagina_sem_quebra = (
        f'<html><head>{cabecalho}<link rel="stylesheet" href="extra.css"></head></html>'
    )
    pagina_ilha = (
        f"<html><head><title>Ilha</title>{cabecalho}\n</head>"
        "<body><marimo-island data-app-id='main'></marimo-island></body></html>"
    )

    limpa = mkdocs_hooks._limpar_cabecalho_ilhas_sem_uso(pagina_markdown, cabecalho)
    assert "@marimo-team/islands" not in limpa
    assert "</head>" in limpa

    limpa_com_tags = mkdocs_hooks._limpar_cabecalho_ilhas_sem_uso(pagina_com_tags_extras, cabecalho)
    assert "@marimo-team/islands" not in limpa_com_tags
    assert '<meta name="custom" content="1">' in limpa_com_tags
    assert '<link rel="stylesheet" href="extra.css">' in limpa_com_tags
    assert "</head>" in limpa_com_tags

    limpa_sem_quebra = mkdocs_hooks._limpar_cabecalho_ilhas_sem_uso(pagina_sem_quebra, cabecalho)
    assert "@marimo-team/islands" not in limpa_sem_quebra
    assert '<link rel="stylesheet" href="extra.css"></head>' in limpa_sem_quebra

    preservada = mkdocs_hooks._limpar_cabecalho_ilhas_sem_uso(pagina_ilha, cabecalho)
    assert preservada == pagina_ilha


def test_patch_marimo_embed_file_utf8_e_booleano_yaml():
    pytest.importorskip("mkdocs_marimo")
    markdown = pytest.importorskip("markdown")
    from mkdocs_marimo.blocks import MarimoBlocksExtension

    mkdocs_hooks._patch_marimo_embed_file()

    md_com_fonte = markdown.Markdown(extensions=[MarimoBlocksExtension()])
    html_com_fonte = md_com_fonte.convert(
        "/// marimo-embed-file\n"
        "    filepath: notebooks/publicos/simulador_custo_bq.py\n"
        "    mode: read\n"
        "    show_source: true\n"
        "///\n"
    )
    assert "<iframe " in html_com_fonte
    assert "https://marimo.app/?code=" in html_com_fonte
    assert "<details>" in html_com_fonte
    assert "Simulador de leitura no BigQuery" in html_com_fonte
    assert "medições" in html_com_fonte
    assert "Ã§" not in html_com_fonte

    md_sem_fonte = markdown.Markdown(extensions=[MarimoBlocksExtension()])
    html_sem_fonte = md_sem_fonte.convert(
        "/// marimo-embed-file\n"
        "    filepath: notebooks/publicos/simulador_custo_bq.py\n"
        "    mode: read\n"
        "    show_source: false\n"
        "///\n"
    )
    assert "<iframe " in html_sem_fonte
    assert "<details>" not in html_sem_fonte


def test_mkdocs_build_strict_completo_em_cp1252_e_sem_vazamento(tmp_path):
    pytest.importorskip("mkdocs")
    pytest.importorskip("mkdocs_marimo")

    raiz = raiz_do_projeto()
    site_saida = tmp_path / "site"
    env = {**os.environ, "PYTHONUTF8": "0", "NO_MKDOCS_2_WARNING": "1"}

    res = subprocess.run(
        [
            sys.executable,
            "-m",
            "mkdocs",
            "build",
            "--strict",
            "-f",
            str(raiz / "mkdocs.yml"),
            "-d",
            str(site_saida),
        ],
        cwd=raiz,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, (
        f"mkdocs build falhou:\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
    )

    # Nenhum arquivo local/sensivel de docs/ ou da raiz pode aparecer no artefato publicado.
    arquivos_site = [p.relative_to(site_saida).as_posix().lower() for p in site_saida.rglob("*")]
    padroes_proibidos = (
        "apis.txt",
        "client_secret",
        ".env",
        ".modal.toml",
        ".obsidian",
        "credentials",
        ".duckdb",
    )
    vazados = [a for a in arquivos_site if any(p in a for p in padroes_proibidos)]
    assert vazados == [], f"Arquivos sensiveis encontrados no build: {vazados}"

    # Pagina inicial: Markdown puro, Mermaid ativo, sem payload CDN de ilhas marimo.
    index_html = (site_saida / "index.html").read_text(encoding="utf-8")
    assert 'class="mermaid"' in index_html
    assert "@marimo-team/islands" not in index_html
    assert "marimo-theme.js" in index_html

    # Pagina de ilhas marimo: contem runtime CDN, outputs pre-renderizados e ilhas fora de <p>.
    sim_html = (site_saida / "estudos" / "simulador-custo-bigquery" / "index.html").read_text(
        encoding="utf-8"
    )
    assert "@marimo-team/islands" in sim_html
    assert len(re.findall(r"<marimo-island\b", sim_html)) == 2
    assert not re.search(r"<p>\s*<marimo-island\b", sim_html)
    assert "marimo-slider" in sim_html
    assert "Estimativa calculada" in sim_html

    # Playground embarcado: 2 iframes marimo.app, PT-BR sem mojibake e codigo Python valido.
    pg_html = (site_saida / "estudos" / "playground-marimo" / "index.html").read_text(
        encoding="utf-8"
    )
    assert "@marimo-team/islands" not in pg_html
    iframe_srcs = re.findall(r'<iframe\b[^>]*class="marimo-embed"[^>]*src="([^"]+)"', pg_html)
    assert len(iframe_srcs) == 2
    assert "/// marimo-embed" not in pg_html
    assert "Código-fonte: notebooks/publicos/simulador_custo_bq.py" in pg_html
    assert 'class="language-python highlight"' in pg_html
    assert 'class="language-text highlight"' not in pg_html
    assert "medições" in pg_html
    assert "Ã§" not in pg_html
    assert "Ã£" not in pg_html

    # Todo notebook embutido em iframe marimo.app precisa usar width valido, escapar `%`
    # corretamente para /e (decodeURIComponent duplo) e executar limpo em app.run().
    for indice, src in enumerate(iframe_srcs):
        params = urllib.parse.parse_qs(urllib.parse.urlparse(html.unescape(src)).query)
        codigo_bruto_marimo_app = params["code"][0]
        assert not re.search(r"%(?![0-9A-Fa-f]{2})", codigo_bruto_marimo_app), (
            f"Iframe {indice} contem '%' nao escapado que quebra marimo.app/e"
        )
        codigo_iframe = urllib.parse.unquote(codigo_bruto_marimo_app)
        assert 'width="wide"' not in codigo_iframe
        arquivo_nb = tmp_path / f"iframe_{indice}.py"
        arquivo_nb.write_text(codigo_iframe, encoding="utf-8")
        spec = importlib.util.spec_from_file_location(f"iframe_nb_{indice}", arquivo_nb)
        assert spec is not None
        assert spec.loader is not None
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        saidas, _definicoes = modulo.app.run()
        assert len(saidas) >= 2

    # Inclusoes automaticas de SQL e catalogo de favoritos (sem duplicacao manual).
    sql_html = (site_saida / "apontamentos" / "consultas-sql" / "index.html").read_text(
        encoding="utf-8"
    )
    assert "br_inep_ideb" in sql_html
    assert "br_inep_censo_escolar" in sql_html
    assert "--8<--" not in sql_html

    fav_html = (site_saida / "referencia" / "favoritos" / "index.html").read_text(encoding="utf-8")
    assert "br_abrinq_oca" in fav_html
    assert "br_inep_enem" in fav_html
    assert "--8<--" not in fav_html
