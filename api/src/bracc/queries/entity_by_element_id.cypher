MATCH (e) WHERE elementId(e) = $element_id
  AND (e:Fornecedor OR e:Contrato OR e:Edital OR e:Sancao_CEIS
       OR e:Person OR e:Partner OR e:Company OR e:Contract OR e:Sanction OR e:Election OR e:Amendment
       OR e:Finance OR e:Embargo OR e:Health OR e:Education OR e:Convenio OR e:LaborStats
       OR e:PublicOffice)
RETURN e, labels(e) AS entity_labels
LIMIT 1
