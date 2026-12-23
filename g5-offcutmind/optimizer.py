"""G5 OffcutMind — deterministic 2D guillotine sheet-cutting optimizer with round-trip offcut inventory."""

from __future__ import annotations

from typing import Any


def _pack_guillotine(
    sheet_w: int,
    sheet_h: int,
    kerf: int,
    remaining_parts: list[dict[str, Any]],
    sheet_id: str = "S",
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Pack parts greedily into one sheet using guillotine splits; returns (placements, salvage_with_ids, unplaced)."""
    free_rects: list[tuple[int, int, int, int]] = [(0, 0, sheet_w, sheet_h)]
    placements: list[dict[str, Any]] = []
    unplaced: list[dict[str, Any]] = []

    for part in remaining_parts:
        pw, ph = int(part["w"]), int(part["h"])
        allow_rot = bool(part.get("allow_rotate", True))
        best: tuple[int, int, int, int, int, int, bool] | None = None
        for r_idx, (rx, ry, rw, rh) in enumerate(free_rects):
            for rot, (cw, ch) in ((False, (pw, ph)), (True, (ph, pw))):
                if rot and (not allow_rot or pw == ph):
                    continue
                if cw <= rw and ch <= rh:
                    waste = (rw * rh) - (cw * ch)
                    cand = (waste, ry, rx, r_idx, cw, ch, rot)
                    if best is None or cand < best:
                        best = cand
        if best is None:
            unplaced.append(part)
            continue

        _, _, _, r_idx, cw, ch, rot = best
        rx, ry, rw, rh = free_rects.pop(r_idx)
        placements.append({
            "label": part["label"],
            "order_id": part.get("order_id", "ORD-1"),
            "x": rx, "y": ry, "w": cw, "h": ch, "rotated": rot,
        })
        right_w = rw - cw - kerf
        bottom_h = rh - ch - kerf
        if right_w >= 50:
            free_rects.append((rx + cw + kerf, ry, right_w, ch))
        if bottom_h >= 50:
            free_rects.append((rx, ry + ch + kerf, rw, bottom_h))

    salvage = [
        {"id": f"SALV-{sheet_id}-{idx+1}", "w": rw, "h": rh, "area": rw * rh}
        for idx, (_, _, rw, rh) in enumerate(free_rects)
        if rw >= 200 and rh >= 200
    ]
    return placements, salvage, unplaced


def _run_pack(
    parts: list[dict[str, Any]],
    offcuts: list[dict[str, Any]],
    stock_w: int,
    stock_h: int,
    stock_cost_usd: float,
    kerf: int,
    use_offcuts: bool,
) -> dict[str, Any]:
    expanded: list[dict[str, Any]] = []
    for p in parts:
        for i in range(int(p.get("qty", 1))):
            expanded.append({
                "label": f"{p['label']}#{i+1}" if int(p.get("qty", 1)) > 1 else p["label"],
                "order_id": p.get("order_id", "ORD-1"),
                "w": int(p["w"]),
                "h": int(p["h"]),
                "allow_rotate": bool(p.get("allow_rotate", True)),
            })
    expanded.sort(key=lambda x: (-(x["w"] * x["h"]), -max(x["w"], x["h"])))

    remaining = expanded
    used_sheets: list[dict[str, Any]] = []
    new_salvage: list[dict[str, Any]] = []
    unused_offcuts: list[dict[str, Any]] = []
    new_stock_used = 0
    offcuts_used = 0

    if use_offcuts:
        sorted_offcuts = sorted(offcuts, key=lambda o: (int(o["w"]) * int(o["h"])))
        for idx, oc in enumerate(sorted_offcuts):
            oid = str(oc.get("id") or f"OC-AUTO-{idx+1}")
            ow, oh = int(oc["w"]), int(oc["h"])
            if not remaining:
                unused_offcuts.append({"id": oid, "w": ow, "h": oh, "area": ow * oh})
                continue
            placed, salvage, still = _pack_guillotine(ow, oh, kerf, remaining, sheet_id=oid)
            if placed:
                offcuts_used += 1
                used_sheets.append({
                    "sheet_id": oid,
                    "source": "offcut",
                    "w": ow, "h": oh,
                    "placements": placed,
                    "salvage": salvage,
                })
                new_salvage.extend(salvage)
                remaining = still
            else:
                unused_offcuts.append({"id": oid, "w": ow, "h": oh, "area": ow * oh})

    safety = 0
    while remaining and safety < 100:
        safety += 1
        sid = f"NEW-{new_stock_used + 1}"
        placed, salvage, still = _pack_guillotine(stock_w, stock_h, kerf, remaining, sheet_id=sid)
        if not placed:
            break
        new_stock_used += 1
        used_sheets.append({
            "sheet_id": sid,
            "source": "new_stock",
            "w": stock_w, "h": stock_h,
            "placements": placed,
            "salvage": salvage,
        })
        new_salvage.extend(salvage)
        remaining = still

    part_area = sum(pl["w"] * pl["h"] for sh in used_sheets for pl in sh["placements"])
    sheet_area = sum(sh["w"] * sh["h"] for sh in used_sheets)
    util = round((part_area / sheet_area) * 100, 1) if sheet_area else 0.0
    updated_inventory = sorted(unused_offcuts + new_salvage, key=lambda s: -int(s["area"]))

    return {
        "sheets": used_sheets,
        "offcuts_used": offcuts_used,
        "new_stock_used": new_stock_used,
        "cost_usd": round(new_stock_used * stock_cost_usd, 2),
        "utilization_pct": util,
        "unplaced_count": len(remaining),
        "unplaced_parts": remaining,
        "unused_input_offcuts": unused_offcuts,
        "salvage_offcuts": sorted(new_salvage, key=lambda s: -int(s["area"])),
        "updated_offcut_inventory": updated_inventory,
    }


def optimize_cutplan(
    parts: list[dict[str, Any]],
    offcuts: list[dict[str, Any]],
    stock_w: int = 2440,
    stock_h: int = 1220,
    stock_cost_usd: float = 68.0,
    kerf: int = 3,
) -> dict[str, Any]:
    with_offcuts = _run_pack(parts, offcuts, stock_w, stock_h, stock_cost_usd, kerf, use_offcuts=True)
    fresh_only = _run_pack(parts, [], stock_w, stock_h, stock_cost_usd, kerf, use_offcuts=False)
    savings_valid = (with_offcuts["unplaced_count"] == 0) and (fresh_only["unplaced_count"] == 0)
    sheets_saved = (fresh_only["new_stock_used"] - with_offcuts["new_stock_used"]) if savings_valid else None
    dollars_saved = round(fresh_only["cost_usd"] - with_offcuts["cost_usd"], 2) if savings_valid else None
    return {
        "stock_w": stock_w, "stock_h": stock_h, "kerf": kerf, "stock_cost_usd": stock_cost_usd,
        "with_offcuts": with_offcuts,
        "fresh_only_baseline": {
            "new_stock_used": fresh_only["new_stock_used"],
            "cost_usd": fresh_only["cost_usd"],
            "utilization_pct": fresh_only["utilization_pct"],
            "unplaced_count": fresh_only["unplaced_count"],
        },
        "savings_valid": savings_valid,
        "sheets_saved": sheets_saved,
        "dollars_saved_usd": dollars_saved,
    }
