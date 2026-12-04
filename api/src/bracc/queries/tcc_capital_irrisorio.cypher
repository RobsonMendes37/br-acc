// ==============================================================================
// TCC BR-ACC | Trilha: Desproporção entre Capital Social e Valor Contratado (capital_irrisorio)
// Terminologia Jurídica: Lei 14.133/21 Art. 69, § 4º • Súmula TCU nº 275
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 69, § 4º (Exigência de capital mínimo ou patrimônio líquido mínimo até 10%); Súmula TCU nº 275.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Súmula TCU nº 275 e Acórdão TCU nº 2.724/2025-Plenário: Para fins de qualificação econômico-financeira, a Administração pode exigir capital social mínimo ou patrimônio líquido mínimo (Art. 69, § 4º), devendo auditar casos de subcapitalização severa frente ao porte contratado.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/sumula/SUMULA-EJURIS-22101
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-193580
// Descrição Operacional do Filtro: Contratos com valores desproporcionais à capacidade econômico-financeira da empresa.
// ==============================================================================
MATCH (e:Edital)<-[:GERADO_POR]-(c:Contrato)<-[:ASSINOU]-(f:Fornecedor)
WHERE f.capital_social IS NOT NULL AND f.capital_social > 0
  AND coalesce(c.flag_outlier_extremo, false) = false
  AND c.valor_final > (100.0 * f.capital_social)
WITH c.id AS id_contrato,
     e.id AS id_edital,
     f.nome AS nome_fornecedor,
     f.cnpj AS cnpj_fornecedor,
     f.capital_social AS capital_social,
     c.valor_final AS valor_contrato,
     round((c.valor_final / f.capital_social), 2) AS razao_contrato_capital,
     c.data_assinatura AS data_assinatura,
     elementId(c) AS id_no_contrato,
     elementId(f) AS id_no_fornecedor,
     elementId(e) AS id_no_edital
WHERE ($min_value IS NULL OR valor_contrato >= $min_value)
  AND ($max_value IS NULL OR valor_contrato <= $max_value)
  AND ($ano IS NULL OR substring(data_assinatura, 0, 4) = toString($ano))
RETURN id_contrato, id_edital, nome_fornecedor, cnpj_fornecedor, capital_social, valor_contrato, razao_contrato_capital, data_assinatura, id_no_contrato, id_no_fornecedor, id_no_edital
ORDER BY razao_contrato_capital DESC
SKIP $offset
LIMIT $limit
