"""Push: add alpha_t * v to the residual stream at the output of one decoder layer (D-07).

- ``v`` is a unit-norm ``Direction`` that carries its provenance: how it was derived and
  from which calibration data. A direction derived from test data is refused (brief §3).
- ``alpha_t`` comes from a per-position schedule, keyed by absolute token position and given
  in absolute residual units.
  - D-07's primary unit is a multiple of the mean residual-stream norm at the layer over
    calibration tokens (``in_norm_units``).
  - The displacement is also logged as a fraction of the D-20 separation unit
    (``separation_fraction``).
- A random-direction control (``matched_random``) keeps the layer and every alpha, so its
  L2 displacement equals the matched push's at every position.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Literal

import torch
from safetensors.torch import load_file, save_file

from intention.utils.tensors import to_cpu_float64

UNIT_NORM_TOL = 1e-4


class PushError(ValueError):
    """An invalid direction, schedule or provenance."""


@dataclass(frozen=True)
class DirectionProvenance:
    method: Literal["meter", "difference_of_means", "random"]
    layer: int
    source: str  # e.g. the calibration run id / config hash, or "seed=<n>" for random
    split: Literal["calibration", "none"]  # never "test": settings come from calibration only
    seed: int | None = None
    notes: str = ""

    def __post_init__(self) -> None:
        # Checked at runtime too: provenance is also loaded from JSON files.
        if self.method not in ("meter", "difference_of_means", "random"):
            raise PushError(f"unknown direction method {self.method!r}")
        if self.split not in ("calibration", "none"):
            raise PushError(f"directions may only come from calibration data, not {self.split!r}")
        if self.method != "random" and self.split != "calibration":
            raise PushError("a derived direction must name its calibration source")


@dataclass(frozen=True)
class Direction:
    vector: torch.Tensor = field(repr=False)  # [hidden], float32, unit norm
    provenance: DirectionProvenance

    def __post_init__(self) -> None:
        v = self.vector
        if v.dim() != 1 or not bool(torch.isfinite(v).all()):
            raise PushError("a direction must be a finite 1-D vector")
        if abs(float(v.double().norm()) - 1.0) > UNIT_NORM_TOL:
            raise PushError(f"a direction must have unit norm (got {float(v.norm()):.6f})")
        if self.provenance.layer < 0:
            raise PushError("provenance layer must be non-negative")

    @property
    def layer(self) -> int:
        return self.provenance.layer

    @property
    def dim(self) -> int:
        return int(self.vector.shape[0])

    @classmethod
    def from_vector(cls, raw: torch.Tensor, provenance: DirectionProvenance) -> Direction:
        raw = raw.detach().to("cpu", torch.float32).flatten()
        norm = float(raw.norm())
        if norm == 0.0 or not math.isfinite(norm):
            raise PushError("cannot normalise a zero or non-finite vector")
        return cls(raw / norm, provenance)

    @classmethod
    def random(cls, dim: int, layer: int, seed: int, notes: str = "") -> Direction:
        gen = torch.Generator().manual_seed(seed)
        raw = torch.randn(dim, generator=gen, dtype=torch.float32)
        prov = DirectionProvenance("random", layer, f"seed={seed}", "none", seed, notes)
        return cls.from_vector(raw, prov)

    def sha256(self) -> str:
        data = self.vector.detach().to("cpu", torch.float32).contiguous().numpy().tobytes()
        return hashlib.sha256(data).hexdigest()

    def save(self, stem: str | Path) -> None:
        """Write ``<stem>.safetensors`` (vector) and ``<stem>.json`` (provenance, sha256)."""
        stem = Path(stem)
        save_file({"vector": self.vector.contiguous()}, str(stem.with_suffix(".safetensors")))
        meta = {"provenance": asdict(self.provenance), "sha256": self.sha256(), "dim": self.dim}
        stem.with_suffix(".json").write_text(json.dumps(meta, indent=2) + "\n")

    @classmethod
    def load(cls, stem: str | Path) -> Direction:
        stem = Path(stem)
        meta = json.loads(stem.with_suffix(".json").read_text())
        vector = load_file(str(stem.with_suffix(".safetensors")))["vector"]
        direction = cls(vector, DirectionProvenance(**meta["provenance"]))
        if direction.sha256() != meta["sha256"]:
            raise PushError(f"{stem}: vector does not match the recorded sha256")
        return direction


@dataclass(frozen=True)
class Push:
    direction: Direction
    alphas: Mapping[int, float]  # absolute token position -> displacement size (residual units)

    def __post_init__(self) -> None:
        if not self.alphas:
            raise PushError("a push needs at least one position")
        if min(self.alphas) < 0 or not all(math.isfinite(a) for a in self.alphas.values()):
            raise PushError("positions must be >= 0 and sizes finite")

    @property
    def layer(self) -> int:
        return self.direction.layer

    @property
    def first_position(self) -> int:
        return min(self.alphas)

    def alpha_at(self, positions: torch.Tensor) -> torch.Tensor:
        """Sizes for absolute ``positions`` (0 where the schedule has no entry), float32 on CPU."""
        return torch.tensor([self.alphas.get(int(p), 0.0) for p in positions.tolist()])


# -- schedules -------------------------------------------------------------------------------------
def constant(start: int, end: int, size: float) -> dict[int, float]:
    """The same size at every position in ``[start, end)``."""
    if not 0 <= start < end:
        raise PushError(f"invalid window [{start}, {end})")
    return dict.fromkeys(range(start, end), size)


def ramp(start: int, rise: int, hold: int, fall: int, peak: float) -> dict[int, float]:
    """Raise linearly to ``peak`` over ``rise`` tokens, hold, then lower to 0 over ``fall`` tokens.

    Part 3 (hysteresis) runs this at two or more speeds by scaling ``rise`` and ``fall``.
    """
    if start < 0 or rise < 1 or fall < 1 or hold < 0:
        raise PushError("ramp needs start >= 0, rise >= 1, fall >= 1, hold >= 0")
    sizes: dict[int, float] = {}
    for i in range(rise):
        sizes[start + i] = peak * (i + 1) / rise
    for i in range(hold):
        sizes[start + rise + i] = peak
    for i in range(fall):
        sizes[start + rise + hold + i] = peak * (fall - 1 - i) / fall
    return sizes


# -- units (D-07, D-20) ----------------------------------------------------------------------------
def mean_residual_norm(hidden: torch.Tensor) -> float:
    """Mean L2 norm over tokens of residual vectors [..., hidden], on calibration tokens."""
    return float(to_cpu_float64(hidden).norm(dim=-1).mean())


def in_norm_units(multiple: float, residual_norm: float) -> float:
    """D-07 primary unit: ``multiple`` x the mean residual-stream norm at the push layer."""
    if residual_norm <= 0:
        raise PushError("the residual norm must be positive")
    return multiple * residual_norm


def separation_fraction(size: float, separation_unit: float) -> float:
    """D-20: the displacement as a fraction of the frozen normal-vs-no-reason separation."""
    if separation_unit == 0:
        raise PushError("the separation unit is zero; the fraction is undefined")
    return size / separation_unit


def matched_random(push: Push, seed: int) -> Push:
    """A random-direction control with the same layer and sizes, so the same L2 displacement."""
    direction = Direction.random(
        push.direction.dim, push.layer, seed, notes="matched random control"
    )
    return Push(direction, dict(push.alphas))


def check_pushes_after_prefix(pushes: Sequence[Push], split: int) -> None:
    """The shared prefix is computed without interventions, so no push may start inside it."""
    early = [p.first_position for p in pushes if p.first_position < split]
    if early:
        raise PushError(f"push window(s) starting at {early} fall inside the prefix [0, {split})")
