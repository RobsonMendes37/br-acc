// ==============================================================================
// TCC BR-ACC | Trilha: Co-Vencedor Recorrente em Editais Competitivos (co_vencedor_recorrente_competitivo)
// Terminologia Jurídica: Art. 337-F CP • Lei 12.529/11 Art. 36
// Fundamentação Legal Verificada: Código Penal, Art. 337-F (Frustração do caráter competitivo); Lei nº 12.529/2011, Art. 36, I; Guia CADE de Combate a Cartéis; Diretrizes OCDE.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/decreto-lei/del2848compilado.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12529.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 80/2020-Plenário, Acórdão TCU nº 1.798/2024-Plenário e Guia CADE: A frequência anômala de encontro entre os mesmos concorrentes em certames distintos fundamenta diligências sobre divisão de lotes ou rotação.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-173170
//   - Fonte oficial: https://www.gov.br/cade/pt-br/centrais-de-conteudo/publicacoes-institucionais/guias-do-cade/guia-de-combate-a-carteis-em-licitacoes.pdf
//   - Fonte oficial: https://www.oecd.org/en/topics/sub-issues/fighting-bid-rigging-in-public-procurement.html
// Descrição Operacional do Filtro: Duplas de CNPJs distintos que se repetem conjuntamente no envio de propostas nos mesmos pregões e concorrências do PNCP.
// ==============================================================================
MATCH (f1:Fornecedor)
WHERE f1.pagerank_centrality >= 0.0025
  AND f1.cnpj IS NOT NULL AND NOT f1.cnpj STARTS WITH 'MIDES_NI'
MATCH (f1)-[p1:ENVIOU_PROPOSTA]->(e:Edital)<-[p2:ENVIOU_PROPOSTA]-(f2:Fornecedor)
WHERE f1.cnpj < f2.cnpj
  AND substring(f1.cnpj, 0, 8) <> substring(coalesce(f2.cnpj, ''), 0, 8)
  AND e.modalidade IN ['Pregão - Eletrônico', 'Concorrência - Eletrônica', 'Pregão - Presencial', 'Concorrência - Presencial']
  AND coalesce(e.flag_outlier_extremo, false) = false
  AND ($ano IS NULL OR substring(coalesce(e.data_publicacao, ''), 0, 4) = toString($ano))
WITH f1, f2,
     count(DISTINCT e) AS qtd_editais_juntos,
     sum(CASE WHEN p1.valor_proposta > 0.0 AND p1.valor_proposta < 1000000000.0 THEN p1.valor_proposta ELSE 0.0 END) AS volume_propostas_dupla,
     collect(DISTINCT e.id)[0] AS id_edital,
     collect(DISTINCT elementId(e))[0] AS id_no_edital,
     collect(DISTINCT coalesce(e.orgao_nome, e.orgao_superior, e.ug_nome, 'Órgão PNCP ' + split(coalesce(e.id, ''), '-')[0]))[0] AS orgao_nome,
     collect(DISTINCT coalesce(e.orgao_cnpj, e.ug_codigo, CASE WHEN e.id CONTAINS '-' THEN split(e.id, '-')[0] ELSE '00000000000000' END))[0] AS orgao_cnpj,
     max(coalesce(p1.data_resultado, e.data_publicacao)) AS data_assinatura
WHERE qtd_editais_juntos >= 5
  AND ($min_value IS NULL OR volume_propostas_dupla >= $min_value)
  AND ($max_value IS NULL OR volume_propostas_dupla <= $max_value)
RETURN coalesce(f1.nome, f1.razao_social, 'Fornecedor ' + f1.cnpj) AS nome_fornecedor,
       f1.cnpj AS cnpj_fornecedor,
       coalesce(f2.nome, f2.razao_social, 'Fornecedor ' + f2.cnpj) AS parceiro_recorrente,
       f2.cnpj AS cnpj_parceiro,
       orgao_nome,
       orgao_cnpj,
       id_edital,
       qtd_editais_juntos,
       round(volume_propostas_dupla, 2) AS volume_propostas_dupla,
       round(volume_propostas_dupla, 2) AS valor_contrato,
       data_assinatura,
       elementId(f1) AS id_no_fornecedor,
       id_no_edital
ORDER BY qtd_editais_juntos DESC, volume_propostas_dupla DESC
SKIP $offset
LIMIT $limit
