import csv, os, json

BASE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.join(os.path.dirname(BASE), "backtest", "artifacts")


def load(name):
    with open(os.path.join(RUN, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


eq = load("equity.csv")
dates = [r["timestamp"] for r in eq]
equity = [float(r["equity"]) for r in eq]
bench = [float(r["benchmark_equity"]) for r in eq]
trades = load("trades.csv")
ohlcv = load("ohlcv_2330.TW.csv")
close = {r["trade_date"]: float(r["close"]) for r in ohlcv}

# ---- 圖 1：權益曲線 vs 買進持有 ----
svg_w, svg_h, pad_l, pad_r, pad_t, pad_b = 900, 380, 70, 110, 30, 45
n = len(dates)
allv = equity + bench
vmin, vmax = min(allv), max(allv)
vmin = min(vmin, 5_000_000) * 0.98
vmax *= 1.02


def x(i):
    return pad_l + (svg_w - pad_l - pad_r) * i / (n - 1)


def y(v):
    return pad_t + (svg_h - pad_t - pad_b) * (1 - (v - vmin) / (vmax - vmin))


def path(vals):
    return "M " + " L ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(vals))


def yticks():
    out = []
    for k in range(5):
        v = vmin + (vmax - vmin) * k / 4
        out.append(f'<line x1="{pad_l}" y1="{y(v):.1f}" x2="{svg_w - pad_r}" y2="{y(v):.1f}" stroke="#eceff3"/>'
                   f'<text x="{pad_l - 10}" y="{y(v) + 4:.1f}" text-anchor="end" font-size="11" fill="#8a94a6">{v/1e6:.2f}M</text>')
    return "".join(out)


def xticks(step=6):
    out = []
    for i in range(0, n, step):
        out.append(f'<text x="{x(i):.1f}" y="{svg_h - pad_b + 18}" text-anchor="middle" font-size="11" fill="#8a94a6">{dates[i][:7]}</text>')
    return "".join(out)


entry_idx = next(i for i, d in enumerate(dates) if d == trades[0]["timestamp"])
entry_x, entry_y = x(entry_idx), y(equity[entry_idx])

chart1 = f'''<svg viewBox="0 0 {svg_w} {svg_h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="權益曲線">
{yticks()}{xticks()}
<path d="{path(bench)}" fill="none" stroke="#b9c2cf" stroke-width="2" stroke-dasharray="5 4"/>
<path d="{path(equity)}" fill="none" stroke="#1f6feb" stroke-width="2.5"/>
<circle cx="{entry_x:.1f}" cy="{entry_y:.1f}" r="5" fill="#e8590c"/>
<text x="{entry_x + 10:.1f}" y="{entry_y + 18:.1f}" font-size="12" fill="#e8590c">進場 2025-05-23</text>
<text x="{svg_w - pad_r + 8}" y="{y(equity[-1]):.1f}" font-size="11" fill="#1f6feb">策略</text>
<text x="{svg_w - pad_r + 8}" y="{y(bench[-1]) + 14:.1f}" font-size="11" fill="#8a94a6">買進持有</text>
</svg>'''

# ---- 圖 2：價格與均線 ----
def ma(vals, k):
    out = []
    for i in range(len(vals)):
        if i + 1 < k:
            out.append(None)
        else:
            out.append(sum(vals[i + 1 - k:i + 1]) / k)
    return out

pdates = [r["trade_date"] for r in ohlcv]
pclose = [float(r["close"]) for r in ohlcv]
m20, m60 = ma(pclose, 20), ma(pclose, 60)
pn = len(pdates)
w2, h2, pl, pr, pt, pb = 900, 340, 70, 20, 30, 45
pmin = min(pclose) * 0.97
pmax = max(pclose) * 1.03


def x2(i):
    return pl + (w2 - pl - pr) * i / (pn - 1)


def y2(v):
    return pt + (h2 - pt - pb) * (1 - (v - pmin) / (pmax - pmin))


def path2(vals):
    pts = [(x2(i), y2(v)) for i, v in enumerate(vals) if v is not None]
    if not pts:
        return ""
    return "M " + " L ".join(f"{a:.1f},{b:.1f}" for a, b in pts)


def yt2():
    out = []
    for k in range(5):
        v = pmin + (pmax - pmin) * k / 4
        out.append(f'<line x1="{pl}" y1="{y2(v):.1f}" x2="{w2 - pr}" y2="{y2(v):.1f}" stroke="#eceff3"/>'
                   f'<text x="{pl - 10}" y="{y2(v) + 4:.1f}" text-anchor="end" font-size="11" fill="#8a94a6">{v:.0f}</text>')
    return "".join(out)


def xt2():
    out = []
    for i in range(0, pn, 30):
        out.append(f'<text x="{x2(i):.1f}" y="{h2 - pb + 18}" text-anchor="middle" font-size="11" fill="#8a94a6">{pdates[i][:7]}</text>')
    return "".join(out)


markers = []
for t in trades:
    i = pdates.index(t["timestamp"])
    markers.append(f'<circle cx="{x2(i):.1f}" cy="{y2(float(t["price"])):.1f}" r="6" fill="{"#1a7f37" if t["side"] == "buy" else "#c92a2a"}"/>'
                   f'<text x="{x2(i) - 8:.1f}" y="{y2(float(t["price"])) - 12:.1f}" font-size="12" fill="{"#1a7f37" if t["side"] == "buy" else "#c92a2a"}" text-anchor="end">{t["side"].upper()} {float(t["price"]):.0f}</text>')

chart2 = f'''<svg viewBox="0 0 {w2} {h2}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="價格與均線">
{yt2()}{xt2()}
<path d="{path2(pclose)}" fill="none" stroke="#495057" stroke-width="1.6"/>
<path d="{path2(m20)}" fill="none" stroke="#c2255c" stroke-width="1.8"/>
<path d="{path2(m60)}" fill="none" stroke="#2b8a3e" stroke-width="1.8"/>
<text x="{pl + 6}" y="{pt + 14}" font-size="12" fill="#495057">收盤</text>
<text x="{pl + 60}" y="{pt + 14}" font-size="12" fill="#c2255c">MA20</text>
<text x="{pl + 112}" y="{pt + 14}" font-size="12" fill="#2b8a3e">MA60</text>
{"".join(markers)}
</svg>'''

# ---- 表格 ----
def rows(trs):
    out = []
    for t in trs:
        p, q = float(t["price"]), float(t["qty"])
        fee = max(p * q * 0.001425, 20.0)
        tax = p * q * 0.003 if t["side"] == "sell" else 0.0
        out.append(f'''<tr><td>{t["timestamp"]}</td><td class="{'buy' if t["side"] == "buy" else "sell"}">{t["side"].upper()}</td>
<td>{p:,.2f}</td><td>{q:,.0f}</td><td>{p*q:,.0f}</td><td>{fee:,.0f}</td><td>{tax:,.0f}</td></tr>''')
    return "".join(out)


html = f'''<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OpenClaw × Vibe-Trading｜台積電回測驗收</title>
<style>
  :root {{ --ink:#1f2430; --muted:#8a94a6; --line:#e6eaf0; --blue:#1f6feb; --bg:#f7f8fa; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; font-family: "Inter","Noto Sans TC","PingFang TC",system-ui,sans-serif; color:var(--ink); background:var(--bg); line-height:1.75; }}
  .wrap {{ max-width: 980px; margin: 0 auto; padding: 56px 24px 96px; }}
  .eyebrow {{ color:var(--blue); font-size:13px; letter-spacing:.12em; text-transform:uppercase; font-weight:600; }}
  h1 {{ font-size: 38px; line-height:1.25; margin: 10px 0 8px; letter-spacing:-.01em; }}
  .sub {{ color:var(--muted); font-size:15px; margin-bottom: 40px; }}
  h2 {{ font-size: 22px; margin: 52px 0 6px; padding-top: 20px; border-top: 1px solid var(--line); }}
  h2 .num {{ color: var(--blue); font-variant-numeric: tabular-nums; margin-right: 10px; }}
  p {{ margin: 10px 0; }}
  .lead {{ font-size:17px; }}
  .grid {{ display:grid; grid-template-columns: repeat(auto-fit,minmax(190px,1fr)); gap:14px; margin:22px 0; }}
  .card {{ background:#fff; border:1px solid var(--line); border-radius:12px; padding:18px 20px; }}
  .card .k {{ font-size:12px; color:var(--muted); letter-spacing:.04em; }}
  .card .v {{ font-size:27px; font-weight:700; font-variant-numeric: tabular-nums; margin-top:4px; }}
  .card .n {{ font-size:12px; color:var(--muted); margin-top:2px; }}
  .v.good {{ color:#1a7f37; }} .v.bad {{ color:#c92a2a; }} .v.blue {{ color:var(--blue); }}
  .panel {{ background:#fff; border:1px solid var(--line); border-radius:14px; padding:20px 18px 8px; margin: 22px 0; }}
  .panel svg {{ width:100%; height:auto; display:block; }}
  .caption {{ font-size:13px; color:var(--muted); padding: 6px 2px 10px; }}
  table {{ width:100%; border-collapse: collapse; font-size:14px; background:#fff; border:1px solid var(--line); border-radius:12px; overflow:hidden; }}
  th, td {{ padding: 11px 12px; text-align:right; border-bottom:1px solid var(--line); font-variant-numeric: tabular-nums; }}
  th:first-child, td:first-child {{ text-align:left; }}
  th {{ background:#f1f4f8; font-size:12.5px; color:#5b6577; font-weight:600; }}
  tr:last-child td {{ border-bottom:none; }}
  td.buy {{ color:#1a7f37; font-weight:600; text-align:center; }}
  td.sell {{ color:#c92a2a; font-weight:600; text-align:center; }}
  .note {{ background:#fff8e6; border:1px solid #f3e0a8; border-radius:12px; padding:16px 20px; font-size:14.5px; }}
  .note b {{ color:#8a5a00; }}
  code {{ background:#eef1f6; padding:1px 6px; border-radius:5px; font-size:.92em; }}
  ul {{ padding-left: 22px; }} li {{ margin: 6px 0; }}
  .foot {{ margin-top:60px; color:var(--muted); font-size:13px; border-top:1px solid var(--line); padding-top:20px; }}
  .pill {{ display:inline-block; background:#e8f0fe; color:var(--blue); font-size:12px; padding:3px 10px; border-radius:999px; margin-right:6px; }}
</style>
</head>
<body>
<div class="wrap">

  <div class="eyebrow">金融科技期末報告</div>
  <h1>OpenClaw 串接 Vibe-Trading<br>以台積電驗證回測與交易成本</h1>
  <div class="sub">驗收日期 2026-12-10　·　標的 2330.TW　·　區間 2025-01-01 ～ 2025-12-31　·　初始資金 NT$5,000,000</div>

  <p class="lead">一個看起來很簡單的均線策略，在模擬成交之後，手續費和交易稅到底怎麼進到回測結果裡？這份紀錄完整保留了工具呼叫、行情來源、成交明細與績效，每一項都能回到輸出檔核對。</p>

  <div class="grid">
    <div class="card"><div class="k">總報酬率</div><div class="v good">+55.09%</div><div class="n">零成本對照 +55.90%</div></div>
    <div class="card"><div class="k">最大回撤</div><div class="v bad">−8.78%</div><div class="n">持倉期間價格波動</div></div>
    <div class="card"><div class="k">交易成本</div><div class="v">NT$40,761</div><div class="n">占初始資金 0.815%</div></div>
    <div class="card"><div class="k">完整往返次數</div><div class="v blue">1</div><div class="n">一買一賣，5,000 股</div></div>
  </div>

  <h2><span class="num">01</span>權益曲線與買進持有</h2>
  <p>策略在 2025 年只進場一次。進場點是 MA20 上穿 MA60 後的隔日開盤，之後全年沒有再出現死叉，因此期末由引擎的 <code>end_of_backtest</code> 強制平倉。</p>
  <div class="panel">{chart1}<div class="caption">藍線為策略權益，灰虛線為同一標的的買進持有基準；橘點為進場時點。</div></div>

  <h2><span class="num">02</span>價格、均線與進出場</h2>
  <div class="panel">{chart2}<div class="caption">20 日與 60 日簡單移動平均；綠點為買進、紅點為賣出。資料來源 Yahoo／yfinance，還原除權息價。</div></div>

  <h2><span class="num">03</span>成交明細與成本欄位</h2>
  <p>引擎在 <code>fills.jsonl</code> 逐筆記錄 <code>fee</code>；證交稅由台股引擎在賣出邊套用 0.3%，明細中不獨立成欄，以下依引擎參數展開。</p>
  <table>
    <thead><tr><th>日期</th><th style="text-align:center">方向</th><th>成交價</th><th>股數</th><th>成交金額</th><th>手續費</th><th>證交稅</th></tr></thead>
    <tbody>{rows(trades)}</tbody>
  </table>

  <h2><span class="num">04</span>成本怎麼算出來的</h2>
  <div class="grid">
    <div class="card"><div class="k">手續費總計</div><div class="v">NT$17,815</div><div class="n">0.1425%，每邊最低 NT$20</div></div>
    <div class="card"><div class="k">證交稅總計</div><div class="v">NT$22,946</div><div class="n">0.3%，僅賣出邊</div></div>
    <div class="card"><div class="k">滑價假設</div><div class="v">0.1%</div><div class="n">台股引擎預設，內含於成交價</div></div>
    <div class="card"><div class="k">單邊成本</div><div class="v">≈41 bp</div><div class="n">以初始資金為分母</div></div>
  </div>
  <p>費用情境比較採「固定行情、固定策略、固定成交時點」，另跑一次 <code>execution_cost_multiplier = 0</code>。兩次的期末資產差 NT$40,760，與逐筆實算的 NT$40,761 相差 1 元，是四捨五入造成的。</p>

  <h2><span class="num">05</span>三個容易被忽略的事實</h2>
  <div class="note">
    <p><b>一、台股引擎不吃 generic commission。</b>設定檔寫 <code>commission</code> 會被忽略並跳警告，實際控制成本的是 <code>execution_cost_multiplier</code> 與 <code>extra_slippage_bps</code>。</p>
    <p><b>二、2025 年沒有死叉出場。</b>最大回撤 −8.78% 來自持倉時的價格波動，不是策略停損的功勞。這條策略在 2025 年的台積電上，幾乎等於「五月之後一路持有」。</p>
    <p><b>三、trade_count 算的是完整往返。</b>報告寫「1 筆交易」，成交明細會有兩列：一買一賣。</p>
  </div>

  <h2><span class="num">06</span>三個角色的分工</h2>
  <ul>
    <li><span class="pill">OpenClaw</span>理解自然語言指令、決定呼叫哪個工具、把整個流程串起來。</li>
    <li><span class="pill">Skill</span><code>strategy-generate</code> 定義策略怎麼寫、<code>config.json</code> 長什麼樣、結果怎麼驗證。</li>
    <li><span class="pill">回測引擎</span>載入行情、套用台股交易規則、模擬成交與記帳，把訊號變成可核對的績效。</li>
  </ul>

  <h2><span class="num">07</span>環境與重現</h2>
  <ul>
    <li>OpenClaw 2026.4.15，原生安裝於 macOS 26.3 (arm64)</li>
    <li>Vibe-Trading <code>vibe-trading-ai==0.1.20</code>，Python 3.12 虛擬環境</li>
    <li>MCP 走 STDIO，run root 限定於 <code>~/vibe-trading-demo</code></li>
    <li>行情 7 筆（2025-01-02～01-10），01-02 收盤 1035.21</li>
  </ul>

  <div class="foot">研究與教學用途，非投資建議。資料來源：Yahoo Finance（yfinance）；回測引擎：Vibe-Trading 0.1.20 台股日線引擎。</div>
</div>
</body>
</html>
'''

out = os.path.join(os.path.dirname(BASE), "index.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("written", out, len(html))
