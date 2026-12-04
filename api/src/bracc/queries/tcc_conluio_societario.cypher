// ==============================================================================
// TCC BR-ACC | Trilha: Compartilhamento de Sócios entre Concorrentes (conluio_societario)
// Terminologia Jurídica: Lei 14.133/21 Art. 14, IV • Controle Comum
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 14, IV (Empresas sob controle comum); Código Penal, Art. 337-F; Lei nº 12.846/2013, Art. 5º, IV, 'a'.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/decreto-lei/del2848compilado.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.798/2024-Plenário e Acórdão TCU nº 80/2020-Plenário: A participação simultânea de empresas com vínculos societários ou familiares no mesmo certame, somada a indícios convergentes, configura fraude à competitividade.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-173170
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
// Descrição Operacional do Filtro: Empresas concorrentes no mesmo órgão que compartilham os mesmos sócios ou administradores.
// ==============================================================================
MATCH (f1:Fornecedor)-[p1:ENVIOU_PROPOSTA]->(e:Edital)<-[p2:ENVIOU_PROPOSTA]-(f2:Fornecedor)
WHERE elementId(f1) < elementId(f2)
  AND coalesce(e.flag_outlier_extremo, false) = false
  AND p1.valor_proposta < 1000000000.0 AND p2.valor_proposta < 1000000000.0
MATCH (p:Person)-[:SOCIO_DE]->(f1)
MATCH (p)-[:SOCIO_DE]->(f2)
WITH p.name AS nome_socio_comum,
     p.cpf_mascarado AS cpf_socio_comum,
     f1.nome AS nome_fornecedor_a,
     f1.cnpj AS cnpj_fornecedor_a,
     f2.nome AS nome_fornecedor_b,
     f2.cnpj AS cnpj_fornecedor_b,
     e.id AS orgao_nome,
     count(DISTINCT e) AS total_contratos_compartilhados,
     sum(p1.valor_proposta) + sum(p2.valor_proposta) AS valor_total_acumulado,
     elementId(f1) AS id_no_fornecedor_a,
     elementId(f2) AS id_no_fornecedor_b,
     elementId(p) AS id_no_socio,
     elementId(e) AS id_no_orgao
WHERE ($min_value IS NULL OR valor_total_acumulado >= $min_value)
  AND ($max_value IS NULL OR valor_total_acumulado <= $max_value)
RETURN nome_socio_comum, cpf_socio_comum, nome_fornecedor_a, cnpj_fornecedor_a, nome_fornecedor_b, cnpj_fornecedor_b, orgao_nome, total_contratos_compartilhados, valor_total_acumulado, id_no_fornecedor_a, id_no_fornecedor_b, id_no_socio, id_no_orgao
ORDER BY valor_total_acumulado DESC
SKIP $offset
LIMIT $limit
