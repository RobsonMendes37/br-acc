// ==============================================================================
// TCC BR-ACC | Trilha: Contratação de Entidade Inscrita no CNEP (sancao_cnep)
// Terminologia Jurídica: Lei 12.846/13 Art. 22 • Cadastro Nacional de Empresas Punidas
// Fundamentação Legal Verificada: Lei nº 12.846/2013, Art. 22 (Cadastro Nacional de Empresas Punidas — CNEP); Lei nº 14.133/2021, Arts. 156, IV e 160.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/lei/l12846.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.793/2011-Plenário e Acórdão TCU nº 1.986/2013-Plenário: Cabe à Administração verificar os registros sancionatórios oficiais antes da contratação e apurar tentativas de burla societária à penalidade.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-28922
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-11616
// Descrição Operacional do Filtro: Fornecedores com punição ativa no Cadastro Nacional de Empresas Punidas (Lei 12.846/13).
// ==============================================================================
MATCH (e:Edital)<-[:GERADO_POR]-(c:Contrato)<-[:ASSINOU]-(f:Fornecedor)-[:POSSUI_SANCAO_CNEP]->(s:Sancao_CNEP)
WHERE coalesce(c.flag_outlier_extremo, false) = false
WITH c.id AS id_contrato,
     e.id AS id_edital,
     coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     s.tipo_sancao AS punicao,
     s.data_inicio AS data_inicio_punicao,
     s.data_fim AS data_fim_punicao,
     s.motivo AS motivo_sancao,
     s.lei AS lei_enquadramento,
     c.data_assinatura AS data_assinatura,
     c.valor_final AS valor_contrato,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor,
     elementId(s) AS id_no_sancao,
     elementId(e) AS id_no_edital
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
  AND ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
RETURN id_contrato, id_edital, nome_fornecedor, cnpj_fornecedor, orgao_nome, punicao, data_inicio_punicao, data_fim_punicao, motivo_sancao, lei_enquadramento, data_assinatura, valor_contrato, id_no_contrato, id_no_fornecedor, id_no_sancao, id_no_edital
ORDER BY valor_contrato DESC
SKIP $offset
LIMIT $limit
