// ==============================================================================
// TCC BR-ACC | Trilha: Contratação Direta Acima do Limite de Dispensa (modalidade)
// Terminologia Jurídica: Lei 14.133/21 Art. 75, I e II • Tetos de Dispensa
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 75, I e II c/c Art. 182; Decretos nº 11.871/2023 (2024), nº 12.343/2024 (2025) e nº 12.807/2025 (2026).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2025/decreto/d12807.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2024/decreto/d12343.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/decreto/d11871.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 4.509/2020-1ª Câmara e Acórdão TCU nº 2.458/2021-Plenário: A contratação direta por dispensa em razão do valor deve respeitar estritamente os tetos legais vigentes no exercício financeiro da contratação.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-88816
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-122181
// Descrição Operacional do Filtro: Dispensas de licitação com valor individual acima do teto legal permitido.
// ==============================================================================
MATCH (c:Contrato)-[:GERADO_POR]->(e:Edital)
WHERE coalesce(c.flag_outlier_extremo, false) = false
  AND c.valor_final >= 15000.0 AND c.valor_final <= 500000000.0
  AND (e.modalidade CONTAINS 'Dispensa' OR e.modalidade = 'Dispensa de Licitação')
MATCH (f:Fornecedor)-[:ASSINOU]->(c)
WHERE NOT coalesce(f.cnpj, '') IN [
    '00360305000104', '00000000000191', '62577929000135', '33683111000107', 
    '42498600000171', '60444437000146', '37116704000134', '00799205000189',
    '07607851000227', '03795071001350'
]
  AND NOT coalesce(f.cnpj, '') STARTS WITH '00360305' // Caixa Econômica Federal
  AND NOT coalesce(f.cnpj, '') STARTS WITH '00000000' // Banco do Brasil
  AND NOT coalesce(f.cnpj, '') STARTS WITH '62577929' // PRODESP (TI Estatal SP)
  AND NOT coalesce(f.cnpj, '') STARTS WITH '33683111' // SERPRO
  AND NOT coalesce(f.cnpj, '') STARTS WITH '42498600' // DATAPREV
  AND NOT coalesce(f.cnpj, '') STARTS WITH '60444437' // LIGHT Serviços de Eletricidade
  AND NOT coalesce(f.cnpj, '') STARTS WITH '37116704' // FINATEC (Fundação de Apoio)
  AND NOT coalesce(f.cnpj, '') STARTS WITH '00799205' // Fundação de Apoio à Pesquisa
  AND NOT coalesce(f.cnpj, '') STARTS WITH '07607851' // HEMOBRAS
  AND NOT coalesce(f.cnpj, '') STARTS WITH '03795071' // SENAI / Sistema S
  AND NOT toLower(coalesce(f.nome, f.razao_social, '')) =~ '.*(fiotec|fundacao|funda[çc][aã]o|distribuidora|energia|eletric|saneamento|corsan|cemig|copasa|sabesp|sanepar|telecom|caixa economica|banco do brasil|prodesp|serpro|dataprev|light serv|finatec|senai|sesi|senac|sesc|sebrae|senar|sest|senat|hemobras|aprendizagem industrial|servico social).*'
WITH e, c, f, toInteger(substring(coalesce(c.data_assinatura, e.data_publicacao), 0, 4)) AS ano_compra
WITH e, c, f, ano_compra,
  CASE
    WHEN ano_compra = 2021 THEN 100000.00
    WHEN ano_compra = 2022 THEN 108041.15
    WHEN ano_compra = 2023 THEN 114416.65
    WHEN ano_compra = 2024 THEN 119812.02
    WHEN ano_compra = 2025 THEN 125000.00
    WHEN ano_compra >= 2026 THEN 130000.00
    WHEN ano_compra <= 2018 THEN 15000.00
    WHEN ano_compra <= 2020 THEN 33000.00
    ELSE 100000.00
  END AS teto_dispensa
WHERE c.valor_final > teto_dispensa
WITH c.id AS id_contrato,
     e.id AS id_edital,
     coalesce(c.data_assinatura, e.data_publicacao) AS data_assinatura,
     ano_compra AS ano_referencia,
     teto_dispensa AS teto_lei_vigente,
     c.valor_final AS valor_irregular,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     c.orgao_cnpj AS orgao_cnpj,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     elementId(c) AS id_no_contrato,
     elementId(e) AS id_no_edital,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_irregular >= $min_value)
  AND ($max_value IS NULL OR valor_irregular <= $max_value)
  AND ($ano IS NULL OR ano_referencia = $ano)
RETURN id_contrato, id_edital, data_assinatura, ano_referencia, teto_lei_vigente, valor_irregular,
       orgao_nome, orgao_cnpj, nome_fornecedor, cnpj_fornecedor, id_no_contrato, id_no_edital, id_no_fornecedor
ORDER BY valor_irregular DESC
SKIP $offset
LIMIT $limit
