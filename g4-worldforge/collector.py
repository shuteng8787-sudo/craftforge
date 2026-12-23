"""G4 WorldForge deterministic benchmark archive collector (capped at 60 episodes, 0 LLM tokens)."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"
ARCHIVE_CAP = 60

sys.path.insert(0, str(HERE))
import simulator  # noqa: E402


def build_archive(target_new_seed: int | None = None) -> dict[str, Any]:
    idx_file = DATA_DIR / "episodes_index.json"
    existing: list[dict[str, Any]] = []
    if idx_file.exists():
        try:
            old = json.loads(idx_file.read_text(encoding="utf-8", errors="replace"))
            if isinstance(old.get("episodes"), list):
                existing = old["episodes"]
        except Exception:
            existing = []

    by_id = {str(e["episode_id"]): e for e in existing if isinstance(e, dict) and e.get("episode_id")}

    # Seed initial diverse benchmark suite (14 episodes: 10 hard + 4 standard)
    base_seeds = [(1001 + i, "hard" if i < 10 else "standard") for i in range(14)]
    if target_new_seed is not None:
        base_seeds.append((target_new_seed, "hard"))
    else:
        day_seed = int(datetime.now(timezone.utc).strftime("%Y%m%d"))
        base_seeds.append((day_seed, "hard"))

    sample_full: list[dict[str, Any]] = []
    for sd, diff in base_seeds:
        ep = simulator.generate_episode(seed=sd, n_techs=12, n_orders=36, difficulty=diff)
        bench = simulator.benchmark_episode(ep)
        by_id[bench["episode_id"]] = bench
        if len(sample_full) < 4:
            sample_full.append(ep)

    # Sort newest/hardest first and cap archive strictly at 60 episodes
    ordered = sorted(by_id.values(), key=lambda x: (x["is_hard_instance"], x["seed"]), reverse=True)[:ARCHIVE_CAP]
    hard_count = sum(1 for e in ordered if e["is_hard_instance"])

    return {
        "index": {
            "schema_version": "g4-worldforge-index-v1",
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "archive_cap": ARCHIVE_CAP,
            "episodes_count": len(ordered),
            "hard_instances_count": hard_count,
            "episodes": ordered,
        },
        "sample_full": {
            "schema_version": "openenv-dispatch-pack-v1",
            "episodes": sample_full,
        },
    }


def main() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    built = build_archive()
    (DATA_DIR / "episodes_index.json").write_text(json.dumps(built["index"], ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "sample_episodes.json").write_text(json.dumps(built["sample_full"], ensure_ascii=False, indent=2), encoding="utf-8")
    summary = {
        "generated_at": built["index"]["generated_at"],
        "episodes_count": built["index"]["episodes_count"],
        "hard_instances_count": built["index"]["hard_instances_count"],
        "archive_cap": ARCHIVE_CAP,
    }
    (DATA_DIR / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
