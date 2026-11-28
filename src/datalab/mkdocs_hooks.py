"""Ganchos do MkDocs para seguranca e integracao limpa com `mkdocs-marimo`.

Resolve nove pontos concretos observados em `mkdocs-marimo==0.2.1` + Material for MkDocs
+ `marimo.app` no Windows 11 e neste repositorio:

1. Trava contra apontar `docs_dir` para `docs/`, subpasta de `docs/` ou qualquer
   ancestral que contenha `docs/` (como a raiz `.`), protegendo arquivos locais
   sensiveis ignorados pelo Git (`docs/APIs.txt`, `docs/client_secret_*.json`).
2. Trava fail-closed em `pymdownx.snippets` para exigir `base_path` explicito e
   impedir `base_path: ["."]` ou pastas sensiveis (evitando vazamento via
   `--8<-- "docs/APIs.txt"` ou `--8<-- ".env"`).
3. Confinamento de `!marimo_file` e `marimo-embed-file` por allowlist de subpastas
   publicas (`notebooks/publicos/` e `site_docs/`), bloqueio de arquivos/diretorios
   sensiveis e leitura UTF-8 (`utf-8-sig`) no Windows sob `cp1252`.
4. `MarimoEmbedFileBlock` aceita booleano YAML em `show_source` (`true`/`false`) e
   destaca o codigo Python via Pygments (`language-python`) em vez de `language-text`.
5. `MarimoEmbedBlock` corrige `app_width` (upstream usa padrao `"wide"`, que quebra no
   `marimo.app` com `msgspec.ValidationError: Invalid enum value 'wide'`), remove cercas
   Markdown de forma segura e escapa `%` para `%25` nos URLs `marimo.app/?code=...`
   (o endpoint `/e` faz `decodeURIComponent` duas vezes e descarta qualquer notebook
   contendo `%` literal como `100%` ou `:.1f%`).
6. Desembrulha `<p><marimo-island>...</marimo-island></p>` gerado pelo Python-Markdown:
   em HTML5, qualquer `<div>` dentro de `<p>` fecha `<p>` e `<marimo-island>` antes da
   hora, esvaziando a ilha e derrubando a hidratacao do `@marimo-team/islands`.
7. Remove os ativos CDN do `@marimo-team/islands` (~1,8 MB) de paginas puramente
   Markdown sem nenhum `<marimo-island>`.
8. Aplica short-circuit em `MarimoPlugin.on_page_markdown` quando a pagina nao possui
   blocos `{marimo}`, evitando executar `MarimoIslandGenerator().build()` vazio (~3 s
   por pagina na `0.2.1`, espelhando o PR upstream #52).
9. Restaura placeholders `<marimo-internal-island idx='N'/>` reescritos por parsers
   HTML5 como `mkdocs-glightbox` (`selectolax`) antes de `MarimoPlugin.on_post_page`.
"""

from __future__ import annotations

import re
import textwrap
import xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path
from typing import Any, cast

from datalab.config import raiz_do_projeto

_PREFIXOS_PERMITIDOS_EMBED = (
    ("notebooks", "publicos"),
    ("site_docs",),
)
_DIRETORIOS_PROIBIDOS_EMBED = frozenset(
    {
        ".git",
        ".obsidian",
        ".secrets",
        ".venv",
        "__marimo__",
        "data",
        "docs",
    }
)
_SUFIXOS_PROIBIDOS_EMBED = frozenset(
    {
        ".duckdb",
        ".duckdb.wal",
        ".key",
        ".p12",
        ".pem",
        ".pfx",
    }
)
_LARGURAS_MARIMO_VALIDAS = frozenset({"normal", "compact", "medium", "full", "columns"})
_RE_ILHA_EM_PARAGRAFO = re.compile(r"<p>\s*((?:<marimo-island\b[\s\S]*?</marimo-island>\s*)+)</p>")
_RE_PLACEHOLDER_ILHA_MARIMO = re.compile(
    r"""<marimo-internal-island\b[^>]*\bidx=["'](\d+)["'][^>]*(?:/>|>\s*</marimo-internal-island>)"""
)
_RE_CERCA_CODIGO_EMBED = re.compile(
    r"^(?P<cerca>`{3,})(?:python|py)?[ \t]*\r?\n"
    r"(?:(?P<codigo>[\s\S]*?)\r?\n)?"
    r"[ \t]*(?P=cerca)[ \t]*$",
    re.IGNORECASE,
)


