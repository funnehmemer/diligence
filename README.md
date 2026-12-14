# Diligence — Solana token memos, verified on-chain

**Don't trust the memo. Authority and supply are verified against the chain.**

Diligence is an autonomous research agent: paste a mint and it independently gathers CoinGecko onchain data, cross-verifies it against Solana RPC, scores by deterministic published rules (by design — no LLM invents the verdict), and writes the memo.

Diligence is an on-demand due-diligence agent for long-tail Solana tokens — the
ones with no research coverage. Paste a mint address; it assembles a one-page
memo (price, liquidity, holder concentration, security flags, verdict) where
every figure is sourced, and then **independently cross-verifies mint/freeze
authority and supply against live Solana RPC**. If CoinGecko and the chain
disagree, the memo flags the mismatch instead of smoothing it over.

Built during the CoinGecko × Superteam **Long Tail** hackathon (1–15 Dec 2026),
AI Agents track. No wallet, no funds, no trading — read-only research tooling.

## Quick start (judge-runnable, zero dependencies)

Python 3.10+ standard library only.

```bash
git clone <this-repo> && cd diligence
cp .env.example .env   # paste your CoinGecko API key
python3 -m diligence.cli DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263   # BONK memo
python3 -m diligence.cli <any-solana-mint> --json
python3 -m diligence.web        # web UI at http://localhost:8765
python3 -m pytest tests -q      # or run tests/test_core.py functions directly
```

Works with a free CoinGecko **Demo** key (`COINGECKO_PLAN=demo`) or an
Analyst/Pro key (`COINGECKO_PLAN=analyst`, default).

## How CoinGecko API is used

CoinGecko is the market-data core — the memo is impossible without it:

- `GET /onchain/networks/solana/tokens/{mint}` — price, FDV, total reserve, supply
- `GET /onchain/networks/solana/tokens/{mint}/info` — identity, description, coin ID
- `GET /onchain/networks/solana/tokens/{mint}/pools` — liquidity pools, reserves, 24h volume/price change, pool age
- `GET /onchain/networks/solana/tokens/{mint}/top_holders` — holder concentration

Every call is logged in the memo's provenance block with timestamp and outcome.
Market & onchain data by **CoinGecko API** (attributed in CLI, web UI, and memo).

## How Solana is used

The subject is a Solana mint, and Solana use is double-sourced:

1. CoinGecko **onchain data scoped to Solana** (pools/holders are Solana DEX data).
2. **Independent read-only Solana RPC verification** (`getAccountInfo` jsonParsed,
   `getTokenSupply`, `getTokenLargestAccounts`): mint authority, freeze authority,
   Token-2022 extensions (permanent delegate, transfer hook/fee, default state),
   supply, and slot — checked against CoinGecko, mismatches flagged + scored.

No wallet connection, no signing, no funds move. Ever.

## Risk scoring (deterministic, published)

No LLM invents the score. Additive rules, each point traceable:

| Rule | Points |
|---|---|
| Live mint authority | +30 |
| Live freeze authority | +25 |
| Token-2022 permanent delegate | +30 (hard AVOID) |
| Transfer hook / default-frozen | +15 each |
| Transfer fee extension | +10 |
| Top-1 holder >20% / >10% | +20 / +10 |
| Top-10 holders >50% / >35% | +20 / +10 |
| No pool found | UNTRADEABLE verdict |
| Single pool / pool <24h old | +10 each |
| Total reserve <$10k / <$50k | +25 / +15 |
| Liquidity <2% / <5% of FDV | +20 / +10 |
| CoinGecko↔RPC mismatch | +15 |
| Missing holders/price, RPC unverified | +10–15 (unknown = risk) |

Bands: 0–19 Lower risk · 20–44 Moderate · 45–69 High · 70+ Avoid.
Live mint+freeze together, or a permanent delegate, caps the verdict at AVOID.
Revoked authorities and a low score do **not** make a token safe; sellability
is not simulated. Not financial advice.

## Screenshots

See `screenshots/` (web UI memo + CLI memo).

## License

MIT
