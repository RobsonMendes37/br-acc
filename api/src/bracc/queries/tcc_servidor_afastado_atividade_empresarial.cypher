// ==============================================================================
// TCC BR-ACC | Trilha: Servidor Federal em Afastamento na Administração de Empresa (servidor_afastado_atividade_empresarial)
// Terminologia Jurídica: Lei 8.112/90 Art. 117, X • Portaria SGP/MPDG nº 6/2018
// Fundamentação Legal Verificada: Lei nº 8.112/1990, Art. 117, X e Arts. 81 e 91; Portaria Normativa SGP/MPDG nº 6/2018.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l8112cons.htm
//   - Fonte oficial: https://repositorio.cgu.gov.br/handle/1/46672
// Jurisprudência / Referência Técnica Verificada: Portaria Normativa SGP/MPDG nº 6/2018 e Acórdão TCU nº 2.099/2022-Plenário: A licença por interesse particular não suspende a vedação legal ao exercício de gerência ou administração de sociedade privada pelo servidor federal.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-140482
// Descrição Operacional do Filtro: Servidores federais formalmente afastados do cargo que constam no quadro societário de fornecedores do Estado.
// ==============================================================================
MATCH (s:Servidor_Federal)-[:REGISTROU_AFASTAMENTO]->(a:Afastamento_SIAPE)
MATCH (s)<-[:EH_SERVIDOR_FEDERAL]-(p:Person)-[:SOCIO_DE]->(f:Fornecedor)-[:ASSINOU]->(c:Contrato)
WHERE coalesce(c.flag_outlier_extremo, false) = false
  AND NOT substring(coalesce(f.cnpj, ''), 0, 8) IN ['42422253', '33683111', '00000000', '00360305', '33657248', '34028316', '33000167', '15126437']
WITH s.nome AS nome_servidor,
     s.cargo AS cargo_servidor,
     s.orgao_exercicio AS orgao_servidor,
     coalesce(f.nome, f.razao_social, f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     c.id AS id_contrato,
     c.data_assinatura AS data_assinatura,
     c.valor_final AS valor_contratado,
     c.orgao_nome AS orgao_contratante,
     c.objeto AS objeto_contrato,
     elementId(s) AS id_no_servidor,
     elementId(f) AS id_no_fornecedor,
     elementId(c) AS id_no_contrato
WHERE ($min_value IS NULL OR valor_contratado >= $min_value)
  AND ($max_value IS NULL OR valor_contratado <= $max_value)
  AND ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
RETURN nome_servidor, cargo_servidor, orgao_servidor, nome_fornecedor, cnpj_fornecedor, 
       id_contrato, data_assinatura, valor_contratado, orgao_contratante, objeto_contrato, 
       id_no_servidor, id_no_fornecedor, id_no_contrato
ORDER BY valor_contratado DESC
SKIP $offset
LIMIT $limit
