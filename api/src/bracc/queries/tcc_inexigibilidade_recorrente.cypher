// ==============================================================================
// TCC BR-ACC | Trilha: Reiteração Anual de Inexigibilidade com Mesmo Fornecedor (inexigibilidade_recorrente)
// Terminologia Jurídica: Lei 14.133/21 Art. 74 • Súmula TCU nº 255
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 74, I e III (Requisitos de inviabilidade de competição e exclusividade); Súmula TCU nº 255.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Súmula TCU nº 255 e Acórdão TCU nº 2.761/2020-Plenário: Nas contratações por inexigibilidade com alegação de exclusividade ou inviabilidade de competição, é dever do agente público confirmar a veracidade e a abrangência da documentação comprobatória apresentada.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/sumula/SUMULA-EJURIS-18838
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-100676
// Descrição Operacional do Filtro: Órgãos que contratam reiteradamente a mesma empresa por inexigibilidade somando mais de R$ 300 mil.
// ==============================================================================
MATCH (c:Contrato)
WHERE coalesce(c.flag_outlier_extremo, false) = false
  AND c.valor_final >= 50000.0 AND c.valor_final <= 500000000.0
  AND c.orgao_cnpj IS NOT NULL
MATCH (c)-[:GERADO_POR]->(e:Edital)
WHERE (e.modalidade CONTAINS 'Inexigibilidade' OR e.modalidade = 'Inexigibilidade')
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
  AND NOT toLower(coalesce(f.nome, f.razao_social, '')) =~ '.*(distribuidora|energia|eletric|saneamento|corsan|cemig|copasa|sabesp|sanepar|telecom|caixa economica|banco do brasil|prodesp|serpro|dataprev|light serv|finatec|fundacao|funda[çc][aã]o).*'
WITH c.orgao_cnpj AS orgao_cnpj,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     f,
     count(c) AS total_inexigibilidades,
     sum(c.valor_final) AS valor_total_acumulado,
     collect(c.id)[0] AS id_contrato_exemplo,
     collect(elementId(c))[0] AS id_no_contrato,
     max(c.data_assinatura) AS ultima_assinatura
WHERE total_inexigibilidades >= 3 AND valor_total_acumulado >= 300000.0
WITH orgao_cnpj,
     orgao_nome,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     total_inexigibilidades,
     valor_total_acumulado AS valor_contrato,
     id_contrato_exemplo AS id_contrato,
     ultima_assinatura AS data_assinatura,
     id_no_contrato,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
  AND ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
RETURN id_contrato, orgao_cnpj, orgao_nome, nome_fornecedor, cnpj_fornecedor,
       total_inexigibilidades, valor_contrato, data_assinatura, id_no_contrato, id_no_fornecedor
ORDER BY total_inexigibilidades DESC, valor_contrato DESC
SKIP $offset
LIMIT $limit
