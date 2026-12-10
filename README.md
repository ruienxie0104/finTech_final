# finTech_final — OpenClaw × Vibe-Trading 期末報告

金融科技期末報告：在 OpenClaw 助理上串接 [Vibe-Trading](https://github.com/HKUDS/Vibe-Trading) MCP，
以台積電 `2330.TW` 驗證「均線策略 + 台股交易成本」的完整回測流程，並擴展成 **18 組回測**的實證研究。

## 線上版

<https://ruienxie0104.github.io/finTech_final/>

由 `scripts/build_site.py` 讀取 `runs/*/artifacts/` 自動生成 `index.html`（GitHub Pages，main 分支根目錄）。

## 研究範圍

| 面向 | 內容 |
| --- | --- |
| 主案例 | 2330.TW，MA20/60 黃金交叉，2025 全年，NT$500 萬 |
| 成本敏感度 | `execution_cost_multiplier` ×0 / ×1 / ×2 / ×3 / ×5 |
| 參數網格 | MA5/20、10/30、10/60、20/60、30/90、20/120、50/200 |
| 策略家族 | RSI-14（30/70）逆勢策略 |
| 跨標的 | 2330 台積電、2317 鴻海、2454 聯發科、0050 元大台灣50、三檔等權組合 |
| 跨年度 | 2023、2024、2025 |

## 內容

| 路徑 | 說明 |
| --- | --- |
| `驗收紀錄.md` | 完整驗收紀錄：環境、MCP 註冊、行情、回測設定、績效、成本明細、限制、工具呼叫紀錄 |
| `runs/<run>/config.json` | 各回測設定 |
| `runs/<run>/code/signal_engine.py` | 各回測策略程式（`SignalEngine` 契約實作） |
| `runs/<run>/artifacts/` | 回測輸出：`metrics.csv`、`trades.csv`、`fills.jsonl`、`equity.csv` |
| `backtest/` | 主案例的完整產出（含 `run_card.md`、OHLCV） |
| `index.html` | 報告網站（由 `scripts/build_site.py` 生成） |

## 關鍵結果

| 項目 | 數值 |
| --- | --- |
| 主案例總報酬 | **+55.09%**（零成本對照 +55.90%） |
| 最大回撤 | **−8.78%** |
| 夏普 / Calmar | 2.318 / 6.601 |
| 超額報酬（vs 買進持有） | +7.86% |
| 完整往返 | 1 次（2 筆成交） |
| 交易成本 | **NT$40,761**（手續費 17,815 + 證交稅 22,946），占初始資金 0.815% |

**三個主要發現**

1. **交易頻率是報酬的主要殺手。** MA5/20 做 7 趟付 NT$218,606 成本、報酬僅 +36.82%；MA20/60 做 1 趟付 NT$40,761、報酬 +55.09%。
2. **穩健性很差。** 同一條 MA20/60 規則在 2023 只賺 +2.39%（買進持有 +35.76%）、2024 只賺 +6.86%（買進持有 +85.29%）；換到聯發科甚至 −4.49%。
3. **成本對低頻策略影響有限。** 成本放大 5 倍，總報酬只從 55.90% 掉到 51.83%（−4.07 個百分點），因為只做了一趟交易。

## 重現方式

```bash
uv venv ~/.venvs/vibe-trading --python 3.12
~/.venvs/vibe-trading/bin/pip install "vibe-trading-ai==0.1.20"

openclaw mcp set vibe-trading '{"command":"'"$HOME"'/.venvs/vibe-trading/bin/vibe-trading-mcp","env":{"VIBE_TRADING_ALLOWED_RUN_ROOTS":"'"$HOME"'/vibe-trading-demo","VIBE_TRADING_ALLOWED_WRITE_ROOTS":"'"$HOME"'/vibe-trading-demo"},"timeout":120}'
openclaw gateway restart
```

在 `~/vibe-trading-demo/<run>/` 放好 `config.json` 與 `code/signal_engine.py`，呼叫 `backtest(run_dir=...)`。

重建網站：

```bash
python3 scripts/build_site.py
```

## 注意

- Vibe-Trading 台股引擎**不使用** generic `commission`，成本旋鈕為 `execution_cost_multiplier` 與 `extra_slippage_bps`。
- `warmup_bars` 與 `evaluation_start_date` 不可同時宣告，否則引擎直接拒絕（避免兩者互相矛盾）。
- 2025 年主案例僅進場一次、未觸發死叉出場，最大回撤來自持倉波動而非策略停損。
- 三檔等權組合的超額報酬（+26.78%）主要來自等權基準被弱勢股拉低，實際只成交台積電一筆，不宜解讀為分散效果。

研究與教學用途，非投資建議。
