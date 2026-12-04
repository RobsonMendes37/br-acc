// ==============================================================================
// TCC BR-ACC | Trilha: Contratação Emergencial de Alto Valor (emergencia)
// Terminologia Jurídica: Lei 14.133/21 Art. 75, VIII • Limites da Emergência
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 75, inciso VIII (Contratação emergencial limitada à parcela indispensável e prazo máximo improrrogável de 1 ano).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.122/2017-Plenário e Acórdão TCU nº 202/2015-Plenário: A contratação emergencial decorrente de falta de planejamento ou desídia administrativa enseja responsabilização do gestor que lhe deu causa.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-41116
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-17276
// Descrição Operacional do Filtro: Contratações emergenciais de montantes vultosos ou milionários.
// ==============================================================================
MATCH (c:Contrato)
WHERE coalesce(c.flag_outlier_extremo, false) = false
  AND c.valor_final >= 100000.0 AND c.valor_final <= 500000000.0
  AND ($ano IS NULL OR c.data_assinatura STARTS WITH toString($ano))
  AND (toLower(coalesce(c.objeto, '')) CONTAINS 'emergênc' 
    OR toLower(coalesce(c.objeto, '')) CONTAINS 'calamidade'
    OR toLower(coalesce(c.objeto, '')) CONTAINS 'covid')
OPTIONAL MATCH (c)-[:GERADO_POR]->(e:Edital)
OPTIONAL MATCH (f:Fornecedor)-[:ASSINOU]->(c)
WHERE ($min_value IS NULL OR c.valor_final >= $min_value)
  AND ($max_value IS NULL OR c.valor_final <= $max_value)
RETURN c.id AS id_contrato,
       c.data_assinatura AS data_assinatura,
       e.id AS id_edital,
       coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
       c.orgao_cnpj AS orgao_cnpj,
       c.objeto AS objeto_contrato,
       c.valor_final AS valor_contrato,
       coalesce(f.nome, f.razao_social, 'Fornecedor ' + coalesce(f.cnpj, '')) AS nome_fornecedor,
       f.cnpj AS cnpj_fornecedor,
       elementId(c) AS id_no_contrato,
       elementId(e) AS id_no_edital,
       elementId(f) AS id_no_fornecedor
ORDER BY valor_contrato DESC, data_assinatura DESC
SKIP $offset
LIMIT $limit
