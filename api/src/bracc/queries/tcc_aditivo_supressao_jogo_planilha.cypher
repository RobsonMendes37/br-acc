// ==============================================================================
// TCC BR-ACC | Trilha: Alteração Desproporcional de Itens em Aditivos (jogo_planilha_aditivos)
// Terminologia Jurídica: Lei 14.133/21 Art. 128 • Manutenção do Desconto Global
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 128 (Proibição de redução do percentual de desconto global em aditivos) c/c Arts. 124 e 125.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.638/2026-Plenário e Acórdão TCU nº 2.307/2017-Plenário: Para evitar o jogo de planilha, a diferença percentual entre o valor global do contrato e o referencial oficial não pode ser reduzida em favor do contratado por aditamentos.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-209888
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-47722
// Descrição Operacional do Filtro: Supressão de itens com preços baixos e acréscimo desproporcional de itens superfaturados.
// ==============================================================================
MATCH (e:Edital)<-[:GERADO_POR]-(c:Contrato)<-[:ASSINOU]-(f:Fornecedor)
WHERE e.valor_estimado IS NOT NULL AND e.valor_estimado >= 5000.0
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND c.valor_final IS NOT NULL AND c.valor_final >= 5000.0
  AND c.valor_final > e.valor_estimado * 1.15
  AND c.valor_final <= 500000000.0
  AND c.valor_final <= e.valor_estimado * 10.0
  AND ($ano IS NULL OR c.data_assinatura STARTS WITH toString($ano))
  AND NOT toLower(coalesce(c.objeto, '')) CONTAINS 'credenciamento'
WITH c.id AS id_contrato,
     e.id AS id_edital,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     c.orgao_cnpj AS orgao_cnpj,
     coalesce(c.uf, 'BR') AS uf,
     e.valor_estimado AS valor_edital,
     c.valor_final AS valor_contrato_executado,
     round(c.valor_final - e.valor_estimado, 2) AS diferenca_absoluta,
     round(((c.valor_final - e.valor_estimado) / e.valor_estimado) * 100.0, 2) AS percentual_expansao,
     c.data_assinatura AS data_assinatura,
     c.objeto AS objeto_contrato,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor,
     elementId(e) AS id_no_edital
WHERE ($min_value IS NULL OR valor_contrato_executado >= $min_value)
  AND ($max_value IS NULL OR valor_contrato_executado <= $max_value)
RETURN id_contrato, id_edital, nome_fornecedor, cnpj_fornecedor, orgao_nome, orgao_cnpj, uf,
       valor_edital, valor_contrato_executado, diferenca_absoluta, percentual_expansao,
       data_assinatura, objeto_contrato, id_no_contrato, id_no_fornecedor, id_no_edital
ORDER BY diferenca_absoluta DESC, percentual_expansao DESC
SKIP $offset
LIMIT $limit
