# Catálogo de favoritos — Base dos Dados

Gerado a partir de `favoritos.csv` + `basedosdados.csv` via `uv run datalab catalogo`.

## Resumo

- **322** datasets com tabelas em `basedosdados.csv`
- **27** datasets favoritados em `favoritos.csv`
- **3** datasets pendentes de verificação (`verificar`)

## Favoritos

| dataset | acesso | última consulta | tabelas | linhas | tamanho |
|---|---|---|---:|---:|---:|
| `br_abrinq_oca` | ok | 2026-09-07 16:34:24 | 1 | — | — |
| `br_bcb_taxa_cambio` | 🔒 sem acesso | — | 1 | — | — |
| `br_bd_diretorios_brasil` | ok | — | 23 | 74.822.809 | 14,72 GiB |
| `br_camara_dados_abertos` | ok | — | 29 | 15.195.534 | 3,81 GiB |
| `br_capes_bolsas` | ok | — | 1 | — | — |
| `br_cgu_beneficios_cidadao` | ok | — | 6 | 3.689.613.145 | 408,85 GiB |
| `br_cgu_emendas_parlamentares` | ok | — | 1 | 94.881 | 38,5 MiB |
| `br_ibge_censo_2022` | ok | — | 16 | 138.805.409 | 29,58 GiB |
| `br_ibge_munic` | ok | — | 7 | 278.346 | 78,7 MiB |
| `br_ibge_pnadc` | ok | — | 13 | 33.018.534 | 59,75 GiB |
| `br_ibge_populacao` | ok | — | 3 | 192.080 | 5,3 MiB |
| `br_inep_ana` | ok | 2026-09-07 00:47:08 | 4 | 224 | < 0,1 MiB |
| `br_inep_avaliacao_alfabetizacao` | ok | 2026-09-05 19:22:26 | 7 | 3.902.954 | 259,0 MiB |
| `br_inep_censo_educacao_superior` | ok | — | 3 | 3.891.339 | 5,69 GiB |
| `br_inep_censo_escolar` | ok | — | 5 | 43.369.601 | 19,16 GiB |
| `br_inep_educacao_especial` | ok | 2026-09-05 18:23:31 | 15 | 12.213.008 | 912,3 MiB |
| `br_inep_enem` | ok | — | 32 | 243.708.756 | 66,25 GiB |
| `br_inep_formacao_docente` | ok | — | 6 | 25 | < 0,1 MiB |
| `br_inep_saeb` | ok | — | 11 | 201.337.763 | 42,51 GiB |
| `br_inep_sinopse_estatistica_educacao_basica` | ok | — | 18 | 121.127.598 | 9,48 GiB |
| `br_inmet_bdmep` | ok | 2026-09-07 00:41:00 | 2 | 89.659.161 | 12,26 GiB |
| `br_ipea_avs` | ok | — | 1 | 319.681 | 187,7 MiB |
| `br_me_caged` | ok | — | 6 | 302.336.959 | 37,09 GiB |
| `br_me_estoque_divida_publica` | ok | — | 1 | — | — |
| `br_observatorio_crianca_indicadores` | sem tabelas | — | 0 | — | — |
| `br_simet_educacao_conectada` | ok | — | 1 | 137.914 | 56,8 MiB |
| `br_sp_gov_orcamento` | ok | — | 3 | — | — |

## Tabelas dos favoritos

### `br_abrinq_oca`

_Última consulta registrada: 2026-09-07 16:34:24_

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `municipio_primeira_infancia` | view | 6 | — | — |

### `br_bcb_taxa_cambio`  🔒 *sem acesso*

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `taxa_cambio` | table | 10 | — | — |

