# Capturas do BigQuery Explorer

Prints da árvore de datasets do projeto `basedosdados` (BigQuery), usados para mapear **quais datasets estão favoritados** (estrela cheia) e gerar o catálogo em [`catalogo/favoritos.md`](../../catalogo/favoritos.md).

## Inventário

| arquivo | horário | trecho (primeiro → último) | favoritos no print |
|---|---|---|---|
| `Captura de tela 2026-11-06 151149.png` | 15:11:49 | `af_afrobarometer_survey` → `au_aph_hansard` | — |
| `Captura de tela 2026-11-06 151218.png` | 15:12:18 | `au_apra_adi` → `br_bcb_sicor` | `br_abrinq_oca` |
| `Captura de tela 2026-11-06 151247.png` | 15:12:47 | `br_bcb_taxa_cambio` → `br_cgu_licitacao_contrato` | `br_bcb_taxa_cambio`, `br_bd_diretorios_brasil`, `br_camara_dados_abertos`, `br_capes_bolsas`, `br_cgu_beneficios_cidadao`, `br_cgu_emendas_parlamentares` |
| `Captura de tela 2026-11-06 151410.png` | 15:14:10 | `br_cgu_licitacao_contrato` → `br_ibge_ipca15` | `br_ibge_censo_2022` |
| `Captura de tela 2026-11-06 151437.png` | 15:14:37 | `br_ibge_ipp` → `br_inpe_queimadas` | `br_ibge_munic`, `br_ibge_pnadc`, `br_ibge_populacao`, `br_inep_ana`, `br_inep_avaliacao_alfabetizacao`, `br_inep_censo_educacao_superior`, `br_inep_censo_escolar`, `br_inep_educacao_especial`, `br_inep_enem`, `br_inep_formacao_docente`, `br_inep_saeb`, `br_inep_sinopse_estatistica_educacao_basica`, `br_inmet_bdmep` |
| `Captura de tela 2026-11-06 151454.png` | 15:14:54 | `br_inpe_sisam` → `br_mma_extincao` | `br_ipea_avs`, `br_me_caged`, `br_me_estoque_divida_publica` |
| `Captura de tela 2026-11-06 151523.png` | 15:15:23 | `br_mme_consumo_energia_eletrica` → `br_seeg_emissoes` | `br_observatorio_crianca_indicadores` |
| `Captura de tela 2026-11-06 151613.png` | 15:16:13 | `br_senado_cpipandemia` → `cl_res_empresas` | `br_simet_educacao_conectada`, `br_sp_gov_orcamento` |
| `Captura de tela 2026-11-06 151637.png` | 15:16:37 | `fr_colibre_decp` → `us_census_cbp` | — |
| `Captura de tela 2026-11-06 151705.png` | 15:17:05 | `us_census_cog` → `us_harvard_ned` | — |

## Como os favoritos foram extraídos

1. OCR das capturas com RapidOCR, obtendo nome do dataset e a estrela de cada linha (as estrelas aparecem como `★` cheia e `☆` vazia).
2. Detecção por pixels como conferência: janela de 19×19 px na coluna da estrela; estrela cheia tem ~45–51 pixels claros, vazia ~18–23. Estrela obstruída (tooltip) fica como `desconhecido`.
3. Alinhamento das linhas do print à lista viva de datasets do BigQuery (325 datasets, ordem do Explorer), garantindo que cada estrela caia no dataset certo.
4. Cruzamento com metadados (tabelas, linhas, bytes, colunas) e com o histórico de jobs para a coluna `ultima_utilizacao`.

## Limitações

- **2 datasets ficaram entre prints** (`dataset_new_arch`, `eu_fra_lgbt`): as linhas não aparecem em nenhuma captura.
- **3 datasets têm a estrela coberta pelo tooltip** do atalho: `br_me_siconfi`, `br_me_siorg`, `br_mec_prouni` (favorito `desconhecido`).
- **51 datasets do fim da lista** (`us_*` e `world_*` a partir de `us_hhs_nppes`) não foram fotografados.
- O console do BigQuery **não tem feature de favoritos por API**: a estrela é armazenada no frontend, então os prints são a fonte da verdade.
- Abrir uma tabela no console não gera job; `ultima_utilizacao` é a última **consulta** registrada no BigQuery, não a última visita.

## Observação

As imagens são registros de interface: não renomeie nem edite os arquivos, porque o catálogo [`catalogo/favoritos.csv`](../../catalogo/favoritos.csv) cita o nome de cada print na coluna `print`.
