// ==============================================================================
// TCC BR-ACC | Trilha: Execução de Emenda Parlamentar por Empresa com Sanção (emenda_fornecedor_sancionado)
// Terminologia Jurídica: CF/88 Art. 166 • Lei 14.133/21 Art. 156, IV
// Fundamentação Legal Verificada: CF/88, Art. 166 (Emendas parlamentares); Lei nº 14.133/2021, Art. 156, IV; Lei nº 12.846/2013, Art. 22; STF ADPF nº 854/DF.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 2.485/2022-Plenário e Acórdão TCU nº 1.793/2011-Plenário: A origem parlamentar do recurso não afasta o dever de licitar nem a obrigatoriedade de verificar impedimentos ativos no CEIS/CNEP antes de contratar.
//   - Fonte oficial: https://portal.stf.jus.br/processos/detalhe.asp?incidente=6198856
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-142825
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-28922
// Descrição Operacional do Filtro: Recursos de emendas parlamentares federais destinados a empresas ou entidades sancionadas nos cadastros restritivos.
// ==============================================================================
MATCH (e:Emenda_Parlamentar)-[r:DESTINADA_A]->(f:Fornecedor)
MATCH (f)-[s:POSSUI_SANCAO|POSSUI_SANCAO_CNEP|POSSUI_SANCAO_CEPIM]->(sanc)
WITH e, f, r, sanc,
     coalesce(f.razao_social, f.nome, 'Fornecedor ' + coalesce(f.cnpj, 'S/N')) AS nome_fornecedor,
     r.valor AS valor_repassado
WHERE ($min_value IS NULL OR valor_repassado >= $min_value)
  AND ($max_value IS NULL OR valor_repassado <= $max_value)
  AND ($ano IS NULL OR e.ano = $ano)
RETURN e.codigo AS codigo_emenda,
       e.autor_nome AS autor_emenda,
       e.tipo AS tipo_emenda,
       e.ano AS ano_emenda,
       e.funcao AS funcao,
       f.cnpj AS cnpj_fornecedor,
       nome_fornecedor,
       valor_repassado,
       valor_repassado AS valor_contrato,
       coalesce(sanc.orgao_concedente, 'Órgão de Controle / Concedente') AS orgao_nome,
       r.qtd_repasses AS qtd_repasses,
       r.ano_mes_recente AS ano_mes_recente,
       coalesce(sanc.tipo_sancao, labels(sanc)[0]) AS tipo_sancao,
       coalesce(sanc.motivo, sanc.lei, sanc.tipo_sancao, 'Sanção em Cadastro Restritivo') AS detalhe_sancao,
       coalesce(sanc.orgao_concedente, 'Órgão de Controle Público') AS orgao_sancionador,
       elementId(e) AS id_no_emenda,
       elementId(f) AS id_no_fornecedor,
       elementId(sanc) AS id_no_sancao
ORDER BY valor_repassado DESC
SKIP $offset
LIMIT $limit
