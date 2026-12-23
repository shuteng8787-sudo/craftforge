"""Build CraftForge (Plan G) zero-token browser-local utility suite with 7/7 SEO/GEO."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OPS_DIR = Path(__file__).resolve().parent
ROOT_DIR = OPS_DIR.parent
DIST_DIR = ROOT_DIR / "dist-site"
BASE_URL = "https://shuteng8787-sudo.github.io/craftforge"

SHARED_CSS = """
:root{--bg:#0b1120;--card:#162032;--border:#2b3a55;--text:#e2e8f0;--muted:#94a3b8;--accent:#34d399;--blue:#38bdf8;--warn:#f59e0b;--bad:#f87171;}
*{box-sizing:border-box}
body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--text);line-height:1.55}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
header{background:#070c17;border-bottom:1px solid var(--border);padding:14px 20px;position:sticky;top:0;z-index:20}
.nav{max-width:1080px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.brand{font-weight:700;font-size:1.05rem;color:#fff}
.nav-links{display:flex;gap:14px;flex-wrap:wrap;font-size:0.92rem}
main{max-width:1080px;margin:0 auto;padding:28px 20px 60px}
.hero{padding:24px;background:linear-gradient(135deg,#064e3b,#0b1120);border:1px solid var(--border);border-radius:14px;margin-bottom:22px}
.hero h1{margin:0 0 8px;font-size:1.75rem}.hero p{margin:0;color:#cbd5e1}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px}
.card{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:18px;margin-bottom:16px}
.card h2,.card h3{margin-top:0}
.muted{color:var(--muted);font-size:0.88rem}
.badge{display:inline-block;padding:2px 8px;border-radius:999px;font-size:0.78rem;background:#064e3b;color:#a7f3d0;margin-right:6px}
.badge.warn{background:#78350f;color:#fde68a}.badge.bad{background:#7f1d1d;color:#fecaca}.badge.blue{background:#0c4a6e;color:#bae6fd}
.btn{background:#059669;color:#fff;border:none;border-radius:8px;padding:8px 14px;cursor:pointer;font-weight:600;font-size:0.9rem}
.btn:hover{background:#047857}.btn.sec{background:transparent;border:1px solid var(--border);color:var(--text)}
textarea,input,select{width:100%;background:#070c17;color:var(--text);border:1px solid var(--border);border-radius:8px;padding:9px;font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:0.82rem}
table{width:100%;border-collapse:collapse;font-size:0.88rem}
th,td{padding:8px;border-bottom:1px solid var(--border);text-align:left;vertical-align:top}
th{color:#cbd5e1;font-weight:600}
.kpi-row{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin-top:16px}
.kpi-box{background:#070c1799;border:1px solid var(--border);border-radius:10px;padding:12px}
.kpi{font-size:1.6rem;font-weight:700;color:#fff}
footer{max-width:1080px;margin:0 auto;padding:20px;border-top:1px solid var(--border);color:var(--muted);font-size:0.84rem;text-align:center}
svg.cut{background:#070c17;border:1px solid var(--border);border-radius:8px;max-width:100%;height:auto;margin:8px 0}
"""


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8", errors="replace"))


def _shell(title: str, desc: str, rel_root: str, body_html: str, extra_js: str = "") -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>{title}</title>
<meta name="description" content="{desc}" />
<meta property="og:title" content="{title}" />
<meta property="og:description" content="{desc}" />
<meta property="og:type" content="website" />
<style>{SHARED_CSS}</style>
</head>
<body>
<header>
  <div class="nav">
    <a class="brand" href="{rel_root}index.html">🛠 CraftForge</a>
    <nav class="nav-links">
      <a href="{rel_root}ledgermatch/index.html">#22 LedgerMatch</a>
      <a href="{rel_root}lorebridge/index.html">#23 LoreBridge</a>
      <a href="{rel_root}worldforge/index.html">#24 WorldForge</a>
      <a href="{rel_root}offcutmind/index.html">#25 OffcutMind</a>
    </nav>
  </div>
</header>
<main>{body_html}</main>
<footer>CraftForge — Independent Layer-1 Sandbox. Zero-token deterministic utilities running 100% locally in your browser. Not CPA, tax, or legal advice.</footer>
{f'<script>{extra_js}</script>' if extra_js else ''}
</body>
</html>
"""


def build_all() -> dict[str, Any]:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    data_out = DIST_DIR / "data"
    data_out.mkdir(parents=True, exist_ok=True)

    g1 = _load_json(ROOT_DIR / "g1-ledgermatch" / "data" / "sample_reconciliation.json")
    g3 = _load_json(ROOT_DIR / "g3-lorebridge" / "data" / "sample_qa.json")
    g4_idx = _load_json(ROOT_DIR / "g4-worldforge" / "data" / "episodes_index.json")
    g4_pack = _load_json(ROOT_DIR / "g4-worldforge" / "data" / "sample_episodes.json")
    g5 = _load_json(ROOT_DIR / "g5-offcutmind" / "data" / "sample_cutplans.json")

    for name, obj in (
        ("sample_reconciliation.json", g1),
        ("sample_qa.json", g3),
        ("episodes_index.json", g4_idx),
        ("sample_episodes.json", g4_pack),
        ("sample_cutplans.json", g5),
    ):
        (data_out / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")

    # Home
    g1_sum = (g1.get("reconciliation") or {}).get("summary") or {}
    g3_qa = g3.get("qa") or {}
    home_body = f"""
<section class="hero">
  <span class="badge">07 · #22–#25 · Layer-1 Sandbox</span>
  <span class="badge blue">0 LLM Tokens · 100% Browser-Local</span>
  <h1>Deterministic Engineering Utilities With Compounding Memory</h1>
  <p>Four focused operational tools built for e-commerce reconciliation, indie game localization QA, AI agent dispatch evaluation, and small-shop offcut optimization. Your data never leaves your browser.</p>
  <div class="kpi-row">
    <div class="kpi-box"><div class="kpi">{g1_sum.get('payout_count', 0)}</div><div class="muted">#22 Sample Payouts</div></div>
    <div class="kpi-box"><div class="kpi">{g3_qa.get('checks_run', 0)}</div><div class="muted">#23 Deterministic QA Checks</div></div>
    <div class="kpi-box"><div class="kpi">{g4_idx.get('episodes_count', 0)}</div><div class="muted">#24 Dispatch Episodes ({g4_idx.get('hard_instances_count', 0)} hard)</div></div>
    <div class="kpi-box"><div class="kpi">${g5.get('total_dollars_saved_usd', 0)}</div><div class="muted">#25 Sample Offcut Savings</div></div>
  </div>
</section>
<div class="grid">
  <div class="card">
    <h3>#22 · LedgerMatch</h3>
    <p class="muted">Shopify/Stripe payout vs. bank deposit reconciler using exact integer cents, split settlements, and reusable JSON mapping rules.</p>
    <a class="btn" href="ledgermatch/index.html">Open Reconciler →</a>
  </div>
  <div class="card">
    <h3>#23 · LoreBridge</h3>
    <p class="muted">Godot CSV / GNU Gettext <code>.po</code> incremental delta extractor plus placeholder, BBCode, glossary & overflow QA.</p>
    <a class="btn" href="lorebridge/index.html">Open QA Tool →</a>
  </div>
  <div class="card">
    <h3>#24 · WorldForge</h3>
    <p class="muted">OpenEnv-compatible virtual field-service dispatch RL/eval arena with hard dynamic instances and baseline scores.</p>
    <a class="btn" href="worldforge/index.html">Explore Benchmark →</a>
  </div>
  <div class="card">
    <h3>#25 · OffcutMind</h3>
    <p class="muted">2D guillotine nesting prioritizing reusable workshop offcuts first, with live SVG cut plans & inventory JSON export.</p>
    <a class="btn" href="offcutmind/index.html">Open Optimizer →</a>
  </div>
</div>
<div class="card">
  <h3>Open Data & Specs</h3>
  <p class="muted">
    <a href="data/sample_reconciliation.json">sample_reconciliation.json</a> ·
    <a href="data/sample_qa.json">sample_qa.json</a> ·
    <a href="data/episodes_index.json">episodes_index.json</a> ·
    <a href="data/sample_episodes.json">sample_episodes.json</a> ·
    <a href="data/sample_cutplans.json">sample_cutplans.json</a> ·
    <a href="llms.txt">llms.txt</a>
  </p>
</div>
"""
    (DIST_DIR / "index.html").write_text(
        _shell("CraftForge — Zero-Token Operational Utilities", "Browser-local e-commerce payout reconciliation, Godot localization QA, agent dispatch RL benchmark, and 2D sheet offcut optimizer.", "", home_body),
        encoding="utf-8",
    )

    # G1 LedgerMatch
    (DIST_DIR / "ledgermatch").mkdir(exist_ok=True)
    g1_js = f"""
const SAMPLE = {json.dumps(g1, ensure_ascii=False)};
const toCents = s => Math.round((parseFloat(String(s||'0').trim()) || 0) * 100);
const fmt = c => (c<0?'-':'') + Math.floor(Math.abs(c)/100) + '.' + String(Math.abs(c)%100).padStart(2,'0');
function parseCSV(txt) {{
  const lines = txt.trim().split(/\\r?\\n/).filter(Boolean);
  if (lines.length < 2) return [];
  const hdr = lines[0].split(',').map(s=>s.trim());
  return lines.slice(1).map(ln => {{
    const vals = ln.split(',').map(s=>s.trim());
    const o = {{}}; hdr.forEach((h,i)=>o[h]=vals[i]??''); return o;
  }});
}}
function loadSample() {{
  document.getElementById('payoutCsv').value = ['payout_id,payout_date,gross,fee,refund,chargeback,adjustment']
    .concat(SAMPLE.sample_payouts.map(r=>`${{r.payout_id}},${{r.payout_date}},${{r.gross}},${{r.fee}},${{r.refund}},${{r.chargeback}},${{r.adjustment}}`)).join('\\n');
  document.getElementById('bankCsv').value = ['ref,date,amount,description']
    .concat(SAMPLE.sample_bank.map(r=>`${{r.ref}},${{r.date}},${{r.amount}},${{r.description}}`)).join('\\n');
  document.getElementById('rulesJson').value = JSON.stringify(SAMPLE.sample_rules, null, 2);
  runReconcile();
}}
let lastDiscrepancies = [];
function runReconcile() {{
  const payouts = parseCSV(document.getElementById('payoutCsv').value);
  const banks = parseCSV(document.getElementById('bankCsv').value);
  let rules = [];
  try {{ rules = JSON.parse(document.getElementById('rulesJson').value || '[]'); }} catch {{ rules = []; }}
  const groups = {{}};
  payouts.forEach(r => {{
    const id = r.payout_id || 'PO';
    if (!groups[id]) groups[id] = {{id, date:r.payout_date, gross:0, fee:0, refund:0, cb:0, adj:0, net:0}};
    const g=toCents(r.gross), f=toCents(r.fee), rf=toCents(r.refund), cb=toCents(r.chargeback), ad=toCents(r.adjustment);
    groups[id].gross+=g; groups[id].fee+=f; groups[id].refund+=rf; groups[id].cb+=cb; groups[id].adj+=ad; groups[id].net+=(g-f-rf-cb+ad);
  }});
  const bRows = banks.map((b,i) => {{
    const hit = rules.find(x => (b.description||'').toLowerCase().includes(String(x.contains||'').toLowerCase()));
    return {{ref:b.ref||('B'+i), date:b.date, amt:toCents(b.amount), desc:b.description||'', rule:hit?hit.label:''}};
  }});
  const used = new Set(), matched = [], unPayout = [];
  Object.values(groups).forEach(pg => {{
    const exact = bRows.find(b => !used.has(b.ref) && b.amt===pg.net && Math.abs((Date.parse(b.date)-Date.parse(pg.date))/86400000)<=5);
    if (exact) {{ used.add(exact.ref); matched.push({{type:'exact_1to1', po:pg.id, bank:exact.ref, amt:pg.net, rule:exact.rule}}); return; }}
    const avail = bRows.filter(b => !used.has(b.ref) && Math.abs((Date.parse(b.date)-Date.parse(pg.date))/86400000)<=5);
    let pair = null;
    for (let i=0;i<avail.length;i++) for (let j=i+1;j<avail.length;j++) if (avail[i].amt+avail[j].amt===pg.net) pair=[avail[i],avail[j]];
    if (pair) {{ used.add(pair[0].ref); used.add(pair[1].ref); matched.push({{type:'split_1to2', po:pg.id, bank:pair[0].ref+'+'+pair[1].ref, amt:pg.net, rule:pair[0].rule||pair[1].rule}}); }}
    else unPayout.push(pg);
  }});
  const remBank = bRows.filter(b => !used.has(b.ref));
  const unexplained = remBank.filter(b => !b.rule);
  const classified = remBank.filter(b => b.rule);
  lastDiscrepancies = [
    ...unPayout.map(p=>['unmatched_payout', p.id, p.date, fmt(p.net), 'missing bank deposit']),
    ...unexplained.map(b=>['unexplained_bank', b.ref, b.date, fmt(b.amt), b.desc])
  ];
  document.getElementById('outBox').innerHTML = `
    <div class="kpi-row">
      <div class="kpi-box"><div class="kpi">${{matched.length}}</div><div class="muted">Matched Payouts</div></div>
      <div class="kpi-box"><div class="kpi">${{unPayout.length}}</div><div class="muted">Unmatched Payouts</div></div>
      <div class="kpi-box"><div class="kpi">${{classified.length}}</div><div class="muted">Rule-Classified Bank</div></div>
      <div class="kpi-box"><div class="kpi">${{unexplained.length}}</div><div class="muted">Unexplained Bank Items</div></div>
    </div>
    <h3 style="margin-top:16px">Matched Settlements</h3>
    <table><thead><tr><th>Type</th><th>Payout</th><th>Bank Ref</th><th>Amount</th><th>Rule</th></tr></thead>
    <tbody>${{matched.map(m=>`<tr><td><span class="badge">${{m.type}}</span></td><td>${{m.po}}</td><td>${{m.bank}}</td><td>$${{fmt(m.amt)}}</td><td>${{m.rule||'-'}}</td></tr>`).join('')}}</tbody></table>
    <h3 style="margin-top:16px">Discrepancies</h3>
    <table><thead><tr><th>Kind</th><th>ID</th><th>Date</th><th>Amount</th><th>Detail</th></tr></thead>
    <tbody>${{lastDiscrepancies.length?lastDiscrepancies.map(d=>`<tr><td><span class="badge bad">${{d[0]}}</span></td><td>${{d[1]}}</td><td>${{d[2]}}</td><td>$${{d[3]}}</td><td>${{d[4]}}</td></tr>`).join(''):'<tr><td colspan="5" class="muted">Zero discrepancies.</td></tr>'}}</tbody></table>`;
}}
function exportRules() {{
  const blob = new Blob([document.getElementById('rulesJson').value], {{type:'application/json'}});
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'ledgermatch_rules.json'; a.click();
}}
function exportDisc() {{
  const csv = ['kind,id,date,amount,detail'].concat(lastDiscrepancies.map(r=>r.map(x=>`"${{String(x).replace(/"/g,'""')}}"`).join(','))).join('\\n');
  const blob = new Blob([csv], {{type:'text/csv'}});
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'ledgermatch_discrepancies.csv'; a.click();
}}
document.addEventListener('DOMContentLoaded', loadSample);
"""
    g1_body = """
<div class="hero">
  <h1>#22 · LedgerMatch — Browser-Local Payout Reconciler</h1>
  <p>Exact integer-cent reconciliation between Shopify/Stripe payout CSVs and bank deposits. Data stays 100% in your browser. <em>Not CPA, tax, or accounting advice.</em></p>
</div>
<div class="card">
  <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px">
    <button class="btn" onclick="runReconcile()">Reconcile Now</button>
    <button class="btn sec" onclick="loadSample()">Load Sample</button>
    <button class="btn sec" onclick="exportRules()">Export Rules JSON</button>
    <button class="btn sec" onclick="exportDisc()">Export Discrepancies CSV</button>
  </div>
  <div class="grid2">
    <div><label class="muted">Payout CSV</label><textarea id="payoutCsv" rows="8"></textarea></div>
    <div><label class="muted">Bank Statement CSV</label><textarea id="bankCsv" rows="8"></textarea></div>
  </div>
  <div style="margin-top:12px"><label class="muted">Reusable Mapping Rules (JSON)</label><textarea id="rulesJson" rows="5"></textarea></div>
</div>
<div class="card" id="outBox"></div>
"""
    (DIST_DIR / "ledgermatch" / "index.html").write_text(
        _shell("G1 LedgerMatch — CraftForge", "100% browser-local Shopify and Stripe payout vs. bank reconciliation engine with exact integer-cent math.", "../", g1_body, g1_js),
        encoding="utf-8",
    )

    # G3 LoreBridge
    (DIST_DIR / "lorebridge").mkdir(exist_ok=True)
    g3_js = f"""
const SAMPLE = {json.dumps(g3, ensure_ascii=False)};
function parseCSV(txt) {{
  const lines = txt.trim().split(/\\r?\\n/).filter(Boolean);
  if (lines.length < 2) return {{}};
  const hdr = lines[0].split(',').map(s=>s.trim());
  const out = {{}};
  lines.slice(1).forEach(ln => {{
    const vals = ln.split(',');
    const k = (vals[0]||'').trim(); if (!k) return;
    out[k] = {{}}; hdr.slice(1).forEach((h,i)=>out[k][h]=(vals[i+1]||''));
  }});
  return out;
}}
const PH_RE = /(%(?:\\d+\\$)?[+\\- 0#]*\\d*(?:\\.\\d+)?[sdifuxX]|\\{{[A-Za-z0-9_.:-]+\\}})/g;
function phSig(s) {{ return ((s||'').match(PH_RE)||[]).sort().join('|'); }}
function bbOk(s) {{
  const re = /\\[(\\/?)([a-zA-Z]+)(?:=[^\\]]*)?\\]/g; const st=[]; let m;
  while ((m = re.exec(s||''))) {{
    const t=m[2].toLowerCase();
    if (!m[1]) st.push(t); else {{ if (!st.length || st.pop()!==t) return false; }}
  }}
  return st.length===0;
}}
let lastDeltaRows = [];
function loadSample() {{
  document.getElementById('baseCsv').value = SAMPLE.base_csv.trim();
  document.getElementById('updCsv').value = SAMPLE.updated_csv.trim();
  document.getElementById('glossJson').value = JSON.stringify(SAMPLE.glossary, null, 2);
  runQA();
}}
function runQA() {{
  const base = parseCSV(document.getElementById('baseCsv').value);
  const upd = parseCSV(document.getElementById('updCsv').value);
  let gloss = {{}}; try {{ gloss = JSON.parse(document.getElementById('glossJson').value||'{{}}'); }} catch {{ gloss={{}}; }}
  const added=[], changed=[];
  Object.keys(upd).forEach(k => {{
    if (!base[k]) added.push(k);
    else if ((upd[k].en||'') !== (base[k].en||'')) changed.push(k);
  }});
  lastDeltaRows = [...added, ...changed].map(k=>[added.includes(k)?'added':'changed', k, upd[k].en||'']);
  const langs = Array.from(new Set(Object.values(upd).flatMap(r=>Object.keys(r)))).filter(l=>l!=='en');
  const issues = [];
  Object.keys(upd).forEach(k => {{
    const src = upd[k].en||'';
    langs.forEach(lg => {{
      const tgt = upd[k][lg]||'';
      if (!tgt.trim()) {{ issues.push({{k,lg,sev:'high',chk:'missing_translation',d:'Empty string'}}); return; }}
      if (phSig(src)!==phSig(tgt)) issues.push({{k,lg,sev:'critical',chk:'placeholder_mismatch',d:`Expected [${{phSig(src)}}], got [${{phSig(tgt)}}]`}});
      if (!bbOk(tgt)) issues.push({{k,lg,sev:'critical',chk:'bbcode_unbalanced',d:`Broken BBCode in: ${{tgt}}`}});
      Object.entries(gloss).forEach(([term,map])=>{{
        if (src.toLowerCase().includes(term.toLowerCase()) && map[lg] && !tgt.includes(map[lg]))
          issues.push({{k,lg,sev:'medium',chk:'glossary_violation',d:`Expected "${{map[lg]}}" for "${{term}}"`}});
      }});
      if (tgt.length>40 || (src.length>=6 && tgt.length>src.length*1.8))
        issues.push({{k,lg,sev:'low',chk:'ui_overflow',d:`len=${{tgt.length}} vs src=${{src.length}}`}});
    }});
  }});
  document.getElementById('qaOut').innerHTML = `
    <div class="kpi-row">
      <div class="kpi-box"><div class="kpi">${{Object.keys(upd).length}}</div><div class="muted">Keys Scanned</div></div>
      <div class="kpi-box"><div class="kpi">${{added.length}} / ${{changed.length}}</div><div class="muted">Delta (Added / Changed)</div></div>
      <div class="kpi-box"><div class="kpi">${{issues.length}}</div><div class="muted">QA Issues Found</div></div>
    </div>
    <h3 style="margin-top:16px">Issues Table</h3>
    <table><thead><tr><th>Severity</th><th>Key</th><th>Lang</th><th>Check</th><th>Detail</th></tr></thead>
    <tbody>${{issues.map(i=>`<tr><td><span class="badge ${{i.sev==='critical'||i.sev==='high'?'bad':'warn'}}">${{i.sev}}</span></td><td>${{i.k}}</td><td>${{i.lg}}</td><td>${{i.chk}}</td><td>${{i.d}}</td></tr>`).join('')}}</tbody></table>`;
}}
function exportDelta() {{
  const csv = ['status,key,en'].concat(lastDeltaRows.map(r=>r.map(x=>`"${{String(x).replace(/"/g,'""')}}"`).join(','))).join('\\n');
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([csv],{{type:'text/csv'}})); a.download='lorebridge_delta.csv'; a.click();
}}
document.addEventListener('DOMContentLoaded', loadSample);
"""
    g3_body = """
<div class="hero">
  <h1>#23 · LoreBridge — Indie Game Localization Delta & QA</h1>
  <p>Browser-local Godot CSV incremental delta extractor, placeholder crash guard, BBCode tag checker, glossary validator, and UI overflow detector.</p>
</div>
<div class="card">
  <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px">
    <button class="btn" onclick="runQA()">Run QA & Delta</button>
    <button class="btn sec" onclick="loadSample()">Load Godot Sample</button>
    <button class="btn sec" onclick="exportDelta()">Export Delta CSV</button>
  </div>
  <div class="grid2">
    <div><label class="muted">Base Godot CSV</label><textarea id="baseCsv" rows="7"></textarea></div>
    <div><label class="muted">Updated Godot CSV</label><textarea id="updCsv" rows="7"></textarea></div>
  </div>
  <div style="margin-top:12px"><label class="muted">Glossary Termbase (JSON)</label><textarea id="glossJson" rows="4"></textarea></div>
</div>
<div class="card" id="qaOut"></div>
"""
    (DIST_DIR / "lorebridge" / "index.html").write_text(
        _shell("G3 LoreBridge — CraftForge", "Godot CSV incremental localization delta extractor and deterministic QA checker for indie games.", "../", g3_body, g3_js),
        encoding="utf-8",
    )

    # G4 WorldForge
    (DIST_DIR / "worldforge").mkdir(exist_ok=True)
    g4_js = f"""
const IDX = {json.dumps(g4_idx, ensure_ascii=False)};
function renderWF() {{
  const eps = IDX.episodes || [];
  document.getElementById('wfRows').innerHTML = eps.map(e => `<tr>
    <td><strong>${{e.episode_id}}</strong><br/><span class="muted">${{e.tech_count}} techs (${{e.absent_techs}} absent) · ${{e.order_count}} jobs</span></td>
    <td><span class="badge ${{e.is_hard_instance?'bad':'blue'}}">${{e.is_hard_instance?'HARD':'standard'}}</span></td>
    <td>${{e.greedy_nearest.reward}}<br/><span class="muted">SLA breach: ${{Math.round(e.greedy_nearest.sla_breach_rate*100)}}%</span></td>
    <td>${{e.priority_sla_first.reward}}<br/><span class="muted">SLA breach: ${{Math.round(e.priority_sla_first.sla_breach_rate*100)}}%</span></td>
  </tr>`).join('');
}}
document.addEventListener('DOMContentLoaded', renderWF);
"""
    g4_body = f"""
<div class="hero">
  <h1>#24 · WorldForge — Agent Dispatch Benchmark Arena</h1>
  <p>Deterministic, OpenEnv-compatible virtual field-service dispatch simulator. Rolling 60-episode cap, zero LLM tokens burned nightly.</p>
  <div class="kpi-row">
    <div class="kpi-box"><div class="kpi">{g4_idx.get('episodes_count', 0)} / {g4_idx.get('archive_cap', 60)}</div><div class="muted">Episodes Archived</div></div>
    <div class="kpi-box"><div class="kpi">{g4_idx.get('hard_instances_count', 0)}</div><div class="muted">Hard Failure Instances</div></div>
  </div>
  <div style="margin-top:14px;display:flex;gap:10px;flex-wrap:wrap">
    <a class="btn" href="../data/sample_episodes.json" download>Download OpenEnv Sample Pack (JSON)</a>
    <a class="btn sec" href="../data/episodes_index.json" download>Download Full Benchmark Index</a>
  </div>
</div>
<div class="card">
  <table><thead><tr><th>Episode</th><th>Class</th><th>Greedy Nearest Baseline</th><th>Priority SLA Baseline</th></tr></thead><tbody id="wfRows"></tbody></table>
</div>
"""
    (DIST_DIR / "worldforge" / "index.html").write_text(
        _shell("G4 WorldForge — CraftForge", "OpenEnv-compatible deterministic field-service dispatch benchmark archive for AI agents.", "../", g4_body, g4_js),
        encoding="utf-8",
    )

    # G5 OffcutMind
    (DIST_DIR / "offcutmind").mkdir(exist_ok=True)
    g5_js = f"""
const SAMPLE = {json.dumps(g5, ensure_ascii=False)};
const COLORS = ['#0ea5e9','#10b981','#f59e0b','#8b5cf6','#ec4899','#14b8a6'];
function packOne(sw, sh, kerf, rem) {{
  const free = [[0,0,sw,sh]], placed = [], un = [];
  rem.forEach(p => {{
    let best = null;
    free.forEach(([rx,ry,rw,rh], ri) => {{
      const opts = [[false,p.w,p.h]]; if (p.allow_rotate!==false && p.w!==p.h) opts.push([true,p.h,p.w]);
      opts.forEach(([rot,cw,ch]) => {{
        if (cw<=rw && ch<=rh) {{
          const cand = [rw*rh-cw*ch, ry, rx, ri, cw, ch, rot];
          if (!best || cand[0]<best[0]) best = cand;
        }}
      }});
    }});
    if (!best) {{ un.push(p); return; }}
    const [,,,ri,cw,ch,rot] = best;
    const [rx,ry,rw,rh] = free.splice(ri,1)[0];
    placed.push({{label:p.label, x:rx, y:ry, w:cw, h:ch, rot}});
    if (rw-cw-kerf>=50) free.push([rx+cw+kerf, ry, rw-cw-kerf, ch]);
    if (rh-ch-kerf>=50) free.push([rx, ry+ch+kerf, rw, rh-ch-kerf]);
  }});
  const salvage = free.filter(f=>f[2]>=200&&f[3]>=200).map(f=>({{w:f[2],h:f[3]}}));
  return {{placed, salvage, un}};
}}
function renderScenario(sc) {{
  const out = document.getElementById('cutOut');
  const p = sc.plan;
  const wo = p.with_offcuts;
  const svgs = wo.sheets.map(sh => {{
    const scale = 680 / Math.max(sh.w, 1200);
    const W = Math.round(sh.w * scale), H = Math.round(sh.h * scale);
    const rects = sh.placements.map((pl, idx) => {{
      const x=pl.x*scale, y=pl.y*scale, w=pl.w*scale, h=pl.h*scale, c=COLORS[idx%COLORS.length];
      return `<rect x="${{x}}" y="${{y}}" width="${{w}}" height="${{h}}" fill="${{c}}55" stroke="${{c}}" stroke-width="1.5"/>` +
             (w>48&&h>22 ? `<text x="${{x+5}}" y="${{y+15}}" fill="#f8fafc" font-size="11">${{pl.label}}</text>` : '');
    }}).join('');
    return `<div><div class="muted"><span class="badge ${{sh.source==='offcut'?'':'blue'}}">${{sh.source}}</span> <strong>${{sh.sheet_id}}</strong> (${{sh.w}}×${{sh.h}} mm) — ${{sh.placements.length}} parts</div>
      <svg class="cut" viewBox="0 0 ${{W}} ${{H}}" width="${{W}}" height="${{H}}"><rect x="0" y="0" width="${{W}}" height="${{H}}" fill="#0f172a" stroke="#475569"/>${{rects}}</svg></div>`;
  }}).join('');
  out.innerHTML = `<div class="kpi-row">
    <div class="kpi-box"><div class="kpi">${{wo.offcuts_used}}</div><div class="muted">Offcuts Reused</div></div>
    <div class="kpi-box"><div class="kpi">${{wo.new_stock_used}} vs ${{p.fresh_only_baseline.new_stock_used}}</div><div class="muted">New Sheets (vs Baseline)</div></div>
    <div class="kpi-box"><div class="kpi">${{wo.utilization_pct}}%</div><div class="muted">Utilization</div></div>
    <div class="kpi-box"><div class="kpi" style="color:var(--accent)">$${{p.dollars_saved_usd}}</div><div class="muted">Savings vs Fresh-Only</div></div>
  </div><div style="margin-top:16px">${{svgs}}</div>`;
}}
function exportOffcuts() {{
  const idx = parseInt(document.getElementById('scSelect').value || '0', 10);
  const sc = SAMPLE.scenarios[idx];
  const data = {{exported_from: sc.id, salvage_offcuts: sc.plan.with_offcuts.salvage_offcuts}};
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{{type:'application/json'}})); a.download='offcut_inventory.json'; a.click();
}}
function init() {{
  const sel = document.getElementById('scSelect');
  sel.innerHTML = SAMPLE.scenarios.map((s,i)=>`<option value="${{i}}">${{s.name}} (saved $${{s.plan.dollars_saved_usd}})</option>`).join('');
  sel.onchange = () => renderScenario(SAMPLE.scenarios[parseInt(sel.value,10)]);
  renderScenario(SAMPLE.scenarios[0]);
}}
document.addEventListener('DOMContentLoaded', init);
"""
    g5_body = """
<div class="hero">
  <h1>#25 · OffcutMind — 2D Sheet Nesting & Offcut Optimizer</h1>
  <p>Cross-order guillotine cutting prioritizing existing workshop offcuts before opening new stock sheets. Live SVG cut plans & persistent inventory JSON.</p>
</div>
<div class="card">
  <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
    <select id="scSelect" style="max-width:420px"></select>
    <button class="btn sec" onclick="exportOffcuts()">Export Salvage Offcuts JSON</button>
  </div>
</div>
<div class="card" id="cutOut"></div>
"""
    (DIST_DIR / "offcutmind" / "index.html").write_text(
        _shell("G5 OffcutMind — CraftForge", "2D guillotine sheet cutting optimizer prioritizing reusable workshop offcuts with live SVG diagrams.", "../", g5_body, g5_js),
        encoding="utf-8",
    )

    # SEO / GEO files (7/7)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    (DIST_DIR / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n",
        encoding="utf-8",
    )
    (DIST_DIR / "llms.txt").write_text(
        f"""# CraftForge (07 · #22–#25 · Layer-1 Sandbox)
> Four zero-token, deterministic, browser-local operational utilities & open eval benchmarks.

- Home: {BASE_URL}/
- G1 LedgerMatch: {BASE_URL}/ledgermatch/
- G3 LoreBridge: {BASE_URL}/lorebridge/
- G4 WorldForge: {BASE_URL}/worldforge/
- G5 OffcutMind: {BASE_URL}/offcutmind/
- OpenEnv Sample Pack: {BASE_URL}/data/sample_episodes.json
""",
        encoding="utf-8",
    )
    pages = ["/", "/ledgermatch/", "/lorebridge/", "/worldforge/", "/offcutmind/"]
    urls_xml = "\n".join(f"  <url><loc>{BASE_URL}{p}</loc><lastmod>{today}</lastmod></url>" for p in pages)
    (DIST_DIR / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls_xml}\n</urlset>\n',
        encoding="utf-8",
    )
    (DIST_DIR / "feed.xml").write_text(
        f"""<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>CraftForge Updates</title>
  <id>{BASE_URL}/</id>
  <updated>{now_iso}</updated>
  <link href="{BASE_URL}/" />
  <entry>
    <title>CraftForge 07 (#22–#25) Utilities & WorldForge Benchmark Updated</title>
    <id>{BASE_URL}/#update-{today}</id>
    <updated>{now_iso}</updated>
    <link href="{BASE_URL}/worldforge/" />
    <summary>G1 ({g1_sum.get('payout_count',0)} payouts), G3 ({g3_qa.get('checks_run',0)} QA checks), G4 ({g4_idx.get('episodes_count',0)} dispatch episodes), G5 (${g5.get('total_dollars_saved_usd',0)} offcut savings).</summary>
  </entry>
</feed>
""",
        encoding="utf-8",
    )
    return {"ok": True, "dist_dir": str(DIST_DIR), "pages": len(pages) + 1}


def main() -> int:
    print(json.dumps(build_all(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
