// ==============================================================================
// TCC BR-ACC | Trilha: Contratação Pública de Ex-Fornecedor de Campanha Eleitoral (candidato_contratou_fornecedor_campanha)
// Terminologia Jurídica: CF/88 Art. 37 • Lei 9.504/97 Art. 73 • STF ADI 4.650
// Fundamentação Legal Verificada: CF/88, Art. 37, caput (Impessoalidade e Moralidade); Lei nº 9.504/1997, Art. 73; STF ADI nº 4.650/DF; Lei nº 14.133/2021, Art. 5º.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l9504.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 80/2020-Plenário e STF ADI nº 4.650/DF: A contratação de ex-fornecedor ou financiador de campanha eleitoral pelo candidato eleito requer auditoria sobre a regularidade da disputa e os preços praticados.
//   - Fonte oficial: https://portal.stf.jus.br/processos/detalhe.asp?incidente=4136819
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
// Descrição Operacional do Filtro: Empresas prestadoras de serviços de campanha eleitoral que posteriormente celebram contratos públicos com o Estado.
// ==============================================================================
MATCH (c:Candidato)-[r:CONTRATOU_CAMPANHA]->(f:Fornecedor)
WHERE NOT substring(coalesce(f.cnpj, ''), 0, 8) IN ['00360305', '00000000', '60746948', '60701190', '90400888', '04368898', '02341490', '76483817', '40432544', '02558157', '02421421', '76535764']
  AND NOT toLower(coalesce(r.despesa, '')) CONTAINS 'tarifa'
  AND NOT toLower(coalesce(r.despesa, '')) CONTAINS 'taxa'
  AND NOT toLower(coalesce(r.despesa, '')) CONTAINS 'banc'
  AND NOT toLower(coalesce(r.despesa, '')) CONTAINS 'ted'
  AND NOT toLower(coalesce(r.despesa, '')) CONTAINS 'pix'
  AND NOT toLower(coalesce(r.despesa, '')) CONTAINS 'energia'
  AND NOT toLower(coalesce(r.despesa, '')) CONTAINS 'luz'
  AND NOT toLower(coalesce(r.despesa, '')) CONTAINS 'telefone'
  AND NOT toLower(coalesce(r.despesa, '')) CONTAINS 'telefonia'
MATCH (f)-[:ASSINOU]->(ct:Contrato)
WHERE coalesce(ct.flag_outlier_extremo, false) = false
WITH c.nome AS nome_candidato,
     c.cargo AS cargo_candidato,
     c.partido AS partido_candidato,
     c.municipio AS municipio_eleicao,
     c.uf AS uf_eleicao,
     r.ano AS ano_campanha,
     r.valor AS valor_gasto_campanha,
     r.despesa AS tipo_despesa_campanha,
     coalesce(f.nome, f.razao_social, f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     count(DISTINCT ct) AS total_contratos_publicos,
     coalesce(sum(ct.valor_final), 0.0) AS valor_total_contratos,
     collect(DISTINCT ct.orgao_nome)[0..3] AS orgaos_contratantes,
     max(ct.data_assinatura) AS data_ultimo_contrato,
     elementId(c) AS id_no_candidato,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_total_contratos >= $min_value)
  AND ($max_value IS NULL OR valor_total_contratos <= $max_value)
  AND ($ano IS NULL OR r.ano = $ano OR substring(data_ultimo_contrato, 0, 4) = toString($ano))
RETURN nome_candidato,
       cargo_candidato,
       partido_candidato,
       municipio_eleicao,
       uf_eleicao,
       ano_campanha,
       valor_gasto_campanha,
       tipo_despesa_campanha,
       nome_fornecedor,
       cnpj_fornecedor,
       total_contratos_publicos,
       valor_total_contratos,
       orgaos_contratantes,
       data_ultimo_contrato,
       id_no_candidato,
       id_no_fornecedor
ORDER BY valor_total_contratos DESC, valor_gasto_campanha DESC
SKIP $offset
LIMIT $limit
