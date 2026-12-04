// ==============================================================================
// TCC BR-ACC | Trilha: Receita Concentrada em Único Ente Público (dependencia)
// Terminologia Jurídica: CF/88 Art. 37 • Lei 14.133/21 Art. 11 • Risco de Captura
// Fundamentação Legal Verificada: CF/88, Art. 37, caput (Impessoalidade, Moralidade e Eficiência); Lei nº 14.133/2021, Arts. 5º e 11.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.622/2015-Plenário e Indicador OCP Red Flags (2024): A dependência extrema da receita de um único ente comprador recomenda análise de governança das aquisições e verificação de possível direcionamento reiterado.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/acordao-completo/2622/2015/Plen%C3%A1rio
//   - Fonte oficial: https://www.open-contracting.org/resources/red-flags-for-integrity-giving-the-green-light-to-open-data-solutions/
// Descrição Operacional do Filtro: Fornecedores com 100% de receita concentrada em uma única prefeitura.
// ==============================================================================
MATCH (f:Fornecedor)-[:ASSINOU]->(c:Contrato)
WHERE coalesce(c.flag_outlier_extremo, false) = false
  AND coalesce(c.valor_final, 0.0) < 1000000000.0
  AND coalesce(c.orgao_cnpj, c.orgao_nome, c.ug_codigo, '') <> ''
WITH f,
     coalesce(c.orgao_cnpj, c.orgao_nome, c.ug_codigo) AS orgao_key,
     coalesce(c.orgao_nome, c.orgao_cnpj, c.ug_codigo) AS orgao_label,
     count(c) AS orgao_contratos,
     sum(coalesce(c.valor_final, 0.0)) AS orgao_valor,
     collect(elementId(c))[0] AS id_no_contrato_org
ORDER BY orgao_valor DESC
WITH f,
     sum(orgao_contratos) AS total_contratos_fornecedor,
     sum(orgao_valor) AS valor_total_fornecedor,
     count(DISTINCT orgao_key) AS orgaos_distintos,
     collect({key: orgao_key, label: orgao_label, cnt: orgao_contratos, val: orgao_valor, cid: id_no_contrato_org})[0] AS dom
WHERE valor_total_fornecedor > 0.0
  AND dom.val >= 250000.0
  AND (
    (dom.cnt >= 3 AND (dom.val / valor_total_fornecedor) >= 0.75)
    OR (dom.cnt >= 2 AND dom.val >= 500000.0 AND (dom.val / valor_total_fornecedor) >= 0.80)
  )
WITH f.cnpj AS cnpj_fornecedor,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + coalesce(f.cnpj, 'S/N')) AS nome_fornecedor,
     dom.cnt AS total_contratos,
     dom.val AS valor_total_acumulado,
     toString(round(1000.0 * dom.val / valor_total_fornecedor) / 10.0) + '%' AS taxa_concentracao,
     dom.label AS orgao_dominante,
     orgaos_distintos,
     elementId(f) AS id_no_fornecedor,
     dom.cid AS id_no_contrato
WHERE ($min_value IS NULL OR valor_total_acumulado >= $min_value)
  AND ($max_value IS NULL OR valor_total_acumulado <= $max_value)
RETURN cnpj_fornecedor, nome_fornecedor, total_contratos, valor_total_acumulado, taxa_concentracao, orgao_dominante, orgaos_distintos, id_no_fornecedor, id_no_contrato
ORDER BY valor_total_acumulado DESC
SKIP $offset
LIMIT $limit
