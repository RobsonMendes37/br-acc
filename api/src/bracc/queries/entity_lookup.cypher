WITH $identifier AS id, $identifier_formatted AS idf
CALL (id, idf) {
  MATCH (e:Company) WHERE e.cnpj = id OR e.cnpj = idf RETURN e
  UNION
  MATCH (e:Fornecedor) WHERE e.cnpj = id OR e.cnpj = idf RETURN e
  UNION
  MATCH (e:OrgaoPublico) WHERE e.cnpj = id OR e.cnpj = idf RETURN e
  UNION
  MATCH (e:Person) WHERE e.cpf = id OR e.cpf = idf RETURN e
  UNION
  MATCH (e:Contrato) WHERE e.id = id OR e.id = idf OR e.numero_contrato = id OR e.numero_contrato = idf OR e.id_contrato = id OR e.id_contrato = idf RETURN e
  UNION
  MATCH (e:Contract) WHERE e.id = id OR e.id = idf OR e.contract_id = id OR e.contract_id = idf RETURN e
  UNION
  MATCH (e:Edital) WHERE e.id = id OR e.id = idf OR e.numero_edital = id OR e.numero_edital = idf OR e.id_edital = id OR e.id_edital = idf RETURN e
}
RETURN e, labels(e) AS entity_labels, elementId(e) AS entity_id
LIMIT 1
