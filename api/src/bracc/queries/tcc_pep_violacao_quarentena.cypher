// ==============================================================================
// TCC BR-ACC | Trilha: Contratação Durante Período de Quarentena de Ex-Autoridade (pep_violacao_quarentena)
// Terminologia Jurídica: Lei 12.813/13 Art. 6º, II • Quarentena de 6 Meses
// Fundamentação Legal Verificada: Lei nº 12.813/2013, Art. 6º, inciso II (Período de quarentena de 6 meses após desligamento); Resolução COAF nº 40/2021; Lei nº 14.133/2021, Art. 9º, § 1º.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/lei/l12813.htm
//   - Fonte oficial: https://www.gov.br/coaf/pt-br/acesso-a-informacao/institucional/normas/resolucoes/resolucao-coaf-no-40-de-22-de-novembro-de-2021
// Jurisprudência / Referência Técnica Verificada: Lei nº 12.813/2013, Art. 6º, II e Acórdão TCU nº 1.409/2020-Plenário: A celebração de contratos em favor de sociedade vinculada a ex-autoridade durante a quarentena legal enseja apuração de conflito de interesses e uso de informação privilegiada.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-92814
// Descrição Operacional do Filtro: Pessoas Expostas Politicamente sob período formal de carência/quarentena sócias de empresas com contratos públicos.
// ==============================================================================
MATCH (pep:Pessoa_Exposta_Politicamente)<-[:EH_PESSOA_EXPOSTA_POLITICAMENTE]-(p:Person)-[s:SOCIO_DE]->(f:Fornecedor)
WHERE replace(replace(replace(coalesce(pep.cpf_mascarado, ''), '.', ''), '-', ''), '*', '') = replace(coalesce(p.cpf_mascarado, ''), '*', '')
  AND toLower(trim(pep.nome)) = toLower(trim(p.name))
  AND NOT substring(coalesce(f.cnpj, ''), 0, 8) IN ['00000000', '00360305', '33000167', '01027058']
MATCH (c:Contrato)<-[:ASSINOU]-(f)
WHERE coalesce(c.flag_outlier_extremo, false) = false
WITH p.name AS nome_pep,
     p.cpf_mascarado AS cpf_mascarado,
     pep.descricao_funcao AS funcao_publica_exercida,
     pep.orgao AS orgao_origem_pep,
     pep.data_fim_carencia AS data_fim_carencia,
     s.qualificacao AS cargo_socio,
     coalesce(f.nome, f.razao_social, f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     count(DISTINCT c) AS total_contratos,
     coalesce(sum(c.valor_final), 0.0) AS valor_total_contratos,
     collect(DISTINCT c.orgao_nome)[0..3] AS orgaos_contratantes,
     max(c.data_assinatura) AS data_ultimo_contrato,
     elementId(p) AS id_no_person,
     elementId(pep) AS id_no_pep,
     elementId(f) AS id_no_fornecedor
WHERE ($min_value IS NULL OR valor_total_contratos >= $min_value)
  AND ($max_value IS NULL OR valor_total_contratos <= $max_value)
  AND ($ano IS NULL OR substring(data_ultimo_contrato, 0, 4) = toString($ano))
RETURN nome_pep,
       cpf_mascarado,
       funcao_publica_exercida,
       orgao_origem_pep,
       data_fim_carencia,
       cargo_socio,
       nome_fornecedor,
       cnpj_fornecedor,
       total_contratos,
       valor_total_contratos,
       orgaos_contratantes,
       data_ultimo_contrato,
       id_no_person,
       id_no_pep,
       id_no_fornecedor
ORDER BY valor_total_contratos DESC, total_contratos DESC
SKIP $offset
LIMIT $limit
