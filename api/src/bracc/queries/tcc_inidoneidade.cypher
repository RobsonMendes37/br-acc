// ==============================================================================
// TCC BR-ACC | Trilha: Contratação de Fornecedor Inscrito no CEIS (inidoneidade)
// Terminologia Jurídica: Lei 14.133/21 Art. 156, IV • Sanção de Inidoneidade
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 156, IV e § 5º; Código Penal, Art. 337-M (Contratação de empresa inidônea); Lei nº 8.666/1993, Art. 87, IV; Lei nº 10.520/2002, Art. 7º.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/decreto-lei/del2848compilado.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.793/2011-Plenário e Acórdão TCU nº 1.371/2025-Plenário: A Administração deve consultar previamente os cadastros de empresas inidôneas (CEIS/SICAF), cuja sanção impede contratações em todas as esferas federativas.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-28922
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-185771
// Descrição Operacional do Filtro: Contratos celebrados com fornecedores sancionados no CEIS.
// ==============================================================================
MATCH (e:Edital)<-[:GERADO_POR]-(c:Contrato)<-[:ASSINOU]-(f:Fornecedor)-[:POSSUI_SANCAO]->(s:Sancao_CEIS)
WHERE s.data_inicio <= c.data_assinatura AND (s.data_fim IS NULL OR s.data_fim >= c.data_assinatura)
  AND coalesce(c.flag_outlier_extremo, false) = false
WITH c.id AS id_contrato,
     e.id AS id_edital,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     s.tipo_sancao AS punicao,
     s.data_inicio AS data_inicio_punicao,
     s.data_fim AS data_fim_punicao,
     c.data_assinatura AS data_assinatura,
     c.valor_final AS valor_contrato,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor,
     elementId(s) AS id_no_sancao,
     elementId(e) AS id_no_edital
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
  AND ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
RETURN id_contrato, id_edital, nome_fornecedor, cnpj_fornecedor, orgao_nome, punicao, data_inicio_punicao, data_fim_punicao, data_assinatura, valor_contrato, id_no_contrato, id_no_fornecedor, id_no_sancao, id_no_edital
ORDER BY valor_contrato DESC
SKIP $offset
LIMIT $limit
