// ==============================================================================
// TCC BR-ACC | Trilha: Fornecimento Interestadual Distante de Itens Perecíveis (distancia_geografica_pnae_perecivel)
// Terminologia Jurídica: Lei 11.947/09 Art. 14 • Alimentação Escolar
// Fundamentação Legal Verificada: Lei nº 11.947/2009, Art. 14 (Prioridade de aquisição local/regional para alimentação escolar — PNAE); Lei nº 14.133/2021, Art. 11 (Economicidade e logística).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2009/lei/l11947.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 327/2023-Plenário e Acórdão TCU nº 448/2018-Plenário: Contratações do PNAE com fornecedores em distâncias interestaduais incompatíveis com perecíveis justificam diligência sobre capacidade logística e entrega efetiva.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-146739
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-52893
// Descrição Operacional do Filtro: Contratos de merenda escolar perecível executados por fornecedores sediados em outros estados com inviabilidade logística.
// ==============================================================================
CALL db.index.fulltext.queryNodes('entity_search', 'hortifruti OR frutas OR legumes OR verduras OR pereciveis OR "merenda escolar"') YIELD node, score
WHERE 'Contrato' IN labels(node)
WITH node AS c
MATCH (f:Fornecedor)-[:ASSINOU]->(c)
WHERE c.uf IS NOT NULL AND f.uf IS NOT NULL AND c.uf <> f.uf
  AND c.valor_final < 1000000000.0 AND coalesce(c.flag_outlier_extremo, false) = false
WITH coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     f.uf AS uf_fornecedor,
     c.uf AS uf_contrato,
     c.id AS id_contrato,
     coalesce(c.objeto, 'Gêneros alimentícios') AS objeto_contrato,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_contratante,
     coalesce(c.orgao_cnpj, '00000000000000') AS orgao_cnpj,
     c.valor_final AS valor_contratado,
     c.valor_final AS valor_contrato,
     c.data_assinatura AS data_assinatura,
     elementId(f) AS id_no_fornecedor,
     elementId(c) AS id_no_contrato
WHERE ($min_value IS NULL OR valor_contratado >= $min_value)
  AND ($max_value IS NULL OR valor_contratado <= $max_value)
  AND ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
RETURN nome_fornecedor, cnpj_fornecedor, uf_fornecedor, uf_contrato, id_contrato, 
       objeto_contrato, orgao_nome, orgao_contratante, orgao_cnpj, 
       valor_contratado, valor_contrato, data_assinatura, id_no_fornecedor, id_no_contrato
ORDER BY valor_contratado DESC
SKIP $offset
LIMIT $limit
