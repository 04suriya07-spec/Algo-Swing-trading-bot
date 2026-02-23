"""Primary NIFTY swing trend strategy implementation."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class SwingTrendParams:
    pullback_threshold: float = 0.005
    rsi_lower: float = 45.0
    rsi_upper: float = 60.0
    stop_lookback: int = 5
    target_r_multiple: float = 2.0


class SwingTrendV1:
    """Rule-based swing strategy with daily trend filter and 2-hour entries."""

    def __init__(self, params: SwingTrendParams) -> None:
        self.params = params

    def generate_signals(self, entry_df: pd.DataFrame, trend_df: pd.DataFrame) -> pd.DataFrame:
        """Generate entry/exit parameters for candidate long trades."""
        trend = trend_df[["trend_up"]].copy()
        trend.index = trend.index.normalize()

        frame = entry_df.copy()
        frame["session_date"] = frame.index.normalize()
        frame = frame.join(trend, on="session_date")

        close_near_ema = (frame["close"] - frame["ema20"]).abs() / frame["close"] <= self.params.pullback_threshold
        rsi_ok = frame["rsi14"].between(self.params.rsi_lower, self.params.rsi_upper)
        breakout = frame["close"] > frame["high"].shift(1)

        frame["signal"] = (frame["trend_up"].fillna(False) & close_near_ema & rsi_ok & breakout).astype(int)
        frame["entry_price"] = frame["open"].shift(-1)
        frame["stop_price"] = frame["low"].rolling(self.params.stop_lookback).min()
        frame["risk_per_unit"] = frame["entry_price"] - frame["stop_price"]
        frame["target_price"] = frame["entry_price"] + frame["risk_per_unit"] * self.params.target_r_multiple

        valid = frame["risk_per_unit"] > 0
        frame.loc[~valid, "signal"] = 0

        return frame.drop(columns=["session_date"])
