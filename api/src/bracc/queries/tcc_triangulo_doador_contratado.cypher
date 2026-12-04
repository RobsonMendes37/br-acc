// ==============================================================================
// TCC BR-ACC | Trilha: Triangulação entre Doador Eleitoral, Órgão e Contratado (triangulo_doador_contratado)
// Terminologia Jurídica: Lei 9.504/97 Art. 73 • STF ADI 4.650 • Triangulação
// Fundamentação Legal Verificada: Lei nº 9.504/1997, Art. 73; CF/88, Art. 37, caput; STF ADI nº 4.650/DF; Lei nº 12.813/2013, Art. 5º.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l9504.htm
// Jurisprudência / Referência Técnica Verificada: STF ADI nº 4.650/DF e Acórdão TCU nº 80/2020-Plenário: O fechamento cíclico entre doação eleitoral de sócio/empresa e vitória em contratos sob a gestão do beneficiário é indício prioritário para auditoria de conflito de interesses.
//   - Fonte oficial: https://portal.stf.jus.br/processos/detalhe.asp?incidente=4136819
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
// Descrição Operacional do Filtro: Sócios de fornecedores que doaram para candidatos e a empresa celebrou contratos de vulto com o Estado.
// ==============================================================================
MATCH (p:Person)-[:REALIZOU_DOACAO_ELEITORAL]->(d:Doacao_TSE)-[:DESTINADA_A]->(cand:Candidato)
MATCH (p)-[s:SOCIO_DE]->(f:Fornecedor)-[:ASSINOU]->(ct:Contrato)
WHERE coalesce(ct.flag_outlier_extremo, false) = false
OPTIONAL MATCH (org:OrgaoPublico)-[:PUBLICOU]->(ct)
WITH p.name AS socio_doador,
     p.cpf_mascarado AS cpf_socio,
     s.qualificacao AS qualificacao_socio,
     d.valor AS valor_doacao,
     d.ano AS ano_doacao,
     cand.nome AS candidato_beneficiado,
     cand.cargo AS cargo_candidato,
     cand.partido AS partido_candidato,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + coalesce(f.cnpj, 'S/N')) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     count(DISTINCT ct) AS total_contratos,
     coalesce(sum(ct.valor_final), 0.0) AS valor_total_contratado,
     collect(DISTINCT coalesce(org.nome, ct.orgao_nome, 'Órgão Contratante'))[0..3] AS orgaos_contratantes,
     elementId(p) AS id_no_person,
     elementId(cand) AS id_no_candidato,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_total_contratado >= $min_value)
  AND ($max_value IS NULL OR valor_total_contratado <= $max_value)
  AND ($ano IS NULL OR d.ano = $ano)
RETURN socio_doador, cpf_socio, qualificacao_socio, valor_doacao, ano_doacao,
       candidato_beneficiado, cargo_candidato, partido_candidato,
       nome_fornecedor, cnpj_fornecedor, total_contratos, valor_total_contratado,
       valor_total_contratado AS valor_contrato,
       coalesce(orgaos_contratantes[0], 'Órgão Municipal de Contratação') AS orgao_nome,
       orgaos_contratantes,
       id_no_person, id_no_candidato, id_no_fornecedor
ORDER BY valor_total_contratado DESC
SKIP $offset
LIMIT $limit
