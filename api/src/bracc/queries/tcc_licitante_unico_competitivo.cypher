// ==============================================================================
// TCC BR-ACC | Trilha: Licitante Único Recorrente em Certames Competitivos (PNCP) (licitante_unico_competitivo)
// Terminologia Jurídica: Lei 14.133/21 Arts. 5º e 11, II • Competitividade
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 5º e Art. 11, inciso II (Princípios da Competitividade e Isonomia); Indicador DIGIWHIST CRI (Single Bidding).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 7.289/2022-1ª Câmara e Acórdão TCU nº 1.466/2025-Plenário: A recorrência de pregões e concorrências com apenas um proponente demanda exame das cláusulas editalícias de habilitação e especificações restritivas.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-141602
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-186134
//   - Fonte oficial: https://www.govtransparency.eu/corruption-risk-index/
// Descrição Operacional do Filtro: Fornecedores que figuram repetidamente como único proponente registrado em pregões e concorrências eletrônicas no PNCP (ENVIOU_PROPOSTA).
// ==============================================================================
MATCH (e:Edital)
WHERE e.valor_estimado >= 1000000.0 AND e.valor_estimado < 1000000000.0
  AND e.modalidade IN ['Pregão - Eletrônico', 'Concorrência - Eletrônica', 'Pregão - Presencial', 'Concorrência - Presencial']
  AND coalesce(e.flag_outlier_extremo, false) = false
  AND ($ano IS NULL OR substring(coalesce(e.data_publicacao, ''), 0, 4) = toString($ano))
MATCH (f:Fornecedor)-[p:ENVIOU_PROPOSTA]->(e)
WHERE f.cnpj IS NOT NULL AND NOT f.cnpj STARTS WITH 'MIDES_NI'
  AND NOT substring(f.cnpj, 0, 8) IN ['00000000', '00360305', '33683111', '42498600', '62577929', '34028316']
WITH e,
     collect(DISTINCT f) AS fs,
     sum(CASE WHEN p.valor_proposta > 0.0 AND p.valor_proposta < 1000000000.0 THEN p.valor_proposta ELSE 0.0 END) AS val_edital,
     max(coalesce(p.data_resultado, e.data_publicacao)) AS data_edital
WHERE size(fs) = 1 AND val_edital >= 100000.0
WITH fs[0] AS f,
     count(DISTINCT e) AS qtd_certames_unicos,
     sum(val_edital) AS valor_total_unico,
     max(data_edital) AS data_assinatura,
     collect(DISTINCT e.id)[0] AS id_edital,
     collect(DISTINCT elementId(e))[0] AS id_no_edital,
     collect(DISTINCT coalesce(e.orgao_nome, e.orgao_superior, e.ug_nome, 'Órgão PNCP ' + split(coalesce(e.id, ''), '-')[0]))[0] AS orgao_nome,
     collect(DISTINCT coalesce(e.orgao_cnpj, e.ug_codigo, CASE WHEN e.id CONTAINS '-' THEN split(e.id, '-')[0] ELSE '00000000000000' END))[0] AS orgao_cnpj
WHERE qtd_certames_unicos >= 2
  AND ($min_value IS NULL OR valor_total_unico >= $min_value)
  AND ($max_value IS NULL OR valor_total_unico <= $max_value)
RETURN coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
       f.cnpj AS cnpj_fornecedor,
       orgao_nome,
       orgao_cnpj,
       id_edital,
       qtd_certames_unicos,
       round(valor_total_unico, 2) AS valor_total_unico,
       round(valor_total_unico, 2) AS valor_contrato,
       data_assinatura,
       elementId(f) AS id_no_fornecedor,
       id_no_edital
ORDER BY qtd_certames_unicos DESC, valor_total_unico DESC
SKIP $offset
LIMIT $limit
