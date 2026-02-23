"""Global risk firewall that overrides strategy and execution decisions."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RiskState:
    capital: float
    day_start_capital: float
    week_start_capital: float
    consecutive_losses: int
    open_positions: int
    current_exposure_pct: float
    system_drawdown_pct: float
    atr_pct: float


@dataclass(frozen=True)
class RiskLimits:
    daily_loss_limit_pct: float
    weekly_drawdown_limit_pct: float
    max_system_drawdown_pct: float
    consecutive_loss_cooldown: int
    max_positions: int
    max_exposure_limit_pct: float
    vol_reduction_enabled: bool
    atr_threshold_pct: float
    reduction_factor: float


class GlobalRiskManager:
    """Centralized risk gatekeeper."""

    def __init__(self, limits: RiskLimits) -> None:
        self._limits = limits

    def check(self, state: RiskState) -> tuple[bool, str]:
        """Return whether trading is allowed and reason when blocked."""
        daily_pnl_pct = (state.capital - state.day_start_capital) / state.day_start_capital
        weekly_pnl_pct = (state.capital - state.week_start_capital) / state.week_start_capital

        if daily_pnl_pct <= -abs(self._limits.daily_loss_limit_pct):
            return False, "daily_loss_limit"
        if weekly_pnl_pct <= -abs(self._limits.weekly_drawdown_limit_pct):
            return False, "weekly_drawdown_limit"
        if state.system_drawdown_pct <= -abs(self._limits.max_system_drawdown_pct):
            return False, "system_drawdown_kill_switch"
        if state.consecutive_losses >= self._limits.consecutive_loss_cooldown:
            return False, "consecutive_loss_cooldown"
        if state.open_positions >= self._limits.max_positions:
            return False, "max_positions"
        if state.current_exposure_pct >= self._limits.max_exposure_limit_pct:
            return False, "max_exposure"
        return True, "ok"

    def adjust_risk_pct(self, base_risk_pct: float, atr_pct: float) -> float:
        """Apply volatility-aware size reduction."""
        if self._limits.vol_reduction_enabled and atr_pct > self._limits.atr_threshold_pct:
            return base_risk_pct * self._limits.reduction_factor
        return base_risk_pct
