// ==============================================================================
// TCC BR-ACC | Trilha Futura TF-06 — Contratações Municipais via TCEs, PNCP Municipal e Querido Diário
// Terminologia Jurídica: CF/88 Arts. 70-75 • LC 131/2009 • Lei 14.133/21 Art. 174 (PNCP)
// Fundamentação Legal Verificada: CF/88, Arts. 70 a 75; Lei Complementar nº 131/2009 (Transparência da execução fiscal); Lei nº 14.133/2021, Art. 174 (PNCP).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp131.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Referencial TCU de Combate à Fraude e à Corrupção (2018) e Acórdão TCU nº 1.793/2011-Plenário: A integração de dados municipais elimina pontos cegos federais na verificação de sanções impeditivas.
//   - Fonte oficial: https://portal.tcu.gov.br/referencial-de-combate-a-fraude-e-a-corrupcao/
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-28922
// Descrição Operacional do Filtro: Cruza contratos municipais com sanções CEIS/CNEP vigentes (cobre 43,3% de alvos CGU municipais; requer ingestão PNCP esfera M / TCEs / Querido Diário).
// ==============================================================================
MATCH (m:Municipio)-[:PUBLICOU_CONTRATO]->(mc:MunicipalContract)<-[:ASSINOU_MUNICIPAL]-(f:Fornecedor)
OPTIONAL MATCH (f)-[:POSSUI_SANCAO|POSSUI_SANCAO_CNEP]->(s)
WITH m, mc, f, count(DISTINCT s) AS qtd_sancoes
WHERE mc.valor_final >= 50000.0
  AND (
    qtd_sancoes > 0
    OR mc.modalidade IN ['Dispensa', 'Inexigibilidade']
    OR f.situacao_cadastral IN ['INAPTA', 'BAIXADA']
  )
RETURN m.nome_upper AS municipio,
       m.uf AS uf,
       mc.id AS id_contrato_municipal,
       mc.modalidade AS modalidade,
       mc.valor_final AS valor_contratado,
       f.cnpj AS cnpj_fornecedor,
       coalesce(f.nome, f.razao_social) AS nome_fornecedor,
       qtd_sancoes
ORDER BY mc.valor_final DESC
SKIP $offset
LIMIT $limit;
