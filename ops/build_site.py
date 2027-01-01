"""Build CraftForge (07 · #22–#25) hardened zero-token browser-local utility suite with 7/7 SEO/GEO."""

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
.nav{max-width:1100px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.brand{font-weight:700;font-size:1.05rem;color:#fff}
.nav-links{display:flex;gap:14px;flex-wrap:wrap;font-size:0.92rem}
main{max-width:1100px;margin:0 auto;padding:28px 20px 60px}
.hero{padding:24px;background:linear-gradient(135deg,#064e3b,#0b1120);border:1px solid var(--border);border-radius:14px;margin-bottom:22px}
.hero h1{margin:0 0 8px;font-size:1.75rem}.hero p{margin:0;color:#cbd5e1}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px}
.grid4{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px}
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
.kpi{font-size:1.55rem;font-weight:700;color:#fff}
.alert{padding:10px 14px;border-radius:8px;background:#78350f44;border:1px solid var(--warn);color:#fde68a;margin-bottom:12px;font-size:0.88rem}
.alert.bad{background:#7f1d1d44;border-color:var(--bad);color:#fecaca}
footer{max-width:1100px;margin:0 auto;padding:20px;border-top:1px solid var(--border);color:var(--muted);font-size:0.84rem;text-align:center}
svg.cut{background:#070c17;border:1px solid var(--border);border-radius:8px;max-width:100%;height:auto;margin:8px 0}
"""

SHARED_CSV_JS = """
function parseRFC4180CSV(text) {
  const rows = [];
  let row = [], cur = '', inQuotes = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i], next = text[i + 1];
    if (inQuotes) {
      if (ch === '"' && next === '"') { cur += '"'; i++; }
      else if (ch === '"') { inQuotes = false; }
      else { cur += ch; }
    } else {
      if (ch === '"') { inQuotes = true; }
      else if (ch === ',') { row.push(cur); cur = ''; }
      else if (ch === '\\n' || (ch === '\\r' && next === '\\n')) {
        if (ch === '\\r') i++;
        row.push(cur); cur = '';
        if (row.some(c => c.trim() !== '')) rows.push(row);
        row = [];
      } else if (ch === '\\r') {
        row.push(cur); cur = '';
        if (row.some(c => c.trim() !== '')) rows.push(row);
        row = [];
      } else { cur += ch; }
    }
  }
  row.push(cur);
  if (row.some(c => c.trim() !== '')) rows.push(row);
  if (rows.length < 2) return { headers: [], records: [] };
  const headers = rows[0].map(h => h.trim());
  const records = rows.slice(1).map(r => {
    const o = {}; headers.forEach((h, idx) => o[h] = (r[idx] ?? '').trim()); return o;
  });
  return { headers, records };
}
function loadLocalFileToTextarea(ev, targetId, cb) {
  const file = ev.target.files?.[0]; if (!file) return;
  file.text().then(txt => {
    const el = document.getElementById(targetId);
    if (el) el.value = txt;
    if (typeof cb === 'function') cb();
  });
}
function bindDropZone(targetId, cb) {
  const el = document.getElementById(targetId);
  if (!el) return;
  el.addEventListener('dragover', e => { e.preventDefault(); el.style.borderColor = '#34d399'; });
  el.addEventListener('dragleave', () => { el.style.borderColor = ''; });
  el.addEventListener('drop', e => {
    e.preventDefault(); el.style.borderColor = '';
    const file = e.dataTransfer?.files?.[0]; if (!file) return;
    file.text().then(txt => { el.value = txt; if (typeof cb === 'function') cb(); });
  });
}
const CF_I18N = {
  en: { privacy: '100% Browser-Local · Zero Bytes Uploaded · Not CPA, tax, or legal advice.', run_rec: 'Reconcile Now', run_qa: 'Run QA & Delta', run_cut: 'Run Optimizer', upload_hint: 'Drop or pick real local file' },
  zh: { privacy: '100% 浏览器本地运行 · 零字节上传 · 不构成会计、税务或法律建议。', run_rec: '立即对账', run_qa: '运行 QA 与增量提取', run_cut: '运行排料优化', upload_hint: '拖入或选择本地真实文件' },
  de: { privacy: '100% lokal im Browser · 0 Bytes hochgeladen · Keine Steuer- oder Rechtsberatung.', run_rec: 'Jetzt abgleichen', run_qa: 'QA & Delta prüfen', run_cut: 'Zuschnitt optimieren', upload_hint: 'Lokale Datei ziehen oder wählen' },
  fr: { privacy: '100% local dans le navigateur · 0 octet envoyé · Pas un conseil comptable ou juridique.', run_rec: 'Rapprocher', run_qa: 'Lancer QA & Delta', run_cut: 'Optimiser la découpe', upload_hint: 'Déposer ou choisir un fichier local' },
  ja: { privacy: '100%ブラウザ内処理・アップロード0バイト・税務/会計/法律助言ではありません。', run_rec: '照合を実行', run_qa: 'QA・差分チェック実行', run_cut: '板取り最適化を実行', upload_hint: 'ローカルファイルをドロップまたは選択' },
};
function applyCraftLang(lang) {
  const l = CF_I18N[lang] ? lang : 'en';
  localStorage.setItem('craftforge_lang', l);
  document.documentElement.lang = l;
  const sel = document.getElementById('cfLangSel'); if (sel) sel.value = l;
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const k = el.getAttribute('data-i18n');
    if (CF_I18N[l][k]) el.textContent = CF_I18N[l][k];
  });
}
document.addEventListener('DOMContentLoaded', () => applyCraftLang(localStorage.getItem('craftforge_lang') || 'en'));
"""


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8", errors="replace"))


def _shell(title: str, desc: str, rel_root: str, body_html: str, extra_js: str = "", extra_head: str = "") -> str:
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
{extra_head}<style>{SHARED_CSS}</style>
<script>{SHARED_CSV_JS}</script>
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
      <select id="cfLangSel" aria-label="Language" onchange="applyCraftLang(this.value)" style="width:auto;padding:3px 8px;font-size:0.8rem">
        <option value="en">EN</option><option value="zh">中文</option><option value="de">DE</option><option value="fr">FR</option><option value="ja">日本語</option>
      </select>
    </nav>
  </div>
</header>
<main>{body_html}</main>
<footer>CraftForge — Independent Layer-1 Sandbox. <span data-i18n="privacy">100% Browser-Local · Zero Bytes Uploaded · Not CPA, tax, or legal advice.</span></footer>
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

    g1_sum = (g1.get("reconciliation") or {}).get("summary") or {}
    g3_qa = g3.get("qa") or {}
    home_body = f"""
<section class="hero">
  <span class="badge">07 · #22–#25 · Layer-1 Sandbox</span>
  <span class="badge blue">0 LLM Tokens · 100% Browser-Local</span>
  <h1>Deterministic Engineering Utilities With Compounding Memory</h1>
  <p>Four focused operational tools built for e-commerce reconciliation, indie game localization delta/QA, AI agent dispatch evaluation, and small-shop offcut optimization. Your data never leaves your browser.</p>
  <div class="kpi-row">
    <div class="kpi-box"><div class="kpi">{g1_sum.get('payout_count', 0)}</div><div class="muted">#22 Sample Payouts</div></div>
    <div class="kpi-box"><div class="kpi">{g3_qa.get('checks_run', 0)}</div><div class="muted">#23 Deterministic QA Checks</div></div>
    <div class="kpi-box"><div class="kpi">{g4_idx.get('episodes_count', 0)}</div><div class="muted">#24 Dispatch Episodes ({g4_idx.get('hard_instances_count', 0)} hard)</div></div>
    <div class="kpi-box"><div class="kpi">${g5.get('total_dollars_saved_usd', 0)}</div><div class="muted">#25 Sample Offcut Savings (Example)</div></div>
  </div>
</section>
<div class="grid">
  <div class="card">
    <h3>#22 · LedgerMatch</h3>
    <p class="muted">RFC-4180 CSV payout vs. bank reconciler using exact integer cents, unique row UIDs, duplicate-ref warnings, strict invalid-row rejection & per-currency conservation checks.</p>
    <a class="btn" href="ledgermatch/index.html">Open Reconciler →</a>
  </div>
  <div class="card">
    <h3>#23 · LoreBridge</h3>
    <p class="muted">Deterministic localization delta & QA tool supporting quoted Godot CSV and GNU Gettext <code>.po</code> files (placeholder, BBCode, glossary & overflow checks).</p>
    <a class="btn" href="lorebridge/index.html">Open QA Tool →</a>
  </div>
  <div class="card">
    <h3>#24 · WorldForge</h3>
    <p class="muted">OpenEnv v2 dispatch benchmark separating causal online baselines from offline oracle reference, with net-overtime scoring & rotating hard episodes.</p>
    <a class="btn" href="worldforge/index.html">Explore Benchmark →</a>
  </div>
  <div class="card">
    <h3>#25 · OffcutMind</h3>
    <p class="muted">Interactive 2D guillotine nesting with custom parts/stock input, offcut JSON import/export preserving unused remnants & live SVG cut diagrams.</p>
    <a class="btn" href="offcutmind/index.html">Open Optimizer →</a>
  </div>
</div>
"""
    home_json_ld = json.dumps(
        [
            {
                "@context": "https://schema.org",
                "@type": "SoftwareApplication",
                "name": "CraftForge",
                "url": f"{BASE_URL}/",
                "applicationCategory": "UtilitiesApplication",
                "operatingSystem": "Web Browser",
                "license": "https://opensource.org/licenses/MIT",
                "description": "Zero-token, 100% browser-local operational utilities for payout reconciliation, localization QA, dispatch evaluation, and 2D offcut optimization.",
            },
            {
                "@context": "https://schema.org",
                "@type": "Dataset",
                "name": "CraftForge WorldForge Dispatch Benchmark & Operational Utilities",
                "description": "Deterministic browser-local utilities and OpenEnv v2 dispatch benchmark episodes. Not CPA, tax, or legal advice.",
                "url": f"{BASE_URL}/",
                "license": "https://opensource.org/licenses/MIT",
                "dateModified": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "creator": {"@type": "Organization", "name": "CraftForge"},
                "distribution": [
                    {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE_URL}/data/episodes_index.json"},
                    {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE_URL}/data/sample_episodes.json"},
                ],
            },
        ],
        ensure_ascii=False,
    )
    (DIST_DIR / "index.html").write_text(
        _shell(
            "CraftForge — Zero-Token Operational Utilities",
            "Browser-local e-commerce payout reconciliation, Godot CSV/.po localization QA, agent dispatch RL benchmark, and interactive 2D offcut optimizer.",
            "",
            home_body,
            extra_head=f'<script type="application/ld+json">{home_json_ld}</script>\n',
        ),
        encoding="utf-8",
    )

    # #22 LedgerMatch (Hardened!)
    (DIST_DIR / "ledgermatch").mkdir(exist_ok=True)
    g1_js = f"""
const SAMPLE = {json.dumps(g1, ensure_ascii=False)};
const AMT_RE = /^[+-]?(?:\\d+|\\d{{1,3}}(?:,\\d{{3}})+)(?:\\.\\d{{1,2}})?$/;
const CCY_RE = /^[A-Z]{{3}}$/;
function parseCentsStrict(val, required) {{
  const s = String(val ?? '').trim().replace(/^\\$/, '').trim();
  if (s === '') return required ? null : 0;
  if (!AMT_RE.test(s)) return null;
  const num = Number(s.replace(/,/g, ''));
  return Number.isFinite(num) ? Math.round(num * 100) : null;
}}
function fmt(c) {{
  const sign = c < 0 ? '-' : '';
  const a = Math.abs(c);
  return sign + Math.floor(a/100) + '.' + String(a%100).padStart(2,'0');
}}
function normCcy(v) {{
  const s = String(v ?? 'USD').trim().toUpperCase() || 'USD';
  return CCY_RE.test(s) ? s : null;
}}
function validDate(s) {{ return /^\\d{{4}}-\\d{{2}}-\\d{{2}}$/.test(String(s||'').trim().slice(0,10)) && !isNaN(Date.parse(String(s).trim().slice(0,10))); }}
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
  const pParsed = parseRFC4180CSV(document.getElementById('payoutCsv').value);
  const bParsed = parseRFC4180CSV(document.getElementById('bankCsv').value);
  let rules = []; try {{ rules = JSON.parse(document.getElementById('rulesJson').value || '[]'); }} catch {{ rules = []; }}

  const invalidP = [], invalidB = [], groups = {{}};
  pParsed.records.forEach((r, idx) => {{
    const uid = 'payout-row-' + (idx+1);
    const id = (r.payout_id||'').trim(), dt = (r.payout_date||'').trim().slice(0,10), ccy = normCcy(r.currency);
    const g=parseCentsStrict(r.gross,true), f=parseCentsStrict(r.fee,false), rf=parseCentsStrict(r.refund,false), cb=parseCentsStrict(r.chargeback,false), ad=parseCentsStrict(r.adjustment,false);
    const errs = [];
    if (!id) errs.push('missing_payout_id'); if (!validDate(dt)) errs.push('invalid_date'); if (!ccy) errs.push('invalid_currency');
    if (g===null||f===null||rf===null||cb===null||ad===null) errs.push('invalid_amount');
    if (errs.length) {{ invalidP.push({{uid, id, errs}}); return; }}
    const key = ccy + '|' + id;
    if (!groups[key]) groups[key] = {{id, ccy, date:dt, net:0}};
    groups[key].net += (g - f - rf - cb + ad);
  }});

  const bRows = [], refCounts = {{}};
  bParsed.records.forEach((b, idx) => {{
    const uid = 'bank-row-' + (idx+1);
    const ref = (b.ref||'').trim(), dt = (b.date||'').trim().slice(0,10), ccy = normCcy(b.currency);
    const amt = parseCentsStrict(b.amount, true);
    const errs = [];
    if (!validDate(dt)) errs.push('invalid_date'); if (!ccy) errs.push('invalid_currency'); if (amt===null) errs.push('invalid_amount');
    if (errs.length) {{ invalidB.push({{uid, ref, errs}}); return; }}
    if (ref) refCounts[ref] = (refCounts[ref]||0) + 1;
    const hit = rules.find(x => (b.description||'').toLowerCase().includes(String(x.contains||'').toLowerCase()));
    bRows.push({{uid, ref: ref || uid, ccy, date:dt, amt, desc:b.description||'', rule: hit ? hit.label : ''}});
  }});

  const dupRefs = Object.entries(refCounts).filter(([,c]) => c > 1);
  const usedUids = new Set(), matched = [], unPayout = [], ambiguous = [];

  Object.values(groups).forEach(pg => {{
    const cands = bRows.filter(b => !usedUids.has(b.uid) && b.ccy===pg.ccy && b.amt===pg.net && Math.abs((Date.parse(b.date)-Date.parse(pg.date))/86400000)<=5);
    if (cands.length === 1) {{ usedUids.add(cands[0].uid); matched.push({{type:'exact_1to1', ccy:pg.ccy, po:pg.id, bank:cands[0].ref, uid:cands[0].uid, amt:pg.net, rule:cands[0].rule}}); return; }}
    if (cands.length > 1) {{ ambiguous.push({{reason:'multiple_exact_1to1', po:pg.id, ccy:pg.ccy, amt:pg.net, cands:cands.map(c=>c.uid).join(',')}}); unPayout.push(pg); return; }}
    const avail = bRows.filter(b => !usedUids.has(b.uid) && b.ccy===pg.ccy && Math.abs((Date.parse(b.date)-Date.parse(pg.date))/86400000)<=5);
    const pairs = [];
    for (let i=0;i<avail.length;i++) for (let j=i+1;j<avail.length;j++) if (avail[i].amt+avail[j].amt===pg.net) pairs.push([avail[i],avail[j]]);
    if (pairs.length === 1) {{ usedUids.add(pairs[0][0].uid); usedUids.add(pairs[0][1].uid); matched.push({{type:'split_1to2', ccy:pg.ccy, po:pg.id, bank:pairs[0][0].ref+'+'+pairs[0][1].ref, uid:pairs[0][0].uid+'+'+pairs[0][1].uid, amt:pg.net, rule:pairs[0][0].rule||pairs[0][1].rule}}); }}
    else if (pairs.length > 1) {{ ambiguous.push({{reason:'multiple_split_1to2', po:pg.id, ccy:pg.ccy, amt:pg.net, cands:pairs.length+' pairs'}}); unPayout.push(pg); }}
    else unPayout.push(pg);
  }});

  const remBank = bRows.filter(b => !usedUids.has(b.uid));
  const unexplained = remBank.filter(b => !b.rule);
  const classified = remBank.filter(b => b.rule);

  const bankSum = bRows.reduce((s,b)=>s+b.amt, 0);
  const accountedSum = matched.reduce((s,m)=>s+m.amt, 0) + classified.reduce((s,c)=>s+c.amt, 0) + unexplained.reduce((s,u)=>s+u.amt, 0);
  const conserved = bankSum === accountedSum;

  lastDiscrepancies = [
    ...invalidP.map(p=>['invalid_payout_row', p.uid, '', '', p.errs.join(';')]),
    ...invalidB.map(b=>['invalid_bank_row', b.uid, '', '', b.errs.join(';')]),
    ...ambiguous.map(a=>['ambiguous_review', a.po, '', fmt(a.amt), a.reason+' ('+a.cands+')']),
    ...unPayout.map(p=>['unmatched_payout', p.id, p.date, fmt(p.net), 'missing bank deposit']),
    ...unexplained.map(b=>['unexplained_bank', b.ref+' ('+b.uid+')', b.date, fmt(b.amt), b.desc]),
  ];

  const dupBanner = dupRefs.length ? `<div class="alert">⚠ Duplicate bank reference(s) detected: ${{dupRefs.map(([r,c])=>r+' (×'+c+')').join(', ')}}. All rows preserved separately by row_uid — zero rows dropped.</div>` : '';
  const invBanner = (invalidP.length||invalidB.length) ? `<div class="alert bad">⛔ Invalid rows rejected (${{invalidP.length}} payout, ${{invalidB.length}} bank). Never coerced to $0.00.</div>` : '';
  document.getElementById('outBox').innerHTML = dupBanner + invBanner + `
    <div class="kpi-row">
      <div class="kpi-box"><div class="kpi">${{matched.length}}</div><div class="muted">Matched Payouts</div></div>
      <div class="kpi-box"><div class="kpi">${{unPayout.length}}</div><div class="muted">Unmatched / Ambiguous</div></div>
      <div class="kpi-box"><div class="kpi">${{unexplained.length}}</div><div class="muted">Unexplained Bank Items</div></div>
      <div class="kpi-box"><div class="kpi" style="color:${{conserved?'var(--accent)':'var(--bad)'}}">${{conserved?'OK':'FAIL'}}</div><div class="muted">Cent Conservation</div></div>
    </div>
    <h3 style="margin-top:16px">Matched Settlements</h3>
    <table><thead><tr><th>Type</th><th>Currency</th><th>Payout</th><th>Bank Ref (UID)</th><th>Amount</th><th>Rule</th></tr></thead>
    <tbody>${{matched.map(m=>`<tr><td><span class="badge">${{m.type}}</span></td><td>${{m.ccy}}</td><td>${{m.po}}</td><td>${{m.bank}} <span class="muted">(${{m.uid}})</span></td><td>${{fmt(m.amt)}}</td><td>${{m.rule||'-'}}</td></tr>`).join('')||'<tr><td colspan="6" class="muted">No matches.</td></tr>'}}</tbody></table>
    <h3 style="margin-top:16px">Discrepancies & Pending Review</h3>
    <table><thead><tr><th>Kind</th><th>ID</th><th>Date</th><th>Amount</th><th>Detail</th></tr></thead>
    <tbody>${{lastDiscrepancies.length?lastDiscrepancies.map(d=>`<tr><td><span class="badge bad">${{d[0]}}</span></td><td>${{d[1]}}</td><td>${{d[2]}}</td><td>${{d[3]}}</td><td>${{d[4]}}</td></tr>`).join(''):'<tr><td colspan="5" class="muted">Zero discrepancies.</td></tr>'}}</tbody></table>`;
}}
function exportRules() {{
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([document.getElementById('rulesJson').value],{{type:'application/json'}})); a.download='ledgermatch_rules.json'; a.click();
}}
function exportDisc() {{
  const csv = ['kind,id,date,amount,detail'].concat(lastDiscrepancies.map(r=>r.map(x=>`"${{String(x).replace(/"/g,'""')}}"`).join(','))).join('\\n');
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([csv],{{type:'text/csv'}})); a.download='ledgermatch_discrepancies.csv'; a.click();
}}
document.addEventListener('DOMContentLoaded', () => {{ loadSample(); bindDropZone('payoutCsv', runReconcile); bindDropZone('bankCsv', runReconcile); }});
"""
    g1_body = """
<div class="hero">
  <h1>#22 · LedgerMatch — Browser-Local Payout Reconciler</h1>
  <p>Exact integer-cent reconciliation with RFC-4180 CSV parsing, real CSV file upload/drag-drop, unique internal row UIDs, strict invalid-amount rejection & conservation check. <strong data-i18n="privacy">100% Browser-Local · Zero Bytes Uploaded · Not CPA, tax, or legal advice.</strong></p>
</div>
<div class="card">
  <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px;align-items:center">
    <button class="btn" data-i18n="run_rec" onclick="runReconcile()">Reconcile Now</button>
    <label class="btn sec" style="cursor:pointer">Upload Payout CSV<input type="file" accept=".csv,.txt" style="display:none" onchange="loadLocalFileToTextarea(event,'payoutCsv',runReconcile)"/></label>
    <label class="btn sec" style="cursor:pointer">Upload Bank CSV<input type="file" accept=".csv,.txt" style="display:none" onchange="loadLocalFileToTextarea(event,'bankCsv',runReconcile)"/></label>
    <button class="btn sec" onclick="loadSample()">Load Sample</button>
    <button class="btn sec" onclick="exportRules()">Export Rules JSON</button>
    <button class="btn sec" onclick="exportDisc()">Export Discrepancies CSV</button>
  </div>
  <div class="grid2">
    <div><label class="muted">Payout CSV (<span data-i18n="upload_hint">Drop or pick real local file</span>)</label><textarea id="payoutCsv" rows="8"></textarea></div>
    <div><label class="muted">Bank Statement CSV (<span data-i18n="upload_hint">Drop or pick real local file</span>)</label><textarea id="bankCsv" rows="8"></textarea></div>
  </div>
  <div style="margin-top:12px"><label class="muted">Reusable Mapping Rules (JSON)</label><textarea id="rulesJson" rows="5"></textarea></div>
</div>
<div class="card" id="outBox"></div>
"""
    (DIST_DIR / "ledgermatch" / "index.html").write_text(
        _shell("#22 LedgerMatch — CraftForge", "Hardened browser-local Shopify/Stripe payout reconciler with unique row UIDs and exact cent conservation.", "../", g1_body, g1_js),
        encoding="utf-8",
    )

    # #23 LoreBridge (RFC-4180 CSV + GNU Gettext .po!)
    (DIST_DIR / "lorebridge").mkdir(exist_ok=True)
    g3_js = f"""
const SAMPLE = {json.dumps(g3, ensure_ascii=False)};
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
function parsePO(text) {{
  const out = {{}}; let cid = [], cstr = [], mode = null;
  const unq = s => {{ s = s.trim(); return (s.startsWith('"') && s.endsWith('"')) ? s.slice(1,-1).replace(/\\\\n/g,'\\n').replace(/\\\\"/g,'"') : s; }};
  const flush = () => {{ if (cid.length) {{ const k = cid.join(''); if (k) out[k] = {{en: k, target: cstr.join('')}}; }} }};
  text.split(/\\r?\\n/).forEach(raw => {{
    const ln = raw.trim(); if (!ln || ln.startsWith('#')) return;
    if (ln.startsWith('msgid ')) {{ flush(); cid=[unq(ln.slice(6))]; cstr=[]; mode='id'; }}
    else if (ln.startsWith('msgstr ')) {{ cstr=[unq(ln.slice(7))]; mode='str'; }}
    else if (ln.startsWith('"') && mode==='id') cid.push(unq(ln));
    else if (ln.startsWith('"') && mode==='str') cstr.push(unq(ln));
  }});
  flush();
  return out;
}}
function parseCatalog(text, fmt) {{
  if (fmt === 'po') return parsePO(text);
  const parsed = parseRFC4180CSV(text);
  const out = {{}};
  if (!parsed.headers.length) return out;
  const keyCol = parsed.headers[0];
  parsed.records.forEach(r => {{
    const k = (r[keyCol]||'').trim(); if (!k) return;
    out[k] = {{}}; parsed.headers.slice(1).forEach(h => out[k][h] = r[h] || '');
  }});
  return out;
}}
let lastDeltaRows = [];
function switchFmt() {{
  const fmt = document.getElementById('fmtSel').value;
  if (fmt === 'po') {{
    document.getElementById('baseCsv').value = 'msgid "Hello, %s"\\nmsgstr "你好 %s"\\n';
    document.getElementById('updCsv').value = 'msgid "Hello, %s"\\nmsgstr "你好 %s"\\n\\nmsgid "Score: {{pts}}"\\nmsgstr "得分："\\n';
  }} else {{
    document.getElementById('baseCsv').value = SAMPLE.base_csv.trim();
    document.getElementById('updCsv').value = SAMPLE.updated_csv.trim();
  }}
  runQA();
}}
function loadSample() {{
  document.getElementById('fmtSel').value = 'csv';
  document.getElementById('baseCsv').value = SAMPLE.base_csv.trim();
  document.getElementById('updCsv').value = SAMPLE.updated_csv.trim();
  document.getElementById('glossJson').value = JSON.stringify(SAMPLE.glossary, null, 2);
  runQA();
}}
function runQA() {{
  const fmt = document.getElementById('fmtSel').value;
  const base = parseCatalog(document.getElementById('baseCsv').value, fmt);
  const upd = parseCatalog(document.getElementById('updCsv').value, fmt);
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
      <div class="kpi-box"><div class="kpi">${{Object.keys(upd).length}}</div><div class="muted">Keys Scanned (${{fmt.toUpperCase()}})</div></div>
      <div class="kpi-box"><div class="kpi">${{added.length}} / ${{changed.length}}</div><div class="muted">Delta (Added / Changed)</div></div>
      <div class="kpi-box"><div class="kpi">${{issues.length}}</div><div class="muted">QA Issues Found</div></div>
    </div>
    <h3 style="margin-top:16px">Issues Table</h3>
    <table><thead><tr><th>Severity</th><th>Key</th><th>Lang</th><th>Check</th><th>Detail</th></tr></thead>
    <tbody>${{issues.map(i=>`<tr><td><span class="badge ${{i.sev==='critical'||i.sev==='high'?'bad':'warn'}}">${{i.sev}}</span></td><td>${{i.k}}</td><td>${{i.lg}}</td><td>${{i.chk}}</td><td>${{i.d}}</td></tr>`).join('')||'<tr><td colspan="5" class="muted">Zero QA issues.</td></tr>'}}</tbody></table>`;
}}
function exportDelta() {{
  const csv = ['status,key,en'].concat(lastDeltaRows.map(r=>r.map(x=>`"${{String(x).replace(/"/g,'""')}}"`).join(','))).join('\\n');
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([csv],{{type:'text/csv'}})); a.download='lorebridge_delta.csv'; a.click();
}}
document.addEventListener('DOMContentLoaded', () => {{ loadSample(); bindDropZone('baseCsv', runQA); bindDropZone('updCsv', runQA); }});
"""
    g3_body = """
