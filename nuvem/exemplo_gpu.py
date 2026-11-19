"""Processamento pesado em GPU no Modal, sem instalar nada pesado aqui.

    uv tool install modal      # uma vez, fora do projeto
    modal setup                # uma vez, se o token não existir

No Windows (PowerShell), defina UTF-8 no console antes de rodar para o CLI não falhar
ao imprimir o símbolo `✓` em cp1252:

    $env:PYTHONIOENCODING = "utf-8"; modal run nuvem/exemplo_gpu.py

Repare no que este arquivo NÃO faz: ele não adiciona uma linha ao pyproject.toml.
A imagem remota é declarada aqui dentro com modal.Image, então torch e companhia são
instalados no container do Modal, nunca no seu laptop de 8 GB. Por isso a pasta é
`nuvem/` e não `modal/` -- uma pasta chamada modal sombrearia o pacote na hora do import.

O padrão que vale para o datalab: AGREGUE NO BIGQUERY, TREINE NO MODAL. O BigQuery
reduz bilhões de linhas ao recorte que interessa; só o recorte atravessa a rede. Mandar
tabela bruta para cá seria pagar leitura no BigQuery e transferência, para fazer na GPU
um filtro que o SQL faz de graça.
"""

import modal  # pyright: ignore[reportMissingImports]

app = modal.App("datalab-exemplo")

# A imagem do container remoto. Cresça isto conforme a necessidade -- torch, sklearn,
# transformers. Nada disso toca a sua máquina.
imagem = modal.Image.debian_slim(python_version="3.13").uv_pip_install("polars")


@app.function(gpu="T4", image=imagem)
def onde_estou() -> dict:
    """Confere que a GPU existe do outro lado. É o `datalab check` do Modal."""
    import subprocess

    saida = subprocess.run(
        ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
        capture_output=True,
        text=True,
        check=False,
    )
    return {"gpu": saida.stdout.strip() or saida.stderr.strip()}


@app.function(image=imagem)
def agregar(linhas: list[dict]) -> dict:
    """Exemplo do formato do contrato: entra recorte, sai resultado.

    Sem GPU de propósito -- a maior parte do trabalho não precisa de uma, e cobrar GPU
    para somar coluna é desperdício. Ponha gpu= só no que de fato usa CUDA.
    """
    import polars as pl

    df = pl.DataFrame(linhas)
    return {"linhas": df.height, "colunas": df.width}


@app.local_entrypoint()
def main() -> None:
    """Roda na SUA máquina; as funções acima rodam no Modal."""
    print("GPU remota:", onde_estou.remote())
    print("Agregação :", agregar.remote([{"a": 1, "b": 2}, {"a": 3, "b": 4}]))
