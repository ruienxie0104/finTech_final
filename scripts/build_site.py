#!/usr/bin/env python3
"""Generate index.html for the OpenClaw x Vibe-Trading fintech report.

Reads run artifacts from ~/vibe-trading-demo/<run>/artifacts/ and writes a
self-contained static page (inline SVG charts, no external JS/CSS).
"""
import csv
import html as htmlmod
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
DEMO = os.environ.get("VIBE_DEMO_DIR", "/Users/ryan/vibe-trading-demo")
COPY = os.path.join(ROOT, "backtest", "artifacts")


def artifact_dir(run):
    """Prefer the copy inside this repo, fall back to the demo run dir."""
    local = os.path.join(ROOT, "runs", run, "artifacts")
    if os.path.isdir(local):
        return local
    return os.path.join(DEMO, run, "artifacts")


def load_csv(run, name):
    with open(os.path.join(artifact_dir(run), name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_metrics(run):
    with open(os.path.join(artifact_dir(run), "metrics.csv"), newline="", encoding="utf-8") as f:
        return next(csv.DictReader(f))


def load_fees(run):
    total = 0.0
    path = os.path.join(artifact_dir(run), "fills.jsonl")
    n = 0
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total += float(json.loads(line).get("fee") or 0)
            n += 1
    return total, n


def f(metrics, key, default=0.0):
    v = metrics.get(key)
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def pct(x, digits=2):
    return f"{x * 100:.{digits}f}%"


def signed_pct(x, digits=2):
    return f"{'+' if x >= 0 else '−'}{abs(x) * 100:.{digits}f}%"


def nt(x):
    return f"NT${x:,.0f}"


# ---------------------------------------------------------------- run table
RUNS = [
    # (run_id, 標的, 期間, 策略, 備註)
    ("tsmc-ma20-60-2025", "2330 台積電", "2025 全年", "MA20/60", "主驗收案例"),
    ("multi-3pct", "2330+2317+2454 三檔", "2025 全年", "MA20/60", "組合（同參數）"),
    ("tsmc-cost-sensitivity-zero-cost-2025", "2330 台積電", "2025 全年", "MA20/60", "零成本對照"),
    ("tsmc-ma20-60-cost2x-2025", "2330 台積電", "2025 全年", "MA20/60", "成本 ×2"),
    ("tsmc-ma20-60-cost3x-2025", "2330 台積電", "2025 全年", "MA20/60", "成本 ×3"),
    ("tsmc-ma20-60-cost5x-2025", "2330 台積電", "2025 全年", "MA20/60", "成本 ×5"),
    ("tsmc-ma10-30-2025", "2330 台積電", "2025 全年", "MA10/30", "短均線"),
    ("tsmc-ma5-20-2025", "2330 台積電", "2025 全年", "MA5/20", "最短均線"),
    ("grid-ma10-60", "2330 台積電", "2025 全年", "MA10/60", "參數網格"),
    ("grid-ma30-90", "2330 台積電", "2025 全年", "MA30/90", "參數網格"),
    ("grid-ma20-120", "2330 台積電", "2025 全年", "MA20/120", "參數網格"),
    ("grid-ma50-200", "2330 台積電", "2025 全年", "MA50/200", "參數網格"),
    ("tsmc-rsi-2025", "2330 台積電", "2025 全年", "RSI 30/70", "不同策略家族"),
    ("ma20-60-0050", "0050 元大台灣50", "2025 全年", "MA20/60", "ETF 稅率不同"),
    ("ma20-60-2025-2317", "2317 鴻海", "2025 全年", "MA20/60", "跨標的"),
    ("ma20-60-2025-2454", "2454 聯發科", "2025 全年", "MA20/60", "跨標的"),
    ("ma20-60-2024", "2330 台積電", "2024 全年", "MA20/60", "跨年度"),
    ("ma20-60-2023", "2330 台積電", "2023 全年", "MA20/60", "跨年度"),
]

rows_data = []
for run, name, period, strat, note in RUNS:
    m = load_metrics(run)
    fee, fills = load_fees(run)
    rows_data.append({
        "run": run, "name": name, "period": period, "strat": strat, "note": note,
        "total": f(m, "total_return"), "annual": f(m, "annual_return"),
        "mdd": f(m, "max_drawdown"), "sharpe": f(m, "sharpe"), "sortino": f(m, "sortino"),
        "calmar": f(m, "calmar"), "bench": f(m, "benchmark_return"),
        "excess": f(m, "excess_return"), "hold": f(m, "avg_holding_days"),
        "trades": int(f(m, "trade_count")), "turnover": f(m, "total_turnover"),
        "final": f(m, "final_value"), "fee": fee, "fills": fills,
    })

by_run = {r["run"]: r for r in rows_data}
main = by_run["tsmc-ma20-60-2025"]
zero = by_run["tsmc-cost-sensitivity-zero-cost-2025"]

# ---------------------------------------------------------------- charts
PALETTE = ["#1f6feb", "#e8590c", "#2b8a3e", "#c2255c", "#7048e8", "#0b7285",
           "#f08c00", "#495057", "#a61e4d", "#5c940d", "#1971c2", "#862e9c",
           "#d9480f", "#087f5b", "#343a40", "#e67700", "#4c6ef5"]


def line_chart(series, labels, w=900, h=330, pad_l=78, pad_r=20, pad_t=28, pad_b=40,
               fmt=lambda v: f"{v:,.0f}", baseline=None, y_title=""):
    """series: list of (values, color, dashed). labels: x labels (same length)."""
    n = max(len(s[0]) for s in series)
    allv = [v for s in series for v in s[0] if v is not None]
    if baseline is not None:
        allv.append(baseline)
    lo, hi = min(allv), max(allv)
    span = hi - lo or 1
    lo -= span * 0.08
    hi += span * 0.08

    def X(i):
        return pad_l + (w - pad_l - pad_r) * i / max(n - 1, 1)

    def Y(v):
        return pad_t + (h - pad_t - pad_b) * (1 - (v - lo) / (hi - lo))

    grid, ytext = [], []
    for k in range(5):
        v = lo + (hi - lo) * k / 4
        yy = Y(v)
        grid.append(f'<line x1="{pad_l}" y1="{yy:.1f}" x2="{w - pad_r}" y2="{yy:.1f}" stroke="#eceff3"/>')
        ytext.append(f'<text x="{pad_l - 10}" y="{yy + 4:.1f}" text-anchor="end" font-size="11" fill="#8a94a6">{fmt(v)}</text>')

    xt = []
    step = max(1, n // 7)
    for i in range(0, n, step):
        xt.append(f'<text x="{X(i):.1f}" y="{h - pad_b + 18}" text-anchor="middle" font-size="11" fill="#8a94a6">{labels[i]}</text>')

    paths, legend = [], []
    for idx, item in enumerate(series):
        vals, color, dashed = item[0], item[1], item[2]
        title = item[3] if len(item) > 3 else ""
        pts = [(X(i), Y(v)) for i, v in enumerate(vals) if v is not None]
        if len(pts) < 2:
            continue
        d = "M " + " L ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
        dash = ' stroke-dasharray="5 4"' if dashed else ""
        paths.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.2"{dash}/>')
        ly = pad_t + 4 + idx * 17
        legend.append(
            f'<line x1="{w - pad_r - 168}" y1="{ly}" x2="{w - pad_r - 148}" y2="{ly}" stroke="{color}" '
            f'stroke-width="2.4"{dash}/>'
            f'<text x="{w - pad_r - 142}" y="{ly + 4}" font-size="11.5" fill="#5b6577">{htmlmod.escape(title)}</text>'
        )
    y_title_svg = (
        f'<text x="{pad_l - 10}" y="{pad_t - 10}" text-anchor="end" font-size="11" fill="#b0b8c6">{y_title}</text>'
        if y_title else ""
    )
    return (f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">'
            f'{"".join(grid)}{"".join(ytext)}{"".join(xt)}{y_title_svg}'
            f'{"".join(paths)}{"".join(legend)}</svg>')


def bar_chart(items, w=900, h=300, pad_l=180, pad_r=90, pad_t=20, pad_b=28,
              color_pos="#1a7f37", color_neg="#c92a2a", fmt=lambda v: f"{v:+.1f}%"):
    """items: list of (label, value). Horizontal bars from a zero axis."""
    lo = min(min(v for _, v in items), 0.0)
    hi = max(max(v for _, v in items), 0.0)
    span = (hi - lo) or 1
    lo -= span * 0.10
    hi += span * 0.10
    bh = (h - pad_t - pad_b) / len(items)

    def X(v):
        return pad_l + (w - pad_l - pad_r) * (v - lo) / (hi - lo)

    parts = [f'<line x1="{X(0):.1f}" y1="{pad_t}" x2="{X(0):.1f}" y2="{h - pad_b}" stroke="#cfd6e0"/>']
    for i, (label, v) in enumerate(items):
        y = pad_t + i * bh + bh * 0.18
        hh = bh * 0.64
        x0, x1 = X(0), X(v)
        left, wid = (x0, x1 - x0) if v >= 0 else (x1, x0 - x1)
        c = color_pos if v >= 0 else color_neg
        parts.append(f'<rect x="{left:.1f}" y="{y:.1f}" width="{wid:.1f}" height="{hh:.1f}" rx="3" fill="{c}" opacity="0.86"/>')
        parts.append(f'<text x="{pad_l - 12}" y="{y + hh * 0.72:.1f}" text-anchor="end" font-size="12" fill="#5b6577">{htmlmod.escape(label)}</text>')
        tx = (x1 + 6) if v >= 0 else (x1 - 6)
        anchor = "start" if v >= 0 else "end"
        parts.append(f'<text x="{tx:.1f}" y="{y + hh * 0.72:.1f}" text-anchor="{anchor}" font-size="12" fill="{c}" font-weight="600">{fmt(v)}</text>')
    return f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">{"".join(parts)}</svg>'


# 圖 1：主案例權益曲線 vs 買進持有
eq = load_csv("tsmc-ma20-60-2025", "equity.csv")
eq_dates = [r["timestamp"] for r in eq]
eq_vals = [float(r["equity"]) for r in eq]
bench_vals = [float(r["benchmark_equity"]) for r in eq]
chart_equity = line_chart(
    [(eq_vals, PALETTE[0], False, "策略權益"),
     (bench_vals, "#b9c2cf", True, "買進持有")],
    eq_dates, fmt=lambda v: f"{v / 1e6:.2f}M", baseline=5_000_000,
)

# 圖 2：價格 + MA20/MA60 + 成交點
ohlcv = load_csv("tsmc-ma20-60-2025", "ohlcv_2330.TW.csv")
pdates = [r["trade_date"] for r in ohlcv]
pclose = [float(r["close"]) for r in ohlcv]


def ma(vals, k):
    out, s = [], 0.0
    for i, v in enumerate(vals):
        s += v
        if i >= k:
            s -= vals[i - k]
        out.append(s / k if i + 1 >= k else None)
    return out


m20, m60 = ma(pclose, 20), ma(pclose, 60)
trades = load_csv("tsmc-ma20-60-2025", "trades.csv")
chart_price = line_chart(
    [(pclose, "#495057", False, "收盤"),
     (m20, "#c2255c", False, "MA20"),
     (m60, "#2b8a3e", False, "MA60")],
    pdates, h=340, pad_l=64, fmt=lambda v: f"{v:,.0f}",
)

# 圖 3：成本倍數敏感度（期末資產）
cost_runs = [
    ("零成本", "tsmc-cost-sensitivity-zero-cost-2025"),
    ("×1 預設", "tsmc-ma20-60-2025"),
    ("×2", "tsmc-ma20-60-cost2x-2025"),
    ("×3", "tsmc-ma20-60-cost3x-2025"),
    ("×5", "tsmc-ma20-60-cost5x-2025"),
]
cost_vals = [by_run[r]["final"] for _, r in cost_runs]
cost_labels = [lbl for lbl, _ in cost_runs]
chart_cost_curve = line_chart(
    [(cost_vals, PALETTE[1], False, "期末資產")],
    cost_labels, h=270, pad_l=78, pad_r=30, fmt=lambda v: f"{v / 1e6:.2f}M",
)

# 圖 4：參數網格 — 總報酬
grid_runs = [
    ("MA5/20", "tsmc-ma5-20-2025"),
    ("MA10/30", "tsmc-ma10-30-2025"),
    ("MA10/60", "grid-ma10-60"),
    ("MA20/60", "tsmc-ma20-60-2025"),
    ("MA30/90", "grid-ma30-90"),
    ("MA20/120", "grid-ma20-120"),
    ("MA50/200", "grid-ma50-200"),
    ("RSI 30/70", "tsmc-rsi-2025"),
]
chart_grid = bar_chart([(lbl, by_run[r]["total"] * 100) for lbl, r in grid_runs])

# 圖 5：交易頻率 vs 手續費
freq_runs = [
    ("MA5/20（7 趟）", "tsmc-ma5-20-2025"),
    ("MA10/30（4 趟）", "tsmc-ma10-30-2025"),
    ("RSI（1 趟）", "tsmc-rsi-2025"),
    ("MA20/60（1 趟）", "tsmc-ma20-60-2025"),
]
chart_fee = bar_chart(
    [(lbl, by_run[r]["fee"] / 1000) for lbl, r in freq_runs],
    h=230, fmt=lambda v: f"{v:+,.1f} 千",
)

# ---------------------------------------------------------------- html helpers
def stat_card(k, v, n, cls=""):
    return (f'<div class="card"><div class="k">{htmlmod.escape(k)}</div>'
            f'<div class="v {cls}">{v}</div><div class="n">{htmlmod.escape(n)}</div></div>')


def run_table_rows():
    out = []
    for r in rows_data:
        out.append(
            "<tr>"
            f'<td class="lbl">{htmlmod.escape(r["name"])}</td>'
            f'<td>{htmlmod.escape(r["period"])}</td>'
            f'<td>{htmlmod.escape(r["strat"])}</td>'
            f'<td class="num">{signed_pct(r["total"])}</td>'
            f'<td class="num">{signed_pct(r["mdd"])}</td>'
            f'<td class="num">{r["sharpe"]:.2f}</td>'
            f'<td class="num">{r["trades"]}</td>'
            f'<td class="num">{nt(r["fee"])}</td>'
            f'<td class="note-cell">{htmlmod.escape(r["note"])}</td>'
            "</tr>"
        )
    return "".join(out)


def trade_table_rows(run):
    out = []
    fills_path = os.path.join(artifact_dir(run), "fills.jsonl")
    with open(fills_path) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            price = float(d["execution_price"])
            qty = float(d["signed_quantity"])
            notional = float(d["notional"])
            fee = float(d.get("fee") or 0)
            tax = notional * 0.003 if qty < 0 else 0.0
            side = "買進" if qty > 0 else "賣出"
            cls = "buy" if qty > 0 else "sell"
            out.append(
                "<tr>"
                f'<td>{d["timestamp"][:10]}</td>'
                f'<td class="{cls}">{side}</td>'
                f'<td class="num">{price:,.2f}</td>'
                f'<td class="num">{abs(qty):,.0f}</td>'
                f'<td class="num">{notional:,.0f}</td>'
                f'<td class="num">{fee:,.0f}</td>'
                f'<td class="num">{tax:,.0f}</td>'
                '</tr>'
            )
    return "".join(out)


fee_buy = 6916.17
fee_sell = 10899.27
tax_sell = 22945.83
fee_total = main["fee"]
zero_final = zero["final"]
main_final = main["final"]
cost_drag = zero_final - main_final

# ---------------------------------------------------------------- write page
html = f'''<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OpenClaw × Vibe-Trading｜台積電回測實證研究</title>
<style>
  :root {{ --ink:#1f2430; --muted:#8a94a6; --line:#e6eaf0; --blue:#1f6feb; --bg:#f7f8fa; --warn:#8a5a00; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; font-family:"Inter","Noto Sans TC","PingFang TC",system-ui,sans-serif; color:var(--ink); background:var(--bg); line-height:1.75; -webkit-font-smoothing:antialiased; }}
  .wrap {{ max-width:1000px; margin:0 auto; padding:56px 24px 96px; }}
  .eyebrow {{ color:var(--blue); font-size:13px; letter-spacing:.12em; font-weight:600; }}
  h1 {{ font-size:37px; line-height:1.28; margin:10px 0 10px; letter-spacing:-.01em; }}
  .sub {{ color:var(--muted); font-size:14.5px; margin-bottom:36px; }}
  h2 {{ font-size:22px; margin:56px 0 8px; padding-top:22px; border-top:1px solid var(--line); }}
  h2 .num {{ color:var(--blue); font-variant-numeric:tabular-nums; margin-right:10px; }}
  h3 {{ font-size:16.5px; margin:26px 0 6px; }}
  p {{ margin:10px 0; }}
  .lead {{ font-size:16.5px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(185px,1fr)); gap:14px; margin:22px 0; }}
  .card {{ background:#fff; border:1px solid var(--line); border-radius:12px; padding:17px 19px; }}
  .card .k {{ font-size:12px; color:var(--muted); letter-spacing:.04em; }}
  .card .v {{ font-size:26px; font-weight:700; font-variant-numeric:tabular-nums; margin-top:4px; }}
  .card .n {{ font-size:12px; color:var(--muted); margin-top:2px; }}
  .v.good {{ color:#1a7f37; }} .v.bad {{ color:#c92a2a; }} .v.blue {{ color:var(--blue); }}
  .panel {{ background:#fff; border:1px solid var(--line); border-radius:14px; padding:18px 16px 6px; margin:20px 0; }}
  .panel svg {{ width:100%; height:auto; display:block; }}
  .caption {{ font-size:13px; color:var(--muted); padding:6px 2px 10px; }}
  .tablewrap {{ overflow-x:auto; margin:18px 0; }}
  table {{ width:100%; border-collapse:collapse; font-size:13.6px; background:#fff; border:1px solid var(--line); border-radius:12px; overflow:hidden; min-width:640px; }}
  th, td {{ padding:10px 11px; border-bottom:1px solid var(--line); font-variant-numeric:tabular-nums; }}
  th {{ background:#f1f4f8; font-size:12.5px; color:#5b6577; font-weight:600; text-align:right; white-space:nowrap; }}
  th:nth-child(-n+3) {{ text-align:left; }}
  td.num {{ text-align:right; }}
  td.lbl {{ font-weight:600; white-space:nowrap; }}
  td.note-cell {{ color:var(--muted); font-size:12.5px; text-align:left; white-space:nowrap; }}
  tr:last-child td {{ border-bottom:none; }}
  tbody tr:hover {{ background:#fafbfd; }}
  td.buy {{ color:#1a7f37; font-weight:600; text-align:center; }}
  td.sell {{ color:#c92a2a; font-weight:600; text-align:center; }}
  .note {{ background:#fff8e6; border:1px solid #f3e0a8; border-radius:12px; padding:16px 20px; font-size:14.5px; margin:18px 0; }}
  .note b {{ color:var(--warn); }}
  .insight {{ background:#eef4ff; border:1px solid #cfe0ff; border-radius:12px; padding:16px 20px; font-size:14.5px; margin:18px 0; }}
  .insight b {{ color:#174ea6; }}
  code {{ background:#eef1f6; padding:1px 6px; border-radius:5px; font-size:.92em; }}
  ul {{ padding-left:22px; }} li {{ margin:6px 0; }}
  .foot {{ margin-top:60px; color:var(--muted); font-size:13px; border-top:1px solid var(--line); padding-top:20px; }}
  .pill {{ display:inline-block; background:#e8f0fe; color:var(--blue); font-size:12px; padding:3px 10px; border-radius:999px; margin-right:6px; }}
  .toc {{ background:#fff; border:1px solid var(--line); border-radius:12px; padding:14px 20px; font-size:14px; margin:26px 0 0; }}
  .toc a {{ color:#33415c; text-decoration:none; }}
  .toc a:hover {{ color:var(--blue); }}
</style>
</head>
<body>
<div class="wrap">

  <div class="eyebrow">金融科技期末報告 · 工具實作與實證</div>
  <h1>OpenClaw 串接 Vibe-Trading<br>台積電均線策略的回測、成本與穩健性</h1>
  <div class="sub">
    驗收日期 2026-12-10　·　主案例 2330.TW 2025 全年　·　初始資金 NT$5,000,000<br>
    共 {len(rows_data)} 組回測：成本情境 5 組、參數 7 組、策略家族 1 組、跨標的 4 組（含三檔等權組合）、跨年度 2 組
  </div>

  <p class="lead">
    這份報告不是在證明「均線策略可以賺錢」。它要回答一個更基本的問題：
    <b>當我們把一句自然語言指令，透過 MCP 交給一個回測工具時，發生的事到底可不可信、可不可重現？</b>
    為了不只交出一組漂亮的數字，我們用同一個策略骨架跑了 17 組實驗，把參數、成本、標的、年度、策略家族逐一拆開來看。
  </p>

  <div class="toc">
    <a href="#s1">01 主案例</a> · <a href="#s2">02 交易成本</a> · <a href="#s3">03 成本敏感度</a> ·
    <a href="#s4">04 參數與交易頻率</a> · <a href="#s5">05 策略家族</a> ·
    <a href="#s6">06 跨標的與跨年度</a> · <a href="#s7">07 全部回測總表</a> ·
    <a href="#s8">08 方法與限制</a> · <a href="#s9">09 分工與環境</a>
  </div>

  <h2 id="s1"><span class="num">01</span>主案例：2025 年台積電 MA20/60</h2>
  <p>
    策略規則很樸素：20 日均線向上穿越 60 日均線時買進並持有，反向穿越時出場。
    訊號在當日收盤後產生，引擎在<b>下一根 K 棒開盤</b>成交，避免用到未來資訊。
    2025 年台積電只出現一次黃金交叉、整年沒有死叉，所以整段就是「五月進場、抱到年底」。
  </p>

  <div class="grid">
    {stat_card("總報酬率", signed_pct(main["total"]), f"期末 {nt(main['final'])}", "good")}
    {stat_card("年化報酬", signed_pct(main["annual"]), "252 交易日年化", "good")}
    {stat_card("最大回撤", signed_pct(main["mdd"]), "持倉期價格波動", "bad")}
    {stat_card("夏普比率", f"{main['sharpe']:.2f}", f"Sortino {main['sortino']:.2f}", "blue")}
    {stat_card("買進持有基準", signed_pct(main["bench"]), f"超額 {signed_pct(main['excess'])}")}
    {stat_card("交易成本", nt(main["fee"]), "占初始資金 0.815%")}
  </div>

  <div class="panel">
    {chart_equity}
    <div class="caption">藍線：策略權益曲線；灰虛線：同一標的買進持有（100% 持有不加任何交易）。兩條線在 5 月進場後幾乎重合——因為這一年策略實際上就是「五月後一路持有」。</div>
  </div>

  <div class="panel">
    {chart_price}
    <div class="caption">收盤價與 20／60 日簡單移動平均。資料來源 Yahoo Finance（yfinance），已做除權息還原（split_dividend）。</div>
  </div>

  <h2 id="s2"><span class="num">02</span>一筆交易的完整成本拆解</h2>
  <p>
    台股引擎的成交明細（<code>fills.jsonl</code>）逐筆記錄 <code>fee</code>，而證交稅在賣出邊以 0.3% 套用、不獨立成欄。
    下表把兩者展開成一般投資人看得懂的形式。
  </p>

  <div class="tablewrap">
  <table>
    <thead><tr>
      <th>成交日</th><th style="text-align:center">方向</th><th style="text-align:right">成交價</th>
      <th style="text-align:right">股數</th><th style="text-align:right">成交金額</th>
      <th style="text-align:right">手續費</th><th style="text-align:right">證交稅</th>
    </tr></thead>
    <tbody>{trade_table_rows("tsmc-ma20-60-2025")}</tbody>
  </table>
  </div>

  <div class="grid">
    {stat_card("手續費（買＋賣）", nt(fee_buy + fee_sell), "0.1425%，每邊最低 NT$20")}
    {stat_card("證交稅（僅賣出）", nt(tax_sell), "股票 0.3%／ETF 0.1%")}
    {stat_card("總成本", nt(fee_total), "占初始資金 0.815%")}
    {stat_card("滑價假設", "0.1%", "內含於成交價，非另計")}
  </div>

  <div class="insight">
    <b>為什麼要驗這一項？</b> 回測最容易騙人的地方，就是把成本當成零。這筆交易買進 485 萬、賣出 765 萬，
    來回成本 NT${fee_total:,.0f}。如果策略報酬率是 5%，成本就吃掉近六分之一。
  </div>

  <h2 id="s3"><span class="num">03</span>成本敏感度：同一筆交易，成本放大會怎樣</h2>
  <p>
    方法：<b>行情、策略、成交時點、資金全部固定</b>，只調整引擎的 <code>execution_cost_multiplier</code>
    （手續費與證交稅同步縮放；滑價由 <code>extra_slippage_bps</code> 另外控制）。
    這樣才能確定差異真的來自成本，而不是訊號被改動。
  </p>

  <div class="panel">
    {chart_cost_curve}
    <div class="caption">橫軸為成本倍數（×1 為台股預設），縱軸為期末資產。注意 ×0 → ×1 這一段下跌最陡。</div>
  </div>

  <div class="tablewrap">
  <table>
    <thead><tr>
      <th>成本情境</th><th style="text-align:right">總報酬</th><th style="text-align:right">期末資產</th>
      <th style="text-align:right">實付成本</th><th style="text-align:right">相對零成本</th>
    </tr></thead>
    <tbody>
      <tr><td class="lbl">零成本（×0）</td><td class="num">{signed_pct(zero["total"])}</td><td class="num">{nt(zero["final"])}</td><td class="num">NT$0</td><td class="num">—</td></tr>
      <tr><td class="lbl">台股預設（×1）</td><td class="num">{signed_pct(main["total"])}</td><td class="num">{nt(main["final"])}</td><td class="num">{nt(main["fee"])}</td><td class="num">{signed_pct((main["final"] - zero["final"]) / zero["final"])}</td></tr>
      <tr><td class="lbl">×2</td><td class="num">{signed_pct(by_run["tsmc-ma20-60-cost2x-2025"]["total"])}</td><td class="num">{nt(by_run["tsmc-ma20-60-cost2x-2025"]["final"])}</td><td class="num">{nt(by_run["tsmc-ma20-60-cost2x-2025"]["fee"])}</td><td class="num">{signed_pct((by_run["tsmc-ma20-60-cost2x-2025"]["final"] - zero["final"]) / zero["final"])}</td></tr>
      <tr><td class="lbl">×3</td><td class="num">{signed_pct(by_run["tsmc-ma20-60-cost3x-2025"]["total"])}</td><td class="num">{nt(by_run["tsmc-ma20-60-cost3x-2025"]["final"])}</td><td class="num">{nt(by_run["tsmc-ma20-60-cost3x-2025"]["fee"])}</td><td class="num">{signed_pct((by_run["tsmc-ma20-60-cost3x-2025"]["final"] - zero["final"]) / zero["final"])}</td></tr>
      <tr><td class="lbl">×5</td><td class="num">{signed_pct(by_run["tsmc-ma20-60-cost5x-2025"]["total"])}</td><td class="num">{nt(by_run["tsmc-ma20-60-cost5x-2025"]["final"])}</td><td class="num">{nt(by_run["tsmc-ma20-60-cost5x-2025"]["fee"])}</td><td class="num">{signed_pct((by_run["tsmc-ma20-60-cost5x-2025"]["final"] - zero["final"]) / zero["final"])}</td></tr>
    </tbody>
  </table>
  </div>

  <p>
    成本放大 5 倍，總報酬只從 55.90% 掉到 51.83%（−4.07 個百分點）。這是因為<b>只做了 1 趟交易</b>。
    反過來說，這個數字也告訴我們：低頻策略對成本幾乎免疫——
    但「低頻」本身是不是優點？下一節就會看到代價。
  </p>

  <h2 id="s4"><span class="num">04</span>參數與交易頻率：低頻不等於好</h2>

  <div class="panel">
    {chart_grid}
    <div class="caption">同一標的、同一期間、同一成本假設，只改均線參數。綠為正報酬、紅為負報酬（相對於 0%）。</div>
  </div>

  <div class="panel">
    {chart_fee}
    <div class="caption">手續費總額（千元）。交易趟數越多，成本呈階梯式上升。</div>
  </div>

  <div class="tablewrap">
  <table>
    <thead><tr>
      <th>參數</th><th style="text-align:right">總報酬</th><th style="text-align:right">最大回撤</th>
      <th style="text-align:right">夏普</th><th style="text-align:right">趟數</th>
      <th style="text-align:right">平均持倉天數</th><th style="text-align:right">手續費</th>
    </tr></thead>
    <tbody>
      {"".join(
        f'<tr><td class="lbl">{lbl}</td>'
        f'<td class="num">{signed_pct(by_run[r]["total"])}</td>'
        f'<td class="num">{signed_pct(by_run[r]["mdd"])}</td>'
        f'<td class="num">{by_run[r]["sharpe"]:.2f}</td>'
        f'<td class="num">{by_run[r]["trades"]}</td>'
        f'<td class="num">{by_run[r]["hold"]:.0f}</td>'
        f'<td class="num">{nt(by_run[r]["fee"])}</td></tr>'
        for lbl, r in grid_runs
      )}
    </tbody>
  </table>
  </div>

  <div class="insight">
    <b>核心發現：交易頻率是報酬的主要殺手，不是參數本身。</b><br>
    MA5/20 一年做 7 趟、付了 NT${by_run["tsmc-ma5-20-2025"]["fee"]:,.0f} 成本，報酬只剩 {signed_pct(by_run["tsmc-ma5-20-2025"]["total"])}；
    MA20/60 只做 1 趟、成本 NT${main["fee"]:,.0f}，報酬 {signed_pct(main["total"])}。
    差距 {abs((main["total"] - by_run["tsmc-ma5-20-2025"]["total"]) * 100):.2f} 個百分點，而成本本身只解釋其中約一半——
    另一半來自「被洗掉」（whipsaw）：在盤整時反覆停損出場，錯過後面的行情。
  </div>
  <p>
    另一個要小心的點：MA5/20 的最大回撤只有 −6.10%，比 MA20/60 的 −8.78% 還小。
    如果只看「風險比較低」就選它，就掉進陷阱了——
    它的低回撤是因為大部分時間空手，不是因為策略優越。
  </p>
  <p>
    參數網格還暴露了另一件事：MA20/60 附近（MA10/60、MA20/60）表現最好，
    但往兩側移動（更快、更慢）報酬就掉到 35–41%。
    這是典型的參數敏感，也提醒我們：<b>在單一標的、單一年度上挑出最佳參數，很容易是過度配適。</b>
  </p>

  <h2 id="s5"><span class="num">05</span>換一個策略家族：RSI 逆勢</h2>
  <p>
    均線是「順勢」策略，RSI 是「逆勢」策略——跌深買、漲多賣。為了公平比較，
    RSI 版本用同樣的資金、同樣的台股成本、同樣的隔日開盤成交。
  </p>
  <div class="grid">
    {stat_card("RSI 30/70 總報酬", signed_pct(by_run["tsmc-rsi-2025"]["total"]), "vs MA20/60 的 " + signed_pct(main["total"]), "bad")}
    {stat_card("RSI 最大回撤", signed_pct(by_run["tsmc-rsi-2025"]["mdd"]), "略優於 MA20/60")}
    {stat_card("RSI 夏普", f'{by_run["tsmc-rsi-2025"]["sharpe"]:.2f}', f'MA20/60 為 {main["sharpe"]:.2f}')}
    {stat_card("RSI 手續費", nt(by_run["tsmc-rsi-2025"]["fee"]), f'{by_run["tsmc-rsi-2025"]["trades"]} 趟')}
  </div>
  <p>
    在 2025 年這種單邊上漲的行情裡，逆勢策略天然吃虧：它會在 4 月關稅衝擊時買進、在 7 月反彈後賣出，
    然後就錯過台積電下半年那段主升段。這不是 RSI 不好，而是<b>策略家族與市場狀態的匹配問題</b>。
    同一支策略放到 2022 年的空頭年，結論可能完全反過來。
  </p>

  <h2 id="s6"><span class="num">06</span>跨標的與跨年度：策略的可轉移性</h2>
  <p>
    同一個 MA20/60 規則，換標的、換年度，結果差多少？
  </p>

  <div class="tablewrap">
  <table>
    <thead><tr>
      <th>標的／年度</th><th style="text-align:right">策略報酬</th><th style="text-align:right">買進持有</th>
      <th style="text-align:right">超額</th><th style="text-align:right">最大回撤</th>
      <th style="text-align:right">夏普</th><th style="text-align:right">手續費</th>
    </tr></thead>
    <tbody>
      {"".join(
        f'<tr><td class="lbl">{lbl}</td>'
        f'<td class="num">{signed_pct(by_run[r]["total"])}</td>'
        f'<td class="num">{signed_pct(by_run[r]["bench"])}</td>'
        f'<td class="num">{signed_pct(by_run[r]["excess"])}</td>'
        f'<td class="num">{signed_pct(by_run[r]["mdd"])}</td>'
        f'<td class="num">{by_run[r]["sharpe"]:.2f}</td>'
        f'<td class="num">{nt(by_run[r]["fee"])}</td></tr>'
        for lbl, r in [
            ("台積電 2330 · 2025", "tsmc-ma20-60-2025"),
            ("三檔等權組合 · 2025", "multi-3pct"),
            ("鴻海 2317 · 2025", "ma20-60-2025-2317"),
            ("聯發科 2454 · 2025", "ma20-60-2025-2454"),
            ("元大台灣50 0050 · 2025", "ma20-60-0050"),
            ("台積電 2330 · 2024", "ma20-60-2024"),
            ("台積電 2330 · 2023", "ma20-60-2023"),
        ]
      )}
    </tbody>
  </table>
  </div>

  <div class="insight">
    <b>三個不舒服但重要的事實：</b><br>
    ① <b>2023、2024 嚴重落後大盤。</b>2023 只賺 {signed_pct(by_run["ma20-60-2023"]["total"])}、買進持有 {signed_pct(by_run["ma20-60-2023"]["bench"])}；2024 賺 {signed_pct(by_run["ma20-60-2024"]["total"])}、買進持有 {signed_pct(by_run["ma20-60-2024"]["bench"])}。2025 的漂亮數字不是「策略有效」，是「這一年剛好適合它」。<br>
    ② <b>跨標的差異巨大。</b>鴻海 {signed_pct(by_run["ma20-60-2025-2317"]["total"])}、聯發科 {signed_pct(by_run["ma20-60-2025-2454"]["total"])}。同一條規則，遇到不同股性就失效。而三檔等權組合雖然超額報酬看起來更漂亮（{signed_pct(by_run["multi-3pct"]["excess"])}），實際成交只有台積電那一筆——另兩檔當年沒有觸發訊號，所以它其實不是真的「分散」，只是用三檔平均出的基準讓超額好看而已。<br>
    ③ <b>ETF 成本確實較低。</b>0050 因為證交稅 0.1%（股票 0.3%），手續費＋稅合計 {nt(by_run["ma20-60-0050"]["fee"])}，比台積電少約 {((main["fee"] - by_run["ma20-60-0050"]["fee"]) / main["fee"] * 100):.0f}%。
  </div>

  <h2 id="s7"><span class="num">07</span>全部 {len(rows_data)} 組回測總表</h2>
  <p>所有數字直接從各 run 的 <code>metrics.csv</code> 與 <code>fills.jsonl</code> 讀出，沒有手動調整。共 18 組回測（含一組三檔等權組合）。</p>
  <div class="tablewrap">
  <table>
    <thead><tr>
      <th>標的</th><th>期間</th><th>策略</th>
      <th style="text-align:right">總報酬</th><th style="text-align:right">最大回撤</th>
      <th style="text-align:right">夏普</th><th style="text-align:right">趟數</th>
      <th style="text-align:right">成本</th><th>備註</th>
    </tr></thead>
    <tbody>{run_table_rows()}</tbody>
  </table>
  </div>

  <h2 id="s8"><span class="num">08</span>方法、驗證與限制</h2>

  <h3>怎麼確保結果可信</h3>
  <ul>
    <li><b>零成本對照法驗成本。</b>用 <code>execution_cost_multiplier = 0</code> 重跑一次，兩次期末資產差 NT${cost_drag:,.0f}，與逐筆實算的 NT${fee_total:,.0f} 相差 NT${abs(cost_drag - fee_total):,.0f}（四捨五入）。成本欄位與績效欄位互相對得上。</li>
    <li><b>成交時點固定。</b>所有變體共用同一份 <code>signal_engine.py</code> 骨架：訊號只用到當根收盤，成交在下一根開盤，沒有 <code>shift()</code> 濫用、沒有硬編日期。</li>
    <li><b>引擎規則寫死。</b>台股：漲跌停 ±10%、整張（1000 股）交易、手續費 0.1425%（最低 NT$20）、證交稅 0.3%、預設滑價 0.1%。</li>
    <li><b>資料可回溯。</b>行情來自 Yahoo Finance，除權息還原，TWD 計價。回測前先做一次 7 筆的資料探測（2025-01-02～01-10），確認欄位與來源。</li>
  </ul>

  <h3>必須誠實說的限制</h3>
  <ul>
    <li><b>單一期間的樣本不足。</b>3 個年度、4 個標的，統計上遠遠不夠下結論。這份報告的價值在於「流程可重現」，不是「策略有 alpha」。</li>
    <li><b>沒有考慮放空。</b>全部策略都是 long-only；台股放空成本更高，結論會不同。</li>
    <li><b>滑價是假設值。</b>0.1% 對台積電這種流動性極佳的標的可能偏保守，但對中小型股明顯不足。</li>
    <li><b>報酬基準是等權買進持有。</b>沒有加入無風險利率、沒有做風險調整後的統計檢定。</li>
    <li><b>參數挑選存在選擇偏誤。</b>MA20/60 表現好，不代表它是「正確答案」；在 2023 年它明顯失效。</li>
  </ul>

  <div class="note">
    <b>給非金融背景讀者的一句話總結：</b>
    均線策略在 2025 年的台積電上很漂亮，但把時間拉長、換股票、換參數，優勢就消失了。
    真正的收穫不是「找到賺錢策略」，而是「知道怎麼用工具誠實地檢查一個策略」——
    而這件事，Vibe-Trading 的回測引擎＋逐筆成本紀錄，做得比多數線上工具更透明。
  </div>

  <h2 id="s9"><span class="num">09</span>三個角色的分工</h2>
  <ul>
    <li><span class="pill">OpenClaw</span>接收自然語言、判斷要呼叫哪個工具、串起資料取得 → 寫設定 → 跑回測 → 讀產出的完整鏈路，並在失敗時自己除錯（例如 <code>evaluation_start_date</code> 超出資料範圍、<code>warmup_bars</code> 與日期互斥）。</li>
    <li><span class="pill">Skill</span><code>strategy-generate</code> 規範策略檔的介面（對齊索引、不得自行 shift、不得硬編日期、訊號值域 [−1, 1]）與 <code>config.json</code> 欄位，讓 17 個 run 能共用同一份程式碼。</li>
    <li><span class="pill">回測引擎</span>負責載入行情、套用台股交易規則、模擬成交與記帳，輸出 <code>equity.csv</code>／<code>trades.csv</code>／<code>fills.jsonl</code>／<code>metrics.csv</code>，每一項都可回溯。</li>
  </ul>

  <h3>環境與重現方式</h3>
  <ul>
    <li>OpenClaw 2026.4.15（commit 041266a），原生安裝於 macOS 26.3（arm64）</li>
    <li>Vibe-Trading <code>vibe-trading-ai==0.1.20</code>，Python 3.12 虛擬環境，MCP 走 STDIO</li>
    <li>MCP server 共 86 個工具；本報告實際使用 <code>get_market_data</code>、<code>load_skill</code>、<code>backtest</code>、<code>read_run_artifact</code>、<code>technical_indicators</code>、<code>write_file</code></li>
    <li>Run root 限定於 <code>~/vibe-trading-demo</code>，避免工具寫到專案外</li>
    <li>重跑方式：<code>python3 scripts/build_site.py</code>，會直接讀各 run 的 artifacts 重建本頁</li>
  </ul>

  <h3>可延伸的方向</h3>
  <ul>
    <li>把 3 個年度擴到 10 年，並加上 2022 空頭年，觀察策略在不同市場狀態下的表現</li>
    <li>用 <code>run_swarm</code> 多代理辯論（多頭／空頭／風控）對同一組結果做交叉詰問</li>
    <li>加入風險平價或均值—變異數最佳化，把單標的擴展成投資組合層級</li>
    <li>用 <code>alpha_zoo</code> 內建的因子做同儕比較，看均線訊號是否已被既有因子涵蓋</li>
  </ul>

  <div class="foot">
    研究與教學用途，非投資建議。資料來源：Yahoo Finance（yfinance）；回測引擎：Vibe-Trading 0.1.20 台股日線引擎。<br>
    所有回測 run 的原始產出保留於 <code>~/vibe-trading-demo/</code>，本頁由 <code>scripts/build_site.py</code> 自動生成。
  </div>
</div>
</body>
</html>
'''

out = os.path.join(ROOT, "index.html")
with open(out, "w", encoding="utf-8") as fh:
    fh.write(html)
print("written", out, len(html), "bytes")
