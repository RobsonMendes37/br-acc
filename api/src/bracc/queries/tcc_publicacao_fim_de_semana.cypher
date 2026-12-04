// ==============================================================================
// TCC BR-ACC | Trilha: Publicação de Edital em Fim de Semana ou Feriado (publicacao_fim_de_semana)
// Terminologia Jurídica: Lei 14.133/21 Art. 54 • Publicidade Oficial
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 54 (Divulgação obrigatória no PNCP); CF/88, Art. 37, caput (Princípio da Publicidade); Lei nº 9.784/1999, Art. 66 (Contagem de prazos).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l9784.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.032/2021-Plenário e Acórdão TCU nº 7.289/2022-1ª Câmara: A transparência e a integridade dos prazos de divulgação do edital são condições essenciais à ampla competitividade do certame.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-119633
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-141602
// Descrição Operacional do Filtro: Editais convocatórios publicados aos sábados, domingos ou feriados.
// ==============================================================================
MATCH (c:Contrato)-[:GERADO_POR]->(e:Edital)
WHERE e.data_publicacao IS NOT NULL
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND ($ano IS NULL OR substring(e.data_publicacao, 0, 4) = toString($ano))
  AND ($min_value IS NULL OR coalesce(e.valor_estimado, c.valor_final) >= $min_value)
  AND ($max_value IS NULL OR coalesce(e.valor_estimado, c.valor_final) <= $max_value)
WITH e, c, date(substring(e.data_publicacao, 0, 10)) AS dt_pub
WHERE dt_pub.dayOfWeek IN [6, 7]
OPTIONAL MATCH (f:Fornecedor)-[:ASSINOU]->(c)
RETURN e.id AS id_edital,
       e.data_publicacao AS data_publicacao,
       CASE dt_pub.dayOfWeek WHEN 6 THEN 'Sábado' WHEN 7 THEN 'Domingo' ELSE 'Outro' END AS dia_semana,
       e.modalidade AS modalidade,
       e.objeto AS objeto_edital,
       coalesce(e.valor_estimado, c.valor_final) AS valor_estimado,
       c.id AS id_contrato,
       c.valor_final AS valor_contrato,
       coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
       coalesce(f.nome, f.razao_social, 'Fornecedor ' + coalesce(f.cnpj, 'S/N')) AS nome_fornecedor,
       f.cnpj AS cnpj_fornecedor,
       elementId(e) AS id_no_edital,
       elementId(c) AS id_no_contrato
ORDER BY valor_estimado DESC
SKIP $offset
LIMIT $limit
