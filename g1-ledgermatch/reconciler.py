"""G1 LedgerMatch — exact integer-cent e-commerce payout vs. bank statement reconciler.

Hardened invariants:
- RFC-4180 quoted CSV parsing (safe for commas inside quoted amounts/descriptions).
- Every bank row has a unique internal `row_uid` — duplicate user `ref` values NEVER drop rows.
- Strict decimal parsing: malformed amounts, missing required columns, or invalid currencies
  route rows to `invalid_*_rows` (NEVER silently coerce to $0.00).
- Currency-isolated matching with per-currency row & cent conservation verification.
- Multi-solution matches route to `ambiguous_review` instead of guessing.
"""

from __future__ import annotations

import csv
import io
import json
import re
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any

CURRENCY_RE = re.compile(r"^[A-Z]{3}$")
AMOUNT_RE = re.compile(r"^[+-]?(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d{1,2})?$")


def parse_csv_rows(text: str) -> tuple[list[dict[str, str]], list[str]]:
    """Parse RFC-4180 CSV text into rows; returns (rows, fieldnames)."""
    reader = csv.DictReader(io.StringIO(text.strip()))
    if not reader.fieldnames:
        return [], []
    fields = [str(f or "").strip() for f in reader.fieldnames]
    rows: list[dict[str, str]] = []
    for raw in reader:
        cleaned = {str(k or "").strip(): str(v if v is not None else "").strip() for k, v in raw.items()}
        if any(cleaned.values()):
            rows.append(cleaned)
    return rows, fields


