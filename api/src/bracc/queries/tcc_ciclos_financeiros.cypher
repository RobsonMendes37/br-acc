// ==============================================================================
// TCC BR-ACC | Trilha: Topologia Cíclica de Relacionamentos Contratuais (ciclos_financeiros)
// Terminologia Jurídica: Lei 9.613/98 Art. 1º • Lei 12.846/13 Art. 5º
// Fundamentação Legal Verificada: Lei nº 9.613/1998, Art. 1º (Lavagem de capitais); Lei nº 12.846/2013, Art. 5º, IV; Lei nº 14.133/2021, Art. 14, IV.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l9613.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/lei/l12846.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 80/2020-Plenário e Referencial TCU de Combate à Fraude (2018): Fluxos financeiros e societários fechados em ciclo entre entidades interligadas constituem indícios convergentes para instrução conjunta com órgãos de controle.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
//   - Fonte oficial: https://portal.tcu.gov.br/referencial-de-combate-a-fraude-e-a-corrupcao/
// Descrição Operacional do Filtro: Detecção de caminhos fechados e fluxos circulares entre doações de campanha, empresas e contratos públicos.
// ==============================================================================
MATCH (p:Person)-[:REALIZOU_DOACAO_ELEITORAL]->(d:Doacao_TSE)-[:DESTINADA_A]->(cand:Candidato)
MATCH (p)-[:SOCIO_DE]->(f:Fornecedor)-[:ASSINOU]->(ct:Contrato)
WHERE ($min_value IS NULL OR ct.valor_final >= $min_value)
  AND ($ano IS NULL OR d.ano = $ano)
  AND coalesce(ct.flag_outlier_extremo, false) = false
WITH p.name AS pessoa_origem,
     d.valor AS valor_doacao,
     d.ano AS ano_doacao,
     cand.nome AS candidato_destino,
     cand.partido AS partido_candidato,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + coalesce(f.cnpj, 'S/N')) AS empresa_intermediaria,
     f.cnpj AS cnpj_empresa,
     ct.valor_final AS valor_contrato_governo,
     ct.objeto AS objeto_contrato,
     ct.data_assinatura AS data_contrato,
     coalesce(ct.orgao_nome, 'Órgão Contratante') AS orgao_nome,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + coalesce(f.cnpj, 'S/N')) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     ct.valor_final AS valor_contrato,
     elementId(p) AS id_no_person,
     elementId(cand) AS id_no_candidato,
     elementId(f) AS id_no_fornecedor,
     elementId(ct) AS id_no_contrato
RETURN pessoa_origem, valor_doacao, ano_doacao, candidato_destino, partido_candidato,
       empresa_intermediaria, cnpj_empresa, valor_contrato_governo, objeto_contrato, data_contrato,
       orgao_nome, nome_fornecedor, cnpj_fornecedor, valor_contrato,
       id_no_person, id_no_candidato, id_no_fornecedor, id_no_contrato
ORDER BY valor_contrato_governo DESC, valor_doacao DESC
SKIP $offset
LIMIT $limit
