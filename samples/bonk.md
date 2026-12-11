# Token Due-Diligence Memo — Bonk (BONK)

**Verdict: LOW RISK (with data gaps — see report) — risk score 12.0/100**  
Generated 2026-12-11T14:16:31+00:00 · Query: `bonk` (resolved via coin id)

## Identity
- CoinGecko id: `bonk`
- Solana mint: `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`
- Categories: BNB Chain Ecosystem, Solana Ecosystem, Polygon Ecosystem, Meme, Arbitrum Ecosystem, Ethereum Ecosystem, Aptos Ecosystem, Dog-Themed, Solana Meme, Neon Ecosystem, GMCI Meme Index, GMCI Index, Made in USA, Unichain Ecosystem, Coinbase 50 Index, 4chan-Themed

## Market snapshot (CoinGecko)
- Price: $0.00000185 · 24h -2.0% · 7d -8.0% · 30d -34.9%
- Market cap: $163.20M (rank 161)
- 24h volume: $12.99M
- Drawdown from ATH: -96.8%

## Liquidity (CoinGecko onchain pools)
- Pools found (first page): 20 · Total DEX reserve: $629,729 · DEX 24h volume: $359,005 (source: GeckoTerminal public API (CoinGecko onchain mirror))
  - Bonk / SOL on orca: reserve $179,513, 24h volume $159,689, 24h -1.9%
  - Bonk / USDC on meteora: reserve $187,931, 24h volume $131,471, 24h -2.5%
  - Bonk / USDC on zerofi: reserve $56,787, 24h volume $30,828, 24h -3.0%
  - Bonk / SOL on meteora: reserve $29,691, 24h volume $6,414, 24h -1.0%
  - Bonk / SOL on orca: reserve $44,527, 24h volume $2,938, 24h -2.3%

## Onchain security (Solana RPC, read directly from mainnet)
- Mint authority: revoked (null)
- Freeze authority: revoked (null)
- Holder concentration: unavailable (see data gaps)

## Price behaviour, 30d (CoinGecko market_chart)
- Period change: -34.8% · Max drawdown: -42.7%
- Volatility (per-step stdev): 1.05% · Worst step: -9.3% · Best step: +4.4%
- Volume spike ratio (max/median): 2.09

## Risk score breakdown
- **Liquidity: 5.0/30 pts**
  - DEX reserves under $1M
- **Holder Concentration: 0.0/20 pts**
- **Authority: 0.0/20 pts**
  - Mint authority revoked — supply cannot be inflated by issuer
  - Freeze authority revoked
- **Volatility Anomaly: 3.0/20 pts**
  - Drawdown worse than -40% within 30d
- **Maturity: 4.0/10 pts**
  - Down >90% from ATH

## Flags
- None triggered

## Evidence (every number, with its source)
- DEX liquidity (total reserve, USD): **629729** — GeckoTerminal public API (CoinGecko onchain mirror)
- DEX 24h volume / DEX liquidity: **0.57** — GeckoTerminal public API (CoinGecko onchain mirror)
- Mint authority: **revoked (null)** — Solana RPC getAccountInfo (mint account)
- Freeze authority: **revoked (null)** — Solana RPC getAccountInfo (mint account)
- 30d volatility (per-step stdev, %): **1.05** — CoinGecko market_chart 30d
- 30d max drawdown (%): **-42.67** — CoinGecko market_chart 30d
- 30d price change (%): **-34.81** — CoinGecko market_chart 30d
- Volume spike ratio (max/median, 30d): **2.09** — CoinGecko market_chart volumes
- Market-cap rank: **161** — CoinGecko coin data
- Drawdown from all-time high (%): **-96.8** — CoinGecko market data
- Fully diluted valuation, onchain (USD): **162581489** — GeckoTerminal public API (CoinGecko onchain mirror)

## Data gaps (reported, never filled with guesses)
- Holder concentration unavailable (RPC largest-accounts empty or supply unknown)

## Category context (CoinGecko categories)
- Meme: market cap $17.02B, 24h volume $1.08B, 24h change -2.8%

---
_Rule-based score; every point traces to a cited data point above. This is risk screening, not financial advice._

_Market and onchain data by CoinGecko (https://www.coingecko.com). Mint/holder data read directly from Solana mainnet RPC._
