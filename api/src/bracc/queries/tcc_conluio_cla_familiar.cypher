// ==============================================================================
// TCC BR-ACC | Trilha: Parentesco Societário entre Empresas Concorrentes (conluio_cla_familiar)
// Terminologia Jurídica: Lei 14.133/21 Art. 14, IV • Súmula Vinculante 13 STF
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 14, IV; Código Penal, Art. 337-F; Súmula Vinculante nº 13 do STF.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.798/2024-Plenário: A participação, no mesmo certame, de empresas cujos sócios possuam relação de parentesco, por si só, não é ilícita, mas a confluência de outros indícios configura prova de fraude à licitação.
//   - Fonte oficial: https://portal.stf.jus.br/jurisprudencia/sumariosumulas.asp?base=26&sumula=1227
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-173170
// Descrição Operacional do Filtro: Sócios com mesmo sobrenome incomum atuando por empresas distintas que contratam com o mesmo órgão.
// ==============================================================================
MATCH (p:Person)-[:SOCIO_DE]->(f:Fornecedor)
WHERE p.name IS NOT NULL AND f.cnpj IS NOT NULL
WITH p, f, split(trim(toUpper(p.name)), ' ') AS partes
WHERE size(partes) >= 2
WITH p, f, partes, partes[-1] AS ultimo_termo
WITH p, f,
     CASE 
       WHEN ultimo_termo IN ['JUNIOR', 'JR', 'FILHO', 'NETO', 'SOBRINHO', 'SEGUNDO', 'TERCEIRO'] AND size(partes) >= 3 
       THEN partes[-2]
       WHEN ultimo_termo IN ['JUNIOR', 'JR', 'FILHO', 'NETO', 'SOBRINHO', 'SEGUNDO', 'TERCEIRO'] AND size(partes) = 2
       THEN partes[0]
       ELSE ultimo_termo
     END AS sobrenome
WHERE size(sobrenome) > 4
  AND NOT sobrenome IN ['SILVA', 'SANTOS', 'SOUZA', 'OLIVEIRA', 'PEREIRA', 'LIMA', 'CARVALHO', 'RODRIGUES', 'FERREIRA', 'ALVES', 'COSTA', 'RIBEIRO', 'GOMES', 'MARTINS']
MATCH (f)-[:ASSINOU]->(c:Contrato)
WHERE c.orgao_nome IS NOT NULL AND c.valor_final >= 50000.0 AND c.valor_final < 1000000000.0
  AND coalesce(c.flag_outlier_extremo, false) = false
WITH c.orgao_nome AS orgao_nome, sobrenome,
     collect(DISTINCT f.cnpj) AS cnpjs,
     collect(DISTINCT p.name) AS socios,
     collect(DISTINCT coalesce(f.nome, 'Fornecedor ' + f.cnpj)) AS empresas,
     count(DISTINCT c.id) AS total_contratos,
     sum(c.valor_final) AS valor_total_familiar,
     collect({contrato: c.id, fornecedor: coalesce(f.nome, f.cnpj), socio: p.name, valor: c.valor_final})[0..3] AS exemplos
WHERE size(cnpjs) >= 2 AND size(socios) >= 2
  AND ($min_value IS NULL OR valor_total_familiar >= $min_value)
  AND ($max_value IS NULL OR valor_total_familiar <= $max_value)
RETURN orgao_nome, sobrenome AS sobrenome_familiar, socios, cnpjs, empresas,
       total_contratos, valor_total_familiar, exemplos
ORDER BY valor_total_familiar DESC
SKIP $offset
LIMIT $limit
