"""Processamento pesado em GPU no Modal, sem instalar nada pesado aqui.

    uv tool install modal      # uma vez, fora do projeto
    modal setup                # uma vez, se o token nao existir
    modal run nuvem/exemplo_gpu.py

Repare no que este arquivo NAO faz: ele nao adiciona uma linha ao pyproject.toml.
A imagem remota e declarada aqui dentro com modal.Image, entao torch e companhia sao
instalados no container do Modal, nunca no seu laptop de 8 GB. Por isso a pasta e
`nuvem/` e nao `modal/` -- uma pasta chamada modal sombrearia o pacote na hora do import.

O padrao que vale para o datalab: AGREGUE NO BIGQUERY, TREINE NO MODAL. O BigQuery
reduz bilhoes de linhas ao recorte que interessa; so o recorte atravessa a rede. Mandar
tabela bruta para ca seria pagar leitura no BigQuery e transferencia, para fazer na GPU
um filtro que o SQL faz de graca.
"""

import modal

app = modal.App("datalab-exemplo")

# A imagem do container remoto. Cresca isto conforme a necessidade -- torch, sklearn,
# transformers. Nada disso toca a sua maquina.
imagem = modal.Image.debian_slim(python_version="3.13").uv_pip_install("polars")


@app.function(gpu="T4", image=imagem)
def onde_estou() -> dict:
    """Confere que a GPU existe do outro lado. E o `datalab check` do Modal."""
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

    Sem GPU de proposito -- a maior parte do trabalho nao precisa de uma, e cobrar GPU
    para somar coluna e desperdicio. Ponha gpu= so no que de fato usa CUDA.
    """
    import polars as pl

    df = pl.DataFrame(linhas)
    return {"linhas": df.height, "colunas": df.width}


@app.local_entrypoint()
def main() -> None:
    """Roda na SUA maquina; as funcoes acima rodam no Modal."""
    print("GPU remota:", onde_estou.remote())
    print("Agregacao :", agregar.remote([{"a": 1, "b": 2}, {"a": 3, "b": 4}]))
