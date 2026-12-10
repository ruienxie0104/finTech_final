from typing import Dict

import numpy as np
import pandas as pd


class SignalEngine:
    """MA20 / MA60 crossover, long-only.

    Enter full long when MA20 closes above MA60 (golden cross),
    exit to flat when MA20 closes below MA60 (death cross).
    The signal on bar t uses data up to bar t's close; the engine
    fills it at the open of bar t+1, so no manual shift is applied.
    """

    def __init__(self, fast: int = 50, slow: int = 200):
        self.fast = fast
        self.slow = slow

    def generate(self, data_map: Dict[str, pd.DataFrame]) -> Dict[str, pd.Series]:
        out: Dict[str, pd.Series] = {}
        for code, df in data_map.items():
            close = df["close"].astype(float)
            ma_fast = close.rolling(self.fast, min_periods=self.fast).mean()
            ma_slow = close.rolling(self.slow, min_periods=self.slow).mean()

            diff = ma_fast - ma_slow
            prev_diff = diff.shift(1)
            valid = diff.notna() & prev_diff.notna()

            golden = valid & (prev_diff <= 0) & (diff > 0)
            death = valid & (prev_diff >= 0) & (diff < 0)

            state = np.where(golden.to_numpy(), 1.0, np.where(death.to_numpy(), 0.0, np.nan))
            signal = pd.Series(state, index=df.index, dtype=float).ffill().fillna(0.0)
            out[code] = signal.clip(-1.0, 1.0)
        return out
