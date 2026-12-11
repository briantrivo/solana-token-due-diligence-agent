"""Risk analysis: every score is built from cited data points.

Scoring model (transparent, rule-based — no black box):
  risk_score 0-100 (higher = riskier), sum of capped components:
    - liquidity risk      0-30  (DEX reserve depth + volume/liquidity ratio)
    - holder concentration 0-20 (top-10 share from Solana RPC largest accounts)
    - authority risk       0-20 (live mint authority / freeze authority)
    - volatility & anomaly 0-20 (30d volatility, max drawdown, volume spikes)
    - market maturity      0-10 (listing age, market-cap rank, ATH drawdown)
  Verdict bands: <25 Low, 25-44 Moderate, 45-64 Elevated, 65-84 High, >=85 Severe.
Missing data never silently scores zero risk: it is reported as a data gap
and adds an "insufficient data" flag instead of a fabricated number.
"""
from __future__ import annotations

import math
import statistics


def _pct_change(a: float, b: float) -> float:
    return (b - a) / a * 100 if a else 0.0


def series_stats(prices: list[list], volumes: list[list]) -> dict:
    """Volatility / drawdown / anomaly stats from market_chart series."""
    px = [p[1] for p in prices if p and p[1]]
    vol = [v[1] for v in volumes if v and v[1] is not None]
    out: dict = {"points": len(px)}
    if len(px) < 5:
        out["sufficient"] = False
        return out
    out["sufficient"] = True
    rets = [math.log(px[i] / px[i - 1]) for i in range(1, len(px)) if px[i - 1] > 0]
    out["volatility_pct"] = round(statistics.pstdev(rets) * 100, 2) if rets else None
    peak, max_dd = px[0], 0.0
    for p in px:
        peak = max(peak, p)
        max_dd = min(max_dd, _pct_change(peak, p))
    out["max_drawdown_pct"] = round(max_dd, 2)
    out["period_change_pct"] = round(_pct_change(px[0], px[-1]), 2)
    out["worst_step_pct"] = round(min(_pct_change(px[i - 1], px[i]) for i in range(1, len(px))), 2)
    out["best_step_pct"] = round(max(_pct_change(px[i - 1], px[i]) for i in range(1, len(px))), 2)
    if len(vol) >= 7:
        med = statistics.median(vol)
        out["volume_median"] = med
        out["volume_max"] = max(vol)
        out["volume_spike_ratio"] = round(max(vol) / med, 2) if med > 0 else None
        out["volume_last_vs_median"] = round(vol[-1] / med, 2) if med > 0 else None
    return out


