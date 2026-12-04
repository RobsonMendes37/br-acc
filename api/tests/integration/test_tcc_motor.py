import pytest
from httpx import AsyncClient


pytestmark = pytest.mark.integration


@pytest.fixture
async def live_client():
    async with AsyncClient(base_url="http://localhost:8000", timeout=30.0) as client:
        yield client


@pytest.mark.anyio
async def test_tcc_search_fornecedor(live_client: AsyncClient) -> None:
    """Verifica se a busca fulltext localiza o fornecedor por nome."""
    response = await live_client.get("/api/v1/search", params={"q": "Petrogas"})
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    target = next((r for r in data["results"] if r.get("document") == "11310685000270"), None)
    assert target is not None
    assert target["type"] == "fornecedor"
    assert "PETROGAS" in target["name"].upper()
    assert target["document"] == "11310685000270"
    assert "id" in target


@pytest.mark.anyio
async def test_tcc_graph_expansion(live_client: AsyncClient) -> None:
    """Verifica a expansão de grafo do fornecedor Petrogas, checando nós e relacionamentos PNCP/CEIS."""
    # 1. Buscar o ID do nó
    search_res = await live_client.get("/api/v1/search", params={"q": "Petrogas"})
    assert search_res.status_code == 200
    target = next((r for r in search_res.json()["results"] if r.get("document") == "11310685000270"), None)
    assert target is not None
    petrogas_id = target["id"]

    # 2. Expandir o grafo
    response = await live_client.get(f"/api/v1/graph/{petrogas_id}", params={"depth": 2})
    assert response.status_code == 200
    graph = response.json()

    assert graph["center_id"] == petrogas_id
    node_types = {n["type"] for n in graph["nodes"]}
    assert "fornecedor" in node_types
    assert "contrato" in node_types
    assert "edital" in node_types
    assert "sancao_ceis" in node_types

    rel_types = {e["type"] for e in graph["edges"]}
    assert "ASSINOU" in rel_types
    assert "GERADO_POR" in rel_types
    assert "POSSUI_SANCAO" in rel_types


@pytest.mark.anyio
async def test_tcc_entity_by_element_id(live_client: AsyncClient) -> None:
    """Verifica o endpoint de resolução de entidade por elementId do Neo4j."""
    search_res = await live_client.get("/api/v1/search", params={"q": "Petrogas"})
    target = next((r for r in search_res.json()["results"] if r.get("document") == "11310685000270"), None)
    assert target is not None
    petrogas_id = target["id"]

    response = await live_client.get(f"/api/v1/entity/by-element-id/{petrogas_id}")
    assert response.status_code == 200
    entity = response.json()
    assert entity["id"] == petrogas_id
    assert entity["type"] == "fornecedor"
    assert entity["properties"]["cnpj"] == "11310685000270"


@pytest.mark.anyio
async def test_tcc_inidoneidade_anomalia(live_client: AsyncClient) -> None:
    """Verifica a anomalia de inidoneidade (contrato assinado durante sanção ativa)."""
    response = await live_client.get("/api/v1/tcc/inidoneidade")
    assert response.status_code == 200
    records = response.json()
    assert len(records) > 0
    first = records[0]
    assert "id_contrato" in first
    assert "nome_fornecedor" in first
    assert "punicao" in first
    assert "id_no_contrato" in first
    assert "id_no_fornecedor" in first


@pytest.mark.anyio
async def test_tcc_sobrepreco_anomalia(live_client: AsyncClient) -> None:
    """Verifica a anomalia de sobrepreço (valor executado superior ao orçado)."""
    response = await live_client.get("/api/v1/tcc/sobrepreco")
    assert response.status_code == 200
    records = response.json()
    assert len(records) > 0
    first = records[0]
    assert first["valor_executado"] > first["valor_orcado"]
    assert first["acrescimento_percentual"] > 0
    assert "id_no_contrato" in first
    assert "id_no_fornecedor" in first


@pytest.mark.anyio
async def test_tcc_fuga_modalidade_anomalia(live_client: AsyncClient) -> None:
    """Verifica a anomalia de fuga de modalidade (dispensas que estouram o teto da lei)."""
    response = await live_client.get("/api/v1/tcc/fuga-modalidade")
    assert response.status_code == 200
    records = response.json()
    assert len(records) > 0
    first = records[0]
    assert first["valor_irregular"] > first["teto_lei_vigente"]
    assert "id_no_contrato" in first
    assert "id_no_fornecedor" in first


@pytest.mark.anyio
async def test_tcc_cronologia_reversa_anomalia(live_client: AsyncClient) -> None:
    """Verifica a anomalia de cronologia reversa (assinatura antes da publicação)."""
    response = await live_client.get("/api/v1/tcc/cronologia-reversa")
    assert response.status_code == 200
    records = response.json()
    assert len(records) > 0
    first = records[0]
    assert "data_assinatura" in first
    assert "data_publicacao" in first
    assert "id_no_contrato" in first
    assert "id_no_fornecedor" in first
