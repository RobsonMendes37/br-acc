// ==============================================================================
// TCC BR-ACC | Trilha: Servidor Público Sócio de Contratada pelo Próprio Órgão (servidor_contratado_proprio_orgao)
// Terminologia Jurídica: Lei 14.133/21 Art. 9º, § 1º • Impedimento Direto
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 9º, § 1º (Proibição de participação de agente público do órgão ou entidade contratante); Lei nº 8.112/1990, Art. 117, X.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l8112cons.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.511/2022-Plenário e Acórdão TCU nº 2.099/2022-Plenário: A contratação de empresa integrada por agente público vinculado ao próprio órgão contratante infringe os princípios constitucionais da moralidade e da impessoalidade.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-135613
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-140482
// Descrição Operacional do Filtro: Servidor federal sócio de empresa contratada diretamente pelo seu próprio órgão ou entidade de lotação/exercício.
// ==============================================================================
MATCH (s:Servidor_Federal)<-[:EH_SERVIDOR_FEDERAL]-(p:Person)-[:SOCIO_DE]->(f:Fornecedor)-[:ASSINOU]->(c:Contrato)
MATCH (s)-[:LOTADO_EM|EM_EXERCICIO_EM]->(o:OrgaoPublico)
WHERE coalesce(c.flag_outlier_extremo, false) = false
  AND NOT substring(coalesce(f.cnpj, ''), 0, 8) IN ['42422253', '33683111', '00000000', '00360305', '33657248', '34028316', '33000167', '15126437']
  AND ((c.orgao_cnpj IS NOT NULL AND o.cnpj IS NOT NULL AND c.orgao_cnpj = o.cnpj)
       OR (size(o.nome) >= 8 AND size(c.orgao_nome) >= 8 
           AND NOT toLower(o.nome) IN ['secretaria', 'ministerio', 'departamento', 'governo']
           AND (toLower(c.orgao_nome) CONTAINS toLower(o.nome) OR toLower(o.nome) CONTAINS toLower(c.orgao_nome))))
WITH coalesce(f.nome, f.razao_social, f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     p.name AS nome_servidor,
     s.cargo AS cargo_servidor,
     o.nome AS orgao_lotacao,
     c.orgao_nome AS orgao_contratante,
     count(DISTINCT c) AS total_contratos,
     coalesce(sum(c.valor_final), 0.0) AS valor_total_contratado,
     elementId(f) AS id_no_fornecedor,
     elementId(p) AS id_no_servidor,
     elementId(o) AS id_no_orgao
WHERE ($min_value IS NULL OR valor_total_contratado >= $min_value)
  AND ($max_value IS NULL OR valor_total_contratado <= $max_value)
RETURN nome_fornecedor, cnpj_fornecedor, nome_servidor, cargo_servidor, orgao_lotacao, orgao_contratante, total_contratos, valor_total_contratado, id_no_fornecedor, id_no_servidor, id_no_orgao
ORDER BY valor_total_contratado DESC, total_contratos DESC
SKIP $offset
LIMIT $limit
