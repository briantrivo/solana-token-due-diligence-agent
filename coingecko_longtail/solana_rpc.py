"""Solana onchain checks via public JSON-RPC (no key required).

Reads the token mint account directly from Solana mainnet: mint authority,
freeze authority, supply and decimals; plus largest token accounts for a
holder-concentration estimate. Public RPCs rate-limit aggressively, so the
client rotates endpoints on 429 and caches results on disk.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_ENDPOINTS = [
    "https://solana-rpc.publicnode.com",
    "https://api.mainnet-beta.solana.com",
    "https://solana.api.onfinality.io/public",
]
# getTokenLargestAccounts is blocked (403) on some public endpoints; the
# official endpoint serves it but rate-limits, so it goes first there.
METHOD_ENDPOINTS = {
    "getTokenLargestAccounts": [
        "https://api.mainnet-beta.solana.com",
        "https://solana.api.onfinality.io/public",
        "https://solana-rpc.publicnode.com",
    ],
}


class SolanaRPC:
    def __init__(self, endpoints: list[str] | None = None, cache_dir: str | Path = ".cache/solana-rpc"):
        env = os.environ.get("SOLANA_RPC_URL")
        self.endpoints = [env] if env else (endpoints or DEFAULT_ENDPOINTS)
        self._ep_idx = 0
        self._id = 0
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _cache_path(self, method: str, params: list) -> Path:
        key = hashlib.sha256(json.dumps([method, params], sort_keys=True).encode()).hexdigest()[:24]
        return self.cache_dir / f"{key}.json"

    def call(self, method: str, params: list, ttl_s: int = 900):
        cp = self._cache_path(method, params)
        if cp.exists() and (time.time() - cp.stat().st_mtime) < ttl_s:
            return json.loads(cp.read_text())
        self._id += 1
        body = json.dumps({"jsonrpc": "2.0", "id": self._id, "method": method, "params": params}).encode()
        eps = METHOD_ENDPOINTS.get(method, self.endpoints)
        last_err = None
        for attempt in range(4):
            url = eps[self._ep_idx % len(eps)]
            req = urllib.request.Request(url, data=body,
                                         headers={"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=12) as resp:
                    out = json.loads(resp.read().decode())
                if "error" in out:
                    raise RuntimeError(f"Solana RPC error: {out['error']}")
                cp.write_text(json.dumps(out["result"]))
                return out["result"]
            except urllib.error.HTTPError as e:
                last_err = e
                loc = e.headers.get("Location") if e.headers else None
                if e.code in (301, 302, 307, 308) and loc:
                    self.endpoints[self._ep_idx % len(self.endpoints)] = loc
                    continue
                if e.code == 429:
                    self._ep_idx += 1  # rotate endpoint, back off (public RPCs throttle hard)
                    time.sleep(min(15, 4 * (attempt + 1)))
                    continue
                time.sleep(2 * (attempt + 1))
            except Exception as e:
                last_err = e
                self._ep_idx += 1
                time.sleep(2 * (attempt + 1))
        raise RuntimeError(f"Solana RPC failed after retries: {last_err}")

    def mint_info(self, mint: str) -> dict:
        """Mint authority / freeze authority / supply for an SPL token mint."""
        res = self.call("getAccountInfo", [mint, {"encoding": "jsonParsed"}])
        value = (res or {}).get("value")
        if not value:
            return {"found": False}
        parsed = value.get("data", {}).get("parsed", {})
        info = parsed.get("info", {})
        return {
            "found": True,
            "program": value.get("data", {}).get("program"),
            "mint_authority": info.get("mintAuthority"),
            "freeze_authority": info.get("freezeAuthority"),
            "supply_raw": info.get("supply"),
            "decimals": info.get("decimals"),
            "is_initialized": info.get("isInitialized"),
        }

    def largest_accounts(self, mint: str) -> list[dict]:
        res = self.call("getTokenLargestAccounts", [mint])
        return (res or {}).get("value", []) or []

    def holder_concentration(self, mint: str, supply_raw: str | None, decimals: int | None) -> dict:
        """Top-holder share from the 20 largest token accounts.

        Note: largest accounts include DEX pool vaults and CEX wallets, so this
        is an upper-bound concentration signal, reported as such.
        """
        accounts = self.largest_accounts(mint)
        if not accounts or not supply_raw:
            return {"available": False}
        supply = int(supply_raw)
        if supply <= 0:
            return {"available": False}
        amounts = sorted((int(a["amount"]) for a in accounts), reverse=True)
        top1 = amounts[0] / supply * 100
        top5 = sum(amounts[:5]) / supply * 100
        top10 = sum(amounts[:10]) / supply * 100
        return {
            "available": True,
            "accounts_seen": len(amounts),
            "top1_pct": round(top1, 2),
            "top5_pct": round(top5, 2),
            "top10_pct": round(top10, 2),
            "caveat": "Largest accounts include DEX pool vaults and exchange wallets; "
                      "treat as an upper bound on holder concentration.",
        }