def _resolver_relativo_a_raiz(caminho: str | Path, base: Path) -> Path:
    bruto = Path(caminho)
    return (bruto if bruto.is_absolute() else base / bruto).resolve()


def _validar_docs_dir_seguro(docs_dir: str | Path, raiz: Path | None = None) -> None:
    """Impede que o MkDocs leia `docs/` ou qualquer diretorio que englobe `docs/`."""
    base = (raiz or raiz_do_projeto()).resolve()
    pasta_docs_privada = (base / "docs").resolve()
    alvo = _resolver_relativo_a_raiz(docs_dir, base)
    if (
        alvo == pasta_docs_privada
        or pasta_docs_privada in alvo.parents
        or alvo in pasta_docs_privada.parents
    ):
        raise ValueError(
            "docs_dir nao pode apontar para 'docs/' nem para um diretorio ancestral "
            "que contenha 'docs/' (como '.'): essa pasta guarda arquivos locais "
            "sensiveis ignorados pelo Git (chaves/credenciais). Use 'site_docs/'."
        )


def _obter_config_snippets_se_ativo(config: Any) -> tuple[bool, Any]:
    """Identifica se `pymdownx.snippets` esta ativo e devolve sua configuracao."""
    mdx_configs = getattr(config, "mdx_configs", None) or {}
    if isinstance(mdx_configs, dict) and "pymdownx.snippets" in mdx_configs:
        return True, mdx_configs["pymdownx.snippets"]

    extensoes = getattr(config, "markdown_extensions", None) or []
    for ext in extensoes:
        if ext == "pymdownx.snippets":
            return True, None
        if isinstance(ext, dict) and "pymdownx.snippets" in ext:
            return True, ext["pymdownx.snippets"]

    return False, None


def _validar_snippets_seguro(config: Any, raiz: Path | None = None) -> None:
    """Garante que `pymdownx.snippets` fique restrito a subpastas publicas seguras."""
    ativo, snippets_cfg = _obter_config_snippets_se_ativo(config)
    if not ativo:
        return

    if not isinstance(snippets_cfg, dict):
        raise ValueError(
            "pymdownx.snippets exige configuracao explicita com 'base_path' nao vazio: "
            "omitir 'pymdownx.snippets.base_path' usa '.' por padrao e expoe a raiz do "
            "repositorio e 'docs/'."
        )

    if snippets_cfg.get("restrict_base_path") is False:
        raise ValueError(
            "pymdownx.snippets precisa manter 'restrict_base_path: true' para evitar "
            "leitura de arquivos sensiveis fora das pastas liberadas."
        )

    base_paths = snippets_cfg.get("base_path")
    if isinstance(base_paths, str):
        base_paths = [base_paths] if base_paths.strip() else []
    elif isinstance(base_paths, Path):
        base_paths = [base_paths]

    if not base_paths or not isinstance(base_paths, list | tuple | set):
        raise ValueError(
            "pymdownx.snippets exige 'base_path' explicito e nao vazio: "
            "omitir 'pymdownx.snippets.base_path' usa '.' por padrao e expoe a raiz do "
            "repositorio e 'docs/'."
        )

    base = (raiz or raiz_do_projeto()).resolve()
    pasta_docs_privada = (base / "docs").resolve()

    for entrada in base_paths:
        if not isinstance(entrada, str | Path) or not str(entrada).strip():
            raise ValueError(
                "pymdownx.snippets.base_path contem entrada vazia ou invalida: "
                f"use apenas subpastas publicas explicitas (recebido: {entrada!r})."
            )

        alvo = _resolver_relativo_a_raiz(entrada, base)
        try:
            relativo = alvo.relative_to(base)
        except ValueError as exc:
            raise ValueError(
                f"pymdownx.snippets.base_path fora da raiz do repositorio nao permitido: {entrada}"
            ) from exc

        if (
            alvo == pasta_docs_privada
            or pasta_docs_privada in alvo.parents
            or alvo in pasta_docs_privada.parents
        ):
            raise ValueError(
                "pymdownx.snippets.base_path nao pode apontar para '.' nem para 'docs/': "
                f"use apenas subpastas publicas explicitas (recebido: {entrada!r})."
            )

        if any(parte.lower() in _DIRETORIOS_PROIBIDOS_EMBED for parte in relativo.parts):
            raise ValueError(
                f"pymdownx.snippets.base_path aponta para diretorio restrito: {entrada!r}"
            )


