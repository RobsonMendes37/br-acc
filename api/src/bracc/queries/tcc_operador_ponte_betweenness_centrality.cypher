// ==============================================================================
// TCC BR-ACC | Trilha: Fornecedor com Alta Intermediação entre Grupos Licitantes (operador_ponte_betweenness_centrality)
// Terminologia Jurídica: Art. 337-I Código Penal • Perturbação de Certame
// Fundamentação Legal Verificada: Código Penal, Art. 337-I (Perturbação de processo licitatório) e Art. 337-F; Lei nº 12.529/2011, Art. 36; Teoria dos Grafos (Betweenness Centrality).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/decreto-lei/del2848compilado.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12529.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 834/2014-Plenário e Acórdão TCU nº 80/2020-Plenário: É aplicável a declaração de inidoneidade mesmo a empresa que participe ou intermedeie o certame com intuito fraudulento sem se sagrar contratada.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-14471
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
// Descrição Operacional do Filtro: Empresas com altíssima centralidade de intermediação que atuam como elo conector entre diferentes panelinhas de licitação.
// ==============================================================================
MATCH (f:Fornecedor)
WHERE f.betweenness_centrality IS NOT NULL AND f.betweenness_centrality >= 0.001
OPTIONAL MATCH (f)-[:ASSINOU]->(c:Contrato)
WHERE coalesce(c.flag_outlier_extremo, false) = false
WITH f, 
     f.betweenness_centrality AS betweenness_score,
     count(DISTINCT c) AS total_contratos,
     coalesce(sum(c.valor_final), 0.0) AS valor_total_contratado,
     collect(DISTINCT coalesce(c.orgao_nome, 'Órgão de Contratação'))[0..3] AS orgaos_conectados
RETURN coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
       f.cnpj AS cnpj_fornecedor,
       coalesce(orgaos_conectados[0], 'Órgão de Contratação') AS orgao_nome,
       betweenness_score,
       f.pagerank_centrality AS pagerank_score,
       f.louvain_cluster AS cluster_id,
       total_contratos,
       valor_total_contratado,
       valor_total_contratado AS valor_contrato,
       orgaos_conectados,
       elementId(f) AS id_no_fornecedor
ORDER BY betweenness_score DESC, valor_total_contratado DESC
SKIP $offset
LIMIT $limit
