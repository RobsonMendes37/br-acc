// ==============================================================================
// TCC BR-ACC | Trilha: Contrato de Alto Valor com Empresa de Capital Mínimo (capital_social_irrisorio_vultoso)
// Terminologia Jurídica: Lei 14.133/21 Art. 69, § 4º • Súmula TCU nº 275
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 69, § 4º (Capital social mínimo ou patrimônio líquido mínimo de até 10%); Súmula TCU nº 275.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.724/2025-Plenário e Súmula TCU nº 275: O art. 69, § 4º da Lei 14.133/2021 respalda a exigência não cumulativa de capital mínimo ou patrimônio líquido para assegurar solvência em contratos vultosos.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/sumula/SUMULA-EJURIS-22101
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-193580
// Descrição Operacional do Filtro: Empresas com capital social até R$ 1.000,00 que celebram contratos públicos superiores a R$ 1 milhão.
// ==============================================================================
MATCH (c:Contrato)
WHERE c.valor_final >= 1000000.0
  AND coalesce(c.flag_outlier_extremo, false) = false
MATCH (f:Fornecedor)-[:ASSINOU]->(c)
WHERE f.capital_social IS NOT NULL AND f.capital_social <= 1000.0 AND f.capital_social > 0.0
WITH f.nome AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     f.capital_social AS capital_social,
     c.valor_final AS valor_contratado,
     round(c.valor_final / f.capital_social, 1) AS razao_alavancagem_patrimonial,
     c.id AS id_contrato,
     c.orgao_nome AS orgao_contratante,
     c.data_assinatura AS data_assinatura,
     c.objeto AS objeto_contrato,
     elementId(f) AS id_no_fornecedor,
     elementId(c) AS id_no_contrato
WHERE ($min_value IS NULL OR valor_contratado >= $min_value)
  AND ($max_value IS NULL OR valor_contratado <= $max_value)
  AND ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
RETURN nome_fornecedor, cnpj_fornecedor, capital_social, valor_contratado, 
       razao_alavancagem_patrimonial, id_contrato, orgao_contratante, data_assinatura, objeto_contrato, id_no_fornecedor, id_no_contrato
ORDER BY razao_alavancagem_patrimonial DESC
SKIP $offset
LIMIT $limit
