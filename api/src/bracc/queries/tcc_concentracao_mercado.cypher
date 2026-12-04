// ==============================================================================
// TCC BR-ACC | Trilha: Concentração Elevada de Mercado Setorial (concentracao)
// Terminologia Jurídica: Lei 12.529/11 Art. 36 • Guia CADE (HHI)
// Fundamentação Legal Verificada: Lei nº 12.529/2011, Art. 36 (Infrações da ordem econômica); Lei nº 14.133/2021, Arts. 5º e 11 (Competitividade e isonomia).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12529.htm
// Jurisprudência / Referência Técnica Verificada: Guia de Combate a Cartéis em Licitações do CADE e Acórdão TCU nº 2.622/2015-Plenário: A concentração elevada de mercado (HHI) aponta risco de fechamento competitivo e exige ampliação da pesquisa de mercado e parcelamento do objeto.
//   - Fonte oficial: https://www.gov.br/cade/pt-br/centrais-de-conteudo/publicacoes-institucionais/guias-do-cade/guia-de-combate-a-carteis-em-licitacoes.pdf
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/acordao-completo/2622/2015/Plen%C3%A1rio
// Descrição Operacional do Filtro: Fornecedores com volume desproporcional de contratações no mesmo órgão.
// ==============================================================================
MATCH (f:Fornecedor)-[:ASSINOU]->(c:Contrato)
WHERE c.valor_final IS NOT NULL AND c.orgao_nome IS NOT NULL
  AND coalesce(c.flag_outlier_extremo, false) = false
WITH c.orgao_nome AS nome_orgao,
     f,
     count(c) AS total_contratos_orgao,
     sum(c.valor_final) AS valor_acumulado_orgao,
     collect(c.id)[0] AS id_contrato_amostra,
     collect(elementId(c))[0] AS id_no_contrato,
     max(substring(c.data_assinatura, 0, 4)) AS ano_mais_recente
WHERE total_contratos_orgao >= 2 
  AND valor_acumulado_orgao >= 100000.0
WITH nome_orgao,
     f.nome AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     total_contratos_orgao,
     valor_acumulado_orgao,
     id_contrato_amostra,
     id_no_contrato,
     elementId(f) AS id_no_fornecedor,
     ano_mais_recente
WHERE ($min_value IS NULL OR valor_acumulado_orgao >= $min_value)
  AND ($max_value IS NULL OR valor_acumulado_orgao <= $max_value)
  AND ($ano IS NULL OR ano_mais_recente = toString($ano))
RETURN nome_orgao, nome_fornecedor, cnpj_fornecedor, total_contratos_orgao, valor_acumulado_orgao, id_contrato_amostra, id_no_contrato, id_no_fornecedor, ano_mais_recente
ORDER BY valor_acumulado_orgao DESC
SKIP $offset
LIMIT $limit
