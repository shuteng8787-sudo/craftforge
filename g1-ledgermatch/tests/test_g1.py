"""Unit tests for G1 LedgerMatch exact integer-cent reconciler."""

from __future__ import annotations

import importlib.util
import json
import tempfile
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
        self.assertTrue(res["summary"]["conservation_ok"])
        self.assertEqual(res["matched"][0]["payout_net_cents"], 9700)
        self.assertEqual(res["matched"][0]["rule_tag"], "shopify")

    def test_duplicate_bank_ref_never_drops_45_dollars(self) -> None:
        payouts = [{"payout_id": "P-DUP", "payout_date": "2026-12-05", "gross": "100.00", "fee": "0", "refund": "0", "chargeback": "0", "adjustment": "0"}]
        bank = [
            {"ref": "B1", "date": "2026-12-05", "amount": "100.00", "description": "FIRST B1"},
            {"ref": "B1", "date": "2026-12-05", "amount": "45.00", "description": "SECOND B1 EXTRA"},
        ]
        res = mod.reconcile(payouts, bank)
        self.assertEqual(res["summary"]["matched_count"], 1)
        self.assertEqual(res["summary"]["unexplained_bank_count"], 1)
        self.assertEqual(res["unexplained_bank"][0]["amount_cents"], 4500)
        self.assertEqual(res["summary"]["duplicate_ref_count"], 1)
        self.assertTrue(res["summary"]["conservation_ok"])

    def test_invalid_bad_amounts_never_match_as_zero(self) -> None:
        payouts = [{"payout_id": "P-BAD", "payout_date": "2026-12-05", "gross": "bad", "fee": "0"}]
        bank = [{"ref": "B-BAD", "date": "2026-12-05", "amount": "bad", "description": "CORRUPT"}]
        res = mod.reconcile(payouts, bank)
        self.assertEqual(res["summary"]["matched_count"], 0)
        self.assertEqual(res["summary"]["invalid_payout_row_count"], 1)
        self.assertEqual(res["summary"]["invalid_bank_row_count"], 1)
        self.assertTrue(res["summary"]["conservation_ok"])

    def test_quoted_csv_and_ambiguous_multi_match(self) -> None:
        rows, fields = mod.parse_csv_rows('ref,date,amount,description\nB9,2026-12-05,"1,200.00","Stripe, batch A"\n')
        self.assertIn("amount", fields)
        self.assertEqual(mod.parse_cents_strict(rows[0]["amount"]), 120000)

        payouts = [{"payout_id": "P-AMB", "payout_date": "2026-12-05", "gross": "100.00"}]
        bank = [
            {"ref": "X1", "date": "2026-12-05", "amount": "100.00", "description": "DUP A"},
            {"ref": "X2", "date": "2026-12-05", "amount": "100.00", "description": "DUP B"},
        ]
        res = mod.reconcile(payouts, bank)
        self.assertEqual(res["summary"]["matched_count"], 0)
        self.assertEqual(res["summary"]["ambiguous_review_count"], 1)
        self.assertEqual(res["summary"]["unexplained_bank_count"], 2)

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
        self.assertTrue(res["summary"]["conservation_ok"])

    def test_cli_reconcile_csv_to_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            p_csv = tdir / "payouts.csv"
            b_csv = tdir / "bank.csv"
            out_json = tdir / "out.json"
            p_csv.write_text("payout_id,payout_date,currency,gross,fee\nPO-9,2026-12-20,USD,500.00,15.00\n", encoding="utf-8")
            b_csv.write_text("ref,date,currency,amount,description\nBK-9,2026-12-21,USD,485.00,PAYOUT PO-9\n", encoding="utf-8")
            rc = mod.main(["--payouts", str(p_csv), "--bank", str(b_csv), "--out", str(out_json)])
            self.assertEqual(rc, 0)
            data = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(data["summary"]["matched_count"], 1)
            self.assertTrue(data["summary"]["conservation_ok"])


if __name__ == "__main__":
    unittest.main()