### `br_bd_diretorios_brasil`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `area_conhecimento` | table | 8 | 875 | 0,1 MiB |
| `cbo_1994` | table | 2 | 2.379 | 0,1 MiB |
| `cbo_2002` | table | 11 | 2.849 | 0,8 MiB |
| `cep` | table | 8 | 905.210 | 360,6 MiB |
| `cid_10` | table | 9 | 14.941 | 2,6 MiB |
| `cid_9` | table | 2 | 886 | < 0,1 MiB |
| `cnae_1` | table | 8 | 581 | 0,1 MiB |
| `cnae_2` | table | 14 | 1.356 | 0,4 MiB |
| `curso_superior` | table | 5 | 255 | < 0,1 MiB |
| `distrito_1991` | table | 4 | 8.855 | 0,3 MiB |
| `distrito_2000` | table | 4 | 9.849 | 0,4 MiB |
| `distrito_2010` | table | 4 | 10.283 | 0,4 MiB |
| `empresa` | table | 32 | 72.789.638 | 14,13 GiB |
| `escola` | table | 20 | 299.547 | 91,3 MiB |
| `etnia_indigena` | table | 2 | 264 | < 0,1 MiB |
| `instituicao_ensino_superior` | table | 7 | 6.589 | 0,5 MiB |
| `municipio` | table | 27 | 5.571 | 1,5 MiB |
| `natureza_juridica` | table | 3 | 103 | 0,1 MiB |
| `regiao` | table | 2 | 5 | < 0,1 MiB |
| `setor_censitario_2010` | table | 14 | 310.120 | 47,3 MiB |
| `setor_censitario_2022` | table | 22 | 452.340 | 95,1 MiB |
| `subatividade_ibge` | table | 2 | 286 | < 0,1 MiB |
| `uf` | table | 4 | 27 | < 0,1 MiB |

### `br_camara_dados_abertos`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `deputado` | table | 12 | 7.890 | 0,7 MiB |
| `deputado_ocupacao` | table | 6 | 37.838 | 2,3 MiB |
| `deputado_profissao` | table | 5 | 12.684 | 0,4 MiB |
| `despesa` | table | 25 | 5.231.327 | 1,27 GiB |
| `evento` | table | 11 | 62.877 | 32,8 MiB |
| `evento_orgao` | table | 3 | 63.013 | 1,2 MiB |
| `evento_presenca_deputado` | table | 4 | 2.809.524 | 81,5 MiB |
| `evento_requerimento` | table | 3 | 21.709 | 0,8 MiB |
| `frente` | table | 10 | 1.443 | 1,1 MiB |
| `frente_deputado` | table | 5 | 262.269 | 40,3 MiB |
| `funcionario` | table | 10 | 15.173 | 2,1 MiB |
| `legislatura` | table | 5 | 57 | < 0,1 MiB |
| `legislatura_mesa` | table | 13 | 155 | < 0,1 MiB |
| `licitacao` | table | 18 | 4.849 | 1,4 MiB |
| `licitacao_contrato` | table | 19 | 2.197 | 0,8 MiB |
| `licitacao_item` | table | 21 | 64.137 | 47,3 MiB |
| `licitacao_pedido` | table | 11 | 5.177 | 5,5 MiB |
| `licitacao_proposta` | table | 13 | 41.899 | 5,1 MiB |
| `orgao` | table | 11 | 3.888 | 1,1 MiB |
| `orgao_deputado` | table | 9 | 94.630 | 19,3 MiB |
| `proposicao_autor` | table | 8 | 1.923.291 | 112,4 MiB |
| `proposicao_microdados` | table | 25 | 996.194 | 720,5 MiB |
| `proposicao_tema` | table | 6 | 335.355 | 19,5 MiB |
| `sigla_partido` | view | 2 | — | — |
| `votacao` | table | 17 | 195.687 | 68,5 MiB |
| `votacao_objeto` | table | 10 | 827.836 | 1,15 GiB |
| `votacao_orientacao_bancada` | table | 5 | 101.336 | 12,6 MiB |
| `votacao_parlamentar` | table | 9 | 1.927.218 | 129,3 MiB |
| `votacao_proposicao` | table | 10 | 145.881 | 116,5 MiB |

### `br_capes_bolsas`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `mobilidade_internacional` | view | 58 | — | — |

