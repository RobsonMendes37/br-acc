import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Body, Depends, HTTPException, Query
from neo4j import AsyncSession
from pydantic import BaseModel, Field

from bracc.dependencies import get_session
from bracc.services.cgu_lakehouse_client import (
    extract_cnpj_digits,
    fetch_cgu_confirmed_targets,
    fetch_company_cgu_dossier,
)
from bracc.services.neo4j_service import execute_query
from bracc.services.snapshot_service import get_snapshots_dir
from bracc.services.tcc_ai_audit_service import (
    AIAuditChatResponse,
    AIAuditReportResponse,
    ChatTurn,
    emitir_parecer_ia,
    read_graphrag_audit_logs,
    responder_chat_ia,
)
from bracc.services.tcc_diagnostic_service import (
    BatchDiagnosticItem,
    EntityDiagnosticResponse,
    build_batch_summary,
    diagnose_neighborhood,
)

router = APIRouter()

_RED_FLAGS_CACHE: list[dict[str, Any]] | None = None


def _load_red_flags() -> list[dict[str, Any]]:
    global _RED_FLAGS_CACHE
    if _RED_FLAGS_CACHE is None:
        merged: list[dict[str, Any]] = []
        routers_dir = Path(__file__).resolve().parent.parent

        # 1. Base dos 206 red flags manuais de auditoria
        candidates_manuais = [
            Path("/app/data/banco_200_red_flags.json"),
            routers_dir.parents[2] / "data" / "banco_200_red_flags.json",
            routers_dir.parent / "data" / "banco_200_red_flags.json",
            routers_dir.parents[3] / "RobsonTCC" / "data" / "banco_200_red_flags.json",
            Path("RobsonTCC/data/banco_200_red_flags.json"),
            Path("api/data/banco_200_red_flags.json"),
        ]
        target_manuais = next((p for p in candidates_manuais if p.exists()), None)
        if target_manuais:
            with open(target_manuais, encoding="utf-8") as f:
                merged.extend(json.load(f))

        # 2. Catálogo expandido das 220 regras mineradas de artigos científicos e teses
        candidates_artigos = [
            Path("/app/data/catalogo_filtros_artigos_expandido.json"),
            routers_dir.parents[2] / "data" / "catalogo_filtros_artigos_expandido.json",
            routers_dir.parent / "data" / "catalogo_filtros_artigos_expandido.json",
            routers_dir.parents[3] / "RobsonTCC" / "data" / "catalogo_filtros_artigos_expandido.json",
            Path("RobsonTCC/data/catalogo_filtros_artigos_expandido.json"),
            Path("api/data/catalogo_filtros_artigos_expandido.json"),
        ]
        target_artigos = next((p for p in candidates_artigos if p.exists()), None)
        if target_artigos:
            with open(target_artigos, encoding="utf-8") as f:
                art_data = json.load(f)
                regras_art = art_data.get("regras", [])
                for r in regras_art:
                    num = r.get("numero_referencia", 0)
                    ref = r.get("referencia_academica", {})
                    enq = r.get("enquadramento_duas_camadas", {})
                    merged.append({
                        "id_regra": r.get("id_regra", f"art_{num:03d}"),
                        "codigo_original": f"ART-{num:03d}",
                        "titulo": r.get("titulo_filtro_pt", ""),
                        "fonte": f"Literatura Especializada (Artigo {num:03d}) - {ref.get('autores', '')[:65]}",
                        "arquivo": Path(r.get("status_acervo_local", {}).get("arquivo_local", "")).name or f"artigo_{num:03d}.pdf",
                        "pagina": 1,
                        "categoria": r.get("macro_eixo_bracc", "INTEGRIDADE_E_CONFORMIDADE"),
                        "fase_licitacao": r.get("fase_ciclo_contratacao", "Julgamento / Execução"),
                        "natureza": "LITERATURA_CIENTIFICA_PERICIAL",
                        "descricao": f"{r.get('padrao_fraude_original', '')} | Método: {r.get('metodo_algoritmo', '')} | Threshold: {r.get('limiar_estatistico_threshold', '')}",
                        "aplicabilidade_bracc": f"{enq.get('camada', 'CAMADA_2_MICROSCOPIO_NORMATIVO')} ({enq.get('justificativa_operacional', '')})",
                        "referencia_academica": ref,
                        "metodo_algoritmo": r.get("metodo_algoritmo"),
                        "limiar_estatistico": r.get("limiar_estatistico_threshold"),
                        "classificacao_juridica": r.get("classificacao_juridica_pt")
                    })

        _RED_FLAGS_CACHE = merged
    return _RED_FLAGS_CACHE


