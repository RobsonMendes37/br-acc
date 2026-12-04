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
RETURN count(node) AS total
