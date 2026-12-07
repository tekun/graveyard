# Isian submit Superteam Earn — Long Tail (track: Trading & Financial Markets) — GRAVEYARD
Tenggat 15 Des 2026 23:59 UTC. Akun 'Gilang'. Proyek BERBEDA dari LaunchLens (track Analytics).

**Link to Your Submission**: https://tekun.github.io/graveyard/
**Public GitHub repository**: https://github.com/tekun/graveyard
**Demo video**: https://youtu.be/zuOpcmYvVJ0
**Project name and one-line pitch**
Graveyard — a survivorship-bias-free backtester for Solana launch tokens: the same "buy at graduation, sell 90 minutes later" rule returns +314% per trade if you test it on the 76 tokens CoinGecko lists today, and −41% on all 5,915 tokens that actually graduated.

**What role does CoinGecko API play in your project?**
CoinGecko defines "today" for every token. /onchain/networks/solana/tokens/multi (30 mints per call, ~200 calls for 5,915 tokens) returns each token's current price, total reserve, 24h volume and whether it has a coingecko_coin_id. Those fields build the survivor universes (still trading, $10k+ liquidity, listed as a coin), and every backtest is reported on the full set and on each survivor set side by side. `python -m graveyard snapshot` re-measures everything on demand; it runs on the free public on-chain API or with an API key. CoinGecko attribution on the page and in the README.

**How does your project use Solana?**
It is built on Solana launchpad mechanics: pump.fun bonding-curve graduations to PumpSwap pools, recorded at the moment of graduation with on-chain pool prices and liquidity for the next 90 minutes, then re-measured on CoinGecko's `solana` network.

**Team members' X handles**: @HoneyloftStudio

**Any feedback on building with CoinGecko API?**
/tokens/multi is the right tool for cohort studies — 30 tokens per call made re-measuring ~6k tokens feasible on the public tier, though 429s needed backoff. Dead tokens come back with no price; an explicit last-trade timestamp per token would make "dead" vs "illiquid" unambiguous. A historical "was listed as coin on date X" flag would let researchers rebuild point-in-time universes, which is exactly what survivorship-bias-free testing needs.

**Anything Else?**
New for this hackathon (built Dec 7 onward): the engine, strategies, universe logic, CLI, page, video. Prior work reused as input: the graduation recordings (Oct 16 – Dec 7) come from our own collector, which predates the event and also fed our separate Analytics-track entry (LaunchLens); the data is released here CC BY 4.0. The result holds in both halves of the period (split Nov 6: −40.5% vs +358%; −41.6% vs +262%). Stops/take-profits are assumed to fill at the level (optimistic). Narration is text-to-speech. Not financial advice — none of the example strategies made money on the full set.