_TRILHAS_FUTURAS_CACHE: dict[str, Any] | None = None


def _get_trilhas_futuras_dir() -> Path | None:
    routers_dir = Path(__file__).resolve()
    candidates = [
        routers_dir.parents[2] / "queries" / "trilhas_futuras",
        Path("/app/src/bracc/queries/trilhas_futuras"),
        Path("api/src/bracc/queries/trilhas_futuras"),
    ]
    return next((p for p in candidates if (p / "catalogo_trilhas_futuras.json").exists()), None)


def _load_trilhas_futuras(incluir_cypher: bool = False) -> dict[str, Any]:
    global _TRILHAS_FUTURAS_CACHE
    base_dir = _get_trilhas_futuras_dir()
    if not base_dir:
        return {"versao": "1.0", "status": "IDENTIFICADA_NAO_IMPLEMENTADA", "total": 0, "trilhas": []}

    if _TRILHAS_FUTURAS_CACHE is None:
        with open(base_dir / "catalogo_trilhas_futuras.json", encoding="utf-8") as f:
            _TRILHAS_FUTURAS_CACHE = json.load(f)

    data = json.loads(json.dumps(_TRILHAS_FUTURAS_CACHE))
    trilhas = data.get("trilhas", [])
    if incluir_cypher:
        for item in trilhas:
            cypher_name = str(item.get("arquivo_cypher") or "").strip()
            cypher_path = base_dir / cypher_name if cypher_name else None
            if cypher_path and cypher_path.exists():
                item["cypher_blueprint"] = cypher_path.read_text(encoding="utf-8")
            else:
                item["cypher_blueprint"] = ""
    data["total"] = len(trilhas)
    return data


@router.get("/trilhas-futuras", response_model=dict[str, Any])
async def get_trilhas_futuras(
    incluir_cypher: Annotated[bool, Query(description="Anexar blueprints Cypher das trilhas futuras")] = False,
) -> dict[str, Any]:
    """Catálogo das trilhas identificadas empiricamente na CGU e estruturadas como Trabalhos Futuros."""
    return _load_trilhas_futuras(incluir_cypher=incluir_cypher)


