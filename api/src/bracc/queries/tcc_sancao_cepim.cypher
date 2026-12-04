// ==============================================================================
// TCC BR-ACC | Trilha: Repasse a Entidade Inscrita no CEPIM (sancao_cepim)
// Terminologia Jurídica: Lei 13.019/14 Arts. 39 e 73 • Impedimento no CEPIM
// Fundamentação Legal Verificada: Lei nº 13.019/2014, Arts. 39 e 73 (Impedimentos e sanções em parcerias MROSC); Decreto nº 11.531/2023, Art. 28 (CEPIM); Portaria Conjunta MGI/MF/CGU nº 33/2023.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2014/lei/l13019.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/decreto/d11531.htm
//   - Fonte oficial: https://www.gov.br/transferegov/pt-br/legislacao/portarias/portaria-conjunta-mgi-mf-cgu-no-33-de-30-de-agosto-de-2023
// Jurisprudência / Referência Técnica Verificada: Referencial TCU de Combate à Fraude e à Corrupção (2018) e Decreto nº 11.531/2023, Art. 28: A inscrição no CEPIM veda a celebração de convênios, contratos de repasse e parcerias voluntárias até a regularização das pendências.
//   - Fonte oficial: https://portal.tcu.gov.br/referencial-de-combate-a-fraude-e-a-corrupcao/
// Descrição Operacional do Filtro: Entidades sem fins lucrativos impedidas de firmar parcerias e convênios municipais/estaduais.
// ==============================================================================
MATCH (c:Contrato)<-[:ASSINOU]-(f:Fornecedor)-[:POSSUI_SANCAO_CEPIM]->(s:Sancao_CEPIM)
WHERE coalesce(c.flag_outlier_extremo, false) = false
WITH c.id AS id_contrato,
     c.data_assinatura AS data_assinatura,
     c.valor_final AS valor_contrato,
     c.objeto AS objeto_contrato,
     coalesce(c.orgao_nome, 'Órgão Contratante') AS orgao_nome,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + coalesce(f.cnpj, 'S/N')) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     s.motivo AS motivo_sancao,
     s.orgao_concedente AS orgao_sancionador,
     s.lei AS fundamentacao_legal,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor,
     elementId(s) AS id_no_sancao
WHERE ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
  AND ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
RETURN id_contrato, data_assinatura, valor_contrato, objeto_contrato, orgao_nome, nome_fornecedor, cnpj_fornecedor, motivo_sancao, orgao_sancionador, fundamentacao_legal, id_no_contrato, id_no_fornecedor, id_no_sancao
ORDER BY valor_contrato DESC
SKIP $offset
LIMIT $limit