def _resolver_caminho_embed_seguro(filepath: str, raiz: Path | None = None) -> Path:
    """Resolve caminho de embed garantindo allowlist de subpastas publicas e confinamento."""
    if not filepath or not filepath.strip():
        raise ValueError("File path must be provided")

    base = (raiz or raiz_do_projeto()).resolve()
    candidato = _resolver_relativo_a_raiz(filepath, base)

    try:
        relativo = candidato.relative_to(base)
    except ValueError as exc:
        raise ValueError(f"Caminho fora da raiz do repositorio nao permitido: {filepath}") from exc

    partes_lower = tuple(parte.lower() for parte in relativo.parts)
    diretorios_lower = partes_lower[:-1]
    if not any(
        diretorios_lower[: len(prefixo)] == prefixo for prefixo in _PREFIXOS_PERMITIDOS_EMBED
    ):
        raise ValueError(
            "Caminho fora das pastas publicas (notebooks/publicos/ ou site_docs/) "
            f"nao pode ser embutido no site via marimo-embed-file: {filepath}"
        )

    if any(parte in _DIRETORIOS_PROIBIDOS_EMBED for parte in diretorios_lower):
        raise ValueError(
            f"Diretorio restrito nao pode ser embutido no site via marimo-embed-file: {filepath}"
        )

    nome_lower = candidato.name.lower()
    if (
        nome_lower == ".env"
        or nome_lower.startswith(".env.")
        or nome_lower == ".modal.toml"
        or "secret" in nome_lower
        or "credentials" in nome_lower
        or any(nome_lower.endswith(sufixo) for sufixo in _SUFIXOS_PROIBIDOS_EMBED)
    ):
        raise ValueError(
            f"Arquivo sensivel nao pode ser embutido no site via marimo-embed-file: {filepath}"
        )

    if not candidato.is_file():
        raise ValueError(f"File not found: {filepath}")

    return candidato


def _coercionar_show_source(valor: Any) -> bool:
    """Aceita tanto booleano YAML (`true`/`false`) quanto string (`'true'`/`'false'`)."""
    if isinstance(valor, bool):
        return valor
    if isinstance(valor, str):
        normalizado = valor.strip().lower()
        if normalizado in {"true", "1", "yes"}:
            return True
        if normalizado in {"false", "0", "no"}:
            return False
    raise ValueError(f"Valor invalido para show_source: {valor!r}")


def _coercionar_app_width(valor: Any) -> str:
    """Valida `app_width` para `marimo.App(width=...)`, mapeando `'wide'` legado -> `'medium'`."""
    if not isinstance(valor, str):
        raise ValueError(f"Valor invalido para app_width: {valor!r}")
    normalizado = valor.strip().lower()
    if normalizado == "wide":
        return "medium"
    if normalizado in _LARGURAS_MARIMO_VALIDAS:
        return normalizado
    raise ValueError(
        f"Valor invalido para app_width: {valor!r}. "
        f"Use um de: {', '.join(sorted(_LARGURAS_MARIMO_VALIDAS))}."
    )


def _extrair_codigo_bloco_embed(texto: str | None) -> str:
    """Extrai codigo Python de um bloco `marimo-embed`, removendo apenas cercas pareadas."""
    if not texto:
        return ""
    bruto = textwrap.dedent(texto).strip()
    if not bruto:
        return ""
    correspondencia = _RE_CERCA_CODIGO_EMBED.match(bruto)
    if correspondencia is not None:
        codigo = correspondencia.group("codigo") or ""
        return textwrap.dedent(codigo).strip("\r\n")
    return bruto


