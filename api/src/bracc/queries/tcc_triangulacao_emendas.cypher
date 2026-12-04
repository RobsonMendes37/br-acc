// ==============================================================================
// TCC BR-ACC | Trilha: Concentração de Execução de Emendas Parlamentares (triangulacao_emendas)
// Terminologia Jurídica: CF/88 Art. 166 • ADPF 854 STF • Emendas
// Fundamentação Legal Verificada: CF/88, Art. 166 (Emendas parlamentares ao orçamento); STF ADPF nº 854/DF (Transparência e rastreabilidade integral); Lei nº 14.133/2021, Art. 5º.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.485/2022-Plenário e STF ADPF nº 854: Ainda que provenientes de emendas parlamentares, os recursos públicos submetem-se integralmente ao dever constitucional de licitar, transparência e rastreabilidade até o beneficiário final.
//   - Fonte oficial: https://portal.stf.jus.br/processos/detalhe.asp?incidente=6198856
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-142825
// Descrição Operacional do Filtro: Recursos de emendas parlamentares direcionados a contratos de empresas ligadas ao mesmo grupo político.
// ==============================================================================
MATCH (c:Contrato)
WHERE ($ano IS NULL OR c.data_assinatura STARTS WITH toString($ano))
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND c.valor_final >= coalesce($min_value, 1000000.0)
  AND ($max_value IS NULL OR c.valor_final <= $max_value)
MATCH (f:Fornecedor)-[:ASSINOU]->(c)
MATCH (em:Emenda_Parlamentar)-[r:DESTINADA_A]->(f)
WHERE toString(em.ano) = substring(c.data_assinatura, 0, 4)
  AND ($ano IS NULL OR em.ano = $ano)
WITH c, f,
     count(DISTINCT em) AS total_emendas,
     sum(coalesce(r.valor, em.valor_empenhado, 0.0)) AS valor_total_emendas,
     collect(DISTINCT em.codigo)[0] AS codigo_emenda,
     collect(DISTINCT em.autor_nome)[0] AS autor_emenda,
     collect(DISTINCT em)[0] AS no_emenda_destaque
RETURN c.id AS id_contrato,
       'EDITAL_VINCULADO' AS id_edital,
       coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
       f.cnpj AS cnpj_fornecedor,
       coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
       c.valor_final AS valor_contrato,
       c.data_assinatura AS data_assinatura,
       codigo_emenda,
       autor_emenda,
       valor_total_emendas AS valor_emenda,
       elementId(c) AS id_no_contrato,
       elementId(f) AS id_no_fornecedor,
       elementId(no_emenda_destaque) AS id_no_edital
ORDER BY valor_contrato DESC
SKIP $offset
LIMIT $limit
