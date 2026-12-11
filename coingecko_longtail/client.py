"""CoinGecko API client with polite rate limiting and disk caching.

Works on the public (no-key) tier for development. When COINGECKO_API_KEY is
set, requests go to the Pro API host with the key header (Analyst plan keys
from the Long Tail hackathon use the Pro host). Set COINGECKO_API_TIER=demo
to use a Demo-plan key against the public host instead.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

PUBLIC_BASE = "https://api.coingecko.com/api/v3"
PRO_BASE = "https://pro-api.coingecko.com/api/v3"


class CoinGeckoError(RuntimeError):
    pass


class CoinGeckoClient:
    def __init__(self, api_key: str | None = None, cache_dir: str | Path = ".cache/coingecko",
                 min_interval_s: float = 2.5, cache_ttl_s: int = 900):
        self.api_key = api_key if api_key is not None else os.environ.get("COINGECKO_API_KEY", "")
        # Vault mode (local operator runs): the key lives in a secure vault and
        # is injected per-request by the runtime; no key value is present here.
        self.vault_mode = os.environ.get("COINGECKO_VAULT", "") == "1"
        tier = os.environ.get("COINGECKO_API_TIER", "pro" if (self.api_key or self.vault_mode) else "public").lower()
        self.tier = tier
        if tier == "pro" and (self.api_key or self.vault_mode):
            self.base = PRO_BASE
            self._key_header = "x-cg-pro-api-key"
        elif tier == "demo" and self.api_key:
            self.base = PUBLIC_BASE
            self._key_header = "x-cg-demo-api-key"
        else:
            self.base = PUBLIC_BASE
            self._key_header = ""
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.min_interval_s = min_interval_s
        self.cache_ttl_s = cache_ttl_s
        self._last_call = 0.0
        self.calls_made = 0
        self.cache_hits = 0

    # -- low level ---------------------------------------------------------
    def _cache_path(self, url: str) -> Path:
        return self.cache_dir / (hashlib.sha256(url.encode()).hexdigest()[:24] + ".json")

    def get(self, path: str, params: dict | None = None, ttl_s: int | None = None):
        params = {k: v for k, v in (params or {}).items() if v is not None}
        url = self.base + path + ("?" + urllib.parse.urlencode(params) if params else "")
        ttl = self.cache_ttl_s if ttl_s is None else ttl_s
        cp = self._cache_path(url)
        if cp.exists() and (time.time() - cp.stat().st_mtime) < ttl:
            self.cache_hits += 1
            return json.loads(cp.read_text())
        wait = self.min_interval_s - (time.time() - self._last_call)
        if wait > 0:
            time.sleep(wait)
        headers = {"Accept": "application/json", "User-Agent": "solana-dd-agent/1.0 (Long Tail hackathon)"}
        if self._key_header and self.api_key:
            headers[self._key_header] = self.api_key
        req = urllib.request.Request(url, headers=headers)
        if self.vault_mode:
            import sys as _sys
            _sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
            from dynamic_credentials import add_surrogate_to_request
            add_surrogate_to_request(req, "custom.coingecko",
                                     allowed_hosts=["pro-api.coingecko.com", "api.coingecko.com"])
        for attempt in range(4):
            try:
                self._last_call = time.time()
                with urllib.request.urlopen(req, timeout=30) as resp:
                    data = json.loads(resp.read().decode())
                self.calls_made += 1
                cp.write_text(json.dumps(data))
                return data
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 3:
                    time.sleep(15 * (attempt + 1))
                    continue
                raise CoinGeckoError(f"CoinGecko HTTP {e.code} for {path}: {e.reason}") from e
            except urllib.error.URLError as e:
                if attempt < 2:
                    time.sleep(3)
                    continue
                raise CoinGeckoError(f"CoinGecko network error for {path}: {e}") from e

    # -- endpoints used by the agent --------------------------------------
    def coin(self, coin_id: str):
        return self.get(f"/coins/{coin_id}", {
            "localization": "false", "tickers": "false", "market_data": "true",
            "community_data": "false", "developer_data": "false", "sparkline": "false"})

    def market_chart(self, coin_id: str, days: int = 30):
        return self.get(f"/coins/{coin_id}/market_chart",
                        {"vs_currency": "usd", "days": str(days)})

    def markets(self, coin_ids: list[str]):
        return self.get("/coins/markets", {
            "vs_currency": "usd", "ids": ",".join(coin_ids),
            "price_change_percentage": "24h,7d,30d"})

    def search(self, query: str):
        return self.get("/search", {"query": query}, ttl_s=3600)

    def coin_by_contract(self, platform: str, address: str):
        return self.get(f"/coins/{platform}/contract/{address}", {
            "localization": "false", "tickers": "false", "market_data": "true",
            "community_data": "false", "developer_data": "false", "sparkline": "false"})

    # Onchain (DEX) endpoints — network id for Solana is "solana".
    # These require a CoinGecko API key (Demo/Analyst). Without a key the
    # public tier returns 401, so we fall back to the GeckoTerminal public
    # API — CoinGecko's own onchain product, same schema — and label the
    # source honestly in reports. With the Analyst key, CoinGecko Pro is used.
    GT_BASE = "https://api.geckoterminal.com/api/v2"

    def _onchain_get(self, path: str, ttl_s: int | None = None):
        try:
            return self.get(path, ttl_s=ttl_s), "CoinGecko onchain API"
        except CoinGeckoError as e:
            if "401" not in str(e) and "403" not in str(e):
                raise
        url = self.GT_BASE + path.replace("/onchain", "", 1)
        cp = self._cache_path(url)
        ttl = self.cache_ttl_s if ttl_s is None else ttl_s
        if cp.exists() and (time.time() - cp.stat().st_mtime) < ttl:
            self.cache_hits += 1
            return json.loads(cp.read_text()), "GeckoTerminal public API (CoinGecko onchain mirror)"
        req = urllib.request.Request(url, headers={
            "Accept": "application/json", "User-Agent": "solana-dd-agent/1.0 (Long Tail hackathon)"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            raise CoinGeckoError(f"Onchain fallback HTTP {e.code} for {path}") from e
        self.calls_made += 1
        cp.write_text(json.dumps(data))
        return data, "GeckoTerminal public API (CoinGecko onchain mirror)"

    def onchain_token(self, network: str, address: str):
        return self._onchain_get(f"/onchain/networks/{network}/tokens/{address}")

    def onchain_token_pools(self, network: str, address: str):
        return self._onchain_get(f"/onchain/networks/{network}/tokens/{address}/pools")

    def onchain_top_holders(self, network: str, address: str):
        # Analyst/Pro endpoint; 401 on public tier -> caller falls back to RPC.
        return self._onchain_get(f"/onchain/networks/{network}/tokens/{address}/top_holders")

    def onchain_new_pools(self, network: str = "solana"):
        return self._onchain_get(f"/onchain/networks/{network}/new_pools", ttl_s=300)

    def categories(self):
        return self.get("/coins/categories", ttl_s=3600)
