// ==============================================================================
// TCC BR-ACC | Trilha: Relação de Exclusividade Orçamentária com Fornecedor (hiperconcentracao_orgao)
// Terminologia Jurídica: CF/88 Art. 37 • Lei 14.133/21 Arts. 5º e 11
// Fundamentação Legal Verificada: CF/88, Art. 37, caput (Moralidade, Impessoalidade e Eficiência); Lei nº 14.133/2021, Arts. 5º e 11; Indicador OCP Red Flags.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.622/2015-Plenário e Guia OCP Red Flags (2024): A concentração recorrente das compras de um órgão em único fornecedor requer verificação da amplitude da pesquisa de mercado e da competitividade dos editais.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/acordao-completo/2622/2015/Plen%C3%A1rio
//   - Fonte oficial: https://www.open-contracting.org/resources/red-flags-for-integrity-giving-the-green-light-to-open-data-solutions/
// Descrição Operacional do Filtro: Órgãos municipais e federais com concentração atípica de despesas em um único fornecedor preferencial.
// ==============================================================================
MATCH (c:Contrato)<-[:ASSINOU]-(f:Fornecedor)
WHERE c.orgao_nome IS NOT NULL AND c.valor_final >= 10000.0 AND c.valor_final <= 500000000.0
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND ($ano IS NULL OR c.data_assinatura STARTS WITH toString($ano))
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
WITH c.orgao_nome AS orgao_nome,
     c.uf AS uf,
     f.cnpj AS cnpj_fornecedor,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     count(c) AS qtd_contratos,
     sum(c.valor_final) AS valor_total_fornecedor,
     collect(c.id)[0..3] AS exemplos_contratos
WHERE qtd_contratos >= 3 AND valor_total_fornecedor >= 1000000.0
  AND NOT (
    toLower(coalesce(nome_fornecedor, '')) CONTAINS 'distribuidora' 
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'energia'
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'eletric'
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'saneamento'
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'corsan'
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'cemig'
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'copasa'
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'sabesp'
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'sanepar'
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'telecom'
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'fiotec'
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'fundacao'
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'fundação'
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'caixa economica'
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'banco do brasil'
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'prodesp'
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'serpro'
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'dataprev'
    OR toLower(coalesce(nome_fornecedor, '')) CONTAINS 'light serv'
  )
  AND ($min_value IS NULL OR valor_total_fornecedor >= $min_value)
  AND ($max_value IS NULL OR valor_total_fornecedor <= $max_value)
RETURN orgao_nome, uf, cnpj_fornecedor, nome_fornecedor,
       qtd_contratos, valor_total_fornecedor, exemplos_contratos
ORDER BY valor_total_fornecedor DESC, qtd_contratos DESC
SKIP $offset
LIMIT $limit
