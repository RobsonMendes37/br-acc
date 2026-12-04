// ==============================================================================
// TCC BR-ACC | Trilha: Início de Vigência Anterior à Assinatura (vigencia_retroativa)
// Terminologia Jurídica: Lei 14.133/21 Arts. 91 e 95, § 2º • Contrato Verbal
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 91 (Forma escrita obrigatória) e Art. 95, § 2º (Nulidade de contrato verbal, salvo pequenas compras de pronto pagamento); Lei nº 8.666/1993, Art. 60, parágrafo único.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l8666cons.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 7.107/2010-1ª Câmara e Acórdão TCU nº 1.488/2023-Plenário: É nulo e de nenhum efeito o ajuste verbal ou a execução sem cobertura contratual prévia, ensejando apuração de responsabilidade do gestor.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-25437
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-154462
// Descrição Operacional do Filtro: Contratos com eficácia e início de vigência anterior à data formal de assinatura.
// ==============================================================================
MATCH (c:Contrato)<-[:ASSINOU]-(f:Fornecedor)
WHERE coalesce(c.flag_outlier_extremo, false) = false
WITH c, f,
     coalesce(c.data_vigencia_inicio, c.data_inicio_vigencia, c.vigencia_inicio, c.data_inicio) AS dt_ini_str,
     coalesce(c.data_assinatura, c.data_publicacao) AS dt_ass_str
WHERE dt_ini_str IS NOT NULL AND dt_ass_str IS NOT NULL
  AND substring(dt_ini_str, 0, 10) < substring(dt_ass_str, 0, 10)
WITH c, f, dt_ini_str, dt_ass_str,
     duration.inDays(date(substring(dt_ini_str, 0, 10)), date(substring(dt_ass_str, 0, 10))).days AS dias_retroacao
WHERE dias_retroacao > 0
WITH c.id AS id_contrato,
     dt_ini_str AS data_inicio_vigencia,
     dt_ass_str AS data_assinatura,
     dias_retroacao,
     coalesce(c.valor_final, c.valor_acumulado, 0.0) AS valor_contrato,
     c.orgao_nome AS orgao_nome,
     f.nome AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor
WHERE ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
  AND ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
RETURN id_contrato, data_inicio_vigencia, data_assinatura, dias_retroacao, valor_contrato, orgao_nome, nome_fornecedor, cnpj_fornecedor, id_no_contrato, id_no_fornecedor
ORDER BY dias_retroacao DESC, valor_contrato DESC
SKIP $offset
LIMIT $limit
