"""CLI do datalab.

    datalab config              mostra a configuracao efetiva
    datalab sql "SELECT ..."     roda uma query (--custo so estima os bytes)
    datalab catalogo            mapeia os datasets e tabelas de um projeto publico
    datalab check               conferencia de ponta a ponta do ADC e do BigQuery

Os caminhos sao relativos ao diretorio atual, igual ao que o pydantic-settings faz
com o env_file: rode a partir da raiz do repositorio.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from datalab.config import settings

# ------------------------------------------------------------------------ comandos


def cmd_config(args: argparse.Namespace) -> int:
    s = settings()
    print(f"\n  projeto: {s.google_cloud_project}")
    print(f"  teto por query: {s.bigquery_maximo_bytes / 1024**3:.0f} GiB\n")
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
        from datalab.gcp import credencial

        return f"quota em {getattr(credencial(), 'quota_project_id', None) or '-'}"

    def bq() -> str:
        from datalab.gcp import cliente_bigquery

        cli = cliente_bigquery(s)
        linhas = list(cli.query("SELECT 1 AS ok").result())
        return f"SELECT 1 -> {linhas[0][0]}"

    print()
    passo("ADC", adc)
    passo("BigQuery", bq)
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


# ---------------------------------------------------------------------------- main


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="datalab", description="Laboratorio de dados datalab-io")
    sub = p.add_subparsers(dest="comando", required=True)

    sub.add_parser("config", help="mostra a configuracao efetiva").set_defaults(fn=cmd_config)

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
