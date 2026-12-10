# Backtest Run Card

Generated: 2026-12-10T02:39:10.642456Z
Run directory: `/Users/ryan/vibe-trading-demo/tsmc-ma20-60-2025`

## Backtest Summary
- codes: ['2330.TW']
- start_date: 2024-09-01
- end_date: 2025-12-31
- interval: 1D
- engine: daily
- initial_cash: 5000000
- source: auto

## Reproducibility
- config_hash: `c01ea47b1a6f816fd231459ff827e9012cd64cc1fa263480446f31afa8c08521`
- strategy_hash: `bc48adc1f9406cdf17152a719a33745d92258e895a94c487e1a6e039b772c1b4`

## Model provenance
- config.json: Unknown
- code/signal_engine.py: Unknown
- Training cutoff: Unknown

## Data Sources
- yahoo

## Metrics
- final_value: 7754396.773919379
- total_return: 0.550879354783876
- annual_return: 0.5792581953571754
- max_drawdown: -0.08775568026342459
- sharpe: 2.318010270821183
- calmar: 6.6008
- sortino: 3.8072
- win_rate: 1.0
- profit_loss_ratio: None
- profit_factor: None
- max_consecutive_loss: 0
- avg_holding_days: 151.0
- trade_count: 1
- benchmark_return: 0.472262
- excess_return: 0.078617
- information_ratio: 0.0863
- tracking_error: 0.251713
- benchmark_beta: 0.4039
- avg_turnover: 0.004066
- total_turnover: 0.983993
- omega_ratio: 1.6156613437569427
- tail_ratio: 1.1903196028546117
- return_skew: 0.16072540060464463
- return_kurtosis: 2.1278559859831905
- benchmark_kind: equal_weight
- benchmark_label: equal-weight basket (2330.TW)
- unfilled_plan_rejections: 0
- target_change_count: 1
- rebalance_executed_bars: 0
- rebalance_executed_fills: 0
- rebalance_realized_turnover: 0.0
- rebalance_turnover_mean: 0.5
- rebalance_turnover_max: 0.5
- position_adjustment: hold
- rebalance_tolerance: 0.0
- dropped_target_adjustment_count: 0
- risk_xray_hhi: 1.0
- risk_xray_effective_n: 1.0
- risk_xray_annualized_vol: 0.32912709909800636
- risk_xray_max_drawdown: -0.3051465706789598
- risk_xray_avg_invested: 0.6099405573632963

## Structured metrics

Non-scalar metrics, which the `metrics` block cannot hold - carried so they can be inspected by key instead of only as a flattened count.

- unfilled_plan_rejections_by_symbol: {}
- by_symbol: {"2330.TW": {"avg_pnl": 2795158.05, "count": 1, "total_pnl": 2795158.05, "win_rate": 1.0}}
- by_exit_reason: {"end_of_backtest": {"count": 1, "total_pnl": 2795158.05}}
- dropped_target_adjustments: []

## Validation
- Not present.

## Warnings
- Config keys unused by selected TaiwanEquityEngine: 'commission'. These settings do not affect this engine; its defaults still apply.
- no benchmark requested; benchmark-relative metrics use the equal-weight basket (2330.TW)
- No strategy model provenance was recorded for config.json; writer identity is unknown.
- No strategy model provenance was recorded for code/signal_engine.py; writer identity is unknown.
- Training cutoff for unknown model is unknown; assume results may reflect what the model remembers.

## Execution records
- backtest (ok): 2026-12-10T02:39:10.309892Z → 2026-12-10T02:39:10.642329Z; args sha256 `344364fe7d47fbc6b6437926af422727f85c815e137d03d2379f79541892a36c`, result sha256 `cb4711474a66dfcb6a3049966ed3903827b5e7295d7c502f3db661de7a1560f9`

