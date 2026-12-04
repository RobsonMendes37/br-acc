// ==============================================================================
// TCC BR-ACC | Trilha: Certame Competitivo com Participante Único (licitante_unico)
// Terminologia Jurídica: Lei 14.133/21 Arts. 5º e 11, II • Competitividade
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Arts. 5º e 11, II (Justa competição e isonomia); Indicador DIGIWHIST CRI (Single Bidding).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 7.289/2022-1ª Câmara e Acórdão TCU nº 1.466/2025-Plenário: A ocorrência sistemática de licitante único exige exame sobre exigências editalícias restritivas ou especificações que afastam competidores.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-141602
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-186134
//   - Fonte oficial: https://www.govtransparency.eu/corruption-risk-index/
// Descrição Operacional do Filtro: Pregões ou concorrências presenciais/eletrônicas com apenas uma proposta válida apresentada.
// ==============================================================================
MATCH (f:Fornecedor)-[p:ENVIOU_PROPOSTA]->(e:Edital)
WHERE e.modalidade IN ['Pregão - Eletrônico', 'Concorrência - Eletrônica', 'Concorrência - Presencial']
  AND coalesce(e.flag_outlier_extremo, false) = false
  AND ($ano IS NULL OR substring(coalesce(p.data_resultado, e.data_publicacao, ''), 0, 4) = toString($ano))
WITH e, 
     count(DISTINCT f) AS qtd_fornecedores, 
     collect(DISTINCT coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj))[0] AS nome_vencedor, 
     collect(DISTINCT f.cnpj)[0] AS cnpj_vencedor, 
     sum(p.valor_proposta) AS valor_total_contratado, 
     max(p.data_resultado) AS data_assinatura, 
     elementId(e) AS id_no_edital
WHERE qtd_fornecedores = 1
  AND valor_total_contratado > 250000.0
WITH e.id AS id_edital,
     e.objeto AS objeto_edital,
     e.modalidade AS modalidade_licitacao,
     nome_vencedor,
     cnpj_vencedor,
     nome_vencedor AS nome_fornecedor,
     cnpj_vencedor AS cnpj_fornecedor,
     coalesce(e.orgao_nome, e.orgao_superior, e.ug_nome, 'Órgão Licitante ' + coalesce(e.ug_codigo, e.id)) AS orgao_nome,
     coalesce(e.orgao_cnpj, e.ug_codigo, '00000000000000') AS orgao_cnpj,
     valor_total_contratado,
     valor_total_contratado AS valor_contrato,
     data_assinatura,
     id_no_edital
WHERE ($min_value IS NULL OR valor_total_contratado >= $min_value)
  AND ($max_value IS NULL OR valor_total_contratado <= $max_value)
RETURN id_edital, objeto_edital, modalidade_licitacao, nome_vencedor, cnpj_vencedor, 
       nome_fornecedor, cnpj_fornecedor, orgao_nome, orgao_cnpj, 
       valor_total_contratado, valor_contrato, data_assinatura, id_no_edital
ORDER BY valor_total_contratado DESC
SKIP $offset
LIMIT $limit
