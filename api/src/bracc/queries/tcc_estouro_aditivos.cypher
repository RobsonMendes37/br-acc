// ==============================================================================
// TCC BR-ACC | Trilha: Aditamento Financeiro Acima do Limite Legal (estouro_aditivos)
// Terminologia Jurídica: Lei 14.133/21 Arts. 125 e 126 • Tetos de Alteração
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Arts. 125 e 126 (Limites de 25% e 50% e vedação de transfiguração do objeto); Lei nº 8.666/1993, Art. 65, § 1º.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l8666cons.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.157/2013-Plenário: O limite para alteração contratual de 25% (ou 50% em reforma de edifício ou equipamento) aplica-se individualmente aos acréscimos e às supressões, sem compensação entre eles.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-17090
// Descrição Operacional do Filtro: Termos aditivos que extrapolaram o teto legal de 25% do valor inicial da contratação.
// ==============================================================================
MATCH (c:Contrato)<-[:ASSINOU]-(f:Fornecedor)
WHERE c.valor_inicial IS NOT NULL AND c.valor_inicial >= 5000.0
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND c.valor_final > (c.valor_inicial * 1.25)
  AND c.valor_final <= 500000000.0
  AND c.valor_final <= (c.valor_inicial * 10.0)
  AND ($ano IS NULL OR c.data_assinatura STARTS WITH toString($ano))
  AND NOT toLower(coalesce(c.objeto, '')) CONTAINS 'comodato'
  AND NOT toLower(coalesce(c.objeto, '')) CONTAINS 'credenciamento'
WITH c.id AS id_contrato,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     c.orgao_cnpj AS orgao_cnpj,
     coalesce(c.uf, 'BR') AS uf,
     c.valor_inicial AS valor_base_original,
     c.valor_final AS valor_executado_aditado,
     round(((c.valor_final - c.valor_inicial) / c.valor_inicial) * 100.0, 2) AS percentual_aditamento,
     coalesce(c.qtd_aditivos, 1) AS qtd_aditivos,
     c.data_assinatura AS data_assinatura,
     c.objeto AS objeto_contrato,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_executado_aditado >= $min_value)
  AND ($max_value IS NULL OR valor_executado_aditado <= $max_value)
RETURN id_contrato, nome_fornecedor, cnpj_fornecedor, orgao_nome, orgao_cnpj, uf,
       valor_base_original, valor_executado_aditado, percentual_aditamento, qtd_aditivos,
       data_assinatura, objeto_contrato, id_no_contrato, id_no_fornecedor
ORDER BY percentual_aditamento DESC, valor_executado_aditado DESC
SKIP $offset
LIMIT $limit
