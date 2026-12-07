"""Graveyard demo video: PIL slides + edge-tts narration (en-US, disclosed) + ffmpeg. -> graveyard_demo.mp4 + .en.srt"""
import asyncio, json, os, subprocess
import edge_tts, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
FF = imageio_ffmpeg.get_ffmpeg_exe(); W, H = 1920, 1080
F = r"C:\Windows\Fonts"
SANS = lambda s: ImageFont.truetype(os.path.join(F, "DejaVuSans.ttf"), s)
BOLD = lambda s: ImageFont.truetype(os.path.join(F, "DejaVuSans-Bold.ttf"), s)
MONO = ImageFont.truetype(os.path.join(F, "consola.ttf"), 22)
BG, FG, GREY, RED, GRN, BLUE = (15, 17, 21), (232, 230, 227), (150, 146, 140), (255, 122, 107), (111, 211, 154), (138, 180, 255)
B = {(r["strategy"], r["universe"]): r for r in json.load(open(os.path.join(ROOT, "docs", "data", "bias.json")))}
S = list(dict.fromkeys(k[0] for k in B)); ALL = "Every graduated token (no bias)"; LST = "Only tokens CoinGecko lists as coins today"
def pc(x): return f"{x:+.0%}".replace("-", "−")
def canvas(title=None):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    if title: d.text((100, 70), title, font=BOLD(54), fill=FG)
    d.text((100, H - 70), "Graveyard  ·  tekun.github.io/graveyard  ·  data: CoinGecko API  ·  not financial advice", font=SANS(24), fill=GREY)
    return im, d
def s_hook():
    im, d = canvas(); a, b = B[(S[0], LST)], B[(S[0], ALL)]
    d.text((100, 120), "Buy at graduation, sell 90 minutes later", font=BOLD(56), fill=FG)
    d.text((100, 300), pc(a["mean"]), font=BOLD(180), fill=GRN); d.text((110, 560), f"tested on the {a['n']} tokens CoinGecko lists today", font=SANS(38), fill=GREY)
    d.text((1060, 300), pc(b["mean"]), font=BOLD(180), fill=RED); d.text((1070, 560), f"tested on all {b['n']:,} graduated tokens", font=SANS(38), fill=GREY)
    d.text((100, 760), "Same rule. Same costs. Same days.", font=BOLD(52), fill=FG); return im
def s_trap():
    im, d = canvas("The trap: dead tokens vanish from the data"); n, k = B[(S[0], ALL)]["n"], B[(S[0], LST)]["n"]
    d.rectangle((100, 330, 1820, 430), fill=(60, 40, 40)); d.rectangle((100, 330, 100 + int(1720 * k / n), 430), fill=GRN)
    d.text((100, 250), f"{n:,} pump.fun tokens graduated (mid-Oct – early Dec 2026)", font=SANS(40), fill=FG)
    d.text((100, 470), f"{k} are listed as coins on CoinGecko today  =  {k/n:.1%}", font=BOLD(44), fill=GRN)
    d.text((100, 620), "A backtest that starts from \"tokens that exist today\"\nonly ever sees the winners.", font=SANS(46), fill=FG, spacing=16); return im
def s_built():
    im, d = canvas("What Graveyard keeps")
    for i, t in enumerate(["Our own recorder: every token at graduation, dead or alive", "Price every few seconds for 90 minutes  →  1.57 million points",
                           "CoinGecko on-chain API  /networks/solana/tokens/multi  (30 per call)", "→ price, liquidity, 24h volume, coin listing — today",
                           "Open data (parquet) + open engine + live page"]):
        d.text((120, 230 + i * 120), "•  " + t, font=SANS(44), fill=FG if not t.startswith("→") else BLUE)
    return im
def s_results():
    im, d = canvas("Four strategies: all tokens vs. survivors only"); y = 220
    d.text((100, y), "strategy", font=BOLD(34), fill=GREY); d.text((1180, y), "all tokens", font=BOLD(34), fill=GREY); d.text((1520, y), "listed today", font=BOLD(34), fill=GREY)
    names = ["Buy at graduation, hold 90 min", "Take-profit 2x / stop −50%", "Momentum after 10 min, stop −30%", "Dip buy after 30 min, TP +50%"]
    for i, s in enumerate(S):
        a, b = B[(s, ALL)], B[(s, LST)]; yy = 320 + i * 150
        d.text((100, yy), names[i], font=SANS(42), fill=FG)
        d.text((1180, yy), pc(a["mean"]), font=BOLD(56), fill=RED if a["mean"] < 0 else GRN); d.text((1520, yy), pc(b["mean"]), font=BOLD(56), fill=GRN if b["mean"] > 0 else RED)
        d.text((1180, yy + 66), f"n={a['n']:,}", font=SANS(26), fill=GREY); d.text((1520, yy + 66), f"n={b['n']}", font=SANS(26), fill=GREY)
    d.text((100, 940), "Average per trade after 2% cost per side. Both halves of the period show the same pattern.", font=SANS(30), fill=GREY); return im
