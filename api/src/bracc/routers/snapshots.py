import asyncio
import contextlib
from typing import Annotated, Any, Literal

from fastapi import APIRouter, BackgroundTasks, HTTPException, Query, status
from fastapi.responses import StreamingResponse

from bracc.config import settings
from bracc.models.snapshots import (
    ContractRiskItem,
    ContractsDashboardResponse,
    ContractsPaginatedResponse,
    VendorRiskItem,
    VendorsDashboardResponse,
    VendorsPaginatedResponse,
)
from bracc.services.snapshot_matrix_index_service import (
    get_contract_detail,
    get_contracts_dashboard,
    get_vendor_detail,
    get_vendors_dashboard,
    query_contracts_paginated,
    query_vendors_paginated,
    stream_contracts_csv,
    stream_vendors_csv,
)
from bracc.services.snapshot_service import (
    get_job_status,
    get_snapshot_manifest,
    get_snapshot_records_paginated,
    get_snapshot_summary,
    run_snapshot_generation_job,
    stream_category_csv,
)

router = APIRouter(prefix="/api/v1/tcc/snapshots", tags=["tcc-snapshots"])

SnapshotVersion = Literal["atual", "hist_1", "hist_2"]
VendorSortParam = Literal[
    "score_desc", "value_desc", "contracts_desc", "occurrences_desc"
]
ContractSortParam = Literal[
    "score_desc", "value_desc", "date_desc", "anomalies_desc"
]


def _split_csv_param(raw: str | None) -> list[str]:
    if not raw:
        return []
    return [part.strip() for part in raw.split(",") if part.strip()]


@router.get("/resumo", response_model=dict[str, Any])
async def get_summary() -> dict[str, Any]:
    """Retorna o resumo consolidado de contagens e hashes das 90 tipologias."""
    res = get_snapshot_summary()
    res["outlierConfig"] = {
        "enabled": settings.outlier_filter_enabled,
        "defaultLevel": settings.outlier_threshold_level,
        "thresholdValue": settings.outlier_threshold_value,
    }
    return res


@router.get("/fornecedores/dashboard", response_model=VendorsDashboardResponse)
async def get_fornecedores_dashboard(
    search: Annotated[
        str | None, Query(description="Busca por razão social, CNPJ ou tipologia")
    ] = None,
    family: Annotated[str, Query(description="Família de irregularidade")] = "ALL",
    risks: Annotated[
        str | None, Query(description="Níveis de risco separados por vírgula")
    ] = None,
    datasets: Annotated[
        str | None, Query(description="Fontes públicas separadas por vírgula")
    ] = None,
    category: Annotated[str, Query(description="Tipologia específica")] = "ALL",
    year: Annotated[str, Query(description="Ano de referência ou 'older'")] = "ALL",
    versao: Annotated[
        SnapshotVersion, Query(description="Versão do snapshot")
    ] = "atual",
) -> dict[str, Any]:
    """Retorna KPIs reais e facetas para o dashboard de fornecedores."""
    return get_vendors_dashboard(
        version=versao,
        search=search,
        family=family,
        risks=_split_csv_param(risks),
        datasets=_split_csv_param(datasets),
        category=category,
        year=year,
    )


