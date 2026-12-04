import asyncio
import hashlib
import json
import logging
import os
import re
import time
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Literal

from neo4j import AsyncDriver, AsyncGraphDatabase, AsyncSession

import bracc.dependencies as deps
from bracc.config import settings
from bracc.services.neo4j_service import CypherLoader, QUERIES_DIR
from bracc.services.tcc_query_service import execute_filtered_tcc_query

logger = logging.getLogger(__name__)


@asynccontextmanager
async def get_direct_session() -> AsyncGenerator[AsyncSession, None]:
    """Obtém sessão do Neo4j de forma segura reutilizando driver do app ou criando conexão dedicada."""
    driver: AsyncDriver | None = deps._driver
    created_own = False
    if driver is None:
        driver = AsyncGraphDatabase.driver(
            settings.neo4j_uri,
            auth=(settings.neo4j_user, settings.neo4j_password),
            max_connection_pool_size=10,
            connection_acquisition_timeout=10,
        )
        created_own = True
    try:
        async with driver.session(database=settings.neo4j_database) as session:
            yield session
    finally:
        if created_own and driver is not None:
            await driver.close()


# Diretório base para snapshots
def get_snapshots_dir() -> Path:
    # No container docker: /app/data/snapshots
    docker_dir = Path("/app/data/snapshots")
    if docker_dir.parent.exists():
        docker_dir.mkdir(parents=True, exist_ok=True)
        return docker_dir
    # Local fallback
    api_root = Path(__file__).resolve().parents[3]
    local_dir = api_root / "data" / "snapshots"
    local_dir.mkdir(parents=True, exist_ok=True)
    return local_dir


