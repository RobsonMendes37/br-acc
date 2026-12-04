// ==============================================================================
// TCC BR-ACC | Trilha Futura TF-08 — Nepotismo e Conflito com Gestores Municipais / Dirigentes de OSCs
// Terminologia Jurídica: Súmula Vinculante STF nº 13 • Lei 13.019/14 • CF/88 Art. 37
// Fundamentação Legal Verificada: Súmula Vinculante STF nº 13; CF/88, Art. 37, caput (Moralidade e Impessoalidade); Lei nº 13.019/2014, Art. 39 (MROSC).
//   - Fonte oficial: https://portal.stf.jus.br/jurisprudencia/sumariosumulas.asp?base=26&sumula=1227
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2014/lei/l13019.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.409/2020-Plenário e Súmula Vinculante STF nº 13: Vínculos familiares entre gestores municipais e sócios de fornecedores ou dirigentes de OSCs violam a impessoalidade e exigem apuração.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-92814
//   - Fonte oficial: https://portal.stf.jus.br/jurisprudencia/sumariosumulas.asp?base=26&sumula=1227
// Descrição Operacional do Filtro: Cruza agentes públicos municipais com sócios ou dirigentes de OSCs por CPF mascarado ou sobrenome e domicílio (prevalência CGU 6,9%; requer SAGRES/TCE e MROSC).
// ==============================================================================
MATCH (gestor:AgentePublicoMunicipal)-[:EXERCE_CARGO_EM]->(m:Municipio)-[:PUBLICOU_CONTRATO]->(mc:MunicipalContract)<-[:ASSINOU_MUNICIPAL]-(f:Fornecedor)
MATCH (f)<-[:SOCIO_DE|DIRIGENTE_DE]-(socio:Person)
WHERE gestor.cpf_mascarado = socio.cpf_mascarado
   OR (gestor.sobrenome_familiar = socio.sobrenome_familiar AND gestor.cep_residencial = socio.cep_residencial)
RETURN m.nome_upper AS municipio,
       gestor.nome AS nome_gestor_municipal,
       gestor.cargo AS cargo_gestor,
       socio.nome AS socio_ou_dirigente,
       f.cnpj AS cnpj_entidade_ou_empresa,
       f.nome AS nome_entidade_ou_empresa,
       mc.valor_final AS valor_contratado
ORDER BY mc.valor_final DESC
SKIP $offset
LIMIT $limit;
