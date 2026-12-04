// ==============================================================================
// TCC BR-ACC | Trilha: Compartilhamento de Endereço entre Licitantes (endereco_compartilhado)
// Terminologia Jurídica: Lei 14.133/21 Art. 14, IV • Indícios Convergentes
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 14, IV (Empresas sob controle comum); Código Penal, Art. 337-F; Lei nº 12.846/2013, Art. 5º, IV.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.793/2011-Plenário e Acórdão TCU nº 834/2014-Plenário: O compartilhamento de sede física entre licitantes, aliado a outros indícios convergentes, enseja investigação de conluio ou empresa de fachada.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-28922
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-14471
// Descrição Operacional do Filtro: Fornecedores concorrentes sediados exatamente no mesmo endereço físico ou CEP.
// ==============================================================================
MATCH (f:Fornecedor)-[:ASSINOU]->(c:Contrato)
WHERE f.cep IS NOT NULL AND size(f.cep) >= 8
  AND f.logradouro IS NOT NULL AND size(trim(f.logradouro)) > 3
  AND c.orgao_nome IS NOT NULL AND c.valor_final >= 10000.0 AND c.valor_final < 1000000000.0
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND NOT coalesce(f.cnpj, '') STARTS WITH 'MIDES_NI'
WITH c.orgao_nome AS orgao_nome, f.cep AS cep, toLower(trim(f.logradouro)) AS logradouro,
     collect(DISTINCT f) AS empresas, count(DISTINCT c) AS total_contratos_orgao, sum(c.valor_final) AS valor_total_contratado
WHERE size(empresas) >= 2
UNWIND empresas AS f1
UNWIND empresas AS f2
WITH orgao_nome, cep, logradouro, f1, f2, total_contratos_orgao, valor_total_contratado
WHERE elementId(f1) < elementId(f2)
  AND substring(coalesce(f1.cnpj, ''), 0, 8) <> substring(coalesce(f2.cnpj, ''), 0, 8)
  AND ($min_value IS NULL OR valor_total_contratado >= $min_value)
  AND ($max_value IS NULL OR valor_total_contratado <= $max_value)
RETURN f1.nome AS nome_fornecedor_a,
       f1.cnpj AS cnpj_fornecedor_a,
       f2.nome AS nome_fornecedor_b,
       f2.cnpj AS cnpj_fornecedor_b,
       logradouro AS logradouro_comum,
       cep AS cep_comum,
       orgao_nome,
       total_contratos_orgao,
       valor_total_contratado,
       elementId(f1) AS id_no_fornecedor_a,
       elementId(f2) AS id_no_fornecedor_b
ORDER BY valor_total_contratado DESC
SKIP $offset
LIMIT $limit
