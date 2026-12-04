MATCH (node:OrgaoPublico)
WHERE toLower(coalesce(node.nome, node.name, '')) CONTAINS toLower($raw_query)
   OR ($digits_query <> '' AND coalesce(node.cnpj, '') CONTAINS $digits_query)
RETURN count(node) AS total
