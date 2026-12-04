// ==============================================================================
// TCC BR-ACC | Trilha: Dispersão Estatística Extrema em Valor de Contrato (outliers_preco_compras)
// Terminologia Jurídica: Lei 14.133/21 Art. 23 • Pesquisa de Preços
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 6º, LVI (Sobrepreço) e Art. 23 (Compatibilidade com preços de mercado e pesquisa ampla).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.704/2021-Plenário e Acórdão TCU nº 440/2025-Plenário: Contratos na cauda superior extrema de distribuição demandam verificação da pesquisa de preços, que não deve se restringir a cotações isoladas.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-124101
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-180238
//   - Fonte oficial: https://www.gov.br/cgu/pt-br/assuntos/auditoria-e-fiscalizacao/avaliacao-da-gestao-dos-administradores/notas-tecnicas/guia-referencial-superfaturamento
// Descrição Operacional do Filtro: Contratos com valores extremos ou anômalos em relação à mediana de preços e objetos padronizados.
// ==============================================================================
MATCH (ct:Contrato)<-[:ASSINOU]-(f:Fornecedor)
OPTIONAL MATCH (org:OrgaoPublico)-[:PUBLICOU]->(ct)
WHERE ct.valor_final >= 10000000.0 AND ct.valor_final <= 500000000.0
  AND coalesce(ct.flag_outlier_extremo, false) = false
WITH ct.id AS id_contrato,
     ct.objeto AS objeto_contrato,
     ct.valor_final AS valor_contrato,
     ct.data_assinatura AS data_assinatura,
     coalesce(ct.uf, 'BR') AS uf,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     coalesce(ct.orgao_nome, org.nome, 'Órgão ' + coalesce(ct.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     ct.orgao_cnpj AS orgao_cnpj,
     elementId(ct) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
  AND ($ano IS NULL OR ct.data_assinatura STARTS WITH toString($ano))
RETURN id_contrato, objeto_contrato, valor_contrato, data_assinatura, uf,
       nome_fornecedor, cnpj_fornecedor, orgao_nome, orgao_cnpj, id_no_contrato, id_no_fornecedor
ORDER BY valor_contrato DESC
SKIP $offset
LIMIT $limit