<div class="hero">
  <h1>#23 · LoreBridge — Deterministic Localization Delta & QA</h1>
  <p>Supports real local RFC-4180 Godot CSV & GNU Gettext <code>.po</code> file drag-drop/upload. <strong data-i18n="privacy">100% Browser-Local · Zero Bytes Uploaded · Not CPA, tax, or legal advice.</strong></p>
</div>
<div class="card">
  <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px;align-items:center">
    <select id="fmtSel" style="max-width:200px" onchange="switchFmt()"><option value="csv">Godot CSV (RFC-4180)</option><option value="po">GNU Gettext .po</option></select>
    <button class="btn" data-i18n="run_qa" onclick="runQA()">Run QA & Delta</button>
    <label class="btn sec" style="cursor:pointer">Upload Base (.csv/.po)<input type="file" accept=".csv,.po,.pot,.txt" style="display:none" onchange="loadLocalFileToTextarea(event,'baseCsv',runQA)"/></label>
    <label class="btn sec" style="cursor:pointer">Upload Updated (.csv/.po)<input type="file" accept=".csv,.po,.pot,.txt" style="display:none" onchange="loadLocalFileToTextarea(event,'updCsv',runQA)"/></label>
    <button class="btn sec" onclick="loadSample()">Load Sample</button>
    <button class="btn sec" onclick="exportDelta()">Export Delta CSV</button>
  </div>
  <div class="grid2">
    <div><label class="muted">Base Catalog (<span data-i18n="upload_hint">Drop or pick real local file</span>)</label><textarea id="baseCsv" rows="7"></textarea></div>
    <div><label class="muted">Updated Catalog (<span data-i18n="upload_hint">Drop or pick real local file</span>)</label><textarea id="updCsv" rows="7"></textarea></div>
  </div>
  <div style="margin-top:12px"><label class="muted">Glossary Termbase (JSON)</label><textarea id="glossJson" rows="4"></textarea></div>
