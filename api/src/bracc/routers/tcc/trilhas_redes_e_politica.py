from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Query
from neo4j import AsyncSession

from bracc.dependencies import get_session
from bracc.services.tcc_query_service import execute_filtered_tcc_query

router = APIRouter()


@router.get("/candidato-socio-contratado", response_model=list[dict[str, Any]])
async def get_candidato_socio_contratado(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'candidato', 'fornecedor', 'contratos')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor total de contratos mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor total de contratos máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano da eleição do candidato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Tipologia: Candidato a cargo público que é sócio de empresa detentora de contratos governamentais."""
    return await execute_filtered_tcc_query(
        session, "tcc_candidato_socio_contratado",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/socio-filiado-partido", response_model=list[dict[str, Any]])
async def get_socio_filiado_partido(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'socio', 'fornecedor', 'partido', 'contratos')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor total de contratos mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor total de contratos máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano da filiação partidária", ge=1980, le=2030)] = None,
    partido: Annotated[str | None, Query(description="Sigla do partido político")] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Tipologia (Trilha T16): Sócio de empresa fornecedora filiado a partido político com contratos públicos."""
    return await execute_filtered_tcc_query(
        session, "tcc_socio_filiado_partido",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset, partido=partido,
    )


@router.get("/emenda-fornecedor-sancionado", response_model=list[dict[str, Any]])
async def get_emenda_fornecedor_sancionado(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'emenda', 'autor', 'fornecedor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor repassado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor repassado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano da emenda orçamentária", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Tipologia: Recursos federais de Emendas Parlamentares repassados a fornecedores sancionados (CEIS/CNEP/CEPIM)."""
    return await execute_filtered_tcc_query(
        session, "tcc_emenda_fornecedor_sancionado",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/conluio-propostas-socios-comuns", response_model=list[dict[str, Any]])
async def get_conluio_propostas_socios_comuns(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'socio', 'empresa_1', 'empresa_2', 'ano')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor da proposta mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor da proposta máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do edital da disputa", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Tipologia: Conluio em lances e propostas licitatórias entre empresas que possuem sócio ou administrador em comum."""
    return await execute_filtered_tcc_query(
        session, "tcc_conluio_propostas_socios_comuns",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/triangulo-doador-contratado", response_model=list[dict[str, Any]])
async def get_triangulo_doador_contratado(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'doador', 'candidato', 'fornecedor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor total contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor total contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano da doação eleitoral", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Tipologia: O Triângulo de Ouro - Sócio de empresa contratada pelo Estado que doou para campanha eleitoral."""
    return await execute_filtered_tcc_query(
        session, "tcc_triangulo_doador_contratado",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/outliers-preco-compras", response_model=list[dict[str, Any]])
async def get_outliers_preco_compras(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data', 'fornecedor', 'orgao')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor de contrato mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor de contrato máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano da assinatura do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Tipologia: Contratações Públicas com Outliers de Preço ou Valores Hiperbólicos."""
    return await execute_filtered_tcc_query(
        session, "tcc_outliers_preco_contratos",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/ciclos-financeiros", response_model=list[dict[str, Any]])
async def get_ciclos_financeiros(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'doador', 'candidato')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor de contrato mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor de contrato máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano de referência", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Tipologia: Detecção de Ciclos e Fluxos de Dinheiro em Grafos de Compras e Campanhas."""
    return await execute_filtered_tcc_query(
        session, "tcc_ciclos_financeiros",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/operador-central", response_model=list[dict[str, Any]])
async def get_operador_central(
    session: Annotated[AsyncSession, Depends(get_session)],
    min_empresas: Annotated[int, Query(description="Número mínimo de fornecedores controlados", ge=2, le=50)] = 2,
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('empresas', 'contratos', 'valor', 'operador')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor acumulado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor acumulado máximo", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Detecção de Operadores Centrais (Hub Societário / Vértice de Articulação de Tarjan).
    
    Fundamentação Legal:
      - Art. 14, IV da Lei nº 14.133/2021 (Vedação de empresas sob controle comum concorrendo).
      - Art. 5º, IV, 'a' e 'e' da Lei nº 12.846/2013 (Lei Anticorrupção).
      - Art. 337-F do Código Penal (Frustração do caráter competitivo de licitação).
      - Acórdãos TCU nº 1.793/2011 e nº 1.798/2024-Plenário (Atuação coordenada de empresas com sócios em comum).
    """
    return await execute_filtered_tcc_query(
        session, "tcc_operador_central",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        limit=limit, offset=offset, min_empresas=min_empresas,
    )


@router.get("/cartel-comunidades", response_model=list[dict[str, Any]])
async def get_cartel_comunidades(
    session: Annotated[AsyncSession, Depends(get_session)],
    min_empresas: Annotated[int, Query(description="Número mínimo de empresas do cartel no mesmo órgão", ge=2, le=50)] = 2,
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('comunidade', 'valor', 'contratos', 'articulador')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor acumulado mínimo do grupo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor acumulado máximo do grupo", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Detecção de Cartéis e Comunidades Conspiratórias no Mesmo Órgão (Biconnected Components).
    
    Fundamentação Legal:
      - Art. 36, I e § 3º, I da Lei nº 12.529/2011 (Lei de Defesa da Concorrência - CADE).
      - Art. 14, IV c/c Art. 9º, I da Lei nº 14.133/2021 (Vedação de fraude concorrencial).
      - Art. 337-F e Art. 337-I do Código Penal (Frustração do caráter competitivo e perturbação de processo licitatório).
    """
    return await execute_filtered_tcc_query(
        session, "tcc_cartel_comunidades",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        limit=limit, offset=offset, min_empresas=min_empresas,
    )


@router.get("/empresas-espelho", response_model=list[dict[str, Any]])
async def get_empresas_espelho(
    session: Annotated[AsyncSession, Depends(get_session)],
    min_jaccard: Annotated[float, Query(description="Índice de Jaccard mínimo de sobreposição societária (%)", ge=10.0, le=100.0)] = 50.0,
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('jaccard', 'socios', 'empresa_a', 'empresa_b')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Detecção de Empresas Espelho via Coeficiente de Similaridade de Jaccard Societária.
    
    Fundamentação Legal:
      - Art. 14, IV e Art. 11 da Lei nº 14.133/2021 (Competitividade e simulação de concorrência).
      - Art. 5º, IV, 'a' da Lei nº 12.846/2013 (Lei Anticorrupção).
      - Acórdão 1.793/2011-TCU-Plenário (Fraude por empresas com identidade societária).
    """
    return await execute_filtered_tcc_query(
        session, "tcc_empresas_espelho",
        order_by=order_by, order_dir=order_dir,
        limit=limit, offset=offset, min_jaccard=min_jaccard,
    )


@router.get("/conflito-interesses-doacao", response_model=list[dict[str, Any]])
async def get_conflito_interesses_doacao(
    session: Annotated[AsyncSession, Depends(get_session)],
    ano: Annotated[int | None, Query(description="Ano do contrato ou doação", ge=1990, le=2030)] = None,
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'doacao', 'retorno', 'candidato')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo do contrato", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo do contrato", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Caminho Multipartite de Conflito de Interesses (Doação Eleitoral TSE -> Contratos Públicos Ganho).
    
    Fundamentação Legal:
      - Art. 9º, § 1º e Art. 14, III e IV da Lei nº 14.133/2021 (Moralidade, Impessoalidade e Conflito).
      - Art. 5º da Lei nº 12.813/2013 (Lei de Conflito de Interesses).
      - STF, ADI nº 4.650 (Inconstitucionalidade de doações empresariais e risco de triangulação).
    """
    return await execute_filtered_tcc_query(
        session, "tcc_conflito_interesses_doacao",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/rotacao-temporal-carrossel", response_model=list[dict[str, Any]])
async def get_rotacao_temporal_carrossel(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'contratos', 'fornecedores', 'orgao')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo total do grupo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo total do grupo", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Detecção de Carrossel e Rotação Temporal de Fornecedores.
    
    Literatura Científica:
      - Wachs, Fazekas & Kertész (2021) - Corruption risk in contracting markets (NetSci).
      - Reeves-Latour & Morselli (2017) - Bid-rigging networks in public procurement.
    Fundamentação Legal:
      - Art. 11 e Art. 14, IV da Lei nº 14.133/2021 (Fraude e conluio).
      - Guia de Combate a Cartéis em Licitação do CADE (2016).
      - Diretrizes da OCDE para Combate a Cartéis em Compras Públicas (2025).
    """
    return await execute_filtered_tcc_query(
        session, "tcc_rotacao_temporal_carrossel",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        limit=limit, offset=offset,
    )


@router.get("/hiperconcentracao-orgao", response_model=list[dict[str, Any]])
async def get_hiperconcentracao_orgao(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'contratos', 'fornecedor', 'orgao')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo acumulado", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo acumulado", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Hiperconcentração Orçamentária e Monopólio no Órgão Público.
    
    Literatura Científica:
      - Cingolani (2020) - Collusion and corruption in public procurement.
      - Pourhabibi et al. (2020) - Fraud detection on bipartite networks.
    Fundamentação Legal:
      - Arts. 5º e 11 da Lei nº 14.133/2021 (Impessoalidade, Isonomia e Competitividade).
      - Indicador TCE-PR-09 (Dependência excessiva de fornecedor).
      - Indicador R007 da Open Contracting Partnership (OCP).
    """
    return await execute_filtered_tcc_query(
        session, "tcc_hiperconcentracao_orgao",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        limit=limit, offset=offset,
    )


@router.get("/conluio-cla-familiar", response_model=list[dict[str, Any]])
async def get_conluio_cla_familiar(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'contratos', 'sobrenome', 'orgao')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor total acumulado do clã", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor total acumulado do clã", ge=0)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Conluio por Núcleo Familiar no QSA (Clã Familiar Concorrente).
    
    Literatura Científica / Doutrina:
      - Akoglu, Tong & Koutra (2015) - Graph based anomaly detection.
      - Silva, F. A. (2021) - Engenharia de Grafos no TCU / LabContas.
    Fundamentação Jurisprudencial:
      - Acórdão TCU nº 1.793/2011 - Plenário (Parentesco entre licitantes).
      - Acórdão TCU nº 1.798/2024 - Plenário (Vínculos familiares com indícios convergentes de fraude).
      - Art. 14, IV da Lei nº 14.133/2021 e Art. 337-F do Código Penal.
    """
    return await execute_filtered_tcc_query(
        session, "tcc_conluio_cla_familiar",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        limit=limit, offset=offset,
    )


@router.get("/lei-benford-contratos", response_model=list[dict[str, Any]])
async def get_lei_benford_contratos(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data', 'digito', 'fornecedor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Filtro 49 (OCP R029): Desvio da Lei de Benford e Agrupamento em Limiares de Dispensa."""
    return await execute_filtered_tcc_query(
        session, "tcc_lei_benford_contratos",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/mei-acima-teto", response_model=list[dict[str, Any]])
async def get_mei_acima_teto(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'irregular', 'contratos', 'ano', 'fornecedor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor total mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor total máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano de referência", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Filtro 50 (Trilha 51 / LC 123): MEI com Faturamento Anual Acima do Teto Legal de R$ 81.000."""
    return await execute_filtered_tcc_query(
        session, "tcc_mei_acima_teto",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/salto-quantico-contratos", response_model=list[dict[str, Any]])
async def get_salto_quantico_contratos(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('salto', 'valor', 'dias', 'data', 'fornecedor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor do contrato principal mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor do contrato principal máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Filtro 51 (OCP R052 / Trilha 63): Salto Quântico de Contratação (Fornecedor Cavalo de Troia)."""
    return await execute_filtered_tcc_query(
        session, "tcc_salto_quantico_contratos",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/contrato-sem-edital-competitivo", response_model=list[dict[str, Any]])
async def get_contrato_sem_edital_competitivo(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('valor', 'data', 'fornecedor', 'uf')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Filtro 52 (OCP R063 / TCE-PR-01): Contrato Sem Edital em Modalidade Competitiva."""
    return await execute_filtered_tcc_query(
        session, "tcc_contrato_sem_edital_competitivo",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/morosidade-julgamento", response_model=list[dict[str, Any]])
async def get_morosidade_julgamento(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('dias', 'valor', 'data', 'fornecedor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Filtro 53 (OCP R015): Morosidade Excessiva no Julgamento e Celebração."""
    return await execute_filtered_tcc_query(
        session, "tcc_morosidade_julgamento",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/fracionamento-mesmo-dia", response_model=list[dict[str, Any]])
async def get_fracionamento_mesmo_dia(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('contratos', 'valor', 'data', 'fornecedor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Filtro 54 (Trilha 59 / OCP R011): Fracionamento no Mesmo Dia (Múltiplos Contratos Simultâneos)."""
    return await execute_filtered_tcc_query(
        session, "tcc_fracionamento_mesmo_dia",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/desconto-predatorio-inexequivel", response_model=list[dict[str, Any]])
async def get_desconto_predatorio_inexequivel(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('desconto', 'orcado', 'valor', 'fornecedor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor contratado mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor contratado máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Filtro 55 (OCP R058 / Lei 14.133 Art. 59): Desconto Predatório e Proposta Inexequível (Dumping)."""
    return await execute_filtered_tcc_query(
        session, "tcc_desconto_predatorio_inexequivel",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )


@router.get("/inexigibilidade-recorrente", response_model=list[dict[str, Any]])
async def get_inexigibilidade_recorrente(
    session: Annotated[AsyncSession, Depends(get_session)],
    order_by: Annotated[str | None, Query(description="Campo para ordenação ('total', 'valor', 'data', 'fornecedor')")] = None,
    order_dir: Annotated[Literal["asc", "desc"], Query(description="Direção da ordenação")] = "desc",
    min_value: Annotated[float | None, Query(description="Valor total mínimo", ge=0)] = None,
    max_value: Annotated[float | None, Query(description="Valor total máximo", ge=0)] = None,
    ano: Annotated[int | None, Query(description="Ano do contrato", ge=1990, le=2030)] = None,
    limit: Annotated[int, Query(description="Limite de registros", ge=1, le=1000)] = 500,
    offset: Annotated[int, Query(description="Offset para paginação", ge=0)] = 0,
) -> list[dict[str, Any]]:
    """Filtro 56 (OCP R013 / Trilha 70): Inexigibilidade Recorrente no Mesmo Órgão."""
    return await execute_filtered_tcc_query(
        session, "tcc_inexigibilidade_recorrente",
        order_by=order_by, order_dir=order_dir,
        min_value=min_value, max_value=max_value,
        ano=ano, limit=limit, offset=offset,
    )
