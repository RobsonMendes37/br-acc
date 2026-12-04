// ==============================================================================
// TCC BR-ACC | Trilha: Valor Contratado Superior ao Orçamento Estimado (sobrepreco)
// Terminologia Jurídica: Lei 14.133/21 Art. 6º, LVI e Art. 23 • Sobrepreço
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 6º, incisos LVI e LVII (Definição legal de sobrepreço e superfaturamento), Art. 11, III e Art. 23 (Preço de mercado); Súmula TCU nº 259.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 440/2025-Plenário e Súmula TCU nº 259: Não existe percentual tolerável de sobrepreço global nas contratações públicas, impondo-se rigorosa fixação de critérios de aceitabilidade de preços unitários e global.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/sumula/SUMULA-EJURIS-20977
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-180238
//   - Fonte oficial: https://www.gov.br/cgu/pt-br/assuntos/auditoria-e-fiscalizacao/avaliacao-da-gestao-dos-administradores/notas-tecnicas/guia-referencial-superfaturamento
// Descrição Operacional do Filtro: Acréscimos financeiros acima de 25% entre valor contratado e estimado.
// ==============================================================================
MATCH (e:Edital)<-[:GERADO_POR]-(c:Contrato)<-[:ASSINOU]-(f:Fornecedor)
WHERE e.valor_estimado IS NOT NULL AND e.valor_estimado >= 5000.0
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND c.valor_final >= 5000.0
  AND c.valor_final > (e.valor_estimado * 1.25)
  AND c.valor_final <= 500000000.0
  AND c.valor_final <= (e.valor_estimado * 10.0)
  AND ($ano IS NULL OR c.data_assinatura STARTS WITH toString($ano))
WITH c.id AS id_contrato,
     e.id AS id_edital,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     c.orgao_cnpj AS orgao_cnpj,
     coalesce(c.uf, 'BR') AS uf,
     c.objeto AS objeto_contrato,
     c.data_assinatura AS data_assinatura,
     e.valor_estimado AS valor_orcado,
     c.valor_final AS valor_executado,
     round(((c.valor_final - e.valor_estimado) / e.valor_estimado) * 100.0, 2) AS acrescimento_percentual,
     elementId(c) AS id_no_contrato,
     elementId(e) AS id_no_edital,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_executado >= $min_value)
  AND ($max_value IS NULL OR valor_executado <= $max_value)
RETURN id_contrato, id_edital, nome_fornecedor, cnpj_fornecedor, orgao_nome, orgao_cnpj, uf,
       objeto_contrato, data_assinatura, valor_orcado, valor_executado, acrescimento_percentual,
       id_no_contrato, id_no_edital, id_no_fornecedor
ORDER BY acrescimento_percentual DESC, valor_executado DESC
SKIP $offset
LIMIT $limit
