"""Unit tests for G5 OffcutMind 2D sheet cutting & offcut optimizer."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("g5_opt", HERE / "optimizer.py")
mod = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(mod)


class TestG5OffcutMind(unittest.TestCase):
    def test_no_overlap_bounds_and_offcut_savings(self) -> None:
        parts = [
            {"label": "A", "order_id": "O1", "w": 700, "h": 500, "qty": 2},
            {"label": "B", "order_id": "O2", "w": 600, "h": 400, "qty": 2},
        ]
        offcuts = [{"id": "OC-1", "w": 1500, "h": 700}]
        res = mod.optimize_cutplan(parts, offcuts, stock_w=2440, stock_h=1220, stock_cost_usd=70.0, kerf=3)
        wo = res["with_offcuts"]
        self.assertEqual(wo["unplaced_count"], 0)
        self.assertGreaterEqual(wo["offcuts_used"], 1)
        self.assertGreaterEqual(res["sheets_saved"], 0)
        # Check bounds & non-overlap on every sheet
        for sh in wo["sheets"]:
            pls = sh["placements"]
            for p in pls:
                self.assertGreaterEqual(p["x"], 0)
                self.assertGreaterEqual(p["y"], 0)
                self.assertLessEqual(p["x"] + p["w"], sh["w"])
                self.assertLessEqual(p["y"] + p["h"], sh["h"])
            for i in range(len(pls)):
                for j in range(i + 1, len(pls)):
                    a, b = pls[i], pls[j]
                    sep = (a["x"] + a["w"] <= b["x"]) or (b["x"] + b["w"] <= a["x"]) or (a["y"] + a["h"] <= b["y"]) or (b["y"] + b["h"] <= a["y"])
                    self.assertTrue(sep, f"Overlap between {a} and {b}")


if __name__ == "__main__":
    unittest.main()
