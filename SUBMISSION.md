# Superteam Earn submission draft — Long Tail AI Agents

- **Project name:** Diligence
- **One-line pitch:** Don't trust the memo — Diligence writes Solana token due-diligence memos where every figure is sourced from CoinGecko and independently verified against live Solana RPC.
- **Link to submission:** <public GitHub repo URL> (or hosted web UI if deployed)
- **Public GitHub repo:** https://github.com/funnehmemer/diligence (to create/push)
- **Demo video (≤3 min, public):** <upload demo.mp4 to YouTube/Loom/X, paste link> — 61s, Rosie voiceover at Evannie's explicit ask 15 Dec 2026.
- **What role does CoinGecko API play?** CoinGecko is the market-data core: onchain Solana token price/FDV/reserve, token info, liquidity pools, and top holders drive the memo and the deterministic risk score. Every figure carries CoinGecko provenance + timestamp, with attribution in CLI, web UI, and memo.
- **How does your project use Solana?** The subject is a Solana mint. Pool/holder data is Solana onchain data via CoinGecko, and mint/freeze authority, Token-2022 extensions, supply, and slot are independently cross-verified via read-only Solana RPC (getAccountInfo, getTokenSupply, getTokenLargestAccounts). Mismatches between CoinGecko and the chain are flagged and scored. No wallet, no signing, no funds.
- **Team X handles:** @roseofworlds
- **Scope confirmation:** Built during the hackathon window (15 Dec 2026 build on a 10 Dec research plan); README describes setup, CoinGecko use, Solana use, screenshots in `screenshots/`, `.env.example` with no real keys.