def _preparar_codigo_para_marimo_app(code: str) -> str:
    """Escapa `%` literal para `%25` antes de serializar em `https://marimo.app/?code=...`.

    O endpoint `/e` do `marimo.app` aplica `decodeURIComponent` sobre o parametro `code`
    ja decodificado da query string; qualquer `%` literal (como `100%`, `f"{x:.1f}%"`,
    modulo `%` ou `strftime("%Y")`) gera `URIError` e deixa o iframe vazio.
    """
    return code.replace("%", "%25")


def _anexar_codigo_python_destacado(details: ET.Element, md: Any, code: str) -> None:
    """Renderiza `code` com syntax highlighting Python quando `pymdownx.highlight` esta ativo."""
    treeprocessors = getattr(md, "treeprocessors", None)
    html_stash = getattr(md, "htmlStash", None)
    if (
        treeprocessors is not None
        and html_stash is not None
        and "indent-highlight" in treeprocessors
    ):
        from pymdownx.highlight import Highlight

        tp = treeprocessors["indent-highlight"]
        tp.ext.pygments_code_block += 1
        cfg = tp.config
        highlighter = Highlight(
            guess_lang=False,
            pygments_style=cfg["pygments_style"],
            use_pygments=cfg["use_pygments"],
            noclasses=cfg["noclasses"],
            linenums=cfg["linenums"],
            linenums_style=cfg["linenums_style"],
            linenums_special=cfg["linenums_special"],
            linenums_class=cfg["linenums_class"],
            extend_pygments_lang=cfg["extend_pygments_lang"],
            language_prefix=cfg["language_prefix"],
            code_attr_on_pre=cfg["code_attr_on_pre"],
            auto_title=cfg["auto_title"],
            auto_title_map=cfg["auto_title_map"],
            pygments_lang_class=cfg["pygments_lang_class"],
            stripnl=cfg["stripnl"],
            default_lang="python",
        )
        highlighted = highlighter.highlight(
            code.rstrip("\n"),
            "python",
            cfg["css_class"],
            code_block_count=tp.ext.pygments_code_block,
        )
        wrapper = ET.SubElement(details, "div")
        wrapper.set("class", "marimo-source-code")
        wrapper.text = html_stash.store(highlighted)
        return

    code_container = ET.SubElement(details, "pre")
    code_container.set("class", "marimo-source-code")
    code_block = ET.SubElement(code_container, "code")
    code_block.set("class", "language-python")
    code_block.text = code


def _patch_marimo_embed_file() -> None:
    """Aplica correcoes idempotentes nos blocos `marimo-embed` e `marimo-embed-file`."""
    from mkdocs_marimo import blocks as marimo_blocks

    embed_cls = marimo_blocks.MarimoEmbedBlock
    if not getattr(embed_cls, "_datalab_patched", False):

        def _on_end_embed_seguro(self: Any, block: ET.Element) -> None:
            code = _extrair_codigo_bloco_embed(block.text)

            app_width = _coercionar_app_width(self.options.get("app_width", "medium"))
            mode: str = cast(str, self.options["mode"])
            app_code = marimo_blocks.create_marimo_app_code(code=code, app_width=app_width)
            url = marimo_blocks.create_marimo_app_url(
                code=_preparar_codigo_para_marimo_app(app_code),
                mode=mode,
            )
            self._create_iframe(block, url)

        embed_cls.OPTIONS = {
            **embed_cls.OPTIONS,
            "app_width": ["medium", _coercionar_app_width],
        }
        embed_cls.on_end = _on_end_embed_seguro
        embed_cls._datalab_patched = True

    cls = marimo_blocks.MarimoEmbedFileBlock
    if getattr(cls, "_datalab_patched", False):
        return

    def _on_end_seguro(self: Any, block: ET.Element) -> None:
        filepath = cast(str, self.options["filepath"])
        caminho = _resolver_caminho_embed_seguro(filepath)
        code = caminho.read_text(encoding="utf-8-sig")

        mode: str = cast(str, self.options["mode"])
        url = marimo_blocks.create_marimo_app_url(
            code=_preparar_codigo_para_marimo_app(code),
            mode=mode,
        )
        self._create_iframe(block, url)

        if _coercionar_show_source(self.options.get("show_source", True)):
            details = ET.SubElement(block, "details")
            summary = ET.SubElement(details, "summary")
            summary.text = f"Código-fonte: {filepath}"

            dica = ET.SubElement(details, "p")
            dica.text = "Dica: você pode abrir este arquivo localmente com "
            comando = ET.SubElement(dica, "code")
            comando.text = f"uv run marimo edit {filepath}"
            comando.tail = "."

            _anexar_codigo_python_destacado(details, getattr(self, "md", None), code)

    cls.OPTIONS = {
        **cls.OPTIONS,
        "show_source": [True, _coercionar_show_source],
    }
    cls.on_end = _on_end_seguro
    cls._datalab_patched = True


