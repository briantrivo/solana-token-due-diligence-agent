"""Generate README screenshots/charts from real sample data (run after samples/)."""
import json
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

import sys
sys.path.insert(0, str(ROOT))
from coingecko_longtail.client import CoinGeckoClient

cg = CoinGeckoClient()

# 1) BONK price + volume 30d
chart = cg.market_chart("bonk", days=30)
px = chart["prices"]; vol = chart["total_volumes"]
xs = [datetime.fromtimestamp(p[0] / 1000, tz=timezone.utc) for p in px]
ys = [p[1] for p in px]
vs = [v[1] / 1e6 for v in vol]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 5.2), sharex=True,
                             gridspec_kw={"height_ratios": [3, 1]})
a1.plot(xs, ys, color="#2563eb", lw=1.6)
a1.set_title("BONK — price (USD), 30 days · Data by CoinGecko")
a1.set_ylabel("USD"); a1.grid(alpha=0.25)
a2.bar(xs, vs, width=0.6, color="#94a3b8")
a2.set_ylabel("Vol $M"); a2.grid(alpha=0.25)
fig.tight_layout(); fig.savefig(ASSETS / "bonk_price_volume.png", dpi=140); plt.close(fig)

# 2) Risk breakdown across samples
samples = {}
for name in ["sol", "jup", "bonk"]:
    p = ROOT / "samples" / f"{name}.json"
    if p.exists():
        samples[name.upper()] = json.loads(p.read_text())
scan_path = ROOT / "samples" / "scan_raw.json"
scan_rows = []
if scan_path.exists():
    try:
        for e in json.loads(scan_path.read_text()):
            rep = e.get("report") or {}
            if rep.get("assessment"):
                label = (e.get("pool") or "new pool").split("/")[0].strip()
                samples[label] = rep
                scan_rows.append((e, rep))
    except Exception:
        pass

comps = ["liquidity", "holder_concentration", "authority", "volatility_anomaly", "maturity"]
labels = ["Liquidity /30", "Holders /20", "Authority /20", "Volatility /20", "Maturity /10"]
fig, ax = plt.subplots(figsize=(10, 4.6))
x = range(len(samples))
bottom = [0] * len(samples)
colors = ["#2563eb", "#7c3aed", "#dc2626", "#f59e0b", "#64748b"]
for comp, lab, col in zip(comps, labels, colors):
    vals = [s["assessment"]["components"][comp]["points"] for s in samples.values()]
    ax.bar(x, vals, bottom=bottom, label=lab, color=col)
    bottom = [b + v for b, v in zip(bottom, vals)]
for i, s in enumerate(samples.values()):
    ax.text(i, bottom[i] + 1.5, f"{s['assessment']['risk_score']:.0f}", ha="center", fontsize=10)
ax.set_xticks(list(x)); ax.set_xticklabels(list(samples.keys()))
ax.set_ylabel("Risk score (0–100)"); ax.set_ylim(0, 100)
ax.set_title("Risk score breakdown — every point traces to cited CoinGecko / Solana data")
ax.legend(ncol=3, fontsize=8); ax.grid(axis="y", alpha=0.25)
fig.tight_layout(); fig.savefig(ASSETS / "risk_breakdown.png", dpi=140); plt.close(fig)

# 3/4) Terminal-style screenshots rendered from real outputs
def text_image(lines, path, title):
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 17)
        font_b = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 19)
    except Exception:
        font = ImageFont.load_default(); font_b = font
    W, lh, pad = 1180, 24, 22
    H = pad * 2 + lh * (len(lines) + 2)
    img = Image.new("RGB", (W, H), (13, 17, 23))
    d = ImageDraw.Draw(img)
    d.text((pad, pad), title, font=font_b, fill=(88, 166, 255))
    y = pad + lh + 8
    for ln in lines:
        color = (230, 237, 243)
        if ln.startswith("$"):
            color = (126, 231, 135)
        elif "RISK" in ln or "Severe" in ln or "HIGH" in ln:
            color = (255, 123, 114)
        elif ln.startswith("- ") or ln.startswith("  "):
            color = (139, 148, 158)
        d.text((pad, y), ln[:104], font=font, fill=color)
        y += lh
    img.save(path)

bonk = samples.get("BONK", {})
a = bonk.get("assessment", {})
lines = [
    "$ python -m coingecko_longtail.cli analyze bonk --out samples",
    "",
    f"# Token Due-Diligence Memo — Bonk (BONK)",
    f"Verdict: {a.get('verdict','')} — risk score {a.get('risk_score','')}/100",
    "",
    "## Risk score breakdown",
]
for k, c in (a.get("components") or {}).items():
    lines.append(f"- {k.replace('_',' ').title()}: {c['points']}/{c['max']} pts")
    for n in c["notes"][:2]:
        lines.append(f"  - {n}")
lines += ["", "## Evidence (every number, with its source)"]
for e in (a.get("evidence") or [])[:6]:
    lines.append(f"- {e['metric']}: {e['value']} — {e['source']}")
text_image(lines, ASSETS / "mcp_tools.png", "Solana Token Due-Diligence Agent — live memo (real output)")

slines = ["$ python -m coingecko_longtail.cli scan --limit 3", ""]
for e, rep in scan_rows:
    aa = rep["assessment"]
    slines.append(f"{e.get('pool')}  reserve=${float(e.get('reserve_usd') or 0):,.0f}")
    slines.append(f"  verdict: {aa['verdict']}  score: {aa['risk_score']}/100  flags: {aa['flags']}")
if not scan_rows:
    slines.append("(scout output regenerates on each run — see samples/scan_raw.json)")
text_image(slines, ASSETS / "scout_output.png", "New-pool scout — unattended screening of fresh Solana pools")

print("assets:", sorted(p.name for p in ASSETS.glob("*.png")))
