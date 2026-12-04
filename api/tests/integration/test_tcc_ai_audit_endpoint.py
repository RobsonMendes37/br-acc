import pytest
from httpx import AsyncClient, ASGITransport
from neo4j import AsyncGraphDatabase
from bracc.main import app

@pytest.mark.asyncio
async def test_post_auditor_virtual_endpoint() -> None:
    import os
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "changeme")
    driver = AsyncGraphDatabase.driver(uri, auth=(user, password))
    app.state.neo4j_driver = driver
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # 1. Pega um contrato/fornecedor qualquer
            resp_list = await client.get("/api/v1/tcc/cronologia-reversa?limit=1")
            assert resp_list.status_code == 200
            data_list = resp_list.json()
            if not data_list:
                pytest.skip("Nenhum dado retornado para teste de auditor virtual")
            target_id = data_list[0].get("id_no_contrato") or data_list[0].get("id_no_fornecedor")
            if not target_id:
                pytest.skip("target_id não encontrado no registro")

            # 2. Chama o auditor virtual
            resp = await client.post(f"/api/v1/tcc/auditor-virtual/{target_id}")
            assert resp.status_code == 200
            data = resp.json()
            assert "target_id" in data
            assert "score_risco" in data
            assert "parecer_markdown" in data
            assert "modelo_utilizado" in data
            assert len(data["parecer_markdown"]) > 50
    finally:
        await driver.close()
