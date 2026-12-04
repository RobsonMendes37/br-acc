// ==============================================================================
// TCC BR-ACC | Trilha Futura TF-04 — Inexecução ou Paralisação de Obra com Descompasso Físico-Financeiro
// Terminologia Jurídica: Lei 14.133/21 Arts. 137 e 155 • Descompasso Físico-Financeiro
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Arts. 137 e 155 (Inexecução contratual e extinção); Lei nº 4.320/1964, Art. 63.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l4320.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.793/2011-Plenário e Acórdão TCU nº 1.550/2025-2ª Câmara: Desembolso financeiro elevado dissociado da execução física atestada caracteriza risco grave de dano ao erário.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-28922
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-181089
// Descrição Operacional do Filtro: Sinaliza contratos de obra com execução financeira >= 75% e avanço físico <= 40% (prevalência CGU 8,7%; requer vistorias Obrasgov/Transferegov).
// ==============================================================================
MATCH (f:Fornecedor)-[:ASSINOU]->(c:Contrato)-[:EXECUTA_OBRA]->(ob:ObraPublica)
WHERE ob.pct_execucao_financeira >= 75.0
  AND ob.pct_execucao_fisica <= 40.0
  AND c.valor_final >= 250000.0
RETURN f.cnpj AS cnpj_fornecedor,
       coalesce(f.nome, f.razao_social) AS nome_fornecedor,
       c.id AS id_contrato,
       ob.situacao AS situacao_obra,
       ob.pct_execucao_financeira AS pct_financeiro,
       ob.pct_execucao_fisica AS pct_fisico,
       round(ob.pct_execucao_financeira - ob.pct_execucao_fisica, 1) AS descompasso_pp,
       c.valor_final AS valor_contrato
ORDER BY descompasso_pp DESC, valor_contrato DESC
SKIP $offset
LIMIT $limit;
