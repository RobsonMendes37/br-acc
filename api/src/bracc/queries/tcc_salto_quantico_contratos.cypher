// ==============================================================================
// TCC BR-ACC | Trilha: Crescimento Abrupto de Valor Contratado pelo Fornecedor (salto_quantico_contratos)
// Terminologia Jurídica: Lei 14.133/21 Arts. 67 e 69 • Capacidade Operacional
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Arts. 67 (Qualificação técnico-operacional) e 69 (Qualificação econômico-financeira).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 448/2018-Plenário e Acórdão TCU nº 642/2014-Plenário: Crescimentos abruptos e desproporcionais de volume contratado justificam diligência sobre atestados de capacidade técnica e estrutura operacional real da contratada.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-52893
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-13694
// Descrição Operacional do Filtro: Fornecedor com contrato inicial pequeno que, em menos de 1 ano, passa a receber contratos milionários.
// ==============================================================================
MATCH (f:Fornecedor)-[:ASSINOU]->(c_pequeno:Contrato)
WHERE c_pequeno.valor_final > 1000.0 AND c_pequeno.valor_final <= 50000.0
  AND c_pequeno.data_assinatura IS NOT NULL
  AND coalesce(c_pequeno.flag_outlier_extremo, false) = false
MATCH (f)-[:ASSINOU]->(c_grande:Contrato)
WHERE c_grande.valor_final >= 500000.0 AND c_grande.valor_final <= 500000000.0
  AND c_grande.data_assinatura IS NOT NULL
  AND c_grande.data_assinatura > c_pequeno.data_assinatura
  AND coalesce(c_grande.flag_outlier_extremo, false) = false
  AND duration.inDays(date(substring(c_pequeno.data_assinatura, 0, 10)), date(substring(c_grande.data_assinatura, 0, 10))).days <= 365
WITH f, c_grande, c_pequeno,
     duration.inDays(date(substring(c_pequeno.data_assinatura, 0, 10)), date(substring(c_grande.data_assinatura, 0, 10))).days AS dias_entre_contratos,
     round(c_grande.valor_final / c_pequeno.valor_final, 1) AS multiplicador_salto
WHERE multiplicador_salto >= 10.0
ORDER BY multiplicador_salto DESC
WITH f, c_grande,
     collect(c_pequeno)[0] AS c_pequeno_ref,
     collect(dias_entre_contratos)[0] AS dias_entre_contratos,
     max(multiplicador_salto) AS multiplicador_salto
WITH c_grande.id AS id_contrato,
     c_grande.data_assinatura AS data_assinatura,
     c_pequeno_ref.id AS id_contrato_inicial,
     c_pequeno_ref.data_assinatura AS data_assinatura_inicial,
     c_pequeno_ref.valor_final AS valor_inicial,
     c_grande.valor_final AS valor_contrato,
     multiplicador_salto,
     dias_entre_contratos,
     f.nome AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     c_grande.objeto AS objeto,
     elementId(c_grande) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
  AND ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
RETURN id_contrato, data_assinatura, id_contrato_inicial, data_assinatura_inicial, valor_inicial, valor_contrato, multiplicador_salto, dias_entre_contratos, nome_fornecedor, cnpj_fornecedor, objeto, id_no_contrato, id_no_fornecedor
ORDER BY multiplicador_salto DESC, valor_contrato DESC
SKIP $offset
LIMIT $limit
