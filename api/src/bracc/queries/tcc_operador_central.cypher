// ==============================================================================
// TCC BR-ACC | Trilha: Pessoa com Alta Centralidade entre Fornecedores (operador_central)
// Terminologia Jurídica: Lei 14.133/21 Art. 14, IV • Art. 337-F CP
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 14, IV (Controle comum); Lei nº 12.846/2013, Art. 5º, IV, 'a' e 'e'; Código Penal, Art. 337-F.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/lei/l12846.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.793/2011-Plenário e Acórdão TCU nº 1.986/2013-Plenário: A identificação de pessoa física controlando múltiplos fornecedores contratados fundamenta a análise de confusão patrimonial e eventual desconsideração da personalidade jurídica.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-28922
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-11616
// Descrição Operacional do Filtro: Pessoas físicas que controlam múltiplos fornecedores contratados, atuando como articuladores de grupo.
// ==============================================================================
MATCH (p:Person)-[:SOCIO_DE]->(f:Fornecedor)-[:ASSINOU]->(ct:Contrato)
WHERE ($ano IS NULL OR ct.data_assinatura STARTS WITH toString($ano))
  AND coalesce(ct.flag_outlier_extremo, false) = false
  AND substring(coalesce(f.cnpj, ''), 0, 8) <> '34028316' // Isenção pericial: filiais ECT
WITH p, 
     count(DISTINCT substring(coalesce(f.cnpj, ''), 0, 8)) AS total_raizes,
     count(DISTINCT f) AS total_empresas, 
     count(DISTINCT ct) AS total_contratos, 
     sum(ct.valor_final) AS valor_total_acumulado,
     collect(DISTINCT coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj))[0..5] AS empresas_conectadas, 
     collect(DISTINCT f.cnpj)[0..5] AS cnpjs_conectados,
     collect(DISTINCT coalesce(ct.orgao_nome, 'Órgão Licitante'))[0..3] AS orgaos_principais,
     collect(DISTINCT f)[0] AS f_primeiro,
     collect(DISTINCT ct)[0] AS ct_primeiro,
     elementId(p) AS id_no_operador
WHERE total_raizes >= coalesce($min_empresas, 2)
  AND ($min_value IS NULL OR valor_total_acumulado >= $min_value)
  AND ($max_value IS NULL OR valor_total_acumulado <= $max_value)
RETURN p.name AS nome_operador,
       p.cpf_mascarado AS cpf_operador,
       coalesce(f_primeiro.nome, f_primeiro.razao_social, 'Fornecedor ' + f_primeiro.cnpj) AS nome_fornecedor,
       f_primeiro.cnpj AS cnpj_fornecedor,
       coalesce(orgaos_principais[0], 'Órgão Licitante') AS orgao_nome,
       total_raizes AS total_empresas,
       total_contratos,
       valor_total_acumulado,
       valor_total_acumulado AS valor_contrato,
       empresas_conectadas,
       cnpjs_conectados,
       orgaos_principais,
       id_no_operador,
       elementId(f_primeiro) AS id_no_fornecedor,
       elementId(ct_primeiro) AS id_no_contrato
ORDER BY total_empresas DESC, valor_total_acumulado DESC
SKIP $offset
LIMIT $limit
