// ==============================================================================
// TCC BR-ACC | Trilha: Repetição Sistemática de Fornecedor em Dispensas (recorrencia)
// Terminologia Jurídica: Lei 14.133/21 Art. 11 e Art. 75, § 1º • Impessoalidade
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Arts. 5º, 11 e 75, § 1º (Princípios da impessoalidade e isonomia nas contratações diretas); CF/88, Art. 37, XXI.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 4.509/2020-1ª Câmara e Acórdão TCU nº 2.622/2015-Plenário: A contratação direta reiterada do mesmo fornecedor para objetos previsíveis indica ausência de planejamento e possível fuga ao procedimento licitatório.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-88816
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/acordao-completo/2622/2015/Plen%C3%A1rio
// Descrição Operacional do Filtro: Mesmo fornecedor contemplado repetidamente por dispensa no mesmo órgão durante o exercício.
// ==============================================================================
MATCH (c:Contrato)
WHERE coalesce(c.flag_outlier_extremo, false) = false 
  AND c.valor_final >= 10000.0 AND c.valor_final <= 500000000.0
  AND c.orgao_cnpj IS NOT NULL 
  AND c.data_assinatura IS NOT NULL
  AND ($ano IS NULL OR c.data_assinatura STARTS WITH toString($ano))
MATCH (c)-[:GERADO_POR]->(e:Edital)
WHERE (e.modalidade = 'Dispensa' OR e.modalidade = 'Dispensa de Licitação')
MATCH (f:Fornecedor)-[:ASSINOU]->(c)
WHERE NOT coalesce(f.cnpj, '') IN [
    '00360305000104', '00000000000191', '62577929000135', '33683111000107', 
    '42498600000171', '60444437000146', '37116704000134', '00799205000189',
    '07607851000227', '03795071001350'
]
  AND NOT coalesce(f.cnpj, '') STARTS WITH '00360305' // Caixa Econômica Federal
  AND NOT coalesce(f.cnpj, '') STARTS WITH '00000000' // Banco do Brasil
  AND NOT coalesce(f.cnpj, '') STARTS WITH '62577929' // PRODESP
  AND NOT coalesce(f.cnpj, '') STARTS WITH '33683111' // SERPRO
  AND NOT coalesce(f.cnpj, '') STARTS WITH '42498600' // DATAPREV
  AND NOT coalesce(f.cnpj, '') STARTS WITH '60444437' // LIGHT S.A.
  AND NOT coalesce(f.cnpj, '') STARTS WITH '37116704' // FINATEC
  AND NOT coalesce(f.cnpj, '') STARTS WITH '00799205' // FAP
  AND NOT coalesce(f.cnpj, '') STARTS WITH '07607851' // HEMOBRAS
  AND NOT coalesce(f.cnpj, '') STARTS WITH '03795071' // SENAI
  AND NOT toLower(coalesce(f.nome, f.razao_social, '')) =~ '.*(distribuidora|energia|eletric|saneamento|corsan|cemig|copasa|sabesp|sanepar|telecom|fiotec|caixa economica|banco do brasil|prodesp|serpro|dataprev|light serv|finatec|funda[çc][aã]o|fundacao).*'
WITH f, 
     c.orgao_cnpj AS orgao_cnpj, 
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome, 
     substring(c.data_assinatura, 0, 4) AS ano_exercicio,
     count(c) AS qtd_dispensas_fornecedor, 
     sum(c.valor_final) AS valor_acumulado_fornecedor,
     collect({
         id_contrato: c.id,
         data_assinatura: c.data_assinatura,
         valor_contrato: c.valor_final,
         objeto_contrato: c.objeto,
         id_no_contrato: elementId(c),
         id_no_edital: elementId(e),
         id_no_fornecedor: elementId(f)
     }) AS contratos
WHERE qtd_dispensas_fornecedor >= 2 
  AND valor_acumulado_fornecedor >= 50000.0
UNWIND contratos AS item
WITH item.id_contrato AS id_contrato,
     item.data_assinatura AS data_assinatura,
     item.objeto_contrato AS objeto_contrato,
     orgao_cnpj,
     orgao_nome,
     ano_exercicio,
     qtd_dispensas_fornecedor,
     valor_acumulado_fornecedor,
     item.valor_contrato AS valor_contrato,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     item.id_no_contrato AS id_no_contrato,
     item.id_no_edital AS id_no_edital,
     item.id_no_fornecedor AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_acumulado_fornecedor >= $min_value)
  AND ($max_value IS NULL OR valor_acumulado_fornecedor <= $max_value)
RETURN id_contrato, data_assinatura, objeto_contrato, orgao_cnpj, orgao_nome, ano_exercicio,
       qtd_dispensas_fornecedor, valor_acumulado_fornecedor, valor_contrato,
       nome_fornecedor, cnpj_fornecedor, id_no_contrato, id_no_edital, id_no_fornecedor
ORDER BY valor_acumulado_fornecedor DESC, qtd_dispensas_fornecedor DESC
SKIP $offset
LIMIT $limit
