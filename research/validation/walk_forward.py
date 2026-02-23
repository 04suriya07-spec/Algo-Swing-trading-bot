"""Walk-forward validation framework."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List

import pandas as pd


@dataclass(frozen=True)
class WalkForwardConfig:
    train_bars: int
    test_bars: int
    step_bars: int


class WalkForwardValidator:
    """Rolling train/test evaluation with parameter refit hook."""

    def __init__(self, config: WalkForwardConfig) -> None:
        self._config = config

    def run(
        self,
        df: pd.DataFrame,
        fit_fn: Callable[[pd.DataFrame], Dict[str, float]],
        test_fn: Callable[[pd.DataFrame, Dict[str, float]], Dict[str, float]],
    ) -> pd.DataFrame:
        """Execute walk-forward splits and scoring."""
        rows: List[dict] = []
        i = 0
        n = len(df)
        while i + self._config.train_bars + self._config.test_bars <= n:
            train = df.iloc[i : i + self._config.train_bars]
            test = df.iloc[i + self._config.train_bars : i + self._config.train_bars + self._config.test_bars]
            best_params = fit_fn(train)
            metrics = test_fn(test, best_params)
            rows.append(
                {
                    "train_start": train.index[0],
                    "train_end": train.index[-1],
                    "test_start": test.index[0],
                    "test_end": test.index[-1],
                    "stability_score": metrics.get("win_rate", 0.0) * metrics.get("profit_factor", 0.0),
                    **metrics,
                }
            )
            i += self._config.step_bars
        return pd.DataFrame(rows)
