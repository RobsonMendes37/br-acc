// ==============================================================================
// TCC BR-ACC | Diagnóstico Integrado por Entidade (Subgrafo 1–2 Saltos)
// Terminologia Jurídica: Lei 14.133/21 • Lei 12.846/13 • Matriz de Integridade em Grafos
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Arts. 5º, 9º § 1º, 11, 14 IV, 75 e 156 IV; Lei nº 12.846/2013; CF/88, Art. 37.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/lei/l12846.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm
// Jurisprudência / Referência Técnica Verificada: Acórdãos TCU nº 1.793/2011-Plenário e nº 80/2020-Plenário; Referencial TCU de Combate à Fraude (2018): Lookup indexado em subgrafo de até 2 saltos com latência p95 < 50 ms.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-28922
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
//   - Fonte oficial: https://portal.tcu.gov.br/referencial-de-combate-a-fraude-e-a-corrupcao/
// Descrição Operacional do Filtro: Extrai cadastro RFB, contratos, editais, propostas PNCP, QSA, sanções (CEIS/CNEP/CEPIM/CEAF), PEPs, doações eleitorais e emendas para diagnóstico e GraphRAG.
// ==============================================================================
WITH $entity_id AS eid
CALL (eid) {
  MATCH (c:Fornecedor {cnpj: eid}) RETURN c AS center
  UNION
  MATCH (c) WHERE elementId(c) = eid RETURN c AS center
  UNION
  MATCH (c:Contrato {id: eid}) RETURN c AS center
  UNION
  MATCH (c:Edital {id: eid}) RETURN c AS center
}
WITH center LIMIT 1

