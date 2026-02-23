"""Transaction cost model for Indian cash/futures-like execution simulation."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CostModel:
    brokerage_per_order: float
    stt_pct: float
    exchange_txn_pct: float
    gst_pct: float
    sebi_pct: float
    stamp_duty_pct: float

    def estimate_round_trip_cost(self, turnover: float) -> float:
        """Estimate round-trip cost for a trade on notional turnover."""
        brokerage = 2 * self.brokerage_per_order
        stt = turnover * self.stt_pct
        exch = turnover * self.exchange_txn_pct
        sebi = turnover * self.sebi_pct
        stamp = turnover * self.stamp_duty_pct
        gst = (brokerage + exch) * self.gst_pct
        return brokerage + stt + exch + sebi + stamp + gst
