import pytest
from httpx import AsyncClient, ASGITransport
from neo4j import AsyncGraphDatabase
from bracc.main import app

@pytest.mark.asyncio
async def test_cover_bidding_endpoint() -> None:
    import os
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "changeme")
    driver = AsyncGraphDatabase.driver(uri, auth=(user, password))
    app.state.neo4j_driver = driver
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/v1/tcc/cover-bidding?limit=5")
            assert resp.status_code == 200
            data = resp.json()
            assert isinstance(data, list)
            if data:
                item = data[0]
                assert "nome_fornecedor_vencedor" in item
                assert "cnpj_fornecedor_vencedor" in item
                assert "nome_fornecedor_cobertura" in item
                assert "cnpj_fornecedor_cobertura" in item
                assert "total_disputas_juntos" in item
                assert "volume_financeiro_vencedor" in item
    finally:
        await driver.close()
