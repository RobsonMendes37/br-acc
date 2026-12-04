MATCH (node:Person)
WHERE NOT $hide_person_entities
  AND (
    toLower(coalesce(node.name, node.nome, '')) CONTAINS toLower($raw_query)
    OR coalesce(node.cpf_mascarado, '') CONTAINS $raw_query
    OR ($digits_query <> '' AND (
      coalesce(node.cpf_mascarado, '') CONTAINS $digits_query
      OR coalesce(node.cpf, '') CONTAINS $digits_query
    ))
  )
WITH node,
     CASE
       WHEN toLower(coalesce(node.name, node.nome, '')) STARTS WITH toLower($raw_query) THEN 2.0
       ELSE 1.0
     END AS score
RETURN node, score, labels(node) AS node_labels,
       elementId(node) AS node_id,
       coalesce(node.cpf_mascarado, node.cpf, elementId(node)) AS document_id
ORDER BY score DESC, coalesce(node.name, node.nome, '') ASC
SKIP $skip
LIMIT $limit
