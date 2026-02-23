"""Data cleaning for NSE OHLCV pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import yaml


@dataclass(frozen=True)
class CleaningConfig:
    raw_path: Path
    cleaned_path: Path
    session_start: str
    session_end: str


class DataCleaner:
    """Applies deterministic cleaning rules to raw OHLCV data."""

    def __init__(self, config: CleaningConfig) -> None:
        self._config = config
        self._config.cleaned_path.mkdir(parents=True, exist_ok=True)

    def clean(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and normalize a raw OHLCV dataframe."""
        required = ["open", "high", "low", "close", "volume"]
        if any(col not in df.columns for col in required):
            raise ValueError(f"Input frame missing required columns: {required}")

        out = df.copy().sort_index()
        out.index = pd.DatetimeIndex(out.index)
        if out.index.tz is None:
            out.index = out.index.tz_localize("Asia/Kolkata")
        else:
            out.index = out.index.tz_convert("Asia/Kolkata")

        out = out.between_time(self._config.session_start, self._config.session_end)
        out = out[~out.index.duplicated(keep="first")]

        out["volume"] = out["volume"].fillna(0)
        for price_col in ["open", "high", "low", "close"]:
            out[price_col] = out[price_col].astype(float)
            out[price_col] = out[price_col].replace([np.inf, -np.inf], np.nan)

        out = out.dropna(subset=["open", "high", "low", "close"])
        bad_ohlc = (out["high"] < out[["open", "close", "low"]].max(axis=1)) | (
            out["low"] > out[["open", "close", "high"]].min(axis=1)
        )
        if bad_ohlc.any():
            raise ValueError("Corrupt OHLC rows detected during cleaning.")

        return out

    def load_raw(self, filename: str = "yahoo_ohlcv.parquet") -> pd.DataFrame:
        """Load raw data from pipeline storage."""
        path = self._config.raw_path / filename
        if not path.exists():
            raise FileNotFoundError(path)
        return pd.read_parquet(path)

    def save(self, df: pd.DataFrame, filename: str = "ohlcv_cleaned.parquet") -> Path:
        """Save cleaned frame to storage."""
        out_path = self._config.cleaned_path / filename
        df.to_parquet(out_path)
        return out_path


def load_config(settings_path: str = "config/settings.yaml") -> CleaningConfig:
    """Load cleaning settings from YAML config."""
    with open(settings_path, "r", encoding="utf-8") as handle:
        settings = yaml.safe_load(handle)
    return CleaningConfig(
        raw_path=Path(settings["data"]["paths"]["raw"]),
        cleaned_path=Path(settings["data"]["paths"]["cleaned"]),
        session_start=settings["data"]["session"]["start"],
        session_end=settings["data"]["session"]["end"],
    )


def run(settings_path: str = "config/settings.yaml") -> Path:
    """Run the data cleaning stage."""
    cfg = load_config(settings_path)
    cleaner = DataCleaner(cfg)
    raw = cleaner.load_raw()
    cleaned = cleaner.clean(raw)
    return cleaner.save(cleaned)


if __name__ == "__main__":
    output = run()
    print(f"Saved cleaned data to: {output}")
