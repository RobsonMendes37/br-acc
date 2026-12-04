// ==============================================================================
// TCC BR-ACC | Diagnóstico em Lote (Batch) de Entidades
// Terminologia Jurídica: Lei 14.133/21 Arts. 5º e 11 • Triagem Automatizada em Lote
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Arts. 5º, 11 e 174 (PNCP); CF/88, Art. 37, caput (Publicidade e Eficiência).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm
// Jurisprudência / Referência Técnica Verificada: Referencial TCU de Combate à Fraude e à Corrupção (2018): Consulta determinística em lote por identificadores indexados para triagem contínua de riscos.
//   - Fonte oficial: https://portal.tcu.gov.br/referencial-de-combate-a-fraude-e-a-corrupcao/
// Descrição Operacional do Filtro: Recupera metadados cadastrais, contagem de contratos, vínculos sancionatórios (CEIS/CNEP/CEPIM) e sinais básicos em lote para tabelas e listagens de auditoria.
// ==============================================================================
UNWIND $entity_ids AS target_id
CALL (target_id) {
  MATCH (c) WHERE elementId(c) = target_id RETURN c AS center
  UNION
  MATCH (c:Fornecedor {cnpj: target_id}) RETURN c AS center
  UNION
  MATCH (c:Contrato) WHERE c.id = target_id RETURN c AS center
  UNION
  MATCH (c:Edital) WHERE c.id = target_id RETURN c AS center
}
WITH center, target_id

CALL (center) {
  MATCH (center)-[:ASSINOU]->(c:Contrato)
  WHERE coalesce(c.flag_outlier_extremo, false) = false
  RETURN c
  UNION
  MATCH (c:Contrato)-[:GERADO_POR]->(center)
  WHERE coalesce(c.flag_outlier_extremo, false) = false
  RETURN c
  UNION
  MATCH (center)<-[:POSSUI_SANCAO]-(:Fornecedor)-[:ASSINOU]->(c:Contrato)
  WHERE coalesce(c.flag_outlier_extremo, false) = false
  RETURN c
  UNION
  MATCH (center)
  WHERE center:Contrato AND coalesce(center.flag_outlier_extremo, false) = false
  RETURN center AS c
  UNION
  RETURN NULL AS c
}

OPTIONAL MATCH (f:Fornecedor)-[:ASSINOU]->(c)
OPTIONAL MATCH (c)-[:GERADO_POR]->(e:Edital)
OPTIONAL MATCH (f)-[:POSSUI_SANCAO]->(s:Sancao_CEIS)

WITH center, target_id, c,
     COALESCE(f, CASE WHEN center:Fornecedor THEN center ELSE NULL END) AS final_f,
     e, s

RETURN
  target_id,
  elementId(center) AS center_id,
  labels(center) AS center_labels,
  properties(center) AS center_props,
  elementId(c) AS c_id,
  properties(c) AS c_props,
  elementId(final_f) AS f_id,
  properties(final_f) AS f_props,
  elementId(e) AS e_id,
  properties(e) AS e_props,
  collect(DISTINCT CASE WHEN s IS NOT NULL THEN {
    id: elementId(s),
    id_sancao: s.id,
    tipo: s.tipo_sancao,
    data_inicio: s.data_inicio,
    data_fim: s.data_fim
  } ELSE NULL END) AS sancoes;
