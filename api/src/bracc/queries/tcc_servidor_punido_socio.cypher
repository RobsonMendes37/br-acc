// ==============================================================================
// TCC BR-ACC | Trilha: Quadro Societário com Ex-Servidor Punido no CEAF (servidor_punido_socio)
// Terminologia Jurídica: Lei 8.112/90 Art. 137 • Demissão e Destituição Funcional
// Fundamentação Legal Verificada: Lei nº 8.112/1990, Art. 137 (Incompatibilidade após demissão por infração grave); Lei nº 14.133/2021, Art. 9º, § 1º; Lei nº 12.846/2013, Art. 5º, IV.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l8112cons.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.831/2014-Plenário e Acórdão TCU nº 1.793/2011-Plenário: A interposição ou atuação societária de agente público expulso do serviço federal (CEAF) constitui indicador crítico de risco de fraude e conflito de interesses.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-14850
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-28922
// Descrição Operacional do Filtro: Fornecedores cujos sócios foram demitidos ou cassados do serviço público por ilícitos.
// ==============================================================================
MATCH (p:Person)-[:EH_SERVIDOR_PUNIDO]->(s:Servidor_Punido_CEAF)
WHERE replace(replace(replace(coalesce(s.cpf_mascarado, ''), '.', ''), '-', ''), '*', '') = replace(coalesce(p.cpf_mascarado, ''), '*', '')
  AND toLower(trim(p.name)) = toLower(trim(s.nome))
MATCH (p)-[:SOCIO_DE]->(f:Fornecedor)
MATCH (f)-[:ASSINOU]->(c:Contrato)
WHERE coalesce(c.flag_outlier_extremo, false) = false
WITH coalesce(f.nome, f.razao_social, f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     p.name AS nome_socio,
     s.cargo_efetivo AS cargo_anterior_servidor,
     s.tipo_punicao AS punicao_ceaf,
     s.data_publicacao AS data_expulsao,
     count(DISTINCT c) AS total_contratos,
     sum(c.valor_final) AS valor_total_contratado,
     elementId(f) AS id_no_fornecedor,
     elementId(p) AS id_no_socio,
     elementId(s) AS id_no_ceaf
WHERE ($min_value IS NULL OR valor_total_contratado >= $min_value)
  AND ($max_value IS NULL OR valor_total_contratado <= $max_value)
RETURN nome_fornecedor, cnpj_fornecedor, nome_socio, cargo_anterior_servidor, punicao_ceaf, data_expulsao, total_contratos, valor_total_contratado, id_no_fornecedor, id_no_socio, id_no_ceaf
ORDER BY valor_total_contratado DESC
SKIP $offset
LIMIT $limit
