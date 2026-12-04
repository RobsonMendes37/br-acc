// ==============================================================================
// TCC BR-ACC | Trilha: Proposta Aderente ao Teto Orçamentário (PNCP) (proposta_no_teto_competitivo)
// Terminologia Jurídica: Lei 14.133/21 Arts. 11, III e 23 • Orçamento Estimado
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 11, inciso III e Art. 23 (Economicidade e pesquisa de preços de mercado); Diretrizes OCDE sobre Bid Rigging.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.704/2021-Plenário e Acórdão TCU nº 2.468/2025-Plenário: Propostas sistematicamente aderentes ao teto estimado sem redução em lances exigem auditoria sobre a pesquisa prévia de preços e o sigilo do orçamento.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-124101
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-192018
//   - Fonte oficial: https://www.oecd.org/en/topics/sub-issues/fighting-bid-rigging-in-public-procurement.html
// Descrição Operacional do Filtro: Propostas em pregões e concorrências cujo somatório ofertado permanece entre 98,5% e 102% do valor estimado oficial do edital.
// ==============================================================================
MATCH (e:Edital)
WHERE e.valor_estimado >= 500000.0 AND e.valor_estimado < 1000000000.0
  AND e.modalidade IN ['Pregão - Eletrônico', 'Concorrência - Eletrônica', 'Pregão - Presencial', 'Concorrência - Presencial']
  AND coalesce(e.flag_outlier_extremo, false) = false
  AND ($ano IS NULL OR substring(coalesce(e.data_publicacao, ''), 0, 4) = toString($ano))
MATCH (f:Fornecedor)-[p:ENVIOU_PROPOSTA]->(e)
WHERE f.cnpj IS NOT NULL AND NOT f.cnpj STARTS WITH 'MIDES_NI'
  AND NOT substring(f.cnpj, 0, 8) IN ['00000000', '00360305', '33683111', '42498600', '62577929', '34028316']
  AND p.valor_proposta > 0.0 AND p.valor_proposta < 1000000000.0
WITH f, e,
     sum(p.valor_proposta) AS valor_proposta_total,
     max(coalesce(p.data_resultado, e.data_publicacao)) AS data_assinatura
WHERE valor_proposta_total >= e.valor_estimado * 0.985
  AND valor_proposta_total <= e.valor_estimado * 1.02
  AND ($min_value IS NULL OR valor_proposta_total >= $min_value)
  AND ($max_value IS NULL OR valor_proposta_total <= $max_value)
RETURN coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
       f.cnpj AS cnpj_fornecedor,
       coalesce(e.orgao_nome, e.orgao_superior, e.ug_nome, 'Órgão PNCP ' + split(coalesce(e.id, ''), '-')[0]) AS orgao_nome,
       coalesce(e.orgao_cnpj, e.ug_codigo, CASE WHEN e.id CONTAINS '-' THEN split(e.id, '-')[0] ELSE '00000000000000' END) AS orgao_cnpj,
       e.id AS id_edital,
       e.modalidade AS modalidade_licitacao,
       round(e.valor_estimado, 2) AS valor_estimado,
       round(valor_proposta_total, 2) AS valor_proposta_total,
       round(valor_proposta_total, 2) AS valor_contrato,
       round((valor_proposta_total / e.valor_estimado) * 100.0, 2) AS percentual_do_teto,
       data_assinatura,
       elementId(f) AS id_no_fornecedor,
       elementId(e) AS id_no_edital
ORDER BY valor_proposta_total DESC
SKIP $offset
LIMIT $limit
