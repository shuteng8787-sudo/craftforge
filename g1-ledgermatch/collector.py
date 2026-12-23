"""G1 LedgerMatch sample fixture collector (zero LLM tokens, deterministic cent math)."""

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
import reconciler  # noqa: E402

SAMPLE_PAYOUTS = [
    {"payout_id": "PO-1001", "payout_date": "2026-11-30", "gross": "1200.00", "fee": "36.00", "refund": "0.00", "chargeback": "0.00", "adjustment": "0.00"},
    {"payout_id": "PO-1001", "payout_date": "2026-11-30", "gross": "800.00", "fee": "24.00", "refund": "50.00", "chargeback": "0.00", "adjustment": "0.00"},
    {"payout_id": "PO-1002", "payout_date": "2026-12-03", "gross": "950.00", "fee": "28.50", "refund": "0.00", "chargeback": "15.00", "adjustment": "-10.00"},
    {"payout_id": "PO-1003", "payout_date": "2026-12-06", "gross": "2400.00", "fee": "72.00", "refund": "120.00", "chargeback": "0.00", "adjustment": "0.00"},
    {"payout_id": "PO-1004", "payout_date": "2026-12-10", "gross": "610.00", "fee": "18.30", "refund": "0.00", "chargeback": "0.00", "adjustment": "5.00"},
    {"payout_id": "PO-1005", "payout_date": "2026-12-15", "gross": "430.00", "fee": "12.90", "refund": "0.00", "chargeback": "0.00", "adjustment": "0.00"},
]

SAMPLE_BANK = [
    {"ref": "BNK-901", "date": "2026-12-02", "amount": "1890.00", "description": "SHOPIFY PAYOUT PO-1001"},
    {"ref": "BNK-902", "date": "2026-12-04", "amount": "896.50", "description": "SHOPIFY PAYOUT PO-1002"},
    {"ref": "BNK-903a", "date": "2026-12-08", "amount": "1208.00", "description": "STRIPE BATCH A"},
    {"ref": "BNK-903b", "date": "2026-12-08", "amount": "1000.00", "description": "STRIPE BATCH B"},
    {"ref": "BNK-904", "date": "2026-12-12", "amount": "596.70", "description": "SHOPIFY PAYOUT PO-1004"},
    {"ref": "BNK-905", "date": "2026-12-14", "amount": "-25.00", "description": "BANK MONTHLY FX FEE"},
    {"ref": "BNK-906", "date": "2026-12-16", "amount": "412.10", "description": "UNKNOWN TRANSFER REF 771"},
]

SAMPLE_RULES = [
    {"contains": "shopify payout", "label": "shopify_settlement"},
    {"contains": "stripe batch", "label": "stripe_split_batch"},
    {"contains": "monthly fx fee", "label": "bank_fx_fee"},
]


def main() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    result = reconciler.reconcile(SAMPLE_PAYOUTS, SAMPLE_BANK, rules=SAMPLE_RULES, date_window_days=5)
    payload = {
        "schema_version": "g1-ledgermatch-v1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sample_payouts": SAMPLE_PAYOUTS,
        "sample_bank": SAMPLE_BANK,
        "sample_rules": SAMPLE_RULES,
        "reconciliation": result,
    }
    (DATA_DIR / "sample_reconciliation.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = {
        "generated_at": payload["generated_at"],
        "cases_count": result["summary"]["payout_count"],
        "matched_count": result["summary"]["matched_count"],
        "unmatched_payout_count": result["summary"]["unmatched_payout_count"],
        "unexplained_bank_count": result["summary"]["unexplained_bank_count"],
    }
    (DATA_DIR / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
