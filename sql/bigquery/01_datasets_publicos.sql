-- ============================================================
-- BigQuery - Datasets públicos e controle de custo
--
-- Estes comandos NÃO rodam no DuckDB. Rode de dois jeitos:
--
--   1) CLI (mais rápido para testar):
--      bq query --use_legacy_sql=false 'SELECT ...'
--      bq query --use_legacy_sql=false --dry_run 'SELECT ...'   # só estima
--
--   2) Python (traz o resultado como DataFrame):
--      uv sync --group bq
--      gcloud auth application-default login
--      uv run python -c "from datalab.bq import bq; print(bq('SELECT 1 AS x'))"
--
-- REGRA DE OURO: no BigQuery você paga por BYTES LIDOS, não por linhas
-- retornadas. LIMIT não reduz o custo. O que reduz é ler menos colunas
-- e filtrar por coluna de partição. O free tier é 1 TB por mês.
-- Antes de rodar algo grande, sempre faça um dry run.
-- ============================================================

-- Nomes mais populares nos EUA. Dataset pequeno, bom para o primeiro teste.
SELECT
    name,
    SUM(number) AS total
FROM `bigquery-public-data.usa_names.usa_1910_2013`
WHERE gender = 'F'
GROUP BY name
ORDER BY total DESC
LIMIT 10;

-- SELECT * é o erro de custo mais comum: lê todas as colunas da tabela.
-- Compare o dry run das duas versões abaixo e veja a diferença de bytes.
SELECT name, number
FROM `bigquery-public-data.usa_names.usa_1910_2013`
LIMIT 10;

-- Tabela particionada por data: filtrar a coluna de partição corta o custo.
-- Sem o filtro em refresh_date, esta query varreria o histórico inteiro.
SELECT
    refresh_date,
    term,
    rank
FROM `bigquery-public-data.google_trends.top_terms`
WHERE refresh_date = DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY)
  AND rank <= 10
ORDER BY rank;

-- Sintaxe que o DuckDB não tem: STRUCT, ARRAY e UNNEST.
-- No BigQuery uma linha pode conter uma lista dentro dela.
SELECT
    corpus,
    ARRAY_AGG(word ORDER BY word_count DESC LIMIT 3) AS top_palavras
FROM `bigquery-public-data.samples.shakespeare`
WHERE word_count > 100
GROUP BY corpus
LIMIT 5;

-- Desfazendo a lista com UNNEST: volta a ser uma linha por palavra.
SELECT
    corpus,
    palavra
FROM (
    SELECT corpus, ARRAY_AGG(word ORDER BY word_count DESC LIMIT 3) AS palavras
    FROM `bigquery-public-data.samples.shakespeare`
    WHERE word_count > 100
    GROUP BY corpus
    LIMIT 5
), UNNEST(palavras) AS palavra;

-- Quanto EU já gastei: metadados do próprio projeto, custo zero.
SELECT
    creation_time,
    user_email,
    total_bytes_processed,
    ROUND(total_bytes_processed / POW(1024, 3), 3) AS gib_lidos,
    query
FROM `region-us`.INFORMATION_SCHEMA.JOBS_BY_PROJECT
WHERE creation_time > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
  AND job_type = 'QUERY'
ORDER BY total_bytes_processed DESC
LIMIT 10;

-- ============================================================
-- DESAFIOS
--
-- 1. Faça o dry run de um SELECT * em usa_names e de um SELECT com duas
--    colunas. Anote os bytes de cada um.
-- 2. Traga o top 20 de nomes masculinos para o DuckDB local com
--    datalab.bq.para_duckdb e cruze com alguma tabela sua.
-- 3. Em google_trends.top_terms, compare o dry run com e sem o filtro
--    de refresh_date. Por que a diferença é tão grande?
-- ============================================================
