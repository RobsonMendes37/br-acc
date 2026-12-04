// ==============================================================================
// TCC BR-ACC | Trilha: Proposta Vencedora Próxima ao Valor Máximo Estimado (proposta_limite_sem_desconto)
// Terminologia Jurídica: Lei 14.133/21 Art. 23 • Preço Máximo Estimado
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 11, III e Art. 23 (Pesquisa de preços e economicidade); Indicador OCP Red Flags.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.704/2021-Plenário e Acórdão TCU nº 1.464/2024-Plenário: Propostas sistematicamente coladas ao orçamento estimado sem redução em lances indicam possível quebra de sigilo ou ausência de disputa efetiva.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-124101
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-171421
//   - Fonte oficial: https://www.open-contracting.org/resources/red-flags-for-integrity-giving-the-green-light-to-open-data-solutions/
// Descrição Operacional do Filtro: Propostas vencedoras com valor idêntico ou com desconto desprezível em relação ao edital.
// ==============================================================================
MATCH (e:Edital)<-[:GERADO_POR]-(c:Contrato)<-[:ASSINOU]-(f:Fornecedor)
WHERE ($ano IS NULL OR substring(c.data_assinatura, 0, 4) = toString($ano))
  AND e.valor_estimado IS NOT NULL AND e.valor_estimado > 0
  AND c.valor_final IS NOT NULL AND c.valor_final > 0
  AND c.valor_final < 1000000000.0
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND f.cnpj IS NOT NULL AND NOT f.cnpj STARTS WITH 'MIDES_NI'
  AND NOT substring(coalesce(f.cnpj, ''), 0, 8) IN ['00000000', '00360305', '33683111', '42498600', '62577929', '34028316']
  AND (f.nome IS NULL OR NOT toLower(f.nome) CONTAINS 'não informado')
  AND c.valor_final <> e.valor_estimado
  AND (c.valor_final / e.valor_estimado) >= 0.990
  AND (c.valor_final / e.valor_estimado) <= 0.9999
  AND c.valor_final >= 50000.0
  AND (e.modalidade CONTAINS 'Pregão' OR e.modalidade CONTAINS 'Concorrência' OR e.modalidade CONTAINS 'PREGÃO' OR e.modalidade CONTAINS 'CONCORRÊNCIA')
  AND NOT (toLower(coalesce(c.objeto, e.objeto, '')) CONTAINS 'alimenta' OR toLower(coalesce(c.objeto, e.objeto, '')) CONTAINS 'refei')
WITH c.id AS id_contrato,
     e.id AS id_edital,
     e.modalidade AS modalidade,
     e.valor_estimado AS valor_estimado,
     c.valor_final AS valor_contrato,
     round(((c.valor_final / e.valor_estimado) * 100), 2) AS percentual_do_estimado,
     c.data_assinatura AS data_assinatura,
     coalesce(c.orgao_nome, e.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     coalesce(c.orgao_cnpj, e.orgao_cnpj, '00000000000000') AS orgao_cnpj,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     elementId(c) AS id_no_contrato,
     elementId(e) AS id_no_edital,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
RETURN id_contrato, id_edital, modalidade, valor_estimado, valor_contrato, percentual_do_estimado, 
       data_assinatura, orgao_nome, orgao_cnpj, nome_fornecedor, cnpj_fornecedor, 
       id_no_contrato, id_no_edital, id_no_fornecedor
ORDER BY valor_contrato DESC
SKIP $offset
LIMIT $limit
