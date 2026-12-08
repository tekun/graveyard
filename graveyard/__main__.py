"""graveyard CLI
  python -m graveyard table [--snapshot data/today_snapshot.csv.gz]   survivorship-bias table for the built-in strategies
  python -m graveyard split                                         same, split by graduation date (first half vs second half)
  python -m graveyard page                                          write docs/index.html + docs/data/bias.json
  python -m graveyard lab                                           write docs/data/lab.bin + lab_meta.json for docs/lab.html
  python -m graveyard after90                                       CoinGecko pools + daily OHLCV after minute 90 (~300 calls)
  python -m graveyard snapshot <recorder.db>                        re-measure every token with CoinGecko today
"""
import argparse, json, os, sys
import pandas as pd
from . import engine as e

def today_snapshot(path):
    s = pd.read_csv(path).set_index("mint")
    return s

def cmd_table(a):
    p, tok = e.load(); t = e.bias_table(p, today_snapshot(a.snapshot))
    print(t[["strategy", "universe", "n", "mean", "median", "win"]].to_string(index=False, float_format=lambda x: f"{x:+.1%}"))
    return t

def cmd_split(a):
    p, tok = e.load(); s = today_snapshot(a.snapshot)
    cut = tok.first_ts.median(); res = []
    for name, mints in (("first half", tok[tok.first_ts <= cut].mint), ("second half", tok[tok.first_ts > cut].mint)):
        t = e.bias_table(p[p.mint.isin(set(mints))], s); t.insert(0, "period", name); res.append(t)
    t = pd.concat(res)
    print(f"split at {pd.to_datetime(cut, unit='s'):%Y-%m-%d %H:%M} UTC")
    print(t[["period", "strategy", "universe", "n", "mean", "win"]].to_string(index=False, float_format=lambda x: f"{x:+.1%}"))
    return t

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["table", "split", "page", "snapshot", "lab", "after90"]); ap.add_argument("db", nargs="?")
    ap.add_argument("--snapshot", default="data/today_snapshot.csv.gz")
    a = ap.parse_args()
    if a.cmd == "table": cmd_table(a)
    elif a.cmd == "split": cmd_split(a)
    elif a.cmd == "snapshot":
        from .snapshot import run; run(a.db)
    elif a.cmd == "after90":
        from .after90 import fetch; fetch(a.snapshot)
    elif a.cmd == "lab":
        from .lab import build; build(a.snapshot)
    elif a.cmd == "page":
        from .page import build; build(a.snapshot)
if __name__ == "__main__": main()