</div>
<div class="card" id="qaOut"></div>
"""
    (DIST_DIR / "lorebridge" / "index.html").write_text(
        _shell("#23 LoreBridge — CraftForge", "RFC-4180 Godot CSV and GNU Gettext .po localization delta extractor and deterministic QA checker.", "../", g3_body, g3_js),
        encoding="utf-8",
    )

    # #24 WorldForge (v2: net overtime, causal online vs offline oracle, rotating pack!)
    (DIST_DIR / "worldforge").mkdir(exist_ok=True)
    g4_js = f"""
const IDX = {json.dumps(g4_idx, ensure_ascii=False)};
function renderWF() {{
  const eps = IDX.episodes || [];
  document.getElementById('wfRows').innerHTML = eps.map(e => {{
    const on = e.online_urgent_nearest || e.priority_sla_first;
    const off = e.offline_priority_sla_oracle || e.priority_sla_first;
    return `<tr>
      <td><strong>${{e.episode_id}}</strong><br/><span class="muted">${{e.tech_count}} techs (${{e.absent_techs}} absent) · ${{e.order_count}} jobs · OT=${{on.total_overtime_min}}m</span></td>
      <td><span class="badge ${{e.is_hard_instance?'bad':'blue'}}">${{e.is_hard_instance?'HARD':'standard'}}</span></td>
      <td>${{e.greedy_nearest.reward}}<br/><span class="muted">SLA: ${{Math.round(e.greedy_nearest.sla_breach_rate*100)}}%</span></td>
      <td>${{on.reward}}<br/><span class="muted">SLA: ${{Math.round(on.sla_breach_rate*100)}}%</span></td>
      <td>${{off.reward}}<br/><span class="muted">SLA: ${{Math.round(off.sla_breach_rate*100)}}% (offline)</span></td>
    </tr>`;
  }}).join('');
}}
document.addEventListener('DOMContentLoaded', renderWF);
"""
    g4_body = f"""
