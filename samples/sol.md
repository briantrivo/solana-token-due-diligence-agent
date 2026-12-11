# Token Due-Diligence Memo — Solana (SOL)

**Verdict: LOW RISK (with data gaps — see report) — risk score 2.0/100**  
Generated 2026-12-11T14:15:19+00:00 · Query: `solana` (resolved via coin id)

## Identity
- CoinGecko id: `solana`
- Solana mint: `So11111111111111111111111111111111111111112`
- Categories: Smart Contract Platform, Solana Ecosystem, Layer 1 (L1), FTX Holdings, Multicoin Capital Portfolio, Proof of Stake (PoS), Alameda Research Portfolio, Andreessen Horowitz (a16z) Portfolio, GMCI Layer 1 Index, GMCI 30 Index, Delphi Ventures Portfolio, GMCI Index, Polychain Capital Portfolio, Made in USA, Coinbase 50 Index, CoinList Launchpad

## Market snapshot (CoinGecko)
- Price: $57.00 · 24h -5.7% · 7d -13.6% · 30d -32.5%
- Market cap: $33.87B (rank 7)
- 24h volume: $2.36B
- Drawdown from ATH: -80.6%

## Liquidity (CoinGecko onchain pools)
- Pools found (first page): 20 · Total DEX reserve: $4.55B · DEX 24h volume: $113.78M (source: GeckoTerminal public API (CoinGecko onchain mirror))
  - MONERO / SOL on raydium-clmm: reserve $1.82B, 24h volume $6.35M, 24h -2.9%
  - MONERO / SOL on raydium-clmm: reserve $1.67B, 24h volume $6.79M, 24h -3.1%
  - MONERO / SOL on raydium-clmm: reserve $902.17M, 24h volume $6.84M, 24h -4.7%
  - SOL / USDC on orca: reserve $14.03M, 24h volume $55.46M, 24h -5.6%
  - QBTC / SOL on raydium-clmm: reserve $119.43M, 24h volume $1.01M, 24h -5.7%

## Onchain security (Solana RPC, read directly from mainnet)
- Mint authority: revoked (null)
- Freeze authority: revoked (null)
- Holder concentration: unavailable (see data gaps)

## Price behaviour, 30d (CoinGecko market_chart)
- Period change: -32.1% · Max drawdown: -36.7%
- Volatility (per-step stdev): 0.95% · Worst step: -6.8% · Best step: +5.9%
- Volume spike ratio (max/median): 3.8

## Risk score breakdown
- **Liquidity: 0.0/30 pts**
  - DEX reserves above $1M
- **Holder Concentration: 0.0/20 pts**
- **Authority: 0.0/20 pts**
  - Mint authority revoked — supply cannot be inflated by issuer
  - Freeze authority revoked
- **Volatility Anomaly: 0.0/20 pts**
- **Maturity: 2.0/10 pts**
  - Down >75% from ATH

## Flags
- None triggered

## Evidence (every number, with its source)
- DEX liquidity (total reserve, USD): **4550167330** — GeckoTerminal public API (CoinGecko onchain mirror)
- DEX 24h volume / DEX liquidity: **0.03** — GeckoTerminal public API (CoinGecko onchain mirror)
- Mint authority: **revoked (null)** — Solana RPC getAccountInfo (mint account)
- Freeze authority: **revoked (null)** — Solana RPC getAccountInfo (mint account)
- 30d volatility (per-step stdev, %): **0.95** — CoinGecko market_chart 30d
- 30d max drawdown (%): **-36.74** — CoinGecko market_chart 30d
- 30d price change (%): **-32.13** — CoinGecko market_chart 30d
- Volume spike ratio (max/median, 30d): **3.8** — CoinGecko market_chart volumes
- Market-cap rank: **7** — CoinGecko coin data
- Drawdown from all-time high (%): **-80.6** — CoinGecko market data
- Fully diluted valuation, onchain (USD): **808219237** — GeckoTerminal public API (CoinGecko onchain mirror)

## Data gaps (reported, never filled with guesses)
- Holder concentration unavailable (RPC largest-accounts empty or supply unknown)

## Category context (CoinGecko categories)
- Smart Contract Platform: market cap $1,386.60B, 24h volume $46.68B, 24h change -2.9%

---
_Rule-based score; every point traces to a cited data point above. This is risk screening, not financial advice._

_Market and onchain data by CoinGecko (https://www.coingecko.com). Mint/holder data read directly from Solana mainnet RPC._
