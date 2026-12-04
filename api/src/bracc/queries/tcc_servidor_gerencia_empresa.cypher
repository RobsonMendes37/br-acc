// ==============================================================================
// TCC BR-ACC | Trilha: Servidor Público Atuando como Sócio Administrador (servidor_gerencia_empresa)
// Terminologia Jurídica: Lei 8.112/90 Art. 117, X • Portaria SGP/MPDG nº 6/2018
// Fundamentação Legal Verificada: Lei nº 8.112/1990, Art. 117, inciso X (Vedação de gerência ou administração de sociedade privada); Portaria Normativa SGP/MPDG nº 6/2018; Lei nº 14.133/2021, Art. 9º, § 1º.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l8112cons.htm
//   - Fonte oficial: https://repositorio.cgu.gov.br/handle/1/46672
// Jurisprudência / Referência Técnica Verificada: Portaria Normativa SGP/MPDG nº 6/2018 e Acórdão TCU nº 2.099/2022-Plenário: É expressamente proibido ao servidor público federal participar da gerência ou administração de sociedade privada, admitida apenas a condição de sócio-cotista sem poder decisório.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-140482
// Descrição Operacional do Filtro: Servidores federais ativos exercendo gerência, presidência, diretoria ou administração de sociedades empresárias.
// ==============================================================================
MATCH (s:Servidor_Federal)<-[:EH_SERVIDOR_FEDERAL]-(p:Person)-[r:SOCIO_DE]->(f:Fornecedor)
WHERE (s.situacao_vinculo =~ '(?i).*ATIVO.*' 
       OR s.situacao_vinculo IN ['ATIVO PERMANENTE', 'ATIVO EM OUTRO ORGAO', 'NOMEADO CARGO COMIS.', 'CEDIDO/REQUISITADO', 'NATUREZA ESPECIAL', 'EMPREGO PCC/EX-TERRI'])
  AND r.qualificacao IN ['Sócio-Administrador', 'Administrador', 'Diretor', 'Presidente']
  AND NOT substring(coalesce(f.cnpj, ''), 0, 8) IN ['42422253', '33683111', '00000000', '00360305', '33657248', '34028316', '33000167', '15126437']
OPTIONAL MATCH (f)-[:ASSINOU]->(c:Contrato)
WHERE coalesce(c.flag_outlier_extremo, false) = false
WITH p.name AS nome_servidor,
     p.cpf_mascarado AS cpf_mascarado,
     s.cargo AS cargo_servidor,
     s.orgao_exercicio AS orgao_servidor,
     s.situacao_vinculo AS situacao_vinculo,
     r.qualificacao AS cargo_gerencial_proibido,
     coalesce(f.nome, f.razao_social, f.cnpj) AS nome_empresa,
     f.cnpj AS cnpj_empresa,
     f.capital_social AS capital_social_empresa,
     count(DISTINCT c) AS total_contratos_publicos,
     coalesce(sum(c.valor_final), 0.0) AS valor_total_contratos,
     elementId(p) AS id_no_person,
     elementId(s) AS id_no_servidor,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_total_contratos >= $min_value)
  AND ($max_value IS NULL OR valor_total_contratos <= $max_value)
RETURN nome_servidor,
       cpf_mascarado,
       cargo_servidor,
       orgao_servidor,
       situacao_vinculo,
       cargo_gerencial_proibido,
       nome_empresa,
       cnpj_empresa,
       capital_social_empresa,
       total_contratos_publicos,
       valor_total_contratos,
       id_no_person,
       id_no_servidor,
       id_no_fornecedor
ORDER BY valor_total_contratos DESC, total_contratos_publicos DESC, capital_social_empresa DESC
SKIP $offset
LIMIT $limit
