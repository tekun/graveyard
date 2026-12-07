"""Backtest simple launch strategies on EVERY graduated token, then show how the result
changes when you only test on the tokens that are still around today (survivorship bias).

A strategy = entry rule + exit rule on the first 90 minutes after graduation.
Costs: COST_PER_SIDE (default 2%) charged on entry and exit (fees + slippage on thin pools).
"""
import numpy as np, pandas as pd
COST_PER_SIDE = 0.02
HORIZON = 90.0

def load(data="data"):
    p = pd.read_parquet(f"{data}/paths.parquet"); tok = pd.read_parquet(f"{data}/tokens.parquet")
    return p, tok

# ---- strategies: each returns (entry_idx or None, exit_return) given t (minutes) and px arrays ----
def _exit(px, i0, tp=None, sl=None, t=None, until=HORIZON):
    e = px[i0]; r = px[i0:] / e - 1; tt = t[i0:]
    lim = np.searchsorted(tt, until, side="right")
    r, tt = r[:max(lim, 1)], tt[:max(lim, 1)]
    if tp is not None or sl is not None:
        hit = np.where(((r >= tp) if tp is not None else False) | ((r <= sl) if sl is not None else False))[0]
        if len(hit):
            k = hit[0]; return (tp if tp is not None and r[k] >= tp else sl)
    return r[-1]

def buy_and_hold(t, px):           return 0, _exit(px, 0, t=t)
def take_profit_2x_stop_50(t, px): return 0, _exit(px, 0, tp=1.0, sl=-0.5, t=t)
def momentum_10m(t, px):
    i = np.searchsorted(t, 10.0)
    if i >= len(px) or px[i] <= px[0] * 1.2: return None, None    # only if up 20%+ after 10 min
    return i, _exit(px, i, sl=-0.3, t=t)
def dip_buy_30m(t, px):
    i = np.searchsorted(t, 30.0)
    if i >= len(px) or px[i] >= px[0] * 0.5: return None, None    # only if down 50%+ after 30 min
    return i, _exit(px, i, tp=0.5, t=t)

STRATEGIES = {"Buy at graduation, hold 90 min": buy_and_hold,
              "Buy at graduation, +100% take-profit / -50% stop": take_profit_2x_stop_50,
              "Momentum: buy at 10 min if +20%, -30% stop": momentum_10m,
              "Dip buy: buy at 30 min if -50%, +50% take-profit": dip_buy_30m}

def run_strategy(paths, fn, cost=COST_PER_SIDE):
    out = {}
    for mint, g in paths.groupby("mint", sort=False):
        t = g.t_min.to_numpy(); px = g.px.to_numpy()
        i, r = fn(t, px)
        if i is None: continue
        out[mint] = (1 + r) * (1 - cost) ** 2 - 1
    return pd.Series(out, name="ret")

def universes(today):
    """today: CoinGecko snapshot indexed by mint. Returns name -> set of mints."""
    alive = today[(today.reserve_usd.fillna(0) >= 10_000)].index
    listed = today[today.coingecko_coin_id.fillna("") != ""].index
    traded = today[today.vol24h_usd.fillna(0) > 0].index
    return {"Every graduated token (no bias)": None,
            "Only tokens still trading today (24h volume > 0)": set(traded),
            "Only tokens with $10k+ liquidity today": set(alive),
            "Only tokens CoinGecko lists as coins today": set(listed)}

def stats(r):
    if len(r) == 0: return dict(n=0)
    return dict(n=int(len(r)), mean=float(r.mean()), median=float(r.median()), win=float((r > 0).mean()),
                total_100usd=float(100 * (1 + r).prod() ** (1 / len(r)) - 100))

def bias_table(paths, today):
    rows = []
    for sname, fn in STRATEGIES.items():
        r = run_strategy(paths, fn)
        for uname, u in universes(today).items():
            rr = r if u is None else r[r.index.isin(u)]
            rows.append(dict(strategy=sname, universe=uname, **stats(rr)))
    return pd.DataFrame(rows)
