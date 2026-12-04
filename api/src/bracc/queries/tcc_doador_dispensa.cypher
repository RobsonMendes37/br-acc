// ==============================================================================
// TCC BR-ACC | Trilha: Dispensa de Licitação para Financiador de Campanha (doador_dispensa)
// Terminologia Jurídica: Lei 9.504/97 Art. 73 • CF/88 Art. 37 • Dispensa Direcionada
// Fundamentação Legal Verificada: Lei nº 9.504/1997, Art. 73; CF/88, Art. 37, caput (Impessoalidade e Moralidade); Lei nº 14.133/2021, Arts. 5º e 72; STF ADI nº 4.650/DF.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l9504.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: STF ADI nº 4.650/DF e Acórdão TCU nº 80/2020-Plenário: A cumulação de financiamento eleitoral com dispensa de licitação sem competição prévia exige instrução rigorosa de justificativa de preço e escolha do fornecedor.
//   - Fonte oficial: https://portal.stf.jus.br/processos/detalhe.asp?incidente=4136819
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
// Descrição Operacional do Filtro: Contratação direta por dispensa celebrada com pessoa ou empresa doadora de campanha eleitoral.
// ==============================================================================
MATCH (f:Fornecedor)-[:REALIZOU_DOACAO_ELEITORAL]->(d:Doacao_TSE)
MATCH (f)-[:ASSINOU]->(c:Contrato)-[:GERADO_POR]->(e:Edital)
WHERE e.modalidade IN ['Dispensa', 'Dispensa de Licitação', 'Inexigibilidade', 'Inexigibilidade de Licitação']
  AND coalesce(c.flag_outlier_extremo, false) = false AND c.valor_final <= 500000000.0
WITH c.id AS id_contrato,
     e.id AS id_edital,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     c.orgao_cnpj AS orgao_cnpj,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     d.nome_candidato AS candidato_beneficiado,
     d.partido AS partido_candidato,
     d.ano AS ano_eleicao,
     d.valor AS valor_doado,
     c.valor_final AS valor_dispensa,
     c.data_assinatura AS data_assinatura,
     e.modalidade AS modalidade,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor,
     elementId(d) AS id_no_doacao
WHERE ($min_value IS NULL OR valor_dispensa >= $min_value)
  AND ($max_value IS NULL OR valor_dispensa <= $max_value)
  AND ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
RETURN id_contrato, id_edital, orgao_nome, orgao_cnpj, nome_fornecedor, cnpj_fornecedor,
       candidato_beneficiado, partido_candidato, ano_eleicao, valor_doado, valor_dispensa,
       data_assinatura, modalidade, id_no_contrato, id_no_fornecedor, id_no_doacao
ORDER BY valor_dispensa DESC
SKIP $offset
LIMIT $limit
