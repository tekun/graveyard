# Graveyard — the survivorship-bias meter for Solana launch tokens

Backtests of Solana launchpad strategies usually start from tokens you can still look up today.
That quietly drops almost every token that died — and on pump.fun that is nearly all of them.

Graveyard keeps the dead. Our own collector recorded **every** pump.fun token at the moment it graduated
(left the bonding curve for an AMM pool), with prices for the next 90 minutes. Each backtest runs on the full set
and, side by side, on the "survivor" sets you would get from today's data.

**Live page:** https://tekun.github.io/graveyard/

| Buy at graduation, sell after 90 min | tokens | avg trade | winners |
|---|---|---|---|
| Every graduated token (no bias) | 5,915 | **−41%** | 13% |
| Only tokens CoinGecko lists as coins today | 76 | **+314%** | 78% |

Same rule, same costs, same days. Only the test universe changes, and the sign flips.
(Numbers on the live page are regenerated from the latest CoinGecko snapshot.)

## What's in the box

- `data/paths.parquet` — mint, minutes since first observation, price (USD), pool liquidity (USD): 1.57 M rows.
- `data/tokens.parquet` — one row per token: symbol, launchpad, graduation time, liquidity and holders at detection, dev share.
- `data/today_snapshot.csv.gz` — where every token is today, from the CoinGecko on-chain API.
- `graveyard/engine.py` — four example strategies and four test universes; costs 2 % per side.

## Run it

```
pip install pandas pyarrow
python -m graveyard table                 # the bias table
python -m graveyard split                 # same table for the first and second half of the period
python -m graveyard page                  # rebuild docs/index.html
python -m graveyard snapshot <recorder.db> # re-measure every token with CoinGecko (public API, ~200 calls)
```

Add a strategy: write `fn(t_minutes, prices) -> (entry_index or None, return)` and put it in `STRATEGIES`.

## How CoinGecko is used

`/networks/solana/tokens/multi/{addresses}` (30 mints per call) gives each token's price, reserve, 24 h volume and
whether it has a CoinGecko coin id today. Those fields define the "survivor" universes. Set `COINGECKO_API_KEY` to use a
paid plan; without it the free public on-chain API is used (slower).

## Limits — read before quoting a number

- Prices cover the first 90 minutes after detection (median ~30 s after graduation). Strategies that hold longer are out of scope.
- Stops and take-profits are assumed to fill at their level. On thin pools real fills are worse, so the no-bias numbers are, if anything, optimistic.
- The period is mid-October to early December 2026. A different market can give different averages; the gap between universes is the point.
- Not financial advice. None of the example strategies made money on the full set of tokens.

MIT (code) · data CC BY 4.0 · data from the CoinGecko API.
