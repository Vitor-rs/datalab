"""CLI minima do laboratorio: `uv run datalab <comando>`."""

import argparse
import sys
from pathlib import Path

import pandas as pd

MAX_LINHAS = 30


def _mostrar(df: pd.DataFrame, titulo: str = "") -> None:
    if titulo:
        print(f"\n-- {titulo}")
    if df is None or df.empty:
        print("(sem linhas)")
        return
    with pd.option_context("display.max_columns", None, "display.width", 200):
        print(df.head(MAX_LINHAS).to_string(index=False))
    if len(df) > MAX_LINHAS:
        print(f"... {len(df) - MAX_LINHAS} linha(s) omitida(s) de {len(df)} no total")


def cmd_seed(_: argparse.Namespace) -> int:
    from datalab.seed import main as seed_main

    print("Gerando CSVs e carregando no DuckDB...")
    for tabela, n in seed_main().items():
        print(f"{tabela:>14}: {n:>6} linhas")
    return 0


def cmd_tables(_: argparse.Namespace) -> int:
    from datalab.db import tables

    _mostrar(tables(), "tabelas")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    from datalab.db import run_file

    caminho = Path(args.arquivo)
    if not caminho.exists():
        print(f"Arquivo nao encontrado: {caminho}", file=sys.stderr)
        return 1
    for i, df in enumerate(run_file(caminho), start=1):
        if not df.empty:
            _mostrar(df, f"comando {i}")
    return 0


def cmd_sql(args: argparse.Namespace) -> int:
    from datalab.db import q

    _mostrar(q(" ".join(args.query)))
    return 0


def cmd_shell(_: argparse.Namespace) -> int:
    from datalab.db import connect

    print("DuckDB interativo. Termine cada query com ';'. Use 'sair' ou Ctrl-D para sair.")
    buffer: list[str] = []
    with connect() as con:
        while True:
            try:
                linha = input("sql> " if not buffer else "...> ")
            except EOFError:
                print()
                return 0
            if not buffer and linha.strip().lower() in {"sair", "exit", "quit"}:
                return 0
            buffer.append(linha)
            if ";" not in linha:
                continue
            comando = "\n".join(buffer).strip().rstrip(";")
            buffer = []
            if not comando:
                continue
            try:
                _mostrar(con.sql(comando).df())
            except Exception as exc:  # noqa: BLE001 - no shell, erro e informacao
                print(f"erro: {exc}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="datalab", description="Laboratorio de Python + SQL")
    sub = parser.add_subparsers(dest="comando", required=True)

    sub.add_parser("seed", help="gera os dados e carrega no DuckDB").set_defaults(func=cmd_seed)
    sub.add_parser("tables", help="lista as tabelas do banco").set_defaults(func=cmd_tables)
    sub.add_parser("shell", help="abre um prompt SQL interativo").set_defaults(func=cmd_shell)

    p_run = sub.add_parser("run", help="executa um arquivo .sql")
    p_run.add_argument("arquivo")
    p_run.set_defaults(func=cmd_run)

    p_sql = sub.add_parser("sql", help="executa uma query inline")
    p_sql.add_argument("query", nargs="+")
    p_sql.set_defaults(func=cmd_sql)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
