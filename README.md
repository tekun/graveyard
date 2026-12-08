# Graveyard — the survivorship-bias meter for Solana launch tokens

Backtests of Solana launchpad strategies usually start from tokens you can still look up today.
That quietly drops almost every token that died — and on pump.fun that is nearly all of them.

Graveyard keeps the dead. Our own collector recorded **every** pump.fun token at the moment it graduated
(left the bonding curve for an AMM pool), with prices for the next 90 minutes. Each backtest runs on the full set
and, side by side, on the "survivor" sets you would get from today's data.

**Live page:** https://tekun.github.io/graveyard/ · **Strategy Lab:** https://tekun.github.io/graveyard/lab.html

## Strategy Lab (new, 8 Dec)

Write your own launch rule (entry minute, "only if up/down X%", take-profit, stop, max hold, cost per side) and the page
runs it in your browser on all 5,915 tokens and on each survivor set, plus an earlier-half / later-half check.
No server, no wallet, no sign-up. The data file is 91 one-minute bars (close/low/high) per token, 3.2 MB.
The Lab reproduces `engine.py` exactly for the built-in strategies (e.g. hold: −41.0 % vs +314.1 %).

![Strategy Lab](docs/img/lab.png)

| Buy at graduation, sell after 90 min | tokens | avg trade | winners |
|---|---|---|---|
| Every graduated token (no bias) | 5,915 | **−41%** | 13% |
| Only tokens CoinGecko lists as coins today | 76 | **+314%** | 78% |

Same rule, same costs, same days. Only the test universe changes, and the sign flips.
(Numbers on the live page are regenerated from the latest CoinGecko snapshot.)

## What's in the box

- `data/paths.parquet` — mint, minutes since first observation, price (in SOL per token), pool liquidity: 1.57 M rows.
- `data/tokens.parquet` — one row per token: symbol, launchpad, graduation time, liquidity and holders at detection, dev share.
- `data/today_snapshot.csv.gz` — where every token is today, from the CoinGecko on-chain API.
- `data/after90.csv.gz` — graduation pool, minute-90 / day-7 / day-30 / today prices (USD), liquidity and 24 h volume for 150 tokens (`graveyard/after90.py`).
- `graveyard/engine.py` — four example strategies and four test universes; costs 2 % per side.
- `graveyard/lab.py` + `docs/lab.html` — the in-browser Strategy Lab (minute bars; stop assumed before take-profit inside a minute).

## Run it

```
pip install pandas pyarrow
python -m graveyard table                 # the bias table
python -m graveyard split                 # same table for the first and second half of the period
python -m graveyard page                  # rebuild docs/index.html
python -m graveyard lab                   # rebuild docs/data/lab.bin for the Strategy Lab
python -m graveyard after90               # CoinGecko pools + daily OHLCV after minute 90 (~300 calls, cached)
python -m graveyard snapshot <recorder.db> # re-measure every token with CoinGecko (public API, ~200 calls)
```

Add a strategy: write `fn(t_minutes, prices) -> (entry_index or None, return)` and put it in `STRATEGIES`.

## After minute 90 (new, 8 Dec)

Our recorder stops at minute 90, so we asked CoinGecko what happened next: for all 76 CoinGecko-listed tokens and a random
sample of 74 other graduated tokens (stratified by graduation week), the graduation pool and its daily candles from launch to today.
Return = USD price later vs USD price at minute 90, no costs.

| Held from minute 90 until | CoinGecko-listed: median | lost 90 %+ | Random sample: median | lost 90 %+ |
|---|---|---|---|---|
| day 7 | −75.7 % (n=70) | 14 % | −46.5 % (n=65) | 17 % |
| day 30 | −92.0 % (n=44) | 61 % | −68.6 % (n=38) | 26 % |
| today (8 Dec) | −84.3 % (n=76) | 45 % | −69.7 % (n=71) | 25 % |

The survivors did their running inside the first 90 minutes: held on from there, only 18 % of them are above their
minute-90 price today. "Survivor" means "still has a CoinGecko page", not "still worth what it was". SOL itself fell about
35 % (median) over the same spans, so part of every USD loss is SOL. 74 % of the sample had no trade in the last 24 h (stale prices,
losses understated); 3 sample tokens had no pool on CoinGecko. Day 30 only exists for tokens launched 30+ days ago.

## How CoinGecko is used

All calls go to the CoinGecko on-chain (GeckoTerminal) API, network `solana`:

- `/networks/solana/tokens/multi/{addresses}` (30 mints per call): each token's price, reserve, 24 h volume and whether it
  has a CoinGecko coin id today. Those fields define the "survivor" universes.
- `/networks/solana/tokens/{mint}/pools`: the PumpSwap pool each token graduated into (pool created closest to graduation),
  its liquidity, 24 h volume and today's price.
- `/networks/solana/pools/{pool}/ohlcv/day?token={mint}&currency=usd`: daily candles from launch to today (day 7 / day 30 prices).
- `/networks/solana/pools/{SOL-USDC pool}/ohlcv/hour`: SOL/USD by the hour, to turn our SOL-denominated minute-90 price into USD.

Responses are cached in `cache/graveyard.db`; the public API is called at most ~9 times a minute with back-off on HTTP 429.
Set `COINGECKO_API_KEY` to use a paid plan; without it the free public on-chain API is used (slower).

## Limits — read before quoting a number

- Tick prices cover the first 90 minutes after detection (median ~30 s after graduation). Strategies that hold longer are out of scope; the "After minute 90" table uses CoinGecko daily candles for 150 tokens only.
- Stops and take-profits are assumed to fill at their level. On thin pools real fills are worse, so the no-bias numbers are, if anything, optimistic.
- The period is mid-October to early December 2026. A different market can give different averages; the gap between universes is the point.
- Not financial advice. None of the example strategies made money on the full set of tokens.

MIT (code) · data CC BY 4.0 · data from the CoinGecko API.
