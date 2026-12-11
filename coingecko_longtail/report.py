"""Report rendering: Markdown memo + JSON. Every figure carries its source."""
from __future__ import annotations

import json


def _usd(x):
    if x is None:
        return "n/a"
    x = float(x)
    if abs(x) >= 1e9:
        return f"${x/1e9:,.2f}B"
    if abs(x) >= 1e6:
        return f"${x/1e6:,.2f}M"
    if abs(x) >= 1e3:
        return f"${x:,.0f}"
    if abs(x) < 0.01:
        return "$" + f"{x:.10f}".rstrip("0")
    return f"${x:,.4f}" if abs(x) < 1 else f"${x:,.2f}"


def _pct(x):
    return "n/a" if x is None else f"{float(x):+,.1f}%"


def render_markdown(r: dict) -> str:
    res = r["resolved"]
    m, oc, ch, st, a = r["market"], r["onchain"], r["chain"], r["stats"], r["assessment"]
    name = res.get("name") or "Unlisted token"
    sym = res.get("symbol") or "?"
    lines = [
        f"# Token Due-Diligence Memo — {name} ({sym})",
        "",
        f"**Verdict: {a['verdict']} — risk score {a['risk_score']}/100**  ",
        f"Generated {r['generated_at_utc']} · Query: `{r['query']}` (resolved via {res.get('via')})",
        "",
        "## Identity",
        f"- CoinGecko id: `{res.get('coin_id') or 'not listed'}`",
        f"- Solana mint: `{res.get('mint') or 'unknown'}`",
        f"- Categories: {', '.join(m.get('categories') or []) or 'n/a'}",
        "",
        "## Market snapshot (CoinGecko)",
        f"- Price: {_usd(m.get('price_usd'))} · 24h {_pct(m.get('price_change_24h_pct'))} · "
        f"7d {_pct(m.get('price_change_7d_pct'))} · 30d {_pct(m.get('price_change_30d_pct'))}",
        f"- Market cap: {_usd(m.get('market_cap_usd'))} (rank {m.get('market_cap_rank') or 'unranked'})",
        f"- 24h volume: {_usd(m.get('total_volume_usd'))}",
        f"- Drawdown from ATH: {_pct(m.get('ath_change_pct'))}",
        "",
        "## Liquidity (CoinGecko onchain pools)",
        f"- Pools found (first page): {oc.get('pools_found', 'n/a')} · Total DEX reserve: {_usd(oc.get('total_reserve_usd'))} · DEX 24h volume: {_usd(oc.get('dex_volume_24h_usd'))} (source: {oc.get('source', 'n/a')})",
    ]
    for p in oc.get("top_pools") or []:
        lines.append(f"  - {p.get('pool')} on {p.get('dex')}: reserve {_usd(p.get('reserve_usd'))}, "
                     f"24h volume {_usd(p.get('volume_24h_usd'))}, 24h {_pct(p.get('price_change_24h_pct'))}")
    mint = ch.get("mint") or {}
    conc = ch.get("concentration") or {}
    lines += [
        "",
        "## Onchain security (Solana RPC, read directly from mainnet)",
    ]
    if mint.get("found"):
        lines += [
            f"- Mint authority: {mint.get('mint_authority') or 'revoked (null)'}",
            f"- Freeze authority: {mint.get('freeze_authority') or 'revoked (null)'}",
        ]
    else:
        lines.append("- Mint account: not checked (no mint resolved or RPC lookup failed — see data gaps)")
    if conc.get("available"):
        lines.append(f"- Holder concentration (largest accounts): top-1 {conc['top1_pct']}%, "
                     f"top-5 {conc['top5_pct']}%, top-10 {conc['top10_pct']}% of supply")
        lines.append(f"  - Caveat: {conc['caveat']}")
    else:
        lines.append("- Holder concentration: unavailable (see data gaps)")
    lines += [
        "",
        "## Price behaviour, 30d (CoinGecko market_chart)",
        f"- Period change: {_pct(st.get('period_change_pct'))} · Max drawdown: {_pct(st.get('max_drawdown_pct'))}",
        f"- Volatility (per-step stdev): {st.get('volatility_pct', 'n/a')}% · "
        f"Worst step: {_pct(st.get('worst_step_pct'))} · Best step: {_pct(st.get('best_step_pct'))}",
        f"- Volume spike ratio (max/median): {st.get('volume_spike_ratio', 'n/a')}",
        "",
        "## Risk score breakdown",
    ]
    for key, comp in a["components"].items():
        lines.append(f"- **{key.replace('_', ' ').title()}: {comp['points']}/{comp['max']} pts**")
        for n in comp["notes"]:
            lines.append(f"  - {n}")
    lines += ["", "## Flags"]
    lines += [f"- `{f}`" for f in a["flags"]] or ["- None triggered"]
    lines += ["", "## Evidence (every number, with its source)"]
    for e in a["evidence"]:
        lines.append(f"- {e['metric']}: **{e['value']}** — {e['source']}")
    if a["data_gaps"]:
        lines += ["", "## Data gaps (reported, never filled with guesses)"]
        lines += [f"- {g}" for g in a["data_gaps"]]
    if r["comparables"]:
        c = r["comparables"][0]
        lines += ["", "## Category context (CoinGecko categories)",
                  f"- {c['category']}: market cap {_usd(c['category_market_cap_usd'])}, "
                  f"24h volume {_usd(c['category_volume_24h_usd'])}, 24h change {_pct(c['category_change_24h_pct'])}"]
    lines += [
        "",
        "---",
        f"_{a['model_note']}_",
        "",
        f"_{r['attribution']}_",
    ]
    return "\n".join(lines) + "\n"


def render_json(r: dict) -> str:
    slim = {k: v for k, v in r.items() if k != "chart"}
    return json.dumps(slim, indent=2, default=str)
