# 🧪 datalab

> Laboratório pessoal para estudar e praticar **dados** — engenharia, análise, ciência.
> Um lugar para abrir tabela, escrever SQL, testar hipótese e errar à vontade.

**Stack:** ☁️ BigQuery · 🦆 DuckDB · 🐻‍❄️ Polars · 📓 marimo · 📦 uv

```powershell
uv sync                                           # ambiente
uv run datalab check                              # confere credenciais
uv run datalab sql --custo -f sql/ideb_por_uf.sql # estima antes, de graça
uv run datalab sql -f sql/ideb_por_uf.sql         # primeira consulta
uv run marimo edit notebooks/00_comeco.py         # ponto de partida do estudo
uv run --group docs mkdocs serve                  # prévia local do site (MkDocs + Material + marimo)
```

**Fonte principal:** [Base dos Dados](https://basedosdados.org) — 1.978 tabelas públicas
catalogadas em [`catalogo/basedosdados.csv`](catalogo/basedosdados.csv), do INEP ao IBGE. O
recorte que você favoritou está em [`catalogo/favoritos.md`](catalogo/favoritos.md).

O trabalho pesado acontece na nuvem; a iteração, no seu computador. `custo()` estima o
preço da query **antes** de rodar, de graça.

📖 **[Guia completo →](docs/guide.md)**
