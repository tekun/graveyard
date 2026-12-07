"""Build the data file for the in-browser Strategy Lab (docs/lab.html).

Every graduated token becomes 91 one-minute bars (bar m = price path up to minute m, m = 0..90):
close, low and high, stored as int16 of 1000*ln(price / graduation price).
Plus one flag byte per token for the "today" universes (CoinGecko snapshot).
The page re-runs any entry/exit rule on all tokens and on each survivor subset,
so anyone can see how much the "only tokens that exist today" mistake inflates their idea.
"""
import json, os
import numpy as np, pandas as pd
from . import engine as e

N_MIN = 91
FLAG_TRADED, FLAG_LIQ10K, FLAG_LISTED = 1, 2, 4


def bars(t, px):
    keep = t <= N_MIN - 1          # same horizon as engine.py (ticks up to minute 90)
    t, px = t[keep], px[keep]
    lp = np.log(px / px[0])
    k = np.ceil(t).astype(int)     # bar m = everything up to and including minute m
    close = np.empty(N_MIN); low = np.empty(N_MIN); high = np.empty(N_MIN)
    last = 0.0
    for m in range(N_MIN):
        sel = lp[k == m]
        if len(sel):
            low[m] = min(sel.min(), last); high[m] = max(sel.max(), last); last = sel[-1]
        else:  # no trade in this minute: price stays where it was
            low[m] = high[m] = last
        close[m] = last
    q = lambda a: np.clip(np.round(a * 1000), -32767, 32767).astype("<i2")
    return q(close), q(low), q(high)


def build(snapshot="data/today_snapshot.csv.gz", out="docs/data"):
    p, tok = e.load(); today = pd.read_csv(snapshot).set_index("mint")
    u = e.universes(today)
    traded, liq, listed = (u[k] for k in list(u)[1:])
    mints, C, L, H, F, T0 = [], [], [], [], [], []
    first = tok.set_index("mint").first_ts
    for mint, g in p.groupby("mint", sort=False):
        c, l, h = bars(g.t_min.to_numpy(), g.px.to_numpy())
        C.append(c); L.append(l); H.append(h); mints.append(mint)
        F.append((FLAG_TRADED if mint in traded else 0) | (FLAG_LIQ10K if mint in liq else 0) | (FLAG_LISTED if mint in listed else 0))
        T0.append(int(first.get(mint, 0)))
    n = len(mints)
    os.makedirs(out, exist_ok=True)
    with open(f"{out}/lab.bin", "wb") as f:
        np.stack(C).tofile(f); np.stack(L).tofile(f); np.stack(H).tofile(f)
        np.array(F, dtype="u1").tofile(f)
    order = np.argsort(T0)
    meta = dict(n=n, minutes=N_MIN, scale=1000, layout="int16 close[n*91], low[n*91], high[n*91]; uint8 flags[n]",
                flags=dict(traded=FLAG_TRADED, liq10k=FLAG_LIQ10K, listed=FLAG_LISTED),
                half=[int(i) for i in order[n // 2:]],  # tokens in the later half (for an out-of-sample check)
                fetched=str(today.fetched_utc.dropna().max())[:10],
                first=int(min(T0)), last=int(max(T0)))
    json.dump(meta, open(f"{out}/lab_meta.json", "w"))
    print(f"lab: {n} tokens, {os.path.getsize(out + '/lab.bin') / 1e6:.2f} MB")