### `br_cgu_beneficios_cidadao`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `auxilio_brasil` | table | 10 | 293.954.669 | 29,51 GiB |
| `auxilio_emergencial` | table | 14 | 491.136.014 | 55,94 GiB |
| `bolsa_familia_pagamento` | table | 10 | 1.495.223.596 | 151,78 GiB |
| `bpc` | table | 15 | 509.788.824 | 83,31 GiB |
| `garantia_safra` | table | 7 | 32.878.218 | 2,36 GiB |
| `novo_bolsa_familia` | table | 10 | 866.631.824 | 85,96 GiB |

### `br_cgu_emendas_parlamentares`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `microdados` | table | 25 | 94.881 | 38,5 MiB |

### `br_ibge_censo_2022`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `alfabetizacao_grupo_idade_sexo_raca` | table | 6 | 779.800 | 47,4 MiB |
| `cadastro_enderecos` | table | 35 | 109.783.988 | 21,23 GiB |
| `caracteristica_domicilio_grupo_idade_raca_destino_lixo` | table | 6 | 4.093.950 | 292,3 MiB |
| `caracteristica_domicilio_grupo_idade_raca_esgotamento_sanitario` | table | 6 | 5.263.650 | 371,7 MiB |
| `caracteristica_domicilio_grupo_idade_raca_ligacao_abastecimento_agua` | table | 6 | 9.942.450 | 1,11 GiB |
| `caracteristica_domicilio_grupo_idade_raca_tipo_domicilio` | table | 6 | 3.509.100 | 248,1 MiB |
| `dicionario` | table | 5 | 30 | < 0,1 MiB |
| `domicilio_recenseado` | table | 3 | 66.840 | 3,0 MiB |
| `indice_envelhecimento_raca` | table | 6 | 55.700 | 2,5 MiB |
| `municipio` | table | 13 | 5.570 | 0,5 MiB |
| `populacao_grupo_idade_sexo_raca` | table | 6 | 2.339.400 | 120,5 MiB |
| `populacao_grupo_idade_uf` | table | 3 | 378 | < 0,1 MiB |
| `populacao_idade_sexo` | table | 7 | 2.495.360 | 176,3 MiB |
| `setor_censitario` | table | 1423 | 468.099 | 6,01 GiB |
| `terra_indigena` | table | 6 | 602 | < 0,1 MiB |
| `territorio_quilombola` | table | 6 | 492 | < 0,1 MiB |

### `br_ibge_munic`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `atual_prefeito` | table | 12 | 33.399 | 2,6 MiB |
| `habitacao` | table | 306 | 66.808 | 33,1 MiB |
| `indicadores_perfil_gestor` | view | 13 | — | — |
| `indicadores_quantidade_vinculo` | view | 9 | — | — |
| `meio_ambiente` | table | 212 | 44.534 | 17,6 MiB |
| `recursos_gestao` | table | 202 | 38.958 | 12,1 MiB |
| `recursos_humanos` | table | 98 | 94.647 | 13,3 MiB |

### `br_ibge_pnadc`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `ano_brasil_grupo_idade` | view | 4 | — | — |
| `ano_brasil_raca_cor` | view | 4 | — | — |
| `ano_municipio_grupo_idade` | view | 5 | — | — |
| `ano_municipio_raca_cor` | view | 5 | — | — |
| `ano_regiao_grupo_idade` | view | 5 | — | — |
| `ano_regiao_metropolitana_grupo_idade` | view | 5 | — | — |
| `ano_regiao_metropolitana_raca_cor` | view | 5 | — | — |
| `ano_regiao_raca_cor` | view | 5 | — | — |
| `ano_uf_grupo_idade` | view | 5 | — | — |
| `ano_uf_raca_cor` | view | 5 | — | — |
| `educacao` | table | 279 | 1.662.054 | 2,79 GiB |
| `microdados` | table | 424 | 29.926.646 | 54,48 GiB |
| `rendimentos_outras_fontes` | table | 293 | 1.429.834 | 2,47 GiB |

### `br_ibge_populacao`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `brasil` | table | 2 | 35 | < 0,1 MiB |
| `municipio` | table | 4 | 191.099 | 5,3 MiB |
| `uf` | table | 3 | 946 | < 0,1 MiB |

