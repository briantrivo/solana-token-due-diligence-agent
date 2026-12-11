"""Unit tests for scoring logic (offline fixtures, no network)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from coingecko_longtail.analysis import score_report, series_stats


def test_series_stats_crash():
    prices = [[i, 100 - i * 3] for i in range(30)]  # steady crash
    vols = [[i, 1000] for i in range(30)]
    s = series_stats(prices, vols)
    assert s["sufficient"] and s["max_drawdown_pct"] < -80 and s["period_change_pct"] < 0


def test_series_stats_insufficient():
    s = series_stats([[0, 1.0], [1, 1.1]], [])
    assert s["sufficient"] is False


def _facts(**over):
    market = {"total_volume_usd": 5_000_000, "market_cap_rank": 40, "ath_change_pct": -30}
    onchain = {"total_reserve_usd": 4_000_000}
    chain = {"mint": {"found": True, "mint_authority": None, "freeze_authority": None},
             "concentration": {"available": True, "top1_pct": 8.0, "top5_pct": 20.0,
                               "top10_pct": 30.0, "caveat": "x"}}
    stats = {"sufficient": True, "volatility_pct": 1.2, "max_drawdown_pct": -15,
             "period_change_pct": 5, "volume_spike_ratio": 2.0}
    market.update(over.get("market", {}))
    onchain.update(over.get("onchain", {}))
    chain.update(over.get("chain", {}))
    stats.update(over.get("stats", {}))
    return market, onchain, chain, stats


def test_healthy_token_low_risk():
    a = score_report(*_facts())
    assert a["risk_score"] < 25 and a["verdict"].startswith("LOW")
    assert a["evidence"], "every score must cite evidence"


def test_rug_pattern_high_risk():
    a = score_report(*_facts(
        onchain={"total_reserve_usd": 3_000},
        chain={"mint": {"found": True, "mint_authority": "SomeKey111", "freeze_authority": "SomeKey222"},
               "concentration": {"available": True, "top1_pct": 55.0, "top5_pct": 85.0,
                                 "top10_pct": 92.0, "caveat": "x"}},
        stats={"volatility_pct": 12.0, "max_drawdown_pct": -85, "volume_spike_ratio": 40},
        market={"market_cap_rank": None, "ath_change_pct": -97, "total_volume_usd": 200_000}))
    assert a["risk_score"] >= 65
    assert "LIVE_MINT_AUTHORITY" in a["flags"]
    assert "THIN_LIQUIDITY_PLUS_EXTREME_VOLATILITY" in a["flags"]


def test_missing_data_is_gap_not_zero_risk():
    a = score_report({}, {}, {"mint": {"found": False}}, {"sufficient": False})
    assert a["data_gaps"], "missing data must be reported as gaps"
    assert "INSUFFICIENT DATA" in a["verdict"] and "INSUFFICIENT_DATA" in a["flags"]


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"PASS {name}")
    print("All tests passed.")
