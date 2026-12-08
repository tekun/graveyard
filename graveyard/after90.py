"""After minute 90: what happened to the tokens once our own recorder stopped watching?

For every token CoinGecko lists as a coin today ("survivors", the +314 % universe) and for a random
sample of the other graduated tokens (stratified by graduation week), the CoinGecko on-chain API gives:
  /networks/solana/tokens/{mint}/pools              -> the PumpSwap pool the token graduated into,
                                                       its liquidity, 24 h volume and today's price
  /networks/solana/pools/{pool}/ohlcv/day           -> daily candles from launch to today (token=mint, USD)
  /networks/solana/pools/{SOL-USDC pool}/ohlcv/hour -> SOL/USD by the hour (2 calls)
One call per token per endpoint (<= 150 each), ~6.5 s apart (the free public quota is shared), cached
forever in cache/graveyard.db.

Our recorder stores prices in SOL per token. The minute-90 price is converted to USD with the SOL/USD
hourly close at that moment (checked: CoinGecko's first daily open / our first tick / SOL-USD has median 0.98).
Hold return = USD price at day 7 / day 30 / today divided by the USD price at minute 90, minus 1.
Day-k price = close of the daily candle containing launch + k days (carried forward over days without trades).
No trading costs are applied here: this is where the price went, not a strategy.
"""
import gzip, csv, time
import numpy as np, pandas as pd
from .api import CoinGecko, fnum
from . import engine as e

N_TOTAL = 150          # max calls per endpoint
SEED = 90
OUT = "data/after90.csv.gz"
FIELDS = ["mint", "group", "pool", "dex", "pool_created", "grad_ts", "px90_sol", "sol_usd_m90", "sol_usd_today", "px90", "px_d7", "px_d30", "px_today",
          "days_since", "candles", "liq_today_usd", "vol24h_usd", "fetched_utc"]


def pick_sample(tok, today, n_total=N_TOTAL, seed=SEED):
    listed = set(today[today.coingecko_coin_id.fillna("") != ""].index) & set(tok.mint)
    rest = tok[~tok.mint.isin(listed)].copy()
    k = n_total - len(listed)
    rest["week"] = pd.to_datetime(rest.first_ts, unit="s").dt.isocalendar().week.astype(int)
    rng = np.random.default_rng(seed)
    # proportional allocation per graduation week (largest remainder), then random draw inside each week
    sizes = rest.week.value_counts().sort_index()
    raw = sizes / sizes.sum() * k; alloc = np.floor(raw).astype(int)
    for w in (raw - alloc).sort_values(ascending=False).index[: k - alloc.sum()]: alloc[w] += 1
    sample = []
    for w, a in alloc.items():
        m = rest[rest.week == w].mint.to_numpy(); sample += list(rng.choice(m, size=min(a, len(m)), replace=False))
    return sorted(listed), sorted(sample)


def choose_pool(body, mint, grad_ts):
    """The PumpSwap pool created closest to graduation; else the top non-bonding-curve pool."""
    best = None
    for p in (body or {}).get("data", []):
        a = p.get("attributes", {}); r = p.get("relationships", {})
        dex = ((r.get("dex") or {}).get("data") or {}).get("id", "")
        if dex == "pump-fun": continue
        base = ((r.get("base_token") or {}).get("data") or {}).get("id", "")
        price = fnum(a.get("base_token_price_usd") if base == "solana_" + mint else a.get("quote_token_price_usd"))
        try: created = pd.Timestamp(a.get("pool_created_at")).timestamp()
        except Exception: created = None
        gap = abs(created - grad_ts) if (created and grad_ts and dex == "pumpswap") else 1e12
        cand = (gap, dict(pool=a.get("address"), dex=dex, pool_created=a.get("pool_created_at"), px_today=price,
                         liq_today_usd=fnum(a.get("reserve_in_usd")), vol24h_usd=fnum((a.get("volume_usd") or {}).get("h24"))))
        if best is None or cand[0] < best[0]: best = cand
    return best[1] if best else None


def px_at(candles, ts):
    """Close of the last daily candle starting at or before ts (carried forward), None if none yet."""
    c = [x for x in candles if x[0] <= ts]
    return c[-1][4] if c else None


def patient(call, rounds=4, pause=90):
    """Retry a cached API call after a long pause if the client gave up (429 storms on the public API)."""
    for k in range(rounds):
        body = call()
        if body is not None: return body
        if k < rounds - 1: print(f"  gave up, pausing {pause}s", flush=True); time.sleep(pause)
    return None


SOL = "So11111111111111111111111111111111111111112"
SOL_USDC_POOL = "Czfq3xZZDmsdGdUyrNLtRhGc47cXcZtLG4crryfu44zE"   # SOL / USDC, deepest USDC pool on GeckoTerminal


