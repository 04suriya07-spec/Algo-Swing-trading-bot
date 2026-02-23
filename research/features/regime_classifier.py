"""Market regime classification for adaptive risk control."""

from __future__ import annotations

import pandas as pd


def classify_regime(df: pd.DataFrame) -> pd.DataFrame:
    """Classify trend and volatility regimes for each bar."""
    out = df.copy()
    out["trend_regime"] = pd.Series("neutral", index=out.index)
    out.loc[out["close"] > out.get("ema200", out["close"]), "trend_regime"] = "bull"
    out.loc[out["close"] < out.get("ema200", out["close"]), "trend_regime"] = "bear"

    if "realized_vol_20" in out.columns:
        median_vol = out["realized_vol_20"].median(skipna=True)
        out["vol_regime"] = (out["realized_vol_20"] > median_vol).map({True: "high", False: "low"})
    else:
        out["vol_regime"] = "unknown"

    return out
