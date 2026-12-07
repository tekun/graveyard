"""Export the recorder database into the public dataset: every graduated token, dead or alive.
paths.parquet: mint, t_min (minutes since first observation), px (USD), liq (USD)
tokens.parquet: mint, symbol, launchpad, grad_ts, first_ts, liq0, holders, dev_pct"""
import sqlite3, sys, pandas as pd
def run(db):
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    t = pd.read_sql("select mint, ts, px, liq from tick where px > 0 order by mint, ts", c)
    first = t.groupby("mint").ts.transform("min")
    t["t_min"] = ((t.ts - first) / 60).astype("float32")
    t[["mint", "t_min", "px", "liq"]].to_parquet("data/paths.parquet", compression="zstd", index=False)
    tok = pd.read_sql("select mint, symbol, launchpad, grad_ts, liq as liq_detect, holders, dev_pct from token", c)
    f0 = t.groupby("mint").ts.min().rename("first_ts")
    tok = tok.merge(f0, left_on="mint", right_index=True, how="inner")
    tok.to_parquet("data/tokens.parquet", compression="zstd", index=False)
    print(len(tok), "tokens,", len(t), "ticks")
if __name__ == "__main__": run(sys.argv[1])