### `br_inep_ana`

_Última consulta registrada: 2026-09-07 00:47:08_

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `aluno` | view | 79 | — | — |
| `dicionario` | table | 5 | 224 | < 0,1 MiB |
| `escola` | view | 46 | — | — |
| `prova` | view | 9 | — | — |

### `br_inep_avaliacao_alfabetizacao`

_Última consulta registrada: 2026-09-05 19:22:26_

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `alunos` | table | 12 | 3.867.999 | 256,1 MiB |
| `dicionario` | table | 5 | 27 | < 0,1 MiB |
| `meta_alfabetizacao_brasil` | table | 11 | 3 | < 0,1 MiB |
| `meta_alfabetizacao_municipio` | table | 13 | 10.704 | 1,1 MiB |
| `meta_alfabetizacao_uf` | table | 12 | 81 | < 0,1 MiB |
| `municipio` | table | 15 | 23.995 | 1,7 MiB |
| `uf` | table | 15 | 145 | < 0,1 MiB |

### `br_inep_censo_educacao_superior`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `curso` | table | 219 | 3.851.933 | 5,67 GiB |
| `dicionario` | table | 5 | 43 | < 0,1 MiB |
| `ies` | table | 73 | 39.363 | 21,5 MiB |

### `br_inep_censo_escolar`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `dicionario` | table | 5 | 375 | < 0,1 MiB |
| `docente` | view | 126 | — | — |
| `escola` | table | 455 | 4.272.656 | 6,58 GiB |
| `matricula` | view | 96 | — | — |
| `turma` | table | 76 | 39.096.570 | 12,59 GiB |

### `br_inep_educacao_especial`

_Última consulta registrada: 2026-09-05 18:23:31_

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `brasil_distorcao_idade_serie` | table | 3 | 45 | < 0,1 MiB |
| `brasil_taxa_rendimento` | table | 5 | 45 | < 0,1 MiB |
| `distorcao_idade_serie` | table | 4 | 1.215 | 0,1 MiB |
| `docente_aee` | table | 7 | 16.710 | 0,9 MiB |
| `docente_formacao` | table | 5 | 230.372 | 10,3 MiB |
| `etapa_ensino` | table | 6 | 2.784.180 | 254,4 MiB |
| `faixa_etaria` | table | 6 | 1.202.760 | 79,7 MiB |
| `localizacao` | table | 7 | 1.603.680 | 110,5 MiB |
| `matricula_aee` | table | 5 | 216 | < 0,1 MiB |
| `sexo_raca_cor` | table | 7 | 2.361.000 | 169,3 MiB |
| `taxa_rendimento` | table | 6 | 1.215 | 0,1 MiB |
| `tempo_ensino` | table | 7 | 1.603.680 | 113,6 MiB |
| `tipo_deficiencia` | table | 6 | 2.405.460 | 173,3 MiB |
| `uf_distorcao_idade_serie` | table | 4 | 1.215 | 0,1 MiB |
| `uf_taxa_rendimento` | table | 6 | 1.215 | 0,1 MiB |