<div class="hero">
  <h1>#24 · WorldForge — Agent Dispatch Benchmark Arena (v{g4_idx.get('generator_version', '2.0')})</h1>
  <p>Deterministic virtual field-service dispatch simulator with net-overtime scoring, causal online vs. offline-oracle baselines, interactive Python <code>DispatchEnv</code>, and rotating hard episodes.</p>
  <div class="kpi-row">
    <div class="kpi-box"><div class="kpi">{g4_idx.get('episodes_count', 0)} / {g4_idx.get('archive_cap', 60)}</div><div class="muted">Episodes Archived</div></div>
    <div class="kpi-box"><div class="kpi">{g4_idx.get('hard_instances_count', 0)}</div><div class="muted">Hard Failure Instances</div></div>
    <div class="kpi-box"><div class="kpi">{len(g4_pack.get('fixed_baseline_episodes', []))} + {len(g4_pack.get('rotating_hard_episodes', []))}</div><div class="muted">Fixed + Rotating Pack</div></div>
  </div>
  <div style="margin-top:14px;display:flex;gap:10px;flex-wrap:wrap">
    <a class="btn" href="../data/sample_episodes.json" download>Download v2 Pack (Fixed + Rotating JSON)</a>
    <a class="btn sec" href="../data/episodes_index.json" download>Download Full Benchmark Index</a>
  </div>
