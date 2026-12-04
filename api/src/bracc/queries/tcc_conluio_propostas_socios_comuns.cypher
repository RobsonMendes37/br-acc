// ==============================================================================
// TCC BR-ACC | Trilha: Disputa Simultânea entre Empresas do Mesmo Grupo Societário (conluio_propostas_socios_comuns)
// Terminologia Jurídica: Lei 14.133/21 Art. 14, IV • Controle Compartilhado
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 14, inciso IV (Empresas sob controle comum); Código Penal, Art. 337-F; Lei nº 12.846/2013, Art. 5º, IV, 'a'.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/decreto-lei/del2848compilado.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.798/2024-Plenário e Acórdão TCU nº 80/2020-Plenário: A disputa simultânea de empresas com sócio em comum no mesmo certame constitui indício robusto de simulação de competitividade e frustração do caráter competitivo.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-173170
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
// Descrição Operacional do Filtro: Empresas do mesmo sócio disputando o mesmo edital ou item de licitação no Compras.gov.br.
// ==============================================================================
MATCH (p:Person)-[:SOCIO_DE]->(f1:Fornecedor)
MATCH (p)-[:SOCIO_DE]->(f2:Fornecedor)
WHERE elementId(f1) < elementId(f2)
  AND substring(coalesce(f1.cnpj, ''), 0, 8) <> substring(coalesce(f2.cnpj, ''), 0, 8)
  AND NOT coalesce(f1.cnpj, '') STARTS WITH 'MIDES_NI'
  AND NOT coalesce(f2.cnpj, '') STARTS WITH 'MIDES_NI'
MATCH (f1)-[p1:ENVIOU_PROPOSTA]->(e:Edital)<-[p2:ENVIOU_PROPOSTA]-(f2)
WHERE (p1.item = p2.item OR (p1.item IS NULL AND p2.item IS NULL))
  AND coalesce(e.flag_outlier_extremo, false) = false
  AND ($ano IS NULL OR substring(coalesce(e.data_publicacao, p1.data_resultado, ''), 0, 4) = toString($ano))
  AND NOT toLower(coalesce(e.modalidade, '')) CONTAINS 'credenciamento'
  AND NOT toLower(coalesce(e.objeto, '')) CONTAINS 'credenciamento'
WITH p, f1, f2, p1, p2, e,
     coalesce(f1.razao_social, f1.nome, 'Fornecedor ' + f1.cnpj) AS nome_empresa_1,
     coalesce(f2.razao_social, f2.nome, 'Fornecedor ' + f2.cnpj) AS nome_empresa_2,
     coalesce(p1.valor_proposta, 0.0) AS valor_proposta_1,
     coalesce(p2.valor_proposta, 0.0) AS valor_proposta_2,
     coalesce(e.orgao_nome, e.orgao_superior, e.ug_nome, 'Órgão Licitante ' + coalesce(e.ug_codigo, e.id)) AS orgao_nome,
     coalesce(e.orgao_cnpj, e.ug_codigo, '00000000000000') AS orgao_cnpj,
     toInteger(substring(e.data_publicacao, 0, 4)) AS ano_edital
WHERE ($min_value IS NULL OR valor_proposta_1 >= $min_value OR valor_proposta_2 >= $min_value)
  AND ($max_value IS NULL OR (valor_proposta_1 <= $max_value AND valor_proposta_2 <= $max_value))
  AND (e.valor_estimado IS NULL OR (valor_proposta_1 <= e.valor_estimado * 2.5 AND valor_proposta_2 <= e.valor_estimado * 2.5))
RETURN p.name AS socio_comum,
       p.cpf AS cpf_socio,
       f1.cnpj AS cnpj_empresa_1,
       nome_empresa_1,
       nome_empresa_1 AS nome_fornecedor,
       f1.cnpj AS cnpj_fornecedor,
       valor_proposta_1,
       valor_proposta_1 AS valor_contrato,
       p1.classificacao AS classificacao_1,
       p1.situacao AS situacao_1,
       f2.cnpj AS cnpj_empresa_2,
       nome_empresa_2,
       valor_proposta_2,
       p2.classificacao AS classificacao_2,
       p2.situacao AS situacao_2,
       orgao_nome,
       orgao_cnpj,
       coalesce(p1.item, p2.item, 1) AS item_disputado,
       e.id AS id_edital,
       e.objeto AS objeto_edital,
       e.modalidade AS modalidade_edital,
       e.valor_estimado AS valor_estimado_edital,
       e.data_publicacao AS data_publicacao,
       ano_edital,
       elementId(p) AS id_no_socio,
       elementId(f1) AS id_no_empresa_1,
       elementId(f2) AS id_no_empresa_2,
       elementId(f1) AS id_no_fornecedor,
       elementId(e) AS id_no_edital
ORDER BY valor_proposta_1 DESC
SKIP $offset
LIMIT $limit
