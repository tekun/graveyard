"""Static page: docs/index.html (no JS framework, no tracking) + docs/data/bias.json."""
import html, json, os, time
import pandas as pd
from . import engine as e

CSS = """body{font:16px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;margin:0;background:#0f1115;color:#e8e6e3}
main{max-width:920px;margin:0 auto;padding:32px 20px}h1{font-size:30px;margin:0 0 6px}h2{margin-top:40px;font-size:21px}
.sub{color:#a7a39d}.big{display:flex;gap:16px;flex-wrap:wrap;margin:24px 0}.card{flex:1;min-width:240px;background:#181b21;border:1px solid #2a2e36;border-radius:10px;padding:18px}
.card .v{font-size:40px;font-weight:700}.neg{color:#ff7a6b}.pos{color:#6fd39a}.lbl{color:#a7a39d;font-size:14px}
table{border-collapse:collapse;width:100%;margin:12px 0 4px;font-size:14px}td,th{padding:7px 8px;border-bottom:1px solid #2a2e36;text-align:right}td:first-child,th:first-child{text-align:left}
.bar{height:10px;border-radius:3px;display:inline-block;vertical-align:middle}code{background:#181b21;padding:1px 5px;border-radius:4px}a{color:#8ab4ff}.note{font-size:13px;color:#a7a39d}"""

def pct(x): return f"{x:+.1%}"

def build(snapshot="data/today_snapshot.csv.gz", out="docs"):
    p, tok = e.load(); today = pd.read_csv(snapshot).set_index("mint")
    t = e.bias_table(p, today)
    os.makedirs(f"{out}/data", exist_ok=True)
    t.to_json(f"{out}/data/bias.json", orient="records", indent=1)
    fetched = str(today.fetched_utc.dropna().max())[:10]
    first = pd.to_datetime(tok.first_ts.min(), unit="s").strftime("%d %b %Y"); last = pd.to_datetime(tok.first_ts.max(), unit="s").strftime("%d %b %Y")
    h = t[t.strategy == list(e.STRATEGIES)[0]].set_index("universe")
    nob = h.loc["Every graduated token (no bias)"]; bias = h.loc["Only tokens CoinGecko lists as coins today"]
    alive_share = bias.n / nob.n
    secs = []
    for s, g in t.groupby("strategy", sort=False):
        mx = max(abs(g["mean"]).max(), 0.01); rows = []
        for _, r in g.iterrows():
            w = int(120 * min(abs(r["mean"]) / mx, 1)); col = "#6fd39a" if r["mean"] > 0 else "#ff7a6b"
            rows.append(f"<tr><td>{html.escape(r.universe)}</td><td>{r.n:,}</td><td class={'pos' if r['mean']>0 else 'neg'}>{pct(r['mean'])}</td>"
                        f"<td>{pct(r['median'])}</td><td>{r.win:.0%}</td><td style='text-align:left'><span class=bar style='width:{w}px;background:{col}'></span></td></tr>")
        secs.append(f"<h3>{html.escape(s)}</h3><table><tr><th>Tested on</th><th>tokens</th><th>avg trade</th><th>median</th><th>win rate</th><th></th></tr>{''.join(rows)}</table>")
    doc = f"""<!DOCTYPE html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Graveyard: the survivorship-bias meter for Solana launch tokens</title><style>{CSS}</style></head><body><main>
<h1>Graveyard</h1><p class=sub>Backtests of Solana launchpad tokens look great because the dead ones are missing. This dataset keeps them.</p>
<div class=big><div class=card><div class=lbl>Buy at graduation, sell 90 min later: every token</div><div class="v neg">{pct(nob['mean'])}</div><div class=lbl>{nob.n:,} tokens · {nob.win:.0%} winners</div></div>
<div class=card><div class=lbl>Same strategy, tested only on tokens CoinGecko lists today</div><div class="v pos">{pct(bias['mean'])}</div><div class=lbl>{bias.n:,} tokens · {bias.win:.0%} winners</div></div></div>
<p>Same rule, same costs, same days. The only difference is which tokens are in the test. {bias.n:,} of {nob.n:,} graduated tokens ({alive_share:.1%}) made it onto CoinGecko's coin list.
Any backtest that starts from "tokens that exist today" is testing the {alive_share:.1%}, and its sign flips.</p>
<p><a href="lab.html" style="display:inline-block;background:#8ab4ff;color:#0f1115;padding:9px 14px;border-radius:7px;font-weight:600;text-decoration:none">Open the Strategy Lab →</a> <span class=note>Write your own entry/exit rule and run it on all {nob.n:,} tokens and on the survivors, in your browser.</span></p>
<h2>Four strategies, four test universes</h2><p class=note>Average return per trade after {e.COST_PER_SIDE:.0%} cost per side. Stops and take-profits are assumed to fill at the level (optimistic on thin pools).</p>
{''.join(secs)}
<h2>Data</h2><p>{nob.n:,} pump.fun tokens recorded by our own collector at graduation ({first} – {last}), with price every few seconds for the first 90 minutes: <code>data/paths.parquet</code>, <code>data/tokens.parquet</code>.
"Today" status from CoinGecko on-chain API <code>/networks/solana/tokens/multi</code> (30 tokens per call), fetched {fetched}. Everything is reproducible with <code>python -m graveyard table</code>.</p>
<h2>Not financial advice</h2><p class=note>This is a measurement of a testing mistake, not a trading strategy. None of the strategies above made money on the full set of tokens.</p>
<p class=note>Source: <a href="https://github.com/tekun/graveyard">github.com/tekun/graveyard</a> · Data: CoinGecko API · Built {time.strftime('%d %b %Y')}</p></main></body></html>"""
    open(f"{out}/index.html", "w", encoding="utf8").write(doc); print("wrote", out)