### `br_inep_enem`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `dicionario` | table | 5 | 13.496 | 0,9 MiB |
| `microdados` | table | 63 | 108.132.056 | 40,76 GiB |
| `participantes` | table | 13 | 9.143.716 | 504,5 MiB |
| `questionario_socioeconomico_1998` | table | 138 | 150.944 | 44,0 MiB |
| `questionario_socioeconomico_1999` | table | 130 | 308.959 | 103,7 MiB |
| `questionario_socioeconomico_2000` | table | 128 | 378.421 | 122,8 MiB |
| `questionario_socioeconomico_2001` | table | 243 | 1.609.886 | 983,6 MiB |
| `questionario_socioeconomico_2002` | table | 220 | 1.820.404 | 793,8 MiB |
| `questionario_socioeconomico_2003` | table | 189 | 1.873.079 | 703,6 MiB |
| `questionario_socioeconomico_2004` | table | 206 | 1.542.165 | 597,4 MiB |
| `questionario_socioeconomico_2005` | table | 224 | 2.991.271 | 1,23 GiB |
| `questionario_socioeconomico_2006` | table | 224 | 3.743.370 | 1,54 GiB |
| `questionario_socioeconomico_2007` | table | 224 | 3.584.577 | 1,42 GiB |
| `questionario_socioeconomico_2008` | table | 224 | 4.018.050 | 1,60 GiB |
| `questionario_socioeconomico_2009` | table | 294 | 4.148.720 | 1,92 GiB |
| `questionario_socioeconomico_2010` | table | 58 | 4.611.614 | 444,3 MiB |
| `questionario_socioeconomico_2011` | table | 76 | 5.366.931 | 786,7 MiB |
| `questionario_socioeconomico_2012` | table | 63 | 5.791.065 | 755,3 MiB |
| `questionario_socioeconomico_2013` | table | 77 | 7.173.563 | 1,09 GiB |
| `questionario_socioeconomico_2014` | table | 77 | 8.722.248 | 1,26 GiB |
| `questionario_socioeconomico_2015` | table | 51 | 7.746.427 | 1,11 GiB |
| `questionario_socioeconomico_2016` | table | 51 | 8.627.179 | 1,23 GiB |
| `questionario_socioeconomico_2017` | table | 28 | 6.731.278 | 609,9 MiB |
| `questionario_socioeconomico_2018` | table | 28 | 5.513.733 | 499,6 MiB |
| `questionario_socioeconomico_2019` | table | 26 | 5.095.171 | 432,5 MiB |
| `questionario_socioeconomico_2020` | table | 26 | 5.783.109 | 484,0 MiB |
| `questionario_socioeconomico_2021` | table | 26 | 3.389.832 | 287,7 MiB |
| `questionario_socioeconomico_2022` | table | 26 | 3.476.105 | 295,1 MiB |
| `questionario_socioeconomico_2023` | table | 26 | 3.933.955 | 333,9 MiB |
| `questionario_socioeconomico_2024` | table | 24 | 4.332.944 | 343,0 MiB |
| `questionario_socioeconomico_2025` | table | 24 | 4.810.772 | 380,8 MiB |
| `resultados` | table | 66 | 9.143.716 | 3,81 GiB |

### `br_inep_formacao_docente`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `brasil` | view | 6 | — | — |
| `dicionario` | table | 5 | 25 | < 0,1 MiB |
| `escola` | view | 10 | — | — |
| `municipio` | view | 9 | — | — |
| `regiao` | view | 7 | — | — |
| `uf` | view | 8 | — | — |

### `br_inep_saeb`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `aluno_ef_2ano` | table | 38 | 305.422 | 53,6 MiB |
| `aluno_ef_5ano` | table | 243 | 47.145.686 | 13,91 GiB |
| `aluno_ef_9ano` | table | 267 | 54.557.089 | 17,00 GiB |
| `aluno_em_34ano` | table | 105 | 2.873.104 | 1,12 GiB |
| `brasil` | table | 17 | 1.050 | 0,1 MiB |
| `brasil_taxa_alfabetizacao` | table | 5 | 63 | < 0,1 MiB |
| `dicionario` | table | 5 | 6.560 | 0,4 MiB |
| `municipio` | table | 19 | 2.440.752 | 368,0 MiB |
| `proficiencia` | table | 21 | 93.981.653 | 10,07 GiB |
| `uf` | table | 18 | 24.868 | 3,4 MiB |
| `uf_taxa_alfabetizacao` | table | 6 | 1.516 | 0,1 MiB |

