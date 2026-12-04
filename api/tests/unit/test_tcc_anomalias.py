import pytest
from httpx import AsyncClient
from bracc.services.neo4j_service import CypherLoader

# Testa se os arquivos cypher realmente existem no disco (evita crash em producao)
def test_tcc_queries_exist() -> None:
    queries = [
        "tcc_cronologia_reversa",
        "tcc_sobrepreco",
        "tcc_fuga_modalidade",
        "tcc_inidoneidade",
        "tcc_edital_relampago",
        "tcc_dependencia_municipal",
        "tcc_concentracao_mercado",
        "tcc_inexigibilidade_indevida",
        "tcc_vigencia_excessiva",
        "tcc_fracionamento_despesa",
        "tcc_recorrencia_fornecedor_dispensa",
        "tcc_emergencia_calamidade",
        "tcc_diagnostico_entidade",
        "tcc_diagnostico_batch",
        "tcc_captura_orcamentaria_orgao",
        "tcc_servidor_federal_socio",
        "tcc_discrepancia_orcamento_municipal",
        "tcc_servidor_contratado_proprio_orgao",
        "tcc_autoridade_confianca_socia",
        "tcc_servidor_laranja_baixa_renda",
        "tcc_servidor_afastado_contratado",
        "tcc_socio_filiado_partido",
    ]
    for query_name in queries:
        try:
            CypherLoader.load(query_name)
        except FileNotFoundError:
            pytest.fail(f"Faltando o arquivo de query do TCC: {query_name}")
        finally:
            CypherLoader.clear_cache()

@pytest.mark.anyio
async def test_cronologia_reversa_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/cronologia-reversa")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_sobrepreco_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/sobrepreco")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_fuga_modalidade_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/fuga-modalidade")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_inidoneidade_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/inidoneidade")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_edital_relampago_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/edital-relampago")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_dependencia_municipal_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/dependencia-municipal")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_concentracao_mercado_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/concentracao-mercado")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_inexigibilidade_indevida_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/inexigibilidade-indevida")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_vigencia_excessiva_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/vigencia-excessiva")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_fracionamento_despesa_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/fracionamento-despesa")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_recorrencia_fornecedor_dispensa_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/recorrencia-fornecedor-dispensa")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_emergencia_calamidade_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/emergencia-calamidade")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_captura_orcamentaria_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/captura-orcamentaria")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_micro_regras_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/micro-regras")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "regras" in data
    assert data["total"] >= 400

@pytest.mark.anyio
async def test_diagnostico_entidade_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/diagnostico/4:test:1")
    assert response.status_code == 200
    data = response.json()
    assert "target_id" in data
    assert "total_anomalias" in data
    assert "score_risco" in data
    assert isinstance(data["anomalias"], list)

@pytest.mark.anyio
async def test_diagnostico_batch_endpoint(client: AsyncClient) -> None:
    response = await client.post("/api/v1/tcc/diagnostico/batch", json={"entity_ids": ["4:test:1", "4:test:2"]})
    assert response.status_code == 200
    assert isinstance(response.json(), dict)

@pytest.mark.anyio
async def test_servidor_federal_socio_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/servidor-federal-socio")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_discrepancia_orcamento_municipal_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/discrepancia-orcamento-municipal")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_candidato_socio_contratado_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/candidato-socio-contratado")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_socio_filiado_partido_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/socio-filiado-partido")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_emenda_fornecedor_sancionado_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/emenda-fornecedor-sancionado")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.anyio
async def test_conluio_propostas_socios_comuns_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/conluio-propostas-socios-comuns")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.anyio
async def test_servidor_contratado_proprio_orgao_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/servidor-contratado-proprio-orgao")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.anyio
async def test_autoridade_confianca_socia_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/autoridade-confianca-socia")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.anyio
async def test_servidor_laranja_baixa_renda_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/servidor-laranja-baixa-renda")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.anyio
async def test_servidor_afastado_contratado_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/servidor-afastado-contratado")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.anyio
async def test_servidor_gerencia_empresa_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/servidor-gerencia-empresa")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.anyio
async def test_pep_violacao_quarentena_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/pep-violacao-quarentena")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.anyio
async def test_candidato_contratou_fornecedor_campanha_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/candidato-contratou-fornecedor-campanha")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.anyio
async def test_fraude_beneficio_me_epp_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/fraude-beneficio-me-epp")
    assert response.status_code == 200
    assert isinstance(response.json(), list)