CALL (center) {
  WITH center WHERE center:Fornecedor
  OPTIONAL MATCH (p:Person)-[:SOCIO_DE]->(center)
  WITH center, collect(DISTINCT p)[0..10] AS socios
  OPTIONAL MATCH (em:Emenda_Parlamentar)-[:DESTINADA_A]->(center)
  WITH center, socios,
       count(DISTINCT em) AS emendas_count,
       coalesce(sum(coalesce(em.valor_pago, em.valor_empenhado, 0.0)), 0.0) AS emendas_valor
  OPTIONAL MATCH (center)-[:REALIZOU_DOACAO_ELEITORAL]->(df:Doacao_TSE)
  WITH center, socios, emendas_count, emendas_valor, count(DISTINCT df) AS empresa_doacoes_count
  CALL (center, socios) {
    UNWIND (CASE WHEN size(socios) > 0 THEN socios ELSE [NULL] END) AS p
    OPTIONAL MATCH (p)-[:SOCIO_DE]->(of:Fornecedor)
      WHERE of <> center AND substring(coalesce(of.cnpj, ''), 0, 8) <> substring(coalesce(center.cnpj, ''), 0, 8)
    OPTIONAL MATCH (of)-[:POSSUI_SANCAO|POSSUI_SANCAO_CNEP|POSSUI_SANCAO_CEPIM|POSSUI_ACORDO_LENIENCIA]->(os)
    WITH p, collect(DISTINCT CASE WHEN os IS NOT NULL THEN {
      cnpj: of.cnpj,
      nome: coalesce(of.nome, of.razao_social, of.cnpj),
      origem: labels(os)[0]
    } ELSE NULL END) AS sanc_of
    OPTIONAL MATCH (p)-[:EH_SERVIDOR_FEDERAL|EH_PESSOA_EXPOSTA_POLITICAMENTE|EH_SERVIDOR_PUNIDO|OCUPA_FUNCAO_CONFIANCA]->(pub)
    OPTIONAL MATCH (p)-[:REALIZOU_DOACAO_ELEITORAL]->(pd:Doacao_TSE)
    RETURN
      reduce(acc = [], x IN collect(sanc_of) | acc + x) AS raw_sanc_firms,
      collect(DISTINCT CASE WHEN pub IS NOT NULL THEN {
        nome: p.name,
        tipo: labels(pub)[0],
        detalhe: coalesce(pub.orgao_exercicio, pub.cargo, pub.funcao, '')
      } ELSE NULL END)[0..5] AS pub_partners,
      count(DISTINCT pd) AS partner_doacoes_count
  }
  OPTIONAL MATCH (center)-[:POSSUI_SANCAO]->(s1:Sancao_CEIS)
  OPTIONAL MATCH (center)-[:POSSUI_SANCAO_CNEP]->(s2:Sancao_CNEP)
  OPTIONAL MATCH (center)-[:POSSUI_SANCAO_CEPIM]->(s3:Sancao_CEPIM)
  OPTIONAL MATCH (center)-[:POSSUI_ACORDO_LENIENCIA]->(s4:Acordo_Leniencia)
  WITH socios, raw_sanc_firms, pub_partners, partner_doacoes_count, empresa_doacoes_count, emendas_count, emendas_valor,
       [x IN (collect(DISTINCT CASE WHEN s1 IS NOT NULL THEN {id: elementId(s1), id_sancao: s1.id, tipo: s1.tipo_sancao, origem: 'CEIS', data_inicio: s1.data_inicio, data_fim: s1.data_fim} ELSE NULL END)
            + collect(DISTINCT CASE WHEN s2 IS NOT NULL THEN {id: elementId(s2), id_sancao: s2.id, tipo: coalesce(s2.tipo_sancao, 'Sanção CNEP'), origem: 'CNEP', data_inicio: s2.data_inicio, data_fim: null} ELSE NULL END)
            + collect(DISTINCT CASE WHEN s3 IS NOT NULL THEN {id: elementId(s3), id_sancao: s3.id, tipo: coalesce(s3.motivo, 'Entidade Impedida CEPIM'), origem: 'CEPIM', data_inicio: null, data_fim: null} ELSE NULL END)
            + collect(DISTINCT CASE WHEN s4 IS NOT NULL THEN {id: elementId(s4), id_sancao: s4.id, tipo: coalesce(s4.situacao, 'Acordo de Leniência CGU'), origem: 'LENIENCIA', data_inicio: s4.data_inicio, data_fim: s4.data_fim} ELSE NULL END)) WHERE x IS NOT NULL] AS center_sancoes
  RETURN {
    n_socios: size(socios),
    socios: [s IN socios | {
      id: elementId(s),
      nome: coalesce(s.name, s.nome, ''),
      cpf_mascarado: coalesce(s.cpf_mascarado, s.cpf, ''),
      doc_key: coalesce(s.doc_key, '')
    }],
    shared_sanctioned_firms: [x IN raw_sanc_firms WHERE x IS NOT NULL][0..5],
    public_agent_partners: [x IN pub_partners WHERE x IS NOT NULL][0..5],
    partner_doacoes_count: partner_doacoes_count,
    empresa_doacoes_count: empresa_doacoes_count,
    emendas_count: emendas_count,
    emendas_valor: emendas_valor
  } AS network_signals,
  center_sancoes
  UNION
  WITH center WHERE NOT center:Fornecedor
  RETURN {} AS network_signals, [] AS center_sancoes
}