### `br_inep_sinopse_estatistica_educacao_basica`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `dicionario` | table | 5 | 88 | < 0,1 MiB |
| `docente_deficiencia` | table | 6 | 1.414.722 | 119,5 MiB |
| `docente_escolaridade` | table | 6 | 8.146.677 | 649,4 MiB |
| `docente_etapa_ensino` | table | 7 | 16.098.604 | 1,48 GiB |
| `docente_faixa_etaria_sexo` | table | 7 | 16.293.354 | 1,23 GiB |
| `docente_localizacao` | table | 7 | 18.771.250 | 1,27 GiB |
| `docente_regime_contrato` | table | 7 | 10.710.075 | 858,8 MiB |
| `educacao_especial_etapa_ensino` | table | 6 | 2.628.220 | 241,9 MiB |
| `educacao_especial_faixa_etaria` | table | 6 | 1.135.920 | 75,5 MiB |
| `educacao_especial_localizacao` | table | 7 | 1.514.560 | 104,4 MiB |
| `educacao_especial_sexo_raca_cor` | table | 7 | 2.227.320 | 159,7 MiB |
| `educacao_especial_tempo_ensino` | table | 7 | 1.514.560 | 107,2 MiB |
| `educacao_especial_tipo_deficiencia` | table | 6 | 2.294.060 | 165,3 MiB |
| `etapa_ensino_serie` | table | 7 | 9.800.616 | 939,1 MiB |
| `faixa_etaria` | table | 6 | 3.808.836 | 274,3 MiB |
| `localizacao` | table | 7 | 7.617.712 | 579,0 MiB |
| `sexo_raca_cor` | table | 7 | 11.226.168 | 884,6 MiB |
| `tempo_ensino` | table | 7 | 5.924.856 | 464,7 MiB |

### `br_inmet_bdmep`

_Última consulta registrada: 2026-09-07 00:41:00_

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `estacao` | table | 6 | 633 | 0,1 MiB |
| `microdados` | table | 22 | 89.658.528 | 12,26 GiB |

### `br_ipea_avs`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `municipio` | table | 92 | 319.681 | 187,7 MiB |

### `br_me_caged`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `dicionario` | table | 5 | 5.532 | 0,4 MiB |
| `microdados_antigos` | view | 41 | — | — |
| `microdados_antigos_ajustes` | view | 43 | — | — |
| `microdados_movimentacao` | table | 25 | 292.784.730 | 35,77 GiB |
| `microdados_movimentacao_excluida` | table | 30 | 643.166 | 105,0 MiB |
| `microdados_movimentacao_fora_prazo` | table | 27 | 8.903.531 | 1,22 GiB |

### `br_me_estoque_divida_publica`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `microdados` | view | 8 | — | — |

### `br_observatorio_crianca_indicadores`

_Dataset sem tabelas ou views listadas em `basedosdados.csv`._

### `br_simet_educacao_conectada`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `escola` | table | 54 | 137.914 | 56,8 MiB |

### `br_sp_gov_orcamento`

| tabela | tipo | colunas | linhas | tamanho |
|---|---|---:|---:|---:|
| `despesa` | view | 17 | — | — |
| `receita_arrecadada` | view | 7 | — | — |
| `receita_prevista` | view | 7 | — | — |

## Pendentes de verificação

Datasets com status `verificar` em `favoritos.csv` (estrela obstruída nas capturas originais):

| dataset | acesso | tabelas | tamanho |
|---|---|---:|---:|
| `br_me_siconfi` | ok | 19 | 13,62 GiB |
| `br_me_siorg` | ok | 1 | — |
| `br_mec_prouni` | ok | 2 | < 0,1 MiB |

## Consultas úteis

```sql
-- DuckDB: cruzar favoritos com metadados do catálogo
SELECT f.dataset, f.ultima_utilizacao, COUNT(b.tabela) AS tabelas,
       SUM(TRY_CAST(b.bytes AS BIGINT)) AS bytes
FROM read_csv_auto('catalogo/favoritos.csv') f
LEFT JOIN read_csv_auto('catalogo/basedosdados.csv') b USING (dataset)
WHERE f.status = 'favorito'
GROUP BY 1, 2
ORDER BY bytes DESC NULLS LAST;
```

```python
import polars as pl

favs = pl.read_csv("catalogo/favoritos.csv").filter(pl.col("status") == "favorito")
cat = pl.read_csv("catalogo/basedosdados.csv")
favs.join(cat, on="dataset", how="left")
```
