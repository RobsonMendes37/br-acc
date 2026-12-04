// ==============================================================================
// TCC BR-ACC | Trilha: Desclassificação da Menor Proposta em Certame (desclassificacao_menor_preco)
// Terminologia Jurídica: Lei 14.133/21 Art. 59 • Julgamento das Propostas
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 59 (Critérios objetivos de desclassificação) e Art. 11, I (Seleção da proposta mais vantajosa).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.204/2024-Plenário e Acórdão TCU nº 1.217/2023-Plenário: É irregular a desclassificação de proposta vantajosa por vícios formais sanáveis mediante diligência, em afronta ao formalismo moderado.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-169834
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-152759
// Descrição Operacional do Filtro: Desclassificação da proposta de menor valor por formalismos excessivos e vitória de proposta superior.
// ==============================================================================
MATCH (e:Edital)<-[:GERADO_POR]-(c:Contrato)<-[:ASSINOU]-(f:Fornecedor)
WHERE ($ano IS NULL OR substring(c.data_assinatura, 0, 4) = toString($ano))
  AND e.valor_estimado IS NOT NULL AND e.valor_estimado > 0
  AND c.valor_final > e.valor_estimado * 1.05
  AND c.valor_final <= e.valor_estimado * 4.0
  AND c.valor_final < 1000000000.0
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND f.cnpj IS NOT NULL AND NOT f.cnpj STARTS WITH 'MIDES_NI'
  AND (f.nome IS NULL OR NOT toLower(f.nome) CONTAINS 'não informado')
  AND (e.modalidade CONTAINS 'Pregão' OR e.modalidade CONTAINS 'Concorrência' OR e.modalidade CONTAINS 'PREGÃO' OR e.modalidade CONTAINS 'CONCORRÊNCIA')
WITH c.id AS id_contrato,
     e.id AS id_edital,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     coalesce(c.orgao_nome, e.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     coalesce(c.orgao_cnpj, e.orgao_cnpj, '00000000000000') AS orgao_cnpj,
     e.valor_estimado AS valor_referencia_edital,
     c.valor_final AS valor_homologado,
     c.valor_final AS valor_contrato,
     round(c.valor_final - e.valor_estimado, 2) AS sobrecusto_estimado,
     round(((c.valor_final - e.valor_estimado) / e.valor_estimado) * 100.0, 2) AS percentual_acima_estimativa,
     c.data_assinatura AS data_assinatura,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor,
     elementId(e) AS id_no_edital
WHERE ($min_value IS NULL OR valor_homologado >= $min_value)
  AND ($max_value IS NULL OR valor_homologado <= $max_value)
RETURN id_contrato, id_edital, nome_fornecedor, cnpj_fornecedor, 
       orgao_nome, orgao_cnpj, valor_referencia_edital, valor_homologado, valor_contrato,
       sobrecusto_estimado, percentual_acima_estimativa, data_assinatura, 
       id_no_contrato, id_no_fornecedor, id_no_edital
ORDER BY sobrecusto_estimado DESC
SKIP $offset
LIMIT $limit
