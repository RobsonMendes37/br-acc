import pytest
from httpx import AsyncClient

from bracc.routers.search import _build_lucene_query_plan


def test_build_lucene_query_plan_partial_and_formatted_cnpj() -> None:
    expected = ["1975884200013^50 OR 1975884200013*", "1975884200013~1"]
    assert _build_lucene_query_plan("1975884200013") == expected
    assert _build_lucene_query_plan("19.758.842/0001-3") == expected


def test_build_lucene_query_plan_long_contract_id_uses_token_and() -> None:
    plan = _build_lucene_query_plan("04892707000100-2-000404/2025")
    assert plan[0] == (
        '"04892707000100 2 000404 2025"^50 OR '
        "(04892707000100 AND 2 AND 000404 AND (2025^10 OR 2025*))"
    )


def test_build_lucene_query_plan_multiword_prefix_core_and_fuzzy() -> None:
    plan = _build_lucene_query_plan("V. F. GOMES CONSTR")
    assert plan[0] == '"v f gomes constr"^50 OR (v AND f AND gomes AND (constr^10 OR constr*))'
    assert plan[1] == '"gomes constr"^20 OR (gomes AND (constr^10 OR constr*))'
    assert "v AND f AND gomes~1 AND constr~1" in plan
    assert "gomes~1 AND constr~1" in plan
    assert plan.index("v AND f AND gomes~1 AND constr~1") < plan.index("gomes~1 AND constr~1")


def test_build_lucene_query_plan_single_word_prefix_and_fuzzy() -> None:
    assert _build_lucene_query_plan("constr") == ["constr^50 OR constr*", "constr~1"]


@pytest.mark.anyio
async def test_search_rejects_short_query(client: AsyncClient) -> None:
    response = await client.get("/api/v1/search?q=a")
    assert response.status_code == 422


@pytest.mark.anyio
async def test_search_rejects_missing_query(client: AsyncClient) -> None:
    response = await client.get("/api/v1/search")
    assert response.status_code == 422


@pytest.mark.anyio
async def test_search_rejects_invalid_page(client: AsyncClient) -> None:
    response = await client.get("/api/v1/search?q=test&page=0")
    assert response.status_code == 422


@pytest.mark.anyio
async def test_search_rejects_oversized_page(client: AsyncClient) -> None:
    response = await client.get("/api/v1/search?q=test&size=200")
    assert response.status_code == 422
