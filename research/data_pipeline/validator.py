"""Validation checks for deterministic and continuous market data."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List

import pandas as pd
import yaml


@dataclass(frozen=True)
class ValidationConfig:
    cleaned_path: Path
    session_start: str
    session_end: str


@dataclass(frozen=True)
class ValidationReport:
    passed: bool
    issues: List[str]


class DataValidator:
    """Validates continuity and integrity of cleaned OHLCV data."""

    def __init__(self, config: ValidationConfig) -> None:
        self._config = config

    def validate(self, df: pd.DataFrame) -> ValidationReport:
        """Run validation suite and return report."""
        issues: List[str] = []
        if df.empty:
            issues.append("Dataframe is empty.")

        if not df.index.is_monotonic_increasing:
            issues.append("Index is not sorted ascending.")

        if df.index.duplicated().any():
            issues.append("Duplicate timestamps detected.")

        if df.index.tz is None:
            issues.append("Timestamps are timezone-naive.")

        required = ["open", "high", "low", "close", "volume"]
        missing = [c for c in required if c not in df.columns]
        if missing:
            issues.append(f"Missing columns: {missing}")

        if not missing:
            invalid = (df["low"] > df["high"]).any() or (df["open"] < 0).any() or (df["close"] < 0).any()
            if invalid:
                issues.append("Invalid OHLC values present.")

        if df.index.tz is not None:
            local = df.index.tz_convert("Asia/Kolkata")
            in_session = pd.Series(local).dt.time.between(
                pd.Timestamp(self._config.session_start).time(),
                pd.Timestamp(self._config.session_end).time(),
            )
            if not bool(in_session.all()):
                issues.append("Rows found outside NSE session hours.")

            minute_diff = local.to_series().diff().dropna().dt.total_seconds().div(60)
            gap_candidates = minute_diff[minute_diff > 60]
            if not gap_candidates.empty:
                issues.append(f"Detected potential timestamp gaps >60m: {len(gap_candidates)}")

        return ValidationReport(passed=not issues, issues=issues)

    def enforce(self, df: pd.DataFrame) -> None:
        """Raise error when validation fails."""
        report = self.validate(df)
        if not report.passed:
            raise ValueError("Validation failed: " + " | ".join(report.issues))


def load_config(settings_path: str = "config/settings.yaml") -> ValidationConfig:
    """Load validation config from settings file."""
    with open(settings_path, "r", encoding="utf-8") as handle:
        settings = yaml.safe_load(handle)
    return ValidationConfig(
        cleaned_path=Path(settings["data"]["paths"]["cleaned"]),
        session_start=settings["data"]["session"]["start"],
        session_end=settings["data"]["session"]["end"],
    )


def run(settings_path: str = "config/settings.yaml", filename: str = "ohlcv_cleaned.parquet") -> ValidationReport:
    """Run validation against cleaned dataset."""
    cfg = load_config(settings_path)
    df = pd.read_parquet(cfg.cleaned_path / filename)
    validator = DataValidator(cfg)
    report = validator.validate(df)
    if not report.passed:
        raise ValueError("Data validation failed: " + " | ".join(report.issues))
    return report


if __name__ == "__main__":
    result = run()
    print(f"Validation passed: {result.passed}")
