// ==============================================================================
// TCC BR-ACC | Trilha Futura TF-07 — Subcontratação Integral ou Quarteirização para Impedida
// Terminologia Jurídica: Lei 14.133/21 Art. 122 § 3º • Subcontratação Irregular
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 122, caput e § 3º (Limites à subcontratação e vedação de vínculo/impedimento).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.334/2024-Plenário e Acórdão TCU nº 1.793/2011-Plenário: A subcontratação total ou em favor de empresa sancionada/inidônea desnatura o contrato e evidencia burla à licitação.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-170344
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-28922
// Descrição Operacional do Filtro: Detecta repasse financeiro >= 50% para subcontratada ou execução indireta por empresa sancionada (prevalência CGU 3,8%; requer ETL NF-e interempresarial).
// ==============================================================================
MATCH (contratada:Fornecedor)-[:ASSINOU]->(c:Contrato)
MATCH (contratada)-[sub:SUBCONTRATOU]->(executora:Fornecedor)
OPTIONAL MATCH (executora)-[:POSSUI_SANCAO|POSSUI_SANCAO_CNEP]->(s)
WHERE sub.valor_repassado >= c.valor_final * 0.50 OR s IS NOT NULL
RETURN c.id AS id_contrato,
       contratada.cnpj AS cnpj_contratada,
       contratada.nome AS nome_contratada,
       executora.cnpj AS cnpj_subcontratada,
       executora.nome AS nome_subcontratada,
       sub.valor_repassado AS valor_subcontratado,
       c.valor_final AS valor_contrato,
       count(DISTINCT s) > 0 AS subcontratada_sancionada
ORDER BY valor_subcontratado DESC
SKIP $offset
LIMIT $limit;
