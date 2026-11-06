"""CLI do datalab.

    datalab config              mostra a configuracao efetiva e de onde veio cada valor
    datalab secrets list        lista os segredos no Secret Manager
    datalab secrets push        .env  -> Secret Manager
    datalab secrets pull        Secret Manager -> .env  (o que voce roda numa maquina nova)
    datalab sql "SELECT ..."     roda uma query (--custo so estima os bytes)
    datalab skills              skills do Google curadas (--sync atualiza)
    datalab check               conferencia de ponta a ponta do ADC

Os caminhos sao relativos ao diretorio atual, igual ao que o pydantic-settings faz
com o env_file: rode a partir da raiz do repositorio.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from dotenv import dotenv_values
from pydantic import SecretStr

from datalab import secrets
from datalab.config import Settings, secret_manager_ligado, settings
from datalab.secrets import POR_CAMPO, SEGREDOS

ENV = Path(".env")

# Campos que descrevem o projeto e podem ficar em texto puro no .env.
PUBLICOS = (
    "google_cloud_project",
    "google_cloud_location",
    "google_cloud_project_number",
    "bigquery_location",
    "datalab_service_account",
    "google_genai_use_vertexai",
    "google_oauth_client_secrets",
)


# --------------------------------------------------------------------------- util


def _ler_dotenv(caminho: Path = ENV) -> dict[str, str]:
    """Le o .env com o MESMO parser que o pydantic-settings usa por baixo.

    Um parser proprio aqui nao seria so duplicacao: seria divergencia. O
    pydantic-settings delega ao python-dotenv, que entende semantica de shell —
    "export CHAVE=valor" e comentario no fim da linha. Um parser ingenuo enxerga
    "EXPORT CHAVE" como nome de chave (e o push pula o segredo dizendo que nao ha
    valor local) ou engole o comentario dentro do valor (e o push sobe a chave suja
    para o Secret Manager, que por desenho passa a vencer o .env correto em toda
    maquina). Os dois casos foram reproduzidos na auditoria.
    """
    if not caminho.exists():
        return {}
    return {
        chave.upper(): valor
        for chave, valor in dotenv_values(caminho, encoding="utf-8").items()
        if valor is not None
    }


def _mascarar(valor: object) -> str:
    """Nunca imprime segredo. O comprimento basta para saber se veio o valor certo."""
    if valor is None or valor == "":
        return "-"
    if isinstance(valor, SecretStr):
        return f"definido ({len(valor.get_secret_value())} chars)"
    return str(valor)


def _origem(campo: str, s: Settings, do_env: dict[str, str]) -> str:
    """De qual fonte este campo veio, na ordem de precedencia real do Settings."""
    if campo.upper() in os.environ:
        return "ambiente"
    seg = POR_CAMPO.get(campo)
    if seg and secret_manager_ligado():
        if secrets.ler(seg.secret_id, s.google_cloud_project) is not None:
            return "secret manager"
    if do_env.get(campo.upper()):
        return ".env"
    return "default"


def _valor_para_push(seg, do_env: dict[str, str], s: Settings) -> str | None:
    """De onde tirar o valor a subir para o Secret Manager.

    Ambiente ANTES do .env, na mesma ordem do Settings (config.py). O contrario --
    .env primeiro -- fazia um .env velho vencer a variavel exportada na hora do push,
    e o valor velho ainda virava a fonte da verdade na nuvem.
    """
    direto = os.environ.get(seg.chave_env) or do_env.get(seg.chave_env)
    if direto:
        return direto
    # O JSON do cliente OAuth mora num arquivo, nao numa linha do .env.
    if seg.campo == "oauth_client_secrets_json":
        caminho = do_env.get("GOOGLE_OAUTH_CLIENT_SECRETS") or s.google_oauth_client_secrets
        if caminho and Path(caminho).exists():
            return Path(caminho).read_text(encoding="utf-8")
    return None


# ------------------------------------------------------------------------ comandos


def cmd_config(args: argparse.Namespace) -> int:
    s = settings()
    do_env = _ler_dotenv()
    backend = os.environ.get("DATALAB_SECRETS_BACKEND", "auto")
    print(f"\n  projeto: {s.google_cloud_project}   backend: {backend}\n")
    campos = (*PUBLICOS, *POR_CAMPO)
    largura = max(len(c) for c in campos)
    for campo in campos:
        valor = _mascarar(getattr(s, campo, None))
        print(f"  {campo:<{largura}}  {valor:<28}  {_origem(campo, s, do_env)}")
    print()
    return 0


def cmd_secrets_list(args: argparse.Namespace) -> int:
    s = settings()
    try:
        achados = secrets.listar(s.google_cloud_project)
    except Exception as exc:
        print(f"nao consegui listar: {exc}", file=sys.stderr)
        return 1
    if not achados:
        print(f"\n  nenhum segredo em {s.google_cloud_project}. rode: datalab secrets push\n")
        return 0
    conhecidos = {seg.secret_id for seg in SEGREDOS}
    print(f"\n  {'secret':<26} versoes  conhecido")
    for secret_id, versoes in sorted(achados):
        marca = "sim" if secret_id in conhecidos else "nao (fora do registro)"
        print(f"  {secret_id:<26} {versoes:>7}  {marca}")
    print()
    return 0


def cmd_secrets_push(args: argparse.Namespace) -> int:
    s = settings()
    do_env = _ler_dotenv()
    if not do_env and not any(seg.chave_env in os.environ for seg in SEGREDOS):
        print("nada para enviar: .env nao existe e nao ha nada no ambiente", file=sys.stderr)
        return 1

    enviados = 0
    for seg in SEGREDOS:
        valor = _valor_para_push(seg, do_env, s)
        if not valor:
            print(f"  - {seg.secret_id:<26} sem valor local, pulando")
            continue
        if args.dry_run:
            print(f"  ~ {seg.secret_id:<26} enviaria {len(valor)} chars")
            enviados += 1
            continue
        nome = secrets.escrever(seg.secret_id, valor, s.google_cloud_project)
        print(f"  + {seg.secret_id:<26} {nome.rsplit('/', 1)[-1]}")
        enviados += 1

    acao = "simulado(s)" if args.dry_run else "enviado(s)"
    print(f"\n{enviados} segredo(s) {acao}\n")
    return 0


def _proximo_backup() -> Path:
    """Primeiro nome livre: .env.bak, depois .env.bak.1, .2 ...

    Backup nao pode sobrescrever backup. Dois pulls seguidos apagavam a copia do
    primeiro, que pode ser a unica que restou de um segredo.
    """
    alvo = Path(".env.bak")
    n = 1
    while alvo.exists():
        alvo = Path(f".env.bak.{n}")
        n += 1
    return alvo


def cmd_secrets_pull(args: argparse.Namespace) -> int:
    s = settings()
    if ENV.exists() and not args.force:
        print(f"{ENV} ja existe. use --force (o atual vira {ENV}.bak)", file=sys.stderr)
        return 1

    # Le TUDO antes de escrever qualquer coisa. Ler e escrever no mesmo laco fazia um
    # pull offline gravar um .env sem segredo nenhum por cima do bom, porque ler()
    # devolve None tanto para "nao existe" quanto para "sem rede" -- e o pull seguinte
    # ainda levava o backup junto. Agora, faltando qualquer um, nada e escrito.
    valores = {
        s_id: secrets.ler(s_id, s.google_cloud_project) for s_id in (x.secret_id for x in SEGREDOS)
    }
    ausentes = [s_id for s_id, valor in valores.items() if valor is None]
    if ausentes and not args.parcial:
        print(
            f"abortado, nada foi escrito: nao consegui ler {', '.join(ausentes)}.", file=sys.stderr
        )
        print("pode ser ausencia legitima (antes do 1o push) ou falta de rede.", file=sys.stderr)
        print("confirme com `datalab secrets list`, ou repita com --parcial.", file=sys.stderr)
        return 1

    do_env = _ler_dotenv()
    linhas = [
        "# Gerado por: datalab secrets pull. NAO vai para o git (.gitignore).",
        f"# Fonte da verdade: Secret Manager do projeto {s.google_cloud_project}",
        "",
        "# ---- Projeto ----",
    ]
    for campo in PUBLICOS:
        if campo == "google_oauth_client_secrets":
            continue  # sai preenchido mais abaixo, junto do arquivo materializado
        valor = do_env.get(campo.upper()) or getattr(s, campo, None)
        if isinstance(valor, bool):
            valor = "true" if valor else "false"
        if valor not in (None, ""):
            linhas.append(f"{campo.upper()}={valor}")

    linhas += ["", "# ---- Segredos (Secret Manager) ----"]
    baixados = 0
    for seg in SEGREDOS:
        valor = valores[seg.secret_id]
        if valor is None:
            linhas.append(f"# {seg.chave_env}= (ausente no Secret Manager)")
            continue
        baixados += 1
        if seg.arquivo:
            # Conteudo multilinha nao cabe numa linha de .env: vai para arquivo.
            destino = Path(seg.arquivo)
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(valor, encoding="utf-8")
            linhas.append(f"GOOGLE_OAUTH_CLIENT_SECRETS={seg.arquivo}")
            print(f"  + {seg.arquivo}")
        else:
            linhas.append(f"{seg.chave_env}={valor}")
            print(f"  + {seg.chave_env}")

    if ENV.exists():
        backup = _proximo_backup()
        backup.write_text(ENV.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"  ~ .env anterior salvo em {backup}")
    ENV.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"\n{ENV} escrito com {baixados} segredo(s)\n")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    s = settings()
    falhas = 0

    def passo(nome: str, fn) -> None:
        nonlocal falhas
        try:
            print(f"  ok    {nome:<18} {fn()}")
        except Exception as exc:
            falhas += 1
            print(f"  FALHA {nome:<18} {type(exc).__name__}: {str(exc)[:90]}")

    def adc() -> str:
        import google.auth

        _, projeto = google.auth.default()
        return f"projeto {projeto}"

    def sm() -> str:
        return f"{len(secrets.listar(s.google_cloud_project))} segredo(s)"

    def bq() -> str:
        from datalab.gcp import cliente_bigquery

        cli = cliente_bigquery(s)
        linhas = list(cli.query("SELECT 1 AS ok").result())
        return f"SELECT 1 -> {linhas[0][0]}"

    def vertex() -> str:
        from datalab.gcp import cliente_genai

        # O cliente PRECISA ficar numa variavel: encadear
        # cliente_genai(s).models.generate_content(...) deixa o Client virar lixo
        # logo apos o acesso a .models, e o __del__ dele fecha o httpx por baixo.
        cli = cliente_genai(s)
        r = cli.models.generate_content(model=args.model, contents="responda apenas: ok")
        return (r.text or "").strip()[:20]

    print()
    passo("ADC", adc)
    passo("Secret Manager", sm)
    passo("BigQuery", bq)
    if args.vertex:
        passo("Vertex AI", vertex)
    else:
        print("  --    Vertex AI         pulado (use --vertex; a chamada e cobrada)")
    print()
    return 1 if falhas else 0


def cmd_sql(args: argparse.Namespace) -> int:
    from datalab.analise import GIB, custo, q

    if args.arquivo:
        sql_texto = Path(args.arquivo).read_text(encoding="utf-8")
    elif args.query:
        sql_texto = args.query
    else:
        print("informe o SQL entre aspas, ou -f caminho/para/arquivo.sql", file=sys.stderr)
        return 1
    args.query = sql_texto

    if args.custo:
        lidos = custo(args.query)
        print(f"\n  {lidos:,} bytes  ({lidos / GIB:.3f} GiB)")
        print("  estimativa por dry run: a query nao rodou e nada foi cobrado.\n")
        return 0
    try:
        print(q(args.query, teto_gb=args.teto_gb))
    except ValueError as exc:
        # Recusa do teto de bytes: e resposta esperada do comando, nao defeito.
        print(f"\n  {exc}\n", file=sys.stderr)
        return 1
    return 0


def cmd_catalogo(args: argparse.Namespace) -> int:
    from datalab.catalogo import SAIDA_PADRAO, escrever_csv, escrever_markdown, mapear

    saida = Path(args.saida or SAIDA_PADRAO)
    datasets = mapear(args.projeto, progresso=lambda m: print(f"  {m}"))

    total_tabelas = sum(len(d.tabelas) for d in datasets)
    com_erro = [d for d in datasets if d.erro]

    # O catalogo e versionado: uma varredura que falhou nao pode virar "fato" no git.
    # Falta de acesso (403) ja esta representada como consultavel=nao; o que bloqueia
    # aqui e erro de outra natureza -- rede, quota, permissao inesperada.
    if com_erro and not args.forcar:
        print(file=sys.stderr)
        print(
            f"  {len(com_erro)} dataset(s) falharam com erro que nao e falta de acesso:",
            file=sys.stderr,
        )
        for ds in com_erro[:10]:
            print(f"    {ds.nome}: {ds.erro}", file=sys.stderr)
        if len(com_erro) > 10:
            print(f"    ... e mais {len(com_erro) - 10}", file=sys.stderr)
        print(
            "  catalogo NAO foi sobrescrito. repita com --forcar se aceitar o buraco.",
            file=sys.stderr,
        )
        print()
        return 1
    if total_tabelas == 0:
        print(file=sys.stderr)
        print(
            "  a varredura nao encontrou nenhuma tabela: catalogo NAO foi sobrescrito.",
            file=sys.stderr,
        )
        print()
        return 1

    csv_ = saida / f"{args.projeto}.csv"
    md = saida / f"{args.projeto}.md"
    n = escrever_csv(datasets, csv_)
    escrever_markdown(datasets, md, args.projeto)

    abertos = sum(1 for d in datasets if d.consultavel)
    print(f"\n  {n} tabelas em {len([d for d in datasets if d.tabelas])} datasets")
    print(f"  {abertos} datasets consultaveis com a sua credencial")
    print(f"  {csv_}  (o dado, versionado)")
    print(f"  {md}  (a leitura)\n")
    return 0


def cmd_skills(args: argparse.Namespace) -> int:
    from datalab.skills import estado, origem, sincronizar

    if args.sync:
        try:
            mudadas = sincronizar()
        except FileNotFoundError as exc:
            print(file=sys.stderr)
            print(f"  {exc}", file=sys.stderr)
            return 1
        print()
        print(f"  {len(mudadas)} skill(s) atualizada(s)" if mudadas else "  ja estavam em dia")
        for nome in mudadas:
            print(f"    + {nome}")
        print()
        return 0

    print()
    print(f"  origem: {origem() or 'extensao nao instalada'}")
    for nome, situacao in estado():
        print(f"    {nome:<34} {situacao}")
    print()
    print("  para atualizar: uv run datalab skills --sync")
    print()
    return 0


# ---------------------------------------------------------------------------- main


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="datalab", description="Laboratorio de dados datalab-io")
    sub = p.add_subparsers(dest="comando", required=True)

    sub.add_parser("config", help="mostra a configuracao efetiva").set_defaults(fn=cmd_config)

    sec = sub.add_parser("secrets", help="segredos no Secret Manager")
    sec_sub = sec.add_subparsers(dest="acao", required=True)
    sec_sub.add_parser("list", help="lista os segredos").set_defaults(fn=cmd_secrets_list)
    push = sec_sub.add_parser("push", help=".env -> Secret Manager")
    push.add_argument("--dry-run", action="store_true", help="so mostra o que faria")
    push.set_defaults(fn=cmd_secrets_push)
    pull = sec_sub.add_parser("pull", help="Secret Manager -> .env")
    pull.add_argument("--force", action="store_true", help="sobrescreve o .env atual")
    pull.add_argument(
        "--parcial", action="store_true", help="escreve mesmo faltando segredo na nuvem"
    )
    pull.set_defaults(fn=cmd_secrets_pull)

    sql = sub.add_parser("sql", help="roda uma query no BigQuery")
    sql.add_argument("query", nargs="?", help="o SQL, entre aspas simples")
    sql.add_argument("-f", "--arquivo", help="roda um .sql versionado, ex: sql/ideb_por_uf.sql")
    sql.add_argument(
        "--custo", action="store_true", help="so estima os bytes lidos, sem rodar nem cobrar"
    )
    sql.add_argument("--teto-gb", type=float, default=None, help="recusa se ler mais que isso")
    sql.set_defaults(fn=cmd_sql)

    cat = sub.add_parser("catalogo", help="mapeia datasets e tabelas de um projeto publico")
    cat.add_argument("--projeto", default="basedosdados", help="projeto a varrer")
    cat.add_argument("--saida", default=None, help="pasta de saida (padrao: catalogo/)")
    cat.add_argument(
        "--forcar", action="store_true", help="grava mesmo se algum dataset falhar por erro"
    )
    cat.set_defaults(fn=cmd_catalogo)

    sk = sub.add_parser("skills", help="skills do Google usadas por este projeto")
    sk.add_argument("--sync", action="store_true", help="recopia a partir da extensao")
    sk.set_defaults(fn=cmd_skills)

    chk = sub.add_parser("check", help="confere ADC, Secret Manager, BigQuery e Vertex")
    chk.add_argument("--vertex", action="store_true", help="inclui uma chamada ao Vertex AI")
    # gemini-2.5-flash se aposentou em 20/10/2026; este e o substituto indicado pela
    # propria tabela de ciclo de vida do Google, e existe em location=global.
    chk.add_argument("--model", default="gemini-3.5-flash-lite", help="modelo do teste --vertex")
    chk.set_defaults(fn=cmd_check)

    return p


def _e_recusa_do_secret_manager(exc: BaseException) -> bool:
    """Erro que significa "o segredo existe, mas voce nao pode ler" -- nao e bug."""
    try:
        from google.api_core import exceptions as gexc
    except ImportError:  # pragma: no cover
        return False
    return isinstance(exc, gexc.PermissionDenied | gexc.Unauthenticated | gexc.FailedPrecondition)


def main(argv: list[str] | None = None) -> int:
    # O console do Windows abre em cp1252 e o repr do polars desenha a tabela com
    # caracteres de caixa: sem isto, `datalab sql` morre de UnicodeEncodeError depois
    # de ja ter pago a query. errors="replace" garante que nenhuma saida derrube o
    # comando por causa de um caractere.
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")

    args = build_parser().parse_args(argv)
    try:
        return args.fn(args)
    except Exception as exc:
        # secrets.ler levanta de proposito nesses casos, para um .env velho nao vencer a
        # nuvem em silencio. Traduzir aqui, na fronteira, evita que ate o `check` -- que
        # existe justamente para diagnosticar -- morra com traceback cru.
        if not _e_recusa_do_secret_manager(exc):
            raise
        print(file=sys.stderr)
        print(f"O Secret Manager recusou a leitura: {type(exc).__name__}.", file=sys.stderr)
        print("Nao caio para o .env de proposito: ele venceria a nuvem calado.", file=sys.stderr)
        print("Confira roles/secretmanager.secretAccessor e se a versao do topo", file=sys.stderr)
        print("esta habilitada, ou use DATALAB_SECRETS_BACKEND=env para trabalhar", file=sys.stderr)
        print("offline com o .env local.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
