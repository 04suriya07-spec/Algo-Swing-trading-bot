"""Drawdown guard and kill-switch rules."""

from __future__ import annotations

import pandas as pd


def system_drawdown(equity_curve: pd.Series) -> float:
    """Compute max drawdown as a negative ratio."""
    if equity_curve.empty:
        return 0.0
    peaks = equity_curve.cummax()
    dd = (equity_curve - peaks) / peaks
    return float(dd.min())


def kill_switch_triggered(equity_curve: pd.Series, max_drawdown_pct: float) -> bool:
    """True when system drawdown breaches threshold."""
    return system_drawdown(equity_curve) <= -abs(max_drawdown_pct)
