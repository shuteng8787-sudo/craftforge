"""Unit tests for G1 LedgerMatch exact integer-cent reconciler."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("g1_reconciler", HERE / "reconciler.py")
mod = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(mod)


class TestG1Reconciler(unittest.TestCase):
    def test_exact_cent_and_cross_month_match(self) -> None:
        payouts = [
            {"payout_id": "P1", "payout_date": "2026-11-30", "gross": "100.10", "fee": "3.03", "refund": "0.07", "chargeback": "0", "adjustment": "0"},
        ]
        bank = [{"ref": "B1", "date": "2026-12-02", "amount": "97.00", "description": "SHOPIFY PAYOUT"}]
        res = mod.reconcile(payouts, bank, rules=[{"contains": "shopify", "label": "shopify"}])
        self.assertEqual(res["summary"]["matched_count"], 1)
        self.assertEqual(res["matched"][0]["payout_net_cents"], 9700)
        self.assertEqual(res["matched"][0]["rule_tag"], "shopify")

    def test_split_settlement_and_unexplained_variance(self) -> None:
        payouts = [
            {"payout_id": "P2", "payout_date": "2026-12-05", "gross": "500.00", "fee": "15.00", "refund": "0", "chargeback": "10.00", "adjustment": "-5.00"},
            {"payout_id": "P3", "payout_date": "2026-12-09", "gross": "200.00", "fee": "6.00", "refund": "0", "chargeback": "0", "adjustment": "0"},
        ]
        bank = [
            {"ref": "B2a", "date": "2026-12-06", "amount": "300.00", "description": "SPLIT A"},
            {"ref": "B2b", "date": "2026-12-06", "amount": "170.00", "description": "SPLIT B"},
            {"ref": "B3x", "date": "2026-12-10", "amount": "190.00", "description": "MYSTERY SHORT DEPOSIT"},
        ]
        res = mod.reconcile(payouts, bank)
        self.assertEqual(res["summary"]["matched_count"], 1)
        self.assertEqual(res["matched"][0]["match_type"], "split_1to2")
        self.assertEqual(res["summary"]["unmatched_payout_count"], 1)
        self.assertEqual(res["summary"]["unexplained_bank_count"], 1)
        self.assertEqual(res["summary"]["total_variance"], "-4.00")


if __name__ == "__main__":
    unittest.main()
