// ==============================================================================
// TCC BR-ACC | Trilha: Fornecedor com Sócio em Função de Confiança Federal (servidor_funcao_confianca_fornecedor)
// Terminologia Jurídica: Lei 14.133/21 Art. 9º, § 1º • Função Estratégica
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 9º, § 1º; Lei nº 12.813/2013, Art. 5º; Decreto nº 10.829/2021 (CCE/FCE).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/lei/l12813.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/decreto/d10829.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.409/2020-Plenário e Acórdão TCU nº 1.511/2022-Plenário: O exercício de função de confiança federal aliado a vínculo societário com fornecedor público configura situação de potencial conflito de interesses.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-92814
// Descrição Operacional do Filtro: Empresas contratadas cujos sócios ocupam cargos comissionados estratégicos (DAS/FCE) no serviço público federal.
// ==============================================================================
MATCH (s:Servidor_Federal)-[:OCUPA_FUNCAO_CONFIANCA]->(fc:Funcao_Confianca)
MATCH (s)<-[:EH_SERVIDOR_FEDERAL]-(p:Person)-[:SOCIO_DE]->(f:Fornecedor)-[:ASSINOU]->(c:Contrato)
WHERE coalesce(c.flag_outlier_extremo, false) = false
  AND NOT substring(coalesce(f.cnpj, ''), 0, 8) IN ['42422253', '33683111', '00000000', '00360305', '33657248', '34028316', '33000167', '15126437']
WITH coalesce(f.nome, f.razao_social, f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     p.name AS nome_servidor,
     s.cargo AS cargo_servidor,
     fc.sigla AS sigla_funcao,
     c.orgao_nome AS orgao_contratante,
     c.id AS id_contrato,
     c.data_assinatura AS data_assinatura,
     c.valor_final AS valor_contratado,
     elementId(f) AS id_no_fornecedor,
     elementId(p) AS id_no_servidor,
     elementId(c) AS id_no_contrato
WHERE ($min_value IS NULL OR valor_contratado >= $min_value)
  AND ($max_value IS NULL OR valor_contratado <= $max_value)
  AND ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
RETURN nome_fornecedor, cnpj_fornecedor, nome_servidor, cargo_servidor, sigla_funcao, 
       orgao_contratante, id_contrato, data_assinatura, valor_contratado, id_no_fornecedor, id_no_servidor, id_no_contrato
ORDER BY valor_contratado DESC
SKIP $offset
LIMIT $limit
