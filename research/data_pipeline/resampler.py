"""Resampling utilities for entry and trend timeframe generation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import yaml


@dataclass(frozen=True)
class ResampleConfig:
    cleaned_path: Path
    resampled_path: Path
    entry_timeframe: str
    trend_timeframe: str


class SessionResampler:
    """Resamples cleaned intraday data with session-aware OHLC aggregation."""

    def __init__(self, config: ResampleConfig) -> None:
        self._config = config
        self._config.resampled_path.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _ohlc_resample(df: pd.DataFrame, timeframe: str) -> pd.DataFrame:
        agg = {
            "open": "first",
            "high": "max",
            "low": "min",
            "close": "last",
            "volume": "sum",
        }
        out = df.resample(timeframe, label="right", closed="right").agg(agg)
        out = out.dropna(subset=["open", "high", "low", "close"])
        return out

    def build_entry_frame(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate 2-hour entry candles."""
        return self._ohlc_resample(df, self._config.entry_timeframe)

    def build_trend_frame(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate daily trend candles."""
        return self._ohlc_resample(df, self._config.trend_timeframe)

    def save(self, entry_df: pd.DataFrame, trend_df: pd.DataFrame) -> tuple[Path, Path]:
        """Persist both entry and trend frames."""
        entry_path = self._config.resampled_path / "entry_2h.parquet"
        trend_path = self._config.resampled_path / "trend_1d.parquet"
        entry_df.to_parquet(entry_path)
        trend_df.to_parquet(trend_path)
        return entry_path, trend_path


def load_config(settings_path: str = "config/settings.yaml") -> ResampleConfig:
    """Load resampling config from YAML."""
    with open(settings_path, "r", encoding="utf-8") as handle:
        settings = yaml.safe_load(handle)
    return ResampleConfig(
        cleaned_path=Path(settings["data"]["paths"]["cleaned"]),
        resampled_path=Path(settings["data"]["paths"]["resampled"]),
        entry_timeframe=settings["resampling"]["entry_timeframe"],
        trend_timeframe=settings["resampling"]["trend_timeframe"],
    )


def run(settings_path: str = "config/settings.yaml") -> tuple[Path, Path]:
    """Run resampling stage."""
    cfg = load_config(settings_path)
    source = pd.read_parquet(cfg.cleaned_path / "ohlcv_cleaned.parquet")
    source.index = pd.DatetimeIndex(source.index)
    if source.index.tz is None:
        source.index = source.index.tz_localize("Asia/Kolkata")
    resampler = SessionResampler(cfg)
    entry_df = resampler.build_entry_frame(source)
    trend_df = resampler.build_trend_frame(source)
    return resampler.save(entry_df, trend_df)


if __name__ == "__main__":
    e, t = run()
    print(f"Saved entry={e} trend={t}")
