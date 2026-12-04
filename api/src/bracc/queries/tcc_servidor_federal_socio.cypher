// ==============================================================================
// TCC BR-ACC | Trilha: Servidor Público Federal no Quadro Societário (servidor_federal_socio)
// Terminologia Jurídica: Lei 8.112/90 Art. 117, X • Vedação de Gerência Privada
// Fundamentação Legal Verificada: Lei nº 8.112/1990, Art. 117, X (Proibição de gerência ou administração de sociedade privada); Portaria Normativa SGP/MPDG nº 6/2018; Lei nº 14.133/2021, Art. 9º, § 1º.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l8112cons.htm
//   - Fonte oficial: https://repositorio.cgu.gov.br/handle/1/46672
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.099/2022-Plenário e Acórdão TCU nº 1.511/2022-Plenário: Enquanto o servidor federal não pode exercer gerência ou administração privada, a participação de agente público do próprio órgão contratante afronta a moralidade e a impessoalidade.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-140482
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-135613
// Descrição Operacional do Filtro: Servidor público federal com vínculo ativo que figura no quadro societário de fornecedora contratada.
// ==============================================================================
MATCH (p:Person)-[:EH_SERVIDOR_FEDERAL]->(s:Servidor_Federal)
WHERE s.situacao_vinculo IN ['ATIVO PERMANENTE', 'CELETISTA/EMPREGADO', 'CEDIDO/REQUISITADO', 'ATIVO EM OUTRO ORGAO', 'EXERC DESCENT CARREI']
MATCH (p)-[r:SOCIO_DE]->(f:Fornecedor)
WHERE NOT substring(coalesce(f.cnpj, ''), 0, 8) IN ['42422253', '33683111', '00000000', '00360305', '33657248', '34028316', '33000167', '15126437']
OPTIONAL MATCH (f)-[:ASSINOU]->(c:Contrato)
WHERE coalesce(c.flag_outlier_extremo, false) = false
WITH coalesce(f.nome, f.razao_social, f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     p.name AS nome_socio,
     r.qualificacao AS cargo_socio,
     s.cargo AS cargo_servidor,
     s.orgao_exercicio AS orgao_servidor,
     s.situacao_vinculo AS vinculo_servidor,
     s.uf_exercicio AS uf_servidor,
     count(DISTINCT c) AS total_contratos,
     coalesce(sum(c.valor_final), 0.0) AS valor_total_contratado,
     elementId(f) AS id_no_fornecedor,
     elementId(p) AS id_no_socio,
     elementId(s) AS id_no_servidor
WHERE ($min_value IS NULL OR valor_total_contratado >= $min_value)
  AND ($max_value IS NULL OR valor_total_contratado <= $max_value)
RETURN nome_fornecedor, cnpj_fornecedor, nome_socio, cargo_socio, cargo_servidor, orgao_servidor, vinculo_servidor, uf_servidor, total_contratos, valor_total_contratado, id_no_fornecedor, id_no_socio, id_no_servidor
ORDER BY valor_total_contratado DESC, total_contratos DESC
SKIP $offset
LIMIT $limit

