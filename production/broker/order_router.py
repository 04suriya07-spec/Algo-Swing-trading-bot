"""Order routing with retry for broker API instability tolerance."""

from __future__ import annotations

import time
from typing import Any, Dict

from production.broker.kite_interface import KiteInterface


class OrderRouter:
    """Routes orders via broker interface with retry policy."""

    def __init__(self, broker: KiteInterface, max_retries: int, retry_delay_sec: int) -> None:
        self._broker = broker
        self._max_retries = max_retries
        self._retry_delay_sec = retry_delay_sec

    def route(self, order: Dict[str, Any]) -> Dict[str, Any]:
        """Attempt order submission with controlled retries."""
        last_error: Exception | None = None
        for _ in range(self._max_retries):
            try:
                return self._broker.place_order(order)
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                time.sleep(self._retry_delay_sec)
        raise RuntimeError(f"Order routing failed: {last_error}")
