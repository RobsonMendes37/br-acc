// ==============================================================================
// TCC BR-ACC | Trilha Futura TF-05 — Cláusulas Restritivas em Edital e Desclassificações Indevidas (NLP)
// Terminologia Jurídica: Lei 14.133/21 Arts. 9º I e 67 • Restrição à Competitividade
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Arts. 9º, I (Vedação de cláusulas restritivas) e 67 (Limites da qualificação técnica).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 7.289/2022-1ª Câmara e Acórdão TCU nº 1.466/2025-Plenário: Cláusulas editalícias restritivas injustificadas combinadas com inabilitação de concorrentes afrontam a isonomia e a competitividade.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-141602
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-186134
// Descrição Operacional do Filtro: Correlaciona cláusulas restritivas identificadas por NLP em editais com empresas beneficiadas após desclassificação de rivais (prevalência CGU 24,8%; modelo estilo ALICE/CGU).
// ==============================================================================
MATCH (f:Fornecedor)<-[:VENCEU_POS_DESCLASSIFICACAO]-(e:Edital)-[:CONTEM_CLAUSULA_RESTRITIVA]->(cl:ClausulaEdital)
WHERE cl.severidade_nlp IN ['ALTA', 'CRITICA']
  AND e.valor_estimado >= 100000.0
RETURN e.id AS id_edital,
       f.cnpj AS cnpj_vencedor,
       coalesce(f.nome, f.razao_social) AS nome_vencedor,
       cl.categoria_restricao AS tipo_restricao_edital,
       cl.trecho_literal AS clausula_suspeita,
       e.qtd_desclassificados_menor_preco AS licitantes_menores_eliminados,
       e.valor_estimado AS valor_edital
ORDER BY e.valor_estimado DESC
SKIP $offset
LIMIT $limit;
