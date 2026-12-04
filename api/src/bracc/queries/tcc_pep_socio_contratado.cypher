// ==============================================================================
// TCC BR-ACC | Trilha: Quadro Societário com Pessoa Politicamente Exposta (pep_socio_contratado)
// Terminologia Jurídica: Resolução COAF nº 40/2021 • Pessoas Expostas Politicamente
// Fundamentação Legal Verificada: Resolução COAF nº 40/2021, Arts. 1º e 2º (Definição de PEP); Lei nº 12.813/2013, Art. 5º; Lei nº 14.133/2021, Art. 9º, § 1º.
//   - Fonte oficial: https://www.gov.br/coaf/pt-br/acesso-a-informacao/institucional/normas/resolucoes/resolucao-coaf-no-40-de-22-de-novembro-de-2021
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/lei/l12813.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.409/2020-Plenário e Súmula Vinculante STF nº 13: A presença de Pessoa Exposta Politicamente ou familiar próximo exige escrutínio qualificado de impessoalidade, moralidade e ausência de conflito de interesses.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-92814
//   - Fonte oficial: https://portal.stf.jus.br/jurisprudencia/sumariosumulas.asp?base=26&sumula=1227
// Descrição Operacional do Filtro: Fornecedores com sócios ou administradores classificados como PEP pela CGU.
// ==============================================================================
MATCH (pep:Pessoa_Exposta_Politicamente)<-[:EH_PESSOA_EXPOSTA_POLITICAMENTE]-(p:Person)
WHERE replace(replace(replace(coalesce(pep.cpf_mascarado, ''), '.', ''), '-', ''), '*', '') = replace(coalesce(p.cpf_mascarado, ''), '*', '')
  AND toLower(trim(pep.nome)) = toLower(trim(p.name))
MATCH (p)-[:SOCIO_DE]->(f:Fornecedor)
WHERE NOT substring(coalesce(f.cnpj, ''), 0, 8) IN ['00000000', '00360305', '33000167', '01027058']
MATCH (f)-[:ASSINOU]->(c:Contrato)
WHERE coalesce(c.flag_outlier_extremo, false) = false
WITH c.id AS id_contrato,
     c.data_assinatura AS data_assinatura,
     c.valor_final AS valor_contrato,
     c.objeto AS objeto_contrato,
     c.orgao_nome AS orgao_nome,
     coalesce(f.nome, f.razao_social, f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     pep.nome AS nome_pep,
     pep.descricao_funcao AS funcao_pep,
     pep.orgao AS orgao_pep,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor,
     elementId(pep) AS id_no_pep
WHERE ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
  AND ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
RETURN id_contrato, data_assinatura, valor_contrato, objeto_contrato, orgao_nome, nome_fornecedor, cnpj_fornecedor, nome_pep, funcao_pep, orgao_pep, id_no_contrato, id_no_fornecedor, id_no_pep
ORDER BY valor_contrato DESC
SKIP $offset
LIMIT $limit