def s_term():
    im, d = canvas("$ python -m graveyard table")
    d.rectangle((80, 170, 1840, 960), fill=(24, 27, 33))
    lines = open(os.path.join(HERE, "table_out.txt"), encoding="utf8").read().splitlines()[:17]
    for i, l in enumerate(lines): d.text((110, 200 + i * 44), l[:118], font=MONO, fill=FG)
    return im
def s_close():
    im, d = canvas(); d.text((100, 300), "If a launch-token strategy only works\non tokens that still exist, it doesn't work.", font=BOLD(64), fill=FG, spacing=20)
    d.text((100, 620), "tekun.github.io/graveyard", font=BOLD(70), fill=BLUE); d.text((100, 730), "github.com/tekun/graveyard  ·  open data + code", font=SANS(40), fill=GREY); return im
a0, b0 = B[(S[0], LST)], B[(S[0], ALL)]
SEG = [(s_hook, f"Here is one strategy for Solana launch tokens: buy the moment a token graduates from pump dot fun, and sell ninety minutes later. Backtest it, and you get plus {a0['mean']*100:.0f} percent per trade. Run it on every token, and you lose {abs(b0['mean'])*100:.0f} percent. Same rule. Same days. This video is about the difference."),
       (s_trap, f"Most backtests start from tokens you can still look up. On pump dot fun, almost every token dies within hours, so it never makes it into that list. Of {b0['n']:,} tokens that graduated between mid-October and early December, only {a0['n']} are listed as coins on CoinGecko today. Testing on them is testing on the winners."),
       (s_built, "Graveyard keeps the dead. Our own recorder captured every token at graduation, with its price every few seconds for the next ninety minutes. That is one and a half million price points. Then the CoinGecko on-chain API, tokens multi, thirty tokens per call, tells us where each token is today: price, liquidity, volume, and whether it has a coin listing."),
       (s_results, "Four simple strategies. Buy and hold, take-profit and stop, momentum, and buying the dip. Every one of them loses money on the full set of tokens. Every one of them looks like a winner when you only test the survivors. We split the period into two halves, and the pattern holds in both."),
       (s_term, "It is open source. Add your own rule as one Python function, run one command, and you get both numbers side by side: what your backtest says, and what the market actually did."),
       (s_close, "If your launch-token strategy only works on tokens that still exist, it does not work. Graveyard, at tekun dot github dot io slash graveyard. Data from CoinGecko. Not financial advice.")]
async def tts(text, path): await edge_tts.Communicate(text, "en-US-AndrewNeural", rate="+4%").save(path)
def dur(p):
    r = subprocess.run([FF, "-i", p], capture_output=True, text=True); import re
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr).groups(); return int(h) * 3600 + int(m) * 60 + float(s)
def srt_t(x): return f"{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{int((x%1)*1000):03d}"
os.makedirs(os.path.join(HERE, "work"), exist_ok=True); parts, srt, t = [], [], 0.0
for i, (fn, text) in enumerate(SEG):
    img = os.path.join(HERE, "work", f"s{i}.png"); mp3 = os.path.join(HERE, "work", f"s{i}.mp3"); mp4 = os.path.join(HERE, "work", f"s{i}.mp4")
    fn().save(img); asyncio.run(tts(text, mp3)); d = dur(mp3) + 0.6
    subprocess.run([FF, "-y", "-loop", "1", "-i", img, "-i", mp3, "-af", "apad", "-t", f"{d:.2f}", "-r", "30", "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-b:a", "160k", mp4], check=True, capture_output=True)
    parts.append(mp4); srt.append(f"{i+1}\n{srt_t(t)} --> {srt_t(t+d-0.3)}\n{text}\n"); t += d
lst = os.path.join(HERE, "work", "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run([FF, "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(HERE, "graveyard_demo.mp4")], check=True, capture_output=True)
open(os.path.join(HERE, "graveyard_demo.en.srt"), "w", encoding="utf8").write("\n".join(srt)); print(f"done {t:.1f}s")
