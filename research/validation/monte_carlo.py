"""Monte Carlo robustness simulations for trade outcome uncertainty."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class MonteCarloConfig:
    iterations: int
    slippage_shock_bps: float
    gap_shock_pct_std: float
    seed: int = 42


class MonteCarloTester:
    """Performs reshuffling and shock-based Monte Carlo simulation."""

    def __init__(self, config: MonteCarloConfig) -> None:
        self._config = config

    def simulate(self, trades: pd.DataFrame, initial_capital: float) -> pd.DataFrame:
        """Run Monte Carlo simulations on trade PnL series."""
        if trades.empty:
            return pd.DataFrame(columns=["ending_equity", "max_drawdown", "risk_of_ruin"])

        rng = np.random.default_rng(self._config.seed)
        base_pnl = trades["pnl"].to_numpy()
        records = []

        for _ in range(self._config.iterations):
            shuffled = rng.permutation(base_pnl)
            slippage_noise = rng.normal(0, self._config.slippage_shock_bps / 10000, size=len(shuffled))
            gap_noise = rng.normal(0, self._config.gap_shock_pct_std, size=len(shuffled))
            shocked = shuffled * (1 - slippage_noise + gap_noise)
            equity = initial_capital + np.cumsum(shocked)
            peaks = np.maximum.accumulate(equity)
            drawdowns = (equity - peaks) / peaks
            records.append(
                {
                    "ending_equity": float(equity[-1]),
                    "max_drawdown": float(drawdowns.min()),
                    "risk_of_ruin": float((equity <= initial_capital * 0.5).any()),
                }
            )
        return pd.DataFrame(records)

    @staticmethod
    def summary(results: pd.DataFrame) -> dict:
        """Summarize key robustness outputs."""
        if results.empty:
            return {"worst_case_drawdown": 0.0, "return_ci_95": (0.0, 0.0), "risk_of_ruin": 0.0}
        return {
            "worst_case_drawdown": float(results["max_drawdown"].min()),
            "return_ci_95": (
                float(results["ending_equity"].quantile(0.025)),
                float(results["ending_equity"].quantile(0.975)),
            ),
            "risk_of_ruin": float(results["risk_of_ruin"].mean()),
        }