@router.get("/fornecedores/export")
async def export_fornecedores_csv(
    search: Annotated[str | None, Query()] = None,
    family: Annotated[str, Query()] = "ALL",
    risks: Annotated[str | None, Query()] = None,
    datasets: Annotated[str | None, Query()] = None,
    category: Annotated[str, Query()] = "ALL",
    year: Annotated[str, Query()] = "ALL",
    sort: Annotated[VendorSortParam, Query()] = "score_desc",
    delimiter: Annotated[Literal[";", ","], Query()] = ";",
    audit_note: Annotated[str | None, Query()] = None,
    columns: Annotated[str | None, Query()] = None,
    filename: Annotated[str, Query()] = "fornecedores_auditados.csv",
    max_rows: Annotated[int, Query(ge=1, le=100000)] = 50000,
    versao: Annotated[SnapshotVersion, Query()] = "atual",
) -> StreamingResponse:
    """Exporta fornecedores filtrados em streaming CSV direto do índice SQLite."""
    clean_name = "".join(c for c in filename if c.isalnum() or c in ("-", "_", "."))
    safe_name = clean_name or "fornecedores_auditados.csv"
    if not safe_name.endswith(".csv"):
        safe_name = f"{safe_name}.csv"
    headers = {
        "Content-Disposition": f'attachment; filename="{safe_name}"',
        "Cache-Control": "no-cache",
    }
    return StreamingResponse(
        stream_vendors_csv(
            version=versao,
            search=search,
            family=family,
            risks=_split_csv_param(risks),
            datasets=_split_csv_param(datasets),
            category=category,
            year=year,
            sort=sort,
            delimiter=delimiter,
            audit_note=audit_note,
            columns=_split_csv_param(columns) or None,
            max_rows=max_rows,
        ),
        media_type="text/csv; charset=utf-8",
        headers=headers,
    )


@router.get("/fornecedores/detalhe", response_model=VendorRiskItem)
async def get_fornecedor_detalhe(
    cnpj: Annotated[
        str | None, Query(description="CNPJ/CPF ou chave do fornecedor")
    ] = None,
    node_id: Annotated[str | None, Query(description="elementId do nó no Neo4j")] = None,
    versao: Annotated[SnapshotVersion, Query()] = "atual",
) -> dict[str, Any]:
    """Retorna o perfil completo do fornecedor com amostras de evidências sob demanda."""
    entry = get_vendor_detail(cnpj=cnpj, node_id=node_id, version=versao)
    if entry is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Fornecedor não encontrado na matriz.",
        )
    return entry


@router.get("/fornecedores", response_model=VendorsPaginatedResponse)
async def get_fornecedores_risco(
    page: Annotated[int, Query(ge=1, description="Número da página")] = 1,
    page_size: Annotated[int, Query(ge=1, le=200, description="Itens por página")] = 25,
    search: Annotated[
        str | None, Query(description="Busca por razão social, CNPJ ou tipologia")
    ] = None,
    family: Annotated[str, Query(description="Família de irregularidade")] = "ALL",
    risks: Annotated[
        str | None, Query(description="Níveis de risco separados por vírgula")
    ] = None,
    datasets: Annotated[
        str | None, Query(description="Fontes públicas separadas por vírgula")
    ] = None,
    category: Annotated[str, Query(description="Tipologia específica")] = "ALL",
    year: Annotated[str, Query(description="Ano de referência ou 'older'")] = "ALL",
    sort: Annotated[VendorSortParam, Query()] = "score_desc",
    include_facets: Annotated[
        bool, Query(description="Inclui facetas de filtro na resposta")
    ] = False,
    versao: Annotated[
        SnapshotVersion, Query(description="Versão do snapshot")
    ] = "atual",
) -> dict[str, Any]:
    """Retorna 100% da matriz consolidada de fornecedores com paginação server-side."""
    return query_vendors_paginated(
        version=versao,
        page=page,
        page_size=page_size,
        search=search,
        family=family,
        risks=_split_csv_param(risks),
        datasets=_split_csv_param(datasets),
        category=category,
        year=year,
        sort=sort,
        include_facets=include_facets,
    )


@router.get("/contratos/dashboard", response_model=ContractsDashboardResponse)
async def get_contratos_dashboard(
    search: Annotated[str | None, Query()] = None,
    risk: Annotated[str, Query()] = "ALL",
    datasets: Annotated[str | None, Query()] = None,
    year: Annotated[str, Query()] = "ALL",
    category: Annotated[str, Query()] = "ALL",
    value_ranges: Annotated[str | None, Query()] = None,
    versao: Annotated[SnapshotVersion, Query()] = "atual",
) -> dict[str, Any]:
    """Retorna KPIs reais e facetas para o dashboard de editais e contratos."""
    return get_contracts_dashboard(
        version=versao,
        search=search,
        risk=risk,
        datasets=_split_csv_param(datasets),
        year=year,
        category=category,
        value_ranges=_split_csv_param(value_ranges),
    )


