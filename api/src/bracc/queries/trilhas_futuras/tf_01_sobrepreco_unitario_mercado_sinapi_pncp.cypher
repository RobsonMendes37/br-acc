// ==============================================================================
// TCC BR-ACC | Trilha Futura TF-01 — Sobrepreço Unitário vs. Mediana de Mercado (CATMAT/SINAPI)
// Terminologia Jurídica: Lei 14.133/21 Arts. 6º LVI, 23 e 59 IV • Sobrepreço Unitário por Item
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Arts. 6º LVI, 23 e 59, IV; Súmula TCU nº 259.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/sumula/SUMULA-EJURIS-20977
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 440/2025-Plenário e Acórdão TCU nº 2.622/2015-Plenário: Não há percentual tolerável de sobrepreço frente a referenciais oficiais de mercado (SINAPI/Painel de Preços).
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-180238
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/acordao-completo/2622/2015/Plen%C3%A1rio
// Descrição Operacional do Filtro: Compara preços unitários de itens contratados com a mediana histórica CATMAT/SINAPI (prevalência CGU 19,8%; requer ingestão ETL de ItemContrato e ReferenciaMercado).
// ==============================================================================
MATCH (f:Fornecedor)-[:ASSINOU]->(c:Contrato)-[:CONTEM_ITEM]->(it:ItemContrato)-[:CORRESPONDE_A]->(ref:ReferenciaMercado)
WHERE it.preco_unitario IS NOT NULL
  AND ref.mediana_mercado > 0
  AND it.preco_unitario > ref.mediana_mercado * 1.25
  AND (it.quantidade * (it.preco_unitario - ref.mediana_mercado)) >= 50000.0
WITH f, c, it, ref,
     round(((it.preco_unitario - ref.mediana_mercado) / ref.mediana_mercado) * 100.0, 2) AS sobrepreco_pct,
     round(it.quantidade * (it.preco_unitario - ref.mediana_mercado), 2) AS superfaturamento_estimado
RETURN f.cnpj AS cnpj_fornecedor,
       coalesce(f.nome, f.razao_social) AS nome_fornecedor,
       c.id AS id_contrato,
       it.descricao AS item_descricao,
       ref.codigo_catmat_sinapi AS codigo_referencia,
       it.preco_unitario AS preco_contratado,
       ref.mediana_mercado AS mediana_referencia,
       sobrepreco_pct,
       superfaturamento_estimado
ORDER BY superfaturamento_estimado DESC
SKIP $offset
LIMIT $limit;
