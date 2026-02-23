"""Drawdown analytics utilities."""

from __future__ import annotations

import pandas as pd


def drawdown_table(equity_curve: pd.DataFrame) -> pd.DataFrame:
    """Generate drawdown episodes table."""
    if equity_curve.empty:
        return pd.DataFrame(columns=["start", "trough", "recovery", "depth"])

    eq = equity_curve.copy()
    eq["peak"] = eq["equity"].cummax()
    eq["dd"] = (eq["equity"] - eq["peak"]) / eq["peak"]

    in_dd = False
    start = trough = recovery = None
    depth = 0.0
    rows = []

    for idx, row in eq.iterrows():
        if row["dd"] < 0 and not in_dd:
            in_dd = True
            start = idx
            trough = idx
            depth = float(row["dd"])
        elif in_dd and row["dd"] < depth:
            depth = float(row["dd"])
            trough = idx
        elif in_dd and row["dd"] >= 0:
            recovery = idx
            rows.append({"start": start, "trough": trough, "recovery": recovery, "depth": depth})
            in_dd = False

    return pd.DataFrame(rows)
