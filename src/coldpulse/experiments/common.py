"""Shared experiment context: load raw data once, build datasets on demand (no caching of results)."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from coldpulse.config import load_audit_config, load_json, repo_root
from coldpulse.preprocess.dataset import build_dataset
from coldpulse.preprocess.events import load_events
from coldpulse.preprocess.series import clean_observations, load_sensor_frames


@dataclass
class Context:
    data_dir: Path
    pp: dict
    audit_cfg: dict
    events: pd.DataFrame
    obs: dict
    _cache: dict = field(default_factory=dict)

    def targets(self) -> list[tuple[str, str]]:
        t = self.pp["targets"]
        return [(t["primary"], "primary")] + [(s, "secondary") for s in t["secondary"]] + [(s, "comparison") for s in t["comparison"]]

    def resolution(self, name: str) -> dict:
        return next(r for r in self.pp["resolutions"] if r["name"] == name)

    def dataset(self, target: str, res_name: str, use_events: bool = True) -> pd.DataFrame:
        key = (target, res_name, use_events)
        if key not in self._cache:
            r = self.resolution(res_name)
            self._cache[key] = build_dataset(self.obs, target, self.pp["reference_sensors"][target], self.events, self.pp,
                                             r["step_s"], r["agg"], self.audit_cfg["nominal_sampling_s"], use_events)
        return self._cache[key]


def load_context(data_dir: Path | None = None, pp_path: Path | None = None) -> Context:
    root = repo_root()
    data_dir = Path(data_dir or root / "data" / "raw")
    pp = load_json(pp_path or root / "configs" / "preprocess.json")
    audit_cfg = load_audit_config()
    raw = load_sensor_frames(data_dir, "raw")
    needed = {s for t in pp["targets"]["secondary"] + pp["targets"]["comparison"] + [pp["targets"]["primary"]]
              for s in [t] + pp["reference_sensors"][t]}
    obs = {sid: clean_observations(raw[sid], audit_cfg) for sid in sorted(needed)}
    return Context(data_dir, pp, audit_cfg, load_events(data_dir / "experiment_actions.csv"), obs)
