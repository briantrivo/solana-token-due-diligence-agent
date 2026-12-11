# Token Due-Diligence Memo — Jupiter (JUP)

**Verdict: LOW RISK (with data gaps — see report) — risk score 4.0/100**  
Generated 2026-12-11T14:15:55+00:00 · Query: `jupiter-exchange-solana` (resolved via coin id)

## Identity
- CoinGecko id: `jupiter-exchange-solana`
- Solana mint: `JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN`
- Categories: Decentralized Exchange (DEX), Exchange-based Tokens, Decentralized Finance (DeFi), Perpetuals, Solana Ecosystem, Launchpad, GMCI DeFi Index, Dex Aggregator, GMCI Index, Made in USA, Unichain Ecosystem

## Market snapshot (CoinGecko)
- Price: $0.1899 · 24h -6.3% · 7d -16.7% · 30d -27.1%
- Market cap: $630.51M (rank 82)
- 24h volume: $35.83M
- Drawdown from ATH: -90.5%

## Liquidity (CoinGecko onchain pools)
- Pools found (first page): 20 · Total DEX reserve: $2.72M · DEX 24h volume: $2.24M (source: GeckoTerminal public API (CoinGecko onchain mirror))
  - JUP / SOL on meteora: reserve $1.32M, 24h volume $657,855, 24h -5.4%
  - JUP / SOL on orca: reserve $404,122, 24h volume $1.08M, 24h -6.4%
  - JUP / USDC on meteora: reserve $172,465, 24h volume $90,209, 24h -6.5%
  - JUP / USDC on zerofi: reserve $55,996, 24h volume $193,906, 24h -6.8%
  - JUP / JitoSOL on meteora: reserve $285,549, 24h volume $30,661, 24h -2.4%

## Onchain security (Solana RPC, read directly from mainnet)
- Mint authority: revoked (null)
- Freeze authority: revoked (null)
- Holder concentration: unavailable (see data gaps)

## Price behaviour, 30d (CoinGecko market_chart)
- Period change: -27.2% · Max drawdown: -36.5%
- Volatility (per-step stdev): 1.27% · Worst step: -9.0% · Best step: +5.6%
- Volume spike ratio (max/median): 1.54

## Risk score breakdown
- **Liquidity: 0.0/30 pts**
  - DEX reserves above $1M
- **Holder Concentration: 0.0/20 pts**
- **Authority: 0.0/20 pts**
  - Mint authority revoked — supply cannot be inflated by issuer
  - Freeze authority revoked
- **Volatility Anomaly: 0.0/20 pts**
- **Maturity: 4.0/10 pts**
  - Down >90% from ATH

## Flags
- None triggered

## Evidence (every number, with its source)
- DEX liquidity (total reserve, USD): **2723515** — GeckoTerminal public API (CoinGecko onchain mirror)
- DEX 24h volume / DEX liquidity: **0.82** — GeckoTerminal public API (CoinGecko onchain mirror)
- Mint authority: **revoked (null)** — Solana RPC getAccountInfo (mint account)
- Freeze authority: **revoked (null)** — Solana RPC getAccountInfo (mint account)
- 30d volatility (per-step stdev, %): **1.27** — CoinGecko market_chart 30d
- 30d max drawdown (%): **-36.5** — CoinGecko market_chart 30d
- 30d price change (%): **-27.18** — CoinGecko market_chart 30d
- Volume spike ratio (max/median, 30d): **1.54** — CoinGecko market_chart volumes
- Market-cap rank: **82** — CoinGecko coin data
- Drawdown from all-time high (%): **-90.5** — CoinGecko market data
- Fully diluted valuation, onchain (USD): **1310563201** — GeckoTerminal public API (CoinGecko onchain mirror)

## Data gaps (reported, never filled with guesses)
- Holder concentration unavailable (RPC largest-accounts empty or supply unknown)

## Category context (CoinGecko categories)
- Decentralized Exchange (DEX): market cap $22.44B, 24h volume $1.41B, 24h change -5.8%

---
_Rule-based score; every point traces to a cited data point above. This is risk screening, not financial advice._

_Market and onchain data by CoinGecko (https://www.coingecko.com). Mint/holder data read directly from Solana mainnet RPC._
