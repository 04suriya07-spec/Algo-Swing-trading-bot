"""Trade simulation engine with partial fill and gap/slippage support."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from research.backtesting.cost_model import CostModel
from research.backtesting.slippage_model import SlippageModel


@dataclass
class Trade:
    entry_time: pd.Timestamp
    exit_time: pd.Timestamp
    entry_price: float
    exit_price: float
    qty: int
    pnl: float
    r_multiple: float
    reason: str


class TradeSimulator:
    """Simulates fills and lifecycle of trades from strategy signals."""

    def __init__(
        self,
        slippage: SlippageModel,
        costs: CostModel,
        partial_fill_probability: float = 0.15,
        seed: int = 42,
    ) -> None:
        self._slippage = slippage
        self._costs = costs
        self._partial_fill_probability = partial_fill_probability
        self._rng = np.random.default_rng(seed)

    def _filled_qty(self, target_qty: int) -> int:
        if self._rng.random() < self._partial_fill_probability:
            return max(1, int(target_qty * self._rng.uniform(0.4, 0.9)))
        return target_qty

    def simulate_trade(self, row: pd.Series, capital: float, risk_pct: float) -> Trade | None:
        """Simulate a single trade from signal row."""
        if int(row.get("signal", 0)) != 1:
            return None

        entry_px = float(row["entry_price"])
        stop_px = float(row["stop_price"])
        target_px = float(row["target_price"])
        risk_per_unit = entry_px - stop_px
        if risk_per_unit <= 0:
            return None

        risk_cap = capital * risk_pct
        target_qty = max(1, int(risk_cap / risk_per_unit))
        qty = self._filled_qty(target_qty)

        fill_entry = self._slippage.apply(entry_px)
        low = float(row["low"])
        high = float(row["high"])

        if low <= stop_px:
            exit_px = self._slippage.apply(stop_px)
            reason = "stop"
        elif high >= target_px:
            exit_px = self._slippage.apply(target_px)
            reason = "target"
        else:
            exit_px = self._slippage.apply(float(row["close"]))
            reason = "time"

        gross = (exit_px - fill_entry) * qty
        turnover = (fill_entry + exit_px) * qty
        net = gross - self._costs.estimate_round_trip_cost(turnover)
        r_mult = net / (risk_per_unit * qty)

        return Trade(
            entry_time=row.name,
            exit_time=row.name,
            entry_price=fill_entry,
            exit_price=exit_px,
            qty=qty,
            pnl=net,
            r_multiple=r_mult,
            reason=reason,
        )
