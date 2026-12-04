// ==============================================================================
// TCC BR-ACC | Padrão Estrutural Público — Recorrência de Inexigibilidade no Mesmo Órgão/Objeto
// Terminologia Jurídica: Lei 14.133/21 Art. 74 • Súmula TCU nº 255 • Inexigibilidade Recorrente
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 74 (Requisitos objetivos de inviabilidade de competição); Súmula TCU nº 255.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/sumula/SUMULA-EJURIS-18838
// Jurisprudência / Referência Técnica Verificada: Súmula TCU nº 255 e Acórdão TCU nº 2.761/2020-Plenário: Nas inexigibilidades com alegação de exclusividade ou notória especialização, cumpre verificar a veracidade da inviabilidade de competição.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/sumula/SUMULA-EJURIS-18838
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-100676
// Descrição Operacional do Filtro: Identifica repetição de contratações por inexigibilidade para objeto e órgão semelhantes em padrão público.
// ==============================================================================
MATCH (c:Company)
WHERE elementId(c) = $company_id
   OR c.cnpj = $company_identifier
   OR c.cnpj = $company_identifier_formatted
MATCH (c)-[:VENCEU]->(ct:Contract)-[:REFERENTE_A]->(b:Bid)
WHERE toLower(coalesce(b.modality, '')) CONTAINS 'inexig'
  AND ct.contracting_org IS NOT NULL
  AND trim(ct.contracting_org) <> ''
  AND ct.object IS NOT NULL
  AND trim(ct.object) <> ''
  AND ct.date IS NOT NULL
  AND trim(ct.date) <> ''
WITH c,
     ct.contracting_org AS contracting_org,
     toLower(trim(ct.object)) AS object_key,
     collect(DISTINCT ct.contract_id) AS contract_ids,
     collect(DISTINCT b.bid_id) AS bid_ids,
     sum(coalesce(ct.value, 0.0)) AS group_total,
     min(ct.date) AS group_start,
     max(ct.date) AS group_end
WHERE size(contract_ids) >= toInteger($pattern_inexig_min_recurrence)
WITH c,
     collect(contract_ids) AS contract_id_groups,
     collect(bid_ids) AS bid_id_groups,
     sum(group_total) AS amount_total,
     min(group_start) AS window_start,
     max(group_end) AS window_end,
     count(*) AS recurring_groups
WITH c,
     amount_total,
     window_start,
     window_end,
     recurring_groups,
     reduce(flat = [], ids IN contract_id_groups | flat + ids) AS contract_ids,
     reduce(flat = [], ids IN bid_id_groups | flat + ids) AS bid_ids
WITH c,
     amount_total,
     window_start,
     window_end,
     recurring_groups,
     [x IN contract_ids WHERE x IS NOT NULL AND x <> ''] AS contract_ids,
     [x IN bid_ids WHERE x IS NOT NULL AND x <> ''] AS bid_ids,
     [x IN contract_ids + bid_ids WHERE x IS NOT NULL AND x <> ''] AS evidence_refs
WHERE size(evidence_refs) > 0
RETURN 'inexigibility_recurrence' AS pattern_id,
       c.cnpj AS cnpj,
       c.razao_social AS company_name,
       toFloat(recurring_groups + size(contract_ids)) AS risk_signal,
       amount_total AS amount_total,
       window_start AS window_start,
       window_end AS window_end,
       evidence_refs[0..toInteger($pattern_max_evidence_refs)] AS evidence_refs,
       size(evidence_refs) AS evidence_count
