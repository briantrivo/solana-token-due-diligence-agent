"""Agent orchestration: resolve a token, gather evidence, score it.

Input can be a CoinGecko coin id (e.g. "jupiter-exchange-solana"), a symbol
("JUP"), or a Solana mint address. The agent never invents numbers: anything
it cannot fetch becomes an explicit data gap in the report.
"""
from __future__ import annotations

import re
import time
from datetime import datetime, timezone

from .analysis import score_report, series_stats
from .client import CoinGeckoClient, CoinGeckoError
from .solana_rpc import SolanaRPC

BASE58_RE = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")
SOLANA_PLATFORM = "solana"


def _fmt_usd(x):
    if x is None:
        return None
    return float(x)


class DueDiligenceAgent:
    def __init__(self, client: CoinGeckoClient | None = None, rpc: SolanaRPC | None = None):
        self.cg = client or CoinGeckoClient()
        self.rpc = rpc or SolanaRPC()

    # -- resolution ---------------------------------------------------------
    def resolve(self, query: str) -> dict:
        """Return {coin_id, mint, name, symbol, via} or raise ValueError."""
        q = query.strip()
        if BASE58_RE.match(q):
            try:
                coin = self.cg.coin_by_contract(SOLANA_PLATFORM, q)
                return {"coin_id": coin["id"], "mint": q, "name": coin.get("name"),
                        "symbol": (coin.get("symbol") or "").upper(), "via": "mint address"}
            except CoinGeckoError:
                return {"coin_id": None, "mint": q, "name": None, "symbol": None,
                        "via": "mint address (no CoinGecko listing)"}
        # try as coin id first
        try:
            coin = self.cg.coin(q.lower())
            mint = (coin.get("platforms") or {}).get(SOLANA_PLATFORM) or None
            if coin["id"] == "solana" and not mint:
                mint = "So11111111111111111111111111111111111111112"  # wrapped SOL
            return {"coin_id": coin["id"], "mint": mint, "name": coin.get("name"),
                    "symbol": (coin.get("symbol") or "").upper(), "via": "coin id"}
        except CoinGeckoError:
            pass
        # fall back to search (symbol / name)
        res = self.cg.search(q)
        coins = res.get("coins") or []
        if not coins:
            raise ValueError(f"No CoinGecko coin found for '{query}'")
        exact = [c for c in coins if (c.get("symbol") or "").lower() == q.lower()]
        pick = (exact or coins)[0]
        coin = self.cg.coin(pick["id"])
        mint = (coin.get("platforms") or {}).get(SOLANA_PLATFORM) or None
        return {"coin_id": coin["id"], "mint": mint, "name": coin.get("name"),
                "symbol": (coin.get("symbol") or "").upper(), "via": "search"}

    # -- evidence gathering ---------------------------------------------------
    def gather(self, resolved: dict, days: int = 30) -> dict:
        market: dict = {}
        onchain: dict = {}
        chain: dict = {}
        stats: dict = {}
        comparables: list = []
        errors: list[str] = []

        coin_id = resolved.get("coin_id")
        mint = resolved.get("mint")

        if coin_id:
            try:
                coin = self.cg.coin(coin_id)
                md = coin.get("market_data") or {}
                market = {
                    "price_usd": _fmt_usd((md.get("current_price") or {}).get("usd")),
                    "market_cap_usd": _fmt_usd((md.get("market_cap") or {}).get("usd")),
                    "total_volume_usd": _fmt_usd((md.get("total_volume") or {}).get("usd")),
                    "market_cap_rank": coin.get("market_cap_rank"),
                    "ath_change_pct": _fmt_usd((md.get("ath_change_percentage") or {}).get("usd")),
                    "price_change_24h_pct": _fmt_usd(md.get("price_change_percentage_24h")),
                    "price_change_7d_pct": _fmt_usd(md.get("price_change_percentage_7d")),
                    "price_change_30d_pct": _fmt_usd(md.get("price_change_percentage_30d")),
                    "circulating_supply": md.get("circulating_supply"),
                    "total_supply": md.get("total_supply"),
                    "categories": coin.get("categories") or [],
                }
                genesis = coin.get("genesis_date")
                if genesis:
                    try:
                        g = datetime.fromisoformat(genesis).replace(tzinfo=timezone.utc)
                        market["age_days"] = (datetime.now(timezone.utc) - g).days
                    except ValueError:
                        pass
            except CoinGeckoError as e:
                errors.append(str(e))
            try:
                chart = self.cg.market_chart(coin_id, days=days)
                stats = series_stats(chart.get("prices") or [], chart.get("total_volumes") or [])
                stats["chart"] = {"prices": chart.get("prices") or [],
                                  "volumes": chart.get("total_volumes") or []}
            except CoinGeckoError as e:
                errors.append(str(e))
            # same-category comparables (first category with a market list)
            cats = market.get("categories") or []
            if cats:
                try:
                    all_cats = self.cg.categories()
                    by_name = {c.get("name"): c for c in all_cats}
                    cat = next((by_name[n] for n in cats
                                if by_name.get(n) and by_name[n].get("market_cap")), None)
                    if cat:
                        comparables = [{
                            "category": cat.get("name"),
                            "category_market_cap_usd": cat.get("market_cap"),
                            "category_volume_24h_usd": cat.get("volume_24h"),
                            "category_change_24h_pct": cat.get("market_cap_change_24h"),
                        }]
                except CoinGeckoError as e:
                    errors.append(str(e))

        if mint:
            try:
                pools, oc_source = self.cg.onchain_token_pools(SOLANA_PLATFORM, mint)
                data = pools.get("data") or []
                reserves, vols = [], []
                top_pools = []
                for p in data[:10]:
                    at = p.get("attributes") or {}
                    r = at.get("reserve_in_usd")
                    v = (at.get("volume_usd") or {}).get("h24")
                    if r is not None:
                        reserves.append(float(r))
                    if v is not None:
                        vols.append(float(v))
                    top_pools.append({
                        "pool": at.get("name"), "dex": (p.get("relationships") or {}).get("dex", {}).get("data", {}).get("id"),
                        "reserve_usd": float(r) if r is not None else None,
                        "volume_24h_usd": float(v) if v is not None else None,
                        "price_change_24h_pct": (at.get("price_change_percentage") or {}).get("h24"),
                    })
                onchain = {
                    "source": oc_source,
                    "pools_found": len(data),
                    "total_reserve_usd": round(sum(reserves), 2) if reserves else None,
                    "dex_volume_24h_usd": round(sum(vols), 2) if vols else None,
                    "top_pools": top_pools[:5],
                }
            except CoinGeckoError as e:
                errors.append(f"onchain pools: {e}")
            try:
                tok, _src = self.cg.onchain_token(SOLANA_PLATFORM, mint)
                at = (tok.get("data") or {}).get("attributes") or {}
                onchain["token_price_usd"] = float(at["price_usd"]) if at.get("price_usd") else None
                onchain["fdv_usd"] = float(at["fdv_usd"]) if at.get("fdv_usd") else None
                onchain["total_supply_onchain"] = at.get("total_supply")
            except CoinGeckoError as e:
                errors.append(f"onchain token: {e}")
            try:
                mint_info = self.rpc.mint_info(mint)
                chain["mint"] = mint_info
            except Exception as e:
                errors.append(f"solana rpc mint: {e}")
                chain["mint"] = {"found": False}
                mint_info = {}
            try:
                chain["concentration"] = self.rpc.holder_concentration(
                    mint, mint_info.get("supply_raw"), mint_info.get("decimals"))
            except Exception as e:
                errors.append(f"solana rpc holders: {e}")
                chain["concentration"] = {"available": False}
            # Concentration fallback: CoinGecko onchain top holders (Analyst key)
            if (self.cg.api_key or getattr(self.cg, "vault_mode", False)) and not (chain.get("concentration") or {}).get("available"):
                try:
                    holders, hsrc = self.cg.onchain_top_holders(SOLANA_PLATFORM, mint)
                    data = holders.get("data") or {}
                    if isinstance(data, dict):
                        rows = (data.get("attributes") or {}).get("holders") or []
                    else:
                        rows = data
                    pcts = []
                    for row in rows:
                        at = row.get("attributes") or row
                        pct = at.get("percentage") or at.get("percent") or at.get("share_percentage")
                        if pct is not None:
                            pcts.append(float(pct))
                    if pcts:
                        pcts.sort(reverse=True)
                        chain["concentration"] = {
                            "available": True, "accounts_seen": len(pcts),
                            "top1_pct": round(pcts[0], 2),
                            "top5_pct": round(sum(pcts[:5]), 2),
                            "top10_pct": round(sum(pcts[:10]), 2),
                            "caveat": f"From {hsrc} top holders.",
                        }
                except CoinGeckoError as e:
                    errors.append(f"top holders: {e}")

        return {"market": market, "onchain": onchain, "chain": chain,
                "stats": stats, "comparables": comparables, "errors": errors}

    # -- full run -------------------------------------------------------------
    def analyze(self, query: str, days: int = 30) -> dict:
        started = time.time()
        resolved = self.resolve(query)
        facts = self.gather(resolved, days=days)
        scored = score_report(facts["market"], facts["onchain"], facts["chain"], facts["stats"])
        return {
            "query": query,
            "resolved": resolved,
            "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "market": facts["market"],
            "onchain": facts["onchain"],
            "chain": facts["chain"],
            "stats": {k: v for k, v in facts["stats"].items() if k != "chart"},
            "chart": facts["stats"].get("chart"),
            "comparables": facts["comparables"],
            "errors": facts["errors"],
            "assessment": scored,
            "runtime_s": round(time.time() - started, 1),
            "api_usage": {"coingecko_calls": self.cg.calls_made, "cache_hits": self.cg.cache_hits,
                          "tier": self.cg.tier},
            "attribution": "Market and onchain data by CoinGecko (https://www.coingecko.com). "
                           "Mint/holder data read directly from Solana mainnet RPC.",
        }

    def compare(self, queries: list[str], days: int = 30) -> list[dict]:
        return [self.analyze(q, days=days) for q in queries]

    def scan_new_pools(self, limit: int = 5) -> list[dict]:
        """Screen newest Solana pools; run due diligence on their base tokens."""
        res, _src = self.cg.onchain_new_pools(SOLANA_PLATFORM)
        out = []
        for pool in (res.get("data") or [])[:limit]:
            rel = pool.get("relationships") or {}
            base_id = ((rel.get("base_token") or {}).get("data") or {}).get("id") or ""
            mint = base_id.split("_", 1)[-1] if "_" in base_id else None
            at = pool.get("attributes") or {}
            entry = {"pool": at.get("name"), "reserve_usd": at.get("reserve_in_usd"),
                     "created_at": at.get("pool_created_at"), "base_mint": mint}
            if mint:
                try:
                    entry["report"] = self.analyze(mint, days=7)
                except Exception as e:
                    entry["error"] = str(e)
            out.append(entry)
        return out
