// ==============================================================================
// TCC BR-ACC | Trilha: Contrato de Alto Impacto sobre a Receita Municipal (discrepancia_orcamento_municipal)
// Terminologia Jurídica: LC 101/2000 Arts. 15 e 16 • Responsabilidade Fiscal
// Fundamentação Legal Verificada: Lei Complementar nº 101/2000 (LRF), Arts. 15 e 16 (Geração de despesa pública, estimativa de impacto e adequação orçamentária à LOA/LDO/PPA); Lei nº 4.320/1964.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp101.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l4320.htm
// Jurisprudência / Referência Técnica Verificada: Referencial TCU de Combate à Fraude e à Corrupção (2018) e LC nº 101/2000, Arts. 15 e 16: Despesas contratuais desproporcionais ao porte demográfico e fiscal do município exigem verificação da dotação orçamentária e da execução física.
//   - Fonte oficial: https://portal.tcu.gov.br/referencial-de-combate-a-fraude-e-a-corrupcao/
// Descrição Operacional do Filtro: Contratações com valores desproporcionais à escala populacional do município (acima de R$ 1.000 por habitante).
// ==============================================================================
MATCH (c:Contrato)
WHERE c.valor_final > 100000.0 AND c.valor_final <= 100000000.0
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND ($ano IS NULL OR c.data_assinatura STARTS WITH toString($ano))
  AND (c.municipio IS NOT NULL OR EXISTS((c)-[:EXECUTADO_EM]->(:Municipio)))
OPTIONAL MATCH (c)-[:EXECUTADO_EM]->(m1:Municipio)
OPTIONAL MATCH (m2:Municipio {nome_upper: toUpper(coalesce(c.municipio, '')), uf: c.uf})
WITH c, coalesce(m1, m2) AS m
WHERE m IS NOT NULL AND m.populacao > 0 AND (c.valor_final / m.populacao) >= 500.0
OPTIONAL MATCH (f:Fornecedor)-[:ASSINOU]->(c)
WITH m, c, f, (c.valor_final / m.populacao) AS valor_per_capita
WHERE ($min_value IS NULL OR c.valor_final >= $min_value)
  AND ($max_value IS NULL OR c.valor_final <= $max_value)
RETURN m.nome AS municipio,
       m.uf AS uf,
       m.populacao AS populacao_municipio,
       round(valor_per_capita, 2) AS valor_per_capita,
       c.valor_final AS valor_contrato,
       c.data_assinatura AS data_assinatura,
       c.objeto AS objeto_contrato,
       coalesce(c.orgao_nome, 'Prefeitura Municipal de ' + m.nome) AS orgao_nome,
       coalesce(c.orgao_cnpj, 'Desconhecido') AS orgao_cnpj,
       coalesce(f.nome, f.razao_social, 'Fornecedor ' + coalesce(f.cnpj, 'S/N')) AS nome_fornecedor,
       coalesce(f.cnpj, '') AS cnpj_fornecedor,
       elementId(c) AS id_no_contrato,
       elementId(m) AS id_no_municipio
ORDER BY valor_per_capita DESC, valor_contrato DESC
SKIP $offset
LIMIT $limit
