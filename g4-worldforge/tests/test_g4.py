"""Unit tests for G4 WorldForge dispatch simulator v2."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sim_spec = importlib.util.spec_from_file_location("g4_sim", HERE / "simulator.py")
sim = importlib.util.module_from_spec(sim_spec)
assert sim_spec and sim_spec.loader
sim_spec.loader.exec_module(sim)

col_spec = importlib.util.spec_from_file_location("g4_col", HERE / "collector.py")
col = importlib.util.module_from_spec(col_spec)
assert col_spec and col_spec.loader
col_spec.loader.exec_module(col)


class TestG4WorldForge(unittest.TestCase):
    def test_deterministic_seed_and_scoring_invariants(self) -> None:
        ep1 = sim.generate_episode(seed=42, n_techs=10, n_orders=25, difficulty="hard")
        ep2 = sim.generate_episode(seed=42, n_techs=10, n_orders=25, difficulty="hard")
        self.assertEqual(ep1, ep2)
        b = sim.benchmark_episode(ep1)
        for pol in ("greedy_nearest", "online_urgent_nearest", "offline_priority_sla_oracle"):
            m = b[pol]
            self.assertEqual(m["completed"] + m["uncompleted"], m["active_orders"])
            self.assertLessEqual(m["reward"], 0.0)
            self.assertGreaterEqual(m["sla_breach_rate"], 0.0)
            self.assertLessEqual(m["sla_breach_rate"], 1.0)

    def test_net_overtime_never_double_counted(self) -> None:
        # Single tech finishes job 1 at 500 and job 2 at 520 on 480 shift -> net overtime MUST be 40.0, NOT 60.0!
        ep = {
            "episode_id": "ep-ot", "seed": 1, "difficulty": "hard", "horizon_min": 480,
            "technicians": [{"id": "T1", "skills": ["hvac"], "home_xy": [0, 0], "shift_start": 0, "shift_end": 480, "absent": False}],
            "work_orders": [
                {"id": "W1", "required_skill": "hvac", "xy": [0, 0], "arrival_min": 450, "duration_min": 50, "sla_due_min": 600, "priority": "normal", "cancelled": False},
                {"id": "W2", "required_skill": "hvac", "xy": [0, 0], "arrival_min": 450, "duration_min": 20, "sla_due_min": 600, "priority": "normal", "cancelled": False},
            ],
            "penalty_weights": {"sla_breach": 25.0, "uncompleted_job": 80.0, "travel_per_km": 1.2, "overtime_per_min": 0.8},
        }
        b = sim.benchmark_episode(ep)
        self.assertEqual(b["greedy_nearest"]["total_overtime_min"], 40.0)
        self.assertEqual(b["online_urgent_nearest"]["total_overtime_min"], 40.0)

    def test_interactive_env_rollout_and_rotating_pack(self) -> None:
        ep = sim.generate_episode(seed=77, n_techs=4, n_orders=6, difficulty="standard")
        env = sim.DispatchEnv(ep)
        done = False
        for oid in list(env.pending_ids):
            acts = env.available_actions(oid)
            _, _, done = env.step(oid, acts[0] if acts else None)
        self.assertTrue(done)
        sc = env.score("custom_client")
        self.assertEqual(sc["completed"] + sc["uncompleted"], sc["active_orders"])

        orig_data_dir = col.DATA_DIR
        try:
            with tempfile.TemporaryDirectory() as tmp:
                col.DATA_DIR = Path(tmp)
                a = col.build_archive(now_utc=datetime(2026, 12, 23, tzinfo=timezone.utc))
                b = col.build_archive(now_utc=datetime(2026, 12, 24, tzinfo=timezone.utc))
                self.assertNotEqual(
                    [e["seed"] for e in a["sample_full"]["rotating_hard_episodes"]],
                    [e["seed"] for e in b["sample_full"]["rotating_hard_episodes"]],
                )
        finally:
            col.DATA_DIR = orig_data_dir

    def test_absent_tech_cannot_complete_jobs(self) -> None:
        ep = {
            "episode_id": "ep-absent", "seed": 1, "difficulty": "hard", "horizon_min": 480,
            "technicians": [{"id": "T1", "skills": ["hvac"], "home_xy": [0, 0], "shift_start": 0, "shift_end": 480, "absent": True}],
            "work_orders": [{"id": "W1", "required_skill": "hvac", "xy": [1, 1], "arrival_min": 0, "duration_min": 30, "sla_due_min": 200, "priority": "high", "cancelled": False}],
            "penalty_weights": {"sla_breach": 25.0, "uncompleted_job": 80.0, "travel_per_km": 1.2, "overtime_per_min": 0.8},
        }
        b = sim.benchmark_episode(ep)
        self.assertEqual(b["online_urgent_nearest"]["uncompleted"], 1)
        self.assertEqual(b["online_urgent_nearest"]["completed"], 0)

    def test_shanghai_midnight_rollover_generates_next_day_seed(self) -> None:
        orig_data_dir = col.DATA_DIR
        try:
            with tempfile.TemporaryDirectory() as tmp:
                tmp_dir = Path(tmp)
                col.DATA_DIR = tmp_dir
                day1 = col.build_archive(now_utc=datetime(2026, 12, 23, 11, 0, tzinfo=timezone.utc))
                self.assertEqual(day1["index"]["episodes_count"], 15)
                self.assertIn(20261223, [e["seed"] for e in day1["index"]["episodes"]])
                (tmp_dir / "episodes_index.json").write_text(
                    json.dumps(day1["index"], ensure_ascii=False, indent=2), encoding="utf-8"
                )
                day2 = col.build_archive(now_utc=datetime(2026, 12, 23, 17, 5, tzinfo=timezone.utc))
                seeds2 = [e["seed"] for e in day2["index"]["episodes"]]
                self.assertIn(20261224, seeds2)
                self.assertEqual(day2["index"]["episodes_count"], 16)
        finally:
            col.DATA_DIR = orig_data_dir


if __name__ == "__main__":
    unittest.main()
