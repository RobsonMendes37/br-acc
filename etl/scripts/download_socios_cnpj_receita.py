#!/usr/bin/env python3
"""Script de Enriquecimento de CNPJ, Sócios (QSA) e Endereço via API Aberta (Receita Federal / BrasilAPI).

Parte do pipeline ETL do BR-ACC para auditoria contínua e análise em grafos.
Consulta dados cadastrais de Fornecedores cadastrados no Neo4j, extraindo:
- Sócios e Administradores (QSA) -> Nós (:Person) e relações [:SOCIO_DE]
- Capital Social, CNAE, Data de Abertura, Situação Cadastral
- Endereço completo (Logradouro, Município, UF, CEP) para detecção de endereços compartilhados

Recursos operacionais:
- Suporte a 'resume' automático (lê registros já salvos em JSONL para pular).
- Resiliência a rate limit (HTTP 429) com backoff exponencial adaptativo.
- Controle de concorrência com semáforo assíncrono.
- Ingestão atômica em lotes (batch) no Neo4j.

Uso:
    uv run python etl/scripts/download_socios_cnpj_receita.py --limit 100
    uv run python etl/scripts/download_socios_cnpj_receita.py --carregar-neo4j
    uv run python etl/scripts/download_socios_cnpj_receita.py --apenas-carga-neo4j
"""

import argparse
import asyncio
import json
import logging
import os
import random
from pathlib import Path
from typing import Any

import httpx
from neo4j import AsyncGraphDatabase

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("etl_socios_cnpj")

DEFAULT_OUTPUT_FILE = Path("etl/data/fornecedores_qsa_enriquecido.jsonl")
FALLBACK_OUTPUT_FILE = Path("RobsonTCC/data/fornecedores_qsa_enriquecido.jsonl")

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "changeme")

CONCURRENCY_LIMIT = 4  # Conservador para respeitar rate limits públicos
TIMEOUT_SECONDS = 15.0


def resolve_output_file() -> Path:
    if DEFAULT_OUTPUT_FILE.parent.exists() or not FALLBACK_OUTPUT_FILE.exists():
        DEFAULT_OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
        return DEFAULT_OUTPUT_FILE
    return FALLBACK_OUTPUT_FILE


async def get_target_cnpjs(limit: int | None = None) -> list[dict[str, str]]:
    """Extrai do Neo4j os CNPJs únicos de fornecedores com contratos cadastrados."""
    logger.info("Conectando ao Neo4j para listar CNPJs dos fornecedores...")
    driver = AsyncGraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    async with driver.session() as session:
        query = """
            MATCH (f:Fornecedor)
            WHERE f.cnpj IS NOT NULL AND trim(f.cnpj) <> ''
            RETURN DISTINCT f.cnpj as cnpj, f.nome as nome
        """
        if limit:
            query += f" LIMIT {limit}"
        res = await session.run(query)
        records = await res.data()
    await driver.close()
    logger.info(f"Total de fornecedores encontrados no grafo: {len(records):,}")
    return records


