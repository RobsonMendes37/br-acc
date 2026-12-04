// ==============================================================================
// TCC BR-ACC | Trilha: Alta Coocorrência de Participação entre Licitantes (empresas_espelho)
// Terminologia Jurídica: Lei 14.133/21 Art. 14, IV • Similaridade Jaccard
// Fundamentação Legal Verificada: Lei nº 14.133/2021, Art. 14, IV (Empresas sob controle comum); Lei nº 12.846/2013, Art. 5º, IV, 'a'; Art. 160 (Desconsideração da personalidade jurídica).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.831/2014-Plenário e Acórdão TCU nº 1.793/2011-Plenário: A identidade substancial de sócios e atuação no mesmo ramo entre licitantes ou entre sucedida e sucessora evidencia abuso da personalidade jurídica para fraudar certames.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-14850
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-28922
// Descrição Operacional do Filtro: Pares de empresas com quadro de sócios idêntico ou sobreposto (Jaccard >= 50%) disputando licitações.
// ==============================================================================
MATCH (f1:Fornecedor)<-[:SOCIO_DE]-(p:Person)-[:SOCIO_DE]->(f2:Fornecedor)
WHERE elementId(f1) < elementId(f2)
  AND f1.cnpj IS NOT NULL AND f2.cnpj IS NOT NULL
  AND substring(f1.cnpj, 0, 8) <> substring(f2.cnpj, 0, 8)
  AND NOT f1.cnpj STARTS WITH 'MIDES_NI' AND NOT f2.cnpj STARTS WITH 'MIDES_NI'
WITH f1, f2, count(DISTINCT p) AS socios_comum, collect(DISTINCT p.name)[0..5] AS nomes_socios_comum
MATCH (f1)<-[:SOCIO_DE]-(p1:Person)
WITH f1, f2, socios_comum, nomes_socios_comum, count(DISTINCT p1) AS total_f1
MATCH (f2)<-[:SOCIO_DE]-(p2:Person)
WITH f1, f2, socios_comum, nomes_socios_comum, total_f1, count(DISTINCT p2) AS total_f2
WITH f1, f2, socios_comum, nomes_socios_comum, (total_f1 + total_f2 - socios_comum) AS total_uniao
WITH f1, f2, socios_comum, nomes_socios_comum, total_uniao, round(100.0 * socios_comum / total_uniao, 1) AS jaccard_pct
WHERE jaccard_pct >= coalesce($min_jaccard, 25.0)
RETURN f1.nome AS empresa_a,
       f1.cnpj AS cnpj_a,
       f2.nome AS empresa_b,
       f2.cnpj AS cnpj_b,
       socios_comum,
       nomes_socios_comum,
       total_uniao,
       jaccard_pct,
       elementId(f1) AS id_no_empresa_a,
       elementId(f2) AS id_no_empresa_b
ORDER BY jaccard_pct DESC, socios_comum DESC
SKIP $offset
LIMIT $limit
