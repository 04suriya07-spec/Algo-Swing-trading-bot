"""Signal orchestration for multi-strategy portfolio."""

from __future__ import annotations

from typing import Dict

import pandas as pd


class SignalEngine:
    """Aggregates strategy signals with capital allocation weights."""

    def __init__(self, allocations: Dict[str, float]) -> None:
        self._allocations = allocations

    def combine(self, strategy_signals: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """Combine weighted strategy signals into portfolio signal frame."""
        rows = []
        for name, df in strategy_signals.items():
            weight = self._allocations.get(name, 0.0)
            local = df[["signal", "entry_price", "stop_price", "target_price"]].copy()
            local["strategy"] = name
            local["weight"] = weight
            rows.append(local)
        if not rows:
            return pd.DataFrame(columns=["signal", "entry_price", "stop_price", "target_price", "strategy", "weight"])
        return pd.concat(rows).sort_index()
