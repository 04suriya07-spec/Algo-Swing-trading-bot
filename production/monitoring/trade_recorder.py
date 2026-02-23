"""Trade journal persistence module."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Mapping

import pandas as pd


def record_trades(path: str, trades: Iterable[Mapping[str, object]]) -> Path:
    """Append trades to journal CSV."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    new_df = pd.DataFrame(list(trades))
    if new_df.empty:
        return out
    if out.exists():
        current = pd.read_csv(out)
        new_df = pd.concat([current, new_df], ignore_index=True)
    new_df.to_csv(out, index=False)
    return out
