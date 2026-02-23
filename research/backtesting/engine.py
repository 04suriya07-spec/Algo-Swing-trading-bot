"""Portfolio-aware backtest engine for multi-timeframe swing strategies."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

import pandas as pd

from research.backtesting.trade_simulator import Trade, TradeSimulator


@dataclass
class BacktestResult:
    equity_curve: pd.DataFrame
    trades: pd.DataFrame
    stats: Dict[str, float]


class BacktestEngine:
    """Runs deterministic backtests with risk controls and journaling."""

    def __init__(
        self,
        simulator: TradeSimulator,
        initial_capital: float,
        risk_pct: float,
        max_open_positions: int,
        consecutive_loss_pause: int,
    ) -> None:
        self._simulator = simulator
        self._initial_capital = initial_capital
        self._risk_pct = risk_pct
        self._max_open_positions = max_open_positions
        self._consecutive_loss_pause = consecutive_loss_pause

    def run(self, signals: pd.DataFrame) -> BacktestResult:
        """Execute backtest and return equity/trades/stats."""
        capital = self._initial_capital
        consec_losses = 0
        trades: List[Trade] = []
        curve_rows = []

        for ts, row in signals.iterrows():
            if consec_losses >= self._consecutive_loss_pause:
                curve_rows.append({"timestamp": ts, "equity": capital, "drawdown": 0.0})
                continue

            trade = self._simulator.simulate_trade(row, capital=capital, risk_pct=self._risk_pct)
            if trade is not None:
                capital += trade.pnl
                trades.append(trade)
                consec_losses = consec_losses + 1 if trade.pnl < 0 else 0

            curve_rows.append({"timestamp": ts, "equity": capital})

        equity = pd.DataFrame(curve_rows).set_index("timestamp")
        equity["peak"] = equity["equity"].cummax()
        equity["drawdown"] = (equity["equity"] - equity["peak"]) / equity["peak"]

        trades_df = pd.DataFrame([t.__dict__ for t in trades])
        stats = self._compute_stats(trades_df, equity)
        return BacktestResult(equity_curve=equity, trades=trades_df, stats=stats)

    @staticmethod
    def _compute_stats(trades: pd.DataFrame, equity: pd.DataFrame) -> Dict[str, float]:
        if trades.empty:
            return {k: 0.0 for k in ["win_rate", "profit_factor", "max_drawdown", "avg_r", "expectancy", "longest_loss_streak"]}

        wins = trades[trades["pnl"] > 0]
        losses = trades[trades["pnl"] < 0]
        win_rate = len(wins) / len(trades)
        profit_factor = wins["pnl"].sum() / abs(losses["pnl"].sum()) if not losses.empty else float("inf")
        max_dd = float(equity["drawdown"].min()) if not equity.empty else 0.0
        expectancy = float(trades["pnl"].mean())
        avg_r = float(trades["r_multiple"].mean())

        streak = 0
        max_streak = 0
        for pnl in trades["pnl"]:
            if pnl < 0:
                streak += 1
                max_streak = max(max_streak, streak)
            else:
                streak = 0

        return {
            "win_rate": float(win_rate),
            "profit_factor": float(profit_factor),
            "max_drawdown": max_dd,
            "avg_r": avg_r,
            "expectancy": expectancy,
            "longest_loss_streak": float(max_streak),
        }

    @staticmethod
    def persist(result: BacktestResult, out_dir: str = "logs") -> tuple[Path, Path]:
        """Persist equity and trade journal outputs."""
        output = Path(out_dir)
        output.mkdir(parents=True, exist_ok=True)
        eq_path = output / "equity_curve.csv"
        trade_path = output / "trade_journal.csv"
        result.equity_curve.to_csv(eq_path)
        result.trades.to_csv(trade_path, index=False)
        return eq_path, trade_path
