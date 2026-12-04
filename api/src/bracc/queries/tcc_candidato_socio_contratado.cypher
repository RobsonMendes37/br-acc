// ==============================================================================
// TCC BR-ACC | Trilha: Quadro Societário com Candidato a Cargo Eletivo (candidato_socio_contratado)
// Terminologia Jurídica: CF/88 Art. 54, I, 'a' e II, 'a' • Vedação Parlamentar
// Fundamentação Legal Verificada: CF/88, Art. 54, I, 'a' e II, 'a' (Proibição de Deputados e Senadores firmarem ou manterem contrato com pessoa jurídica de direito público); Lei nº 14.133/2021, Art. 9º, § 1º.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.793/2011-Plenário (Jurisprudência Selecionada 28922): Normas constitucionais expressas (art. 54, I, 'a' e II, 'a') impedem que parlamentares mantenham relações contratuais com pessoas jurídicas de direito público, inclusive por sociedades controladas.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-28922
// Descrição Operacional do Filtro: Candidatos que figuram no Quadro Societário (QSA) de empresas detentoras de contratos públicos.
// ==============================================================================
MATCH (c:Candidato)
WHERE (c)-[:DECLAROU_COTAS]->(:Fornecedor) OR (c)-[:MESMA_PESSOA]->(:Person)-[:SOCIO_DE]->(:Fornecedor)
OPTIONAL MATCH (c)-[d:DECLAROU_COTAS]->(f1:Fornecedor)
OPTIONAL MATCH (c)-[:MESMA_PESSOA]->(p:Person)-[s:SOCIO_DE]->(f2:Fornecedor)
WITH c, coalesce(f1, f2) AS f,
     coalesce(d.tipo_participacao, s.qualificacao, 'Cotas/Participação') AS cargo_socio,
     coalesce(d.valor_declarado, 0.0) AS valor_cotas_declaradas,
     p
MATCH (f)-[:ASSINOU]->(ct:Contrato)
WHERE coalesce(ct.flag_outlier_extremo, false) = false
  AND NOT substring(coalesce(f.cnpj, ''), 0, 8) IN ['42422253', '33683111', '00000000', '00360305', '33657248', '34028316', '33000167', '15126437']
OPTIONAL MATCH (org:OrgaoPublico)-[:PUBLICOU]->(ct)
WITH c.sq_candidato AS sq_candidato,
     c.nome AS nome_candidato,
     c.cargo AS cargo_candidato,
     c.partido AS partido_candidato,
     c.uf AS uf_candidato,
     c.municipio AS municipio_candidato,
     c.ano AS ano_eleicao,
     coalesce(f.nome, f.razao_social, f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     cargo_socio,
     valor_cotas_declaradas,
     count(DISTINCT ct) AS total_contratos,
     coalesce(sum(ct.valor_final), 0.0) AS valor_total_contratos,
     collect(DISTINCT org.nome)[0..3] AS orgaos_contratantes,
     elementId(c) AS id_no_candidato,
     elementId(f) AS id_no_fornecedor,
     elementId(p) AS id_no_person
WHERE ($min_value IS NULL OR valor_total_contratos >= $min_value)
  AND ($max_value IS NULL OR valor_total_contratos <= $max_value)
  AND ($ano IS NULL OR c.ano = $ano)
RETURN sq_candidato, nome_candidato, cargo_candidato, partido_candidato, uf_candidato, municipio_candidato, ano_eleicao,
       nome_fornecedor, cnpj_fornecedor, cargo_socio, valor_cotas_declaradas, total_contratos, valor_total_contratos, orgaos_contratantes,
       id_no_candidato, id_no_fornecedor, id_no_person
ORDER BY valor_total_contratos DESC
SKIP $offset
LIMIT $limit
