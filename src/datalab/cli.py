"""CLI do datalab.

datalab config              mostra a configuracao efetiva
datalab sql "SELECT ..."     roda uma query (--custo so estima os bytes)
datalab catalogo            mapeia os datasets e tabelas de um projeto publico
datalab check               conferencia de ponta a ponta do ADC e do BigQuery
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from datalab.catalogo import PROJETO_PADRAO, SAIDA_PADRAO
from datalab.config import GIB, caminho_do_projeto, settings

# ------------------------------------------------------------------------ comandos


def cmd_config(args: argparse.Namespace) -> int:
    s = settings()
    limite_gib = s.bigquery_maximo_bytes / GIB
    eh_gib_exato = s.bigquery_maximo_bytes >= GIB and s.bigquery_maximo_bytes % GIB == 0
    texto_gib = f"{limite_gib:.0f}" if eh_gib_exato else f"{limite_gib:.2f}"
    print(f"\n  projeto: {s.google_cloud_project}")
    print(f"  teto por query: {texto_gib} GiB\n")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    s = settings()
    falhas = 0

    def passo(nome: str, fn) -> bool:
        nonlocal falhas
        try:
            print(f"  ok    {nome:<18} {fn()}")
            return True
        except Exception as exc:
            falhas += 1
            msg = str(exc).replace("\n", " ")[:200]
            print(f"  FALHA {nome:<18} {type(exc).__name__}: {msg}")
            return False

    def adc() -> str:
        from datalab.gcp import credencial

        return f"quota em {getattr(credencial(), 'quota_project_id', None) or '-'}"

    def bq() -> str:
        from datalab.gcp import cliente_bigquery

        cli = cliente_bigquery(s)
        linhas = list(cli.query("SELECT 1 AS ok").result())
        return f"SELECT 1 -> {linhas[0][0]}"

    print()
    if passo("ADC", adc):
        passo("BigQuery", bq)
    print()
    return 1 if falhas else 0


def cmd_sql(args: argparse.Namespace) -> int:
    from google.api_core.exceptions import BadRequest, Forbidden, NotFound

    from datalab.analise import custo, q

    if args.arquivo:
        caminho = Path(args.arquivo)
        if not caminho.is_file():
            candidato = caminho_do_projeto(args.arquivo)
            if candidato.is_file():
                caminho = candidato
            else:
                print(f"arquivo nao encontrado: {args.arquivo}", file=sys.stderr)
                return 1
        sql_texto = caminho.read_text(encoding="utf-8-sig")
    elif args.query:
        sql_texto = args.query
    else:
        print("informe o SQL entre aspas, ou -f caminho/para/arquivo.sql", file=sys.stderr)
        return 1

    try:
        if args.custo:
            lidos = custo(sql_texto)
            if lidos is None:
                print(
                    "\n  dry run nao devolveu estimativa de bytes "
                    "(tabela com row-level security ou DDL)."
                )
                print("  o teto maximum_bytes_billed continua ativo na execucao.\n")
            else:
                print(f"\n  {lidos:,} bytes  ({lidos / GIB:.3f} GiB)")
                print("  estimativa por dry run: a query nao rodou e nada foi cobrado.\n")
            return 0
        print(q(sql_texto, teto_gb=args.teto_gb))
    except (ValueError, BadRequest, Forbidden, NotFound) as exc:
        print(f"\n  {exc}\n", file=sys.stderr)
        return 1
    return 0


def cmd_catalogo(args: argparse.Namespace) -> int:
    from datalab.catalogo import (
        escrever_csv,
        escrever_favoritos_markdown,
        escrever_markdown,
        mapear,
    )

    saida = Path(args.saida) if args.saida else caminho_do_projeto(SAIDA_PADRAO)
    datasets = mapear(args.projeto, progresso=lambda m: print(f"  {m}"))

    total_tabelas = sum(len(d.tabelas) for d in datasets)
    com_erro = [d for d in datasets if d.erro]

    # O catalogo e versionado: uma varredura que falhou nao pode virar "fato" no git.
    # Falta de acesso (403) ja esta representada como consultavel=nao; o que bloqueia
    # aqui e erro de outra natureza -- 401, rede, quota, permissao inesperada.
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
        print(file=sys.stderr)
        return 1
    if total_tabelas == 0:
        print(file=sys.stderr)
        print(
            "  a varredura nao encontrou nenhuma tabela: catalogo NAO foi sobrescrito.",
            file=sys.stderr,
        )
        print(file=sys.stderr)
        return 1

    prefixo = args.projeto.replace(":", "_")
    csv_ = saida / f"{prefixo}.csv"
    md = saida / f"{prefixo}.md"
    n = escrever_csv(datasets, csv_)
    escrever_markdown(datasets, md, args.projeto)

    abertos = sum(1 for d in datasets if d.tabelas and d.consultavel)
    com_tabelas = sum(1 for d in datasets if d.tabelas)
    print(f"\n  {n} tabelas em {com_tabelas} datasets")
    print(f"  {abertos} datasets consultaveis com a sua credencial")
    print(f"  {csv_}  (o dado, versionado)")
    print(f"  {md}  (a leitura)")
    fav_csv = saida / "favoritos.csv"
    fav_md = saida / "favoritos.md"
    if args.projeto == PROJETO_PADRAO and fav_csv.is_file():
        n_fav = escrever_favoritos_markdown(csv_, fav_csv, fav_md)
        print(f"  {fav_md}  ({n_fav} favoritos cruzados com o catalogo)")
    print()
    return 0


# ---------------------------------------------------------------------------- main


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="datalab", description="Laboratorio de dados datalab-io")
    sub = p.add_subparsers(dest="comando", required=True)

    sub.add_parser("config", help="mostra a configuracao efetiva").set_defaults(fn=cmd_config)

    sql = sub.add_parser("sql", help="roda uma query no BigQuery")
    origem = sql.add_mutually_exclusive_group()
    origem.add_argument("query", nargs="?", help="o SQL, entre aspas simples")
    origem.add_argument("-f", "--arquivo", help="roda um .sql versionado, ex: sql/ideb_por_uf.sql")
    sql.add_argument(
        "--custo", action="store_true", help="so estima os bytes lidos, sem rodar nem cobrar"
    )
    sql.add_argument("--teto-gb", type=float, default=None, help="recusa se ler mais que isso")
    sql.set_defaults(fn=cmd_sql)

    cat = sub.add_parser("catalogo", help="mapeia datasets e tabelas de um projeto publico")
    cat.add_argument("--projeto", default=PROJETO_PADRAO, help="projeto a varrer")
    cat.add_argument("--saida", default=None, help="pasta de saida (padrao: catalogo/)")
    cat.add_argument(
        "--forcar", action="store_true", help="grava mesmo se algum dataset falhar por erro"
    )
    cat.set_defaults(fn=cmd_catalogo)

    sub.add_parser("check", help="confere o ADC e o BigQuery").set_defaults(fn=cmd_check)

    return p


def main(argv: list[str] | None = None) -> int:
    # O console do Windows abre em cp1252 e o repr do polars desenha a tabela com
    # caracteres de caixa: sem isto, `datalab sql` morre de UnicodeEncodeError depois
    # de ja ter pago a query. errors="replace" garante que nenhuma saida derrube o
    # comando por causa de um caractere.
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8", errors="replace")

    args = build_parser().parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
