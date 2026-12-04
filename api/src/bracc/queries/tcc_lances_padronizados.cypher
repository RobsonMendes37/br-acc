// ==============================================================================
// TCC BR-ACC | Trilha: Sincronia Temporal e Algorítmica em Lances (lances_padronizados)
// Terminologia Jurídica: Art. 337-F Código Penal • Lei 12.529/11 Art. 36
// Fundamentação Legal Verificada: Código Penal, Art. 337-F (Fraude ao caráter competitivo); Lei nº 12.529/2011, Art. 36, I; Diretrizes OCDE sobre Bid Rigging.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/decreto-lei/del2848compilado.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12529.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 80/2020-Plenário e Guia CADE de Combate a Cartéis: Padrões sincronizados ou idênticos de propostas e lances entre concorrentes constituem indício convergente de atuação coordenada ou acesso comum a infraestruturas.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
//   - Fonte oficial: https://www.gov.br/cade/pt-br/centrais-de-conteudo/publicacoes-institucionais/guias-do-cade/guia-de-combate-a-carteis-em-licitacoes.pdf
//   - Fonte oficial: https://www.oecd.org/en/topics/sub-issues/fighting-bid-rigging-in-public-procurement.html
// Descrição Operacional do Filtro: Intervalos matematicamente padronizados ou propostas de cobertura entre participantes.
// ==============================================================================
MATCH (c1:Contrato)-[:GERADO_POR]->(e:Edital)<-[:GERADO_POR]-(c2:Contrato)
WHERE ($ano IS NULL OR substring(c1.data_assinatura, 0, 4) = toString($ano))
  AND ($ano IS NULL OR substring(c2.data_assinatura, 0, 4) = toString($ano))
  AND c1.valor_final > 0 AND c2.valor_final > 0
  AND c1.valor_final < 1000000000.0 AND c2.valor_final < 1000000000.0
  AND coalesce(c1.flag_outlier_extremo, false) = false
  AND coalesce(c2.flag_outlier_extremo, false) = false
  AND abs(c1.valor_final - c2.valor_final) <= 50.0
  AND NOT toLower(coalesce(e.modalidade, '')) CONTAINS 'credenciamento'
  AND NOT toLower(coalesce(e.objeto, '')) CONTAINS 'credenciamento'
  AND (e.valor_estimado IS NULL OR e.valor_estimado < 10000000000.0)
MATCH (f1:Fornecedor)-[:ASSINOU]->(c1)
MATCH (f2:Fornecedor)-[:ASSINOU]->(c2)
WHERE elementId(f1) < elementId(f2)
  AND substring(coalesce(f1.cnpj, ''), 0, 8) <> substring(coalesce(f2.cnpj, ''), 0, 8)
WITH e.id AS id_edital,
     e.objeto AS objeto_edital,
     coalesce(f1.nome, f1.razao_social, 'Fornecedor ' + f1.cnpj) AS fornecedor_a,
     f1.cnpj AS cnpj_a,
     c1.valor_final AS valor_a,
     coalesce(f2.nome, f2.razao_social, 'Fornecedor ' + f2.cnpj) AS fornecedor_b,
     f2.cnpj AS cnpj_b,
     c2.valor_final AS valor_b,
     coalesce(f1.nome, f1.razao_social, 'Fornecedor ' + f1.cnpj) AS nome_fornecedor,
     f1.cnpj AS cnpj_fornecedor,
     coalesce(c1.orgao_nome, e.orgao_nome, 'Órgão ' + coalesce(c1.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     coalesce(c1.orgao_cnpj, '00000000000000') AS orgao_cnpj,
     c1.valor_final AS valor_contrato,
     abs(c1.valor_final - c2.valor_final) AS diferenca_lances,
     c1.data_assinatura AS data_assinatura,
     elementId(e) AS id_no_edital,
     elementId(f1) AS id_no_f1,
     elementId(f2) AS id_no_f2,
     elementId(f1) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_a >= $min_value)
  AND ($max_value IS NULL OR valor_a <= $max_value)
RETURN id_edital, objeto_edital, fornecedor_a, cnpj_a, valor_a, 
       fornecedor_b, cnpj_b, valor_b, nome_fornecedor, cnpj_fornecedor,
       orgao_nome, orgao_cnpj, valor_contrato,
       diferenca_lances, data_assinatura, id_no_edital, id_no_f1, id_no_f2, id_no_fornecedor
ORDER BY valor_a DESC
SKIP $offset
LIMIT $limit
