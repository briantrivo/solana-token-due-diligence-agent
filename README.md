# Solana Token Due-Diligence Agent

An AI agent that vets Solana tokens before you ape. Give it a ticker, a
CoinGecko coin id, or a mint address; it gathers market data, DEX liquidity,
holder concentration and mint/freeze-authority status, then writes a short
due-diligence memo in which **every figure is cited to its data source** and
anything it could not fetch is reported as a data gap — never guessed.

Built for the CoinGecko **Long Tail** hackathon, **AI Agents** track
(Superteam Earn). This is idea #1 from the track's own prompt list
("Token due-diligence agent"), built from scratch during the hackathon.

> Risk screening, not financial advice. Data by [CoinGecko](https://www.coingecko.com).

## What it does

- **Resolve** any input — coin id (`bonk`), symbol (`JUP`), or mint address.
- **Market health** — price, market cap, 24h/7d/30d moves, ATH drawdown,
  30-day volatility, max drawdown, volume-spike detection (CoinGecko
  `coins`, `market_chart`, `categories`).
- **Liquidity risk** — DEX pool reserves and 24h DEX volume per pool,
  volume/liquidity churn ratio (CoinGecko onchain token pools).
- **Onchain security** — mint authority and freeze authority read directly
  from the mint account on Solana mainnet; holder concentration from the
  largest token accounts (Solana JSON-RPC).
- **Scored verdict** — a transparent 0–100 risk score (liquidity 30,
  holder concentration 20, authority 20, volatility/anomaly 20, maturity 10).
  Every point traces to a cited data point in the memo.
- **Scam-pattern flags** — live mint authority, thin liquidity + extreme
  volatility, volume spikes, concentrated supply, brand-new listings.
- **New-pool scout mode** — screens the newest Solana pools and runs due
  diligence on their base tokens automatically.
- **MCP server** — the same agent exposed as MCP tools
  (`due_diligence`, `compare_tokens`, `scan_new_pools`) so other agents can
  call it before trading.

## Architecture

```
token (id / symbol / mint)
        │
        ▼
┌────────────────┐   CoinGecko REST    ┌──────────────────────────────┐
│  Agent         │ ──────────────────▶ │ coins · market_chart ·       │
│  (agent.py)    │                     │ categories · onchain pools   │
│                │   Solana JSON-RPC   │ getAccountInfo (mint) ·      │
│                │ ──────────────────▶ │ getTokenLargestAccounts      │
└──────┬─────────┘                     └──────────────────────────────┘
       ▼
 analysis.py — rule-based scoring, cited evidence, scam flags, data gaps
       ▼
 report.py — Markdown memo + JSON        mcp_server.py — MCP tools (stdio)
 cli.py — analyze / compare / scan
```

- `coingecko_longtail/client.py` — CoinGecko client: disk cache (15-min TTL),
  polite rate limiting, 429 backoff. Uses the Pro host when
  `COINGECKO_API_KEY` is set (Analyst plan); falls back to the public tier
  and the GeckoTerminal public mirror for onchain data when no key is set,
  labeling the source in every report.
- `coingecko_longtail/solana_rpc.py` — Solana RPC client with endpoint
  rotation on 429 and response caching.
- Zero third-party dependencies for the agent itself (Python 3.10+ stdlib).

## Setup

```bash
git clone <this repo>
cd coingecko-longtail
cp .env.example .env   # paste your CoinGecko API key (optional for a first run)
export $(cat .env | xargs)   # or set COINGECKO_API_KEY in your shell
```

No key? It still runs on the public tier (slower, onchain data via the
GeckoTerminal mirror). With the hackathon Analyst key it uses the CoinGecko
Pro host and the full onchain endpoint set.

## Usage

```bash
# One token — Markdown memo to stdout, files to samples/
python -m coingecko_longtail.cli analyze bonk --out samples

# By mint address
python -m coingecko_longtail.cli analyze JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN

# Compare several tokens
python -m coingecko_longtail.cli compare solana jupiter-exchange-solana bonk

# Scout the newest Solana pools
python -m coingecko_longtail.cli scan --limit 3

# JSON output
python -m coingecko_longtail.cli analyze popcat --json
```

### As an MCP server

```bash
python -m coingecko_longtail.mcp_server
```

Add to your MCP client config (Claude Code example):

```bash
claude mcp add solana-dd -- python -m coingecko_longtail.mcp_server
```

Then ask your agent: *"Run due_diligence on BONK before I buy."*

### Tests

```bash
python tests/test_analysis.py   # offline scoring tests, no network
```

## How CoinGecko API is used

CoinGecko is the market-data core of the product — the score is computed
from its data, not decorated with it:

| Endpoint | What it drives |
|---|---|
| `GET /coins/{id}` | Price, market cap, rank, ATH drawdown, supplies, categories, genesis date |
| `GET /coins/{id}/market_chart` | 30d volatility, max drawdown, worst/best step, volume-spike ratio |
| `GET /coins/categories` | Same-category context (category market cap / volume / 24h change) |
| `GET /coins/{platform}/contract/{address}` | Mint → coin resolution |
| `GET /search` | Symbol/name → coin resolution |
| `GET /onchain/networks/solana/tokens/{address}/pools` | DEX reserves, per-pool 24h volume, liquidity risk + churn ratio |
| `GET /onchain/networks/solana/tokens/{address}` | Onchain price, FDV, supply cross-check |
| `GET /onchain/networks/solana/new_pools` | New-pool scout mode |

With the Analyst key, calls go to `pro-api.coingecko.com` with the
`x-cg-pro-api-key` header. All CoinGecko data is attributed in every report
("Data by CoinGecko", with per-metric source citations), per the CoinGecko
attribution guide.

## How Solana is used

- **Mint authority / freeze authority** are read live from the token's mint
  account via Solana mainnet JSON-RPC (`getAccountInfo`, jsonParsed) — a
  live mint authority means the issuer can inflate supply at will; a live
  freeze authority means they can freeze your account. This is the single
  strongest rug signal and it cannot be faked.
- **Holder concentration** from `getTokenLargestAccounts` (top-1/5/10 share
  of supply), reported with the caveat that pool vaults and CEX wallets are
  included.
- The agent targets **Solana tokens specifically**: resolution, pools
  (Orca/Meteora/Raydium via CoinGecko onchain), and the new-pool scout all
  operate on Solana mainnet data.
- RPC access uses public endpoints with rotation + caching; set
  `SOLANA_RPC_URL` to use your own.

## Sample output

Real reports generated from live data are in [`samples/`](samples/)
(SOL, JUP, BONK, plus a long-tail token from the new-pool scout).
Headline format:

```
# Token Due-Diligence Memo — Bonk (BONK)
Verdict: LOW RISK — risk score 19.0/100
- DEX liquidity: $629,729 across 20 pools (Orca/Meteora/…)
- Holder concentration: top 10 accounts hold 40.4% of supply (CoinGecko onchain top holders)
- Mint authority: revoked · Freeze authority: revoked
- Flags: none · Evidence: every number cited to CoinGecko / Solana RPC
```

![Due-diligence memo — BONK](assets/screenshot_bonk_memo.png)
![Live sample scores and new-pool scout](assets/screenshot_scores_scout.png)
![Price and volume, 30d](assets/bonk_price_volume.png)
![Risk score breakdown](assets/risk_breakdown.png)
![Agent at work — MCP tools](assets/mcp_tools.png)
![New-pool scout output](assets/scout_output.png)

## Demo video

A 1:50 demo video walks through a live `analyze` run, the score
breakdown, scout mode, and the MCP tool call. Video link:
**[TO BE ADDED — YouTube link after upload]**

## Scoring model (transparent by design)

| Component | Max | Signals |
|---|---|---|
| Liquidity | 30 | Total DEX reserve tiers; DEX volume/liquidity churn ratio |
| Holder concentration | 20 | Top-10 account share of supply |
| Authority | 20 | Live mint authority (+12), live freeze authority (+8) |
| Volatility & anomaly | 20 | Per-step volatility, 30d drawdown, volume spike >5x/>10x |
| Maturity | 10 | Market-cap rank, ATH drawdown, listing age |

Verdicts: <25 Low · 25–44 Moderate · 45–64 Elevated · 65–84 High · ≥85 Severe.
Missing data is listed under "Data gaps" and never scored as zero risk.

## Limitations

- Holder concentration uses the 20 largest token accounts; pool vaults and
  exchange wallets inflate the figure (reported as an upper bound).
- Liquidity sums the first page of pools (20) returned by the onchain API.
- The score screens for known rug patterns; it cannot see off-chain intent,
  unlock schedules, or social engineering. Always read the evidence section.

## Built during the hackathon

All code in this repo was written for Long Tail (from 11 Dec 2026). The
scoring model, Solana RPC checks, MCP wrapper and scout mode are new; no
pre-existing project was reskinned.

## License

MIT. Market and onchain data by CoinGecko — see https://www.coingecko.com.