CATEGORY_QUERY_MAP: dict[str, str] = {
    "cronologia": "tcc_cronologia_reversa",
    "relampago": "tcc_edital_relampago",
    "publicacao_fim_de_semana": "tcc_publicacao_fim_de_semana",
    "vigencia_retroativa": "tcc_vigencia_retroativa",
    "vigencia": "tcc_vigencia_excessiva",
    "inidoneidade": "tcc_inidoneidade",
    "sancao_cnep": "tcc_sancao_cnep",
    "sancao_cepim": "tcc_sancao_cepim",
    "acordo_leniencia": "tcc_acordo_leniencia",
    "pep_socio_contratado": "tcc_pep_socio_contratado",
    "servidor_punido_socio": "tcc_servidor_punido_socio",
    "doacao_eleitoral": "tcc_doacao_eleitoral",
    "conluio_societario": "tcc_conluio_societario",
    "empresa_bebe": "tcc_empresa_bebe",
    "capital_irrisorio": "tcc_capital_irrisorio",
    "endereco_compartilhado": "tcc_endereco_compartilhado",
    "dependencia": "tcc_dependencia_municipal",
    "concentracao": "tcc_concentracao_mercado",
    "sobrepreco": "tcc_sobrepreco",
    "estouro_aditivos": "tcc_estouro_aditivos",
    "aditivo_precoce": "tcc_aditivo_precoce",
    "jogo_planilha_aditivos": "tcc_aditivo_supressao_jogo_planilha",
    "objeto_generico": "tcc_objeto_generico",
    "modalidade": "tcc_fuga_modalidade",
    "fracionamento": "tcc_fracionamento_despesa",
    "recorrencia": "tcc_recorrencia_fornecedor_dispensa",
    "emergencia": "tcc_emergencia_calamidade",
    "inexigibilidade": "tcc_inexigibilidade_indevida",
    "doador_dispensa": "tcc_doador_dispensa",
    "concentracao_orgao_fornecedor": "tcc_concentracao_orgao_fornecedor",
    "carona_srp": "tcc_carona_ata_registro_precos",
    "licitante_unico": "tcc_licitante_unico",
    "cover_bidding": "tcc_cover_bidding",
    "proposta_limite_sem_desconto": "tcc_proposta_limite_sem_desconto",
    "desclassificacao_menor_preco": "tcc_desclassificacao_menor_preco",
    "lances_padronizados": "tcc_lances_padronizados",
    "triangulacao_emendas": "tcc_triangulacao_emendas",
    "homologacao_sem_contrato": "tcc_homologacao_sem_contrato",
    "candidato_socio_contratado": "tcc_candidato_socio_contratado",
    "socio_filiado_partido": "tcc_socio_filiado_partido",
    "triangulo_doador_contratado": "tcc_triangulo_doador_contratado",
    "outliers_preco_compras": "tcc_outliers_preco_contratos",
    "ciclos_financeiros": "tcc_ciclos_financeiros",
    "operador_central": "tcc_operador_central",
    "cartel_comunidades": "tcc_cartel_comunidades",
    "empresas_espelho": "tcc_empresas_espelho",
    "conflito_interesses_doacao": "tcc_conflito_interesses_doacao",
    "rotacao_temporal_carrossel": "tcc_rotacao_temporal_carrossel",
    "hiperconcentracao_orgao": "tcc_hiperconcentracao_orgao",
    "conluio_cla_familiar": "tcc_conluio_cla_familiar",
    "lei_benford_contratos": "tcc_lei_benford_contratos",
    "mei_acima_teto": "tcc_mei_acima_teto",
    "salto_quantico_contratos": "tcc_salto_quantico_contratos",
    "contrato_sem_edital_competitivo": "tcc_contrato_sem_edital_competitivo",
    "morosidade_julgamento": "tcc_morosidade_julgamento",
    "fracionamento_mesmo_dia": "tcc_fracionamento_mesmo_dia",
    "desconto_predatorio_inexequivel": "tcc_desconto_predatorio_inexequivel",
    "inexigibilidade_recorrente": "tcc_inexigibilidade_recorrente",
    "captura_orcamentaria": "tcc_captura_orcamentaria_orgao",
    "servidor_federal_socio": "tcc_servidor_federal_socio",
    "discrepancia_orcamento_municipal": "tcc_discrepancia_orcamento_municipal",
    "emenda_fornecedor_sancionado": "tcc_emenda_fornecedor_sancionado",
    "conluio_propostas_socios_comuns": "tcc_conluio_propostas_socios_comuns",
    "servidor_contratado_proprio_orgao": "tcc_servidor_contratado_proprio_orgao",
    "autoridade_confianca_socia": "tcc_autoridade_confianca_socia",
    "servidor_laranja_baixa_renda": "tcc_servidor_laranja_baixa_renda",
    "servidor_afastado_contratado": "tcc_servidor_afastado_contratado",
    "servidor_afastado_atividade_empresarial": "tcc_servidor_afastado_atividade_empresarial",
    "conflito_lotacao_estrita_siape": "tcc_conflito_lotacao_estrita_siape",
    "servidor_funcao_confianca_fornecedor": "tcc_servidor_funcao_confianca_fornecedor",
    "servidor_gerencia_empresa": "tcc_servidor_gerencia_empresa",
    "pep_violacao_quarentena": "tcc_pep_violacao_quarentena",
    "candidato_contratou_fornecedor_campanha": "tcc_candidato_contratou_fornecedor_campanha",
    "fraude_beneficio_me_epp": "tcc_fraude_beneficio_me_epp",
    "capital_social_irrisorio_vultoso": "tcc_capital_social_irrisorio_vultoso",
    "incompatibilidade_cnae_objeto": "tcc_incompatibilidade_cnae_objeto",
    "distancia_geografica_pnae_perecivel": "tcc_distancia_geografica_pnae_perecivel",
    "desconto_predatorio_proposta_pncp": "tcc_desconto_predatorio_proposta_pncp",
    "colusao_cartel_cluster_louvain": "tcc_colusao_cartel_cluster_louvain",
    "triade_conluio_triangulo_licitatorio": "tcc_triade_conluio_triangulo_licitatorio",
    "operador_ponte_betweenness_centrality": "tcc_operador_ponte_betweenness_centrality",
    "estouro_aditivos_vultoso": "tcc_estouro_aditivos_vultoso",
    "fornecedor_situacao_inapta_baixada": "tcc_fornecedor_situacao_inapta_baixada",
    "atraso_publicacao_pncp": "tcc_atraso_publicacao_pncp",
    "vigencia_efemera_alto_valor": "tcc_vigencia_efemera_alto_valor",
    "servidor_baixa_renda_socio_milionario": "tcc_servidor_baixa_renda_socio_milionario",
    "licitante_unico_competitivo": "tcc_licitante_unico_competitivo",
    "cancelamento_concorrente_edital": "tcc_cancelamento_concorrente_edital",
    "co_vencedor_recorrente_competitivo": "tcc_co_vencedor_recorrente_competitivo",
    "proposta_no_teto_competitivo": "tcc_proposta_no_teto_competitivo",
}


@dataclass
class SnapshotJobStatus:
    running: bool = False
    progress: int = 0
    total: int = len(CATEGORY_QUERY_MAP)
    current_category: str | None = None
    percentage: float = 0.0
    started_at: str | None = None
    completed_at: str | None = None
    duration_sec: float | None = None
    error: str | None = None
    last_result: dict[str, Any] | None = None


# Estado do job em memória
_job_status = SnapshotJobStatus()
_job_lock = asyncio.Lock()


def compute_records_hash(records: list[dict[str, Any]]) -> str:
    """Calcula hash SHA-256 estável e canônico a partir dos registros ordenados."""
    if not records:
        return "sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"  # hash de vazio
    serialized_rows = [
        json.dumps(row, sort_keys=True, ensure_ascii=False)
        for row in records
    ]
    serialized_rows.sort()
    payload = "\n".join(serialized_rows).encode("utf-8")
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def compute_query_file_hash(query_name: str) -> str:
    """Calcula hash SHA-256 do arquivo Cypher para garantir reprodutibilidade metodológica."""
    path = QUERIES_DIR / f"{query_name}.cypher"
    if not path.exists():
        return "sha256:not_found"
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