def load_processed_cnpjs(target_file: Path) -> set[str]:
    """Carrega CNPJs já baixados para permitir retomada (resume)."""
    processed = set()
    # Verifica tanto o arquivo atual quanto o fallback se existir
    for candidate in [target_file, FALLBACK_OUTPUT_FILE, DEFAULT_OUTPUT_FILE]:
        if candidate.exists():
            with open(candidate, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        data = json.loads(line)
                        c = data.get("cnpj_limpo")
                        if c:
                            processed.add(c)
                    except Exception:
                        continue
    logger.info(f"CNPJs já processados anteriormente (cache): {len(processed):,}")
    return processed


async def fetch_cnpj_qsa(
    client: httpx.AsyncClient,
    semaphore: asyncio.Semaphore,
    cnpj_raw: str,
    nome_fornecedor: str,
) -> dict[str, Any] | None:
    """Consulta dados cadastrais e QSA de um CNPJ na API alternativa aberta com backoff adaptativo."""
    cnpj_limpo = "".join(filter(str.isdigit, cnpj_raw))
    if len(cnpj_limpo) != 14:
        return None

    url = f"https://brasilapi.com.br/api/cnpj/v1/{cnpj_limpo}"

    async with semaphore:
        for attempt in range(1, 5):
            try:
                resp = await client.get(url)
                if resp.status_code == 200:
                    data = resp.json()
                    return {
                        "cnpj_original": cnpj_raw,
                        "cnpj_limpo": cnpj_limpo,
                        "razao_social": data.get("razao_social") or nome_fornecedor,
                        "nome_fantasia": data.get("nome_fantasia"),
                        "capital_social": data.get("capital_social", 0.0),
                        "data_inicio_atividade": data.get("data_inicio_atividade"),
                        "situacao_cadastral": data.get("descricao_situacao_cadastral"),
                        "cnae_principal": data.get("cnae_fiscal"),
                        "cnae_descricao": data.get("cnae_fiscal_descricao"),
                        "cnaes_secundarios": [
                            c.get("codigo") for c in data.get("cnaes_secundarios", [])
                        ],
                        "uf": data.get("uf"),
                        "municipio": data.get("municipio"),
                        "logradouro": data.get("logradouro"),
                        "numero": data.get("numero"),
                        "cep": data.get("cep"),
                        "socios": data.get("qsa", []),
                    }
                elif resp.status_code in (400, 404):
                    return {
                        "cnpj_original": cnpj_raw,
                        "cnpj_limpo": cnpj_limpo,
                        "razao_social": nome_fornecedor,
                        "nao_encontrado": True,
                    }
                elif resp.status_code == 429:
                    # Backoff exponencial com jitter
                    backoff = (2 ** attempt) + random.uniform(0.5, 1.5)
                    logger.warning(
                        f"Rate limit (429) no CNPJ {cnpj_limpo} (tentativa {attempt}/4). "
                        f"Aguardando {backoff:.1f}s..."
                    )
                    await asyncio.sleep(backoff)
                else:
                    await asyncio.sleep(1.0)
            except Exception as e:
                if attempt == 4:
                    logger.debug(f"Falha ao consultar CNPJ {cnpj_limpo}: {e}")
                await asyncio.sleep(1.5)
    return None


async def process_all_suppliers(
    limit: int | None = None,
    carregar_neo4j: bool = False,
    apenas_carga: bool = False,
):
    """Executa o pipeline completo de enriquecimento dos fornecedores."""
    output_file = resolve_output_file()

    if not apenas_carga:
        all_suppliers = await get_target_cnpjs(limit=limit)
        processed_cnpjs = load_processed_cnpjs(output_file)

        pending = [
            s for s in all_suppliers
            if "".join(filter(str.isdigit, s["cnpj"])) not in processed_cnpjs
        ]
        logger.info(f"Fornecedores pendentes de consulta: {len(pending):,}")

        if not pending:
            logger.info("Todos os fornecedores selecionados já foram enriquecidos.")
        else:
            semaphore = asyncio.Semaphore(CONCURRENCY_LIMIT)
            limits = httpx.Limits(max_keepalive_connections=8, max_connections=16)
            async with httpx.AsyncClient(limits=limits, timeout=TIMEOUT_SECONDS) as client:
                batch_size = 40
                for i in range(0, len(pending), batch_size):
                    batch = pending[i : i + batch_size]
                    tasks = [
                        fetch_cnpj_qsa(client, semaphore, s["cnpj"], s["nome"])
                        for s in batch
                    ]
                    results = await asyncio.gather(*tasks)

                    with open(output_file, "a", encoding="utf-8") as f:
                        for res in results:
                            if res:
                                f.write(json.dumps(res, ensure_ascii=False) + "\n")

                    completed = min(i + batch_size, len(pending))
                    logger.info(
                        f"Progresso: {completed}/{len(pending)} "
                        f"({completed / len(pending) * 100:.1f}%) salvos em {output_file.name}"
                    )
                    await asyncio.sleep(0.3)

    if carregar_neo4j or apenas_carga:
        await inject_into_neo4j(output_file)


async def inject_into_neo4j(source_file: Path | None = None):
    """Injeta os dados de Sócios, Capital Social, Data de Abertura, Endereço e CNAE no Neo4j."""
    file_to_load = source_file or resolve_output_file()
    if not file_to_load.exists() and FALLBACK_OUTPUT_FILE.exists():
        file_to_load = FALLBACK_OUTPUT_FILE

    if not file_to_load.exists():
        logger.error(f"Arquivo {file_to_load} não existe para carga.")
        return

    logger.info(f"Iniciando ingestão no Neo4j a partir de {file_to_load}...")
    driver = AsyncGraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

    total_linhas = 0
    total_socios = 0
    async with driver.session() as session:
        with open(file_to_load, "r", encoding="utf-8") as f:
            batch = []
            for line in f:
                try:
                    item = json.loads(line)
                except Exception:
                    continue
                if not item.get("nao_encontrado"):
                    batch.append(item)
                    if len(batch) >= 100:
                        total_socios += await _flush_batch(session, batch)
                        total_linhas += len(batch)
                        batch = []
                        logger.info(f"Ingeridos {total_linhas} fornecedores no Neo4j...")
            if batch:
                total_socios += await _flush_batch(session, batch)
                total_linhas += len(batch)

    await driver.close()
    logger.info(
        f"Carga no Neo4j concluída! {total_linhas} fornecedores atualizados e "
        f"{total_socios} relações de sócios [:SOCIO_DE] geradas/atualizadas."
    )


async def _flush_batch(session, batch: list[dict[str, Any]]) -> int:
    query = """
    UNWIND $batch AS row
    MATCH (f:Fornecedor {cnpj: row.cnpj_original})
    SET f.capital_social = toFloat(row.capital_social),
        f.data_abertura = row.data_inicio_atividade,
        f.cnae_principal = toString(row.cnae_principal),
        f.cnae_descricao = row.cnae_descricao,
        f.situacao_cadastral = row.situacao_cadastral,
        f.logradouro = row.logradouro,
        f.municipio = row.municipio,
        f.uf = row.uf,
        f.cep = row.cep
    WITH f, row
    UNWIND row.socios AS s
    WITH f, s WHERE s.nome_socio IS NOT NULL AND trim(s.nome_socio) <> ''
    MERGE (p:Person {
        doc_key: trim(s.nome_socio) + '_' + coalesce(s.cnpj_cpf_do_socio, '')
    })
    ON CREATE SET p.name = s.nome_socio,
                  p.cpf_mascarado = s.cnpj_cpf_do_socio
    MERGE (p)-[r:SOCIO_DE]->(f)
    SET r.qualificacao = s.qualificacao_socio,
        r.data_entrada = s.data_entrada_sociedade
    RETURN count(r) as total_soc
    """
    res = await session.run(query, {"batch": batch})
    rec = await res.single()
    return rec["total_soc"] if rec else 0


def main():
    parser = argparse.ArgumentParser(
        description="ETL BR-ACC: Enriquecimento de CNPJ/Sócios e Endereço via Receita Federal"
    )
    parser.add_argument("--limit", type=int, default=None, help="Limite de CNPJs a consultar")
    parser.add_argument("--carregar-neo4j", action="store_true", help="Após baixar, carrega no Neo4j")
    parser.add_argument("--apenas-carga-neo4j", action="store_true", help="Apenas carrega o arquivo JSONL existente no Neo4j")
    args = parser.parse_args()

    asyncio.run(
        process_all_suppliers(
            limit=args.limit,
            carregar_neo4j=args.carregar_neo4j,
            apenas_carga=args.apenas_carga_neo4j,
        )
    )


if __name__ == "__main__":
    main()