def score_report(market: dict, onchain: dict, chain: dict, stats: dict) -> dict:
    """Combine gathered facts into a scored verdict with cited evidence."""
    evidence: list[dict] = []
    flags: list[str] = []
    gaps: list[str] = []
    components: dict[str, dict] = {}

    def cite(metric, value, source):
        evidence.append({"metric": metric, "value": value, "source": source})

    # --- liquidity (0-30) -------------------------------------------------
    liq_pts, liq_notes = 0.0, []
    reserve = onchain.get("total_reserve_usd")
    vol24 = market.get("total_volume_usd")
    if reserve is not None:
        cite("DEX liquidity (total reserve, USD)", round(reserve), onchain.get("source", "CoinGecko onchain token pools"))
        if reserve < 10_000:
            liq_pts += 22; liq_notes.append("DEX reserves under $10k — exits can move price violently")
        elif reserve < 50_000:
            liq_pts += 16; liq_notes.append("DEX reserves under $50k — thin")
        elif reserve < 250_000:
            liq_pts += 10; liq_notes.append("DEX reserves under $250k — modest")
        elif reserve < 1_000_000:
            liq_pts += 5; liq_notes.append("DEX reserves under $1M")
        else:
            liq_notes.append("DEX reserves above $1M")
    else:
        gaps.append("DEX pool reserves unavailable from CoinGecko onchain endpoints")
    dex_vol = onchain.get("dex_volume_24h_usd")
    if reserve and dex_vol:
        ratio = dex_vol / reserve
        cite("DEX 24h volume / DEX liquidity", round(ratio, 2), onchain.get("source", "CoinGecko onchain pools"))
        if ratio > 3:
            liq_pts += 8; liq_notes.append("DEX 24h volume >3x DEX liquidity — churn/wash-trading pattern")
        elif ratio > 1.5:
            liq_pts += 4; liq_notes.append("DEX 24h volume >1.5x DEX liquidity — elevated churn")
    components["liquidity"] = {"points": round(min(liq_pts, 30), 1), "max": 30, "notes": liq_notes}

    # --- holder concentration (0-20) --------------------------------------
    conc = chain.get("concentration", {})
    conc_pts, conc_notes = 0.0, []
    if conc.get("available"):
        cite("Top-10 token accounts share (%)", conc["top10_pct"], "Solana RPC getTokenLargestAccounts")
        cite("Top-1 token account share (%)", conc["top1_pct"], "Solana RPC getTokenLargestAccounts")
        t10 = conc["top10_pct"]
        if t10 >= 80:
            conc_pts += 18; conc_notes.append("Top 10 accounts hold >=80% of supply")
        elif t10 >= 60:
            conc_pts += 12; conc_notes.append("Top 10 accounts hold >=60% of supply")
        elif t10 >= 40:
            conc_pts += 7; conc_notes.append("Top 10 accounts hold >=40% of supply")
        elif t10 >= 25:
            conc_pts += 3; conc_notes.append("Top 10 accounts hold >=25% of supply")
        conc_notes.append(conc["caveat"])
    else:
        gaps.append("Holder concentration unavailable (RPC largest-accounts empty or supply unknown)")
    components["holder_concentration"] = {"points": round(min(conc_pts, 20), 1), "max": 20, "notes": conc_notes}

    # --- authority risk (0-20) --------------------------------------------
    auth_pts, auth_notes = 0.0, []
    mint = chain.get("mint", {})
    if mint.get("found"):
        cite("Mint authority", mint.get("mint_authority") or "revoked (null)", "Solana RPC getAccountInfo (mint account)")
        cite("Freeze authority", mint.get("freeze_authority") or "revoked (null)", "Solana RPC getAccountInfo (mint account)")
        if mint.get("mint_authority"):
            auth_pts += 12; auth_notes.append("Mint authority is LIVE — issuer can mint unlimited new supply")
            flags.append("LIVE_MINT_AUTHORITY")
        else:
            auth_notes.append("Mint authority revoked — supply cannot be inflated by issuer")
        if mint.get("freeze_authority"):
            auth_pts += 8; auth_notes.append("Freeze authority is LIVE — issuer can freeze holder accounts")
            flags.append("LIVE_FREEZE_AUTHORITY")
        else:
            auth_notes.append("Freeze authority revoked")
    else:
        gaps.append("Mint account not found via Solana RPC (non-SPL token or wrong mint address)")
    components["authority"] = {"points": round(min(auth_pts, 20), 1), "max": 20, "notes": auth_notes}

    # --- volatility & anomalies (0-20) ------------------------------------
    vol_pts, vol_notes = 0.0, []
    if stats.get("sufficient"):
        cite("30d volatility (per-step stdev, %)", stats.get("volatility_pct"), "CoinGecko market_chart 30d")
        cite("30d max drawdown (%)", stats.get("max_drawdown_pct"), "CoinGecko market_chart 30d")
        cite("30d price change (%)", stats.get("period_change_pct"), "CoinGecko market_chart 30d")
        v = stats.get("volatility_pct") or 0
        if v > 8:
            vol_pts += 8; vol_notes.append("Extreme per-step volatility (>8%)")
        elif v > 4:
            vol_pts += 5; vol_notes.append("High volatility (>4%)")
        elif v > 2:
            vol_pts += 2; vol_notes.append("Moderate volatility (>2%)")
        dd = stats.get("max_drawdown_pct") or 0
        if dd < -70:
            vol_pts += 6; vol_notes.append("Drawdown worse than -70% within 30d")
        elif dd < -40:
            vol_pts += 3; vol_notes.append("Drawdown worse than -40% within 30d")
        spike = stats.get("volume_spike_ratio")
        if spike:
            cite("Volume spike ratio (max/median, 30d)", spike, "CoinGecko market_chart volumes")
            if spike > 10:
                vol_pts += 6; vol_notes.append("Volume spike >10x median — pump/manipulation pattern")
                flags.append("VOLUME_SPIKE")
            elif spike > 5:
                vol_pts += 3; vol_notes.append("Volume spike >5x median")
    else:
        gaps.append("Price history too short for volatility analysis (<5 data points)")
    components["volatility_anomaly"] = {"points": round(min(vol_pts, 20), 1), "max": 20, "notes": vol_notes}

    # --- market maturity (0-10) -------------------------------------------
    mat_pts, mat_notes = 0.0, []
    rank = market.get("market_cap_rank")
    if rank:
        cite("Market-cap rank", rank, "CoinGecko coin data")
        if rank > 2000:
            mat_pts += 4; mat_notes.append("Market-cap rank below 2000 — deep long tail")
        elif rank > 1000:
            mat_pts += 2; mat_notes.append("Market-cap rank below 1000")
    else:
        mat_pts += 4; mat_notes.append("No market-cap rank — unranked/micro-cap")
    ath_dd = market.get("ath_change_pct")
    if ath_dd is not None:
        cite("Drawdown from all-time high (%)", round(ath_dd, 1), "CoinGecko market data")
        if ath_dd < -90:
            mat_pts += 4; mat_notes.append("Down >90% from ATH")
        elif ath_dd < -75:
            mat_pts += 2; mat_notes.append("Down >75% from ATH")
    fdv = onchain.get("fdv_usd")
    if fdv is not None:
        cite("Fully diluted valuation, onchain (USD)", round(fdv), onchain.get("source", "CoinGecko onchain token"))
        if fdv < 10_000:
            mat_pts += 4; mat_notes.append("FDV under $10k — micro-cap, exit liquidity is fragile")
            flags.append("MICRO_FDV")
        elif fdv < 100_000:
            mat_pts += 2; mat_notes.append("FDV under $100k — very small")
    age_days = market.get("age_days")
    if age_days is not None:
        cite("Days since first CoinGecko price data", age_days, "CoinGecko genesis/first-data date")
        if age_days < 30:
            mat_pts += 2; mat_notes.append("Listed <30 days ago — unproven")
            flags.append("NEW_LISTING")
    components["maturity"] = {"points": round(min(mat_pts, 10), 1), "max": 10, "notes": mat_notes}

    # --- cross-pattern scam flags ------------------------------------------
    if reserve is not None and reserve < 50_000 and (stats.get("volatility_pct") or 0) > 4:
        flags.append("THIN_LIQUIDITY_PLUS_EXTREME_VOLATILITY")
    if "LIVE_MINT_AUTHORITY" in flags and conc.get("available") and conc["top10_pct"] >= 60:
        flags.append("MINT_AUTHORITY_PLUS_CONCENTRATED_SUPPLY")

    total = round(sum(c["points"] for c in components.values()), 1)
    if total < 25:
        verdict = "LOW RISK"
    elif total < 45:
        verdict = "MODERATE RISK"
    elif total < 65:
        verdict = "ELEVATED RISK"
    elif total < 85:
        verdict = "HIGH RISK"
    else:
        verdict = "SEVERE RISK"
    # Never call a token "low risk" when the two strongest signals are missing.
    if reserve is None and not mint.get("found"):
        verdict = "INSUFFICIENT DATA — treat as high risk until verified"
        flags.append("INSUFFICIENT_DATA")
    elif gaps:
        verdict += " (with data gaps — see report)"

    return {
        "risk_score": total, "verdict": verdict, "components": components,
        "flags": sorted(set(flags)), "data_gaps": gaps, "evidence": evidence,
        "model_note": "Rule-based score; every point traces to a cited data point above. "
                      "This is risk screening, not financial advice.",
    }
