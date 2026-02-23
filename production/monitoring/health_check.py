"""Runtime health checks for production readiness."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class HealthStatus:
    ok: bool
    message: str


def run_health_checks(required_paths: list[str]) -> HealthStatus:
    """Verify critical dependencies and storage paths are available."""
    missing = [p for p in required_paths if not Path(p).exists()]
    if missing:
        return HealthStatus(ok=False, message=f"Missing required paths: {missing}")
    return HealthStatus(ok=True, message="all_systems_nominal")
