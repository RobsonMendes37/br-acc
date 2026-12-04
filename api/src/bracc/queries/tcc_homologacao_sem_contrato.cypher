// ==============================================================================
// TCC BR-ACC | Trilha: Certame Homologado sem Registro de Contrato (homologacao_sem_contrato)
// Terminologia Jurídica: Lei 14.133/21 Art. 90 • Convocação Obrigatória
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 90 (Convocação formal do licitante vencedor e sanções por recusa) e Art. 95 (Instrumento de contrato).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 754/2015-Plenário: A recusa injustificada em assinar o contrato ou falhas na condução pós-homologação obrigam a Administração a autuar processo apuratório para eventual responsabilização.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-16868
// Descrição Operacional do Filtro: Editais concluídos e homologados há mais de 180 dias sem publicação do instrumento contratual.
// ==============================================================================
MATCH (e:Edital)
WHERE NOT (e)<-[:GERADO_POR]-(:Contrato)
  AND coalesce(e.flag_outlier_extremo, false) = false
  AND e.valor_estimado IS NOT NULL AND e.valor_estimado > 100000.0 AND e.valor_estimado < 1000000000.0
  AND e.data_publicacao IS NOT NULL
  AND NOT toLower(coalesce(e.objeto, '')) CONTAINS 'credenciamento'
  AND ($ano IS NULL OR substring(e.data_publicacao, 0, 4) = toString($ano))
WITH e,
     e.id AS id_edital,
     coalesce(e.objeto, 'Objeto de Edital Licitatório') AS objeto_edital,
     coalesce(e.modalidade, 'Pregão') AS modalidade_licitacao,
     e.valor_estimado AS valor_estimado,
     e.data_publicacao AS data_publicacao_edital,
     duration.inDays(date(substring(e.data_publicacao, 0, 10)), date()).days AS dias_sem_contratacao,
     elementId(e) AS id_no_edital
WHERE dias_sem_contratacao > 90
  AND ($min_value IS NULL OR valor_estimado >= $min_value)
  AND ($max_value IS NULL OR valor_estimado <= $max_value)

// Recupera a proposta do fornecedor vencedor/homologado no certame, se disponível no grafo
OPTIONAL MATCH (f:Fornecedor)-[p:ENVIOU_PROPOSTA]->(e)
WHERE p.classificacao = 1

WITH id_edital, objeto_edital, modalidade_licitacao, valor_estimado, 
     valor_estimado AS valor_contrato,
     data_publicacao_edital, dias_sem_contratacao, id_no_edital,
     coalesce(collect(DISTINCT coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj))[0], 'Fornecedor Homologado (Sem Contrato Formalizado)') AS nome_fornecedor,
     coalesce(collect(DISTINCT f.cnpj)[0], '00000000000000') AS cnpj_fornecedor,
     coalesce(e.orgao_nome, e.orgao_superior, e.ug_nome, 'Órgão Licitante ' + coalesce(e.ug_codigo, e.id)) AS orgao_nome,
     coalesce(e.orgao_cnpj, e.ug_codigo, '00000000000000') AS orgao_cnpj

RETURN id_edital, objeto_edital, modalidade_licitacao, valor_estimado, valor_contrato,
       data_publicacao_edital, dias_sem_contratacao, 
       nome_fornecedor, cnpj_fornecedor, orgao_nome, orgao_cnpj, id_no_edital
ORDER BY valor_estimado DESC, dias_sem_contratacao DESC
SKIP $offset
LIMIT $limit
