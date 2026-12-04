"""Pacote modular para construção, consulta paginada e exportação CSV do `matrices.db`."""

from bracc.services.matrix_index.builder import build_and_save_matrices_db, ensure_matrices_db
from bracc.services.matrix_index.csv_export import stream_contracts_csv, stream_vendors_csv
from bracc.services.matrix_index.queries import (
    find_contract_risk_entry_sqlite,
    find_vendor_risk_entry_sqlite,
    get_contract_detail,
    get_contracts_dashboard,
    get_vendor_detail,
    get_vendors_dashboard,
    query_contracts_paginated,
    query_vendors_paginated,
)

__all__ = [
    "build_and_save_matrices_db",
    "ensure_matrices_db",
    "find_contract_risk_entry_sqlite",
    "find_vendor_risk_entry_sqlite",
    "get_contract_detail",
    "get_contracts_dashboard",
    "get_vendor_detail",
    "get_vendors_dashboard",
    "query_contracts_paginated",
    "query_vendors_paginated",
    "stream_contracts_csv",
    "stream_vendors_csv",
]