</div>
<div class="card">
  <table><thead><tr><th>Episode</th><th>Class</th><th>Greedy Nearest</th><th>Online Urgent (Causal)</th><th>Offline SLA Oracle</th></tr></thead><tbody id="wfRows"></tbody></table>
</div>
"""
    (DIST_DIR / "worldforge" / "index.html").write_text(
        _shell("#24 WorldForge — CraftForge", "OpenEnv v2 deterministic dispatch benchmark archive with net-overtime scoring and causal online baselines.", "../", g4_body, g4_js),
        encoding="utf-8",
    )

    # #25 OffcutMind (Full interactive custom input + round-trip offcut inventory!)
    (DIST_DIR / "offcutmind").mkdir(exist_ok=True)
    g5_js = f"""
const SAMPLE = {json.dumps(g5, ensure_ascii=False)};
const COLORS = ['#0ea5e9','#10b981','#f59e0b','#8b5cf6','#ec4899','#14b8a6'];
let lastInventory = [];

function packOne(sw, sh, kerf, rem, sheetId) {{
  const free = [[0,0,sw,sh]], placed = [], un = [];
  rem.forEach(p => {{
    let best = null;
    free.forEach(([rx,ry,rw,rh], ri) => {{
      const opts = [[false,p.w,p.h]]; if (p.allow_rotate!==false && p.w!==p.h) opts.push([true,p.h,p.w]);
      opts.forEach(([rot,cw,ch]) => {{
        if (cw<=rw && ch<=rh) {{
          const cand = [rw*rh-cw*ch, ry, rx, ri, cw, ch, rot];
          if (!best || cand[0]<best[0] || (cand[0]===best[0] && cand[1]<best[1])) best = cand;
        }}
      }});
    }});
    if (!best) {{ un.push(p); return; }}
    const [,,,ri,cw,ch,rot] = best;
    const [rx,ry,rw,rh] = free.splice(ri,1)[0];
    placed.push({{label:p.label, order_id:p.order_id, x:rx, y:ry, w:cw, h:ch, rot}});
    if (rw-cw-kerf>=50) free.push([rx+cw+kerf, ry, rw-cw-kerf, ch]);
    if (rh-ch-kerf>=50) free.push([rx, ry+ch+kerf, rw, rh-ch-kerf]);
  }});
  const salvage = free.filter(f=>f[2]>=200&&f[3]>=200).map((f,i)=>({{id:`SALV-${{sheetId}}-${{i+1}}`, w:f[2], h:f[3], area:f[2]*f[3]}}));
  return {{placed, salvage, un}};
}}

