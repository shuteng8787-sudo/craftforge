# CraftForge

[![Live Portal](https://img.shields.io/badge/Live_Portal-GitHub_Pages-0f766e)](https://shuteng8787-sudo.github.io/craftforge/)
[![Release](https://img.shields.io/github/v/release/shuteng8787-sudo/craftforge)](https://github.com/shuteng8787-sudo/craftforge/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Four **zero-token, deterministic, browser-local & open-eval engineering utilities** built for compounding operational memory.

- **Live Portal:** <https://shuteng8787-sudo.github.io/craftforge/>

> **Sandbox Notice:** CraftForge is an independent experimental open-source sandbox. Financial reconciliation, localization QA, dispatch simulation, and sheet nesting execute deterministically with zero LLM tokens burned nightly and zero customer data uploaded to external servers.

## What It Answers

- **How can small cross-border sellers reconcile Shopify/Stripe payouts against bank statements locally without uploading CSVs?** → Exact integer-cent matching in the browser ([`/ledgermatch/`](https://shuteng8787-sudo.github.io/craftforge/ledgermatch/)).
- **How do indie game teams catch broken placeholders, unbalanced BBCode tags, and string overflows in Godot CSV & `.po` translations?** → Incremental localization QA ([`/lorebridge/`](https://shuteng8787-sudo.github.io/craftforge/lorebridge/)).
- **Can an AI agent benchmark field-service dispatch under emergencies, cancellations, and technician absences deterministically?** → OpenEnv-compatible RL/Eval episodes ([`/worldforge/`](https://shuteng8787-sudo.github.io/craftforge/worldforge/)).
- **How much sheet material and cost can workshops save by packing cuts into reusable historical offcuts first?** → Live 2D guillotine SVG nesting ([`/offcutmind/`](https://shuteng8787-sudo.github.io/craftforge/offcutmind/)).

## 30-Second Local Check (Zero External Dependencies)

```bash
git clone --depth 1 https://github.com/shuteng8787-sudo/craftforge.git && cd craftforge
python -m unittest discover -s g4-worldforge/tests -v
```

## Four Active Modules (#22–#25)

- **#22 · LedgerMatch** (`/ledgermatch/`): Browser-local cross-border e-commerce payout vs. bank statement reconciler (Shopify/Stripe CSVs, exact integer-cent math, fee/refund/chargeback/split-settlement matching, reusable JSON mapping rules, non-CPA disclaimer).
- **#23 · LoreBridge** (`/lorebridge/`): Indie game incremental localization delta extractor & QA engine supporting Godot CSV & GNU Gettext `.po` formats — placeholder crash guard, BBCode tag balance, glossary consistency, and UI text overflow checks.
- **#24 · WorldForge** (`/worldforge/`): Deterministic AI Agent field-service dispatch RL/Eval sandbox (OpenEnv-compatible JSON episodes, emergency inserts, cancellations, tech absences, skill matrix, SLA scoring, greedy & priority baselines, rolling 60-episode cap).
- **#25 · OffcutMind** (`/offcutmind/`): Small-shop 2D guillotine sheet cutting & cross-order historical offcut optimizer prioritizing reusable workshop remnants, live SVG cut diagrams, dollar savings report, and persistent offcut inventory JSON export/import.

> *Deferred to Observation Pool*: `AutoManual` (heavy multimodal screenshot/token spend pre-revenue) and `DailySpark` (overlaps daily quiz attention with other tools).

## License

MIT License. LedgerMatch is an operational reconciliation helper only — not CPA, tax, or accounting advice.
