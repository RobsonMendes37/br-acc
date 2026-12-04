// ==============================================================================
// TCC BR-ACC | Trilha: Expansão Contratual Sucessiva por Múltiplos Aditivos (estouro_aditivos_vultoso)
// Terminologia Jurídica: Lei 14.133/21 Art. 125 • Limites de Alteração
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Arts. 125 e 126 (Tetos de 25% e 50% e vedação de transfiguração); Lei nº 8.666/1993, Art. 65, § 1º.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.157/2013-Plenário e Acórdão TCU nº 1.134/2017-Plenário: Alterações contratuais vultosas não podem ultrapassar os limites individuais de 25% ou 50% nem compensar acréscimos com supressões.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-17090
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-41117
// Descrição Operacional do Filtro: Contratos com 2 ou mais termos aditivos acumulando acréscimo superior a 50% do valor inicial.
// ==============================================================================
MATCH (c:Contrato)
WHERE c.qtd_aditivos >= 2 
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND c.valor_inicial >= 10000.0
  AND c.valor_final > c.valor_inicial * 1.50
  AND c.valor_final <= 500000000.0
  AND c.valor_final <= c.valor_inicial * 20.0
  AND ($ano IS NULL OR c.data_assinatura STARTS WITH toString($ano))
  AND NOT toLower(coalesce(c.objeto, '')) CONTAINS 'credenciamento'
  AND NOT toLower(coalesce(c.objeto, '')) CONTAINS 'comodato'
MATCH (f:Fornecedor)-[:ASSINOU]->(c)
WITH c.id AS id_contrato,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     c.orgao_cnpj AS orgao_cnpj,
     coalesce(c.uf, 'BR') AS uf,
     c.valor_inicial AS valor_inicial,
     c.valor_final AS valor_aditado,
     c.qtd_aditivos AS qtd_aditivos,
     round(((c.valor_final - c.valor_inicial) / c.valor_inicial) * 100.0, 2) AS salto_percentual,
     c.data_assinatura AS data_assinatura,
     c.objeto AS objeto_contrato,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_aditado >= $min_value)
  AND ($max_value IS NULL OR valor_aditado <= $max_value)
RETURN id_contrato, nome_fornecedor, cnpj_fornecedor, orgao_nome, orgao_cnpj, uf,
       valor_inicial, valor_aditado, qtd_aditivos, salto_percentual, data_assinatura,
       objeto_contrato, id_no_contrato, id_no_fornecedor
ORDER BY salto_percentual DESC, valor_aditado DESC
SKIP $offset
LIMIT $limit
