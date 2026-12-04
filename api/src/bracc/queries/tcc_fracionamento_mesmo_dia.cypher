// ==============================================================================
// TCC BR-ACC | Trilha: Múltiplas Dispensas de Mesmo Objeto no Mesmo Dia (fracionamento_mesmo_dia)
// Terminologia Jurídica: Lei 14.133/21 Art. 75, § 1º • Fracionamento Simultâneo
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 75, § 1º (Somatório de contratações de mesma natureza na unidade gestora); Lei nº 8.666/1993, Art. 23, § 5º.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 3.153/2011-Plenário e Acórdão TCU nº 4.509/2020-1ª Câmara: A emissão simultânea ou na mesma data de múltiplas dispensas para objetos correlatos com intuito de fugir ao procedimento licitatório é ilícita.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-18260
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-88816
// Descrição Operacional do Filtro: Órgãos que assinam 3 ou mais contratos no mesmo dia com o mesmo fornecedor ultrapassando R$ 100 mil.
// ==============================================================================
MATCH (c:Contrato)
WHERE coalesce(c.flag_outlier_extremo, false) = false
  AND c.valor_final >= 10000.0 AND c.valor_final <= 500000000.0
  AND c.orgao_cnpj IS NOT NULL AND c.data_assinatura IS NOT NULL
  AND ($ano IS NULL OR c.data_assinatura STARTS WITH toString($ano))
MATCH (f:Fornecedor)-[:ASSINOU]->(c)
WHERE NOT coalesce(f.cnpj, '') IN [
    '00360305000104', '00000000000191', '62577929000135', '33683111000107', 
    '42498600000171', '60444437000146', '37116704000134', '00799205000189'
]
  AND NOT coalesce(f.cnpj, '') STARTS WITH '00360305' // Caixa Econômica Federal
  AND NOT coalesce(f.cnpj, '') STARTS WITH '00000000' // Banco do Brasil
  AND NOT coalesce(f.cnpj, '') STARTS WITH '62577929' // PRODESP
  AND NOT coalesce(f.cnpj, '') STARTS WITH '33683111' // SERPRO
  AND NOT coalesce(f.cnpj, '') STARTS WITH '42498600' // DATAPREV
  AND NOT coalesce(f.cnpj, '') STARTS WITH '60444437' // LIGHT S.A.
  AND NOT coalesce(f.cnpj, '') STARTS WITH '37116704' // FINATEC
  AND NOT coalesce(f.cnpj, '') STARTS WITH '00799205' // FAP
  AND NOT toLower(coalesce(f.nome, f.razao_social, '')) =~ '.*(distribuidora|energia|eletric|saneamento|corsan|cemig|copasa|sabesp|sanepar|telecom|fiotec|funda[çc][aã]o|caixa economica|banco do brasil|prodesp|serpro|dataprev|light serv|finatec).*'
WITH c.orgao_cnpj AS orgao_cnpj,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     f,
     c.data_assinatura AS data_assinatura,
     count(c) AS total_contratos_mesmo_dia,
     sum(c.valor_final) AS valor_total_dia,
     collect(c.id)[0] AS id_contrato_exemplo,
     collect(elementId(c))[0] AS id_no_contrato
WHERE total_contratos_mesmo_dia >= 3 AND valor_total_dia >= 100000.0
WITH orgao_cnpj,
     orgao_nome,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     data_assinatura,
     total_contratos_mesmo_dia,
     valor_total_dia AS valor_contrato,
     id_contrato_exemplo AS id_contrato,
     id_no_contrato,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
RETURN id_contrato, orgao_cnpj, orgao_nome, nome_fornecedor, cnpj_fornecedor, data_assinatura,
       total_contratos_mesmo_dia, valor_contrato, id_no_contrato, id_no_fornecedor
ORDER BY total_contratos_mesmo_dia DESC, valor_contrato DESC
SKIP $offset
LIMIT $limit
