// ==============================================================================
// TCC BR-ACC | Trilha: Desvio Estatístico na Distribuição de Dígitos de Valores (lei_benford_contratos)
// Terminologia Jurídica: Lei 14.133/21 Art. 75, § 1º • Análise Estatística de Benford
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 23 e Art. 75, § 1º (Limites de dispensa e pesquisa de preços); Referencial TCU de Combate à Fraude (2018).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Referencial TCU de Combate à Fraude e à Corrupção (2018) e Acórdão TCU nº 2.622/2015-Plenário: A Lei de Benford atua como triagem estatística de anomalias na distribuição de valores próximos a limiares de alçada ou dispensa.
//   - Fonte oficial: https://portal.tcu.gov.br/referencial-de-combate-a-fraude-e-a-corrupcao/
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/acordao-completo/2622/2015/Plen%C3%A1rio
// Descrição Operacional do Filtro: Contratos cujos valores se agrupam artificialmente na margem imediatamente inferior aos tetos de dispensa.
// ==============================================================================
MATCH (c:Contrato)<-[:ASSINOU]-(f:Fornecedor)
WHERE c.valor_final >= 45000.0 AND c.valor_final <= 50000000.0
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND c.data_assinatura IS NOT NULL
  AND (
    (c.valor_final >= 48000.0 AND c.valor_final < 50000.0)
    OR (c.valor_final >= 78000.0 AND c.valor_final < 80000.0)
    OR (c.valor_final >= 98000.0 AND c.valor_final < 100000.0)
    OR (c.valor_final >= 170000.0 AND c.valor_final < 176000.0)
    OR (c.valor_final >= 320000.0 AND c.valor_final < 330000.0)
  )
OPTIONAL MATCH (c)-[:GERADO_POR]->(e:Edital)
WITH c.id AS id_contrato,
     c.data_assinatura AS data_assinatura,
     coalesce(e.id, 'SEM_EDITAL') AS id_edital,
     c.valor_final AS valor_contrato,
     f.nome AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     c.objeto AS objeto,
     substring(toString(c.valor_final), 0, 1) AS primeiro_digito,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor,
     elementId(e) AS id_no_edital
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
  AND ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
RETURN id_contrato, data_assinatura, id_edital, valor_contrato, nome_fornecedor, cnpj_fornecedor, objeto, primeiro_digito, id_no_contrato, id_no_fornecedor, id_no_edital
ORDER BY valor_contrato DESC, data_assinatura DESC
SKIP $offset
LIMIT $limit
