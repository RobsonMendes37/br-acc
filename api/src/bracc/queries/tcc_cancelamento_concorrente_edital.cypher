// ==============================================================================
// TCC BR-ACC | Trilha: Cancelamento de Concorrente em Pregão/Concorrência (cancelamento_concorrente_edital)
// Terminologia Jurídica: Lei 14.133/21 Art. 59 • Art. 337-F CP
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 59 (Julgamento e desclassificação motivada); Código Penal, Art. 337-F.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/decreto-lei/del2848compilado.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 754/2015-Plenário e Acórdão TCU nº 1.204/2024-Plenário: O cancelamento ou desclassificação reiterada de concorrentes em benefício de licitantes subsequentes demanda verificação das atas e diligências de formalismo moderado.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-16868
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-169834
// Descrição Operacional do Filtro: Editais competitivos no PNCP em que propostas concorrentes foram canceladas antes da adjudicação a outro proponente.
// ==============================================================================
MATCH (e:Edital)
WHERE e.valor_estimado >= 500000.0 AND e.valor_estimado < 1000000000.0
  AND e.modalidade IN ['Pregão - Eletrônico', 'Concorrência - Eletrônica', 'Pregão - Presencial', 'Concorrência - Presencial']
  AND coalesce(e.flag_outlier_extremo, false) = false
  AND ($ano IS NULL OR substring(coalesce(e.data_publicacao, ''), 0, 4) = toString($ano))
MATCH (f_canc:Fornecedor)-[pc:ENVIOU_PROPOSTA]->(e)
WHERE pc.situacao = 'Cancelado'
WITH e,
     count(DISTINCT f_canc) AS qtd_concorrentes_cancelados,
     collect(DISTINCT substring(coalesce(f_canc.cnpj, ''), 0, 8)) AS raizes_canc,
     max(coalesce(pc.data_resultado, e.data_publicacao)) AS data_canc
MATCH (f:Fornecedor)-[p:ENVIOU_PROPOSTA]->(e)
WHERE coalesce(p.situacao, 'Informado') <> 'Cancelado'
  AND f.cnpj IS NOT NULL AND NOT f.cnpj STARTS WITH 'MIDES_NI'
  AND NOT substring(f.cnpj, 0, 8) IN raizes_canc
  AND NOT substring(f.cnpj, 0, 8) IN ['00000000', '00360305', '33683111', '42498600', '62577929', '34028316']
  AND p.valor_proposta > 0.0 AND p.valor_proposta < 1000000000.0
WITH f, e, qtd_concorrentes_cancelados,
     sum(p.valor_proposta) AS valor_proposta_vencedora,
     max(coalesce(p.data_resultado, data_canc, e.data_publicacao)) AS data_assinatura
WHERE valor_proposta_vencedora >= 50000.0
  AND ($min_value IS NULL OR valor_proposta_vencedora >= $min_value)
  AND ($max_value IS NULL OR valor_proposta_vencedora <= $max_value)
RETURN coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
       f.cnpj AS cnpj_fornecedor,
       coalesce(e.orgao_nome, e.orgao_superior, e.ug_nome, 'Órgão PNCP ' + split(coalesce(e.id, ''), '-')[0]) AS orgao_nome,
       coalesce(e.orgao_cnpj, e.ug_codigo, CASE WHEN e.id CONTAINS '-' THEN split(e.id, '-')[0] ELSE '00000000000000' END) AS orgao_cnpj,
       e.id AS id_edital,
       e.modalidade AS modalidade_licitacao,
       qtd_concorrentes_cancelados,
       round(valor_proposta_vencedora, 2) AS valor_proposta_vencedora,
       round(valor_proposta_vencedora, 2) AS valor_contrato,
       data_assinatura,
       elementId(f) AS id_no_fornecedor,
       elementId(e) AS id_no_edital
ORDER BY qtd_concorrentes_cancelados DESC, valor_proposta_vencedora DESC
SKIP $offset
LIMIT $limit
