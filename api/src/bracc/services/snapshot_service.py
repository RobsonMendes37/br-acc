import asyncio
import json
import logging
import shutil
import time
from datetime import datetime, timezone
from typing import Any

from bracc.services.snapshot_contract_matrix_service import (
    _format_date_br,
    _safe_fmt_currency,
    compute_and_save_contract_risk_snapshot,
    find_contract_risk_entry,
    format_contract_anomaly_highlight,
    get_consolidated_contract_risk,
)
from bracc.services.snapshot_core_service import (
    CATEGORY_QUERY_MAP,
    SnapshotJobStatus,
    _job_lock,
    _job_status,
    compute_query_file_hash,
    compute_records_hash,
    execute_single_category_snapshot,
    get_direct_session,
    get_job_status,
    get_query_total_count,
    get_snapshot_manifest,
    get_snapshot_summary,
    get_snapshots_dir,
)
from bracc.services.snapshot_pagination_service import (
    _filtered_query_cache,
    build_query_components,
    execute_category_query_full,
    get_snapshot_records_paginated,
    infer_contract_dataset,
    infer_contract_year,
    stream_category_csv,
)
from bracc.services.snapshot_vendor_matrix_service import (
    compute_and_save_vendor_risk_snapshot,
    find_vendor_risk_entry,
    get_consolidated_vendor_risk,
)

logger = logging.getLogger(__name__)


async def run_snapshot_generation_job(limit_per_category: int = 2500) -> dict[str, Any]:
    """Job assíncrono em background que gera snapshots das 90 tipologias de forma sequencial."""
    if _job_status.running:
        raise RuntimeError("Uma geração de snapshots já está em andamento.")

    async with _job_lock:
        base_dir = get_snapshots_dir()
        lock_file = base_dir / ".lock"
        if lock_file.exists():
            # Verifica se o lock é antigo (> 1 hora)
            try:
                mtime = lock_file.stat().st_mtime
                if time.time() - mtime > 3600:
                    lock_file.unlink()
                else:
                    raise RuntimeError("Arquivo .lock ativo indica geração em andamento.")
            except Exception:
                pass

        try:
            lock_file.write_text(datetime.now(timezone.utc).isoformat())
            _job_status.running = True
            _job_status.progress = 0
            _job_status.total = len(CATEGORY_QUERY_MAP)
            _job_status.started_at = datetime.now(timezone.utc).isoformat()
            _job_status.completed_at = None
            _job_status.error = None
            _job_status.duration_sec = None

            staging_dir = base_dir / "staging"
            if staging_dir.exists():
                shutil.rmtree(staging_dir)
            staging_dir.mkdir(parents=True, exist_ok=True)

            t_start = time.perf_counter()
            manifest_tipologias: dict[str, Any] = {}

            # Carrega manifest do hist_1 para comparar hashes e flags
            atual_manifest_path = base_dir / "atual" / "manifest.json"
            prev_hashes: dict[str, str] = {}
            if atual_manifest_path.exists():
                try:
                    with open(atual_manifest_path, "r", encoding="utf-8") as f:
                        prev_manifest = json.load(f)
                        for k, v in prev_manifest.get("tipologias", {}).items():
                            prev_hashes[k] = v.get("hash_resultado", "")
                except Exception as e:
                    logger.warning("Falha ao ler manifest atual anterior: %s", e)

            # Execução sequencial para proteger o heap do Neo4j
            categories_list = list(CATEGORY_QUERY_MAP.items())
            for idx, (cat_id, q_name) in enumerate(categories_list):
                _job_status.current_category = cat_id
                _job_status.progress = idx + 1
                _job_status.percentage = round(((idx + 1) / len(categories_list)) * 100, 1)

                async with get_direct_session() as session:
                    records, meta = await execute_single_category_snapshot(
                        session, cat_id, q_name, limit=limit_per_category, timeout=45.0
                    )

                # Salva o arquivo de registros
                cat_file = staging_dir / f"{cat_id}.json"
                with open(cat_file, "w", encoding="utf-8") as f:
                    json.dump(records, f, ensure_ascii=False)

                # Verifica se houve alteração em relação à versão anterior
                is_updated = False
                if cat_id in prev_hashes and prev_hashes[cat_id] != meta["hash_resultado"]:
                    is_updated = True
                meta["atualizado"] = is_updated

                manifest_tipologias[cat_id] = meta
                # Breve pausa para o GC do Neo4j e liberação de conexões
                await asyncio.sleep(0.05)

            total_duration = time.perf_counter() - t_start

            manifest = {
                "gerado_em": datetime.now(timezone.utc).isoformat(),
                "duracao_total_seg": round(total_duration, 2),
                "total_tipologias": len(categories_list),
                "tipologias_ok": sum(1 for m in manifest_tipologias.values() if m["status"] == "ok"),
                "tipologias_erro": sum(1 for m in manifest_tipologias.values() if m["status"] == "erro"),
                "tipologias": manifest_tipologias,
            }

            with open(staging_dir / "manifest.json", "w", encoding="utf-8") as f:
                json.dump(manifest, f, indent=2, ensure_ascii=False)

            try:
                from bracc.services.snapshot_matrix_index_service import build_and_save_matrices_db

                compute_and_save_vendor_risk_snapshot(staging_dir)
                compute_and_save_contract_risk_snapshot(staging_dir)
                build_and_save_matrices_db(staging_dir)
            except Exception as e:
                logger.error("Erro ao consolidar matrizes de risco no staging: %s", e)

            # ROTAÇÃO ATÔMICA DAS 3 VERSÕES:
            # staging -> atual
            # atual -> hist_1
            # hist_1 -> hist_2
            hist_2 = base_dir / "hist_2"
            hist_1 = base_dir / "hist_1"
            atual = base_dir / "atual"

            if hist_2.exists():
                shutil.rmtree(hist_2)
            if hist_1.exists():
                hist_1.rename(hist_2)
            if atual.exists():
                atual.rename(hist_1)
            staging_dir.rename(atual)

            _job_status.running = False
            _job_status.completed_at = datetime.now(timezone.utc).isoformat()
            _job_status.duration_sec = round(total_duration, 2)
            _job_status.last_result = manifest

            logger.info("Snapshots gerados e rotacionados com sucesso em %.2fs", total_duration)
            return manifest

        except Exception as exc:
            logger.exception("Falha crítica no job de snapshot: %s", exc)
            _job_status.running = False
            _job_status.error = str(exc)
            raise
        finally:
            if lock_file.exists():
                lock_file.unlink(missing_ok=True)


__all__ = [
    "CATEGORY_QUERY_MAP",
    "SnapshotJobStatus",
    "_filtered_query_cache",
    "_format_date_br",
    "_job_lock",
    "_job_status",
    "_safe_fmt_currency",
    "build_query_components",
    "compute_and_save_contract_risk_snapshot",
    "compute_and_save_vendor_risk_snapshot",
    "compute_query_file_hash",
    "compute_records_hash",
    "execute_category_query_full",
    "execute_single_category_snapshot",
    "find_contract_risk_entry",
    "find_vendor_risk_entry",
    "format_contract_anomaly_highlight",
    "get_consolidated_contract_risk",
    "get_consolidated_vendor_risk",
    "get_direct_session",
    "get_job_status",
    "get_query_total_count",
    "get_snapshot_manifest",
    "get_snapshot_records_paginated",
    "get_snapshot_summary",
    "get_snapshots_dir",
    "infer_contract_dataset",
    "infer_contract_year",
    "run_snapshot_generation_job",
    "stream_category_csv",
]
