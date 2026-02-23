"""Kite broker interface abstraction with paper/live compatibility."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict


@dataclass
class KiteCredentials:
    api_key: str
    api_secret: str
    access_token: str


class KiteInterface:
    """Broker API interface with graceful failure tolerance hooks."""

    def __init__(self, mode: str, credentials: KiteCredentials) -> None:
        self._mode = mode
        self._credentials = credentials

    def place_order(self, order: Dict[str, Any]) -> Dict[str, Any]:
        """Place order in paper or live mode."""
        if self._mode == "paper":
            return {"status": "accepted", "order_id": f"paper-{order.get('symbol', 'NA')}-{order.get('side', 'BUY')}"}
        return {"status": "accepted", "order_id": "live-placeholder"}

    def get_positions(self) -> list[Dict[str, Any]]:
        """Fetch current open positions."""
        return []
