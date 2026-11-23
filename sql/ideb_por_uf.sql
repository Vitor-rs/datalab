-- IDEB médio por UF e rede, anos finais do ensino fundamental.
-- Roda com:  uv run datalab sql -f sql/ideb_por_uf.sql
--
-- Leve de propósito: esta tabela não tem partição, então só as colunas reduzem a conta
-- (o filtro de ano não muda os bytes). Rode `datalab sql --custo` antes e compare com o
-- que acontece se você trocar as colunas por SELECT *.
SELECT
    sigla_uf,
    rede,
    ROUND(AVG(ideb), 2) AS ideb_medio,
    COUNT(DISTINCT id_municipio) AS municipios
FROM `basedosdados.br_inep_ideb.municipio`
WHERE
    ano = 2025
    AND anos_escolares = 'finais (6-9)'
    AND rede IN ('estadual', 'municipal')
GROUP BY sigla_uf, rede
ORDER BY ideb_medio DESC
