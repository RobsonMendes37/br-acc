// ==============================================================================
// TCC BR-ACC | Trilha: Proposta Vencedora com Desconto Muito Acima da Média (desconto_predatorio_inexequivel)
// Terminologia Jurídica: Lei 14.133/21 Art. 59, III • Súmula TCU nº 262
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 59, inciso III e § 2º (Propostas com preços manifestamente inexequíveis); Súmula TCU nº 262.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Súmula TCU nº 262: O critério matemático de inexequibilidade conduz a uma presunção relativa, devendo a Administração realizar diligência para dar à licitante oportunidade de demonstrar a exequibilidade da sua proposta.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/sumula/SUMULA-EJURIS-18913
// Descrição Operacional do Filtro: Contratos homologados com deságio excessivo (> 60% de desconto) em relação ao orçamento estimado.
// ==============================================================================
MATCH (e:Edital)<-[:GERADO_POR]-(c:Contrato)<-[:ASSINOU]-(f:Fornecedor)
WHERE ($ano IS NULL OR substring(c.data_assinatura, 0, 4) = toString($ano))
  AND e.valor_estimado >= 100000.0 AND e.valor_estimado <= 50000000.0
  AND c.valor_final >= 1000.0
  AND c.valor_final <= e.valor_estimado * 0.40
  AND c.valor_final < 1000000000.0
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND NOT toLower(coalesce(e.modalidade, '')) CONTAINS 'credenciamento'
  AND NOT toLower(coalesce(c.objeto, '')) CONTAINS 'credenciamento'
  AND NOT toLower(coalesce(c.objeto, '')) CONTAINS 'plant'
WITH c.id AS id_contrato,
     c.data_assinatura AS data_assinatura,
     e.id AS id_edital,
     e.valor_estimado AS valor_orcado,
     c.valor_final AS valor_contrato,
     round((1.0 - (c.valor_final / e.valor_estimado)) * 100, 1) AS percentual_desconto,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     coalesce(c.orgao_nome, e.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     coalesce(c.orgao_cnpj, e.orgao_cnpj, '00000000000000') AS orgao_cnpj,
     coalesce(c.objeto, e.objeto, 'Objeto Não Especificado') AS objeto,
     elementId(c) AS id_no_contrato,
     elementId(e) AS id_no_edital,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
RETURN id_contrato, data_assinatura, id_edital, valor_orcado, valor_contrato, 
       percentual_desconto, nome_fornecedor, cnpj_fornecedor, orgao_nome, orgao_cnpj,
       objeto, id_no_contrato, id_no_edital, id_no_fornecedor
ORDER BY percentual_desconto DESC, valor_orcado DESC
SKIP $offset
LIMIT $limit
