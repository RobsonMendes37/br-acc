// ==============================================================================
// TCC BR-ACC | Trilha: Vínculo de Lotação Funcional Direta com Órgão Contratante (conflito_lotacao_estrita_siape)
// Terminologia Jurídica: Lei 14.133/21 Art. 9º, § 1º • Conflito Direto
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 9º, § 1º (Vedação a vínculo funcional no órgão contratante); Lei nº 8.112/1990, Art. 117, X; CF/88, Art. 37.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.511/2022-Plenário e Acórdão TCU nº 1.409/2020-Plenário: A contratação direta ou licitada de sociedade integrada por agente público em exercício no próprio órgão contratante viola a moralidade e a impessoalidade administrativas.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-135613
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-92814
// Descrição Operacional do Filtro: Servidores federais sócios de empresas que contratam diretamente com seu próprio órgão de exercício.
// ==============================================================================
MATCH (s:Servidor_Federal)<-[:EH_SERVIDOR_FEDERAL]-(p:Person)-[:SOCIO_DE]->(f:Fornecedor)-[:ASSINOU]->(c:Contrato)
WHERE s.orgao_exercicio IS NOT NULL AND c.orgao_nome IS NOT NULL
  AND size(s.orgao_exercicio) >= 8 AND size(c.orgao_nome) >= 8
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND NOT substring(coalesce(f.cnpj, ''), 0, 8) IN ['42422253', '33683111', '00000000', '00360305', '33657248', '34028316', '33000167', '15126437']
  AND NOT toLower(s.orgao_exercicio) IN ['secretaria', 'ministerio', 'departamento', 'comando', 'governo']
  AND (toLower(c.orgao_nome) CONTAINS toLower(s.orgao_exercicio) OR toLower(s.orgao_exercicio) CONTAINS toLower(c.orgao_nome))
WITH coalesce(f.nome, f.razao_social, f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     p.name AS nome_servidor,
     s.cargo AS cargo_servidor,
     s.orgao_exercicio AS orgao_exercicio,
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
RETURN nome_fornecedor, cnpj_fornecedor, nome_servidor, cargo_servidor, orgao_exercicio, 
       orgao_contratante, id_contrato, data_assinatura, valor_contratado, id_no_fornecedor, id_no_servidor, id_no_contrato
ORDER BY valor_contratado DESC
SKIP $offset
LIMIT $limit
