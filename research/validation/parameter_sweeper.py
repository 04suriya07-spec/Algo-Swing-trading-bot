"""Deterministic parameter sweeper for strategy robustness."""

from __future__ import annotations

from dataclasses import asdict
from itertools import product
from typing import Iterable, List

import pandas as pd

from research.strategies.swing_trend_v1 import SwingTrendParams


def sweep_parameters(
    pullback_values: Iterable[float],
    rsi_lowers: Iterable[float],
    rsi_uppers: Iterable[float],
    stop_lookbacks: Iterable[int],
    target_rs: Iterable[float],
) -> pd.DataFrame:
    """Generate full parameter grid deterministically."""
    rows: List[dict] = []
    for params in product(pullback_values, rsi_lowers, rsi_uppers, stop_lookbacks, target_rs):
        conf = SwingTrendParams(
            pullback_threshold=params[0],
            rsi_lower=params[1],
            rsi_upper=params[2],
            stop_lookback=params[3],
            target_r_multiple=params[4],
        )
        rows.append(asdict(conf))
    return pd.DataFrame(rows)
