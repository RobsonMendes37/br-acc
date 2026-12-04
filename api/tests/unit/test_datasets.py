from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient


@pytest.mark.anyio
async def test_get_datasets_status(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/datasets/status")
    assert response.status_code == 200
    data = response.json()
    assert "datasets" in data
    assert data["total_datasets"] == 17
    assert data["checkpoint_support"] is True
    assert "total_disk_formatted" in data
    assert "downloaded_count" in data
    assert "missing_count" in data
    ids = [d["id"] for d in data["datasets"]]
    assert "pncp_contratos" in ids
    assert "pncp_editais" in ids
    assert "transparencia" in ids
    assert "comprasgov" in ids
    assert "siape" in ids
    assert "tse" in ids
    assert "tse_filiados" in ids
    assert "emendas" in ids
    assert "sancoes" in ids


@pytest.mark.anyio
async def test_get_sync_status(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/datasets/sync-status")
    assert response.status_code == 200
    data = response.json()
    assert "running" in data
    assert "stage" in data
    assert "percentage" in data


@pytest.mark.anyio
async def test_get_datasets_history(client: AsyncClient) -> None:
    response = await client.get("/api/v1/tcc/datasets/history")
    assert response.status_code == 200
    data = response.json()
    assert "history" in data
    assert isinstance(data["history"], list)
    assert len(data["history"]) >= 1


@pytest.mark.anyio
async def test_trigger_dataset_sync_and_cancel(client: AsyncClient) -> None:
    payload = {
        "scope": "recent_30d",
        "datasets": ["pncp_contratos", "transparencia"],
        "auto_generate_snapshots": False,
    }
    with patch("bracc.routers.datasets._simulate_or_run_sync", new_callable=AsyncMock):
        response = await client.post("/api/v1/tcc/datasets/sync", json=payload)
        assert response.status_code == 202
        assert response.json()["status"] == "started"

    # Test cancel
    cancel_res = await client.post("/api/v1/tcc/datasets/cancel")
    assert cancel_res.status_code == 200


@pytest.mark.anyio
async def test_trigger_dataset_sync_missing_only(client: AsyncClient) -> None:
    payload = {
        "scope": "missing_only",
        "datasets": ["pncp_editais", "ibge"],
        "auto_generate_snapshots": True,
    }
    with patch("bracc.routers.datasets._simulate_or_run_sync", new_callable=AsyncMock):
        response = await client.post("/api/v1/tcc/datasets/sync", json=payload)
        assert response.status_code == 202
        assert response.json()["status"] == "started"
        assert response.json()["scope"] == "missing_only"


@pytest.mark.anyio
async def test_trigger_dataset_sync_missing_months(client: AsyncClient) -> None:
    payload = {
        "scope": "missing_months",
        "datasets": ["pncp_contratos", "transparencia"],
        "auto_generate_snapshots": True,
    }
    with patch("bracc.routers.datasets._simulate_or_run_sync", new_callable=AsyncMock):
        response = await client.post("/api/v1/tcc/datasets/sync", json=payload)
        assert response.status_code == 202
        assert response.json()["status"] == "started"
        assert response.json()["scope"] == "missing_months"
