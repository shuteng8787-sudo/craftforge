"""G1 LedgerMatch — exact integer-cent e-commerce payout vs. bank statement reconciler."""

from __future__ import annotations

from collections import defaultdict
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from typing import Any


def to_cents(val: str | int | float) -> int:
    d = Decimal(str(val).strip() or "0")
    return int((d * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def fmt_cents(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    a = abs(cents)
    return f"{sign}{a // 100}.{a % 100:02d}"


def _parse_date(s: str) -> date:
    return date.fromisoformat(s.strip()[:10])


def reconcile(
    payout_rows: list[dict[str, Any]],
    bank_rows: list[dict[str, Any]],
    rules: list[dict[str, Any]] | None = None,
    date_window_days: int = 5,
) -> dict[str, Any]:
    """Deterministically reconcile grouped payout rows against bank deposits using integer cents."""
    custom_rules = rules or []

    # Group payout lines by payout_id
    payout_groups: dict[str, dict[str, Any]] = {}
    for row in payout_rows:
        pid = str(row["payout_id"])
        g = payout_groups.setdefault(
            pid,
            {
                "payout_id": pid,
                "payout_date": row["payout_date"],
                "gross_cents": 0,
                "fee_cents": 0,
                "refund_cents": 0,
                "chargeback_cents": 0,
                "adjustment_cents": 0,
                "net_cents": 0,
                "lines": 0,
            },
        )
        gross = to_cents(row.get("gross", 0))
        fee = to_cents(row.get("fee", 0))
        refund = to_cents(row.get("refund", 0))
        chargeback = to_cents(row.get("chargeback", 0))
        adjustment = to_cents(row.get("adjustment", 0))
        g["gross_cents"] += gross
        g["fee_cents"] += fee
        g["refund_cents"] += refund
        g["chargeback_cents"] += chargeback
        g["adjustment_cents"] += adjustment
        g["net_cents"] += gross - fee - refund - chargeback + adjustment
        g["lines"] += 1

    unmatched_bank: dict[str, dict[str, Any]] = {}
    for idx, br in enumerate(bank_rows):
        ref = str(br.get("ref") or f"bank-{idx+1}")
        desc = str(br.get("description") or "")
        applied_rule = None
        for r in custom_rules:
            pat = str(r.get("contains") or "").lower()
            if pat and pat in desc.lower():
                applied_rule = r.get("label") or pat
                break
        unmatched_bank[ref] = {
            "ref": ref,
            "date": br["date"],
            "amount_cents": to_cents(br["amount"]),
            "description": desc,
            "matched_rule": applied_rule,
        }

    matched: list[dict[str, Any]] = []
    unmatched_payouts: list[dict[str, Any]] = []

    sorted_payouts = sorted(payout_groups.values(), key=lambda x: (x["payout_date"], x["payout_id"]))
    used_bank_refs: set[str] = set()

    # Pass 1: exact 1-to-1 match within date window
    for pg in sorted_payouts:
        pdate = _parse_date(pg["payout_date"])
        hit_ref = None
        for ref, br in unmatched_bank.items():
            if ref in used_bank_refs:
                continue
            bdate = _parse_date(br["date"])
            if br["amount_cents"] == pg["net_cents"] and abs((bdate - pdate).days) <= date_window_days:
                hit_ref = ref
                break
        if hit_ref is not None:
            used_bank_refs.add(hit_ref)
            br = unmatched_bank[hit_ref]
            matched.append({
                "match_type": "exact_1to1",
                "payout_ids": [pg["payout_id"]],
                "bank_refs": [hit_ref],
                "payout_net_cents": pg["net_cents"],
                "bank_cents": br["amount_cents"],
                "variance_cents": 0,
                "fee_cents": pg["fee_cents"],
                "refund_cents": pg["refund_cents"],
                "chargeback_cents": pg["chargeback_cents"],
                "adjustment_cents": pg["adjustment_cents"],
                "rule_tag": br["matched_rule"],
            })
        else:
            unmatched_payouts.append(pg)

    # Pass 2: split / batched 2-payout or 2-deposit match on same date window
    still_unmatched_payouts: list[dict[str, Any]] = []
    for pg in unmatched_payouts:
        pdate = _parse_date(pg["payout_date"])
        avail = [
            br for ref, br in unmatched_bank.items()
            if ref not in used_bank_refs and abs((_parse_date(br["date"]) - pdate).days) <= date_window_days
        ]
        found_pair = None
        for i in range(len(avail)):
            for j in range(i + 1, len(avail)):
                if avail[i]["amount_cents"] + avail[j]["amount_cents"] == pg["net_cents"]:
                    found_pair = (avail[i], avail[j])
                    break
            if found_pair:
                break
        if found_pair:
            b1, b2 = found_pair
            used_bank_refs.add(b1["ref"])
            used_bank_refs.add(b2["ref"])
            matched.append({
                "match_type": "split_1to2",
                "payout_ids": [pg["payout_id"]],
                "bank_refs": [b1["ref"], b2["ref"]],
                "payout_net_cents": pg["net_cents"],
                "bank_cents": b1["amount_cents"] + b2["amount_cents"],
                "variance_cents": 0,
                "fee_cents": pg["fee_cents"],
                "refund_cents": pg["refund_cents"],
                "chargeback_cents": pg["chargeback_cents"],
                "adjustment_cents": pg["adjustment_cents"],
                "rule_tag": b1["matched_rule"] or b2["matched_rule"],
            })
        else:
            still_unmatched_payouts.append(pg)

    remaining_bank = [br for ref, br in unmatched_bank.items() if ref not in used_bank_refs]

    # Pass 3: classify remaining bank rows by saved custom mapping rules
    classified_bank: list[dict[str, Any]] = []
    unexplained_bank: list[dict[str, Any]] = []
    for br in remaining_bank:
        if br["matched_rule"]:
            classified_bank.append(br)
        else:
            unexplained_bank.append(br)

    total_payout_net = sum(pg["net_cents"] for pg in payout_groups.values())
    total_bank = sum(br["amount_cents"] for br in unmatched_bank.values())
    total_fees = sum(pg["fee_cents"] for pg in payout_groups.values())
    total_refunds = sum(pg["refund_cents"] for pg in payout_groups.values())
    total_chargebacks = sum(pg["chargeback_cents"] for pg in payout_groups.values())

    by_rule: dict[str, int] = defaultdict(int)
    for m in matched:
        if m.get("rule_tag"):
            by_rule[m["rule_tag"]] += 1
    for cb in classified_bank:
        by_rule[cb["matched_rule"]] += 1

    return {
        "disclaimer": "Operational reconciliation helper only — not CPA, tax, or accounting advice.",
        "summary": {
            "payout_count": len(payout_groups),
            "bank_row_count": len(bank_rows),
            "matched_count": len(matched),
            "unmatched_payout_count": len(still_unmatched_payouts),
            "classified_non_payout_bank_count": len(classified_bank),
            "unexplained_bank_count": len(unexplained_bank),
            "total_payout_net": fmt_cents(total_payout_net),
            "total_bank_deposits": fmt_cents(total_bank),
            "total_variance": fmt_cents(total_bank - total_payout_net),
            "total_fees": fmt_cents(total_fees),
            "total_refunds": fmt_cents(total_refunds),
            "total_chargebacks": fmt_cents(total_chargebacks),
            "rule_hits": dict(by_rule),
        },
        "matched": matched,
        "unmatched_payouts": still_unmatched_payouts,
        "classified_bank": classified_bank,
        "unexplained_bank": unexplained_bank,
    }
