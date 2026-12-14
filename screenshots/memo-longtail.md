# Diligence memo — Clavicular Coin (CLAVICULAR)

**Mint:** `BuwWUrX1E9RZkymUdbVCZtMshbTGtn2U3XyPukmEpump`  
**Generated:** 2026-12-14T17:59:01.882955+00:00  
**Verdict:** HIGH RISK  
**Risk score:** 55/100 (deterministic rules, breakdown below)

## Top risks
- Total pool reserve is only $1,273 — a small sell can crater price.
- No top-holder data returned — concentration unknown.
- Only one liquidity pool found.

## Market (CoinGecko onchain, Solana)
- Price: $0.0000 · FDV: $1.6K · Total reserve/liquidity: n/a
- Pools found: 1
  - CLAVICULAR / SOL — reserve $1.3K, 24h vol $3.4K, 24h -69.0%, created 2026-12-14T17:58:01Z

## Holders (CoinGecko top holders)

## On-chain verification (Solana RPC, independent)
- Mint authority: REVOKED (null)
- Freeze authority: REVOKED (null)
- Supply (RPC): 1000000000.0 · Supply (CoinGecko): 1000000000.0
- Program: TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb · Extensions: ['metadataPointer', 'tokenMetadata'] · Slot: 481500886
- Mismatches: none

## Score breakdown
- +10 holders_missing: No top-holder data returned — concentration unknown. [CoinGecko top_holders]
- +10 single_pool: Only one liquidity pool found. [CoinGecko pools]
- +25 micro_liquidity: Total pool reserve is only $1,273 — a small sell can crater price. [CoinGecko pools]
- +10 young_pool: Oldest pool is under 24h old. [CoinGecko pools]

---
Market & onchain data by CoinGecko API. Authority/supply verified independently via Solana RPC.

_Revoked authorities and a low score do NOT make a token safe. Sellability was not simulated. This is research tooling, not financial advice._