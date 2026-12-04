// ==============================================================================
// TCC BR-ACC | Trilha: Padrão de Proposta Secundária sem Disputa Efetiva (cover_bidding)
// Terminologia Jurídica: Art. 337-F Código Penal • Frustração de Concorrência
// Fundamentação Legal Verificada: Código Penal, Art. 337-F (Frustração do caráter competitivo de licitação); Lei nº 12.529/2011, Art. 36; Diretrizes OCDE sobre Bid Rigging.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/decreto-lei/del2848compilado.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12529.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 80/2020-Plenário, Acórdão TCU nº 834/2014-Plenário e Guia CADE: A participação de proponente com lances sistematicamente superiores apenas para simular disputa integra o conjunto de indícios convergentes de cartel.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-14471
//   - Fonte oficial: https://www.oecd.org/en/topics/sub-issues/fighting-bid-rigging-in-public-procurement.html
// Descrição Operacional do Filtro: Duplas de concorrentes onde uma sempre vence e a parceira apresenta propostas de cobertura desclassificadas.
// ==============================================================================
MATCH (vencedor:Fornecedor)-[p1:ENVIOU_PROPOSTA]->(e:Edital)<-[p2:ENVIOU_PROPOSTA]-(cobertura:Fornecedor)
WHERE p1.classificacao = 1 AND p2.classificacao > 1
  AND coalesce(e.flag_outlier_extremo, false) = false
  AND elementId(vencedor) <> elementId(cobertura)
  AND substring(coalesce(vencedor.cnpj, ''), 0, 8) <> substring(coalesce(cobertura.cnpj, ''), 0, 8)
  AND ($ano IS NULL OR substring(coalesce(p1.data_resultado, e.data_publicacao, ''), 0, 4) = toString($ano))
WITH vencedor, cobertura, 
     count(DISTINCT e) AS total_disputas_juntos,
     sum(p1.valor_proposta) AS volume_financeiro_vencedor,
     collect(DISTINCT e.id)[0..3] AS editais_amostra,
     collect(DISTINCT coalesce(e.orgao_nome, e.ug_nome, 'Órgão Licitante'))[0] AS orgao_nome,
     collect(DISTINCT coalesce(e.orgao_cnpj, e.ug_codigo, '00000000000000'))[0] AS orgao_cnpj
WHERE total_disputas_juntos >= 2
  AND ($min_value IS NULL OR volume_financeiro_vencedor >= $min_value)
  AND ($max_value IS NULL OR volume_financeiro_vencedor <= $max_value)

// Validar que o concorrente de cobertura praticamente NUNCA ganha do vencedor no grafo
OPTIONAL MATCH (cobertura)-[p3:ENVIOU_PROPOSTA]->(e2:Edital)<-[p4:ENVIOU_PROPOSTA]-(vencedor)
WHERE p3.classificacao = 1 AND p4.classificacao > 1
WITH vencedor, cobertura, total_disputas_juntos, volume_financeiro_vencedor, editais_amostra,
     orgao_nome, orgao_cnpj,
     count(DISTINCT e2) AS vitorias_cobertura
WHERE vitorias_cobertura = 0

RETURN coalesce(vencedor.nome, vencedor.razao_social, 'Fornecedor ' + vencedor.cnpj) AS nome_fornecedor_vencedor,
       vencedor.cnpj AS cnpj_fornecedor_vencedor,
       coalesce(vencedor.nome, vencedor.razao_social, 'Fornecedor ' + vencedor.cnpj) AS nome_fornecedor,
       vencedor.cnpj AS cnpj_fornecedor,
       coalesce(cobertura.nome, cobertura.razao_social, 'Fornecedor ' + cobertura.cnpj) AS nome_fornecedor_cobertura,
       cobertura.cnpj AS cnpj_fornecedor_cobertura,
       orgao_nome,
       orgao_cnpj,
       total_disputas_juntos,
       vitorias_cobertura,
       volume_financeiro_vencedor,
       volume_financeiro_vencedor AS valor_contrato,
       editais_amostra,
       elementId(vencedor) AS id_no_vencedor,
       elementId(vencedor) AS id_no_fornecedor,
       elementId(cobertura) AS id_no_cobertura
ORDER BY total_disputas_juntos DESC, volume_financeiro_vencedor DESC
SKIP $offset
LIMIT $limit
