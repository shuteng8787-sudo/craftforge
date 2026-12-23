"""G3 LoreBridge sample catalog collector (zero LLM tokens)."""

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
import qa_engine  # noqa: E402

BASE_CSV = """keys,en,zh,es
UI_PLAY,Play,开始游戏,Jugar
ITEM_BLADE,Starlight Blade,星辉之刃,Hoja Estelar
HUD_HP,HP: {hp}/{max_hp},生命值：{hp}/{max_hp},PV: {hp}/{max_hp}
"""

UPDATED_CSV = """keys,en,zh,es
UI_PLAY,Play,开始游戏,Comenzar la aventura ahora mismo
ITEM_BLADE,Starlight Blade,星光剑,Hoja Estelar
HUD_HP,HP: {hp}/{max_hp},生命值：{hp},PV: {hp}/{max_hp}
BOSS_INTRO,[b]Commander %s[/b] arrives!,[b]指挥官 %s 登场！,¡[b]Comandante %s[/b] llega!
UI_QUIT,Quit,退出,
"""

GLOSSARY = {
    "Starlight Blade": {"zh": "星辉之刃", "es": "Hoja Estelar"},
}


def main() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    base = qa_engine.parse_godot_csv(BASE_CSV)
    updated = qa_engine.parse_godot_csv(UPDATED_CSV)
    delta = qa_engine.extract_delta(base, updated, source_lang="en")
    qa = qa_engine.run_qa(updated, source_lang="en", target_langs=["zh", "es"], glossary=GLOSSARY, max_ratio=1.8, max_chars=40)
    payload = {
        "schema_version": "g3-lorebridge-v1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "base_csv": BASE_CSV,
        "updated_csv": UPDATED_CSV,
        "glossary": GLOSSARY,
        "delta": delta,
        "qa": qa,
    }
    (DATA_DIR / "sample_qa.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = {
        "generated_at": payload["generated_at"],
        "checks_run": qa["checks_run"],
        "issues_count": qa["issues_count"],
        "delta_added": len(delta["added"]),
        "delta_changed": len(delta["changed"]),
    }
    (DATA_DIR / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