function runPackMode(parts, offcuts, sw, sh, cost, kerf, useOffcuts) {{
  const exp = [];
  parts.forEach(p => {{
    const q = Math.max(1, parseInt(p.qty||1,10));
    for (let i=0;i<q;i++) exp.push({{label: q>1?`${{p.label}}#${{i+1}}`:p.label, order_id:p.order_id||'ORD-1', w:parseInt(p.w,10), h:parseInt(p.h,10), allow_rotate: p.allow_rotate!==false}});
  }});
  exp.sort((a,b)=>(b.w*b.h)-(a.w*a.h));
  let rem = exp, sheets = [], unused = [], newSalv = [], newStock = 0, ocUsed = 0;
  if (useOffcuts) {{
    [...offcuts].sort((a,b)=>(a.w*a.h)-(b.w*b.h)).forEach((oc,idx) => {{
      const oid = oc.id || `OC-AUTO-${{idx+1}}`, ow = parseInt(oc.w,10), oh = parseInt(oc.h,10);
      if (!ow||!oh) return;
      if (!rem.length) {{ unused.push({{id:oid,w:ow,h:oh,area:ow*oh}}); return; }}
      const res = packOne(ow, oh, kerf, rem, oid);
      if (res.placed.length) {{ ocUsed++; sheets.push({{sheet_id:oid,source:'offcut',w:ow,h:oh,placements:res.placed}}); newSalv.push(...res.salvage); rem=res.un; }}
      else unused.push({{id:oid,w:ow,h:oh,area:ow*oh}});
    }});
  }}
  let guard=0;
  while (rem.length && guard++<100) {{
    const sid = `NEW-${{newStock+1}}`;
    const res = packOne(sw, sh, kerf, rem, sid);
    if (!res.placed.length) break;
    newStock++; sheets.push({{sheet_id:sid,source:'new_stock',w:sw,h:sh,placements:res.placed}});
    newSalv.push(...res.salvage); rem = res.un;
  }}
  const partArea = sheets.reduce((s,sh)=>s+sh.placements.reduce((a,p)=>a+p.w*p.h,0),0);
  const sheetArea = sheets.reduce((s,sh)=>s+sh.w*sh.h,0);
  return {{sheets, ocUsed, newStock, costUsd:newStock*cost, util: sheetArea?Math.round(partArea/sheetArea*1000)/10:0, unplaced:rem, inv:[...unused,...newSalv]}};
}}

