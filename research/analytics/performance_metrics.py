"""Performance metric suite for backtest evaluation."""

from __future__ import annotations

import numpy as np
import pandas as pd


def sharpe_ratio(equity: pd.Series, annualization: int = 252) -> float:
    """Compute annualized Sharpe ratio from equity curve."""
    rets = equity.pct_change().dropna()
    if rets.std() == 0 or rets.empty:
        return 0.0
    return float((rets.mean() / rets.std()) * np.sqrt(annualization))


def profit_factor(trades: pd.DataFrame) -> float:
    """Compute profit factor."""
    wins = trades.loc[trades["pnl"] > 0, "pnl"].sum()
    losses = trades.loc[trades["pnl"] < 0, "pnl"].sum()
    if losses == 0:
        return float("inf") if wins > 0 else 0.0
    return float(wins / abs(losses))


def comprehensive_metrics(trades: pd.DataFrame, equity_curve: pd.DataFrame) -> dict:
    """Compute complete reporting metrics."""
    if trades.empty or equity_curve.empty:
        return {
            "win_rate": 0.0,
            "profit_factor": 0.0,
            "sharpe_ratio": 0.0,
            "max_drawdown": 0.0,
            "expectancy": 0.0,
            "average_r_multiple": 0.0,
        }
    return {
        "win_rate": float((trades["pnl"] > 0).mean()),
        "profit_factor": profit_factor(trades),
        "sharpe_ratio": sharpe_ratio(equity_curve["equity"]),
        "max_drawdown": float(equity_curve["drawdown"].min()),
        "expectancy": float(trades["pnl"].mean()),
        "average_r_multiple": float(trades["r_multiple"].mean()),
    }
