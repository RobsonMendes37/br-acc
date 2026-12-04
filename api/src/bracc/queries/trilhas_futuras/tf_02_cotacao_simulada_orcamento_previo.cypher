// ==============================================================================
// TCC BR-ACC | Trilha Futura TF-02 — Cotação Simulada na Pesquisa Prévia de Preços
// Terminologia Jurídica: Lei 14.133/21 Art. 23 § 1º • Código Penal Art. 337-F • Orçamento Simulado
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 23, § 1º (Pesquisa de preços idônea) e Art. 14, IV; Código Penal, Art. 337-F.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/decreto-lei/del2848compilado.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.798/2024-Plenário e Acórdão TCU nº 80/2020-Plenário: Conluio societário ou vínculos ocultos entre fornecedor vencedor e empresas consultadas na pesquisa prévia maculam o orçamento estimado.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-173170
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-83774
// Descrição Operacional do Filtro: Cruza empresas que enviaram cotação na fase preparatória com vencedores que compartilham sócios em comum (prevalência CGU 16,0%; requer ingestão de cotações ETP/PNCP).
// ==============================================================================
MATCH (vencedor:Fornecedor)-[:ENVIOU_PROPOSTA {vencedor: true}]->(e:Edital)<-[cot:ENVIOU_COTACAO_PREVIA]-(cotado:Fornecedor)
OPTIONAL MATCH (vencedor)<-[:SOCIO_DE]-(p:Person)-[:SOCIO_DE]->(cotado)
WITH e, vencedor, cotado, cot, collect(DISTINCT p.name) AS socios_comuns
WHERE size(socios_comuns) > 0
   OR (cotado.cep IS NOT NULL AND cotado.cep = vencedor.cep AND cotado.logradouro = vencedor.logradouro)
   OR cotado.cnpj = vencedor.cnpj
   OR cotado.situacao_cadastral IN ['INAPTA', 'BAIXADA', 'SUSPENSA']
RETURN e.id AS id_edital,
       vencedor.cnpj AS cnpj_vencedor,
       vencedor.nome AS nome_vencedor,
       cotado.cnpj AS cnpj_cotacao_simulada,
       cotado.nome AS nome_cotacao_simulada,
       cotado.situacao_cadastral AS situacao_cotado,
       socios_comuns,
       cot.valor_cotado AS valor_cotado
ORDER BY cot.valor_cotado DESC
SKIP $offset
LIMIT $limit;
