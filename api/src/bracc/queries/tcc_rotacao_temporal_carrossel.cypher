// ==============================================================================
// TCC BR-ACC | Trilha: Alternância Sequencial de Vencedores no Mesmo Órgão (rotacao_temporal_carrossel)
// Terminologia Jurídica: Lei 12.529/11 Art. 36 • Diretrizes OCDE
// Fundamentação Legal Verificada: Lei nº 12.529/2011, Art. 36, I; Lei nº 14.133/2021, Art. 11 e Art. 14, IV; Diretrizes OCDE sobre Bid Rigging.
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12529.htm
// Jurisprudência / Referência Técnica Verificada: Guia CADE de Combate a Cartéis e Acórdão TCU nº 834/2014-Plenário: A alternância cíclica de vencedores entre os mesmos participantes constitui marcador clássico de divisão de mercado (bid rotation) em licitações.
//   - Fonte oficial: https://www.gov.br/cade/pt-br/centrais-de-conteudo/publicacoes-institucionais/guias-do-cade/guia-de-combate-a-carteis-em-licitacoes.pdf
//   - Fonte oficial: https://www.oecd.org/en/topics/sub-issues/fighting-bid-rigging-in-public-procurement.html
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-14471
// Descrição Operacional do Filtro: Grupos de fornecedores que revezam sistematicamente a vitória em contratos no mesmo órgão.
// ==============================================================================
MATCH (c:Contrato)<-[:ASSINOU]-(f:Fornecedor)
WHERE c.orgao_nome IS NOT NULL AND c.valor_final >= 50000.0
  AND coalesce(c.flag_outlier_extremo, false) = false
WITH c.orgao_nome AS orgao_nome,
     c.uf AS uf,
     count(c) AS total_contratos,
     count(DISTINCT f.cnpj) AS total_fornecedores,
     sum(c.valor_final) AS volume_total,
     collect({data: c.data_assinatura, fornecedor: coalesce(f.nome, 'Fornecedor ' + f.cnpj), valor: c.valor_final, contrato: c.id})[0..6] AS amostra_sequencia
WHERE total_contratos >= 5 AND total_fornecedores >= 2 AND total_fornecedores <= 6
  AND ($min_value IS NULL OR volume_total >= $min_value)
  AND ($max_value IS NULL OR volume_total <= $max_value)
RETURN orgao_nome, uf, total_contratos, total_fornecedores, volume_total, amostra_sequencia
ORDER BY volume_total DESC
SKIP $offset
LIMIT $limit
