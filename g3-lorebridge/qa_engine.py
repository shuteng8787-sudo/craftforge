"""G3 LoreBridge — deterministic indie game localization delta extractor & QA validator."""

from __future__ import annotations

import csv
import io
import re
from collections import Counter
from typing import Any

PLACEHOLDER_RE = re.compile(r"(%(?:\d+\$)?[+\- 0#]*\d*(?:\.\d+)?[sdifuxX]|\{[A-Za-z0-9_.:-]+\})")
BBCODE_TAG_RE = re.compile(r"\[(/?)([a-zA-Z]+)(?:=[^\]]*)?\]")


def parse_godot_csv(text: str) -> dict[str, dict[str, str]]:
    """Parse Godot CSV format: keys,en,ja,zh,... -> {key: {lang: value}}."""
    reader = csv.DictReader(io.StringIO(text.strip()))
    out: dict[str, dict[str, str]] = {}
    if not reader.fieldnames:
        return out
    key_col = reader.fieldnames[0]
    for row in reader:
        k = (row.get(key_col) or "").strip()
        if not k:
            continue
        out[k] = {c: (row.get(c) or "") for c in reader.fieldnames[1:] if c}
    return out


def parse_po(text: str) -> dict[str, str]:
    """Lightweight GNU Gettext .po parser returning {msgid: msgstr}."""
    entries: dict[str, str] = {}
    cur_id: list[str] = []
    cur_str: list[str] = []
    mode: str | None = None

    def flush() -> None:
        if cur_id:
            msgid = "".join(cur_id)
            if msgid:
                entries[msgid] = "".join(cur_str)

    def unquote(s: str) -> str:
        s = s.strip()
        if s.startswith('"') and s.endswith('"'):
            return s[1:-1].replace(r"\n", "\n").replace(r'\"', '"')
        return s

    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("msgid "):
            flush()
            cur_id, cur_str, mode = [unquote(line[6:])], [], "id"
        elif line.startswith("msgstr "):
            cur_str, mode = [unquote(line[7:])], "str"
        elif line.startswith('"') and mode == "id":
            cur_id.append(unquote(line))
        elif line.startswith('"') and mode == "str":
            cur_str.append(unquote(line))
    flush()
    return entries


def extract_delta(
    base_catalog: dict[str, dict[str, str]],
    updated_catalog: dict[str, dict[str, str]],
    source_lang: str = "en",
) -> dict[str, list[str]]:
    added, changed, removed = [], [], []
    for k, row in updated_catalog.items():
        if k not in base_catalog:
            added.append(k)
        elif row.get(source_lang, "") != base_catalog[k].get(source_lang, ""):
            changed.append(k)
    for k in base_catalog:
        if k not in updated_catalog:
            removed.append(k)
    return {"added": sorted(added), "changed": sorted(changed), "removed": sorted(removed)}


def _bbcode_balance_ok(text: str) -> bool:
    stack: list[str] = []
    for closing, tag in BBCODE_TAG_RE.findall(text):
        t = tag.lower()
        if not closing:
            stack.append(t)
        else:
            if not stack or stack[-1] != t:
                return False
            stack.pop()
    return not stack


def run_qa(
    catalog: dict[str, dict[str, str]],
    source_lang: str = "en",
    target_langs: list[str] | None = None,
    glossary: dict[str, dict[str, str]] | None = None,
    max_ratio: float = 1.6,
    max_chars: int = 80,
) -> dict[str, Any]:
    issues: list[dict[str, Any]] = []
    checks_run = 0
    langs = target_langs or sorted({lg for row in catalog.values() for lg in row.keys() if lg != source_lang})
    termbase = glossary or {}

    for key, row in sorted(catalog.items()):
        src = row.get(source_lang, "")
        src_ph = Counter(PLACEHOLDER_RE.findall(src))
        src_nl = src.count("\\n") + src.count("\n")

        for lg in langs:
            tgt = row.get(lg, "")
            if not tgt.strip():
                checks_run += 1
                issues.append({"key": key, "lang": lg, "severity": "high", "check": "missing_translation", "detail": "Empty target string."})
                continue

            # 1. Placeholder integrity
            checks_run += 1
            tgt_ph = Counter(PLACEHOLDER_RE.findall(tgt))
            if src_ph != tgt_ph:
                issues.append({
                    "key": key, "lang": lg, "severity": "critical",
                    "check": "placeholder_mismatch",
                    "detail": f"Expected {dict(src_ph)}, got {dict(tgt_ph)}",
                })

            # 2. BBCode & escape balance
            checks_run += 1
            if not _bbcode_balance_ok(tgt):
                issues.append({"key": key, "lang": lg, "severity": "critical", "check": "bbcode_unbalanced", "detail": f"Broken BBCode tags in {tgt!r}"})
            elif (tgt.count("\\n") + tgt.count("\n")) != src_nl:
                issues.append({"key": key, "lang": lg, "severity": "medium", "check": "newline_mismatch", "detail": f"Source newlines={src_nl}, target={tgt.count(chr(92)+'n')+tgt.count(chr(10))}"})

            # 3. Glossary consistency
            for term, expected_map in termbase.items():
                if term.lower() in src.lower() and lg in expected_map:
                    checks_run += 1
                    exp = expected_map[lg]
                    if exp not in tgt:
                        issues.append({
                            "key": key, "lang": lg, "severity": "medium",
                            "check": "glossary_violation",
                            "detail": f"Term '{term}' requires '{exp}' in {lg}.",
                        })

            # 4. UI overflow guard
            checks_run += 1
            if len(tgt) > max_chars or (len(src) >= 6 and len(tgt) > len(src) * max_ratio):
                issues.append({
                    "key": key, "lang": lg, "severity": "low",
                    "check": "ui_overflow",
                    "detail": f"Target len={len(tgt)} vs source len={len(src)} (max_chars={max_chars}, max_ratio={max_ratio})",
                })

    sev_counts = Counter(i["severity"] for i in issues)
    return {
        "keys_scanned": len(catalog),
        "target_langs": langs,
        "checks_run": checks_run,
        "issues_count": len(issues),
        "severity_counts": dict(sev_counts),
        "issues": issues,
    }
