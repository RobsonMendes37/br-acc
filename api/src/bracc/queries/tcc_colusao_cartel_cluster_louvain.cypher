// ==============================================================================
// TCC BR-ACC | Trilha: Comunidade Fechada de Coocorrência em Licitações (colusao_cartel_cluster_louvain)
// Terminologia Jurídica: Lei 12.529/11 Art. 36 • Art. 337-F CP • Louvain
// Fundamentação Legal Verificada: Lei nº 12.529/2011, Art. 36, I; Código Penal, Art. 337-F; Lei nº 14.133/2021, Art. 14, IV; Guia CADE de Combate a Cartéis.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12529.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/decreto-lei/del2848compilado.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 834/2014-Plenário e Acórdão TCU nº 80/2020-Plenário: A formação de comunidades fechadas de colicitação, combinada com indícios convergentes, fundamenta apuração de cartel e declaração de inidoneidade.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-14471
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
//   - Fonte oficial: https://www.gov.br/cade/pt-br/centrais-de-conteudo/publicacoes-institucionais/guias-do-cade/guia-de-combate-a-carteis-em-licitacoes.pdf
// Descrição Operacional do Filtro: Grupos de fornecedores identificados por detecção de comunidades não supervisionada participando coordenadamente das mesmas licitações.
// ==============================================================================
MATCH (f1:Fornecedor)
WHERE f1.pagerank_centrality >= 0.002
MATCH (f1)-[:ENVIOU_PROPOSTA]->(e:Edital)<-[:ENVIOU_PROPOSTA]-(f2:Fornecedor)
WHERE f1.louvain_cluster = f2.louvain_cluster AND f1.cnpj < f2.cnpj
  AND substring(coalesce(f1.cnpj, ''), 0, 8) <> substring(coalesce(f2.cnpj, ''), 0, 8)
  AND coalesce(e.flag_outlier_extremo, false) = false
  AND ($ano IS NULL OR substring(coalesce(e.data_publicacao, ''), 0, 4) = toString($ano))
WITH f1.louvain_cluster AS cluster_id,
     f1,
     f2,
     count(DISTINCT e) AS editais_co_concorridos,
     collect(DISTINCT coalesce(e.orgao_nome, e.ug_nome, 'Órgão Licitante'))[0] AS orgao_nome,
     collect(DISTINCT coalesce(e.orgao_cnpj, e.ug_codigo, '00000000000000'))[0] AS orgao_cnpj,
     sum(coalesce(e.valor_estimado, 0.0)) AS volume_estimado
WHERE editais_co_concorridos >= 3
  AND ($min_value IS NULL OR volume_estimado >= $min_value)
  AND ($max_value IS NULL OR volume_estimado <= $max_value)
RETURN cluster_id,
       coalesce(f1.nome, f1.razao_social, 'Fornecedor ' + f1.cnpj) AS fornecedor_1,
       f1.cnpj AS cnpj_1,
       coalesce(f1.nome, f1.razao_social, 'Fornecedor ' + f1.cnpj) AS nome_fornecedor,
       f1.cnpj AS cnpj_fornecedor,
       f1.pagerank_centrality AS pagerank_1,
       coalesce(f2.nome, f2.razao_social, 'Fornecedor ' + f2.cnpj) AS fornecedor_2,
       f2.cnpj AS cnpj_2,
       f2.pagerank_centrality AS pagerank_2,
       orgao_nome,
       orgao_cnpj,
       volume_estimado AS valor_contrato,
       editais_co_concorridos,
       elementId(f1) AS id_no_fornecedor
ORDER BY editais_co_concorridos DESC, pagerank_1 DESC
SKIP $offset
LIMIT $limit
