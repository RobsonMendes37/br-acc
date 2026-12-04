// ==============================================================================
// TCC BR-ACC | Trilha: Aditamento Celebrado Logo Após a Assinatura (aditivo_precoce)
// Terminologia Jurídica: Lei 14.133/21 Art. 124 • Planejamento e Alteração
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Arts. 18 e 124 (Planejamento da fase preparatória e requisitos para alteração contratual); Lei nº 8.666/1993, Art. 65.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.134/2017-Plenário e Acórdão TCU nº 1.874/2007-Plenário: Acréscimos contratuais devem ser devidamente justificados por fatos supervenientes, não podendo suprir projeto deficiente ou gerar sobrepreço em novos itens.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-41117
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-32608
// Descrição Operacional do Filtro: Termos aditivos financeiros celebrados logo após a assinatura do contrato original.
// ==============================================================================
MATCH (c:Contrato)<-[:ASSINOU]-(f:Fornecedor)
WHERE c.data_assinatura IS NOT NULL
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND c.qtd_aditivos >= 1
  AND c.valor_inicial IS NOT NULL AND c.valor_inicial >= 10000.0
  AND c.valor_final > c.valor_inicial * 1.10
  AND c.valor_final <= 500000000.0
  AND ($ano IS NULL OR c.data_assinatura STARTS WITH toString($ano))
  AND NOT toLower(coalesce(c.objeto, '')) CONTAINS 'credenciamento'
  AND NOT toLower(coalesce(c.objeto, '')) CONTAINS 'comodato'
WITH c.id AS id_contrato,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     c.orgao_cnpj AS orgao_cnpj,
     coalesce(c.uf, 'BR') AS uf,
     c.valor_inicial AS valor_orcado,
     c.valor_final AS valor_contrato,
     round(((c.valor_final - c.valor_inicial) / c.valor_inicial) * 100.0, 2) AS acrescimo_percentual,
     c.qtd_aditivos AS qtd_aditivos,
     c.data_assinatura AS data_assinatura,
     coalesce(c.data_vigencia_inicio, c.data_assinatura) AS data_inicio_vigencia,
     c.objeto AS objeto_contrato,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor
WHERE acrescimo_percentual >= 10.0
  AND ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
RETURN id_contrato, nome_fornecedor, cnpj_fornecedor, orgao_nome, orgao_cnpj, uf,
       valor_orcado, valor_contrato, acrescimo_percentual, qtd_aditivos,
       data_assinatura, data_inicio_vigencia, objeto_contrato, id_no_contrato, id_no_fornecedor
ORDER BY acrescimo_percentual DESC, valor_contrato DESC
SKIP $offset
LIMIT $limit
