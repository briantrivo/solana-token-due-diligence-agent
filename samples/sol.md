# Token Due-Diligence Memo — Solana (SOL)

**Verdict: LOW RISK — risk score 9.0/100**  
Generated 2026-12-11T17:10:28+00:00 · Query: `solana` (resolved via coin id)

## Identity
- CoinGecko id: `solana`
- Solana mint: `So11111111111111111111111111111111111111112`
- Categories: Smart Contract Platform, Solana Ecosystem, Layer 1 (L1), FTX Holdings, Multicoin Capital Portfolio, Proof of Stake (PoS), Alameda Research Portfolio, Andreessen Horowitz (a16z) Portfolio, GMCI Layer 1 Index, GMCI 30 Index, Delphi Ventures Portfolio, GMCI Index, Polychain Capital Portfolio, Made in USA, Coinbase 50 Index, CoinList Launchpad

## Market snapshot (CoinGecko)
- Price: $56.91 · 24h -4.1% · 7d -11.5% · 30d -32.9%
- Market cap: $33.82B (rank 7)
- 24h volume: $2.62B
- Drawdown from ATH: -80.6%

## Liquidity (CoinGecko onchain pools)
- Pools found (first page): 20 · Total DEX reserve: $4.53B · DEX 24h volume: $111.90M (source: CoinGecko onchain API)
  - MONERO / SOL on raydium-clmm: reserve $1.65B, 24h volume $8.69M, 24h -3.8%
  - MONERO / SOL on raydium-clmm: reserve $1.81B, 24h volume $6.35M, 24h -4.8%
  - MONERO / SOL on raydium-clmm: reserve $901.18M, 24h volume $5.59M, 24h -4.8%
  - SOL / USDC on orca: reserve $14.11M, 24h volume $53.43M, 24h -4.0%
  - TWO / SOL on raydium-clmm: reserve $11.57M, 24h volume $7.16M, 24h -0.5%

## Onchain security (Solana RPC, read directly from mainnet)
- Mint authority: revoked (null)
- Freeze authority: revoked (null)
- Holder concentration (largest accounts): top-1 30.0%, top-5 49.63%, top-10 59.61% of supply
  - Caveat: From CoinGecko onchain API top holders.

## Price behaviour, 30d (CoinGecko market_chart)
- Period change: -32.9% · Max drawdown: -36.7%
- Volatility (per-step stdev): 0.95% · Worst step: -6.8% · Best step: +5.9%
- Volume spike ratio (max/median): 3.81

## Risk score breakdown
- **Liquidity: 0.0/30 pts**
  - DEX reserves above $1M
- **Holder Concentration: 7.0/20 pts**
  - Top 10 accounts hold >=40% of supply
  - From CoinGecko onchain API top holders.
- **Authority: 0.0/20 pts**
  - Mint authority revoked — supply cannot be inflated by issuer
  - Freeze authority revoked
- **Volatility Anomaly: 0.0/20 pts**
- **Maturity: 2.0/10 pts**
  - Down >75% from ATH

## Flags
- None triggered

## Evidence (every number, with its source)
- DEX liquidity (total reserve, USD): **4533358656** — CoinGecko onchain API
- DEX 24h volume / DEX liquidity: **0.02** — CoinGecko onchain API
- Top-10 token accounts share (%): **59.61** — Solana RPC getTokenLargestAccounts
- Top-1 token account share (%): **30.0** — Solana RPC getTokenLargestAccounts
- Mint authority: **revoked (null)** — Solana RPC getAccountInfo (mint account)
- Freeze authority: **revoked (null)** — Solana RPC getAccountInfo (mint account)
- 30d volatility (per-step stdev, %): **0.95** — CoinGecko market_chart 30d
- 30d max drawdown (%): **-36.74** — CoinGecko market_chart 30d
- 30d price change (%): **-32.91** — CoinGecko market_chart 30d
- Volume spike ratio (max/median, 30d): **3.81** — CoinGecko market_chart volumes
- Market-cap rank: **7** — CoinGecko coin data
- Drawdown from all-time high (%): **-80.6** — CoinGecko market data
- Fully diluted valuation, onchain (USD): **801747137** — CoinGecko onchain API

## Category context (CoinGecko categories)
- Smart Contract Platform: market cap $1,386.83B, 24h volume $48.08B, 24h change -1.8%

---
_Rule-based score; every point traces to a cited data point above. This is risk screening, not financial advice._

_Market and onchain data by CoinGecko (https://www.coingecko.com). Mint/holder data read directly from Solana mainnet RPC._
