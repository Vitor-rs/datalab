-- A licao de custo do BigQuery, em uma query.
-- Roda com:  uv run datalab sql --custo -f sql/custo_particao.sql
--
-- top_terms e particionada por refresh_date. Com o filtro abaixo, o BigQuery le so
-- as particoes citadas; sem ele, le a tabela inteira. Medido neste projeto:
--
--   3 colunas + filtro de particao :   41,4 MB
--   3 colunas, sem o filtro        :   1,57 GiB   (39x)
--   SELECT *, sem o filtro         :   3,13 GiB   (77x)
--
-- Confira voce mesmo: apague a linha do WHERE refresh_date e rode com --custo.
--
-- LIMIT nao ajuda: ele corta o que volta, nao o que e lido.
SELECT
    refresh_date,
    term,
    rank
FROM `bigquery-public-data.google_trends.top_terms`
WHERE refresh_date = DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY)
  AND rank <= 5
ORDER BY rank
