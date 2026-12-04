"""Testes unitários do índice SQLite (matrices.db) e endpoints paginados."""

import json
from pathlib import Path

from fastapi.testclient import TestClient

from bracc.main import app
from bracc.services import snapshot_core_service, snapshot_matrix_index_service


def _seed_snapshot_dir(base_dir: Path) -> Path:
    atual = base_dir / "atual"
    atual.mkdir(parents=True, exist_ok=True)
    inid_rows = [
        {
            "id_contrato": f"CTR-2025-{i:03d}",
            "cnpj_fornecedor": f"{10000000 + i:08d}000199",
            "nome_fornecedor": f"Empresa Teste {i:03d} Ltda",
            "orgao_nome": "Prefeitura Modelo",
            "orgao_cnpj": "11111111000100",
            "valor_contrato": 500000.0 + i * 10000.0,
            "data_assinatura": "2025-05-10" if i % 2 == 0 else "2018-03-01",
            "id_no_fornecedor": f"4:test-uuid:{100 + i}",
            "id_no_contrato": f"4:test-uuid:{500 + i}",
        }
        for i in range(1, 36)
    ]
    cron_rows = [
        {
            "id_contrato": "CTR-2025-001",
            "cnpj_fornecedor": "10000001000199",
            "nome_fornecedor": "Empresa Teste 001 Ltda",
            "orgao_nome": "Prefeitura Modelo",
            "orgao_cnpj": "11111111000100",
            "valor_contrato": 12500000.0,
            "data_assinatura": "2025-05-10",
            "dias_entre_edital_e_contrato": -5,
            "id_no_fornecedor": "4:test-uuid:101",
            "id_no_contrato": "4:test-uuid:501",
        }
    ]
    (atual / "inidoneidade.json").write_text(json.dumps(inid_rows), encoding="utf-8")
    (atual / "cronologia.json").write_text(json.dumps(cron_rows), encoding="utf-8")
    (atual / "manifest.json").write_text(
        json.dumps({"gerado_em": "2026-11-27T00:00:00Z", "tipologias": {}}),
        encoding="utf-8",
    )
    return atual


def test_matrices_db_paginates_all_records_and_filters(
    tmp_path: Path, monkeypatch
) -> None:
    _seed_snapshot_dir(tmp_path)
    monkeypatch.setattr(snapshot_core_service, "get_snapshots_dir", lambda: tmp_path)
    monkeypatch.setattr(
        snapshot_matrix_index_service, "get_snapshots_dir", lambda: tmp_path
    )

    dash = snapshot_matrix_index_service.get_vendors_dashboard()
    assert dash["total"] == 35
    assert dash["topEntityRef"] == "4:test-uuid:101"

    p2 = snapshot_matrix_index_service.query_vendors_paginated(page=2, page_size=20)
    assert p2["total"] == 35
    assert p2["total_pages"] == 2
    assert len(p2["items"]) == 15
    assert "vendors" not in p2
    assert p2["facets"] is None
    assert p2["items"][0]["contratosIds"] == []
    assert p2["items"][0]["anomalias"][0]["items"] == []

    p2_facets = snapshot_matrix_index_service.query_vendors_paginated(
        page=1, page_size=5, include_facets=True
    )
    assert p2_facets["facets"] is not None
    assert "PNCP" in p2_facets["facets"]["availableDatasets"]

    detail = snapshot_matrix_index_service.get_vendor_detail(cnpj="10000001000199")
    assert detail is not None
    assert len(detail["contratosIds"]) >= 1
    assert len(detail["anomalias"][0]["items"]) >= 1

    filtered = snapshot_matrix_index_service.query_vendors_paginated(
        search="035", family="SANCOES", year="2018"
    )
    assert filtered["total"] == 1
    assert filtered["items"][0]["cnpj"] == "10000035000199"

    c_range = snapshot_matrix_index_service.query_contracts_paginated(
        value_ranges=["10m_plus"]
    )
    assert c_range["total"] == 1
    assert "contracts" not in c_range
    assert c_range["facets"] is None
    assert c_range["items"][0]["idContrato"] == "CTR-2025-001"


def test_snapshot_matrix_http_endpoints(tmp_path: Path, monkeypatch) -> None:
    _seed_snapshot_dir(tmp_path)
    monkeypatch.setattr(snapshot_core_service, "get_snapshots_dir", lambda: tmp_path)
    monkeypatch.setattr(
        snapshot_matrix_index_service, "get_snapshots_dir", lambda: tmp_path
    )

    client = TestClient(app)

    r_vd = client.get("/api/v1/tcc/snapshots/fornecedores/dashboard")
    assert r_vd.status_code == 200
    assert r_vd.json()["total"] == 35

    r_vp = client.get(
        "/api/v1/tcc/snapshots/fornecedores?page=2&page_size=10&sort=value_desc"
    )
    assert r_vp.status_code == 200
    body_v = r_vp.json()
    assert body_v["total"] == 35
    assert len(body_v["items"]) == 10
    assert "vendors" not in body_v
    assert body_v["facets"] is None
    assert body_v["items"][0]["contratosIds"] == []

    r_vp_facets = client.get(
        "/api/v1/tcc/snapshots/fornecedores?page=1&page_size=5&include_facets=true"
    )
    assert r_vp_facets.status_code == 200
    assert r_vp_facets.json()["facets"] is not None

    r_vdet = client.get(
        "/api/v1/tcc/snapshots/fornecedores/detalhe?cnpj=10000001000199"
    )
    assert r_vdet.status_code == 200
    body_vdet = r_vdet.json()
    assert body_vdet["cnpj"] == "10000001000199"
    assert len(body_vdet["contratosIds"]) >= 1
    assert len(body_vdet["anomalias"][0]["items"]) >= 1

    r_cd = client.get("/api/v1/tcc/snapshots/contratos/dashboard")
    assert r_cd.status_code == 200
    assert r_cd.json()["total"] == 35

    r_cp = client.get("/api/v1/tcc/snapshots/contratos?page=1&page_size=5&year=older")
    assert r_cp.status_code == 200
    body_c = r_cp.json()
    assert body_c["total"] == 17
    assert "contracts" not in body_c
    assert body_c["facets"] is None

    r_csv = client.get(
        "/api/v1/tcc/snapshots/fornecedores/export?family=SANCOES&max_rows=5"
    )
    assert r_csv.status_code == 200
    assert "text/csv" in r_csv.headers["content-type"]
    assert "Empresa Teste" in r_csv.text
