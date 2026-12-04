from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Query
from neo4j import AsyncSession

from bracc.dependencies import get_session
from bracc.services.tcc_query_service import execute_filtered_tcc_query

router = APIRouter()


@router.get("/servidor-laranja-baixa-renda", response_model=list[dict[str, Any]])
async def get_servidor_laranja_baixa_renda(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'razao', 'remuneracao', 'servidor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Card #66: Servidor de Baixa Renda Sócio de Fornecedor Milionário - Indício de Laranja (Lei 9.613/1998)."""
    return await execute_filtered_tcc_query(
        session, "tcc_servidor_laranja_baixa_renda",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        limit=limit, offset=offset,
    )


@router.get("/servidor-afastado-contratado", response_model=list[dict[str, Any]])
async def get_servidor_afastado_contratado(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'contratos', 'servidor', 'data_inicio')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Card #67: Servidor Federal Afastado ou em Licença Sócio de Fornecedor Ativo (Lei 8.112/1990)."""
    return await execute_filtered_tcc_query(
        session, "tcc_servidor_afastado_contratado",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        limit=limit, offset=offset,
    )


@router.get("/servidor-gerencia-empresa", response_model=list[dict[str, Any]])
async def get_servidor_gerencia_empresa(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'contratos', 'capital', 'servidor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Card #68: Servidor Federal em Gerência ou Administração Proibida de Sociedade Empresária (Art. 117, X da Lei 8.112/1990)."""
    return await execute_filtered_tcc_query(
        session, "tcc_servidor_gerencia_empresa",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        limit=limit, offset=offset,
    )


@router.get("/pep-violacao-quarentena", response_model=list[dict[str, Any]])
async def get_pep_violacao_quarentena(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'contratos', 'pep', 'carencia')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Card #69: Pessoa Exposta Politicamente (PEP) em Violação de Quarentena / Carência Legal (Lei 12.813/2013 e Resolução COAF 40/2021)."""
    return await execute_filtered_tcc_query(
        session, "tcc_pep_violacao_quarentena",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano,
        limit=limit, offset=offset,
    )


@router.get("/candidato-contratou-fornecedor-campanha", response_model=list[dict[str, Any]])
async def get_candidato_contratou_fornecedor_campanha(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'gasto_campanha', 'candidato', 'fornecedor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano de campanha ou contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Card #70: Fornecedor de Campanha Contratado pelo Político Eleito (CF/88 Art. 37, Lei 9.504/1997 Art. 73 e STF ADI 4.650)."""
    return await execute_filtered_tcc_query(
        session, "tcc_candidato_contratou_fornecedor_campanha",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano,
        limit=limit, offset=offset,
    )


@router.get("/fraude-beneficio-me-epp", response_model=list[dict[str, Any]])
async def get_fraude_beneficio_me_epp(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('irregular', 'valor', 'contratos', 'fornecedor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano de referência", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Card #71: Fraude ao Benefício da LC 123/2006 por Faturamento ou Capital Acima do Teto (Art. 4º, § 2º da Lei 14.133/2021)."""
    return await execute_filtered_tcc_query(
        session, "tcc_fraude_beneficio_me_epp",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano,
        limit=limit, offset=offset,
    )


@router.get("/discrepancia-orcamento-municipal", response_model=list[dict[str, Any]])
async def get_discrepancia_orcamento_municipal(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('per_capita', 'valor', 'populacao', 'municipio')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_discrepancia_orcamento_municipal",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        limit=limit, offset=offset,
    )


@router.get("/estouro-aditivos", response_model=list[dict[str, Any]])
async def get_estouro_aditivos(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('percentual', 'valor', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor aditado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor aditado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_estouro_aditivos",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/aditivo-precoce", response_model=list[dict[str, Any]])
async def get_aditivo_precoce(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('acrescimo', 'valor', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do certame", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_aditivo_precoce",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/homologacao-sem-contrato", response_model=list[dict[str, Any]])
async def get_homologacao_sem_contrato(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'dias')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor estimado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor estimado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do edital", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_homologacao_sem_contrato",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/jogo-planilha-aditivos", response_model=list[dict[str, Any]])
async def get_jogo_planilha_aditivos(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('diferenca', 'percentual', 'valor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor executado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor executado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_aditivo_supressao_jogo_planilha",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/licitante-unico", response_model=list[dict[str, Any]])
async def get_licitante_unico(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_licitante_unico",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/desclassificacao-menor-preco", response_model=list[dict[str, Any]])
async def get_desclassificacao_menor_preco(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('sobrecusto', 'percentual', 'valor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor homologado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor homologado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_desclassificacao_menor_preco",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/lances-padronizados", response_model=list[dict[str, Any]])
async def get_lances_padronizados(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('diferenca', 'valor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "asc",
    min_value: Annotated[float | None, Query(description="Valor do lance mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor do lance máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano da assinatura", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_lances_padronizados",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/triangulacao-emendas", response_model=list[dict[str, Any]])
async def get_triangulacao_emendas(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_triangulacao_emendas",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/doador-dispensa", response_model=list[dict[str, Any]])
async def get_doador_dispensa(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'doacao', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor da dispensa mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor da dispensa máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano da contratação", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_doador_dispensa",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/carona-srp", response_model=list[dict[str, Any]])
async def get_carona_srp(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor de adesão mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor de adesão máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano da contratação", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_carona_ata_registro_precos",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/publicacao-fim-de-semana", response_model=list[dict[str, Any]])
async def get_publicacao_fim_de_semana(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data', 'dia')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor estimado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor estimado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano de publicação", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_publicacao_fim_de_semana",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/objeto-generico", response_model=list[dict[str, Any]])
async def get_objeto_generico(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano de assinatura", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_objeto_generico",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/proposta-limite-sem-desconto", response_model=list[dict[str, Any]])
async def get_proposta_limite_sem_desconto(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'percentual', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano de assinatura", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_proposta_limite_sem_desconto",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/vigencia-retroativa", response_model=list[dict[str, Any]])
async def get_vigencia_retroativa(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('dias', 'valor', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano de assinatura", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_vigencia_retroativa",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/concentracao-orgao-fornecedor", response_model=list[dict[str, Any]])
async def get_concentracao_orgao_fornecedor(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'contratos')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor total mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor total máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano (opcional)", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_concentracao_orgao_fornecedor",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/sancao-cepim", response_model=list[dict[str, Any]])
async def get_sancao_cepim(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano da contratação", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_sancao_cepim",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/acordo-leniencia", response_model=list[dict[str, Any]])
async def get_acordo_leniencia(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano da contratação", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_acordo_leniencia",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/pep-socio-contratado", response_model=list[dict[str, Any]])
async def get_pep_socio_contratado(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data', 'pep')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano da contratação", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    return await execute_filtered_tcc_query(
        session, "tcc_pep_socio_contratado",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/captura-orcamentaria", response_model=list[dict[str, Any]])
async def get_captura_orcamentaria(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('captura', 'valor', 'contratos', 'orgao', 'fornecedor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo faturado pelo fornecedor", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo faturado pelo fornecedor", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano dos contratos", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Identifica órgãos públicos com hiperconcentração/captura orçamentária onde um fornecedor retém >= 70% do orçamento total."""
    return await execute_filtered_tcc_query(
        session, "tcc_captura_orcamentaria_orgao",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )
