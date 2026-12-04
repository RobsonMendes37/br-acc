// ==============================================================================
// TCC BR-ACC | Trilha: Contratação de Empresa com Situação Inapta ou Baixada (fornecedor_situacao_inapta_baixada)
// Terminologia Jurídica: Lei 14.133/21 Art. 68, I e III • IN RFB nº 2.119/2022
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Arts. 66 e 68, I e III (Inscrição ativa no CNPJ e regularidade fiscal); Instrução Normativa RFB nº 2.119/2022.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://normasinternet2.receita.fazenda.gov.br/#/consulta/externa/127567
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.793/2011-Plenário e IN RFB nº 2.119/2022: A verificação prévia da regularidade jurídica e cadastral na Receita Federal é requisito legal obrigatório para habilitação e contratação administrativa.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-28922
// Descrição Operacional do Filtro: Contratos contemporâneos (2023 em diante) ou com vigência ativa executados por empresas em situação cadastral inapta ou baixada perante a Receita Federal.
// ==============================================================================
MATCH (f:Fornecedor)-[:ASSINOU]->(c:Contrato)
WHERE f.situacao_cadastral IN ['BAIXADA', 'INAPTA', 'SUSPENSA', 'NULA']
  AND (c.data_vigencia_fim >= '2023-01-01' OR c.data_assinatura >= '2023-01-01')
  AND ($min_value IS NULL OR c.valor_final >= $min_value)
  AND ($max_value IS NULL OR c.valor_final <= $max_value)
  AND ($ano IS NULL OR substring(c.data_assinatura, 0, 4) = toString($ano))
WITH f.nome AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     f.situacao_cadastral AS situacao_cadastral,
     c.id AS id_contrato,
     c.data_assinatura AS data_assinatura,
     c.data_vigencia_fim AS vigencia_fim,
     c.valor_final AS valor_contratado,
     c.orgao_nome AS orgao_contratante,
     c.objeto AS objeto_contrato,
     elementId(f) AS id_no_fornecedor,
     elementId(c) AS id_no_contrato
RETURN nome_fornecedor, cnpj_fornecedor, situacao_cadastral, id_contrato, data_assinatura, 
       vigencia_fim, valor_contratado, orgao_contratante, objeto_contrato, id_no_fornecedor, id_no_contrato
ORDER BY valor_contratado DESC
SKIP $offset
LIMIT $limit
