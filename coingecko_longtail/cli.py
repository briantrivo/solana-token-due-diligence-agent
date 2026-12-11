"""CLI: python -m coingecko_longtail.cli <token> [--days 30] [--out DIR] [--json]
        python -m coingecko_longtail.cli compare JUP BONK <mint>
        python -m coingecko_longtail.cli scan [--limit 3]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .agent import DueDiligenceAgent
from .report import render_json, render_markdown


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="solana-dd", description="Solana token due-diligence agent (CoinGecko + Solana RPC)")
    p.add_argument("command", nargs="?", default="analyze", choices=["analyze", "compare", "scan"])
    p.add_argument("tokens", nargs="*", help="coin id, symbol, or Solana mint address")
    p.add_argument("--days", type=int, default=30)
    p.add_argument("--limit", type=int, default=3)
    p.add_argument("--out", default=None, help="directory to write .md/.json reports")
    p.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
    args = p.parse_args(argv)

    agent = DueDiligenceAgent()
    outdir = Path(args.out) if args.out else None
    if outdir:
        outdir.mkdir(parents=True, exist_ok=True)

    def emit(report, slug):
        md, js = render_markdown(report), render_json(report)
        if outdir:
            (outdir / f"{slug}.md").write_text(md)
            (outdir / f"{slug}.json").write_text(js)
        print(js if args.json else md)

    if args.command == "scan":
        results = agent.scan_new_pools(limit=args.limit)
        print(json.dumps(results, indent=2, default=str))
        return 0
    if not args.tokens:
        p.error("give at least one token (coin id, symbol, or mint address)")
    if args.command == "compare":
        for q in args.tokens:
            r = agent.analyze(q, days=args.days)
            a = r["assessment"]
            print(f"{q}: {r['resolved'].get('name')} — risk {a['risk_score']}/100 — {a['verdict']} — flags: {a['flags']}")
            if outdir:
                slug = (r["resolved"].get("symbol") or q).lower()
                (outdir / f"{slug}.md").write_text(render_markdown(r))
                (outdir / f"{slug}.json").write_text(render_json(r))
        return 0
    for q in args.tokens:
        r = agent.analyze(q, days=args.days)
        slug = (r["resolved"].get("symbol") or "token").lower()
        emit(r, slug)
    return 0


if __name__ == "__main__":
    sys.exit(main())
