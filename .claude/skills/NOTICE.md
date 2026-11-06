# Skills do Google, curadas

Estas skills **não foram escritas aqui**. São do Google, licença Apache-2.0, publicadas
dentro da extensão `googlecloudtools.datacloud` do VS Code (Google Cloud Data Agent Kit).
O `license:` e o `publisher:` no frontmatter de cada `SKILL.md` preservam a atribuição.

O formato de Agent Skill do Google e o do Claude Code é o mesmo — `SKILL.md` com
frontmatter YAML. Por isso elas funcionam aqui sem adaptação nenhuma. Ficam em
`.claude/skills/` do projeto, e não em `~/.claude/skills/`, para viajarem no `git pull`
entre as máquinas.

## Por que só 5 das 36

A extensão traz 36. As 31 que ficaram de fora não são ruins — são para outro projeto:

| Grupo | Skills | Por que ficou fora |
|---|---|---|
| Orquestração | `gcp-composer-*`, `gcp-managed-airflow-*`, `gcp-managed-spark-upgrades`, `gcp-pipeline-*`, `gcp-data-pipelines`, `gcp-dataflow`, `gcp-spark`, `gcp-spark-troubleshooting` | Airflow, Composer e Dataproc são cerimônia de time. A pesquisa dos links de data engineering foi explícita: o orquestrador entra na quarta rodada, não na primeira |
| Transformação | `dataform-bigquery`, `dbt-bigquery`, `data-autocleaning` | Pressupõem Dataform ou dbt, que este projeto não usa |
| Front-end | `building-data-apps` | React e Streamlit; a decisão foi não ter front-end enquanto não houver outra pessoa para usar |
| Storage | `google-cloud-storage-basics`, `google-cloud-storage-bucket-architect`, `google-cloud-storage-fuse`, `gcs-security-assessment` | `google-cloud-storage` saiu das dependências por não ter uso |
| Governança/custos | `enforcing-resource-attribution` | Atribuição de custo de recursos é tema de time; aqui há uma conta de faturamento só |
| Conflito | `managing-python-dependencies` | Este projeto usa `uv` com regras próprias; guia genérico de dependência pode brigar |
| Fora de escopo | `bigquery-graph-author`, `bigquery-graph-query`, `bigquery-data-transfer-service`, `federate-lakehouse-catalog`, `bigquery-bigframes`, `bigtable-basics`, `notebook-guidance`, `skill-repair` | Grafos, DTS, Iceberg, bigframes (avaliado e recusado), Bigtable e Jupyter (migramos para marimo) |
| Depois | `bigquery-ai-ml`, `ml-best-practices` | Valem quando o trabalho de ML começar, provavelmente no Modal |

Adicionar qualquer uma delas é copiar a pasta — nada mais.

## Atualizar quando o Google publicar versão nova

```bash
uv run datalab skills --sync
```

Ou à mão, de onde a extensão instala:

```
%USERPROFILE%\.vscode\extensions\googlecloudtools.datacloud-<versao>\antigravity\skills\
```

As cópias aqui são um retrato de uma versão. Elas **não** se atualizam sozinhas quando a
extensão atualiza — é por isso que o comando de sync existe.
