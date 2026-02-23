"""Equity curve analytics."""

from __future__ import annotations

import pandas as pd


def equity_statistics(equity_curve: pd.DataFrame) -> dict:
    """Compute equity growth and stability statistics."""
    if equity_curve.empty:
        return {"cagr": 0.0, "volatility": 0.0, "total_return": 0.0}

    start = equity_curve["equity"].iloc[0]
    end = equity_curve["equity"].iloc[-1]
    total_return = (end / start) - 1 if start != 0 else 0.0

    periods = max(len(equity_curve), 1)
    years = periods / 252
    cagr = (end / start) ** (1 / years) - 1 if start > 0 and years > 0 else 0.0
    vol = equity_curve["equity"].pct_change().std() * (252**0.5)

    return {"cagr": float(cagr), "volatility": float(vol), "total_return": float(total_return)}
