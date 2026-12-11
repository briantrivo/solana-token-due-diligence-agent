# Token Due-Diligence Memo — Jupiter (JUP)

**Verdict: LOW RISK — risk score 16.0/100**  
Generated 2026-12-11T17:11:01+00:00 · Query: `jupiter-exchange-solana` (resolved via coin id)

## Identity
- CoinGecko id: `jupiter-exchange-solana`
- Solana mint: `JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN`
- Categories: Decentralized Exchange (DEX), Exchange-based Tokens, Decentralized Finance (DeFi), Perpetuals, Solana Ecosystem, Launchpad, GMCI DeFi Index, Dex Aggregator, GMCI Index, Made in USA, Unichain Ecosystem

## Market snapshot (CoinGecko)
- Price: $0.1889 · 24h -5.1% · 7d -14.3% · 30d -28.7%
- Market cap: $627.19M (rank 82)
- 24h volume: $35.46M
- Drawdown from ATH: -90.6%

## Liquidity (CoinGecko onchain pools)
- Pools found (first page): 20 · Total DEX reserve: $2.57M · DEX 24h volume: $2.24M (source: CoinGecko onchain API)
  - JUP / SOL on meteora: reserve $1.30M, 24h volume $684,092, 24h -4.3%
  - JUP / SOL on orca: reserve $403,947, 24h volume $1.02M, 24h -5.3%
  - JUP / USDC on meteora: reserve $172,643, 24h volume $85,972, 24h -5.5%
  - JUP / JitoSOL on meteora: reserve $282,069, 24h volume $48,090, 24h -2.8%
  - JUP / USDC on zerofi: reserve $56,075, 24h volume $172,019, 24h -6.0%

## Onchain security (Solana RPC, read directly from mainnet)
- Mint authority: revoked (null)
- Freeze authority: revoked (null)
- Holder concentration (largest accounts): top-1 24.78%, top-5 57.1%, top-10 64.71% of supply
  - Caveat: From CoinGecko onchain API top holders.

## Price behaviour, 30d (CoinGecko market_chart)
- Period change: -28.7% · Max drawdown: -36.5%
- Volatility (per-step stdev): 1.27% · Worst step: -9.0% · Best step: +5.6%
- Volume spike ratio (max/median): 1.54

## Risk score breakdown
- **Liquidity: 0.0/30 pts**
  - DEX reserves above $1M
- **Holder Concentration: 12.0/20 pts**
  - Top 10 accounts hold >=60% of supply
  - From CoinGecko onchain API top holders.
- **Authority: 0.0/20 pts**
  - Mint authority revoked — supply cannot be inflated by issuer
  - Freeze authority revoked
- **Volatility Anomaly: 0.0/20 pts**
- **Maturity: 4.0/10 pts**
  - Down >90% from ATH

## Flags
- None triggered

## Evidence (every number, with its source)
- DEX liquidity (total reserve, USD): **2569707** — CoinGecko onchain API
- DEX 24h volume / DEX liquidity: **0.87** — CoinGecko onchain API
- Top-10 token accounts share (%): **64.71** — Solana RPC getTokenLargestAccounts
- Top-1 token account share (%): **24.78** — Solana RPC getTokenLargestAccounts
- Mint authority: **revoked (null)** — Solana RPC getAccountInfo (mint account)
- Freeze authority: **revoked (null)** — Solana RPC getAccountInfo (mint account)
- 30d volatility (per-step stdev, %): **1.27** — CoinGecko market_chart 30d
- 30d max drawdown (%): **-36.5** — CoinGecko market_chart 30d
- 30d price change (%): **-28.69** — CoinGecko market_chart 30d
- Volume spike ratio (max/median, 30d): **1.54** — CoinGecko market_chart volumes
- Market-cap rank: **82** — CoinGecko coin data
- Drawdown from all-time high (%): **-90.6** — CoinGecko market data
- Fully diluted valuation, onchain (USD): **1305595275** — CoinGecko onchain API

## Category context (CoinGecko categories)
- Decentralized Exchange (DEX): market cap $22.29B, 24h volume $1.40B, 24h change -5.3%

---
_Rule-based score; every point traces to a cited data point above. This is risk screening, not financial advice._

_Market and onchain data by CoinGecko (https://www.coingecko.com). Mint/holder data read directly from Solana mainnet RPC._