@router.get("/contratos/export")
async def export_contratos_csv(
    search: Annotated[str | None, Query()] = None,
    risk: Annotated[str, Query()] = "ALL",
    datasets: Annotated[str | None, Query()] = None,
    year: Annotated[str, Query()] = "ALL",
    category: Annotated[str, Query()] = "ALL",
    value_ranges: Annotated[str | None, Query()] = None,
    sort: Annotated[ContractSortParam, Query()] = "score_desc",
    delimiter: Annotated[Literal[";", ","], Query()] = ";",
    audit_note: Annotated[str | None, Query()] = None,
    columns: Annotated[str | None, Query()] = None,
    filename: Annotated[str, Query()] = "editais_contratos_auditados.csv",
    max_rows: Annotated[int, Query(ge=1, le=100000)] = 50000,
    versao: Annotated[SnapshotVersion, Query()] = "atual",
) -> StreamingResponse:
    """Exporta contratos filtrados em streaming CSV direto do índice SQLite."""
    clean_name = "".join(c for c in filename if c.isalnum() or c in ("-", "_", "."))
    safe_name = clean_name or "editais_contratos_auditados.csv"
    if not safe_name.endswith(".csv"):
        safe_name = f"{safe_name}.csv"
    headers = {
        "Content-Disposition": f'attachment; filename="{safe_name}"',
        "Cache-Control": "no-cache",
    }
    return StreamingResponse(
        stream_contracts_csv(
            version=versao,
            search=search,
            risk=risk,
            datasets=_split_csv_param(datasets),
            year=year,
            category=category,
            value_ranges=_split_csv_param(value_ranges),
            sort=sort,
            delimiter=delimiter,
            audit_note=audit_note,
            columns=_split_csv_param(columns) or None,
            max_rows=max_rows,
        ),
        media_type="text/csv; charset=utf-8",
        headers=headers,
    )


@router.get("/contratos/detalhe", response_model=ContractRiskItem)
async def get_contrato_detalhe(
    contract_id: Annotated[
        str, Query(alias="id", description="ID do contrato ou edital")
    ],
    versao: Annotated[SnapshotVersion, Query()] = "atual",
) -> dict[str, Any]:
    """Retorna o perfil completo de um contrato com amostras de evidências sob demanda."""
    entry = get_contract_detail(contract_id=contract_id, version=versao)
    if entry is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contrato não encontrado na matriz.",
        )
    return entry


@router.get("/contratos", response_model=ContractsPaginatedResponse)
async def get_contratos_risco(
    page: Annotated[int, Query(ge=1, description="Número da página")] = 1,
    page_size: Annotated[int, Query(ge=1, le=200, description="Itens por página")] = 25,
    search: Annotated[str | None, Query()] = None,
    risk: Annotated[str, Query()] = "ALL",
    datasets: Annotated[str | None, Query()] = None,
    year: Annotated[str, Query()] = "ALL",
    category: Annotated[str, Query()] = "ALL",
    value_ranges: Annotated[str | None, Query()] = None,
    sort: Annotated[ContractSortParam, Query()] = "score_desc",
    include_facets: Annotated[
        bool, Query(description="Inclui facetas de filtro na resposta")
    ] = False,
    versao: Annotated[
        SnapshotVersion, Query(description="Versão do snapshot")
    ] = "atual",
) -> dict[str, Any]:
    """Retorna 100% da matriz consolidada de contratos com paginação server-side."""
    return query_contracts_paginated(
        version=versao,
        page=page,
        page_size=page_size,
        search=search,
        risk=risk,
        datasets=_split_csv_param(datasets),
        year=year,
        category=category,
        value_ranges=_split_csv_param(value_ranges),
        sort=sort,
        include_facets=include_facets,
    )


@router.get("/status", response_model=dict[str, Any])
async def get_status() -> dict[str, Any]:
    """Retorna o status de execução do job de geração de snapshots."""
    return get_job_status()


