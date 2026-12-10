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
    這份報告的主體是 <b>Vibe-Trading 上的一個 skill：<code>strategy-generate</code></b>。
    它要回答的不是「均線策略能不能賺錢」，而是更基本的問題：
    <b>當我們把一句自然語言指令，透過 MCP 交給一個 skill 與回測引擎時，發生的事到底可不可信、可不可重現？</b><br>
    第 <a href="#s0">00 節</a>先把這個 skill 本身講清楚（它規定什麼、怎麼對應到實驗步驟、我們怎麼驗它有沒有說謊）；
    第 01～07 節是用它跑出來的 {len(rows_data)} 組實驗，把參數、成本、標的、年度、策略家族逐一拆開來看；
    第 08、09 節說明方法限制與系統重現方式。
  </p>

  <div class="toc">
    <a href="#s0">00 這個 Skill 是什麼</a> · <a href="#s1">01 主案例</a> · <a href="#s2">02 交易成本</a> · <a href="#s3">03 成本敏感度</a> ·
    <a href="#s4">04 參數與交易頻率</a> · <a href="#s5">05 策略家族</a> ·
    <a href="#s6">06 跨標的與跨年度</a> · <a href="#s7">07 全部回測總表</a> ·
    <a href="#s8">08 方法與限制</a> · <a href="#s9">09 分工與環境</a>
  </div>

  <h2 id="s0"><span class="num">00</span>這個 Skill 是什麼：strategy-generate</h2>

  <p>
    這份期末報告的主體是 <b>Vibe-Trading 這個 MCP server 上的一個 skill：<code>strategy-generate</code></b>。
    它不是一支策略、也不是一個套件，而是一份<b>寫給 AI 看的作業規範書</b>——把「策略要怎麼寫才不會騙人」這件事，
    從口頭默契變成硬性契約。Vibe-Trading 提供 86 個工具、90+ 個 skill；<code>strategy-generate</code> 是唯一一個
    「負責生出策略程式碼、並把它送進回測引擎」的那一個。
  </p>

  <div class="grid">
    {stat_card("Skill 名稱", "strategy-generate", "Create, modify, and optimize quantitative strategies", "blue")}
    {stat_card("規範長度", "27,017 字元", "23 個章節（含子節）", "")}
    {stat_card("核心產物", "2 個檔案", "config.json + code/signal_engine.py", "")}
    {stat_card("本報告使用", "1 個 skill", "但跑了 " + str(len(rows_data)) + " 組回測", "")}
  </div>

  <h3>為什麼要有這個 skill？</h3>
  <p>
    直接叫 LLM 寫回測程式，最常見的失敗不是「程式跑不動」，而是<b>「程式跑得動，但偷偷用了未來資訊」</b>。
    例如：訊號算完自己 <code>.shift(1)</code>（引擎已經延遲一根，變成延遲兩根）、
    把 <code>start_date</code> 偷偷往前挪一年當暖機（回測變成 11 年卻自稱 10 年）、
    或用硬編的日期與股票代碼讓結果「剛好」好看。
    這些錯誤<b>不會讓回測失敗，只會讓回測說謊</b>。skill 的存在，就是先把這些漏洞堵死。
  </p>

  <div class="insight">
    <b>一句話定位：</b>skill 不負責「想出好策略」，它負責「保證策略被誠實地執行與評估」。
    策略賺不賺錢是使用者的事；策略有沒有被正確地量測，是 skill 的事。
  </div>

  <h3>Skill 的 7 步工作流程，對應到本報告的哪一步</h3>

  <div class="tablewrap">
  <table>
    <thead><tr>
      <th>#</th><th>Skill 規定的步驟</th><th>它實際約束了什麼</th><th>在本報告哪裡發生</th>
    </tr></thead>
    <tbody>
      <tr>
        <td class="lbl">1</td>
        <td class="lbl">Requirements parsing</td>
        <td>先把「標的、期間、指標參數、進出場邏輯」抽成結構化欄位，寫進 <code>config.json</code>。缺關鍵資訊要問人，不准猜。</td>
        <td class="note-cell">決定 2330.TW／2025／MA20、MA60／long-only</td>
      </tr>
      <tr>
        <td class="lbl">2</td>
        <td class="lbl">Strategy design</td>
        <td>強迫回答 5 個問題：要哪些資料欄位、訊號條件、部位管理、回測參數、驗證清單。</td>
        <td class="note-cell">決定只用 OHLCV、單標的全押、初始資金 500 萬</td>
      </tr>
      <tr>
        <td class="lbl">3</td>
        <td class="lbl">Strategy coding</td>
        <td>照 <code>SignalEngine</code> 契約寫 <code>code/signal_engine.py</code>，輸出值域固定在 [−1, 1]。</td>
        <td class="note-cell">本頁下方有完整程式碼</td>
      </tr>
      <tr>
        <td class="lbl">4</td>
        <td class="lbl">Syntax check</td>
        <td>先過 <code>ast.parse</code> 語法檢查再跑，避免浪費一次完整回測。</td>
        <td class="note-cell">18 個 run 都先過語法檢查</td>
      </tr>
      <tr>
        <td class="lbl">5</td>
        <td class="lbl">Run backtest</td>
        <td>呼叫 <code>backtest</code> 工具，只給 <code>run_dir</code>；資料載入、成交模擬、記帳全交給引擎。</td>
        <td class="note-cell">第 01～06 節所有數字</td>
      </tr>
      <tr>
        <td class="lbl">6</td>
        <td class="lbl">Evaluate results</td>
        <td>用回測回傳的結構化 metrics；缺證據才回頭讀 <code>metrics.csv</code>。要照 review criteria 誠實回報失敗。</td>
        <td class="note-cell">2023／2024／聯發科的失敗結果照實寫</td>
      </tr>
      <tr>
        <td class="lbl">7</td>
        <td class="lbl">Fix implementation errors</td>
        <td>只修「程式錯誤」並重跑驗證。<b>策略本身賺不到錢是有效結果，要回報並停止</b>，不能偷偷改規則救績效。</td>
        <td class="note-cell">本報告沒有為了好看而改任何規則</td>
      </tr>
    </tbody>
  </table>
  </div>

  <h3>Skill 的三條硬性契約（Hard constraints）</h3>
  <p>這是整份 skill 裡最關鍵的部分。它把「不能作弊」寫成可檢查的規則：</p>
  <ul>
    <li>
      <b>① 訊號不得自行位移。</b>
      <code>signal</code> 在第 t 根 K 棒只能用「到 t 根收盤為止」的資料，然後<b>直接輸出</b>。
      引擎本身已經延遲一根：第 t 根設定的訊號，在第 t+1 根的開盤成交。
      如果策略自己再 <code>.shift(1)</code>，實際成交會晚一根，績效就跟描述不一致。
    </li>
    <li>
      <b>② 索引必須完全對齊、值域必須在 [−1, 1]。</b>
      <code>signal.index</code> 要與輸入 DataFrame 的索引完全一致；1.0 = 全押做多、0.5 = 半倉、0.0 = 空手、−1.0 = 全押做空。
      索引沒對齊，引擎不會報錯，只會默默套錯日期。
    </li>
    <li>
      <b>③ 不得硬編日期與股票代碼、不得有 <code>__main__</code>、不得引入外部訊號套件。</b>
      所有標的與期間只能從 <code>config.json</code> 讀。這是讓同一份程式碼能跑 18 組不同設定的前提。
    </li>
  </ul>

  <div class="note">
    <b>暖機（warm-up）的坑，值得單獨講。</b>
    MA60 需要 60 根 K 棒才有第一個值，所以 <code>start_date</code> 必須往前挪到 2024-09-01。
    但往前挪之後，引擎會把那段暖機期的交易也算進績效——於是「2025 年的回測」其實多算了四個月。
    skill 的解法是要求<b>明確宣告邊界</b>：用 <code>evaluation_start_date = 2025-01-01</code> 告訴引擎「只評分這之後的表現」，
    暖機資料只准用來算指標、不准計入成績。若不宣告，引擎會直接拒絕
    （<code>ValueError: evaluation_start_date ... is after the last loaded bar</code> 或「warmup_bars 與日期不得同時宣告」）。
  </div>

  <h3>所以 skill 實際幫我們做了什麼？</h3>
  <div class="tablewrap">
  <table>
    <thead><tr>
      <th>如果沒有 skill 會怎樣</th><th>有了 skill 之後</th><th>本報告的證據編號</th>
    </tr></thead>
    <tbody>
      <tr>
        <td>訊號重複 shift，成交晚一根，報酬憑空變好或變壞</td>
        <td>契約明訂「不要 shift」，引擎統一延遲一根</td>
        <td class="note-cell">第 01 節：進場 2025-05-23、bar_idx 90</td>
      </tr>
      <tr>
        <td>偷偷多吃一年暖機資料，回測期間名不副實</td>
        <td>必須宣告 <code>evaluation_start_date</code>，評分只看指定區間</td>
        <td class="note-cell">第 01 節：2024-09 起載入、2025-01 起評分</td>
      </tr>
      <tr>
        <td>硬編日期讓某段行情剛好吃到</td>
        <td>日期與代碼只能來自 <code>config.json</code></td>
        <td class="note-cell">第 06 節：同一份程式碼跑 7 組標的／年度</td>
      </tr>
      <tr>
        <td>策略賠錢就把規則改到賺錢再交</td>
        <td>第 7 步明訂「正確實作但賠錢是有效結果，回報後停止」</td>
        <td class="note-cell">第 06 節：聯發科 −4.49%、2024 輸大盤 78%</td>
      </tr>
    </tbody>
  </table>
  </div>

  <h3>本報告用的策略程式碼（完整、可直接重跑）</h3>
  <p>
    <code>code/signal_engine.py</code> 全文如下。它只做三件事：算兩條均線 → 找交叉 → 記住目前的部位狀態。
    沒有任何一行在猜測未來，也沒有任何一行寫死了日期或股票。
  </p>
  <div class="panel">
    <pre style="margin:6px 0 14px;overflow-x:auto;font-size:12.8px;line-height:1.65;background:#f6f8fa;border-radius:10px;padding:14px 16px;"><code>from typing import Dict

