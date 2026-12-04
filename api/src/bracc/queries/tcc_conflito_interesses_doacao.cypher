// ==============================================================================
// TCC BR-ACC | Trilha: Desproporção entre Aporte Eleitoral e Contratos Obtidos (conflito_interesses_doacao)
// Terminologia Jurídica: Lei 12.813/13 Art. 5º • STF ADI 4.650
// Fundamentação Legal Verificada: Lei nº 12.813/2013, Art. 5º (Conflito de interesses); Lei nº 14.133/2021, Art. 9º, § 1º; STF ADI nº 4.650/DF.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/lei/l12813.htm
// Jurisprudência / Referência Técnica Verificada: STF ADI nº 4.650/DF e Acórdão TCU nº 80/2020-Plenário: A desproporção entre aportes eleitorais e contratos conquistados no ente público exige instrução para afastar desvio de finalidade e violação à impessoalidade.
//   - Fonte oficial: https://portal.stf.jus.br/processos/detalhe.asp?incidente=4136819
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
// Descrição Operacional do Filtro: Sócios que doaram para campanhas políticas e cujas empresas venceram contratos milionários subsequentes.
// ==============================================================================
MATCH (c:Candidato)<-[:DESTINADA_A]-(d:Doacao_TSE)<-[:REALIZOU_DOACAO_ELEITORAL]-(p:Person)-[:SOCIO_DE]->(f:Fornecedor)-[:ASSINOU]->(ct:Contrato)
WHERE coalesce(ct.flag_outlier_extremo, false) = false
WITH c.nome AS nome_candidato, c.cargo AS cargo_candidato, c.partido AS partido_candidato,
     p.name AS articulador_intermediario, p.cpf_mascarado AS cpf_articulador,
     d.valor AS valor_doacao, d.ano AS ano_doacao,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + coalesce(f.cnpj, 'S/N')) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     ct.objeto AS objeto_contrato, ct.valor_final AS valor_contrato,
     coalesce(ct.orgao_nome, 'Órgão Licitante') AS orgao_nome,
     coalesce(ct.orgao_nome, 'Órgão Licitante') AS orgao_contratante,
     ct.data_assinatura AS data_contrato,
     round(ct.valor_final / CASE WHEN d.valor > 0 THEN d.valor ELSE 1.0 END, 1) AS multiplicador_retorno,
     elementId(c) AS id_no_candidato,
     elementId(p) AS id_no_articulador,
     elementId(f) AS id_no_fornecedor,
     elementId(ct) AS id_no_contrato
WHERE ($ano IS NULL OR ct.data_assinatura STARTS WITH toString($ano) OR d.ano = $ano)
  AND ($min_value IS NULL OR ct.valor_final >= $min_value)
  AND ($max_value IS NULL OR ct.valor_final <= $max_value)
RETURN nome_candidato, cargo_candidato, partido_candidato, articulador_intermediario, cpf_articulador,
       valor_doacao, ano_doacao, nome_fornecedor, cnpj_fornecedor, objeto_contrato, valor_contrato,
       orgao_nome, orgao_contratante, data_contrato, multiplicador_retorno,
       id_no_candidato, id_no_articulador, id_no_fornecedor, id_no_contrato
ORDER BY valor_contrato DESC, valor_doacao DESC
SKIP $offset
LIMIT $limit
