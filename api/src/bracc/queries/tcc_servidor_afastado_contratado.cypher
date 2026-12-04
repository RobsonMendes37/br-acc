// ==============================================================================
// TCC BR-ACC | Trilha: Contratação de Empresa Vinculada a Servidor em Licença (servidor_afastado_contratado)
// Terminologia Jurídica: Lei 8.112/90 Arts. 81, 91 e 117, X • Licenças Funcionais
// Fundamentação Legal Verificada: Lei nº 8.112/1990, Arts. 81, 91 e 117, X (Manutenção do vínculo e deveres durante licença/afastamento); Lei nº 14.133/2021, Art. 9º, § 1º.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l8112cons.htm
//   - Fonte oficial: https://repositorio.cgu.gov.br/handle/1/46672
// Jurisprudência / Referência Técnica Verificada: Portaria Normativa SGP/MPDG nº 6/2018 e Acórdão TCU nº 2.099/2022-Plenário: O afastamento ou licença não desvincula o servidor do regime disciplinar da Lei nº 8.112/1990 quanto à vedação de gerência societária e conflito de interesses.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-140482
// Descrição Operacional do Filtro: Servidores públicos civis federais em afastamento funcional formal com empresas celebrando contratos governamentais.
// ==============================================================================
MATCH (s:Servidor_Federal)-[:REGISTROU_AFASTAMENTO]->(af:Afastamento_SIAPE)
MATCH (s)<-[:EH_SERVIDOR_FEDERAL]-(p:Person)-[:SOCIO_DE]->(f:Fornecedor)
WHERE NOT substring(coalesce(f.cnpj, ''), 0, 8) IN ['42422253', '33683111', '00000000', '00360305', '33657248', '34028316', '33000167', '15126437']
OPTIONAL MATCH (f)-[:ASSINOU]->(c:Contrato)
WHERE coalesce(c.flag_outlier_extremo, false) = false
WITH coalesce(f.nome, f.razao_social, f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     p.name AS nome_servidor,
     s.cargo AS cargo_servidor,
     coalesce(s.orgao_exercicio, s.orgao_lotacao) AS orgao_servidor,
     af.data_inicio AS data_inicio_afastamento,
     coalesce(af.data_fim, 'Em aberto') AS data_fim_afastamento,
     count(DISTINCT c) AS total_contratos,
     coalesce(sum(c.valor_final), 0.0) AS valor_total_contratado,
     elementId(f) AS id_no_fornecedor,
     elementId(p) AS id_no_servidor,
     elementId(af) AS id_no_afastamento
WHERE ($min_value IS NULL OR valor_total_contratado >= $min_value)
  AND ($max_value IS NULL OR valor_total_contratado <= $max_value)
RETURN nome_fornecedor, cnpj_fornecedor, nome_servidor, cargo_servidor, orgao_servidor,
       data_inicio_afastamento, data_fim_afastamento, total_contratos, valor_total_contratado,
       id_no_fornecedor, id_no_servidor, id_no_afastamento
ORDER BY valor_total_contratado DESC, total_contratos DESC
SKIP $offset
LIMIT $limit