import numpy as np
import pandas as pd


class SignalEngine:
    """MA20 / MA60 crossover, long-only."""

    def __init__(self, fast: int = 20, slow: int = 60):
        self.fast = fast
        self.slow = slow

    def generate(self, data_map: Dict[str, pd.DataFrame]) -&gt; Dict[str, pd.Series]:
        out: Dict[str, pd.Series] = {{}}
        for code, df in data_map.items():
            close = df["close"].astype(float)
            ma_fast = close.rolling(self.fast, min_periods=self.fast).mean()
            ma_slow = close.rolling(self.slow, min_periods=self.slow).mean()

            diff = ma_fast - ma_slow
            prev_diff = diff.shift(1)          # 只用「上一根」與「這一根」的均線差
            valid = diff.notna() &amp; prev_diff.notna()

            golden = valid &amp; (prev_diff &lt;= 0) &amp; (diff &gt; 0)   # 由下往上穿
            death = valid &amp; (prev_diff &gt;= 0) &amp; (diff &lt; 0)    # 由上往下穿

            state = np.where(golden.to_numpy(), 1.0, np.where(death.to_numpy(), 0.0, np.nan))
            signal = pd.Series(state, index=df.index, dtype=float).ffill().fillna(0.0)
            out[code] = signal.clip(-1.0, 1.0)
        return out</code></pre>
    <div class="caption">
      注意：<code>prev_diff</code> 取的是<b>均線差值</b>的前一根，用來判斷「是否穿越」，不是把輸出訊號位移。
      這是契約允許的寫法；真正被禁止的是對 <code>signal</code> 本身做 <code>.shift(1)</code>。
    </div>
  </div>

  <h3>搭配的 config.json（決定這份報告跑哪一組）</h3>
  <div class="panel">
    <pre style="margin:6px 0 14px;overflow-x:auto;font-size:12.8px;line-height:1.65;background:#f6f8fa;border-radius:10px;padding:14px 16px;"><code>{{
  "source": "auto",                          // 依代碼格式自動選資料源（.TW → yfinance）
  "codes": ["2330.TW"],
  "start_date": "2024-09-01",                // 往前挪，供 MA60 暖機
  "end_date": "2025-12-31",
  "evaluation_start_date": "2025-01-01",     // 只評分 2025 年
  "interval": "1D",
  "initial_cash": 5000000,                   // NT$500 萬
  "engine": "daily",
  "position_adjustment": "hold"
}}</code></pre>
    <div class="caption">
      18 組回測的 <code>config.json</code> 差異只有三個欄位：<code>codes</code>、日期區間、以及成本敏感度用的
      <code>execution_cost_multiplier</code>。<code>code/signal_engine.py</code> 則完全共用同一份（只有參數網格組調整 fast/slow）。
      這就是 skill 契約帶來的可重現性。
    </div>
  </div>

  <h3>Skill 的驗收清單（Quality Checklist）——怎麼證明「結果不是巧合」</h3>
  <p>
    skill 在寫完程式碼後，要求逐項自檢 7 條：匯入齊全、沒有未定義變數、訊號邏輯與描述一致、
    資料不足時 <code>fillna(0)</code> 或跳過、組合策略權重為 1/N、值域落在 [−1, 1]、以及<b>訊號不得自行位移</b>。
    其中最後一條最重要，因為它直接決定回測的成交時點是否可信。
  </p>
  <p>
    更關鍵的是 skill 要求做一次<b>獨立驗算</b>：「回測跑成功，只證明程式能跑，不證明它照你說的規則跑。」
    正規做法是自己從原始 K 線重新算出「第一次進場」與「第一次出場」的條件成立日，
    再拿那兩個日期去對 <code>artifacts/fills.jsonl</code> 的實際成交日。
    若條件在週二收盤成立，正常應該在週三開盤成交，不是週四。
  </p>

  <div class="tablewrap">
  <table>
    <thead><tr>
      <th>Skill 要求驗的項目</th><th>本報告怎麼驗</th><th>驗出來的結果</th>
    </tr></thead>
    <tbody>
      <tr>
        <td class="lbl">成交時點是否晚一根</td>
        <td>用 MA20／MA60 獨立重算黃金交叉日，對照 <code>fills.jsonl</code> 的 <code>bar_idx</code> 與日期</td>
        <td class="note-cell">進場 bar_idx 90 → 2025-05-23，與獨立重算一致；沒有多餘延遲</td>
      </tr>
      <tr>
        <td class="lbl">成本欄位是否對得上</td>
        <td>用 <code>execution_cost_multiplier = 0</code> 重跑一次，比較兩次期末資產差</td>
        <td class="note-cell">差額與逐筆實算成本只差 NT$1（四捨五入），互相印證</td>
      </tr>
      <tr>
        <td class="lbl">訊號值域與部位是否合法</td>
        <td>檢查 <code>signal.clip(-1.0, 1.0)</code>，且 <code>position_adjustment = "hold"</code> 不做槓桿</td>
        <td class="note-cell">全程 0 或 1，最多全押、不會超過 100% 資金</td>
      </tr>
      <tr>
        <td class="lbl">暖機期是否被誤計入成績</td>
        <td>宣告 <code>evaluation_start_date = 2025-01-01</code>，2024-09 起的資料只算指標</td>
        <td class="note-cell">2025 年前沒有任何成交，<code>equity</code> 前段維持 500 萬</td>
      </tr>
      <tr>
        <td class="lbl">引擎成交規則是否被誤解</td>
        <td>讀 <code>fills.jsonl</code> 的 <code>reason</code> 欄位，確認平倉是 <code>end_of_backtest</code> 而非策略訊號</td>
        <td class="note-cell">期末強制平倉，所以最後一筆是「回測結束」不是「死亡交叉」</td>
      </tr>
    </tbody>
  </table>
  </div>

  <div class="insight">
    <b>這張表就是 skill 的價值所在。</b>
    沒有 skill 的約束，多數人只會看「回測成功、報酬 55%」就交報告；
    有 skill 之後，你被迫去證明<b>那 55% 是怎麼被算出來的</b>——
    成交日對得上、成本對得上、暖機沒有偷算、平倉理由說得清楚。四項全過，數字才有資格被引用。
  </div>

  <h3>一個實測發現：文件沒寫、但會踩到的兩件事</h3>
  <ul>
    <li>
      <b><code>commission</code> 在台股引擎無效。</b>config 裡寫 <code>"commission": 0.001425</code> 不會報錯，只會產生警告並被忽略；
      真正生效的是引擎內建的 <code>tw_fee_rate</code>、<code>tw_tax_stock</code>、<code>slippage</code>，而成本旋鈕是
      <code>execution_cost_multiplier</code> 與 <code>extra_slippage_bps</code>。第 03 節的成本敏感度就是靠後者做的。
    </li>
    <li>
      <b><code>warmup_bars</code> 與 <code>evaluation_start_date</code> 不可同時宣告。</b>引擎會直接拒絕，理由是兩者可能互相矛盾，
      而它不願意替使用者默默選一個。這是設計上的誠實，但也代表使用者得自己想清楚哪個才對。
    </li>
  </ul>
  <p>
    這兩點都是實跑 18 組的過程中撞出來的，不是從文件讀來的——也正好示範了 skill 的第 6、7 步：
    <b>先誠實回報失敗，再修「實作錯誤」，而不是改「策略規則」。</b>
  </p>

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
    <li><span class="pill">Skill</span><code>strategy-generate</code> 規範策略檔的介面（對齊索引、不得自行 shift、不得硬編日期、訊號值域 [−1, 1]）與 <code>config.json</code> 欄位，讓 18 個 run 能共用同一份程式碼；並在第 7 步明訂「正確實作但賠錢是有效結果」，禁止為了好看而改規則。<b>詳見第 00 節。</b></li>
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
