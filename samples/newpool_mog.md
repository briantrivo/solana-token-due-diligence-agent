# Token Due-Diligence Memo — Unlisted token (?)

**Verdict: MODERATE RISK (with data gaps — see report) — risk score 28.0/100**  
Generated 2026-12-11T17:12:17+00:00 · Query: `F1EZdSW8kt3whR9VWb2QghyCboxT5QRA1nLCXYfupump` (resolved via mint address (no CoinGecko listing))

## Identity
- CoinGecko id: `not listed`
- Solana mint: `F1EZdSW8kt3whR9VWb2QghyCboxT5QRA1nLCXYfupump`
- Categories: n/a

## Market snapshot (CoinGecko)
- Price: n/a · 24h n/a · 7d n/a · 30d n/a
- Market cap: n/a (rank unranked)
- 24h volume: n/a
- Drawdown from ATH: n/a

## Liquidity (CoinGecko onchain pools)
- Pools found (first page): 1 · Total DEX reserve: $3,431 · DEX 24h volume: $2,206 (source: CoinGecko onchain API)
  - MOG / SOL on pump-fun: reserve $3,431, 24h volume $2,206, 24h +260.6%

## Onchain security (Solana RPC, read directly from mainnet)
- Mint authority: revoked (null)
- Freeze authority: revoked (null)
- Holder concentration: unavailable (see data gaps)

## Price behaviour, 30d (CoinGecko market_chart)
- Period change: n/a · Max drawdown: n/a
- Volatility (per-step stdev): n/a% · Worst step: n/a · Best step: n/a
- Volume spike ratio (max/median): n/a

## Risk score breakdown
- **Liquidity: 22.0/30 pts**
  - DEX reserves under $10k — exits can move price violently
- **Holder Concentration: 0.0/20 pts**
- **Authority: 0.0/20 pts**
  - Mint authority revoked — supply cannot be inflated by issuer
  - Freeze authority revoked
- **Volatility Anomaly: 0.0/20 pts**
- **Maturity: 6.0/10 pts**
  - No market-cap rank — unranked/micro-cap
  - FDV under $100k — very small

## Flags
- None triggered

## Evidence (every number, with its source)
- DEX liquidity (total reserve, USD): **3431** — CoinGecko onchain API
- DEX 24h volume / DEX liquidity: **0.64** — CoinGecko onchain API
- Mint authority: **revoked (null)** — Solana RPC getAccountInfo (mint account)
- Freeze authority: **revoked (null)** — Solana RPC getAccountInfo (mint account)
- Fully diluted valuation, onchain (USD): **12924** — CoinGecko onchain API

## Data gaps (reported, never filled with guesses)
- Holder concentration unavailable (RPC largest-accounts empty or supply unknown)
- Price history too short for volatility analysis (<5 data points)

---
_Rule-based score; every point traces to a cited data point above. This is risk screening, not financial advice._

_Market and onchain data by CoinGecko (https://www.coingecko.com). Mint/holder data read directly from Solana mainnet RPC._
