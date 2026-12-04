// ==============================================================================
// TCC BR-ACC | Trilha: Prazo Reduzido de Publicidade do Edital (relampago)
// Terminologia Jurídica: Lei 14.133/21 Art. 55 • Prazos Mínimos
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 55 (Prazos mínimos para apresentação de propostas e lances); Lei nº 8.666/1993, Art. 21, § 2º.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l8666cons.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.032/2021-Plenário: A inobservância ou redução dos prazos legais de publicidade do edital compromete a formulação de propostas e ofende os princípios da publicidade, da isonomia e da seleção da proposta mais vantajosa.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-119633
// Descrição Operacional do Filtro: Licitações com prazo de publicidade inferior a 3 dias úteis para propostas.
// ==============================================================================
MATCH (e:Edital)<-[:GERADO_POR]-(c:Contrato)<-[:ASSINOU]-(f:Fornecedor)
WHERE ($ano IS NULL OR substring(c.data_assinatura, 0, 4) = toString($ano))
  AND c.data_assinatura IS NOT NULL AND e.data_publicacao IS NOT NULL
  AND substring(c.data_assinatura, 0, 10) >= substring(e.data_publicacao, 0, 10)
  AND (e.modalidade CONTAINS 'Pregão' OR e.modalidade CONTAINS 'Concorrência' OR e.modalidade CONTAINS 'PREGÃO' OR e.modalidade CONTAINS 'CONCORRÊNCIA')
  AND c.valor_final < 1000000000.0 AND coalesce(c.flag_outlier_extremo, false) = false
  AND NOT (toLower(coalesce(c.objeto, e.objeto, '')) CONTAINS 'ades' OR toLower(coalesce(c.objeto, e.objeto, '')) CONTAINS 'carona')
WITH e, c, f, 
     duration.inDays(date(substring(e.data_publicacao, 0, 10)), date(substring(c.data_assinatura, 0, 10))).days AS dias_decorridos
WHERE dias_decorridos <= 3
WITH c.id AS id_contrato,
     c.data_assinatura AS data_assinatura,
     e.id AS id_edital,
     e.data_publicacao AS data_publicacao,
     e.modalidade AS modalidade,
     dias_decorridos AS dias_entre_edital_e_contrato,
     c.valor_final AS valor_contrato,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     coalesce(c.orgao_nome, e.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     coalesce(c.orgao_cnpj, e.orgao_cnpj, '00000000000000') AS orgao_cnpj,
     elementId(c) AS id_no_contrato,
     elementId(e) AS id_no_edital,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
RETURN id_contrato, data_assinatura, id_edital, data_publicacao, modalidade, 
       dias_entre_edital_e_contrato, valor_contrato, 
       nome_fornecedor, cnpj_fornecedor, orgao_nome, orgao_cnpj, 
       id_no_contrato, id_no_edital, id_no_fornecedor
ORDER BY dias_entre_edital_e_contrato ASC, valor_contrato DESC
SKIP $offset
LIMIT $limit
