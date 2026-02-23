"""Volatility feature extraction utilities."""

from __future__ import annotations

import numpy as np
import pandas as pd

from research.features.indicators import atr


def realized_volatility(close: pd.Series, window: int = 20, annualization: int = 252) -> pd.Series:
    """Compute annualized realized volatility from log returns."""
    log_ret = np.log(close / close.shift(1))
    return log_ret.rolling(window=window, min_periods=window).std() * np.sqrt(annualization)


def volatility_features(df: pd.DataFrame, atr_period: int = 14) -> pd.DataFrame:
    """Append ATR and ATR percentage columns."""
    out = df.copy()
    out["atr"] = atr(out, period=atr_period)
    out["atr_pct"] = out["atr"] / out["close"]
    out["realized_vol_20"] = realized_volatility(out["close"], window=20)
    return out
