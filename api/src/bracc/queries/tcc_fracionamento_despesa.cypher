// ==============================================================================
// TCC BR-ACC | Trilha: Parcelamento Anual de Despesa de Mesmo Objeto (fracionamento)
// Terminologia Jurídica: Lei 14.133/21 Art. 75, § 1º • Somatório Anual
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 75, § 1º (Aferição do teto pelo somatório no exercício financeiro na mesma unidade gestora e ramo); Lei nº 8.666/1993, Art. 23, § 5º.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l8666cons.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 4.509/2020-1ª Câmara e Acórdão TCU nº 3.153/2011-Plenário: O uso reiterado de dispensas em preterição ao certame pelo valor total estimado do objeto caracteriza fracionamento de despesa e fuga à licitação.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-88816
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-18260
// Descrição Operacional do Filtro: Órgãos com múltiplas dispensas no mesmo ano que somam mais que o teto da lei.
// ==============================================================================
MATCH (c:Contrato)
WHERE coalesce(c.flag_outlier_extremo, false) = false
  AND c.valor_final >= 20000.0 AND c.valor_final <= 500000000.0
  AND c.orgao_cnpj IS NOT NULL 
  AND c.data_assinatura IS NOT NULL
  AND ($ano IS NULL OR c.data_assinatura STARTS WITH toString($ano))
MATCH (c)-[:GERADO_POR]->(e:Edital)
WHERE (e.modalidade = 'Dispensa' OR e.modalidade = 'Dispensa de Licitação')
OPTIONAL MATCH (c)<-[:ASSINOU]-(f_filter:Fornecedor)
WHERE coalesce(f_filter.cnpj, '') IN [
    '00360305000104', '00000000000191', '62577929000135', '33683111000107', 
    '42498600000171', '60444437000146', '37116704000134', '00799205000189'
]
  OR coalesce(f_filter.cnpj, '') STARTS WITH '00360305'
  OR coalesce(f_filter.cnpj, '') STARTS WITH '00000000'
  OR coalesce(f_filter.cnpj, '') STARTS WITH '62577929'
  OR coalesce(f_filter.cnpj, '') STARTS WITH '33683111'
  OR coalesce(f_filter.cnpj, '') STARTS WITH '42498600'
  OR coalesce(f_filter.cnpj, '') STARTS WITH '60444437'
  OR coalesce(f_filter.cnpj, '') STARTS WITH '37116704'
  OR coalesce(f_filter.cnpj, '') STARTS WITH '00799205'
  OR toLower(coalesce(f_filter.nome, f_filter.razao_social, '')) =~ '.*(distribuidora|energia|eletric|saneamento|corsan|cemig|copasa|sabesp|sanepar|telecom|caixa economica|banco do brasil|prodesp|serpro|dataprev|light serv|finatec|funda[çc][aã]o).*'
WITH c, f_filter
WHERE f_filter IS NULL
WITH c.orgao_cnpj AS orgao_cnpj, 
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome, 
     substring(c.data_assinatura, 0, 4) AS ano_exercicio,
     count(c) AS total_dispensas_ano, 
     sum(c.valor_final) AS valor_acumulado_ano,
     collect(c.id)[0] AS id_contrato_exemplo,
     collect(elementId(c))[0] AS id_no_contrato
WHERE total_dispensas_ano >= 2 
  AND valor_acumulado_ano > 100000.0
MATCH (c2:Contrato {id: id_contrato_exemplo})
OPTIONAL MATCH (c2)<-[:ASSINOU]-(f:Fornecedor)
WITH id_contrato_exemplo AS id_contrato,
     c2.data_assinatura AS data_assinatura,
     orgao_cnpj,
     orgao_nome,
     ano_exercicio,
     total_dispensas_ano,
     valor_acumulado_ano,
     c2.valor_final AS valor_contrato,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + coalesce(f.cnpj, '')) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     id_no_contrato,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_acumulado_ano >= $min_value)
  AND ($max_value IS NULL OR valor_acumulado_ano <= $max_value)
RETURN id_contrato, data_assinatura, orgao_cnpj, orgao_nome, ano_exercicio, total_dispensas_ano,
       valor_acumulado_ano, valor_contrato, nome_fornecedor, cnpj_fornecedor, id_no_contrato, id_no_fornecedor
ORDER BY valor_acumulado_ano DESC, total_dispensas_ano DESC, valor_contrato DESC
SKIP $offset
LIMIT $limit
