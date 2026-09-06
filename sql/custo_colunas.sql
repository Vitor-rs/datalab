-- A lição de custo, na sua fonte principal.
-- Roda com:  uv run datalab sql --custo -f sql/custo_colunas.sql
--
-- O BigQuery cobra pelos bytes das COLUNAS lidas. A tabela abaixo tem 455 colunas;
-- pedir 4 custa uma fração de pedir todas. Meça você mesmo:
--
--   1. rode como está, com --custo
--   2. troque a lista de colunas por *  e rode de novo
--
-- LIMIT não muda nada: ele corta o que volta, não o que é lido.
SELECT
    ano,
    sigla_uf,
    rede,
    tipo_localizacao
FROM `basedosdados.br_inep_censo_escolar.escola`
WHERE ano = 2023
