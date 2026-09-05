-- Nomes mais registrados na California, dataset publico usa_names.
-- Roda com:  uv run datalab sql -f sql/nomes_california.sql
--
-- Repare no WHERE state: ele nao reduz a conta. O BigQuery cobra pelos bytes das
-- COLUNAS lidas, e esta tabela nao e particionada por state -- o filtro economiza
-- tempo, nao dinheiro. Quem reduz custo aqui e citar menos colunas.
SELECT
    name,
    SUM(number) AS total
FROM `bigquery-public-data.usa_names.usa_1910_2013`
WHERE state = 'CA'
GROUP BY name
ORDER BY total DESC
LIMIT 10
