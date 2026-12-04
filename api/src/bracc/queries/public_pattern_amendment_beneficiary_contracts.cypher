// ==============================================================================
// TCC BR-ACC | Padrão Estrutural Público — Empresa Beneficiária de Emendas Parlamentares
// Terminologia Jurídica: CF/88 Art. 166 • STF ADPF nº 854 • Rastreabilidade de Emendas
// Fundamentação Legal Verificada: CF/88, Art. 166 (Emendas parlamentares); STF ADPF nº 854/DF; Lei nº 14.133/2021, Art. 5º.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm
//   - Fonte oficial: https://portal.stf.jus.br/processos/detalhe.asp?incidente=6198856
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.485/2022-Plenário e STF ADPF nº 854: Os recursos provenientes de emendas parlamentares submetem-se integralmente ao dever constitucional de transparência e rastreabilidade.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-142825
//   - Fonte oficial: https://portal.stf.jus.br/processos/detalhe.asp?incidente=6198856
// Descrição Operacional do Filtro: Agrega contratos e emendas parlamentares associadas a uma empresa específica no subgrafo de padrões públicos (`Company`/`Contract`/`Amendment`).
// ==============================================================================
MATCH (c:Company)
WHERE elementId(c) = $company_id
   OR c.cnpj = $company_identifier
   OR c.cnpj = $company_identifier_formatted
CALL {
  WITH c
  MATCH (a:Amendment)-[:BENEFICIOU]->(c)
  RETURN collect(DISTINCT a.amendment_id) AS amendment_ids
}
CALL {
  WITH c
  MATCH (c)-[:VENCEU]->(ct:Contract)
  RETURN collect(DISTINCT ct.contract_id) AS contract_ids,
         sum(coalesce(ct.value, 0.0)) AS contract_total,
         min(ct.date) AS contract_start,
         max(ct.date) AS contract_end
}
CALL {
  WITH c
  MATCH (a:Amendment)-[:BENEFICIOU]->(c)
  OPTIONAL MATCH (a)-[:GEROU_CONVENIO]->(cv:Convenio)
  RETURN collect(DISTINCT cv.convenio_id) AS convenio_ids,
         sum(DISTINCT coalesce(cv.value, 0.0)) AS convenio_total
}
WITH c,
     [x IN amendment_ids WHERE x IS NOT NULL AND x <> ''] AS amendment_ids,
     [x IN contract_ids WHERE x IS NOT NULL AND x <> ''] AS contract_ids,
     [x IN convenio_ids WHERE x IS NOT NULL AND x <> ''] AS convenio_ids,
     contract_total,
     convenio_total,
     contract_start,
     contract_end
WITH c,
     amendment_ids,
     contract_ids,
     convenio_ids,
     contract_total + convenio_total AS amount_total,
     contract_start AS window_start,
     contract_end AS window_end,
     [x IN amendment_ids + convenio_ids + contract_ids WHERE x IS NOT NULL AND x <> ''] AS evidence_refs
WHERE size(amendment_ids) > 0
  AND size(contract_ids) > 0
  AND size(evidence_refs) > 0
RETURN 'amendment_beneficiary_contracts' AS pattern_id,
       c.cnpj AS cnpj,
       c.razao_social AS company_name,
       toFloat(size(amendment_ids) + size(convenio_ids) + size(contract_ids)) AS risk_signal,
       amount_total AS amount_total,
       window_start AS window_start,
       window_end AS window_end,
       evidence_refs[0..toInteger($pattern_max_evidence_refs)] AS evidence_refs,
       size(evidence_refs) AS evidence_count
