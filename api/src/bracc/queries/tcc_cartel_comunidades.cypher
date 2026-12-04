// ==============================================================================
// TCC BR-ACC | Trilha: Agrupamento Recorrente de Empresas em Licitações (cartel_comunidades)
// Terminologia Jurídica: Lei 12.529/11 Art. 36 • Art. 337-F CP • Louvain
// Fundamentação Legal Verificada: Lei nº 12.529/2011, Art. 36, I e § 3º, I (Cartel em licitações); Lei nº 14.133/2021, Art. 14, IV; Código Penal, Art. 337-F.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12529.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/decreto-lei/del2848compilado.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 834/2014-Plenário e Diretrizes OCDE sobre Bid Rigging: A existência de indícios vários, convergentes e concordantes de atuação em bloco fechado autoriza o TCU a declarar a inidoneidade das empresas envolvidas.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-14471
//   - Fonte oficial: https://www.oecd.org/en/topics/sub-issues/fighting-bid-rigging-in-public-procurement.html
// Descrição Operacional do Filtro: Grupos de fornecedores com sócio comum operando e vencendo no mesmo órgão comprador.
// ==============================================================================
MATCH (p:Person)-[:SOCIO_DE]->(f:Fornecedor)-[:ASSINOU]->(ct:Contrato)
WHERE ct.orgao_nome IS NOT NULL
  AND ct.valor_final < 1000000000.0
  AND coalesce(ct.flag_outlier_extremo, false) = false
  AND ($ano IS NULL OR substring(ct.data_assinatura, 0, 4) = toString($ano))
  AND NOT substring(coalesce(f.cnpj, ''), 0, 8) IN ['00000000', '00360305', '33683111', '42498600', '62577929', '34028316']
WITH coalesce(ct.orgao_nome, 'Órgão ' + coalesce(ct.orgao_cnpj, 'Desconhecido')) AS orgao_nome, 
     coalesce(ct.orgao_cnpj, '00000000000000') AS orgao_cnpj,
     p, collect(DISTINCT f) AS empresas, 
     sum(ct.valor_final) AS valor_total_grupo, count(DISTINCT ct) AS total_contratos_grupo
WHERE size(empresas) >= coalesce($min_empresas, 2)
WITH orgao_nome, orgao_cnpj, p.name AS articulador, p.cpf_mascarado AS cpf_articulador, 
     size(empresas) AS tamanho_comunidade, 
     [emp IN empresas | coalesce(emp.nome, emp.razao_social, 'Fornecedor ' + emp.cnpj)][0..5] AS empresas_cartel, 
     [emp IN empresas | emp.cnpj][0..5] AS cnpjs_cartel, 
     coalesce(empresas[0].nome, empresas[0].razao_social, 'Fornecedor ' + empresas[0].cnpj) AS nome_fornecedor,
     empresas[0].cnpj AS cnpj_fornecedor,
     valor_total_grupo, 
     valor_total_grupo AS valor_contrato,
     total_contratos_grupo, 
     elementId(p) AS id_no_articulador,
     elementId(empresas[0]) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_total_grupo >= $min_value)
  AND ($max_value IS NULL OR valor_total_grupo <= $max_value)
RETURN orgao_nome, orgao_cnpj, articulador, cpf_articulador, tamanho_comunidade, 
       empresas_cartel, cnpjs_cartel, nome_fornecedor, cnpj_fornecedor,
       valor_total_grupo, valor_contrato, total_contratos_grupo, 
       id_no_articulador, id_no_fornecedor
ORDER BY tamanho_comunidade DESC, valor_total_grupo DESC
SKIP $offset
LIMIT $limit
