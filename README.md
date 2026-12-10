# finTech_final — OpenClaw × Vibe-Trading 期末報告

金融科技期末報告：在 OpenClaw 助理上串接 [Vibe-Trading](https://github.com/HKUDS/Vibe-Trading) MCP，
以台積電 `2330.TW` 驗證「均線策略 + 台股交易成本」的回測流程。

## 內容

| 路徑 | 說明 |
| --- | --- |
|  `驗收紀錄.md` | 完整驗收紀錄：環境、MCP 註冊、行情、回測設定、績效、成本明細、注意事項 |
| `backtest/config.json` | 回測設定（MA20/MA60、2025 年、NT$500 萬） |
| `backtest/code/signal_engine.py` | 策略程式（`SignalEngine` 契約實作） |
| `backtest/artifacts/` | 回測輸出：`metrics.csv`、`trades.csv`、`fills.jsonl`、`equity.csv`、`ohlcv_2330.TW.csv` 等 |
| `backtest/run_card.md` | 引擎自動產生的 run card（含 config / strategy hash 與指標出處） |


## 線上版

<https://ruienxie0104.github.io/finTech_final/>

由 `scripts/build_site.py` 讀取 `backtest/artifacts/` 生成 `index.html`（GitHub Pages，main 分支根目錄）。
## 重現方式

```bash
python3 -m venv ~/.venvs/vibe-trading
~/.venvs/vibe-trading/bin/python -m pip install "vibe-trading-ai==0.1.20"
openclaw mcp set vibe-trading '{"command":"'"$HOME"'/.venvs/vibe-trading/bin/vibe-trading-mcp"}'
```

在指定 `run_dir` 放好 `config.json` 與 `code/signal_engine.py`，呼叫 `backtest(run_dir=...)`。

## 關鍵結果

- 行情：Yahoo/yfinance，`2330.TW`，還原除權息價
- 總報酬 **+55.09%**（零成本對照 +55.90%），最大回撤 **−8.78%**，完整往返 **1 次**
- 交易成本：整段 NT$40,761（手續費 17,815 + 證交稅 22,946），占初始資金 **0.815%**

## 注意

- Vibe-Trading 台股引擎不使用 generic `commission`，成本旋鈕為 `execution_cost_multiplier` 與 `extra_slippage_bps`。
- 2025 年此策略僅進場一次、未觸發死叉出場，最大回撤來自持倉波動而非策略停損。

研究與教學用途，非投資建議。