def parse_cents_strict(val: Any, required: bool = True) -> int | None:
    """Parse a currency amount strictly into integer cents; return None if invalid."""
    if val is None:
        return None if required else 0
    s = str(val).strip()
    if s == "":
        return None if required else 0
    # Strip optional leading currency symbol like '$' or leading/trailing whitespace
    s_norm = s.replace("$", "").strip()
    if not AMOUNT_RE.match(s_norm):
        return None
    s_clean = s_norm.replace(",", "")
    try:
        d = Decimal(s_clean)
    except InvalidOperation:
        return None
    return int((d * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def to_cents(val: str | int | float) -> int:
    parsed = parse_cents_strict(val, required=True)
    if parsed is None:
        raise ValueError(f"Invalid currency amount: {val!r}")
    return parsed


def fmt_cents(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    a = abs(cents)
    return f"{sign}{a // 100}.{a % 100:02d}"


def _parse_date(s: Any) -> date | None:
    raw = str(s or "").strip()[:10]
    try:
        return date.fromisoformat(raw)
    except ValueError:
        return None


def _norm_currency(val: Any) -> str | None:
    raw = str(val or "USD").strip().upper()
    if not raw:
        return "USD"
    return raw if CURRENCY_RE.match(raw) else None


def reconcile(
    payout_rows: list[dict[str, Any]],
    bank_rows: list[dict[str, Any]],
    rules: list[dict[str, Any]] | None = None,
    date_window_days: int = 5,
) -> dict[str, Any]:
    """Deterministically reconcile grouped payout rows against bank deposits using integer cents."""
    custom_rules = rules or []

    invalid_payout_rows: list[dict[str, Any]] = []
    invalid_bank_rows: list[dict[str, Any]] = []

    # Group valid payout lines by (currency, payout_id)
    payout_groups: dict[tuple[str, str], dict[str, Any]] = {}
    for idx, row in enumerate(payout_rows):
        row_uid = f"payout-row-{idx+1}"
        pid = str(row.get("payout_id") or "").strip()
        pdate_obj = _parse_date(row.get("payout_date"))
        ccy = _norm_currency(row.get("currency"))
        gross = parse_cents_strict(row.get("gross"), required=True)
        fee = parse_cents_strict(row.get("fee"), required=False)
        refund = parse_cents_strict(row.get("refund"), required=False)
        chargeback = parse_cents_strict(row.get("chargeback"), required=False)
        adjustment = parse_cents_strict(row.get("adjustment"), required=False)

        reasons: list[str] = []
        if not pid:
            reasons.append("missing_payout_id")
        if pdate_obj is None:
            reasons.append("invalid_payout_date")
        if ccy is None:
            reasons.append("invalid_currency")
        if gross is None:
            reasons.append("invalid_gross_amount")
        for label, parsed in (("fee", fee), ("refund", refund), ("chargeback", chargeback), ("adjustment", adjustment)):
            if parsed is None:
                reasons.append(f"invalid_{label}_amount")

        if reasons:
            invalid_payout_rows.append({"row_uid": row_uid, "reasons": reasons, "raw": dict(row)})
            continue

        assert ccy is not None and pdate_obj is not None and gross is not None
        assert fee is not None and refund is not None and chargeback is not None and adjustment is not None

        key = (ccy, pid)
        g = payout_groups.setdefault(
            key,
            {
                "payout_id": pid,
                "currency": ccy,
                "payout_date": pdate_obj.isoformat(),
                "gross_cents": 0,
                "fee_cents": 0,
                "refund_cents": 0,
                "chargeback_cents": 0,
                "adjustment_cents": 0,
                "net_cents": 0,
                "lines": 0,
            },
        )
        g["gross_cents"] += gross
        g["fee_cents"] += fee
        g["refund_cents"] += refund
        g["chargeback_cents"] += chargeback
        g["adjustment_cents"] += adjustment
        g["net_cents"] += gross - fee - refund - chargeback + adjustment
        g["lines"] += 1

    # Key bank rows strictly by unique internal `row_uid` so duplicate `ref` NEVER overwrites/drops money.
    bank_by_uid: dict[str, dict[str, Any]] = {}
    ref_counts: Counter[str] = Counter()
    for idx, br in enumerate(bank_rows):
        row_uid = f"bank-row-{idx+1}"
        ref = str(br.get("ref") or "").strip()
        bdate_obj = _parse_date(br.get("date"))
        ccy = _norm_currency(br.get("currency"))
        amt = parse_cents_strict(br.get("amount"), required=True)
        desc = str(br.get("description") or "")

        reasons = []
        if bdate_obj is None:
            reasons.append("invalid_bank_date")
        if ccy is None:
            reasons.append("invalid_currency")
        if amt is None:
            reasons.append("invalid_amount")

        if reasons:
            invalid_bank_rows.append({"row_uid": row_uid, "ref": ref, "reasons": reasons, "raw": dict(br)})
            continue

        assert ccy is not None and bdate_obj is not None and amt is not None
        if ref:
            ref_counts[ref] += 1

        applied_rule = None
        for r in custom_rules:
            pat = str(r.get("contains") or "").lower()
            if pat and pat in desc.lower():
                applied_rule = str(r.get("label") or pat)
                break

        bank_by_uid[row_uid] = {
            "row_uid": row_uid,
            "ref": ref or row_uid,
            "currency": ccy,
            "date": bdate_obj.isoformat(),
            "amount_cents": amt,
            "description": desc,
            "matched_rule": applied_rule,
        }

    duplicate_ref_warnings = [
        {"ref": ref, "count": cnt, "note": "Duplicate bank reference detected; rows kept separate by row_uid."}
        for ref, cnt in sorted(ref_counts.items())
        if cnt > 1
    ]

    matched: list[dict[str, Any]] = []
    unmatched_payouts: list[dict[str, Any]] = []
    ambiguous_review: list[dict[str, Any]] = []
    used_bank_uids: set[str] = set()

    sorted_payouts = sorted(payout_groups.values(), key=lambda x: (x["currency"], x["payout_date"], x["payout_id"]))

    # Pass 1: unique exact 1-to-1 match within same currency & date window
    remaining_for_pass2: list[dict[str, Any]] = []
    for pg in sorted_payouts:
        pdate = date.fromisoformat(pg["payout_date"])
        candidates = [
            br for uid, br in bank_by_uid.items()
            if uid not in used_bank_uids
            and br["currency"] == pg["currency"]
            and br["amount_cents"] == pg["net_cents"]
            and abs((date.fromisoformat(br["date"]) - pdate).days) <= date_window_days
        ]
        if len(candidates) == 1:
            br = candidates[0]
            used_bank_uids.add(br["row_uid"])
            matched.append({
                "match_type": "exact_1to1",
                "currency": pg["currency"],
                "payout_ids": [pg["payout_id"]],
                "bank_refs": [br["ref"]],
                "bank_row_uids": [br["row_uid"]],
                "payout_net_cents": pg["net_cents"],
                "bank_cents": br["amount_cents"],
                "variance_cents": 0,
                "fee_cents": pg["fee_cents"],
                "refund_cents": pg["refund_cents"],
                "chargeback_cents": pg["chargeback_cents"],
                "adjustment_cents": pg["adjustment_cents"],
                "rule_tag": br["matched_rule"],
            })
        elif len(candidates) > 1:
            ambiguous_review.append({
                "reason": "multiple_exact_1to1_candidates",
                "currency": pg["currency"],
                "payout_id": pg["payout_id"],
                "payout_net_cents": pg["net_cents"],
                "candidate_bank_row_uids": [c["row_uid"] for c in candidates],
                "candidate_bank_refs": [c["ref"] for c in candidates],
            })
            unmatched_payouts.append(pg)
        else:
            remaining_for_pass2.append(pg)

    # Pass 2: unique split 1-to-2 deposit match within same currency & date window
    for pg in remaining_for_pass2:
        pdate = date.fromisoformat(pg["payout_date"])
        avail = [
            br for uid, br in bank_by_uid.items()
            if uid not in used_bank_uids
            and br["currency"] == pg["currency"]
            and abs((date.fromisoformat(br["date"]) - pdate).days) <= date_window_days
        ]
        pairs = []
        for i in range(len(avail)):
            for j in range(i + 1, len(avail)):
                if avail[i]["amount_cents"] + avail[j]["amount_cents"] == pg["net_cents"]:
                    pairs.append((avail[i], avail[j]))
        if len(pairs) == 1:
            b1, b2 = pairs[0]
            used_bank_uids.add(b1["row_uid"])
            used_bank_uids.add(b2["row_uid"])
            matched.append({
                "match_type": "split_1to2",
                "currency": pg["currency"],
                "payout_ids": [pg["payout_id"]],
                "bank_refs": [b1["ref"], b2["ref"]],
                "bank_row_uids": [b1["row_uid"], b2["row_uid"]],
                "payout_net_cents": pg["net_cents"],
                "bank_cents": b1["amount_cents"] + b2["amount_cents"],
                "variance_cents": 0,
                "fee_cents": pg["fee_cents"],
                "refund_cents": pg["refund_cents"],
                "chargeback_cents": pg["chargeback_cents"],
                "adjustment_cents": pg["adjustment_cents"],
                "rule_tag": b1["matched_rule"] or b2["matched_rule"],
            })
        elif len(pairs) > 1:
            ambiguous_review.append({
                "reason": "multiple_split_1to2_candidates",
                "currency": pg["currency"],
                "payout_id": pg["payout_id"],
                "payout_net_cents": pg["net_cents"],
                "candidate_pairs": [[p[0]["row_uid"], p[1]["row_uid"]] for p in pairs[:5]],
            })
            unmatched_payouts.append(pg)
        else:
            unmatched_payouts.append(pg)

    remaining_bank = [br for uid, br in bank_by_uid.items() if uid not in used_bank_uids]

    # Pass 3: classify remaining bank rows by saved custom mapping rules
    classified_bank: list[dict[str, Any]] = []
    unexplained_bank: list[dict[str, Any]] = []
    for br in remaining_bank:
        if br["matched_rule"]:
            classified_bank.append(br)
        else:
            unexplained_bank.append(br)

    # Per-currency conservation verification
    currencies = sorted({pg["currency"] for pg in payout_groups.values()} | {br["currency"] for br in bank_by_uid.values()})
    conservation_by_currency: dict[str, dict[str, Any]] = {}
    all_conserved = True
    for ccy in currencies:
        p_ccy = [pg for pg in payout_groups.values() if pg["currency"] == ccy]
        b_ccy = [br for br in bank_by_uid.values() if br["currency"] == ccy]
        m_ccy = [m for m in matched if m["currency"] == ccy]
        c_ccy = [c for c in classified_bank if c["currency"] == ccy]
        u_ccy = [u for u in unexplained_bank if u["currency"] == ccy]

        total_bank_c = sum(b["amount_cents"] for b in b_ccy)
        accounted_bank_c = sum(m["bank_cents"] for m in m_ccy) + sum(c["amount_cents"] for c in c_ccy) + sum(u["amount_cents"] for u in u_ccy)
        total_bank_rows = len(b_ccy)
        accounted_bank_rows = sum(len(m["bank_row_uids"]) for m in m_ccy) + len(c_ccy) + len(u_ccy)
        ok = (total_bank_c == accounted_bank_c) and (total_bank_rows == accounted_bank_rows)
        if not ok:
            all_conserved = False
        conservation_by_currency[ccy] = {
            "total_payout_net": fmt_cents(sum(p["net_cents"] for p in p_ccy)),
            "total_bank_deposits": fmt_cents(total_bank_c),
            "accounted_bank_deposits": fmt_cents(accounted_bank_c),
            "bank_rows_total": total_bank_rows,
            "bank_rows_accounted": accounted_bank_rows,
            "conservation_ok": ok,
        }

    total_payout_net = sum(pg["net_cents"] for pg in payout_groups.values())
    total_bank = sum(br["amount_cents"] for br in bank_by_uid.values())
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
            "valid_bank_row_count": len(bank_by_uid),
            "invalid_payout_row_count": len(invalid_payout_rows),
            "invalid_bank_row_count": len(invalid_bank_rows),
            "duplicate_ref_count": len(duplicate_ref_warnings),
            "ambiguous_review_count": len(ambiguous_review),
            "matched_count": len(matched),
            "unmatched_payout_count": len(unmatched_payouts),
            "classified_non_payout_bank_count": len(classified_bank),
            "unexplained_bank_count": len(unexplained_bank),
            "conservation_ok": all_conserved,
            "total_payout_net": fmt_cents(total_payout_net),
            "total_bank_deposits": fmt_cents(total_bank),
            "total_variance": fmt_cents(total_bank - total_payout_net),
            "total_fees": fmt_cents(total_fees),
            "total_refunds": fmt_cents(total_refunds),
            "total_chargebacks": fmt_cents(total_chargebacks),
            "rule_hits": dict(by_rule),
        },
        "conservation_by_currency": conservation_by_currency,
        "duplicate_ref_warnings": duplicate_ref_warnings,
        "ambiguous_review": ambiguous_review,
        "invalid_payout_rows": invalid_payout_rows,
        "invalid_bank_rows": invalid_bank_rows,
        "matched": matched,
        "unmatched_payouts": unmatched_payouts,
        "classified_bank": classified_bank,
        "unexplained_bank": unexplained_bank,
    }


def _load_table(path: Path) -> list[dict[str, Any]]:
    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        obj = json.loads(raw)
        return obj if isinstance(obj, list) else []
    rows, _ = parse_csv_rows(raw)
    return rows


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint to reconcile CSV/JSON payout and bank files locally."""
    import argparse

    parser = argparse.ArgumentParser(description="LedgerMatch integer-cent payout vs bank reconciler")
    parser.add_argument("--payouts", required=True, help="Path to payouts CSV or JSON")
    parser.add_argument("--bank", required=True, help="Path to bank statement CSV or JSON")
    parser.add_argument("--rules", help="Optional path to JSON rules list")
    parser.add_argument("--date-window", type=int, default=5, help="Allowed settlement lag days (default: 5)")
    parser.add_argument("--out", help="Optional output JSON path")
    args = parser.parse_args(argv)

    rules = json.loads(Path(args.rules).read_text(encoding="utf-8")) if args.rules else []
    res = reconcile(
        _load_table(Path(args.payouts)),
        _load_table(Path(args.bank)),
        rules=rules if isinstance(rules, list) else [],
        date_window_days=args.date_window,
    )
    rendered = json.dumps(res, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(rendered, encoding="utf-8")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
