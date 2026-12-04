// ==============================================================================
// TCC BR-ACC | Trilha: Divulgação Tardia de Contrato no Portal Nacional (atraso_publicacao_pncp)
// Terminologia Jurídica: Lei 14.133/21 Art. 94 • Eficácia Contratual
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 94, I e II (Divulgação no PNCP em 20 ou 10 dias úteis como condição indispensável de eficácia); Art. 174.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.458/2021-Plenário e Acórdão TCU nº 585/2023-Plenário: A publicidade tempestiva dos contratos no repositório oficial é requisito de eficácia e transparência ativa obrigatória.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-122181
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-148726
// Descrição Operacional do Filtro: Contratos com publicação intempestiva no PNCP superior a 30 dias da assinatura, violando a condição legal de eficácia (Art. 94 Lei 14.133/21).
// ==============================================================================
MATCH (c:Contrato)
WHERE c.data_assinatura IS NOT NULL 
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND c.data_publicacao_dou IS NOT NULL
  AND size(c.data_assinatura) >= 10 
  AND size(c.data_publicacao_dou) >= 10
  AND c.data_assinatura >= '2021-04-01'
WITH c, duration.inDays(date(substring(c.data_assinatura, 0, 10)), date(substring(c.data_publicacao_dou, 0, 10))).days AS dias_atraso_publicacao
WHERE dias_atraso_publicacao > 30
WITH c, dias_atraso_publicacao
ORDER BY dias_atraso_publicacao DESC
SKIP $offset
LIMIT $limit
OPTIONAL MATCH (f:Fornecedor)-[:ASSINOU]->(c)
RETURN c.id AS id_contrato,
       f.nome AS nome_fornecedor,
       f.cnpj AS cnpj_fornecedor,
       c.data_assinatura AS data_assinatura,
       c.data_publicacao_dou AS data_publicacao_pncp,
       dias_atraso_publicacao,
       c.valor_final AS valor_contratado,
       c.orgao_nome AS orgao_contratante,
       c.objeto AS objeto_contrato,
       elementId(c) AS id_no_contrato,
       elementId(f) AS id_no_fornecedor
ORDER BY dias_atraso_publicacao DESC, valor_contratado DESC
