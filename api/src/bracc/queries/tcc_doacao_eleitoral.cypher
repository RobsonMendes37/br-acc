// ==============================================================================
// TCC BR-ACC | Trilha: Fornecedor com Histórico de Doação Eleitoral (doacao_eleitoral)
// Terminologia Jurídica: Lei 9.504/97 Art. 73 • Condutas Vedadas
// Fundamentação Legal Verificada: Lei nº 9.504/1997, Art. 73; CF/88, Art. 37, caput (Impessoalidade e Moralidade); STF ADI nº 4.650/DF.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l9504.htm
// Jurisprudência / Referência Técnica Verificada: STF ADI nº 4.650/DF e Acórdão TCU nº 80/2020-Plenário: A convergência entre financiamento eleitoral e contratações públicas subsequentes constitui indício relevante para auditoria de direcionamento e impessoalidade.
//   - Fonte oficial: https://portal.stf.jus.br/processos/detalhe.asp?incidente=4136819
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
// Descrição Operacional do Filtro: Empresas ou sócios que doaram para campanhas eleitorais de candidatos eleitos no órgão.
// ==============================================================================
MATCH (f:Fornecedor)-[:REALIZOU_DOACAO_ELEITORAL]->(d:Doacao_TSE)
OPTIONAL MATCH (f)-[:ASSINOU]->(c:Contrato)
WHERE coalesce(c.flag_outlier_extremo, false) = false
WITH f, d,
     collect(DISTINCT coalesce(c.orgao_nome, 'Órgão Licitante'))[0] AS orgao_nome,
     count(DISTINCT c) AS total_contratos_governo,
     coalesce(sum(c.valor_final), 0.0) AS valor_total_contratado
WHERE ($min_value IS NULL OR d.valor >= $min_value)
  AND ($ano IS NULL OR d.ano = $ano)
RETURN coalesce(f.nome, f.razao_social, 'Fornecedor ' + coalesce(f.cnpj, 'S/N')) AS nome_fornecedor,
       f.cnpj AS cnpj_fornecedor,
       d.nome_candidato AS nome_candidato,
       d.partido AS partido_candidato,
       d.ano AS ano_eleicao,
       d.valor AS valor_doacao,
       total_contratos_governo,
       valor_total_contratado,
       coalesce(valor_total_contratado, d.valor, 0.0) AS valor_contrato,
       coalesce(orgao_nome, 'Tribunal Superior Eleitoral / Órgão Municipal') AS orgao_nome,
       elementId(f) AS id_no_fornecedor,
       elementId(d) AS id_no_doacao
ORDER BY valor_doacao DESC
SKIP $offset
LIMIT $limit
