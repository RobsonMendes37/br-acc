from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Query
from neo4j import AsyncSession

from bracc.dependencies import get_session
from bracc.services.tcc_query_service import execute_filtered_tcc_query

router = APIRouter()


@router.get("/fornecedor-situacao-inapta-baixada", response_model=list[dict[str, Any]])
async def get_fornecedor_situacao_inapta_baixada(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'fornecedor', 'situacao', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Inaptidão Cadastral e Operação com CNPJ Baixado ou Nulo perante a RFB."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_fornecedor_situacao_inapta_baixada",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/conflito-lotacao-estrita-siape", response_model=list[dict[str, Any]])
async def get_conflito_lotacao_estrita_siape(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'fornecedor', 'servidor', 'cargo')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Conflito de Interesses por Lotação Funcional Estrita no Órgão Contratante (SIAPE)."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_conflito_lotacao_estrita_siape",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/estouro-aditivos-vultoso", response_model=list[dict[str, Any]])
async def get_estouro_aditivos_vultoso(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('salto', 'valor', 'aditivos')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Salto Contratual por Aditivos Múltiplos e Descaracterização do Objeto (> 50%)."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_estouro_aditivos_vultoso",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/incompatibilidade-cnae-objeto", response_model=list[dict[str, Any]])
async def get_incompatibilidade_cnae_objeto(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'fornecedor', 'cnae')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Desvio de Ramo de Atividade Econômica Entre CNAE Cadastral e Objeto Contratual."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_incompatibilidade_cnae_objeto",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/servidor-funcao-confianca-fornecedor", response_model=list[dict[str, Any]])
async def get_servidor_funcao_confianca_fornecedor(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'fornecedor', 'servidor', 'funcao')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Fornecimento Público por Sociedade com Sócio em Função de Confiança ou Cargo Comissionado."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_servidor_funcao_confianca_fornecedor",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/distancia-geografica-pnae-perecivel", response_model=list[dict[str, Any]])
async def get_distancia_geografica_pnae_perecivel(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'fornecedor', 'uf')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Incompatibilidade Logística Interestadual em Gêneros Alimentícios Perecíveis (PNAE)."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_distancia_geografica_pnae_perecivel",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/desconto-predatorio-proposta-pncp", response_model=list[dict[str, Any]])
async def get_desconto_predatorio_proposta_pncp(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('desconto', 'valor', 'item')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Desconto Predatório Anômalo em Item Licitatório com Indicativo de Inexequibilidade."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_desconto_predatorio_proposta_pncp",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        limit=limit,
        offset=offset,
    )


@router.get("/capital-social-irrisorio-vultoso", response_model=list[dict[str, Any]])
async def get_capital_social_irrisorio_vultoso(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('alavancagem', 'valor', 'capital')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Desproporção Patrimonial Entre Capital Social Irrisório e Contrato Vultoso."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_capital_social_irrisorio_vultoso",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/vigencia-efemera-alto-valor", response_model=list[dict[str, Any]])
async def get_vigencia_efemera_alto_valor(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'dias')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Vigência Contratual Efêmera Desproporcional ao Montante Financeiro."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_vigencia_efemera_alto_valor",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        limit=limit,
        offset=offset,
    )


@router.get("/colusao-cartel-cluster-louvain", response_model=list[dict[str, Any]])
async def get_colusao_cartel_cluster_louvain(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('editais', 'cluster', 'pagerank')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Colusão Competitiva em Comunidade de Co-Licitação (Algoritmo Louvain)."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_colusao_cartel_cluster_louvain",
        order_by=order_by,
        order_dir=order_dir,
        limit=limit,
        offset=offset,
    )


@router.get("/atraso-publicacao-pncp", response_model=list[dict[str, Any]])
async def get_atraso_publicacao_pncp(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('dias', 'valor', 'fornecedor', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Ineficácia Contratual e Desídia do Órgão por Publicação Intempestiva no PNCP (Art. 94 Lei 14.133/21)."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_atraso_publicacao_pncp",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/servidor-afastado-atividade-empresarial", response_model=list[dict[str, Any]])
async def get_servidor_afastado_atividade_empresarial(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'servidor', 'fornecedor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Exercício Ilícito de Atividade Comercial por Servidor em Afastamento / Licença."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_servidor_afastado_atividade_empresarial",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/triade-conluio-triangulo-licitatorio", response_model=list[dict[str, Any]])
async def get_triade_conluio_triangulo_licitatorio(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('triades', 'clustering', 'valor', 'contratos')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Conluio Triádico Hermético em Certames Licitatórios (Watts-Strogatz Clustering & Triadic Closure)."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_triade_conluio_triangulo_licitatorio",
        order_by=order_by,
        order_dir=order_dir,
        limit=limit,
        offset=offset,
    )


@router.get("/operador-ponte-betweenness-centrality", response_model=list[dict[str, Any]])
async def get_operador_ponte_betweenness_centrality(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('betweenness', 'valor', 'contratos')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Intermediação de Cartel por Fornecedor Hub Estratégico (Betweenness Centrality)."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_operador_ponte_betweenness_centrality",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        limit=limit,
        offset=offset,
    )


@router.get("/servidor-baixa-renda-socio-milionario", response_model=list[dict[str, Any]])
async def get_servidor_baixa_renda_socio_milionario(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('desproporcao', 'valor', 'salario')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Volume mínimo contratado", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Volume máximo contratado", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Interposição Fraudulenta por Servidor Hipossuficiente (Laranja de Baixa Renda Estrita)."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_servidor_baixa_renda_socio_milionario",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        limit=limit,
        offset=offset,
    )


@router.get("/licitante-unico-competitivo", response_model=list[dict[str, Any]])
async def get_licitante_unico_competitivo(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('certames', 'valor', 'fornecedor', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do edital/contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Licitante Único Recorrente em Certames Competitivos no PNCP (Art. 5º Lei 14.133/21)."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_licitante_unico_competitivo",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/cancelamento-concorrente-edital", response_model=list[dict[str, Any]])
async def get_cancelamento_concorrente_edital(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('cancelados', 'valor', 'fornecedor', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do edital/contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Cancelamento ou Inabilitação de Concorrente em Pregão/Concorrência (Art. 59 Lei 14.133/21)."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_cancelamento_concorrente_edital",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/co-vencedor-recorrente-competitivo", response_model=list[dict[str, Any]])
async def get_co_vencedor_recorrente_competitivo(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('editais', 'valor', 'fornecedor', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do edital/contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Co-Vencedor / Parceiro Recorrente em Editais Competitivos (Art. 337-F CP / Lei 12.529/11)."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_co_vencedor_recorrente_competitivo",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )


@router.get("/proposta-no-teto-competitivo", response_model=list[dict[str, Any]])
async def get_proposta_no_teto_competitivo(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'percentual', 'estimado', 'fornecedor', 'data')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do edital/contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Proposta Aderente ao Teto Estimado em Certame Competitivo (Art. 11, III Lei 14.133/21)."""
    return await execute_filtered_tcc_query(
        session,
        "tcc_proposta_no_teto_competitivo",
        order_by=order_by,
        order_dir=order_dir,
        min_value=min_value,
        max_value=max_value,
        ano=ano,
        limit=limit,
        offset=offset,
    )
