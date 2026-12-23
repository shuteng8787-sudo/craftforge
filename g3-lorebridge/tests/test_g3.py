"""Unit tests for G3 LoreBridge localization QA & delta engine."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("g3_qa", HERE / "qa_engine.py")
mod = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(mod)


class TestG3LoreBridge(unittest.TestCase):
    def test_delta_and_all_qa_checks(self) -> None:
        base = mod.parse_godot_csv("keys,en,zh\nA,Hello {name},你好 {name}\nB,Iron Shield,铁盾\n")
        upd = mod.parse_godot_csv("keys,en,zh\nA,Hello {name},你好\nB,Iron Shield,钢盾\nC,[b]Boss %s[/b],[b]头目 %s\n")
        delta = mod.extract_delta(base, upd)
        self.assertEqual(delta["added"], ["C"])
        qa = mod.run_qa(upd, glossary={"Iron Shield": {"zh": "铁盾"}}, max_chars=25)
        checks = {i["check"] for i in qa["issues"]}
        self.assertIn("placeholder_mismatch", checks)
        self.assertIn("glossary_violation", checks)
        self.assertIn("bbcode_unbalanced", checks)

    def test_po_parser(self) -> None:
        po = '# comment\nmsgid "Hello %s"\nmsgstr "你好 %s"\n\nmsgid "Multi"\n" line"\nmsgstr "多行"\n'
        parsed = mod.parse_po(po)
        self.assertEqual(parsed["Hello %s"], "你好 %s")
        self.assertEqual(parsed["Multi line"], "多行")

    def test_quoted_csv_comma_no_false_placeholder_error(self) -> None:
        cat = mod.parse_godot_csv('keys,en,zh\nHELLO,"Hello, %s",你好 %s\n')
        self.assertEqual(cat["HELLO"]["en"], "Hello, %s")
        self.assertEqual(cat["HELLO"]["zh"], "你好 %s")
        qa = mod.run_qa(cat, source_lang="en", target_langs=["zh"])
        self.assertEqual(qa["issues_count"], 0)


if __name__ == "__main__":
    unittest.main()
