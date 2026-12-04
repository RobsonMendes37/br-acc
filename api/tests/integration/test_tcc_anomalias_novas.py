import pytest
from httpx import AsyncClient, ASGITransport
from neo4j import AsyncGraphDatabase
from bracc.main import app

ENDPOINTS = [
    "/api/v1/tcc/sancao-cnep",
    "/api/v1/tcc/doacao-eleitoral",
    "/api/v1/tcc/conluio-societario",
    "/api/v1/tcc/cover-bidding",
    "/api/v1/tcc/empresa-bebe",
    "/api/v1/tcc/capital-irrisorio",
    "/api/v1/tcc/endereco-compartilhado",
    "/api/v1/tcc/servidor-punido-socio",
    "/api/v1/tcc/estouro-aditivos",
    "/api/v1/tcc/aditivo-precoce",
    "/api/v1/tcc/homologacao-sem-contrato",
    "/api/v1/tcc/jogo-planilha-aditivos",
    "/api/v1/tcc/licitante-unico",
    "/api/v1/tcc/desclassificacao-menor-preco",
    "/api/v1/tcc/lances-padronizados",
    "/api/v1/tcc/triangulacao-emendas",
    "/api/v1/tcc/doador-dispensa",
    "/api/v1/tcc/carona-srp",
    "/api/v1/tcc/publicacao-fim-de-semana",
    "/api/v1/tcc/objeto-generico",
    "/api/v1/tcc/proposta-limite-sem-desconto",
    "/api/v1/tcc/vigencia-retroativa",
    "/api/v1/tcc/concentracao-orgao-fornecedor",
    "/api/v1/tcc/sancao-cepim",
    "/api/v1/tcc/acordo-leniencia",
    "/api/v1/tcc/pep-socio-contratado",
    "/api/v1/tcc/operador-central",
    "/api/v1/tcc/cartel-comunidades",
    "/api/v1/tcc/empresas-espelho",
    "/api/v1/tcc/conflito-interesses-doacao",
    "/api/v1/tcc/rotacao-temporal-carrossel",
    "/api/v1/tcc/hiperconcentracao-orgao",
    "/api/v1/tcc/conluio-cla-familiar",
    "/api/v1/tcc/lei-benford-contratos",
    "/api/v1/tcc/mei-acima-teto",
    "/api/v1/tcc/salto-quantico-contratos",
    "/api/v1/tcc/contrato-sem-edital-competitivo",
    "/api/v1/tcc/morosidade-julgamento",
    "/api/v1/tcc/fracionamento-mesmo-dia",
    "/api/v1/tcc/desconto-predatorio-inexequivel",
    "/api/v1/tcc/inexigibilidade-recorrente",
]

@pytest.mark.asyncio
async def test_todos_os_novos_endpoints_tcc() -> None:
    import os
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "changeme")
    driver = AsyncGraphDatabase.driver(uri, auth=(user, password))
    app.state.neo4j_driver = driver
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            for ep in ENDPOINTS:
                response = await client.get(f"{ep}?limit=5")
                assert response.status_code == 200, f"Falha no endpoint {ep}: {response.text}"
                data = response.json()
                assert isinstance(data, list), f"Esperava lista no endpoint {ep}, obteve {type(data)}"
                print(f"✅ [HTTP 200] {ep} -> {len(data)} registros retornados.")
    finally:
        await driver.close()
