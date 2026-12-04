MATCH (node:OrgaoPublico)
WHERE toLower(coalesce(node.nome, node.name, '')) CONTAINS toLower($raw_query)
   OR ($digits_query <> '' AND coalesce(node.cnpj, '') CONTAINS $digits_query)
WITH node,
     CASE
       WHEN toLower(coalesce(node.nome, node.name, '')) STARTS WITH toLower($raw_query) THEN 2.0
       ELSE 1.0
     END AS score
RETURN node, score, labels(node) AS node_labels,
       elementId(node) AS node_id,
       coalesce(node.cnpj, node.id, elementId(node)) AS document_id
ORDER BY score DESC, coalesce(node.nome, node.name, '') ASC
SKIP $skip
LIMIT $limit
