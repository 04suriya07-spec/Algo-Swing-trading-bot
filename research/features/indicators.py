"""Technical indicator computation module."""

from __future__ import annotations

import numpy as np
import pandas as pd


def ema(series: pd.Series, period: int) -> pd.Series:
    """Compute exponential moving average."""
    return series.ewm(span=period, adjust=False, min_periods=period).mean()


def rsi(series: pd.Series, period: int = 14) -> pd.Series:
    """Compute Wilder RSI."""
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
    """Compute Average True Range."""
    high_low = df["high"] - df["low"]
    high_close = (df["high"] - df["close"].shift(1)).abs()
    low_close = (df["low"] - df["close"].shift(1)).abs()
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()


def apply_core_indicators(entry_df: pd.DataFrame, trend_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Attach strategy-required indicators to entry and trend frames."""
    entry = entry_df.copy()
    trend = trend_df.copy()

    entry["ema20"] = ema(entry["close"], 20)
    entry["rsi14"] = rsi(entry["close"], 14)

    trend["ema50"] = ema(trend["close"], 50)
    trend["ema200"] = ema(trend["close"], 200)
    trend["trend_up"] = (trend["close"] > trend["ema200"]) & (trend["ema50"] > trend["ema200"])

    return entry, trend
