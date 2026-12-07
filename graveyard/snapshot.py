"""Where is every graduated token today? One CoinGecko /tokens/multi call per 30 mints."""
import csv, gzip, sqlite3, sys, time
from .api import CoinGecko, fnum
FIELDS = ["mint","fetched_utc","found","price_usd","fdv_usd","market_cap_usd","reserve_usd","vol24h_usd","coingecko_coin_id"]
def mints_from_db(db):
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    return [m for (m,) in c.execute("select distinct mint from tick order by mint")]
def run(db, out="data/today_snapshot.csv.gz", batch=30):
    cg = CoinGecko(cache_path="cache/graveyard.db"); ms = mints_from_db(db); rows = []
    for i in range(0, len(ms), batch):
        chunk = ms[i:i+batch]; body = cg.tokens_multi(chunk, ttl=12*3600)
        if body is None: time.sleep(60); body = cg.tokens_multi(chunk, ttl=12*3600)
        stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()); got = {}
        for d in (body or {}).get("data", []):
            a = d.get("attributes", {})
            got[a.get("address")] = dict(found=1, price_usd=fnum(a.get("price_usd")), fdv_usd=fnum(a.get("fdv_usd")),
                market_cap_usd=fnum(a.get("market_cap_usd")), reserve_usd=fnum(a.get("total_reserve_in_usd")),
                vol24h_usd=fnum((a.get("volume_usd") or {}).get("h24")), coingecko_coin_id=a.get("coingecko_coin_id") or "")
        for m in chunk:
            r = {"mint": m, "fetched_utc": stamp, "found": 0}; r.update(got.get(m, {})); rows.append(r)
        if (i // batch) % 20 == 0: print(f"{i+len(chunk)}/{len(ms)} calls={cg.calls}", flush=True)
    with gzip.open(out, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader()
        for r in rows: w.writerow({k: ("" if r.get(k) is None else r[k]) for k in FIELDS})
    print("wrote", out, len(rows), "found", sum(r["found"] for r in rows))
if __name__ == "__main__": run(sys.argv[1])
