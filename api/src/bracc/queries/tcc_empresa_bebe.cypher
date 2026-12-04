// ==============================================================================
// TCC BR-ACC | Trilha: Contratação de Empresa Recém-Constituída (empresa_bebe)
// Terminologia Jurídica: Lei 14.133/21 Art. 67 • Qualificação Técnico-Operacional
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 67 (Qualificação técnico-profissional e técnico-operacional) e Art. 69 (Qualificação econômico-financeira).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 642/2014-Plenário e Acórdão TCU nº 1.831/2014-Plenário: A contratação vultosa de empresa recém-constituída demanda verificação rigorosa da efetiva capacidade operacional e eventual sucessão fraudulenta.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-13694
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-14850
// Descrição Operacional do Filtro: Empresas recém-constituídas que vencem contratos de grande vulto sem histórico operacional.
// ==============================================================================
MATCH (e:Edital)<-[:GERADO_POR]-(c:Contrato)<-[:ASSINOU]-(f:Fornecedor)
WHERE f.data_abertura IS NOT NULL AND c.data_assinatura IS NOT NULL
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND f.data_abertura <= c.data_assinatura
WITH c.id AS id_contrato,
     e.id AS id_edital,
     f.nome AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     f.data_abertura AS data_abertura,
     c.data_assinatura AS data_assinatura,
     duration.inDays(date(f.data_abertura), date(c.data_assinatura)).days AS dias_de_vida_empresa,
     c.valor_final AS valor_contrato,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor,
     elementId(e) AS id_no_edital
WHERE dias_de_vida_empresa <= 180
  AND ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
  AND ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
RETURN id_contrato, id_edital, nome_fornecedor, cnpj_fornecedor, data_abertura, data_assinatura, dias_de_vida_empresa, valor_contrato, id_no_contrato, id_no_fornecedor, id_no_edital
ORDER BY dias_de_vida_empresa ASC, valor_contrato DESC
SKIP $offset
LIMIT $limit
