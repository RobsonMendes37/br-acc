// ==============================================================================
// TCC BR-ACC | Trilha: Prazo de Vigência Acima do Limite Ordinário (vigencia)
// Terminologia Jurídica: Lei 14.133/21 Arts. 106 e 107 • Limite Decenal
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Arts. 105, 106 e 107 (Duração dos contratos e teto quinquenal/decenal para serviços e fornecimentos contínuos); Lei nº 8.666/1993, Art. 57.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.214/2013-Plenário e Acórdão TCU nº 429/2010-2ª Câmara: Prorrogações contratuais em serviços contínuos exigem demonstração cabal de vantajosidade econômica e observância estrita dos limites máximos de duração.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-17124
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-18399
// Descrição Operacional do Filtro: Contratos com prazos de vigência superiores a 1.825 dias (5 anos).
// ==============================================================================
MATCH (c:Contrato)<-[:ASSINOU]-(f:Fornecedor)
OPTIONAL MATCH (e:Edital)<-[:GERADO_POR]-(c)
WHERE coalesce(c.flag_outlier_extremo, false) = false
WITH c, e, f,
     coalesce(c.data_vigencia_inicio, c.data_inicio_vigencia, c.vigencia_inicio, c.data_inicio) AS dt_ini_str,
     coalesce(c.data_vigencia_fim, c.data_fim_vigencia, c.vigencia_fim, c.data_fim) AS dt_fim_str
WHERE dt_ini_str IS NOT NULL AND dt_fim_str IS NOT NULL
  AND substring(dt_ini_str, 0, 10) <= substring(dt_fim_str, 0, 10)
WITH c, e, f, dt_ini_str, dt_fim_str,
     duration.inDays(date(substring(dt_ini_str, 0, 10)), date(substring(dt_fim_str, 0, 10))).days AS dias_vigencia
WHERE dias_vigencia > 1825
WITH c.id AS id_contrato,
     coalesce(e.id, 'SEM_EDITAL') AS id_edital,
     coalesce(c.data_assinatura, dt_ini_str) AS data_assinatura,
     dt_ini_str AS vigencia_inicio,
     dt_fim_str AS vigencia_fim,
     dias_vigencia,
     round(dias_vigencia / 365.25, 1) AS anos_vigencia,
     coalesce(c.valor_final, c.valor_acumulado, 0.0) AS valor_contrato,
     f.nome AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     elementId(c) AS id_no_contrato,
     elementId(e) AS id_no_edital,
     elementId(f) AS id_no_fornecedor,
     substring(coalesce(c.data_assinatura, dt_ini_str), 0, 4) AS ano_contrato
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
  AND ($ano IS NULL OR ano_contrato = toString($ano))
RETURN id_contrato, id_edital, data_assinatura, vigencia_inicio, vigencia_fim, dias_vigencia, anos_vigencia, valor_contrato, nome_fornecedor, cnpj_fornecedor, id_no_contrato, id_no_edital, id_no_fornecedor
ORDER BY dias_vigencia DESC, valor_contrato DESC
SKIP $offset
LIMIT $limit
