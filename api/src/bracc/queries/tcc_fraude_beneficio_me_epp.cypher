// ==============================================================================
// TCC BR-ACC | Trilha: Faturamento Acima do Limite Legal de Pequeno Porte (fraude_beneficio_me_epp)
// Terminologia Jurídica: Lei 14.133/21 Art. 4º, § 2º • LC 123/2006 Art. 3º
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 4º, § 2º (Limite de benefício ME/EPP); Lei Complementar nº 123/2006, Art. 3º, II e §§ 9º e 9º-A; Arts. 47 e 48.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp123.htm
// Jurisprudência / Referência Técnica Verificada: Acórdãos TCU nº 1.782/2012-Plenário, nº 1.370/2015-Plenário e nº 1.488/2022-Plenário: A participação em licitação com benefício exclusivo de ME/EPP após superação do teto legal de faturamento, mediante declaração falsa, enseja declaração de inidoneidade.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-34978
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-25233
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-135549
// Descrição Operacional do Filtro: Microempresas ou EPPs com faturamento público anual ou capital social excedendo o teto legal de R$ 4.800.000,00.
// ==============================================================================
MATCH (f:Fornecedor)
WHERE f.nome ENDS WITH ' ME' 
   OR f.nome ENDS WITH ' - ME' 
   OR f.nome ENDS WITH ' EPP' 
   OR f.nome ENDS WITH ' - EPP'
MATCH (f)-[:ASSINOU]->(c:Contrato)
WHERE c.data_assinatura IS NOT NULL
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND c.valor_final > 1.0 AND c.valor_final < 500000000.0
WITH f, substring(c.data_assinatura, 0, 4) AS ano_referencia,
     count(c) AS total_contratos,
     sum(c.valor_final) AS valor_total_ano,
     coalesce(f.capital_social, 0.0) AS capital_social,
     collect(c.id)[0] AS id_contrato_exemplo,
     collect(elementId(c))[0] AS id_no_contrato,
     max(c.data_assinatura) AS ultima_assinatura
WHERE valor_total_ano > 4800000.0 OR capital_social > 4800000.0
WITH coalesce(f.nome, f.razao_social, f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     capital_social,
     ano_referencia,
     total_contratos,
     valor_total_ano AS valor_contrato,
     4800000.0 AS teto_lei_vigente,
     round(valor_total_ano - 4800000.0, 2) AS valor_irregular,
     id_contrato_exemplo AS id_contrato,
     ultima_assinatura AS data_assinatura,
     elementId(f) AS id_no_fornecedor,
     id_no_contrato
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
  AND ($ano IS NULL OR ano_referencia = toString($ano))
RETURN id_contrato,
       nome_fornecedor,
       cnpj_fornecedor,
       capital_social,
       ano_referencia,
       total_contratos,
       valor_contrato,
       teto_lei_vigente,
       valor_irregular,
       data_assinatura,
       id_no_fornecedor,
       id_no_contrato
ORDER BY valor_irregular DESC, valor_contrato DESC
SKIP $offset
LIMIT $limit
