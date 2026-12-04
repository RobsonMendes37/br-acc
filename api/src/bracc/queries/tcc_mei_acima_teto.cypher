// ==============================================================================
// TCC BR-ACC | Trilha: Contratação de MEI Acima do Limite Anual de Receita (mei_acima_teto)
// Terminologia Jurídica: LC 123/2006 Art. 18-A • Teto Anual de R$ 81.000,00
// Fundamentação Legal Verificada: Lei Complementar nº 123/2006, Art. 18-A (Enquadramento e teto de receita bruta do MEI); Lei nº 14.133/2021, Art. 4º, § 2º.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp123.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.782/2012-Plenário e Acórdão TCU nº 1.488/2022-Plenário: O usufruto de tratamento favorecido sem o preenchimento dos requisitos legais de porte ou mediante declaração falsa enseja declaração de inidoneidade.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-34978
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-135549
// Descrição Operacional do Filtro: Microempreendedores Individuais com faturamento anual em contratos públicos superando o teto legal de R$ 81 mil.
// ==============================================================================
MATCH (f:Fornecedor)-[:ASSINOU]->(c:Contrato)
WHERE (f.porte = 'MEI' OR f.nome =~ '(?i).*\\bMEI\\b.*' OR f.nome =~ '(?i).*\\bMICROEMPREENDEDOR\\b.*' OR f.nome =~ '^[0-9]{2}\\.[0-9]{3}\\.[0-9]{3}\\s+.*')
  AND f.cnpj IS NOT NULL AND size(f.cnpj) = 14
  AND c.data_assinatura IS NOT NULL
  AND c.valor_final > 1.0 AND c.valor_final < 100000000.0
  AND coalesce(c.flag_outlier_extremo, false) = false
WITH f, substring(c.data_assinatura, 0, 4) AS ano_contrato,
     count(c) AS total_contratos,
     sum(c.valor_final) AS valor_total_ano,
     collect(c.id)[0] AS id_contrato_exemplo,
     collect(elementId(c))[0] AS id_no_contrato,
     max(c.data_assinatura) AS ultima_assinatura
WHERE valor_total_ano > 81000.0
WITH f.nome AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     ano_contrato AS ano_referencia,
     total_contratos,
     valor_total_ano AS valor_contrato,
     81000.0 AS teto_lei_vigente,
     round(valor_total_ano - 81000.0, 2) AS valor_irregular,
     id_contrato_exemplo AS id_contrato,
     ultima_assinatura AS data_assinatura,
     elementId(f) AS id_no_fornecedor,
     id_no_contrato
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
  AND ($ano IS NULL OR ano_referencia = toString($ano))
RETURN id_contrato, nome_fornecedor, cnpj_fornecedor, ano_referencia, total_contratos, valor_contrato, teto_lei_vigente, valor_irregular, data_assinatura, id_no_fornecedor, id_no_contrato
ORDER BY valor_irregular DESC
SKIP $offset
LIMIT $limit