def _patch_marimo_file_directive() -> None:
    """Confina a diretiva `!marimo_file` para impedir traversal para pastas sensiveis."""
    from mkdocs_marimo import plugin as marimo_plugin

    cls = marimo_plugin.MarimoPlugin
    if getattr(cls, "_datalab_file_patched", False):
        return

    original_resolve = cls.resolve_marimo_file_path

    def _resolve_marimo_file_path_seguro(
        self: Any, file_path: str, page: Any, docs_dir: str
    ) -> str:
        resolvido = original_resolve(self, file_path, page, docs_dir)
        if not resolvido:
            return ""
        caminho = _resolver_caminho_embed_seguro(resolvido)
        return str(caminho)

    cls.resolve_marimo_file_path = _resolve_marimo_file_path_seguro
    cls._datalab_file_patched = True


def _rebind_evento_marimo(config: Any | None, evento: str, nome_metodo: str) -> None:
    """Atualiza o metodo do `marimo` ja registrado em `config.plugins.events`."""
    plugins = getattr(config, "plugins", None)
    if plugins is None or "marimo" not in plugins:
        return
    events = getattr(plugins, "events", None)
    if not isinstance(events, dict) or evento not in events:
        return
    plugin = plugins["marimo"]
    novo_metodo = getattr(plugin, nome_metodo)
    event_origins = getattr(plugins, "_event_origins", None)
    atualizados = []
    for metodo in events[evento]:
        if getattr(metodo, "__self__", None) is plugin:
            atualizados.append(novo_metodo)
            if isinstance(event_origins, dict):
                event_origins[novo_metodo] = "marimo"
        else:
            atualizados.append(metodo)
    events[evento] = atualizados


def _normalizar_placeholders_marimo(html: str) -> str:
    """Restaura `<marimo-internal-island idx='N'/>` apos parsers HTML5 (ex.: glightbox)."""
    if "marimo-internal-island" not in html:
        return html
    return _RE_PLACEHOLDER_ILHA_MARIMO.sub(r"<marimo-internal-island idx='\1'/>", html)


def _patch_marimo_on_page_markdown_fast(config: Any | None = None) -> None:
    """Evita rodar `MarimoIslandGenerator().build()` vazio em paginas sem `{marimo}`."""
    from mkdocs_marimo import plugin as marimo_plugin

    cls = marimo_plugin.MarimoPlugin
    if not getattr(cls, "_datalab_fast_markdown_patched", False):
        original_on_page_markdown = cls.on_page_markdown

        def _on_page_markdown_rapido(
            self: Any, markdown: str, /, *, page: Any, config: Any, files: Any
        ) -> str:
            if not self.config.enabled:
                return markdown

            if (
                page.abs_url is not None
                and Path(page.abs_url).exists()
                and marimo_plugin._is_marimo_file(page.abs_url)
            ):
                return cast(
                    str,
                    original_on_page_markdown(
                        self, markdown, page=page, config=config, files=files
                    ),
                )

            code_blocks, _ = marimo_plugin.collect_marimo_code(markdown)
            if not code_blocks:
                markdown_processado = self.process_marimo_file_directives(markdown, page, config)
                if page.abs_url is not None:
                    self.replacements[page.abs_url] = []
                return cast(str, markdown_processado)

            return cast(
                str,
                original_on_page_markdown(self, markdown, page=page, config=config, files=files),
            )

        cls.on_page_markdown = _on_page_markdown_rapido
        cls._datalab_fast_markdown_patched = True

    _rebind_evento_marimo(config, "page_markdown", "on_page_markdown")


