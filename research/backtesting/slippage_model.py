"""Slippage modeling for backtests and Monte Carlo shocks."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SlippageModel:
    base_bps: float
    random_bps_std: float
    seed: int = 42

    def apply(self, price: float) -> float:
        """Apply deterministic pseudo-random slippage to execution price."""
        rng = np.random.default_rng(self.seed + int(price * 100))
        shock_bps = self.base_bps + rng.normal(0, self.random_bps_std)
        return price * (1 + shock_bps / 10000)
