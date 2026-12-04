// ==============================================================================
// TCC BR-ACC | Trilha: Incompatibilidade entre Remuneração Funcional e Capital Social (servidor_laranja_baixa_renda)
// Terminologia Jurídica: Art. 299 Código Penal • Lei 9.613/98 Art. 1º
// Fundamentação Legal Verificada: Código Penal, Art. 299 (Falsidade ideológica); Lei nº 9.613/1998, Art. 1º; Lei nº 12.846/2013, Art. 5º, IV, 'e' (Interposição de pessoa jurídica).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/decreto-lei/del2848compilado.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l9613.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.831/2014-Plenário e Acórdão TCU nº 80/2020-Plenário: A incompatibilidade severa entre a capacidade econômica do sócio aparente e o capital ou volume contratado é indício convergente de interposição de pessoa.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-14850
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
// Descrição Operacional do Filtro: Servidores federais de cargos de baixa remuneração figurando como sócios de fornecedores com contratos milionários.
// ==============================================================================
MATCH (s:Servidor_Federal)<-[:EH_SERVIDOR_FEDERAL]-(p:Person)-[:SOCIO_DE]->(f:Fornecedor)-[:ASSINOU]->(c:Contrato)
WHERE s.remuneracao_liquida > 0 AND s.remuneracao_liquida <= 5000
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND NOT substring(coalesce(f.cnpj, ''), 0, 8) IN ['42422253', '33683111', '00000000', '00360305', '33657248', '34028316', '33000167', '15126437']
WITH coalesce(f.nome, f.razao_social, f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     p.name AS nome_servidor,
     s.cargo AS cargo_servidor,
     coalesce(s.orgao_exercicio, s.orgao_lotacao) AS orgao_servidor,
     s.remuneracao_liquida AS remuneracao_liquida_mensal,
     count(DISTINCT c) AS total_contratos,
     sum(c.valor_final) AS valor_total_contratado,
     elementId(f) AS id_no_fornecedor,
     elementId(p) AS id_no_servidor
WITH nome_fornecedor, cnpj_fornecedor, nome_servidor, cargo_servidor, orgao_servidor,
     remuneracao_liquida_mensal, total_contratos, valor_total_contratado,
     round(valor_total_contratado / (remuneracao_liquida_mensal * 12), 2) AS razao_patrimonial,
     id_no_fornecedor, id_no_servidor
WHERE (valor_total_contratado >= 1000000.0 OR razao_patrimonial >= 50.0)
  AND ($min_value IS NULL OR valor_total_contratado >= $min_value)
  AND ($max_value IS NULL OR valor_total_contratado <= $max_value)
RETURN nome_fornecedor, cnpj_fornecedor, nome_servidor, cargo_servidor, orgao_servidor,
       remuneracao_liquida_mensal, total_contratos, valor_total_contratado, razao_patrimonial,
       id_no_fornecedor, id_no_servidor
ORDER BY valor_total_contratado DESC, razao_patrimonial DESC
SKIP $offset
LIMIT $limit
