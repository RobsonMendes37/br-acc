// ==============================================================================
// TCC BR-ACC | Trilha: Divergência entre Ramo de Atividade Econômica e Objeto (incompatibilidade_cnae_objeto)
// Terminologia Jurídica: Lei 14.133/21 Arts. 66 e 67, IV • Pertinência do Ramo
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Arts. 66 (Habilitação jurídica) e 67, IV (Capacidade técnico-operacional compatível com o objeto).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 642/2014-Plenário e Acórdão TCU nº 1.203/2011-Plenário: Exige-se compatibilidade entre o objeto licitado e as atividades previstas no contrato social, devendo o CNAE servir como indicador sujeito à conferência documental do contrato social.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-13694
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-20928
// Descrição Operacional do Filtro: Contratações públicas com desvio gritante entre a atividade econômica principal e o objeto (TI x Remédios, Obras x Merenda, Consultoria x Pavimentação).
// ==============================================================================
CALL () {
  MATCH (f:Fornecedor)
  WHERE f.cnae_principal STARTS WITH '4751' OR f.cnae_principal STARTS WITH '6201'
     OR f.cnae_principal STARTS WITH '6202' OR f.cnae_principal STARTS WITH '6203'
     OR f.cnae_principal STARTS WITH '6204' OR f.cnae_principal STARTS WITH '6209'
     OR f.cnae_principal STARTS WITH '9511'
  MATCH (f)-[:ASSINOU]->(c:Contrato)
  WHERE (toLower(coalesce(c.objeto, '')) CONTAINS 'medicamento'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'farmac'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'material penso'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'insumo hospitalar'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'merenda'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'pavimentacao'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'pavimentação')
    AND NOT toLower(coalesce(c.objeto, '')) =~ '.*(software|tic|licen[çc]|plataforma|sistema|computador|inform[aá]tica|desenvolvimento).*'
    AND c.valor_final < 1000000000.0 AND coalesce(c.flag_outlier_extremo, false) = false
  RETURN f, c, 'TI / Informática fornecendo Medicamentos, Merenda ou Obras' AS tipo_desvio
  UNION
  MATCH (f:Fornecedor)
  WHERE f.cnae_principal STARTS WITH '4120' OR f.cnae_principal STARTS WITH '4211'
     OR f.cnae_principal STARTS WITH '4212' OR f.cnae_principal STARTS WITH '4213'
     OR f.cnae_principal STARTS WITH '4221' OR f.cnae_principal STARTS WITH '4299'
  MATCH (f)-[:ASSINOU]->(c:Contrato)
  WHERE (toLower(coalesce(c.objeto, '')) CONTAINS 'merenda'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'alimentacao'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'alimentação'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'refeicao'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'refeição'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'hortifruti'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'medicamento'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'software')
    AND NOT toLower(coalesce(c.objeto, '')) =~ '.*(obra|engenharia|reforma|constru[çc]|pavimenta).*'
    AND c.valor_final < 1000000000.0 AND coalesce(c.flag_outlier_extremo, false) = false
  RETURN f, c, 'Construção Civil fornecendo Merenda, Medicamentos ou Software' AS tipo_desvio
  UNION
  MATCH (f:Fornecedor)
  WHERE f.cnae_principal STARTS WITH '7020' OR f.cnae_principal STARTS WITH '6920'
     OR f.cnae_principal STARTS WITH '7311' OR f.cnae_principal STARTS WITH '8230'
     OR f.cnae_principal STARTS WITH '8599'
  MATCH (f)-[:ASSINOU]->(c:Contrato)
  WHERE (toLower(coalesce(c.objeto, '')) CONTAINS 'pavimentacao'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'pavimentação'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'asfalto'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'drenagem'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'medicamento'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'combustivel'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'combustível')
    AND NOT toLower(coalesce(c.objeto, '')) =~ '.*(curso|treinamento|consultoria|capacita|evento|assessoria|auditoria).*'
    AND c.valor_final < 1000000000.0 AND coalesce(c.flag_outlier_extremo, false) = false
  RETURN f, c, 'Consultoria/Ensino/Eventos executando Obras, Medicamentos ou Combustível' AS tipo_desvio
  UNION
  MATCH (f:Fornecedor)
  WHERE f.cnae_principal STARTS WITH '4511' OR f.cnae_principal STARTS WITH '4520'
     OR f.cnae_principal STARTS WITH '4530' OR f.cnae_principal STARTS WITH '4541'
     OR f.cnae_principal STARTS WITH '4731'
  MATCH (f)-[:ASSINOU]->(c:Contrato)
  WHERE (toLower(coalesce(c.objeto, '')) CONTAINS 'medicamento'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'hospitalar'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'merenda'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'hortifruti'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'embarca'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'nautic'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'náutic'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'software')
    AND NOT toLower(coalesce(c.objeto, '')) =~ '.*(ve[íi]cul|pe[çc]as|automot|combust[íi]vel|frota|pneu|oficina).*'
    AND c.valor_final < 1000000000.0 AND coalesce(c.flag_outlier_extremo, false) = false
  RETURN f, c, 'Setor Automotivo/Posto contratado para Saúde, Alimentos ou Embarcações' AS tipo_desvio
  UNION
  MATCH (f:Fornecedor)
  WHERE f.cnae_principal STARTS WITH '4711' OR f.cnae_principal STARTS WITH '4712'
     OR f.cnae_principal STARTS WITH '4721' OR f.cnae_principal STARTS WITH '5611'
     OR f.cnae_principal STARTS WITH '5620'
  MATCH (f)-[:ASSINOU]->(c:Contrato)
  WHERE (toLower(coalesce(c.objeto, '')) CONTAINS 'pavimentacao'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'pavimentação'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'asfalto'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'engenharia'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'software'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'tomografo'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'equipamento medico')
    AND NOT toLower(coalesce(c.objeto, '')) =~ '.*(aliment|merenda|refei[çc]|g[êe]nero|coffee).*'
    AND c.valor_final < 1000000000.0 AND coalesce(c.flag_outlier_extremo, false) = false
  RETURN f, c, 'Comércio Alimentício/Restaurante contratado para Obras, TI ou Alta Complexidade Médica' AS tipo_desvio
  UNION
  MATCH (f:Fornecedor)
  WHERE f.cnae_principal STARTS WITH '4761' OR f.cnae_principal STARTS WITH '4781'
     OR f.cnae_principal STARTS WITH '4754'
  MATCH (f)-[:ASSINOU]->(c:Contrato)
  WHERE (toLower(coalesce(c.objeto, '')) CONTAINS 'medicamento'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'pavimentacao'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'pavimentação'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'asfalto'
      OR toLower(coalesce(c.objeto, '')) CONTAINS 'terraplenagem')
    AND NOT toLower(coalesce(c.objeto, '')) =~ '.*(papelaria|expediente|did[áa]tic|uniforme|vestu[áa]rio|mobili[áa]rio).*'
    AND c.valor_final < 1000000000.0 AND coalesce(c.flag_outlier_extremo, false) = false
  RETURN f, c, 'Papelaria/Vestuário/Móveis contratado para Medicamentos ou Engenharia Pesada' AS tipo_desvio
}
WITH coalesce(f.nome, f.razao_social, 'Fornecedor ' + f.cnpj) AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     f.cnae_principal AS cnae_codigo,
     coalesce(f.cnae_descricao, 'Atividade CNAE ' + f.cnae_principal) AS cnae_descricao,
     tipo_desvio,
     c.id AS id_contrato,
     c.objeto AS objeto_contrato,
     c.valor_final AS valor_contratado,
     c.valor_final AS valor_contrato,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_nome,
     coalesce(c.orgao_nome, 'Órgão ' + coalesce(c.orgao_cnpj, 'Desconhecido')) AS orgao_contratante,
     coalesce(c.orgao_cnpj, '00000000000000') AS orgao_cnpj,
     c.data_assinatura AS data_assinatura,
     elementId(f) AS id_no_fornecedor,
     elementId(c) AS id_no_contrato
WHERE ($min_value IS NULL OR valor_contratado >= $min_value)
  AND ($max_value IS NULL OR valor_contratado <= $max_value)
  AND ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
RETURN nome_fornecedor, cnpj_fornecedor, cnae_codigo, cnae_descricao, tipo_desvio, id_contrato,
       objeto_contrato, valor_contratado, valor_contrato, orgao_nome, orgao_contratante, orgao_cnpj,
       data_assinatura, id_no_fornecedor, id_no_contrato
ORDER BY valor_contratado DESC
SKIP $offset
LIMIT $limit