@router.get("/micro-regras", response_model=dict[str, Any])
async def get_micro_regras(
    termo: Annotated[str | None, Query(description="Busca textual livre em título, descrição ou base legal")] = None,
    fonte: Annotated[str | None, Query(description="Filtrar por fonte (ex: OCP, Banco Mundial, OCDE, TCU, TCE)")] = None,
    categoria: Annotated[str | None, Query(description="Filtrar por categoria")] = None,
    limit: Annotated[int, Query(description="Limite de itens a retornar", ge=1, le=500)] = 250,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> dict[str, Any]:
    """Compêndio exaustivo de 206 red flags e micro-regras de auditoria extraídas dos manuais oficiais (Camada 2 - Funil ALICE)."""
    items = _load_red_flags()

    if fonte:
        fonte_lower = fonte.lower()
        items = [r for r in items if fonte_lower in r.get("fonte", "").lower()]

    if categoria:
        cat_lower = categoria.lower()
        items = [r for r in items if cat_lower in r.get("categoria", "").lower()]

    if termo:
        t_lower = termo.lower()
        items = [
            r for r in items
            if t_lower in r.get("titulo", "").lower()
            or t_lower in r.get("descricao", "").lower()
            or t_lower in r.get("id_regra", "").lower()
            or t_lower in r.get("codigo_original", "").lower()
            or t_lower in r.get("natureza", "").lower()
        ]

    total = len(items)
    paginated = items[offset : offset + limit]

    all_items = _load_red_flags()
    fontes_disponiveis = sorted(list({r.get("fonte", "").split(" - ")[0] for r in all_items if r.get("fonte")}))
    categorias_disponiveis = sorted(list({r.get("categoria", "") for r in all_items if r.get("categoria")}))

    return {
        "total": total,
        "offset": offset,
        "limit": limit,
        "fontes_disponiveis": fontes_disponiveis,
        "categorias_disponiveis": categorias_disponiveis,
        "regras": paginated,
    }


def _resolve_entity_cnpj(entity_id: str, records: list[dict[str, Any]]) -> str | None:
    direct = extract_cnpj_digits(entity_id)
    if direct:
        return direct
    for r in records:
        for prop_key in ("center_props", "f_props"):
            props = r.get(prop_key)
            if isinstance(props, dict) and props.get("cnpj"):
                cand = extract_cnpj_digits(str(props["cnpj"]))
                if cand:
                    return cand
    return None


@router.get("/diagnostico/{entity_id:path}", response_model=EntityDiagnosticResponse)
async def get_entity_diagnostic(
    entity_id: str,
    session: Annotated[AsyncSession, Depends(get_session)],
    include_cgu: Annotated[bool, Query(description="Enriquecer resposta operacional com Lakehouse CGU")] = True,
) -> EntityDiagnosticResponse:
    """Diagnóstico automatizado de anomalias com fundamentação fática e integração opcional ao Lakehouse CGU."""
    records = await execute_query(
        session,
        "tcc_diagnostico_entidade",
        {"entity_id": entity_id},
        timeout=10,
    )
    dict_records = [dict(r) for r in records]
    diagnostic = diagnose_neighborhood(dict_records)
    diagnostic.score_operacional_com_cgu = diagnostic.score_ponderado

    if include_cgu:
        target_cnpj = _resolve_entity_cnpj(entity_id, dict_records)
        if target_cnpj:
            cgu_info = await fetch_company_cgu_dossier(target_cnpj)
            if cgu_info:
                diagnostic.cgu_lakehouse = cgu_info
                if not dict_records:
                    diagnostic.target_id = target_cnpj
                    diagnostic.target_labels = ["Fornecedor", "CGU_Lakehouse"]
                    diagnostic.target_name = cgu_info.get("entity_name") or f"Fornecedor {target_cnpj}"
                if cgu_info.get("has_confirmed_cgu_finding"):
                    diagnostic.score_operacional_com_cgu = min(
                        100.0, round(diagnostic.score_ponderado + 45.0, 1)
                    )

    return diagnostic


@router.get("/cgu-lakehouse/targets", response_model=dict[str, Any])
async def list_cgu_lakehouse_targets(
    session: Annotated[AsyncSession, Depends(get_session)],
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
    uf: Annotated[str | None, Query()] = None,
    year: Annotated[int | None, Query()] = None,
    prompt_version: Annotated[str | None, Query()] = None,
) -> dict[str, Any]:
    """Lista alvos confirmados da CGU com verificação de presença no grafo Neo4j (CONFIRMADO_AMBOS vs SOMENTE_CGU)."""
    payload = await fetch_cgu_confirmed_targets(
        limit=limit,
        offset=offset,
        uf=uf,
        year=year,
        prompt_version=prompt_version,
    )
    items = payload.get("data") or []
    cnpjs = sorted({str(x.get("cnpj") or "") for x in items if extract_cnpj_digits(x.get("cnpj"))})
    graph_map: dict[str, str] = {}
    if cnpjs:
        try:
            res = await session.run(
                "UNWIND $cnpjs AS cnpj MATCH (f:Fornecedor {cnpj: cnpj}) RETURN cnpj, elementId(f) AS node_id",
                cnpjs=cnpjs,
            )
            async for rec in res:
                graph_map[str(rec["cnpj"])] = str(rec["node_id"])
        except Exception:
            graph_map = {}

    enriched: list[dict[str, Any]] = []
    confirmed_both = 0
    only_cgu = 0
    for it in items:
        cnpj_clean = extract_cnpj_digits(it.get("cnpj")) or str(it.get("cnpj") or "")
        node_id = graph_map.get(cnpj_clean)
        status = "CONFIRMADO_AMBOS" if node_id else "SOMENTE_CGU"
        if node_id:
            confirmed_both += 1
        else:
            only_cgu += 1
        enriched.append({
            **it,
            "cnpj": cnpj_clean,
            "in_bracc_graph": bool(node_id),
            "bracc_node_id": node_id,
            "match_status": status,
        })

    return {
        "data": enriched,
        "count": len(enriched),
        "limit": limit,
        "offset": offset,
        "summary": {
            "total": len(enriched),
            "confirmed_both": confirmed_both,
            "only_cgu": only_cgu,
        },
    }


@router.get("/cgu-lakehouse/company/{cnpj:path}", response_model=dict[str, Any])
async def get_cgu_lakehouse_company(
    cnpj: str,
    prompt_version: Annotated[str | None, Query()] = None,
) -> dict[str, Any]:
    """Retorna o dossiê híbrido de auditoria CGU no Lakehouse para um CNPJ."""
    digits = extract_cnpj_digits(cnpj)
    if not digits:
        raise HTTPException(status_code=400, detail="CNPJ inválido (informe 14 dígitos).")
    summary = await fetch_company_cgu_dossier(digits, prompt_version=prompt_version)
    if not summary:
        return {"queried_cnpj": digits, "found": False, "confirmed_targets_count": 0, "confirmed_findings": []}
    return {**summary, "found": True}


class AIAuditChatRequest(BaseModel):
    entity_id: str = Field(..., min_length=1)
    question: str = Field(..., min_length=1, max_length=2000)
    history: list[ChatTurn] = Field(default_factory=list)
    modelo_preferido: str | None = None
    context: dict[str, Any] | None = None


async def _load_diagnostic_with_cgu(
    entity_id: str,
    session: AsyncSession,
    merged_ctx: dict[str, Any],
) -> tuple[list[dict[str, Any]], EntityDiagnosticResponse]:
    records = await execute_query(
        session,
        "tcc_diagnostico_entidade",
        {"entity_id": entity_id},
        timeout=15,
    )
    dict_records = [dict(r) for r in records]
    diagnostic = diagnose_neighborhood(dict_records)
    target_cnpj = _resolve_entity_cnpj(entity_id, dict_records)
    if target_cnpj and "cgu_lakehouse" not in merged_ctx:
        cgu_info = await fetch_company_cgu_dossier(target_cnpj)
        if cgu_info:
            merged_ctx["cgu_lakehouse"] = cgu_info
            diagnostic.cgu_lakehouse = cgu_info
            if not dict_records:
                diagnostic.target_id = target_cnpj
                diagnostic.target_labels = ["Fornecedor", "CGU_Lakehouse"]
                diagnostic.target_name = cgu_info.get("entity_name") or f"Fornecedor {target_cnpj}"
    return dict_records, diagnostic


@router.get("/auditor-virtual/logs", response_model=dict[str, Any])
async def get_auditor_virtual_logs(
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> dict[str, Any]:
    """Consulta a trilha forense de auditoria das chamadas ao módulo GraphRAG."""
    items = read_graphrag_audit_logs(limit=limit)
    return {"total": len(items), "items": items}


@router.post("/auditor-virtual/chat", response_model=AIAuditChatResponse)
async def post_auditor_virtual_chat(
    body: AIAuditChatRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> AIAuditChatResponse:
    """Executa pergunta de acompanhamento no chat unificado da entidade ancorado ao subgrafo de 2 saltos."""
    merged_ctx = dict(body.context or {})
    dict_records, diagnostic = await _load_diagnostic_with_cgu(body.entity_id, session, merged_ctx)
    return await responder_chat_ia(
        question=body.question,
        history=body.history,
        diagnostic=diagnostic,
        records=dict_records,
        context=merged_ctx,
        modelo_preferido=body.modelo_preferido,
    )


@router.post("/auditor-virtual/{entity_id:path}", response_model=AIAuditReportResponse)
async def post_auditor_virtual(
    entity_id: str,
    session: Annotated[AsyncSession, Depends(get_session)],
    payload: Annotated[dict[str, Any] | None, Body()] = None,
) -> AIAuditReportResponse:
    """Emissão de Parecer Técnico Pericial de Auditoria Virtual com IA (Gemini Graph-RAG + Lakehouse CGU)."""
    merged_ctx = dict(payload or {})
    modelo_preferido = merged_ctx.pop("modelo_preferido", None)
    dict_records, diagnostic = await _load_diagnostic_with_cgu(entity_id, session, merged_ctx)
    return await emitir_parecer_ia(
        diagnostic,
        dict_records,
        context=merged_ctx,
        modelo_preferido=str(modelo_preferido) if modelo_preferido else None,
    )


@router.post("/diagnostico/batch", response_model=dict[str, BatchDiagnosticItem])
async def post_batch_diagnostic(
    payload: dict[str, list[str]],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict[str, BatchDiagnosticItem]:
    """Diagnóstico em lote para múltiplos identificadores (usado na busca e listagens rápidas)."""
    entity_ids = payload.get("entity_ids", [])
    if not entity_ids:
        return {}

    records = await execute_query(
        session,
        "tcc_diagnostico_batch",
        {"entity_ids": entity_ids[:50]},
        timeout=10,
    )
    dict_records = [dict(r) for r in records]
    return build_batch_summary(dict_records)


@router.get("/auditoria-fontes-sha256", response_model=dict[str, Any])
async def get_auditoria_fontes_sha256() -> dict[str, Any]:
    """Opção E: Metadados Criptográficos e Rastreabilidade das Fontes Oficiais (Modo Auditor)."""
    return {
        "metodologia": "Cálculo de Hashing Criptográfico SHA-256 sobre os dados brutos oficiais",
        "fontes": [
            {
                "nome": "TSE - Candidatos (2020 a 2026)",
                "arquivo": "candidatos.csv",
                "sha256": "c8a0d7b939c5da4755e5a0c1eddd04931f24c4c1e6a563c082c07e85b762d154",
                "url_origem": "https://dadosabertos.tse.jus.br/dataset/candidatos-2020",
                "tamanho_mb": 178.05
            },
            {
                "nome": "TSE - Doações e Prestações de Contas",
                "arquivo": "doacoes.csv",
                "sha256": "426cc0c16dd80b26c81c30d6eb05ee4852de8879ae207b0abd186cfa97b1c2e6",
                "url_origem": "https://dadosabertos.tse.jus.br/dataset/prestacao-de-contas-eleitorais-candidatos",
                "tamanho_mb": 1092.36
            },
            {
                "nome": "Receita Federal - Quadro de Sócios e Administradores (QSA)",
                "arquivo": "fornecedores_qsa_enriquecido.jsonl",
                "sha256": "4ae913f2e70fc0d074a117620e97bd41af825fdd9febd585d09573110a4d9ecc",
                "url_origem": "https://dados.gov.br/dados/conjuntos-dados/cadastro-nacional-da-pessoa-juridica-cnpj",
                "tamanho_mb": 12.04
            },
            {
                "nome": "Portal da Transparência - Contratos do Governo Federal",
                "arquivo": "contratos.csv",
                "sha256": "d55641a0893e6ab893330eac3f03e4ee7dbb28fa39c2c944719d114befda5569",
                "url_origem": "https://portaldatransparencia.gov.br/download-de-dados/contratos",
                "tamanho_mb": 5.54
            },
            {
                "nome": "Portal Nacional de Contratações Públicas (PNCP)",
                "formato": "JSONL / REST API",
                "url_origem": "https://pncp.gov.br/api/consulta/v1/contratos",
                "contratos_indexados": 159579
            }
        ]
    }


# -------------------------------------------------------------------------
# Módulo de Casos em Investigação (Dossiês de Auditoria Contínua)
# -------------------------------------------------------------------------

class AuditCaseItem(BaseModel):
    id: str
    target_id: str
    target_name: str
    target_type: Literal["FORNECEDOR", "CONTRATO", "EDITAL"]
    status: Literal["EM_ANALISE", "CONFIRMADO", "DESCARTADO"] = "EM_ANALISE"
    score_risco: str = "MEDIO"
    valor_sob_risco: float = 0.0
    trilhas_detectadas: list[str] = Field(default_factory=list)
    notas_auditoria: str = ""
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


def _load_audit_cases() -> list[dict[str, Any]]:
    cases_file = get_snapshots_dir() / "audit_cases.json"
    if not cases_file.exists():
        return []
    try:
        with open(cases_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def _save_audit_cases(cases: list[dict[str, Any]]) -> None:
    cases_file = get_snapshots_dir() / "audit_cases.json"
    cases_file.parent.mkdir(parents=True, exist_ok=True)
    with open(cases_file, "w", encoding="utf-8") as f:
        json.dump(cases, f, ensure_ascii=False, indent=2)


@router.get("/audit-cases", response_model=list[AuditCaseItem])
async def list_audit_cases() -> list[dict[str, Any]]:
    """Lista todos os casos e entidades em fase de investigação ativa pelo auditor."""
    return _load_audit_cases()


@router.post("/audit-cases", response_model=AuditCaseItem)
async def upsert_audit_case(case: AuditCaseItem) -> AuditCaseItem:
    """Cria ou atualiza um dossiê/caso de auditoria ativa com anotações e status pericial."""
    cases = _load_audit_cases()
    now_iso = datetime.now(timezone.utc).isoformat()

    updated = False
    for idx, c in enumerate(cases):
        if c.get("id") == case.id or c.get("target_id") == case.target_id:
            c_dict = case.model_dump()
            c_dict["created_at"] = c.get("created_at") or now_iso
            c_dict["updated_at"] = now_iso
            cases[idx] = c_dict
            updated = True
            break

    if not updated:
        c_dict = case.model_dump()
        c_dict["created_at"] = now_iso
        c_dict["updated_at"] = now_iso
        cases.insert(0, c_dict)

    _save_audit_cases(cases)
    return case


@router.delete("/audit-cases/{case_id}")
async def delete_audit_case(case_id: str) -> dict[str, Any]:
    """Remove um caso da lista de investigações ativas."""
    cases = _load_audit_cases()
    new_cases = [c for c in cases if c.get("id") != case_id and c.get("target_id") != case_id]
    if len(new_cases) == len(cases):
        raise HTTPException(status_code=404, detail="Caso de auditoria não encontrado.")
    _save_audit_cases(new_cases)
    return {"status": "success", "deleted_id": case_id}
