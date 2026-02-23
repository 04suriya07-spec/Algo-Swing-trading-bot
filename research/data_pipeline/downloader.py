"""Historical and incremental data downloader for NSE research pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import pandas as pd
import yfinance as yf
import yaml


@dataclass(frozen=True)
class DownloadConfig:
    symbol: str
    interval: str
    start_date: str
    end_date: Optional[str]
    raw_path: Path


class YahooDownloader:
    """Downloader for Yahoo Finance OHLCV data with deterministic formatting."""

    def __init__(self, config: DownloadConfig) -> None:
        self._config = config
        self._config.raw_path.mkdir(parents=True, exist_ok=True)

    def fetch(self) -> pd.DataFrame:
        """Fetch OHLCV data and normalize schema."""
        df = yf.download(
            tickers=self._config.symbol,
            interval=self._config.interval,
            start=self._config.start_date,
            end=self._config.end_date,
            auto_adjust=False,
            progress=False,
            actions=False,
            threads=False,
        )
        if df.empty:
            raise ValueError(f"No data downloaded for symbol {self._config.symbol}.")

        df = df.rename(columns=str.lower)
        rename_map = {
            "open": "open",
            "high": "high",
            "low": "low",
            "close": "close",
            "volume": "volume",
        }
        df = df[list(rename_map.keys())].rename(columns=rename_map)
        df.index = pd.DatetimeIndex(df.index, tz="UTC").tz_convert("Asia/Kolkata")
        df = df.sort_index()
        df = df[~df.index.duplicated(keep="first")]
        return df

    def save(self, df: pd.DataFrame, filename: str = "yahoo_ohlcv.parquet") -> Path:
        """Persist downloaded frame to raw data storage."""
        out_path = self._config.raw_path / filename
        df.to_parquet(out_path)
        return out_path


class KiteIncrementalStore:
    """Storage helper for future Kite tick/intraday incremental ingest."""

    def __init__(self, live_path: Path) -> None:
        self._live_path = live_path
        self._live_path.mkdir(parents=True, exist_ok=True)

    def append_intraday(self, df: pd.DataFrame, filename: str = "kite_intraday.parquet") -> Path:
        """Append incremental records and de-duplicate by timestamp."""
        target = self._live_path / filename
        frame = df.copy()
        frame.index = pd.DatetimeIndex(frame.index, tz="Asia/Kolkata")
        if target.exists():
            current = pd.read_parquet(target)
            current.index = pd.DatetimeIndex(current.index).tz_convert("Asia/Kolkata")
            frame = pd.concat([current, frame], axis=0)
            frame = frame[~frame.index.duplicated(keep="last")].sort_index()
        frame.to_parquet(target)
        return target


def load_config(settings_path: str = "config/settings.yaml") -> DownloadConfig:
    """Load downloader configuration from YAML settings."""
    with open(settings_path, "r", encoding="utf-8") as handle:
        settings = yaml.safe_load(handle)
    return DownloadConfig(
        symbol=settings["data"]["symbol"],
        interval=settings["data"]["interval_raw"],
        start_date=settings["data"]["start_date"],
        end_date=settings["data"]["end_date"],
        raw_path=Path(settings["data"]["paths"]["raw"]),
    )


def run(settings_path: str = "config/settings.yaml") -> Path:
    """Execute complete Yahoo download flow."""
    cfg = load_config(settings_path)
    downloader = YahooDownloader(cfg)
    frame = downloader.fetch()
    return downloader.save(frame)


if __name__ == "__main__":
    output = run()
    print(f"Saved raw data to: {output}")