@router.post("/atualizar", status_code=status.HTTP_202_ACCEPTED)
async def trigger_update(background_tasks: BackgroundTasks) -> dict[str, Any]:
    """Dispara a regeneração e rotação atômica dos snapshots em background."""
    current_status = get_job_status()
    if current_status["running"]:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A atualização de snapshots já está em andamento. Aguarde a conclusão.",
        )

    async def _safe_run() -> None:
        with contextlib.suppress(Exception):
            await run_snapshot_generation_job()

    asyncio.create_task(_safe_run())

    return {
        "message": "Geração sequencial de snapshots iniciada em segundo plano.",
        "total_tipologias": current_status["total"],
        "status": "started",
    }


@router.get("/manifesto", response_model=dict[str, Any])
async def get_manifest(
    versao: Annotated[
        SnapshotVersion, Query(description="Versão do snapshot")
    ] = "atual",
) -> dict[str, Any]:
    """Retorna o manifesto de metadados, durações e hashes de uma versão."""
    manifest = get_snapshot_manifest(versao)
    if not manifest:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Manifesto da versão '{versao}' não encontrado.",
        )
    return manifest


@router.get("/{category_id}/export")
async def export_records_csv(
    category_id: str,
    search: Annotated[
        str | None,
        Query(description="Busca textual em fornecedor, CNPJ, contrato, edital"),
    ] = None,
    min_value: Annotated[
        float | None, Query(description="Filtrar por valor financeiro mínimo")
    ] = None,
    ano: Annotated[
        int | None, Query(description="Filtrar por ano de assinatura/publicação")
    ] = None,
    order_by: Annotated[str | None, Query(description="Campo de ordenação")] = None,
    order_dir: Annotated[
        Literal["asc", "desc"], Query(description="Direção da ordenação")
    ] = "desc",
    versao: Annotated[
        SnapshotVersion, Query(description="Versão do snapshot")
    ] = "atual",
    max_rows: Annotated[
        int, Query(ge=1, le=100000, description="Limite máximo de linhas")
    ] = 50000,
) -> StreamingResponse:
    """Exporta ocorrências da anomalia em formato CSV com UTF-8 BOM."""
    ano_part = f"_{ano}" if ano else ""
    filename = f"bracc_anomalia_{category_id}{ano_part}.csv"
    headers = {
        "Content-Disposition": f'attachment; filename="{filename}"',
        "Cache-Control": "no-cache",
    }
    return StreamingResponse(
        stream_category_csv(
            category_id,
            ano=ano,
            min_value=min_value,
            search=search,
            order_by=order_by,
            order_dir=order_dir,
            max_rows=max_rows,
            version=versao,
        ),
        media_type="text/csv; charset=utf-8",
        headers=headers,
    )


@router.get("/{category_id}", response_model=dict[str, Any])
async def get_records(
    category_id: str,
    page: Annotated[int, Query(ge=1, description="Número da página")] = 1,
    page_size: Annotated[int, Query(ge=1, le=5000, description="Registros por página")] = 15,
    search: Annotated[
        str | None,
        Query(description="Busca textual em fornecedor, CNPJ, contrato, edital"),
    ] = None,
    min_value: Annotated[
        float | None, Query(description="Filtrar por valor financeiro mínimo")
    ] = None,
    ano: Annotated[
        int | None, Query(description="Filtrar por ano de assinatura/publicação")
    ] = None,
    order_by: Annotated[str | None, Query(description="Campo de ordenação")] = None,
    order_dir: Annotated[
        Literal["asc", "desc"], Query(description="Direção da ordenação")
    ] = "desc",
    versao: Annotated[
        SnapshotVersion, Query(description="Versão do snapshot")
    ] = "atual",
) -> dict[str, Any]:
    """Retorna a listagem paginada de uma tipologia com ou sem filtros no Neo4j."""
    result = await get_snapshot_records_paginated(
        category_id,
        page=page,
        page_size=page_size,
        search=search,
        min_value=min_value,
        ano=ano,
        order_by=order_by,
        order_dir=order_dir,
        version=versao,
    )
    return result
