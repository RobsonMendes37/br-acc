// ==============================================================================
// TCC BR-ACC | Trilha: Contratação de Empresa com Acordo de Leniência (acordo_leniencia)
// Terminologia Jurídica: Lei 12.846/13 Art. 16 • Acordo de Leniência
// Fundamentação Legal Verificada: Lei nº 12.846/2013, Art. 16 (Acordo de Leniência na Lei Anticorrupção Empresarial); Lei nº 14.133/2021, Art. 160.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/lei/l12846.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 309/2023-Plenário e Acórdão TCU nº 234/2023-Plenário: A celebração de acordo de leniência exige monitoramento rigoroso das obrigações de integridade e cooperação probatória perante os órgãos de controle.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-146749
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-146230
// Descrição Operacional do Filtro: Fornecedores sob acordos de leniência da Lei Anticorrupção em contratos públicos.
// ==============================================================================
MATCH (c:Contrato)<-[:ASSINOU]-(f:Fornecedor)-[:POSSUI_ACORDO_LENIENCIA]->(l:Acordo_Leniencia)
WHERE coalesce(c.flag_outlier_extremo, false) = false
WITH c.id AS id_contrato,
     c.data_assinatura AS data_assinatura,
     c.valor_final AS valor_contrato,
     c.objeto AS objeto_contrato,
     coalesce(c.orgao_nome, 'Órgão Contratante') AS orgao_nome,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + coalesce(f.cnpj, 'S/N')) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     l.situacao AS situacao_leniencia,
     l.data_inicio AS data_inicio_leniencia,
     l.data_fim AS data_fim_leniencia,
     coalesce(l.orgao_responsavel, 'CGU/AGU') AS orgao_responsavel,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor,
     elementId(l) AS id_no_leniencia
WHERE ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
  AND ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
RETURN id_contrato, data_assinatura, valor_contrato, objeto_contrato, orgao_nome, nome_fornecedor, cnpj_fornecedor, situacao_leniencia, data_inicio_leniencia, data_fim_leniencia, orgao_responsavel, id_no_contrato, id_no_fornecedor, id_no_leniencia
ORDER BY valor_contrato DESC
SKIP $offset
LIMIT $limit
