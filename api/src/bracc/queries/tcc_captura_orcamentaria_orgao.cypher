// ==============================================================================
// TCC BR-ACC | Trilha: Predominância de Fornecedor Único no Orçamento do Órgão (captura_orcamentaria)
// Terminologia Jurídica: Lei 14.133/21 Art. 11 • Higidez Concorrencial
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Arts. 5º e 11 (Competitividade, isonomia e planejamento); CF/88, Art. 37, caput; Metodologia Fazekas & Tóth (DIGIWHIST).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.622/2015-Plenário e Indicador DIGIWHIST CRI: A captura estrutural de grande parcela do orçamento de um órgão por um único fornecedor sinaliza fragilidade na governança de aquisições e baixa contestabilidade dos certames.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/acordao-completo/2622/2015/Plen%C3%A1rio
//   - Fonte oficial: https://www.govtransparency.eu/corruption-risk-index/
// Descrição Operacional do Filtro: Órgãos onde um único fornecedor abocanha 70% ou mais de todo o orçamento contratado.
// ==============================================================================
MATCH (c:Contrato)
WHERE c.orgao_nome IS NOT NULL 
  AND c.valor_final >= 10000.0 AND c.valor_final <= 500000000.0
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND ($ano IS NULL OR c.data_assinatura STARTS WITH toString($ano))
MATCH (f:Fornecedor)-[:ASSINOU]->(c)
WHERE NOT coalesce(f.cnpj, '') IN [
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
  AND NOT toLower(coalesce(f.nome, f.razao_social, '')) =~ '.*(distribuidora|energia|eletric|saneamento|corsan|cemig|copasa|sabesp|sanepar|telecom|caixa economica|banco do brasil|prodesp|serpro|dataprev|light serv|finatec|funda[çc][aã]o).*'
WITH c.orgao_cnpj AS orgao_cnpj,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     coalesce(c.uf, 'BR') AS uf,
     f.cnpj AS cnpj_fornecedor,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     sum(c.valor_final) AS valor_fornecedor,
     count(c) AS qtd_contratos,
     collect(c.id)[0..3] AS exemplos_contratos,
     elementId(f) AS id_no_fornecedor
WHERE qtd_contratos >= 2
WITH orgao_cnpj,
     orgao_nome,
     uf,
     sum(valor_fornecedor) AS total_orgao,
     collect({
       cnpj: cnpj_fornecedor,
       nome: nome_fornecedor,
       valor: valor_fornecedor,
       contratos: qtd_contratos,
       exemplos: exemplos_contratos,
       id_no_fornecedor: id_no_fornecedor
     }) AS fornecedores
WHERE total_orgao >= 1000000.0
UNWIND fornecedores AS forn
WITH orgao_cnpj,
     orgao_nome,
     uf,
     total_orgao,
     forn.cnpj AS cnpj_fornecedor,
     forn.nome AS nome_fornecedor,
     forn.valor AS valor_fornecedor,
     forn.contratos AS qtd_contratos,
     forn.exemplos AS exemplos_contratos,
     forn.id_no_fornecedor AS id_no_fornecedor,
     round((forn.valor / total_orgao) * 100, 2) AS taxa_captura_percentual
WHERE taxa_captura_percentual >= 70.0
  AND ($min_value IS NULL OR valor_fornecedor >= $min_value)
  AND ($max_value IS NULL OR valor_fornecedor <= $max_value)
RETURN orgao_cnpj,
       orgao_nome,
       uf,
       cnpj_fornecedor,
       nome_fornecedor,
       qtd_contratos,
       valor_fornecedor,
       total_orgao,
       taxa_captura_percentual,
       exemplos_contratos,
       id_no_fornecedor
ORDER BY taxa_captura_percentual DESC, valor_fornecedor DESC
SKIP $offset
LIMIT $limit
