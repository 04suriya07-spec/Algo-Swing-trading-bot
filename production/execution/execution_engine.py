"""Production execution engine integrating signal, risk, and broker routing."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict

from production.broker.order_router import OrderRouter
from production.risk.global_risk_manager import GlobalRiskManager, RiskState
from production.risk.position_sizer import size_by_risk


@dataclass
class ExecutionContext:
    capital: float
    base_risk_pct: float


class ExecutionEngine:
    """Executes approved signals after risk firewall checks."""

    def __init__(self, risk_manager: GlobalRiskManager, router: OrderRouter) -> None:
        self._risk_manager = risk_manager
        self._router = router

    def process_signal(self, signal: Dict[str, Any], state: RiskState, ctx: ExecutionContext) -> Dict[str, Any]:
        """Process one signal into broker order or rejection."""
        allowed, reason = self._risk_manager.check(state)
        if not allowed:
            return {"status": "rejected", "reason": reason, "signal": signal}

        risk_pct = self._risk_manager.adjust_risk_pct(ctx.base_risk_pct, state.atr_pct)
        qty = size_by_risk(ctx.capital, risk_pct, signal["entry_price"], signal["stop_price"])
        if qty <= 0:
            return {"status": "rejected", "reason": "invalid_position_size", "signal": signal}

        order = {
            "symbol": signal["symbol"],
            "side": "BUY",
            "qty": qty,
            "price": signal["entry_price"],
            "type": "MARKET",
            "meta": {"stop": signal["stop_price"], "target": signal["target_price"]},
        }
        response = self._router.route(order)
        return {"status": "sent", "order": order, "broker_response": response}
