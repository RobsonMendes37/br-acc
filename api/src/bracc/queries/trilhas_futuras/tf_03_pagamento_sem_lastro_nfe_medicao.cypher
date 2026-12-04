// ==============================================================================
// TCC BR-ACC | Trilha Futura TF-03 — Pagamento sem Lastro em Nota Fiscal ou Medição
// Terminologia Jurídica: Lei 4.320/64 Arts. 62-63 • Lei 8.429/92 Art. 10 • Liquidação Irregular
// Fundamentação Legal Verificada: Lei nº 4.320/1964, Arts. 62 e 63 (Liquidação regular da despesa); Lei nº 8.429/1992, Art. 10 (Dano ao erário).
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l4320.htm
//   - Fonte oficial: https://www.planalto.gov.br/ccivil_03/leis/l8429.htm
// Jurisprudência / Referência Técnica Verificada: Acórdão TCU nº 1.488/2023-Plenário e Acórdão TCU nº 1.550/2025-2ª Câmara: O pagamento sem regular liquidação documental (NF-e e boletim de medição) enseja imputação de débito em TCE.
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-154462
//   - Fonte oficial: https://pesquisa.apps.tcu.gov.br/documento/jurisprudencia-selecionada/JURISPRUDENCIA-SELECIONADA-181089
// Descrição Operacional do Filtro: Identifica ordens bancárias sem notas fiscais eletrônicas vinculadas ou com divergência de lastro (prevalência CGU 18,8%; requer ETL SIAFI/SICONFI e NF-e).
// ==============================================================================
MATCH (f:Fornecedor)-[:ASSINOU]->(c:Contrato)<-[:RELATIVO_A]-(pag:PagamentoOB)
OPTIONAL MATCH (nf:NotaFiscal)-[:COMPROVA]->(pag)
WITH f, c, pag, count(nf) AS qtd_nfs, sum(coalesce(nf.valor_total, 0.0)) AS valor_nf
WHERE qtd_nfs = 0
   OR pag.valor_pago > valor_nf * 1.05
   OR (pag.data_pagamento < c.data_assinatura)
RETURN f.cnpj AS cnpj_fornecedor,
       coalesce(f.nome, f.razao_social) AS nome_fornecedor,
       c.id AS id_contrato,
       pag.numero_ob AS ordem_bancaria,
       pag.valor_pago AS valor_pago,
       valor_nf AS valor_comprovado_nfe,
       round(pag.valor_pago - valor_nf, 2) AS valor_sem_lastro
ORDER BY valor_sem_lastro DESC
SKIP $offset
LIMIT $limit;