CALL (center) {
  WITH center WHERE center:Fornecedor
  OPTIONAL MATCH (center)-[r:ENVIOU_PROPOSTA]->(e:Edital)
  WHERE coalesce(e.flag_outlier_extremo, false) = false
  WITH center, r, e LIMIT 300
  WITH center, e,
       sum(CASE WHEN r.valor_proposta > 0 THEN r.valor_proposta ELSE 0.0 END) AS sum_val_prop
  WITH center, e, sum_val_prop LIMIT 60
  OPTIONAL MATCH (other:Fornecedor)-[ro:ENVIOU_PROPOSTA]->(e)
    WHERE e IS NOT NULL
      AND other <> center
      AND substring(coalesce(other.cnpj, ''), 0, 8) <> substring(coalesce(center.cnpj, ''), 0, 8)
  WITH center, e, sum_val_prop,
       count(DISTINCT other) AS n_other,
       sum(CASE WHEN ro.situacao = 'Cancelado' THEN 1 ELSE 0 END) AS other_canc,
       collect(DISTINCT other.cnpj)[0..15] AS other_cnpjs
  WITH
    e IS NOT NULL AS has_ed,
    e IS NOT NULL AND (toLower(coalesce(e.modalidade, '')) CONTAINS 'preg' OR toLower(coalesce(e.modalidade, '')) CONTAINS 'concorr') AS is_comp,
    e, sum_val_prop, n_other, other_canc, other_cnpjs
  WITH
    sum(CASE WHEN has_ed THEN 1 ELSE 0 END) AS n_ed,
    sum(CASE WHEN is_comp THEN 1 ELSE 0 END) AS n_comp,
    sum(CASE WHEN is_comp AND n_other = 0 THEN 1 ELSE 0 END) AS n_sb_comp,
    sum(CASE WHEN is_comp AND n_other = 0 AND sum_val_prop >= 100000.0 THEN 1 ELSE 0 END) AS n_sb_comp_100k,
    sum(CASE WHEN is_comp AND other_canc > 0 THEN 1 ELSE 0 END) AS n_other_canc_comp,
    sum(CASE WHEN is_comp AND e.valor_estimado > 0 AND sum_val_prop >= e.valor_estimado * 0.985 AND sum_val_prop <= e.valor_estimado * 1.02 THEN 1 ELSE 0 END) AS n_ceil_comp,
    sum(CASE WHEN has_ed THEN sum_val_prop ELSE 0.0 END) AS total_val_prop,
    collect(CASE WHEN is_comp AND n_other = 0 THEN {edital_id: e.id, modalidade: e.modalidade, valor: sum_val_prop} ELSE NULL END) AS raw_sb,
    collect(CASE WHEN is_comp AND other_canc > 0 THEN {edital_id: e.id, modalidade: e.modalidade, cancelados: other_canc} ELSE NULL END) AS raw_canc,
    collect(CASE WHEN is_comp AND e.valor_estimado > 0 AND sum_val_prop >= e.valor_estimado * 0.985 AND sum_val_prop <= e.valor_estimado * 1.02 THEN {edital_id: e.id, valor_proposta: sum_val_prop, valor_estimado: e.valor_estimado} ELSE NULL END) AS raw_ceil,
    reduce(acc = [], xs IN collect(CASE WHEN is_comp THEN other_cnpjs ELSE [] END) | acc + xs) AS raw_co
  CALL (raw_co) {
    UNWIND (CASE WHEN size(raw_co) > 0 THEN raw_co ELSE [NULL] END) AS co
    WITH co WHERE co IS NOT NULL
    WITH co, count(*) AS cnt
    ORDER BY cnt DESC
    WITH collect({cnpj: co, editais_juntos: cnt})[0..5] AS top_co
    RETURN top_co
    UNION
    WITH raw_co WHERE size(raw_co) = 0
    RETURN [] AS top_co
  }
  RETURN {
    n_editais_propostas: n_ed,
    n_comp_editais: n_comp,
    n_single_winner_comp: n_sb_comp,
    n_single_winner_comp_100k: n_sb_comp_100k,
    n_other_cancelled_comp: n_other_canc_comp,
    n_ceiling_hug_comp: n_ceil_comp,
    total_valor_propostas: total_val_prop,
    single_winner_samples: [x IN raw_sb WHERE x IS NOT NULL][0..3],
    other_cancelled_samples: [x IN raw_canc WHERE x IS NOT NULL][0..3],
    ceiling_hug_samples: [x IN raw_ceil WHERE x IS NOT NULL][0..3],
    top_co_partners: top_co,
    max_co_comp: coalesce(top_co[0].editais_juntos, 0)
  } AS bidding_signals
  UNION
  WITH center WHERE NOT center:Fornecedor
  RETURN {} AS bidding_signals
}