## Metric evidence
- final_value: `artifacts/metrics.csv`, column `final_value`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- total_return: `artifacts/metrics.csv`, column `total_return`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- annual_return: `artifacts/metrics.csv`, column `annual_return`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- max_drawdown: `artifacts/metrics.csv`, column `max_drawdown`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- sharpe: `artifacts/metrics.csv`, column `sharpe`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- calmar: `artifacts/metrics.csv`, column `calmar`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- sortino: `artifacts/metrics.csv`, column `sortino`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- win_rate: `artifacts/metrics.csv`, column `win_rate`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- max_consecutive_loss: `artifacts/metrics.csv`, column `max_consecutive_loss`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- avg_holding_days: `artifacts/metrics.csv`, column `avg_holding_days`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- trade_count: `artifacts/metrics.csv`, column `trade_count`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- benchmark_return: `artifacts/metrics.csv`, column `benchmark_return`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- excess_return: `artifacts/metrics.csv`, column `excess_return`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- information_ratio: `artifacts/metrics.csv`, column `information_ratio`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- tracking_error: `artifacts/metrics.csv`, column `tracking_error`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- benchmark_beta: `artifacts/metrics.csv`, column `benchmark_beta`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- avg_turnover: `artifacts/metrics.csv`, column `avg_turnover`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- total_turnover: `artifacts/metrics.csv`, column `total_turnover`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- omega_ratio: `artifacts/metrics.csv`, column `omega_ratio`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- tail_ratio: `artifacts/metrics.csv`, column `tail_ratio`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- return_skew: `artifacts/metrics.csv`, column `return_skew`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- return_kurtosis: `artifacts/metrics.csv`, column `return_kurtosis`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- benchmark_kind: `artifacts/metrics.csv`, column `benchmark_kind`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- benchmark_label: `artifacts/metrics.csv`, column `benchmark_label`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- unfilled_plan_rejections: `artifacts/metrics.csv`, column `unfilled_plan_rejections`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- target_change_count: `artifacts/metrics.csv`, column `target_change_count`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- rebalance_executed_bars: `artifacts/metrics.csv`, column `rebalance_executed_bars`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- rebalance_executed_fills: `artifacts/metrics.csv`, column `rebalance_executed_fills`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- rebalance_realized_turnover: `artifacts/metrics.csv`, column `rebalance_realized_turnover`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- rebalance_turnover_mean: `artifacts/metrics.csv`, column `rebalance_turnover_mean`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- rebalance_turnover_max: `artifacts/metrics.csv`, column `rebalance_turnover_max`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- position_adjustment: `artifacts/metrics.csv`, column `position_adjustment`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- rebalance_tolerance: `artifacts/metrics.csv`, column `rebalance_tolerance`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- dropped_target_adjustment_count: `artifacts/metrics.csv`, column `dropped_target_adjustment_count`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- risk_xray_hhi: `artifacts/metrics.csv`, column `risk_xray_hhi`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- risk_xray_effective_n: `artifacts/metrics.csv`, column `risk_xray_effective_n`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- risk_xray_annualized_vol: `artifacts/metrics.csv`, column `risk_xray_annualized_vol`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- risk_xray_max_drawdown: `artifacts/metrics.csv`, column `risk_xray_max_drawdown`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`
- risk_xray_avg_invested: `artifacts/metrics.csv`, column `risk_xray_avg_invested`, data row 1, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`

## Artifacts
- `artifacts/equity.csv` (21778 bytes, sha256 `35a397f3d8e275044200048138bb7ded3f6ad228791453ffde58b710f3c56253`)
- `artifacts/fills.jsonl` (582 bytes, sha256 `8e9934e54d67a92886adc888d9c6ef1c7953c49bb4baab8af0b6cb1811d212b8`)
- `artifacts/metrics.csv` (1133 bytes, sha256 `cf44b5eff622157ed991ba146c7193457c9f1abc9675cc9160bfb84c9a5cd639`)
- `artifacts/ohlcv_2330.TW.csv` (30718 bytes, sha256 `56457ed9213634ecae2848515dbdf2f4ed750a1dc042e64d39b0e10076416111`)
- `artifacts/positions.csv` (5905 bytes, sha256 `26e60239b51f3839b8b56daf455823ab5e7b69bbece76108a1328c188cff198d`)
- `artifacts/rebalance_notes.json` (634 bytes, sha256 `f735cbbae975e50b30e32ce884eb8c6ab2188839c63668c5b99bc692ef29ad0d`)
- `artifacts/rebalance_notes.md` (313 bytes, sha256 `213db1475e35176f760652f797afade033d615689f21b47bae1ac776d05b4575`)
- `artifacts/risk_xray.json` (3109 bytes, sha256 `980f0fa0cd0486ffbc4e62c9fc81032fbde91cf25a9e0d2920e00852b6ab5a8a`)
- `artifacts/risk_xray.md` (1323 bytes, sha256 `d182bfb6fd6ff646ee835e9617d1494d1d28ef348d154d3bd5dd1f3e6000b1b9`)
- `artifacts/target_positions.csv` (3648 bytes, sha256 `483074da20c8322646fa64b560270c49306338d741fa50cbb6c1d25a0c942ddd`)
- `artifacts/trades.csv` (258 bytes, sha256 `d4652d8c8d429eb06182f512124636d65ca29dee8d9a2e5aaca2895f81091db5`)
- `code/signal_engine.py` (1361 bytes, sha256 `bc48adc1f9406cdf17152a719a33745d92258e895a94c487e1a6e039b772c1b4`)
- `config.json` (422 bytes, sha256 `c01ea47b1a6f816fd231459ff827e9012cd64cc1fa263480446f31afa8c08521`)