def sol_usd_hourly(cg, start_ts, end_ts):
    """SOL/USD hourly closes covering [start_ts, end_ts], 1000 candles per call."""
    cs, before = [], int(end_ts) + 3600
    while True:
        b = patient(lambda: cg.get(f"/networks/solana/pools/{SOL_USDC_POOL}/ohlcv/hour",
                                   {"aggregate": 1, "limit": 1000, "currency": "usd", "token": SOL,
                                    "before_timestamp": before}, ttl=None))
        got = ((b or {}).get("data") or {}).get("attributes", {}).get("ohlcv_list", []) or []
        cs += got
        if not got or min(c[0] for c in got) <= start_ts: break
        before = min(c[0] for c in got)
    return pd.Series({c[0]: c[4] for c in cs}).sort_index()


def fetch(snapshot="data/today_snapshot.csv.gz", out=OUT):
    p, tok = e.load(); today = pd.read_csv(snapshot).set_index("mint")
    listed, sample = pick_sample(tok, today)
    t = tok.set_index("mint")
    last = p[p.t_min <= e.HORIZON].groupby("mint").agg(px=("px", "last"), t=("t_min", "last"))
    cg = CoinGecko(cache_path="cache/graveyard.db", min_interval=6.5); rows = []; now = time.time()  # ~9 calls/min: shared public quota
    sol = sol_usd_hourly(cg, tok.first_ts.min() - 3600, 1797300000 if now < 1797300000 else now)
    todo = [(m, "listed") for m in listed] + [(m, "sample") for m in sample]
    for i, (m, grp) in enumerate(todo):
        g0 = t.at[m, "grad_ts"]; grad = float(g0) if pd.notna(g0) else float(t.at[m, "first_ts"])
        ts90 = float(t.at[m, "first_ts"]) + 60 * float(last.t.get(m, 0)); sol90 = sol[sol.index <= ts90]
        sol90 = float(sol90.iloc[-1]) if len(sol90) else np.nan; px_sol = float(last.px.get(m, np.nan))
        row = dict(mint=m, group=grp, grad_ts=int(grad), px90_sol=px_sol, sol_usd_m90=sol90, px90=px_sol * sol90, sol_usd_today=float(sol.iloc[-1]),
                   fetched_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                   days_since=round((now - grad) / 86400, 1))
        pool = choose_pool(patient(lambda: cg.token_pools(m, ttl=None)), m, grad)
        if pool:
            row.update(pool)
            body = patient(lambda: cg.get(f"/networks/solana/pools/{pool['pool']}/ohlcv/day",
                          {"aggregate": 1, "limit": 1000, "currency": "usd", "token": m}, ttl=None))
            cs = sorted(((body or {}).get("data") or {}).get("attributes", {}).get("ohlcv_list", []) or [])
            row["candles"] = len(cs)
            if cs:
                row["px_d7"] = px_at(cs, grad + 7 * 86400) if now - grad >= 7 * 86400 else None
                row["px_d30"] = px_at(cs, grad + 30 * 86400) if now - grad >= 30 * 86400 else None
                if row.get("px_today") is None: row["px_today"] = cs[-1][4]
        rows.append(row)
        if i % 10 == 0: print(f"{i + 1}/{len(todo)} calls={cg.calls}", flush=True)
    with gzip.open(out, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader()
        for r in rows: w.writerow({k: ("" if r.get(k) is None or (isinstance(r.get(k), float) and np.isnan(r[k])) else r[k]) for k in FIELDS})
    print("wrote", out, len(rows), "rows,", cg.calls, "API calls")


def summary(path=OUT):
    """Per group: n, median / mean hold return from minute 90 to day 7, day 30, today; share losing >=90 %."""
    d = pd.read_csv(path)
    res = {}
    for g, x in d.groupby("group"):
        r = {"n": int(len(x)), "with_pool": int(x.pool.notna().sum()), "with_candles": int((x.candles.fillna(0) > 0).sum())}
        for h in ("d7", "d30", "today"):
            ret = (x[f"px_{h}"] / x.px90 - 1).dropna()
            r[h] = dict(n=int(len(ret)), median=float(ret.median()) if len(ret) else None,
                        mean=float(ret.mean()) if len(ret) else None,
                        lost90=float((ret <= -0.9).mean()) if len(ret) else None,
                        up=float((ret > 0).mean()) if len(ret) else None)
        r["liq_today_median"] = float(x.liq_today_usd.median()) if x.liq_today_usd.notna().any() else None
        r["sol_today_median"] = float((x.sol_usd_today / x.sol_usd_m90 - 1).median())  # SOL itself over the same span
        r["vol24h_zero"] = float((x.vol24h_usd.fillna(0) <= 0).mean())
        res[g] = r
    res["fetched"] = str(d.fetched_utc.max())[:10]
    return res


if __name__ == "__main__":
    import json; print(json.dumps(summary(), indent=1))
