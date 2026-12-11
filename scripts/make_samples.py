"""Regenerate all live samples: SOL/JUP/BONK memos + new-pool scout + obscure token."""
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from coingecko_longtail.agent import DueDiligenceAgent
from coingecko_longtail.report import render_json, render_markdown

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "samples"
OUT.mkdir(exist_ok=True)
agent = DueDiligenceAgent()

for q in ["solana", "jupiter-exchange-solana", "bonk"]:
    r = agent.analyze(q, days=30)
    slug = (r["resolved"].get("symbol") or q).lower()
    (OUT / f"{slug}.md").write_text(render_markdown(r))
    (OUT / f"{slug}.json").write_text(render_json(r))
    a = r["assessment"]
    print(f"{slug}: score={a['risk_score']} verdict={a['verdict']} flags={a['flags']} "
          f"errors={r['errors']}", flush=True)

scan = agent.scan_new_pools(limit=3)
(OUT / "scan_raw.json").write_text(json.dumps(scan, indent=2, default=str))
lines = ["# New-pool scout — live run", ""]
for e in scan:
    rep = e.get("report") or {}
    a = rep.get("assessment") or {}
    lines.append(f"## {e.get('pool')}")
    lines.append(f"- Reserve: ${float(e.get('reserve_usd') or 0):,.0f} · Created: {e.get('created_at')} · Mint: `{e.get('base_mint')}`")
    lines.append(f"- Verdict: **{a.get('verdict')}** (score {a.get('risk_score')}/100) · Flags: {a.get('flags')}")
    lines.append("")
    if rep:
        slug = (e.get("pool") or "newpool").split("/")[0].strip().lower().replace(" ", "_")
        (OUT / f"newpool_{slug}.md").write_text(render_markdown(rep))
        (OUT / f"newpool_{slug}.json").write_text(render_json(rep))
    print(f"scan {e.get('pool')}: {a.get('verdict')} {a.get('risk_score')} {a.get('flags')}", flush=True)
(OUT / "scan_summary.md").write_text("\n".join(lines))
print("SAMPLES DONE", flush=True)
