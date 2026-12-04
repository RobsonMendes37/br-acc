import asyncio
import json
import logging
from pathlib import Path
from bracc.services.snapshot_service import (
    CATEGORY_QUERY_MAP,
    get_snapshots_dir,
    get_query_total_count,
    get_direct_session,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def main():
    base_dir = get_snapshots_dir()
    manifest_path = base_dir / "atual" / "manifest.json"
    if not manifest_path.exists():
        print("Manifest não encontrado:", manifest_path, flush=True)
        return

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    tipologias = manifest.get("tipologias", {})
    categories_to_check = [
        (cat_id, q_name)
        for cat_id, q_name in CATEGORY_QUERY_MAP.items()
        if cat_id in tipologias and tipologias[cat_id].get("count", 0) >= 2500
    ]

    print(f"Iniciando cálculo de contagem real para {len(categories_to_check)} tipologias...", flush=True)

    success_count = 0
    async with get_direct_session() as session:
        for idx, (cat_id, q_name) in enumerate(categories_to_check, start=1):
            meta = tipologias[cat_id]
            curr_count = meta.get("count", 0)
            sample_count = meta.get("sample_count", curr_count)
            print(f"[{idx}/{len(categories_to_check)}] {cat_id} ({q_name}) - Contagem anterior: {curr_count}...", end=" ", flush=True)

            try:
                real_count = await get_query_total_count(session, q_name, timeout=45.0)
                meta["count"] = real_count
                meta["sample_count"] = sample_count
                success_count += 1
                print(f"-> REAL: {real_count:,}", flush=True)

                # Salva incrementalmente para garantir persistência mesmo em interrupção
                with open(manifest_path, "w", encoding="utf-8") as f:
                    json.dump(manifest, f, indent=2, ensure_ascii=False)
            except Exception as e:
                print(f"-> ERRO: {e}", flush=True)

    print(f"\nFinalizado com sucesso! {success_count}/{len(categories_to_check)} tipologias atualizadas com contagem real.", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
