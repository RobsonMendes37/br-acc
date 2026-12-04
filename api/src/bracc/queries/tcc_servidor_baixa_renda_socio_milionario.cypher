// ==============================================================================
// TCC BR-ACC | Trilha: Desproporção entre Renda de Sócio Servidor e Contratos (servidor_baixa_renda_socio_milionario)
// Terminologia Jurídica: Lei 8.429/92 Art. 9º, VII • Enriquecimento Ilícito
// Fundamentação Legal Verificada: Lei nº 8.429/1992, Art. 9º, VII (Evolução patrimonial desproporcional); Lei nº 9.613/1998, Art. 1º; Código Penal, Art. 299.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l8429.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l9613.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.831/2014-Plenário e Acórdão TCU nº 80/2020-Plenário: A utilização de sócio aparente de modesta remuneração em sociedade contratada por montantes milionários justifica apuração de interposição fraudulenta e ocultação de beneficiário real.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-14850
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
// Descrição Operacional do Filtro: Servidores públicos federais na faixa de remuneração estrita até R$ 4.000 sócios de empresas com faturamento público milionário.
// ==============================================================================
MATCH (p:Person)-[:EH_SERVIDOR_FEDERAL]->(s:Servidor_Federal)
WHERE s.remuneracao_liquida IS NOT NULL 
  AND s.remuneracao_liquida > 0 
  AND s.remuneracao_liquida <= 4000.0
MATCH (p)-[:SOCIO_DE]->(f:Fornecedor)-[:ASSINOU]->(c:Contrato)
WHERE coalesce(c.flag_outlier_extremo, false) = false
WITH s, p, f, 
     s.remuneracao_liquida AS salario_liquido,
     count(DISTINCT c) AS total_contratos,
     sum(c.valor_final) AS volume_total_contratado
WHERE volume_total_contratado >= 1000000.0
WITH p.name AS nome_servidor,
     s.cargo AS cargo_servidor,
     s.orgao_exercicio AS orgao_servidor,
     salario_liquido,
     f.nome AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     total_contratos,
     volume_total_contratado,
     round(volume_total_contratado / salario_liquido, 0) AS razao_desproporcao_renda,
     elementId(s) AS id_no_servidor,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR volume_total_contratado >= $min_value)
  AND ($max_value IS NULL OR volume_total_contratado <= $max_value)
RETURN nome_servidor, cargo_servidor, orgao_servidor, salario_liquido, nome_fornecedor, 
       cnpj_fornecedor, total_contratos, volume_total_contratado, razao_desproporcao_renda, 
       id_no_servidor, id_no_fornecedor
ORDER BY razao_desproporcao_renda DESC, volume_total_contratado DESC
SKIP $offset
LIMIT $limit
