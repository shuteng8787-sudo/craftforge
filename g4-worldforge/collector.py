"""G4 WorldForge deterministic benchmark archive collector (v2: rotating hard pack + net overtime, 0 LLM tokens)."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"
ARCHIVE_CAP = 60
SHANGHAI_TZ = timezone(timedelta(hours=8))

sys.path.insert(0, str(HERE))
import simulator  # noqa: E402


def build_archive(target_new_seed: int | None = None, now_utc: datetime | None = None) -> dict[str, Any]:
    ref = now_utc or datetime.now(timezone.utc)
    if ref.tzinfo is None:
        ref = ref.replace(tzinfo=timezone.utc)
    idx_file = DATA_DIR / "episodes_index.json"
    existing: list[dict[str, Any]] = []
    hist_summary: dict[str, Any] = {"total_unique_hard_seen": 0, "generator_version": simulator.GENERATOR_VERSION}
    if idx_file.exists():
        try:
            old = json.loads(idx_file.read_text(encoding="utf-8", errors="replace"))
            if isinstance(old.get("episodes"), list):
                existing = old["episodes"]
            if isinstance(old.get("historical_hard_summary"), dict):
                hist_summary.update(old["historical_hard_summary"])
        except Exception:
            existing = []

    by_id: dict[str, dict[str, Any]] = {}
    for e in existing:
        if isinstance(e, dict) and e.get("episode_id"):
            # Re-score legacy v1 entries cleanly under v2 net-overtime rules
            if e.get("generator_version") != simulator.GENERATOR_VERSION and e.get("seed") is not None:
                ep = simulator.generate_episode(seed=int(e["seed"]), n_techs=12, n_orders=36, difficulty=str(e.get("difficulty") or "hard"))
                by_id[ep["episode_id"]] = simulator.benchmark_episode(ep)
            else:
                by_id[str(e["episode_id"])] = e

    fixed_seeds = [(1001 + i, "hard" if i < 10 else "standard") for i in range(14)]
    day_seed = target_new_seed if target_new_seed is not None else int(ref.astimezone(SHANGHAI_TZ).strftime("%Y%m%d"))
    all_seeds = fixed_seeds + [(day_seed, "hard")]

    generated_map: dict[int, dict[str, Any]] = {}
    for sd, diff in all_seeds:
        ep = simulator.generate_episode(seed=sd, n_techs=12, n_orders=36, difficulty=diff)
        bench = simulator.benchmark_episode(ep)
        by_id[bench["episode_id"]] = bench
        generated_map[sd] = ep

    ordered = sorted(by_id.values(), key=lambda x: (x["is_hard_instance"], x["seed"]), reverse=True)[:ARCHIVE_CAP]
    hard_count = sum(1 for e in ordered if e["is_hard_instance"])
    hist_summary["total_unique_hard_seen"] = max(int(hist_summary.get("total_unique_hard_seen") or 0), hard_count)
    hist_summary["generator_version"] = simulator.GENERATOR_VERSION

    # Fixed comparable baseline (1001-1004) + rotating hard episodes (includes latest UTC date seed!)
    fixed_pack = [generated_map[1001 + i] for i in range(4)]
    rotating_candidates = [e for e in ordered if e["seed"] not in {1001, 1002, 1003, 1004}][:4]
    rotating_pack = []
    for rc in rotating_candidates:
        sd = int(rc["seed"])
        rotating_pack.append(generated_map.get(sd) or simulator.generate_episode(seed=sd, n_techs=12, n_orders=36, difficulty=str(rc.get("difficulty") or "hard")))

    return {
        "index": {
            "schema_version": "g4-worldforge-index-v2",
            "generator_version": simulator.GENERATOR_VERSION,
            "generated_at": ref.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "archive_cap": ARCHIVE_CAP,
            "episodes_count": len(ordered),
            "hard_instances_count": hard_count,
            "historical_hard_summary": hist_summary,
            "episodes": ordered,
        },
        "sample_full": {
            "schema_version": "openenv-dispatch-pack-v2",
            "generator_version": simulator.GENERATOR_VERSION,
            "replay_cmd": "python g4-worldforge/simulator.py",
            "fixed_baseline_episodes": fixed_pack,
            "rotating_hard_episodes": rotating_pack,
            "episodes": fixed_pack + rotating_pack,
        },
    }


def main() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    built = build_archive()
    (DATA_DIR / "episodes_index.json").write_text(json.dumps(built["index"], ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "sample_episodes.json").write_text(json.dumps(built["sample_full"], ensure_ascii=False, indent=2), encoding="utf-8")
    summary = {
        "generated_at": built["index"]["generated_at"],
        "generator_version": simulator.GENERATOR_VERSION,
        "episodes_count": built["index"]["episodes_count"],
        "hard_instances_count": built["index"]["hard_instances_count"],
        "rotating_pack_seeds": [e["seed"] for e in built["sample_full"]["rotating_hard_episodes"]],
        "archive_cap": ARCHIVE_CAP,
    }
    (DATA_DIR / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