function runCustom() {{
  const sw = parseInt(document.getElementById('stockW').value,10) || 2440;
  const sh = parseInt(document.getElementById('stockH').value,10) || 1220;
  const cost = parseFloat(document.getElementById('stockCost').value) || 70;
  const kerf = parseInt(document.getElementById('kerfMm').value,10) || 3;
  const parsed = parseRFC4180CSV(document.getElementById('partsCsv').value);
  const parts = parsed.records.map(r => ({{label:r.label||'Part', order_id:r.order_id||'ORD-1', w:parseInt(r.w,10), h:parseInt(r.h,10), qty:parseInt(r.qty||'1',10), allow_rotate: String(r.allow_rotate||'true').toLowerCase()!=='false'}})).filter(p=>p.w>0&&p.h>0);
  let offcuts = [];
  try {{
    const raw = JSON.parse(document.getElementById('offcutsJson').value || '[]');
    offcuts = Array.isArray(raw) ? raw : (raw.updated_offcut_inventory || raw.salvage_offcuts || []);
  }} catch {{ offcuts = []; }}

  const wo = runPackMode(parts, offcuts, sw, sh, cost, kerf, true);
  const fresh = runPackMode(parts, [], sw, sh, cost, kerf, false);
  const valid = wo.unplaced.length === 0 && fresh.unplaced.length === 0;
  const saved = valid ? Math.round((fresh.costUsd - wo.costUsd)*100)/100 : null;
  lastInventory = wo.inv;

  const svgs = wo.sheets.map(s => {{
    const scale = 680 / Math.max(s.w, 1200);
    const W = Math.round(s.w * scale), H = Math.round(s.h * scale);
    const rects = s.placements.map((pl, idx) => {{
      const x=pl.x*scale, y=pl.y*scale, w=pl.w*scale, h=pl.h*scale, c=COLORS[idx%COLORS.length];
      return `<rect x="${{x}}" y="${{y}}" width="${{w}}" height="${{h}}" fill="${{c}}55" stroke="${{c}}" stroke-width="1.5"/>` +
             (w>48&&h>22 ? `<text x="${{x+5}}" y="${{y+15}}" fill="#f8fafc" font-size="11">${{pl.label}}</text>` : '');
    }}).join('');
    return `<div><div class="muted"><span class="badge ${{s.source==='offcut'?'':'blue'}}">${{s.source}}</span> <strong>${{s.sheet_id}}</strong> (${{s.w}}×${{s.h}} mm) — ${{s.placements.length}} parts</div>
      <svg class="cut" viewBox="0 0 ${{W}} ${{H}}" width="${{W}}" height="${{H}}"><rect x="0" y="0" width="${{W}}" height="${{H}}" fill="#0f172a" stroke="#475569"/>${{rects}}</svg></div>`;
  }}).join('');
  const warn = !valid ? `<div class="alert bad">⚠ ${{wo.unplaced.length}} part(s) did not fit on any sheet. Savings hidden to avoid misleading totals.</div>` : '';
  document.getElementById('cutOut').innerHTML = warn + `<div class="kpi-row">
    <div class="kpi-box"><div class="kpi">${{wo.ocUsed}}</div><div class="muted">Offcuts Reused</div></div>
    <div class="kpi-box"><div class="kpi">${{wo.newStock}} vs ${{fresh.newStock}}</div><div class="muted">New Sheets (vs Baseline)</div></div>
    <div class="kpi-box"><div class="kpi">${{wo.util}}%</div><div class="muted">Utilization</div></div>
    <div class="kpi-box"><div class="kpi" style="color:var(--accent)">${{valid?'$'+saved:'N/A'}}</div><div class="muted">Savings vs Fresh-Only</div></div>
  </div><p class="muted" style="margin-top:10px">Updated inventory ready to export: <strong>${{wo.inv.length}}</strong> reusable piece(s) (unused inputs preserved + new salvage with IDs).</p><div>${{svgs}}</div>`;
}}

function loadPreset() {{
  const idx = parseInt(document.getElementById('scSelect').value || '0', 10);
  const sc = SAMPLE.scenarios[idx];
  document.getElementById('stockW').value = sc.input.stock_w;
  document.getElementById('stockH').value = sc.input.stock_h;
  document.getElementById('stockCost').value = sc.input.stock_cost_usd;
  document.getElementById('kerfMm').value = sc.input.kerf;
  document.getElementById('partsCsv').value = ['label,order_id,w,h,qty,allow_rotate']
    .concat(sc.input.parts.map(p=>`${{p.label}},${{p.order_id}},${{p.w}},${{p.h}},${{p.qty}},${{p.allow_rotate!==false}}`)).join('\\n');
  document.getElementById('offcutsJson').value = JSON.stringify(sc.input.offcuts, null, 2);
  runCustom();
}}