def _patch_marimo_on_post_page_placeholders(config: Any | None = None) -> None:
    """Normaliza `<marimo-internal-island>` antes da substituicao de `MarimoPlugin`."""
    from mkdocs_marimo import plugin as marimo_plugin

    cls = marimo_plugin.MarimoPlugin
    if not getattr(cls, "_datalab_post_page_patched", False):
        original_on_post_page = cls.on_post_page

        def _on_post_page_seguro(self: Any, output: str, /, *, page: Any, config: Any) -> str:
            normalizado = _normalizar_placeholders_marimo(output)
            return cast(str, original_on_post_page(self, normalizado, page=page, config=config))

        cls.on_post_page = _on_post_page_seguro
        cls._datalab_post_page_patched = True

    _rebind_evento_marimo(config, "post_page", "on_post_page")


def _desembrulhar_ilhas_de_paragrafo(html: str) -> str:
    """Remove `<p>...</p>` envolvendo `<marimo-island>` para evitar quebra do DOM HTML5.

    Python-Markdown envolve `<marimo-internal-island/>` em `<p>...</p>`. Quando o
    `mkdocs-marimo` substitui esse placeholder por `<marimo-island>` contendo `<div>`
    (ex.: `mo.vstack`), o parser HTML5 fecha `<p>` e `<marimo-island>` ao encontrar
    o primeiro `<div>`, deixando a ilha vazia e derrubando a execucao no Pyodide.
    """
    if "<marimo-island" not in html:
        return html
    return _RE_ILHA_EM_PARAGRAFO.sub(r"\1", html)


@lru_cache(maxsize=4)
def _cabecalho_ilhas_marimo(versao: str | None) -> str:
    """Devolve o trecho exato de `<head>` gerado por `MarimoIslandGenerator.render_head`."""
    import marimo

    gerador = marimo.MarimoIslandGenerator()
    if versao:
        return gerador.render_head(version_override=versao)
    return gerador.render_head()


def _limpar_cabecalho_ilhas_sem_uso(html: str, cabecalho: str) -> str:
    """Remove o cabecalho CDN do marimo-islands de paginas que nao contem `<marimo-island`."""
    if "<marimo-island" in html or not cabecalho:
        return html
    if f"{cabecalho}\n</head>" in html:
        return html.replace(f"{cabecalho}\n</head>", "</head>", 1)
    if f"{cabecalho}\n" in html:
        return html.replace(f"{cabecalho}\n", "", 1)
    return html.replace(cabecalho, "", 1)


def _versao_marimo_no_config(config: Any) -> str | None:
    plugins = getattr(config, "plugins", None)
    if not plugins or "marimo" not in plugins:
        return None
    plugin = plugins["marimo"]
    plugin_cfg = getattr(plugin, "config", None)
    return getattr(plugin_cfg, "marimo_version", None)


def on_config(config: Any) -> Any:
    """Valida `docs_dir` e `snippets` e prepara os ajustes do `mkdocs-marimo`."""
    _validar_docs_dir_seguro(config.docs_dir)
    _validar_snippets_seguro(config)
    if "marimo" in config.plugins:
        _patch_marimo_embed_file()
        _patch_marimo_file_directive()
        _patch_marimo_on_page_markdown_fast(config)
        _patch_marimo_on_post_page_placeholders(config)
    return config


def _registrar_prioridade_post_page(fn: Any) -> Any:
    try:
        from mkdocs.plugins import event_priority
    except ImportError:
        return fn
    return event_priority(-100)(fn)


@_registrar_prioridade_post_page
def on_post_page(output: str, /, *, page: Any, config: Any) -> str:
    """Corrige `<p><marimo-island>` e evita carregar o runtime CDN sem necessidade."""
    del page
    if "marimo" not in config.plugins:
        return output
    if "<marimo-island" in output:
        return _desembrulhar_ilhas_de_paragrafo(output)
    versao = _versao_marimo_no_config(config)
    cabecalho = _cabecalho_ilhas_marimo(versao)
    return _limpar_cabecalho_ilhas_sem_uso(output, cabecalho)
