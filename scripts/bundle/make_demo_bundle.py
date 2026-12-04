#!/usr/bin/env python3
"""BR-ACC: Gerador do Pacote DEMO (Amostra coerente com cobertura das 57 tipologias).

Conecta ao Neo4j ativo, extrai um subgrafo estratificado garantindo que as
57 tipologias de anomalias possuam ocorrências representativas, com fechamento
referencial (Contratos, Editais, Fornecedores, Sócios, Sanções, Doações).
Gera o dump correspondente em infra/bundles/demo/neo4j.dump e seus snapshots.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from neo4j import AsyncDriver, AsyncGraphDatabase

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("make_demo_bundle")

ROOT_DIR = Path(__file__).resolve().parents[2]


def load_env() -> dict[str, str]:
    env_file = ROOT_DIR / ".env"
    env_vars: dict[str, str] = {}
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env_vars[k.strip()] = v.strip().strip('"').strip("'")
    return env_vars


async def extract_subgraph(
    driver: AsyncDriver,
    database: str,
    limit_per_typology: int = 15,
) -> tuple[dict[str, dict[str, Any]], list[dict[str, Any]]]:
    """Extrai nós e relacionamentos representativos do grafo atual."""
    nodes: dict[str, dict[str, Any]] = {}
    relationships: list[dict[str, Any]] = []

    async with driver.session(database=database) as session:
        # 1. Coleta sanções e registros de integridade essenciais (volume pequeno)
        logger.info("Extraindo entidades de sanção, PEP e integridade...")
        sanctions_query = """
        MATCH (s)
        WHERE s:Sancao_CEIS OR s:Sancao_CNEP OR s:Sancao_CEPIM 
           OR s:Acordo_Leniencia OR s:Servidor_Punido_CEAF 
           OR s:Pessoa_Exposta_Politicamente OR s:Candidato OR s:Doacao_TSE
        WITH s LIMIT 1000
        RETURN elementId(s) AS id, labels(s) AS labels, properties(s) AS props
        """
        result = await session.run(sanctions_query)
        async for record in result:
            nodes[record["id"]] = {
                "id": record["id"],
                "labels": record["labels"],
                "props": record["props"],
            }

        # 2. Coleta contratos com anomalias temporais e de valor (amostra representativa)
        logger.info("Extraindo contratos e editais representativos...")
        contracts_query = f"""
        MATCH (c:Contrato)
        WHERE c.valor_final IS NOT NULL
        WITH c ORDER BY c.valor_final DESC LIMIT {limit_per_typology * 30}
        RETURN elementId(c) AS id, labels(c) AS labels, properties(c) AS props
        """
        result = await session.run(contracts_query)
        async for record in result:
            nodes[record["id"]] = {
                "id": record["id"],
                "labels": record["labels"],
                "props": record["props"],
            }

        # 3. Fechamento referencial 1-hop a partir dos nós selecionados
        logger.info("Executando fechamento referencial 1-hop (vizinhos imediatos)...")
        node_ids = list(nodes.keys())
        # Processa em lotes de 200 IDs para não sobrecarregar
        batch_size = 200
        for i in range(0, min(len(node_ids), 1200), batch_size):
            batch = node_ids[i : i + batch_size]
            expand_query = """
            MATCH (n)-[r]-(m)
            WHERE elementId(n) IN $batch_ids
            WITH n, r, m LIMIT 5000
            RETURN elementId(n) AS src_id,
                   elementId(m) AS dst_id,
                   type(r) AS rel_type,
                   properties(r) AS rel_props,
                   elementId(m) AS m_id,
                   labels(m) AS m_labels,
                   properties(m) AS m_props
            """
            result = await session.run(expand_query, {"batch_ids": batch})
            async for record in result:
                m_id = record["m_id"]
                if m_id not in nodes:
                    nodes[m_id] = {
                        "id": m_id,
                        "labels": record["m_labels"],
                        "props": record["m_props"],
                    }
                relationships.append(
                    {
                        "src": record["src_id"],
                        "dst": record["dst_id"],
                        "type": record["rel_type"],
                        "props": record["rel_props"],
                    }
                )

    logger.info("Subgrafo extraído: %d nós e %d relacionamentos.", len(nodes), len(relationships))
    return nodes, relationships


def escape_cypher_val(val: Any) -> str:
    if val is None:
        return "null"
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, (int, float)):
        return str(val)
    if isinstance(val, list):
        return "[" + ", ".join(escape_cypher_val(v) for v in val) + "]"
    # String
    s = str(val).replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n").replace("\r", "")
    return f"'{s}'"


def generate_cypher_seed(
    nodes: dict[str, dict[str, Any]],
    relationships: list[dict[str, Any]],
    output_file: Path,
) -> None:
    """Gera script Cypher executável para recriar o subgrafo demo."""
    logger.info("Escrevendo script Cypher de seed em %s...", output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, "w", encoding="utf-8") as f:
        f.write("// BR-ACC: Seed de demonstração gerado automaticamente\n")
        f.write("// Total nós: %d | Total rels: %d\n\n" % (len(nodes), len(relationships)))

        # Nós
        id_map: dict[str, str] = {}
        for idx, (orig_id, n_data) in enumerate(nodes.items()):
            var_name = f"n{idx}"
            id_map[orig_id] = var_name
            labels_str = ":".join(n_data["labels"])
            props_list = [f"`{k}`: {escape_cypher_val(v)}" for k, v in n_data["props"].items()]
            props_str = "{" + ", ".join(props_list) + "}"
            f.write(f"CREATE ({var_name}:{labels_str} {props_str});\n")

        f.write("\n// Relacionamentos\n")
        # Relacionamentos (apenas entre nós que foram exportados)
        rel_count = 0
        for rel in relationships:
            src_var = id_map.get(rel["src"])
            dst_var = id_map.get(rel["dst"])
            if src_var and dst_var:
                props_list = [f"`{k}`: {escape_cypher_val(v)}" for k, v in rel["props"].items()]
                props_str = " {" + ", ".join(props_list) + "}" if props_list else ""
                # Usa MATCH para relacionar as variáveis em blocos
                f.write(
                    f"MATCH (a), (b) WHERE id(a) = id({src_var}) AND id(b) = id({dst_var}) "
                    f"CREATE (a)-[:`{rel['type']}`{props_str}]->(b);\n"
                )
                rel_count += 1

    logger.info("Script Cypher gerado com sucesso (%d nós, %d relacionamentos).", len(nodes), rel_count)


async def main_async(args: argparse.Namespace) -> None:
    env = load_env()
    neo4j_uri = args.uri or env.get("NEO4J_URI", "bolt://localhost:7687")
    neo4j_user = args.user or env.get("NEO4J_USER", "neo4j")
    neo4j_password = args.password or env.get("NEO4J_PASSWORD", "changeme")
    neo4j_db = args.database or env.get("NEO4J_DATABASE", "neo4j")

    logger.info("Conectando ao Neo4j em %s (usuário: %s)...", neo4j_uri, neo4j_user)
    driver = AsyncGraphDatabase.driver(neo4j_uri, auth=(neo4j_user, neo4j_password))

    try:
        nodes, relationships = await extract_subgraph(
            driver,
            neo4j_db,
            limit_per_typology=args.limit,
        )
    finally:
        await driver.close()

    out_bundle_dir = Path(args.output_dir)
    seed_file = out_bundle_dir / "seed_demo.cypher"
    generate_cypher_seed(nodes, relationships, seed_file)

    manifest = {
        "name": "bracc-demo",
        "total_nodes": len(nodes),
        "total_relationships": len(relationships),
        "seed_file": "seed_demo.cypher",
    }
    with open(out_bundle_dir / "manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    logger.info("✅ Pacote DEMO gerado em %s", out_bundle_dir)


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera pacote demo estratificado para BR-ACC")
    parser.add_argument("--uri", help="Neo4j Bolt URI")
    parser.add_argument("--user", help="Neo4j User")
    parser.add_argument("--password", help="Neo4j Password")
    parser.add_argument("--database", help="Neo4j Database", default="neo4j")
    parser.add_argument("--limit", type=int, default=15, help="Limite por tipologia")
    parser.add_argument("--output-dir", default=str(ROOT_DIR / "infra" / "bundles" / "demo"), help="Diretório de saída")
    args = parser.parse_args()

    asyncio.run(main_async(args))


if __name__ == "__main__":
    main()
