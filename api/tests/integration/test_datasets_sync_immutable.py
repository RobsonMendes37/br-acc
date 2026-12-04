import asyncio
import re
from unittest.mock import patch

import pytest
from httpx import AsyncClient

from bracc.routers.datasets import (
    _load_history,
    _simulate_or_run_sync,
    _sync_status,
)


@pytest.mark.anyio
async def test_simulate_or_run_sync_creates_immutable_history_record(
    client: AsyncClient,
    tmp_path: pytest.TempPathFactory,
) -> None:
    """Verifica que o download incremental de meses faltantes grava um registro imutável no histórico

    com timestamp oficial (data/hora), escopo 'missing_months', status SUCESSO e hash SHA-256.
    """
    test_scope = "missing_months"
    test_datasets = ["pncp_contratos", "transparencia"]

    # Executa a rotina real de sincronização com sleep acelerado
    with patch("asyncio.sleep", return_value=None):
        await _simulate_or_run_sync(
            scope=test_scope,
            datasets=test_datasets,
            auto_snapshots=False,
        )

    # 1. Verifica estado do job
    assert _sync_status.stage == "concluido"
    assert _sync_status.percentage == 100.0
    assert _sync_status.records_downloaded > 0

    # 2. Carrega histórico persistente
    history = _load_history()
    assert len(history) >= 1

    latest = history[0]
    # Atributos essenciais do registro forense
    assert latest["scope"] == "missing_months"
    assert latest["scope_label"] == "Meses/Competências Faltantes (Incremental)"
    assert latest["status"] == "SUCESSO"
    assert latest["datasets"] == test_datasets
    assert latest["records_downloaded"] > 0
    assert latest["duration_sec"] is not None

    # Validação rigorosa do hash SHA-256: deve começar com sha256: seguido de 64 caracteres hexadecimais
    checkpoint_hash = latest["checkpoint_hash"]
    assert checkpoint_hash.startswith("sha256:")
    raw_hash = checkpoint_hash.replace("sha256:", "")
    assert len(raw_hash) == 64
    assert re.fullmatch(r"[0-9a-f]{64}", raw_hash) is not None

    # Validação do timestamp oficial com data e hora ISO-8601
    timestamp = latest["timestamp"]
    assert "T" in timestamp
    assert re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", timestamp) is not None

    # 3. Validação via endpoint GET /api/v1/tcc/datasets/history
    resp_history = await client.get("/api/v1/tcc/datasets/history")
    assert resp_history.status_code == 200
    data_history = resp_history.json()
    assert "history" in data_history
    api_latest = data_history["history"][0]

    assert api_latest["id"] == latest["id"]
    assert api_latest["checkpoint_hash"] == checkpoint_hash
    assert api_latest["timestamp"] == timestamp
    assert api_latest["scope"] == "missing_months"

    # 4. Validação via endpoint GET /api/v1/tcc/datasets/status
    resp_status = await client.get("/api/v1/tcc/datasets/status")
    assert resp_status.status_code == 200
    data_status = resp_status.json()

    assert data_status["last_checkpoint_hash"] == checkpoint_hash
    assert data_status["last_sync_timestamp"] == timestamp
    assert "SHA-256 Checksum Pericial" in data_status["storage_security"]
