from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Query
from neo4j import AsyncSession

from bracc.dependencies import get_session
from bracc.services.tcc_query_service import execute_filtered_tcc_query

router = APIRouter()


@router.get("/cronologia-reversa", response_model=list[dict[str, Any]])
async def get_cronologia_reversa(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data', 'dias', 'nome')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session,
        "tcc_cronologia_reversa",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/sobrepreco", response_model=list[dict[str, Any]])
async def get_sobrepreco(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('acrescimo', 'valor', 'orcado', 'nome')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor executado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor executado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano de referência", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session,
        "tcc_sobrepreco",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/fuga-modalidade", response_model=list[dict[str, Any]])
async def get_fuga_modalidade(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data', 'ano', 'nome')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor irregular mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor irregular máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano de referência do teto", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session,
        "tcc_fuga_modalidade",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/inidoneidade", response_model=list[dict[str, Any]])
async def get_inidoneidade(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data', 'inicio_punicao', 'nome')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session,
        "tcc_inidoneidade",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/sancao-cnep", response_model=list[dict[str, Any]])
async def get_sancao_cnep(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data', 'inicio_punicao', 'nome')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session,
        "tcc_sancao_cnep",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/doacao-eleitoral", response_model=list[dict[str, Any]])
async def get_doacao_eleitoral(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'ano', 'nome', 'candidato')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor de doação mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor de doação máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano da eleição", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session,
        "tcc_doacao_eleitoral",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/edital-relampago", response_model=list[dict[str, Any]])
async def get_edital_relampago(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data', 'dias', 'nome')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do certame", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session,
        "tcc_edital_relampago",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/dependencia-municipal", response_model=list[dict[str, Any]])
async def get_dependencia_municipal(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'contratos', 'nome')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor total acumulado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor total acumulado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session,
        "tcc_dependencia_municipal",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/concentracao-mercado", response_model=list[dict[str, Any]])
async def get_concentracao_mercado(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'contratos', 'nome', 'orgao')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor total acumulado no órgão mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor total acumulado no órgão máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato mais recente", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session,
        "tcc_concentracao_mercado",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/inexigibilidade-indevida", response_model=list[dict[str, Any]])
async def get_inexigibilidade_indevida(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data', 'nome')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session,
        "tcc_inexigibilidade_indevida",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/vigencia-excessiva", response_model=list[dict[str, Any]])
async def get_vigencia_excessiva(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('dias', 'anos', 'valor', 'data', 'nome')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session,
        "tcc_vigencia_excessiva",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/fracionamento-despesa", response_model=list[dict[str, Any]])
async def get_fracionamento_despesa(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'contratos', 'orgao', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor acumulado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor acumulado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do exercício", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session,
        "tcc_fracionamento_despesa",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/recorrencia-fornecedor-dispensa", response_model=list[dict[str, Any]])
async def get_recorrencia_fornecedor_dispensa(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'contratos', 'nome', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor acumulado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor acumulado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do exercício", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session,
        "tcc_recorrencia_fornecedor_dispensa",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/emergencia-calamidade", response_model=list[dict[str, Any]])
async def get_emergencia_calamidade(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data', 'nome', 'orgao')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session,
        "tcc_emergencia_calamidade",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/conluio-societario", response_model=list[dict[str, Any]])
async def get_conluio_societario(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'contratos', 'socio')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor acumulado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor acumulado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano de referência", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_conluio_societario",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/cover-bidding", response_model=list[dict[str, Any]])
async def get_cover_bidding(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('disputas', 'valor', 'vencedor', 'cobertura')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Volume financeiro mínimo do vencedor", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Volume financeiro máximo do vencedor", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano de referência", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_cover_bidding",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/empresa-bebe", response_model=list[dict[str, Any]])
async def get_empresa_bebe(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('dias', 'valor', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "asc",
    min_value: Annotated[float | None, Query(description="Valor de contrato mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor de contrato máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano da assinatura", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_empresa_bebe",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/capital-irrisorio", response_model=list[dict[str, Any]])
async def get_capital_irrisorio(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('razao', 'valor', 'capital')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor de contrato mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor de contrato máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano da assinatura", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_capital_irrisorio",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/endereco-compartilhado", response_model=list[dict[str, Any]])
async def get_endereco_compartilhado(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'contratos')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_endereco_compartilhado",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        limit=limit, offset=offset,
    )


@router.get("/servidor-punido-socio", response_model=list[dict[str, Any]])
async def get_servidor_punido_socio(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'contratos')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_servidor_punido_socio",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        limit=limit, offset=offset,
    )


@router.get("/servidor-federal-socio", response_model=list[dict[str, Any]])
async def get_servidor_federal_socio(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'contratos', 'socio', 'cargo')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_servidor_federal_socio",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        limit=limit, offset=offset,
    )


@router.get("/servidor-contratado-proprio-orgao", response_model=list[dict[str, Any]])
async def get_servidor_contratado_proprio_orgao(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'contratos', 'servidor', 'orgao')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Card #64: Servidor Público Federal Fornecedor do Próprio Órgão de Lotação (Art. 9º, § 1º da Lei 14.133/2021)."""
    return await execute_filtered_tcc_query(
        session, "tcc_servidor_contratado_proprio_orgao",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        limit=limit, offset=offset,
    )


@router.get("/autoridade-confianca-socia", response_model=list[dict[str, Any]])
async def get_autoridade_confianca_socia(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'contratos', 'autoridade', 'funcao')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Card #65: Autoridade em Função de Confiança / Cargo Comissionado Sócia de Fornecedor (Lei 12.813/2013)."""
    return await execute_filtered_tcc_query(
        session, "tcc_autoridade_confianca_socia",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        limit=limit, offset=offset,
    )