async def get_query_total_count(
    session: AsyncSession,
    query_name: str,
    timeout: float = 45.0,
    **extra_params: Any,
) -> int:
    """Calcula a contagem real total de ocorrências de uma consulta no Neo4j sem limite (até 999.999+)."""
    raw_cypher = CypherLoader.load(query_name)
    base_cypher = re.split(r"\s+ORDER BY\s+", raw_cypher, flags=re.IGNORECASE)[0].strip()
    count_query = f"CALL {{\n{base_cypher}\n}}\nRETURN count(*) AS total_count"
    params = {
        "min_value": None,
        "max_value": None,
        "ano": None,
        "min_empresas": 2,
        "min_jaccard": 0.5,
        **extra_params,
    }
    result = await session.run(count_query, params, timeout=timeout)
    record = await result.single()
    if record and record.get("total_count") is not None:
        return int(record["total_count"])
    return 0


async def execute_single_category_snapshot(
    session: AsyncSession,
    cat_id: str,
    query_name: str,
    limit: int = 2500,
    timeout: float = 60.0,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Executa a query de uma tipologia sem travar o banco, com timeout seguro, medição e contagem real exata."""
    t0 = time.perf_counter()
    try:
        records = await execute_filtered_tcc_query(
            session,
            query_name,
            limit=limit,
            timeout=timeout,
            min_empresas=2,
            min_jaccard=0.5,
        )

        real_count = len(records)
        # Se os registros atingiram o limite da amostra, calcula a contagem real total irrestrita no grafo
        if len(records) >= limit:
            try:
                real_count = await get_query_total_count(session, query_name, timeout=35.0)
            except Exception as cnt_err:
                logger.warning("Falha ao calcular count real de %s: %s (mantendo %d)", query_name, cnt_err, len(records))
                real_count = len(records)

        duration = time.perf_counter() - t0
        rec_hash = compute_records_hash(records)
        query_hash = compute_query_file_hash(query_name)
        meta = {
            "query_name": query_name,
            "count": real_count,
            "sample_count": len(records),
            "hash_resultado": rec_hash,
            "hash_query": query_hash,
            "duracao_seg": round(duration, 3),
            "status": "ok",
            "erro": None,
        }
        return records, meta
    except Exception as e:
        duration = time.perf_counter() - t0
        logger.error("Erro ao gerar snapshot de %s (%s): %s", cat_id, query_name, e)
        meta = {
            "query_name": query_name,
            "count": 0,
            "sample_count": 0,
            "hash_resultado": "sha256:error",
            "hash_query": compute_query_file_hash(query_name),
            "duracao_seg": round(duration, 3),
            "status": "erro",
            "erro": str(e),
        }
        return [], meta


def get_job_status() -> dict[str, Any]:
    """Retorna o status atual do job em background."""
    return asdict(_job_status)


def get_snapshot_manifest(version: Literal["atual", "hist_1", "hist_2"] = "atual") -> dict[str, Any] | None:
    """Lê o manifest da versão especificada."""
    base_dir = get_snapshots_dir()
    manifest_path = base_dir / version / "manifest.json"
    if not manifest_path.exists():
        return None
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else None
    except Exception as e:
        logger.error("Erro ao ler manifest de %s: %s", version, e)
        return None


def get_snapshot_summary() -> dict[str, Any]:
    """Retorna o resumo compilado de contagens, flags de atualização e metadados para os cards."""
    manifest = get_snapshot_manifest("atual")
    job = get_job_status()

    env_mode = os.getenv("BRACC_MODE", "")
    if not env_mode:
        env_mode = "demo" if "demo" in str(get_snapshots_dir()).lower() else "full"

    if not manifest:
        return {
            "status": "empty",
            "mode": env_mode,
            "job_running": job["running"],
            "job_status": job,
            "counts": {},
            "flags_atualizado": {},
            "hashes": {},
            "gerado_em": None,
            "duracao_total_seg": None,
        }

    counts: dict[str, int] = {}
    flags_atualizado: dict[str, bool] = {}
    hashes: dict[str, str] = {}

    for cat_id, meta in manifest.get("tipologias", {}).items():
        counts[cat_id] = meta.get("count", 0)
        flags_atualizado[cat_id] = meta.get("atualizado", False)
        hashes[cat_id] = meta.get("hash_resultado", "")

    return {
        "status": "ready",
        "mode": env_mode,
        "job_running": job["running"],
        "job_status": job,
        "counts": counts,
        "flags_atualizado": flags_atualizado,
        "hashes": hashes,
        "gerado_em": manifest.get("gerado_em"),
        "duracao_total_seg": manifest.get("duracao_total_seg"),
        "total_tipologias": manifest.get("total_tipologias"),
        "tipologias_ok": manifest.get("tipologias_ok"),
    }
