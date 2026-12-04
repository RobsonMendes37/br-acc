// ==============================================================================
// TCC BR-ACC | Padrão Estrutural Público — Fracionamento Abaixo do Limiar de Dispensa
// Terminologia Jurídica: Lei 14.133/21 Art. 75, § 1º • Lei 8.666/93 Art. 23, § 5º • Fracionamento
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 75, I, II e § 1º; Lei nº 8.666/1993, Art. 23, § 5º (Vedação ao fracionamento).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l8666cons.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 4.509/2020-1ª Câmara e Acórdão TCU nº 3.153/2011-Plenário: Múltiplos contratos de mesmo objeto abaixo do teto de dispensa cujo somatório ultrapassa a alçada configuram fracionamento.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-88816
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-18260
// Descrição Operacional do Filtro: Agrupa contratos individuais abaixo do limiar `$pattern_split_threshold_value` para aferir somatório no mesmo órgão e objeto.
// ==============================================================================
MATCH (c:Company)
WHERE elementId(c) = $company_id
   OR c.cnpj = $company_identifier
   OR c.cnpj = $company_identifier_formatted
MATCH (c)-[:VENCEU]->(ct:Contract)
WHERE ct.value IS NOT NULL
  AND ct.value <= toFloat($pattern_split_threshold_value)
  AND ct.contracting_org IS NOT NULL AND trim(ct.contracting_org) <> ''
  AND ct.object IS NOT NULL AND trim(ct.object) <> ''
  AND ct.date IS NOT NULL AND trim(ct.date) <> ''
WITH c,
     ct.contracting_org AS contracting_org,
     toLower(trim(ct.object)) AS object_key,
     substring(ct.date, 0, 7) AS year_month,
     collect(DISTINCT ct.contract_id) AS group_contract_ids,
     sum(coalesce(ct.value, 0.0)) AS group_total,
     min(ct.date) AS group_start,
     max(ct.date) AS group_end
WHERE size(group_contract_ids) >= toInteger($pattern_split_min_count)
WITH c,
     collect(group_contract_ids) AS id_groups,
     sum(group_total) AS amount_total,
     min(group_start) AS window_start,
     max(group_end) AS window_end,
     count(*) AS grouped_occurrences
WITH c,
     amount_total,
     window_start,
     window_end,
     grouped_occurrences,
     reduce(flat = [], ids IN id_groups | flat + ids) AS evidence_refs
WHERE size(evidence_refs) > 0
RETURN 'split_contracts_below_threshold' AS pattern_id,
       c.cnpj AS cnpj,
       c.razao_social AS company_name,
       toFloat(grouped_occurrences + size(evidence_refs)) AS risk_signal,
       amount_total AS amount_total,
       window_start AS window_start,
       window_end AS window_end,
       evidence_refs[0..toInteger($pattern_max_evidence_refs)] AS evidence_refs,
       size(evidence_refs) AS evidence_count
