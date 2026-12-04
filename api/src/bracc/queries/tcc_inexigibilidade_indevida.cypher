// ==============================================================================
// TCC BR-ACC | Trilha: Contratação por Inexigibilidade em Objeto Comum (inexigibilidade)
// Terminologia Jurídica: Lei 14.133/21 Art. 74, III • Notória Especialização
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 74, inciso III (Inexigibilidade por inviabilidade de competição e notória especialização); Súmula TCU nº 252.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Súmula TCU nº 252 e Acórdão TCU nº 2.761/2020-Plenário: A inexigibilidade exige comprovação cumulativa de serviço técnico especializado, notória especialização e inviabilidade objetiva de competição.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/sumula/SUMULA-EJURIS-18819
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-100676
// Descrição Operacional do Filtro: Contratações diretas por inexigibilidade em compras com valor expressivo.
// ==============================================================================
MATCH (e:Edital)<-[:GERADO_POR]-(c:Contrato)<-[:ASSINOU]-(f:Fornecedor)
WHERE (e.modalidade CONTAINS 'Inexigibilidade' OR e.modalidade = 'Inexigibilidade')
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND c.valor_final >= 50000.0 AND c.valor_final <= 500000000.0
  AND NOT coalesce(f.cnpj, '') IN [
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
  AND NOT toLower(coalesce(f.nome, f.razao_social, '')) =~ '.*(distribuidora|energia|eletric|saneamento|corsan|cemig|copasa|sabesp|sanepar|telecom|caixa economica|banco do brasil|prodesp|serpro|dataprev|light serv|finatec|funda[çc][aã]o).*'
WITH c.id AS id_contrato,
     e.id AS id_edital,
     coalesce(c.data_assinatura, substring(e.data_publicacao, 0, 10)) AS data_assinatura,
     c.valor_final AS valor_contrato,
     c.objeto AS objeto_contrato,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     c.orgao_cnpj AS orgao_cnpj,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     elementId(c) AS id_no_contrato,
     elementId(e) AS id_no_edital,
     elementId(f) AS id_no_fornecedor,
     substring(coalesce(c.data_assinatura, e.data_publicacao), 0, 4) AS ano_contrato
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
  AND ($ano IS NULL OR ano_contrato = toString($ano))
RETURN id_contrato, id_edital, data_assinatura, valor_contrato, objeto_contrato,
       orgao_nome, orgao_cnpj, nome_fornecedor, cnpj_fornecedor, id_no_contrato, id_no_edital, id_no_fornecedor
ORDER BY valor_contrato DESC
SKIP $offset
LIMIT $limit
