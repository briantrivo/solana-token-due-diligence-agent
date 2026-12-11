# Token Due-Diligence Memo — Bonk (BONK)

**Verdict: LOW RISK — risk score 19.0/100**  
Generated 2026-12-11T17:11:39+00:00 · Query: `bonk` (resolved via coin id)

## Identity
- CoinGecko id: `bonk`
- Solana mint: `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`
- Categories: BNB Chain Ecosystem, Solana Ecosystem, Polygon Ecosystem, Meme, Arbitrum Ecosystem, Ethereum Ecosystem, Aptos Ecosystem, Dog-Themed, Solana Meme, Neon Ecosystem, GMCI Meme Index, GMCI Index, Made in USA, Unichain Ecosystem, Coinbase 50 Index, 4chan-Themed

## Market snapshot (CoinGecko)
- Price: $0.00000186 · 24h -1.2% · 7d -6.5% · 30d -34.7%
- Market cap: $163.44M (rank 161)
- 24h volume: $12.96M
- Drawdown from ATH: -96.8%

## Liquidity (CoinGecko onchain pools)
- Pools found (first page): 20 · Total DEX reserve: $628,619 · DEX 24h volume: $349,004 (source: CoinGecko onchain API)
  - Bonk / SOL on orca: reserve $179,521, 24h volume $157,203, 24h -1.0%
  - Bonk / USDC on meteora: reserve $187,812, 24h volume $121,602, 24h -2.4%
  - Bonk / USDC on zerofi: reserve $56,852, 24h volume $34,889, 24h -1.1%
  - Bonk / SOL on meteora: reserve $29,438, 24h volume $6,332, 24h -1.1%
  - Bonk / SOL on orca: reserve $44,233, 24h volume $2,863, 24h -1.8%

## Onchain security (Solana RPC, read directly from mainnet)
- Mint authority: revoked (null)
- Freeze authority: revoked (null)
- Holder concentration (largest accounts): top-1 10.62%, top-5 32.22%, top-10 40.4% of supply
  - Caveat: From CoinGecko onchain API top holders.

## Price behaviour, 30d (CoinGecko market_chart)
- Period change: -34.9% · Max drawdown: -42.6%
- Volatility (per-step stdev): 1.05% · Worst step: -9.3% · Best step: +4.4%
- Volume spike ratio (max/median): 2.09

## Risk score breakdown
- **Liquidity: 5.0/30 pts**
  - DEX reserves under $1M
- **Holder Concentration: 7.0/20 pts**
  - Top 10 accounts hold >=40% of supply
  - From CoinGecko onchain API top holders.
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
- DEX liquidity (total reserve, USD): **628619** — CoinGecko onchain API
- DEX 24h volume / DEX liquidity: **0.56** — CoinGecko onchain API
- Top-10 token accounts share (%): **40.4** — Solana RPC getTokenLargestAccounts
- Top-1 token account share (%): **10.62** — Solana RPC getTokenLargestAccounts
- Mint authority: **revoked (null)** — Solana RPC getAccountInfo (mint account)
- Freeze authority: **revoked (null)** — Solana RPC getAccountInfo (mint account)
- 30d volatility (per-step stdev, %): **1.05** — CoinGecko market_chart 30d
- 30d max drawdown (%): **-42.61** — CoinGecko market_chart 30d
- 30d price change (%): **-34.89** — CoinGecko market_chart 30d
- Volume spike ratio (max/median, 30d): **2.09** — CoinGecko market_chart volumes
- Market-cap rank: **161** — CoinGecko coin data
- Drawdown from all-time high (%): **-96.8** — CoinGecko market data
- Fully diluted valuation, onchain (USD): **163645063** — CoinGecko onchain API

## Category context (CoinGecko categories)
- Meme: market cap $16.97B, 24h volume $1.11B, 24h change -1.9%

---
_Rule-based score; every point traces to a cited data point above. This is risk screening, not financial advice._

_Market and onchain data by CoinGecko (https://www.coingecko.com). Mint/holder data read directly from Solana mainnet RPC._
