# Skills do Google, curadas

Estas skills **não foram escritas aqui**. São do Google, licença Apache-2.0, publicadas
dentro da extensão `googlecloudtools.datacloud` do VS Code (Google Cloud Data Agent Kit).
O `license:` e o `publisher:` no frontmatter de cada `SKILL.md` preservam a atribuição.

O formato de Agent Skill do Google e o do Claude Code é o mesmo — `SKILL.md` com
frontmatter YAML. Por isso elas funcionam aqui sem adaptação nenhuma. Ficam em
`.claude/skills/` do projeto, e não em `~/.claude/skills/`, para viajarem no `git pull`
entre as máquinas.

## Skills mantidas neste laboratório

Mantivemos apenas as 2 skills diretamente úteis para consulta exploratória e segurança no
BigQuery:

- `accidental-data-loss-prevention`: exige confirmação explícita antes de operações destrutivas.
- `bigquery-sql`: boas práticas de otimização e poda de colunas no BigQuery.

Ficaram de fora todas as skills voltadas a pipelines corporativos (Composer, Airflow,
Dataproc, Dataflow, Dataform, dbt, Spark), serviços não usados no projeto (Bigtable, Spanner,
Cloud Storage, DTS, Iceberg), descoberta via Dataplex (o `.mcp.json` expõe apenas o
conector `bigquery`, e o acervo local está em `catalogo/basedosdados.csv`), mapeamento ETL
multi-tabela (`schema-mapping`) e guias de autenticação genéricos que divergem do fluxo
Windows/`uv run datalab check` do repositório.

## Atualizar quando o Google publicar versão nova

Copie a pasta da skill de onde a extensão instala no Windows:

```text
%USERPROFILE%\.vscode\extensions\googlecloudtools.datacloud-<versao>\antigravity\skills\
```

As cópias aqui são um retrato da versão instalada quando foram copiadas. Elas **não** se
atualizam sozinhas quando a extensão atualiza.
