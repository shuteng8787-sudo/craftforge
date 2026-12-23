"""Unit tests for G4 WorldForge dispatch simulator."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sim_spec = importlib.util.spec_from_file_location("g4_sim", HERE / "simulator.py")
sim = importlib.util.module_from_spec(sim_spec)
assert sim_spec and sim_spec.loader
sim_spec.loader.exec_module(sim)


class TestG4WorldForge(unittest.TestCase):
    def test_deterministic_seed_and_scoring_invariants(self) -> None:
        ep1 = sim.generate_episode(seed=42, n_techs=10, n_orders=25, difficulty="hard")
        ep2 = sim.generate_episode(seed=42, n_techs=10, n_orders=25, difficulty="hard")
        self.assertEqual(ep1, ep2)
        b = sim.benchmark_episode(ep1)
        for pol in ("greedy_nearest", "priority_sla_first"):
            m = b[pol]
            self.assertEqual(m["completed"] + m["uncompleted"], m["active_orders"])
            self.assertLessEqual(m["reward"], 0.0)
            self.assertGreaterEqual(m["sla_breach_rate"], 0.0)
            self.assertLessEqual(m["sla_breach_rate"], 1.0)

    def test_absent_tech_cannot_complete_jobs(self) -> None:
        ep = {
            "episode_id": "ep-absent", "seed": 1, "difficulty": "hard", "horizon_min": 480,
            "technicians": [{"id": "T1", "skills": ["hvac"], "home_xy": [0, 0], "shift_start": 0, "shift_end": 480, "absent": True}],
            "work_orders": [{"id": "W1", "required_skill": "hvac", "xy": [1, 1], "arrival_min": 0, "duration_min": 30, "sla_due_min": 200, "priority": "high", "cancelled": False}],
            "penalty_weights": {"sla_breach": 25.0, "uncompleted_job": 80.0, "travel_per_km": 1.2, "overtime_per_min": 0.8},
        }
        b = sim.benchmark_episode(ep)
        self.assertEqual(b["priority_sla_first"]["uncompleted"], 1)
        self.assertEqual(b["priority_sla_first"]["completed"], 0)


if __name__ == "__main__":
    unittest.main()
