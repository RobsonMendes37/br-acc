// ==============================================================================
// TCC BR-ACC | Padrão Estrutural Público — Adesões Múltiplas (Carona) à Ata de Registro de Preços
// Terminologia Jurídica: Lei 14.133/21 Art. 86, §§ 2º a 5º • Decreto 11.462/23 • Carona SRP
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 86, §§ 2º a 5º; Decreto nº 11.462/2023, Arts. 31 e 32 (Limites quantitativos de adesão à ARP).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/decreto/d11462.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.793/2011-Plenário e Acórdão TCU nº 1.794/2023-1ª Câmara: A adesão tardia a ata de registro de preços exige demonstração de vantajosidade e observância estrita aos limites legais.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-28922
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-147727
// Descrição Operacional do Filtro: Conta órgãos distintos contratando por adesão vinculada ao mesmo edital de Sistema de Registro de Preços (`b.srp = true`).
// ==============================================================================
MATCH (c:Company)
WHERE elementId(c) = $company_id
   OR c.cnpj = $company_identifier
   OR c.cnpj = $company_identifier_formatted
MATCH (c)-[:VENCEU]->(ct:Contract)-[:REFERENTE_A]->(b:Bid)
WHERE b.srp = true
  AND ct.contracting_org IS NOT NULL
  AND trim(ct.contracting_org) <> ''
WITH c,
     b.bid_id AS bid_id,
     collect(DISTINCT ct.contracting_org) AS orgs,
     collect(DISTINCT ct.contract_id) AS bid_contract_ids,
     sum(coalesce(ct.value, 0.0)) AS bid_total,
     min(ct.date) AS bid_start,
     max(ct.date) AS bid_end
WHERE size(orgs) >= toInteger($pattern_srp_min_orgs)
WITH c,
     collect(bid_id) AS bid_ids,
     collect(bid_contract_ids) AS contract_id_groups,
     collect(size(orgs)) AS org_sizes,
     sum(bid_total) AS amount_total,
     min(bid_start) AS window_start,
     max(bid_end) AS window_end
WITH c,
     amount_total,
     window_start,
     window_end,
     [x IN bid_ids WHERE x IS NOT NULL AND x <> ''] AS bid_ids,
     reduce(total_orgs = 0, size_item IN org_sizes | total_orgs + size_item) AS org_touchpoints,
     reduce(flat = [], ids IN contract_id_groups | flat + ids) AS contract_ids
WITH c,
     amount_total,
     window_start,
     window_end,
     bid_ids,
     org_touchpoints,
     [x IN contract_ids WHERE x IS NOT NULL AND x <> ''] AS contract_ids,
     [x IN bid_ids + contract_ids WHERE x IS NOT NULL AND x <> ''] AS evidence_refs
WHERE size(bid_ids) > 0
  AND size(evidence_refs) > 0
RETURN 'srp_multi_org_hitchhiking' AS pattern_id,
       c.cnpj AS cnpj,
       c.razao_social AS company_name,
       toFloat(size(bid_ids) + org_touchpoints) AS risk_signal,
       amount_total AS amount_total,
       window_start AS window_start,
       window_end AS window_end,
       evidence_refs[0..toInteger($pattern_max_evidence_refs)] AS evidence_refs,
       size(evidence_refs) AS evidence_count
