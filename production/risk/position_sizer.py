"""Risk-based position sizing."""

from __future__ import annotations


def size_by_risk(capital: float, risk_pct: float, entry_price: float, stop_price: float) -> int:
    """Compute quantity from fixed fraction risk model."""
    risk_amount = capital * risk_pct
    per_unit_risk = entry_price - stop_price
    if per_unit_risk <= 0:
        return 0
    return max(1, int(risk_amount / per_unit_risk))
