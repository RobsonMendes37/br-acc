"""Agregador modularizado das trilhas de auditoria, diagnóstico e casos do TCC."""

from fastapi import APIRouter

from bracc.dependencies import get_session
from bracc.routers.tcc import (
    diagnostico_e_casos,
    trilhas_avancadas_pncp,
    trilhas_integridade_servidores,
    trilhas_licitacao_contratos,
    trilhas_redes_e_politica,
)
from bracc.routers.tcc.diagnostico_e_casos import *  # noqa: F401,F403
from bracc.routers.tcc.diagnostico_e_casos import (  # noqa: F401
    _RED_FLAGS_CACHE,
    AuditCaseItem,
    _load_audit_cases,
    _load_red_flags,
    _save_audit_cases,
)
from bracc.routers.tcc.trilhas_avancadas_pncp import *  # noqa: F401,F403
from bracc.routers.tcc.trilhas_integridade_servidores import *  # noqa: F401,F403
from bracc.routers.tcc.trilhas_licitacao_contratos import *  # noqa: F401,F403
from bracc.routers.tcc.trilhas_redes_e_politica import *  # noqa: F401,F403
from bracc.services.neo4j_service import execute_query, sanitize_props  # noqa: F401
from bracc.services.snapshot_service import get_snapshots_dir  # noqa: F401
from bracc.services.tcc_ai_audit_service import (  # noqa: F401
    AIAuditReportResponse,
    emitir_parecer_ia,
)
from bracc.services.tcc_diagnostic_service import (  # noqa: F401
    BatchDiagnosticItem,
    EntityDiagnosticResponse,
    build_batch_summary,
    diagnose_neighborhood,
)
from bracc.services.tcc_query_service import execute_filtered_tcc_query  # noqa: F401

router = APIRouter(prefix="/api/v1/tcc", tags=["tcc"])

router.include_router(trilhas_licitacao_contratos.router)
router.include_router(trilhas_integridade_servidores.router)
router.include_router(diagnostico_e_casos.router)
router.include_router(trilhas_redes_e_politica.router)
router.include_router(trilhas_avancadas_pncp.router)
