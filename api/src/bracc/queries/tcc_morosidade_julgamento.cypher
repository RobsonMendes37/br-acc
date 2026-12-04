// ==============================================================================
// TCC BR-ACC | Trilha: Intervalo Prolongado na Fase de Julgamento do Certame (morosidade_julgamento)
// Terminologia Jurídica: Lei 14.133/21 Art. 5º e Art. 11 • Eficiência e Celeridade
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 5º (Princípios da eficiência, celeridade e planejamento) e Art. 11; CF/88, Art. 37, caput.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.622/2015-Plenário e Acórdão TCU nº 1.214/2013-Plenário: A demora excessiva entre abertura do certame e assinatura do contrato deteriora a vantajosidade dos preços estimados e pode ensejar contratações emergenciais reflexas.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/acordao-completo/2622/2015/Plen%C3%A1rio
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-17124
// Descrição Operacional do Filtro: Intervalo excessivo entre a publicação do edital e a celebração do contrato superior a 180 dias.
// ==============================================================================
MATCH (c:Contrato)-[:GERADO_POR]->(e:Edital)
WHERE ($ano IS NULL OR substring(c.data_assinatura, 0, 4) = toString($ano))
  AND c.data_assinatura IS NOT NULL AND e.data_publicacao IS NOT NULL
  AND c.valor_final >= 50000.0 AND c.valor_final <= 500000000.0
  AND c.valor_final < 1000000000.0 AND coalesce(c.flag_outlier_extremo, false) = false
  AND duration.inDays(date(substring(e.data_publicacao, 0, 10)), date(substring(c.data_assinatura, 0, 10))).days > 180
  AND (e.modalidade CONTAINS 'Pregão' OR e.modalidade CONTAINS 'Concorrência' OR e.modalidade CONTAINS 'PREGÃO' OR e.modalidade CONTAINS 'CONCORRÊNCIA')
  AND NOT (toLower(coalesce(c.objeto, '')) CONTAINS 'registro de preç' 
        OR toLower(coalesce(c.objeto, '')) CONTAINS 'registro de prec' 
        OR toLower(coalesce(e.objeto, '')) CONTAINS 'registro de preç' 
        OR toLower(coalesce(e.modalidade, '')) CONTAINS 'srp')
  AND NOT substring(coalesce(c.orgao_cnpj, ''), 0, 8) IN ['02016440']
MATCH (f:Fornecedor)-[:ASSINOU]->(c)
WHERE NOT substring(coalesce(f.cnpj, ''), 0, 8) IN ['60444437', '02016440', '08336783', '17155730', '02336143']
WITH c.id AS id_contrato,
     c.data_assinatura AS data_assinatura,
     e.id AS id_edital,
     e.data_publicacao AS data_publicacao,
     duration.inDays(date(substring(e.data_publicacao, 0, 10)), date(substring(c.data_assinatura, 0, 10))).days AS dias_decorridos,
     c.valor_final AS valor_contrato,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     coalesce(c.orgao_nome, e.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     coalesce(c.orgao_cnpj, e.orgao_cnpj, '00000000000000') AS orgao_cnpj,
     coalesce(c.objeto, e.objeto, 'Objeto não especificado') AS objeto,
     elementId(c) AS id_no_contrato,
     elementId(e) AS id_no_edital,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
RETURN id_contrato, data_assinatura, id_edital, data_publicacao, dias_decorridos, 
       valor_contrato, nome_fornecedor, cnpj_fornecedor, orgao_nome, orgao_cnpj, 
       objeto, id_no_contrato, id_no_edital, id_no_fornecedor
ORDER BY dias_decorridos DESC, valor_contrato DESC
SKIP $offset
LIMIT $limit
