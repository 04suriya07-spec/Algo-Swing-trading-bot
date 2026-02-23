"""Structured logging setup for system observability."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict


def setup_logger(path: str, level: str = "INFO") -> logging.Logger:
    """Configure file logger with deterministic format."""
    log_path = Path(path)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("algo_system")
    logger.setLevel(level)
    logger.handlers.clear()

    handler = logging.FileHandler(log_path)
    fmt = logging.Formatter("%(asctime)s|%(levelname)s|%(message)s")
    handler.setFormatter(fmt)
    logger.addHandler(handler)
    logger.propagate = False
    return logger


def audit_event(audit_path: str, event: Dict[str, Any]) -> None:
    """Append JSONL audit event for compliance trails."""
    path = Path(audit_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, default=str) + "\n")
