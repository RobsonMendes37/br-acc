// ==============================================================================
// TCC BR-ACC | Trilha: Fechamento Triádico Recorrente entre Concorrentes (triade_conluio_triangulo_licitatorio)
// Terminologia Jurídica: Lei 12.529/11 Art. 36 • Art. 337-F CP • Triadic Closure
// Fundamentação Legal Verificada: Lei nº 12.529/2011, Art. 36, I; Código Penal, Art. 337-F; Diretrizes OCDE sobre Bid Rigging.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12529.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/decreto-lei/del2848compilado.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 80/2020-Plenário e Acórdão TCU nº 834/2014-Plenário: O entrelaçamento triangular recorrente entre concorrentes em múltiplos certames reforça o conjunto de indícios convergentes para apuração de cartel.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-14471
//   - Fonte oficial: https://www.oecd.org/en/topics/sub-issues/fighting-bid-rigging-in-public-procurement.html
// Descrição Operacional do Filtro: Grupos fechados de concorrentes que disputam certames com coeficiente de agrupamento local extremo (Watts-Strogatz C >= 0.40).
// ==============================================================================
MATCH (f:Fornecedor)
WHERE f.clustering_coefficient IS NOT NULL AND f.clustering_coefficient >= 0.40
  AND f.triangles_count >= 10
OPTIONAL MATCH (f)-[:ASSINOU]->(c:Contrato)
WHERE ($ano IS NULL OR substring(c.data_assinatura, 0, 4) = toString($ano))
  AND c.valor_final < 1000000000.0 AND coalesce(c.flag_outlier_extremo, false) = false
WITH f, 
     count(DISTINCT c) AS total_contratos,
     coalesce(sum(c.valor_final), 0.0) AS valor_total_contratado,
     collect(DISTINCT coalesce(c.orgao_nome, 'Órgão Regional'))[0..3] AS orgaos_principais
WHERE ($min_value IS NULL OR valor_total_contratado >= $min_value)
  AND ($max_value IS NULL OR valor_total_contratado <= $max_value)
RETURN coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
       f.cnpj AS cnpj_fornecedor,
       coalesce(orgaos_principais[0], 'Órgão Regional de Licitação') AS orgao_nome,
       '00000000000000' AS orgao_cnpj,
       f.triangles_count AS triades_colusivas,
       f.clustering_coefficient AS clustering_coef,
       f.louvain_cluster AS cluster_id,
       f.pagerank_centrality AS pagerank_score,
       total_contratos,
       valor_total_contratado,
       valor_total_contratado AS valor_contrato,
       orgaos_principais,
       elementId(f) AS id_no_fornecedor
ORDER BY clustering_coef DESC, triades_colusivas DESC
SKIP $offset
LIMIT $limit
