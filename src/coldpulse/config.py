"""Paths and configuration loading (no machine-specific paths)."""
from __future__ import annotations

import json
import logging
from pathlib import Path

LOG_FORMAT = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"


def repo_root() -> Path:
    """Repository root, derived from this file's location (src/coldpulse/config.py)."""
    return Path(__file__).resolve().parents[2]


def load_json(path: str | Path) -> dict:
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Config file not found: {path}")
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def load_dataset_config(path: str | Path | None = None) -> dict:
    return load_json(path or repo_root() / "configs" / "dataset.json")


def load_audit_config(path: str | Path | None = None) -> dict:
    return load_json(path or repo_root() / "configs" / "audit.json")


def setup_logging(level: int = logging.INFO) -> None:
    logging.basicConfig(level=level, format=LOG_FORMAT)