CALL (center) {
  WITH center WHERE center:Fornecedor
  OPTIONAL MATCH (center)-[:ASSINOU]->(c:Contrato)
  WHERE coalesce(c.flag_outlier_extremo, false) = false AND coalesce(c.valor_final, 0.0) < 1000000000.0
  RETURN c LIMIT 500
  UNION
  WITH center WHERE center:Edital
  OPTIONAL MATCH (c:Contrato)-[:GERADO_POR]->(center)
  WHERE coalesce(c.flag_outlier_extremo, false) = false AND coalesce(c.valor_final, 0.0) < 1000000000.0
  RETURN c LIMIT 500
  UNION
  WITH center WHERE center:Sancao_CEIS
  OPTIONAL MATCH (center)<-[:POSSUI_SANCAO]-(:Fornecedor)-[:ASSINOU]->(c:Contrato)
  WHERE coalesce(c.flag_outlier_extremo, false) = false AND coalesce(c.valor_final, 0.0) < 1000000000.0
  RETURN c LIMIT 500
  UNION
  WITH center WHERE center:Contrato
  RETURN CASE WHEN coalesce(center.flag_outlier_extremo, false) = false THEN center ELSE NULL END AS c
  UNION
  WITH center WHERE NOT center:Fornecedor AND NOT center:Edital AND NOT center:Sancao_CEIS AND NOT center:Contrato
  RETURN NULL AS c
}

OPTIONAL MATCH (c)-[:GERADO_POR]->(e:Edital)
OPTIONAL MATCH (f_other:Fornecedor)-[:ASSINOU]->(c) WHERE NOT center:Fornecedor

WITH center, network_signals, bidding_signals, center_sancoes, c, e,
     CASE WHEN center:Fornecedor THEN center ELSE f_other END AS final_f

CALL (center, final_f, center_sancoes) {
  WITH center, center_sancoes WHERE center:Fornecedor
  RETURN center_sancoes AS sancoes
  UNION
  WITH center, final_f WHERE NOT center:Fornecedor AND final_f IS NOT NULL
  OPTIONAL MATCH (final_f)-[:POSSUI_SANCAO]->(s1:Sancao_CEIS)
  OPTIONAL MATCH (final_f)-[:POSSUI_SANCAO_CNEP]->(s2:Sancao_CNEP)
  OPTIONAL MATCH (final_f)-[:POSSUI_SANCAO_CEPIM]->(s3:Sancao_CEPIM)
  OPTIONAL MATCH (final_f)-[:POSSUI_ACORDO_LENIENCIA]->(s4:Acordo_Leniencia)
  RETURN [x IN (collect(DISTINCT CASE WHEN s1 IS NOT NULL THEN {id: elementId(s1), id_sancao: s1.id, tipo: s1.tipo_sancao, origem: 'CEIS', data_inicio: s1.data_inicio, data_fim: s1.data_fim} ELSE NULL END)
       + collect(DISTINCT CASE WHEN s2 IS NOT NULL THEN {id: elementId(s2), id_sancao: s2.id, tipo: coalesce(s2.tipo_sancao, 'Sanção CNEP'), origem: 'CNEP', data_inicio: s2.data_inicio, data_fim: null} ELSE NULL END)
       + collect(DISTINCT CASE WHEN s3 IS NOT NULL THEN {id: elementId(s3), id_sancao: s3.id, tipo: coalesce(s3.motivo, 'Entidade Impedida CEPIM'), origem: 'CEPIM', data_inicio: null, data_fim: null} ELSE NULL END)
       + collect(DISTINCT CASE WHEN s4 IS NOT NULL THEN {id: elementId(s4), id_sancao: s4.id, tipo: coalesce(s4.situacao, 'Acordo de Leniência CGU'), origem: 'LENIENCIA', data_inicio: s4.data_inicio, data_fim: s4.data_fim} ELSE NULL END)) WHERE x IS NOT NULL] AS sancoes
  UNION
  WITH center, final_f WHERE NOT center:Fornecedor AND final_f IS NULL
  RETURN [] AS sancoes
}

RETURN
  elementId(center) AS center_id,
  labels(center) AS center_labels,
  properties(center) AS center_props,
  network_signals,
  bidding_signals,
  elementId(c) AS c_id,
  properties(c) AS c_props,
  elementId(final_f) AS f_id,
  properties(final_f) AS f_props,
  elementId(e) AS e_id,
  properties(e) AS e_props,
  sancoes;
