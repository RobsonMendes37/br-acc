// ==============================================================================
// TCC BR-ACC | Trilha: Descrição Ampla ou Imprecisa do Objeto Contratual (objeto_generico)
// Terminologia Jurídica: Lei 14.133/21 Art. 18, I • Súmula TCU nº 177
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 18, inciso I (Descrição precisa do objeto em ETP e Termo de Referência); Súmula TCU nº 177.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Súmula TCU nº 177: A definição precisa e suficiente do objeto licitado constitui regra indispensável da competição, inclusive como pressuposto do postulado de igualdade entre os licitantes.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/sumula/SUMULA-LEGADA-181
// Descrição Operacional do Filtro: Contratos com descrição vaga ou lacônica impossibilitando a fiscalização do objeto.
// ==============================================================================
MATCH (c:Contrato)
WHERE c.objeto IS NOT NULL
  AND c.valor_final >= 50000.0 AND c.valor_final <= 500000000.0
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND (
    size(trim(c.objeto)) < 15
    OR toUpper(c.objeto) IN ['SERVIÇOS DIVERSOS', 'SERVICOS DIVERSOS', 'PRESTAÇÃO DE SERVIÇOS', 'PRESTACAO DE SERVICOS', 'AQUISIÇÃO DE MATERIAIS', 'AQUISICAO DE MATERIAIS', 'DIVERSOS']
  )
  AND ($ano IS NULL OR c.data_assinatura STARTS WITH toString($ano))
MATCH (f:Fornecedor)-[:ASSINOU]->(c)
WITH c.id AS id_contrato,
     c.objeto AS objeto_contrato,
     c.valor_final AS valor_contrato,
     c.data_assinatura AS data_assinatura,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     c.orgao_cnpj AS orgao_cnpj,
     coalesce(c.uf, 'BR') AS uf,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
RETURN id_contrato, objeto_contrato, valor_contrato, data_assinatura, orgao_nome, orgao_cnpj,
       uf, nome_fornecedor, cnpj_fornecedor, id_no_contrato, id_no_fornecedor
ORDER BY valor_contrato DESC
SKIP $offset
LIMIT $limit
