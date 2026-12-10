from typing import Dict

import numpy as np
import pandas as pd


class SignalEngine:
    """RSI mean-reversion, long-only (Wilder RSI-14).

    Enter full long when RSI crosses back above 30 (leaving oversold),
    exit to flat when RSI crosses back below 70 (leaving overbought).
    Signal on bar t uses data up to bar t's close; the engine fills at
    the open of bar t+1, so no manual shift is applied.
    """

    def __init__(self, period: int = 14, low: float = 30.0, high: float = 70.0):
        self.period = period
        self.low = low
        self.high = high

    def generate(self, data_map: Dict[str, pd.DataFrame]) -> Dict[str, pd.Series]:
        out: Dict[str, pd.Series] = {}
        for code, df in data_map.items():
            close = df["close"].astype(float)
            delta = close.diff()
            gain = delta.clip(lower=0.0)
            loss = (-delta).clip(lower=0.0)
            # Wilder smoothing
            avg_gain = gain.ewm(alpha=1.0 / self.period, adjust=False, min_periods=self.period).mean()
            avg_loss = loss.ewm(alpha=1.0 / self.period, adjust=False, min_periods=self.period).mean()
            rs = avg_gain / avg_loss.replace(0.0, np.nan)
            rsi = (100.0 - 100.0 / (1.0 + rs)).fillna(50.0)

            prev = rsi.shift(1)
            valid = prev.notna()
            enter = valid & (prev <= self.low) & (rsi > self.low)
            exit_ = valid & (prev >= self.high) & (rsi < self.high)

            state = np.where(enter.to_numpy(), 1.0, np.where(exit_.to_numpy(), 0.0, np.nan))
            signal = pd.Series(state, index=df.index, dtype=float).ffill().fillna(0.0)
            out[code] = signal.clip(-1.0, 1.0)
        return out
