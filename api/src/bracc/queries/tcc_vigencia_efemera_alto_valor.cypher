// ==============================================================================
// TCC BR-ACC | Trilha: Contrato de Alto Valor com Prazo de Vigência Reduzido (vigencia_efemera_alto_valor)
// Terminologia Jurídica: Lei 14.133/21 Art. 105 • Lei 4.320/64 Arts. 62-63
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 105 (Duração vinculada à execução e créditos orçamentários); Lei nº 4.320/1964, Arts. 62 e 63 (Liquidação regular da despesa).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l4320.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.488/2023-Plenário e Acórdão TCU nº 1.550/2025-2ª Câmara: A contratação vultosa com vigência ultracurta demanda verificação da efetiva entrega física e da ausência de pagamento para cobertura de serviços pretéritos sem contrato.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-154462
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-181089
// Descrição Operacional do Filtro: Contratos de alto valor (>= R$ 100.000,00) com prazo de vigência integral de 1 a 5 dias.
// ==============================================================================
MATCH (c:Contrato)
WHERE c.data_vigencia_inicio IS NOT NULL 
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND c.data_vigencia_fim IS NOT NULL
  AND size(c.data_vigencia_inicio) >= 10
  AND size(c.data_vigencia_fim) >= 10
  AND c.valor_final >= 100000.0
  AND ($min_value IS NULL OR c.valor_final >= $min_value)
  AND ($max_value IS NULL OR c.valor_final <= $max_value)
WITH c, duration.inDays(date(substring(c.data_vigencia_inicio, 0, 10)), date(substring(c.data_vigencia_fim, 0, 10))).days AS dias_vigencia
WHERE dias_vigencia >= 0 AND dias_vigencia <= 5
WITH c, dias_vigencia
ORDER BY c.valor_final DESC, dias_vigencia ASC
SKIP $offset
LIMIT $limit
OPTIONAL MATCH (f:Fornecedor)-[:ASSINOU]->(c)
RETURN c.id AS id_contrato,
       f.nome AS nome_fornecedor,
       f.cnpj AS cnpj_fornecedor,
       dias_vigencia,
       c.data_vigencia_inicio AS vigencia_inicio,
       c.data_vigencia_fim AS vigencia_fim,
       c.valor_final AS valor_contratado,
       c.orgao_nome AS orgao_contratante,
       c.objeto AS objeto_contrato,
       elementId(c) AS id_no_contrato,
       elementId(f) AS id_no_fornecedor
ORDER BY valor_contratado DESC, dias_vigencia ASC
