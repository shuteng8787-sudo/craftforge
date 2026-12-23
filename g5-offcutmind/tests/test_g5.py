"""Unit tests for G5 OffcutMind 2D sheet cutting & round-trip offcut inventory."""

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
        self.assertTrue(res["savings_valid"])
        self.assertEqual(wo["unplaced_count"], 0)
        self.assertGreaterEqual(wo["offcuts_used"], 1)
        self.assertGreaterEqual(res["sheets_saved"], 0)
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

    def test_round_trip_inventory_preserves_unused_and_ids(self) -> None:
        order_a = [{"label": "Small", "order_id": "ORD-A", "w": 500, "h": 400, "qty": 1}]
        init_inv = [
            {"id": "OC-SMALL", "w": 600, "h": 500},
            {"id": "OC-UNUSED", "w": 1400, "h": 900},
        ]
        res_a = mod.optimize_cutplan(order_a, init_inv, stock_w=2440, stock_h=1220, stock_cost_usd=70.0)
        inv_after_a = res_a["with_offcuts"]["updated_offcut_inventory"]
        ids_after_a = {o["id"] for o in inv_after_a}
        self.assertIn("OC-UNUSED", ids_after_a)
        for item in inv_after_a:
            self.assertTrue(item.get("id"))
        # Feed directly into Order B!
        order_b = [{"label": "Shelf", "order_id": "ORD-B", "w": 1200, "h": 700, "qty": 1}]
        res_b = mod.optimize_cutplan(order_b, inv_after_a, stock_w=2440, stock_h=1220, stock_cost_usd=70.0)
        self.assertEqual(res_b["with_offcuts"]["new_stock_used"], 0)
        self.assertEqual(res_b["sheets_saved"], 1)

    def test_unplaced_part_disables_misleading_savings(self) -> None:
        parts = [{"label": "TooBig", "order_id": "O9", "w": 3000, "h": 2000, "qty": 1}]
        res = mod.optimize_cutplan(parts, [], stock_w=2440, stock_h=1220, stock_cost_usd=70.0)
        self.assertFalse(res["savings_valid"])
        self.assertIsNone(res["dollars_saved_usd"])
        self.assertIsNone(res["sheets_saved"])


if __name__ == "__main__":
    unittest.main()
