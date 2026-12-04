// ==============================================================================
// TCC BR-ACC | Trilha: Item Licitado com Desconto Atípico Frente ao Estimado (desconto_predatorio_proposta_pncp)
// Terminologia Jurídica: Lei 14.133/21 Art. 59, III • Súmula TCU nº 262
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 59, III e § 2º (Aferição de inexequibilidade de propostas); Súmula TCU nº 262.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Súmula TCU nº 262: A presunção de inexequibilidade por deságio acentuado frente ao valor estimado é relativa, impondo à Administração diligenciar para confirmar a viabilidade econômica e afastar risco de jogo de planilha futuro.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/sumula/SUMULA-EJURIS-18913
// Descrição Operacional do Filtro: Propostas com desconto superior a 50% em itens individuais de editais do Compras.gov.br.
// ==============================================================================
MATCH (f:Fornecedor)-[p:ENVIOU_PROPOSTA]->(e:Edital)
WHERE p.desconto IS NOT NULL AND p.desconto >= 50.0 AND p.classificacao = 1
  AND coalesce(e.flag_outlier_extremo, false) = false
  AND ($ano IS NULL OR substring(coalesce(p.data_resultado, e.data_publicacao, ''), 0, 4) = toString($ano))
  AND p.valor_proposta > 0.0 AND p.valor_proposta < 1000000000.0
  AND NOT (toLower(coalesce(e.objeto, '')) CONTAINS 'passagem' OR toLower(coalesce(e.objeto, '')) CONTAINS 'viage')
WITH coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     coalesce(e.orgao_nome, e.orgao_superior, e.ug_nome, 'Órgão Licitante ' + coalesce(e.ug_codigo, e.id)) AS orgao_nome,
     coalesce(e.orgao_cnpj, e.ug_codigo, '00000000000000') AS orgao_cnpj,
     e.id AS id_edital,
     p.item AS numero_item,
     p.desconto AS percentual_desconto,
     p.valor_proposta AS valor_ofertado,
     p.valor_proposta AS valor_contrato,
     p.situacao AS situacao_proposta,
     p.data_resultado AS data_assinatura,
     elementId(f) AS id_no_fornecedor,
     elementId(e) AS id_no_edital
WHERE ($min_value IS NULL OR valor_ofertado >= $min_value)
  AND ($max_value IS NULL OR valor_ofertado <= $max_value)
RETURN nome_fornecedor, cnpj_fornecedor, orgao_nome, orgao_cnpj, id_edital, numero_item, 
       percentual_desconto, valor_ofertado, valor_contrato, situacao_proposta, data_assinatura,
       id_no_fornecedor, id_no_edital
ORDER BY percentual_desconto DESC, valor_ofertado DESC
SKIP $offset
LIMIT $limit
