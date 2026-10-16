"""The toy mouse's configuration, read from ``configs/bio/toy_mouse.yaml``, and the record
every run carries: its seed, the commit and the configuration's hash."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.utils.hashing import stable_hash

CONFIG_PATH = REPO_ROOT / "configs" / "bio" / "toy_mouse.yaml"

Range = tuple[float, float]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Trial(_Strict):
    sample_s: float = Field(gt=0)
    delay_s: float = Field(gt=0)
    cue_c0: float
    z0_sd: float = Field(ge=0)
    silenced_fraction: float = Field(ge=0, le=1)


class Push(_Strict):
    g_step: float = Field(gt=0)
    target_abs_z: float = Field(gt=0)
    window_s: float = Field(gt=0)


class Protocol(_Strict):
    onset_after_delay_start_s: float = Field(ge=0)
    full_s: float = Field(gt=0)
    ramp_s: float = Field(ge=0)


class Outcome(_Strict):
    rewind_within: float = Field(gt=0)
    pause_within: float = Field(gt=0)


class Cells(_Strict):
    per_session: int = Field(gt=0)
    mix: dict[str, float]
    sigmoid_slope: Range
    sigmoid_midpoint: Range
    bump_centre: Range
    bump_width: Range
    depth: Range
    cap_hz: float = Field(gt=0)
    fs_fraction: float = Field(ge=0, lt=1)
    baseline_card: str

    @model_validator(mode="after")
    def _mix_is_complete(self) -> Cells:
        if set(self.mix) != {"sigmoid", "bump", "flat"} or abs(sum(self.mix.values()) - 1) > 1e-9:
            raise ValueError("cells.mix needs sigmoid, bump and flat shares summing to 1")
        return self


class Sweep(_Strict):
    edge: list[float]
    full: list[float]
    floor_mw: list[float]
    min_dip_s: list[float]


class Laser(_Strict):
    sample_rate_hz: float = Field(gt=0)
    step_peak_mw: float = Field(gt=0)
    sinusoid_peak_mw: float = Field(gt=0)
    sinusoid_hz: float = Field(gt=0)
    trace_end_s: float = Field(gt=0)
    noise_json: str
    sweep: Sweep


class Grid(_Strict):
    landscapes: list[str]
    cells: list[int]
    trials: list[int]
    sigma: list[float]
    seeds: int = Field(gt=0)


class ToyConfig(_Strict):
    dt_s: float = Field(gt=0)
    z_bound: float = Field(gt=0)
    landscapes: dict[str, dict[str, float]]
    trial: Trial
    push: Push
    protocols: dict[str, Protocol]
    outcome: Outcome
    cells: Cells
    laser: Laser
    grid: Grid

    @property
    def steps(self) -> int:
        """Euler steps from sample onset to the go cue."""
        return round((self.trial.sample_s + self.trial.delay_s) / self.dt_s)

    def config_hash(self) -> str:
        return stable_hash(self.model_dump(mode="json"))


def repo_path(path: str) -> Path:
    """A configured path, relative to the repository root unless it is absolute."""
    return REPO_ROOT / path


def load_config(path: Path = CONFIG_PATH) -> ToyConfig:
    data: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8"))
    return ToyConfig.model_validate(data)


def run_record(
    config: ToyConfig, seed: int, *, commit: str | None = None, **settings: Any
) -> dict[str, Any]:
    """What every toy run records: the seed, the commit, the configuration's hash and the
    run's own settings, such as the landscape, the noise and the cell count. A long run
    passes the commit it read at its start, before its own output made the tree dirty."""
    return {
        "seed": seed,
        "commit": commit or git_commit(REPO_ROOT),
        "config_hash": config.config_hash(),
        **settings,
    }
