# Graveyard — video script (≤3 min, English TTS narration, disclosed in description)
Numbers in [brackets] are filled from docs/data/bias.json after the final snapshot.

0:00–0:15 HOOK (title card: "+314% or −41%?")
"Here is one strategy for Solana launch tokens: buy the moment a token graduates from pump.fun, sell ninety minutes later. Backtest it, and you get plus 314 percent per trade. Run it on every token, and you lose 41 percent. Same rule. Same days. This video is about the difference."

0:15–0:45 THE TRAP (screen: CoinGecko token list vs. graveyard counter)
"Most backtests start from tokens you can still look up. On pump.fun almost every token dies within hours, so it never makes it into that list. Of 5,915 tokens that graduated between mid-October and early December, only 76 — about 1.3 percent — are listed as coins on CoinGecko today. Testing on them is testing on the winners."

0:45–1:20 WHAT WE BUILT (screen: repo, data files, recorder)
"Graveyard keeps the dead. Our own collector recorded every token at graduation and its price every few seconds for the next ninety minutes — one and a half million price points. Then the CoinGecko on-chain API, tokens/multi, thirty tokens per call, tells us where each token is today: price, liquidity, volume, and whether it has a coin listing."

1:20–2:10 RESULTS (screen: live page tables)
"Four simple strategies, four test universes. Buy and hold: minus 41 on everything, plus 314 on the listed survivors. Take-profit at double, stop at minus fifty: minus 12 versus plus 44. Momentum after ten minutes: minus 14 versus plus 87. Buying the dip: minus 12 versus plus 35 — on only eight survivors. Every strategy loses on the full set. Every one of them looks like a winner on the survivors. We split the period in two halves — the pattern holds in both."

2:10–2:40 USE IT (screen: terminal, python -m graveyard table; adding a strategy)
"It's open source. Add your own rule as one Python function, run one command, and you get both numbers side by side: what your backtest says, and what the market actually did."

2:40–3:00 CLOSE (screen: page URL)
"If your launch-token strategy only works on tokens that still exist, it doesn't work. Graveyard, at tekun dot github dot io slash graveyard. Data from CoinGecko. Not financial advice."
