// ==============================================================================
// TCC BR-ACC | Trilha: Assinatura Anterior à Publicação do Edital (cronologia)
// Terminologia Jurídica: Lei 14.133/21 Art. 17 e Art. 54 • Sequência Cronológica
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 17 (Sequência das fases licitatórias) e Art. 54 (Publicidade prévia do edital); Lei nº 8.666/1993, Art. 21; CF/88, Art. 37, caput e XXI.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.488/2023-Plenário e Acórdão TCU nº 1.550/2025-2ª Câmara: É irregular a execução ou cobertura contratual sem previsão e formalização prévia regular, afrontando o princípio da publicidade e a sequência legal do certame.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-154462
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-181089
// Descrição Operacional do Filtro: Contratos assinados antes da publicação do edital convocatório.
// ==============================================================================
MATCH (e:Edital)<-[:GERADO_POR]-(c:Contrato)
WHERE ($ano IS NULL OR c.data_assinatura STARTS WITH toString($ano))
  AND c.data_assinatura IS NOT NULL
  AND e.data_publicacao IS NOT NULL
  AND c.data_assinatura < e.data_publicacao
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND NOT toLower(coalesce(e.modalidade, '')) CONTAINS 'inexigibilidade'
  AND NOT toLower(coalesce(c.objeto, e.objeto, '')) CONTAINS 'carona'
  AND NOT toLower(coalesce(c.objeto, e.objeto, '')) CONTAINS 'ades'
WITH e, c,
     duration.inDays(date(substring(e.data_publicacao, 0, 10)), date(substring(c.data_assinatura, 0, 10))).days AS dias_diferenca
WHERE dias_diferenca < 0 AND dias_diferenca >= -90
  AND (
    toLower(coalesce(e.modalidade, '')) CONTAINS 'preg'
    OR toLower(coalesce(e.modalidade, '')) CONTAINS 'concorr'
    OR dias_diferenca <= -7
  )
OPTIONAL MATCH (c)<-[:ASSINOU]-(f:Fornecedor)
WITH c.id AS id_contrato,
     c.data_assinatura AS data_assinatura,
     e.id AS id_edital,
     e.data_publicacao AS data_publicacao,
     dias_diferenca AS dias_entre_edital_e_contrato,
     c.valor_final AS valor_contrato,
     f.cnpj AS cnpj_fornecedor,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + coalesce(f.cnpj, 'S/N')) AS nome_fornecedor,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     elementId(c) AS id_no_contrato,
     elementId(e) AS id_no_edital,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
RETURN id_contrato, data_assinatura, id_edital, data_publicacao, dias_entre_edital_e_contrato, valor_contrato, cnpj_fornecedor, nome_fornecedor, orgao_nome, id_no_contrato, id_no_edital, id_no_fornecedor
ORDER BY dias_entre_edital_e_contrato ASC, valor_contrato DESC
SKIP $offset
LIMIT $limit
