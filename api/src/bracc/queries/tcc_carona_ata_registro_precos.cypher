// ==============================================================================
// TCC BR-ACC | Trilha: Múltiplas Adesões a Ata de Registro de Preços (carona_srp)
// Terminologia Jurídica: Lei 14.133/21 Art. 86, §§ 2º a 5º • Limites da Adesão
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 86, §§ 2º a 5º (Requisitos e tetos para adesão a Atas de Registro de Preços); Decreto nº 11.462/2023, Arts. 31 e 32.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/decreto/d11462.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.793/2011-Plenário e Acórdão TCU nº 1.794/2023-1ª Câmara: A adesão tardia (carona) a ata de registro de preços exige demonstração efetiva de vantajosidade econômica e observância aos limites quantitativos legais.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-28922
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-147727
// Descrição Operacional do Filtro: Adesões atípicas ou de grande vulto a atas de registro de preços de outros entes federativos.
// ==============================================================================
MATCH (e:Edital)<-[:GERADO_POR]-(c:Contrato)<-[:ASSINOU]-(f:Fornecedor)
WHERE (e.modalidade CONTAINS 'Registro de Preço' OR e.objeto CONTAINS 'SRP' OR e.objeto CONTAINS 'REGISTRO DE PREÇO')
  AND (toUpper(c.objeto) CONTAINS 'ADES' OR toUpper(c.objeto) CONTAINS 'CARONA')
  AND (
    (e.valor_estimado IS NOT NULL AND c.valor_final > e.valor_estimado * 0.5) OR
    (e.valor_estimado IS NULL AND c.valor_final > 5000000.0)
  )
  AND coalesce(c.flag_outlier_extremo, false) = false AND c.valor_final <= 500000000.0
WITH c.id AS id_contrato,
     e.id AS id_edital,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_contratante,
     c.orgao_cnpj AS orgao_cnpj,
     c.valor_final AS valor_adesao,
     c.data_assinatura AS data_assinatura,
     e.objeto AS objeto_ata,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor,
     elementId(e) AS id_no_edital
WHERE ($min_value IS NULL OR valor_adesao >= $min_value)
  AND ($max_value IS NULL OR valor_adesao <= $max_value)
  AND ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
RETURN id_contrato, id_edital, nome_fornecedor, cnpj_fornecedor, orgao_nome, orgao_contratante,
       orgao_cnpj, valor_adesao, data_assinatura, objeto_ata, id_no_contrato, id_no_fornecedor, id_no_edital
ORDER BY valor_adesao DESC
SKIP $offset
LIMIT $limit
