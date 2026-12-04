CALL db.index.fulltext.queryNodes("entity_search", $query)
YIELD node, score
WITH node, score, labels(node) AS node_labels
WHERE NONE(label IN node_labels WHERE label IN ['User', 'Investigation', 'Annotation', 'Tag'])
  AND (NOT $hide_person_entities OR NONE(label IN node_labels WHERE label IN ['Person', 'Partner']))
  AND ($entity_types IS NULL
       OR ANY(label IN node_labels WHERE toLower(label) IN $entity_types))
WITH node, score, node_labels
LIMIT toInteger(coalesce($window_limit, 250))
WITH node, score, node_labels,
     toLower(trim(coalesce(node.razao_social, node.nome, node.name, ''))) AS norm_razao,
     toLower(trim(coalesce(node.nome, node.razao_social, node.name, ''))) AS norm_nome,
     coalesce(node.cnpj, node.cpf, '') AS norm_doc,
     toLower(trim(coalesce($raw_query, ''))) AS norm_query,
     coalesce($digits_query, '') AS q_digits
WITH node, score, node_labels,
     CASE
       WHEN norm_query <> '' AND (norm_razao = norm_query OR norm_nome = norm_query) THEN 3
       WHEN q_digits <> '' AND size(q_digits) >= 8 AND norm_doc = q_digits THEN 3
       WHEN q_digits <> '' AND size(q_digits) >= 4 AND norm_doc STARTS WITH q_digits THEN 2
       WHEN norm_query <> '' AND (norm_razao STARTS WITH norm_query OR norm_nome STARTS WITH norm_query) THEN 2
       WHEN norm_query <> '' AND (norm_razao CONTAINS norm_query OR norm_nome CONTAINS norm_query) THEN 1
       ELSE 0
     END AS match_tier
RETURN node, score, node_labels,
       elementId(node) AS node_id,
       coalesce(node.cpf, node.cpf_mascarado, node.cnpj, node.id, node.contract_id, node.sanction_id, node.amendment_id, node.cnes_code, node.finance_id, node.embargo_id, node.school_id, node.convenio_id, node.stats_id, elementId(node)) AS document_id
ORDER BY match_tier DESC, score DESC
SKIP $skip
LIMIT $limit
