// ==============================================================================
// TCC BR-ACC | Trilha: Quadro Societário com Dirigente ou Filiado Partidário (socio_filiado_partido)
// Terminologia Jurídica: CF/88 Art. 37 • Lei 14.133/21 Art. 5º • Impessoalidade
// Fundamentação Legal Verificada: CF/88, Art. 37, caput (Princípios da Impessoalidade, Moralidade e Isonomia); Lei nº 14.133/2021, Art. 5º e Art. 9º, § 1º.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Referencial TCU de Combate à Fraude e à Corrupção (2018) e Acórdão TCU nº 1.409/2020-Plenário: A filiação partidária isolada não gera impedimento legal, mas sua convergência com vínculos decisórios ou parentesco no ente contratante demanda exame de impessoalidade.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-92814
//   - Fonte oficial: https://portal.tcu.gov.br/referencial-de-combate-a-fraude-e-a-corrupcao/
// Descrição Operacional do Filtro: Sócios e administradores de fornecedores detentores de contratos públicos que possuem filiação partidária ativa registrada no TSE.
// ==============================================================================
MATCH (p:Person)-[r:FILIADO_A]->(m:PartyMembership)
MATCH (p)-[s:SOCIO_DE]->(f:Fornecedor)-[:ASSINOU]->(ct:Contrato)
WHERE coalesce(ct.flag_outlier_extremo, false) = false
  AND NOT substring(coalesce(f.cnpj, ''), 0, 8) IN ['42422253', '33683111', '00000000', '00360305', '33657248', '34028316', '33000167', '15126437']
WITH p.name AS nome_socio,
     p.cpf_mascarado AS cpf_socio,
     coalesce(s.qualificacao, 'Sócio / Administrador') AS cargo_socio,
     coalesce(r.party, m.party) AS sigla_partido,
     coalesce(r.status, m.status, 'REGULAR') AS situacao_filiacao,
     coalesce(r.affiliation_date, m.affiliation_date) AS data_filiacao,
     coalesce(m.uf, p.uf) AS uf_filiacao,
     coalesce(r.match_confidence, 'medium') AS confianca_match,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + coalesce(f.cnpj, 'S/N')) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     count(DISTINCT ct) AS total_contratos,
     coalesce(sum(ct.valor_final), 0.0) AS valor_total_contratos,
     collect(DISTINCT coalesce(ct.orgao_nome, 'Órgão Contratante'))[0..3] AS orgaos_contratantes,
     elementId(p) AS id_no_person,
     elementId(m) AS id_no_membership,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_total_contratos >= $min_value)
  AND ($max_value IS NULL OR valor_total_contratos <= $max_value)
  AND ($partido IS NULL OR sigla_partido = $partido)
  AND ($ano IS NULL OR (data_filiacao IS NOT NULL AND substring(data_filiacao, 0, 4) = toString($ano)))
RETURN nome_socio, cpf_socio, cargo_socio, sigla_partido, situacao_filiacao,
       data_filiacao, uf_filiacao, confianca_match,
       nome_fornecedor, cnpj_fornecedor, total_contratos, valor_total_contratos,
       valor_total_contratos AS valor_contrato,
       coalesce(orgaos_contratantes[0], 'Órgão Contratante') AS orgao_nome,
       orgaos_contratantes,
       id_no_person, id_no_membership, id_no_fornecedor
ORDER BY valor_total_contratos DESC
SKIP $offset
LIMIT $limit
