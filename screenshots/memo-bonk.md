# Diligence memo — Bonk (Bonk)

**Mint:** `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`  
**Generated:** 2026-12-14T18:02:58.320677+00:00  
**Verdict:** MODERATE RISK  
**Risk score:** 40/100 (deterministic rules, breakdown below)

## Top risks
- Liquidity is 0.77% of FDV — thin exit.
- Top holder controls 10.6% of supply.
- Top 10 holders control 40.4% of supply.

## Market (CoinGecko onchain, Solana)
- Price: $1.85e-06 · FDV: $162.66M · Total reserve/liquidity: $1.25M
- Pools found: 10
  - Bonk / SOL — reserve $177.9K, 24h vol $87.7K, 24h -1.8%, created 2026-05-01T00:00:04Z
  - Bonk / USDC — reserve $143.9K, 24h vol $56.3K, 24h -2.82%, created 2026-05-01T01:08:20Z
  - Bonk / USDC — reserve $56.5K, 24h vol $40.5K, 24h -2.13%, created 2026-06-16T19:28:58Z
  - Bonk / SOL — reserve $44.2K, 24h vol $2.3K, 24h -2.35%, created 2023-07-05T14:33:04Z
  - Bonk / SOL 0.25% — reserve $18.7K, 24h vol $3.6K, 24h -2.09%, created 2024-02-08T02:04:35Z

## Holders (CoinGecko top holders)
- #1 `51yZyDSnec4xnUv7XLRVYcDyV4x3wUtzrDcRaYbmQU5j` — 10.6207% ($17.28M)
- #2 `9WzDXwBbmkg8ZTbNMqUxvQRAyrZzDsGYdLVL9zYtAWWM` — 9.4858% ($15.43M)
- #3 `5LnceirzvTMr1Knv2gnw71iM96q35PEGeRZ7iRiXYzA7` — 6.0996% ($9.92M)
- #4 `3B7XAQrLoEMDEGvX8569F9GRb9PcXXocJmj5wvhhei9z` — 3.0315% ($4.93M)
- #5 `8Mm46CsqxiyAputDUp2cXHg41HE3BfynTeMBDwzrMZQH` — 2.9583% ($4.81M)

## On-chain verification (Solana RPC, independent)
- Mint authority: REVOKED (null)
- Freeze authority: REVOKED (null)
- Supply (RPC): 87994253395955.17 · Supply (CoinGecko): 87994253395955.2
- Program: TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA · Extensions: none parsed · Slot: 481501980
- Mismatches: none

## Score breakdown
- +10 top1_concentration: Top holder controls 10.6% of supply. [CoinGecko top_holders]
- +10 top10_concentration: Top 10 holders control 40.4% of supply. [CoinGecko top_holders]
- +20 thin_liquidity: Liquidity is 0.77% of FDV — thin exit. [CoinGecko token+pools]

---
Market & onchain data by CoinGecko API. Authority/supply verified independently via Solana RPC.

_LP lock/burn not checked. Revoked authorities and a low score do NOT make a token safe. Sellability was not simulated. This is research tooling, not financial advice._