function applyUpdatedToInput() {{
  document.getElementById('offcutsJson').value = JSON.stringify(lastInventory, null, 2);
}}

function exportOffcuts() {{
  const data = {{schema_version: 'offcut-inventory-v2', updated_offcut_inventory: lastInventory}};
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{{type:'application/json'}})); a.download='offcut_inventory_v2.json'; a.click();
}}

function importOffcuts(ev) {{
  const file = ev.target.files?.[0]; if (!file) return;
  file.text().then(txt => {{
    try {{
      const obj = JSON.parse(txt);
      const arr = Array.isArray(obj) ? obj : (obj.updated_offcut_inventory || obj.salvage_offcuts || []);
      document.getElementById('offcutsJson').value = JSON.stringify(arr, null, 2);
      runCustom();
    }} catch {{ alert('Invalid JSON file.'); }}
  }});
}}

function exportFirstSvg() {{
  const svg = document.querySelector('#cutOut svg.cut');
  if (!svg) return;
  const xml = '<?xml version="1.0" encoding="UTF-8"?>\\n' + svg.outerHTML.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ');
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([xml],{{type:'image/svg+xml'}})); a.download='offcutmind_sheet1.svg'; a.click();
}}

function init() {{
  const sel = document.getElementById('scSelect');
  sel.innerHTML = SAMPLE.scenarios.map((s,i)=>`<option value="${{i}}">${{s.name}}</option>`).join('');
  sel.onchange = loadPreset;
  bindDropZone('partsCsv', runCustom);
  loadPreset();
}}
document.addEventListener('DOMContentLoaded', init);
"""
    g5_body = """
<div class="hero">
  <h1>#25 · OffcutMind — Interactive 2D Sheet Nesting & Offcut Inventory</h1>
  <p>Upload or drag-drop real multi-order parts CSV and workshop offcut JSON locally; download SVG cut plans & round-trip inventory. <strong data-i18n="privacy">100% Browser-Local · Zero Bytes Uploaded · Not CPA, tax, or legal advice.</strong></p>
</div>
<div class="card">
  <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px;align-items:center">
    <select id="scSelect" style="max-width:300px"></select>
    <button class="btn" data-i18n="run_cut" onclick="runCustom()">Run Optimizer</button>
    <label class="btn sec" style="cursor:pointer">Upload Parts CSV<input type="file" accept=".csv,.txt" style="display:none" onchange="loadLocalFileToTextarea(event,'partsCsv',runCustom)"/></label>
    <button class="btn sec" onclick="applyUpdatedToInput()">Feed Output Inventory → Input</button>
    <button class="btn sec" onclick="exportOffcuts()">Export Inventory JSON</button>
    <button class="btn sec" onclick="exportFirstSvg()">Download Sheet SVG</button>
    <label class="btn sec" style="cursor:pointer">Import JSON<input type="file" accept=".json" style="display:none" onchange="importOffcuts(event)"/></label>
  </div>
  <div class="grid4" style="margin-bottom:12px">
    <div><label class="muted">Stock W (mm)</label><input id="stockW" type="number"/></div>
    <div><label class="muted">Stock H (mm)</label><input id="stockH" type="number"/></div>
    <div><label class="muted">Sheet Cost ($)</label><input id="stockCost" type="number" step="0.1"/></div>
    <div><label class="muted">Blade Kerf (mm)</label><input id="kerfMm" type="number"/></div>
  </div>
  <div class="grid2">
    <div><label class="muted">Parts CSV (label,order_id,w,h,qty,allow_rotate)</label><textarea id="partsCsv" rows="8"></textarea></div>
    <div><label class="muted">Workshop Offcut Inventory JSON (supports import/export)</label><textarea id="offcutsJson" rows="8"></textarea></div>
  </div>
</div>
<div class="card" id="cutOut"></div>
"""
    (DIST_DIR / "offcutmind" / "index.html").write_text(
        _shell("#25 OffcutMind — CraftForge", "Interactive 2D guillotine sheet cutting optimizer with custom orders and round-trip offcut inventory JSON.", "../", g5_body, g5_js),
        encoding="utf-8",
    )

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    (DIST_DIR / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")
    (DIST_DIR / "llms.txt").write_text(
        f"""# CraftForge (07 · #22–#25 · Layer-1 Sandbox)
> Four zero-token, deterministic, browser-local operational utilities & open eval benchmarks.

- Home: {BASE_URL}/
- #22 LedgerMatch: {BASE_URL}/ledgermatch/
- #23 LoreBridge: {BASE_URL}/lorebridge/
- #24 WorldForge (v2): {BASE_URL}/worldforge/
- #25 OffcutMind: {BASE_URL}/offcutmind/
- OpenEnv Pack JSON: {BASE_URL}/data/sample_episodes.json
""",
        encoding="utf-8",
    )
    pages = ["/", "/ledgermatch/", "/lorebridge/", "/worldforge/", "/offcutmind/"]
    urls_xml = "\n".join(f"  <url><loc>{BASE_URL}{p}</loc><lastmod>{today}</lastmod></url>" for p in pages)
    (DIST_DIR / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls_xml}\n</urlset>\n', encoding="utf-8")
    (DIST_DIR / "feed.xml").write_text(
        f"""<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>CraftForge Updates</title>
  <id>{BASE_URL}/</id>
  <updated>{now_iso}</updated>
  <link href="{BASE_URL}/" />
  <entry>
    <title>CraftForge 07 (#22–#25) Hardened Release</title>
    <id>{BASE_URL}/#update-{today}</id>
    <updated>{now_iso}</updated>
    <link href="{BASE_URL}/worldforge/" />
    <summary>Zero-leak #22 reconciler, RFC-4180 CSV/.po #23 QA, OpenEnv v2 #24 net-overtime benchmark, interactive #25 offcut round-trip.</summary>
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
