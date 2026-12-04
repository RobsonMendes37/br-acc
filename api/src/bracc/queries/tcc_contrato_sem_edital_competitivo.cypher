// ==============================================================================
// TCC BR-ACC | Trilha: Contrato Celebrado sem Vínculo a Ato Convocatório (contrato_sem_edital_competitivo)
// Terminologia Jurídica: Lei 14.133/21 Arts. 54 e 94 • Publicidade e Eficácia
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 54 (Divulgação obrigatória de edital), Art. 72 (Instrução de contratação direta) e Art. 94 (Publicação no PNCP como condição de eficácia).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.488/2023-Plenário e Acórdão TCU nº 2.458/2021-Plenário: A ausência de edital vinculado ou de registro formal da hipótese de contratação direta compromete a rastreabilidade e a legalidade da despesa.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-154462
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-122181
// Descrição Operacional do Filtro: Contratos de alto valor em procedimentos competitivos celebrados sem edital registrado no sistema aberto.
// ==============================================================================
MATCH (c:Contrato)
WHERE c.valor_final >= 100000.0 AND c.valor_final <= 500000000.0
  AND c.data_assinatura IS NOT NULL
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND NOT (c)-[:GERADO_POR]->(:Edital)
  AND (toLower(c.objeto) CONTAINS 'pregão' OR toLower(c.objeto) CONTAINS 'pregao' 
    OR toLower(c.objeto) CONTAINS 'concorrência' OR toLower(c.objeto) CONTAINS 'concorrencia' 
    OR toLower(c.objeto) CONTAINS 'tomada de preç' OR toLower(c.objeto) CONTAINS 'tomada de prec' 
    OR toLower(c.objeto) CONTAINS 'licitação' OR toLower(c.objeto) CONTAINS 'licitacao')
  AND ($ano IS NULL OR c.data_assinatura STARTS WITH toString($ano))
MATCH (f:Fornecedor)-[:ASSINOU]->(c)
WHERE NOT coalesce(f.cnpj, '') IN ['60444437000146']
  AND NOT coalesce(f.cnpj, '') STARTS WITH '60444437' // LIGHT
  AND NOT toLower(coalesce(f.nome, f.razao_social, '')) =~ '.*(distribuidora|energia|eletric|saneamento|corsan|cemig|copasa|sabesp|sanepar|telecom|light serv).*'
WITH c.id AS id_contrato,
     c.data_assinatura AS data_assinatura,
     c.valor_final AS valor_contrato,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     c.orgao_cnpj AS orgao_cnpj,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     c.objeto AS objeto,
     coalesce(c.uf, 'BR') AS uf,
     coalesce(c.municipio, 'Não informado') AS municipio,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
RETURN id_contrato, data_assinatura, valor_contrato, orgao_nome, orgao_cnpj,
       nome_fornecedor, cnpj_fornecedor, objeto, uf, municipio, id_no_contrato, id_no_fornecedor
ORDER BY valor_contrato DESC, data_assinatura DESC
SKIP $offset
LIMIT $limit
