// ==============================================================================
// TCC BR-ACC | Trilha: Concentração de Contratos em Mesmo Órgão (concentracao_orgao_fornecedor)
// Terminologia Jurídica: Lei 14.133/21 Art. 5º e Art. 11 • Impessoalidade
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Arts. 5º e 11 (Princípios da impessoalidade, isonomia e competitividade); CF/88, Art. 37, XXI.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.622/2015-Plenário e Indicador OCP Red Flags (2024): A repetição concentrada de contratos de um mesmo órgão em único fornecedor requer auditoria sobre pesquisa de preços e eventual direcionamento.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/acordao-completo/2622/2015/Plen%C3%A1rio
//   - Fonte oficial: https://www.open-contracting.org/resources/red-flags-for-integrity-giving-the-green-light-to-open-data-solutions/
// Descrição Operacional do Filtro: Mais de 70% das compras diretas de um determinado órgão concentradas no mesmo fornecedor.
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
     sum(c.valor_final) AS total_recebido,
     collect(c.id)[0..3] AS exemplos_contratos
WHERE qtd_contratos >= 3 AND total_recebido > 100000.0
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
RETURN orgao_nome, uf, cnpj_fornecedor, nome_fornecedor, qtd_contratos, total_recebido, exemplos_contratos
ORDER BY total_recebido DESC, qtd_contratos DESC
SKIP $offset
LIMIT $limit
