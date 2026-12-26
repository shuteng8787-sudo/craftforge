"""G5 OffcutMind benchmark scenario collector (zero LLM tokens)."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"
sys.path.insert(0, str(HERE))
import optimizer  # noqa: E402

SCENARIOS = [
    {
        "id": "sc-kitchen-cabinet-batch",
        "name": "Kitchen Cabinet Multi-Order (Birch Ply 18mm)",
        "stock_w": 2440, "stock_h": 1220, "stock_cost_usd": 72.0, "kerf": 3,
        "offcuts": [
            {"id": "OC-101", "w": 1100, "h": 720},
            {"id": "OC-102", "w": 900, "h": 600},
            {"id": "OC-103", "w": 1220, "h": 650},
        ],
        "parts": [
            {"label": "SidePanel", "order_id": "ORD-A", "w": 720, "h": 560, "qty": 4, "allow_rotate": True},
            {"label": "Shelf", "order_id": "ORD-A", "w": 860, "h": 500, "qty": 3, "allow_rotate": True},
            {"label": "DrawerFront", "order_id": "ORD-B", "w": 600, "h": 240, "qty": 4, "allow_rotate": True},
            {"label": "BasePanel", "order_id": "ORD-B", "w": 900, "h": 560, "qty": 2, "allow_rotate": True},
        ],
    },
    {
        "id": "sc-bookshelf-shop",
        "name": "Custom Bookshelf + Desk Top (Oak Veneer)",
        "stock_w": 2440, "stock_h": 1220, "stock_cost_usd": 95.0, "kerf": 3,
        "offcuts": [
            {"id": "OC-201", "w": 1400, "h": 650},
            {"id": "OC-202", "w": 1000, "h": 420},
        ],
        "parts": [
            {"label": "DeskTop", "order_id": "ORD-C", "w": 1350, "h": 600, "qty": 1, "allow_rotate": False},
            {"label": "ShelfWide", "order_id": "ORD-D", "w": 960, "h": 320, "qty": 5, "allow_rotate": True},
            {"label": "Divider", "order_id": "ORD-D", "w": 400, "h": 320, "qty": 4, "allow_rotate": True},
        ],
    },
    {
        "id": "sc-signage-acrylic",
        "name": "Retail Display Acrylic Batch",
        "stock_w": 2000, "stock_h": 1000, "stock_cost_usd": 58.0, "kerf": 3,
        "offcuts": [
            {"id": "OC-301", "w": 950, "h": 650},
            {"id": "OC-302", "w": 800, "h": 500},
        ],
        "parts": [
            {"label": "Backplate", "order_id": "ORD-E", "w": 900, "h": 600, "qty": 2, "allow_rotate": True},
            {"label": "Riser", "order_id": "ORD-E", "w": 420, "h": 280, "qty": 4, "allow_rotate": True},
            {"label": "HeaderStrip", "order_id": "ORD-F", "w": 750, "h": 180, "qty": 3, "allow_rotate": True},
        ],
    },
    {
        "id": "sc-packaging-crates",
        "name": "Exhibition Crate Panels (OSB 12mm)",
        "stock_w": 2440, "stock_h": 1220, "stock_cost_usd": 38.0, "kerf": 4,
        "offcuts": [
            {"id": "OC-401", "w": 1220, "h": 850},
        ],
        "parts": [
            {"label": "CrateEnd", "order_id": "ORD-G", "w": 800, "h": 600, "qty": 4, "allow_rotate": True},
            {"label": "CrateLid", "order_id": "ORD-G", "w": 1180, "h": 800, "qty": 2, "allow_rotate": True},
        ],
    },
    {
        "id": "sc-acoustic-slatwall",
        "name": "Acoustic Oak Slat Wall Panels (Grain-Locked)",
        "stock_w": 2440, "stock_h": 1220, "stock_cost_usd": 112.0, "kerf": 3,
        "offcuts": [
            {"id": "OC-501", "w": 2400, "h": 620},
            {"id": "OC-502", "w": 1250, "h": 620},
        ],
        "parts": [
            {"label": "FeatureWallTall", "order_id": "ORD-H", "w": 2360, "h": 580, "qty": 1, "allow_rotate": False},
            {"label": "EntryPanel", "order_id": "ORD-H", "w": 1200, "h": 580, "qty": 2, "allow_rotate": False},
            {"label": "ReturnTrim", "order_id": "ORD-I", "w": 600, "h": 280, "qty": 4, "allow_rotate": True},
        ],
    },
]


def main() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    results = []
    total_saved = 0.0
    for sc in SCENARIOS:
        plan = optimizer.optimize_cutplan(
            sc["parts"], sc["offcuts"], sc["stock_w"], sc["stock_h"], sc["stock_cost_usd"], sc["kerf"]
        )
        total_saved += plan["dollars_saved_usd"]
        results.append({"id": sc["id"], "name": sc["name"], "input": sc, "plan": plan})

    payload = {
        "schema_version": "g5-offcutmind-v1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scenarios_count": len(results),
        "total_dollars_saved_usd": round(total_saved, 2),
        "scenarios": results,
    }
    (DATA_DIR / "sample_cutplans.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = {
        "generated_at": payload["generated_at"],
        "scenarios_count": len(results),
        "total_dollars_saved_usd": payload["total_dollars_saved_usd"],
    }
    (DATA_DIR / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
