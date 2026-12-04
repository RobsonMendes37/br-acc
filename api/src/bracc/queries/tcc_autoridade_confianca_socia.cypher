// ==============================================================================
// TCC BR-ACC | Trilha: Ocupante de Cargo de Confiança no Quadro Societário (autoridade_confianca_socia)
// Terminologia Jurídica: Lei 14.133/21 Art. 9º, § 1º • Lei 12.813/13 Art. 5º
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 9º, § 1º; Lei nº 12.813/2013, Art. 5º (Conflito de interesses); Decreto nº 10.829/2021 (Cargos CCE/FCE).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/lei/l12813.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/decreto/d10829.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.409/2020-Plenário e Acórdão TCU nº 1.511/2022-Plenário: A presença de ocupante de cargo comissionado ou função de confiança em quadro societário de contratada configura grave risco de conflito de interesses e direcionamento.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-92814
// Descrição Operacional do Filtro: Ocupantes de cargos de direção superior (CD/CCE/DAS) que figuram no quadro societário de fornecedoras governamentais.
// ==============================================================================
MATCH (fc:Funcao_Confianca)<-[:OCUPA_FUNCAO_CONFIANCA]-(s:Servidor_Federal)<-[:EH_SERVIDOR_FEDERAL]-(p:Person)-[:SOCIO_DE]->(f:Fornecedor)
WHERE NOT substring(coalesce(f.cnpj, ''), 0, 8) IN ['42422253', '33683111', '00000000', '00360305', '33657248', '34028316', '33000167', '15126437']
OPTIONAL MATCH (f)-[:ASSINOU]->(c:Contrato)
WHERE coalesce(c.flag_outlier_extremo, false) = false
WITH coalesce(f.nome, f.razao_social, f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     p.name AS nome_autoridade,
     fc.sigla AS sigla_funcao,
     fc.descricao AS descricao_funcao,
     coalesce(s.orgao_exercicio, s.orgao_lotacao) AS orgao_autoridade,
     count(DISTINCT c) AS total_contratos,
     coalesce(sum(c.valor_final), 0.0) AS valor_total_contratado,
     elementId(f) AS id_no_fornecedor,
     elementId(p) AS id_no_autoridade,
     elementId(fc) AS id_no_funcao
WHERE ($min_value IS NULL OR valor_total_contratado >= $min_value)
  AND ($max_value IS NULL OR valor_total_contratado <= $max_value)
RETURN nome_fornecedor, cnpj_fornecedor, nome_autoridade, sigla_funcao, descricao_funcao, orgao_autoridade, total_contratos, valor_total_contratado, id_no_fornecedor, id_no_autoridade, id_no_funcao
ORDER BY valor_total_contratado DESC, total_contratos DESC
SKIP $offset
LIMIT $limit
