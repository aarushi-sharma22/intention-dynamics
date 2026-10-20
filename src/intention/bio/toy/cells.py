"""From the ball to cells (Stage 1 brief, section 2.4, D-84, D-85).

Each cell maps the ball's position to a firing rate in Hz. A sigmoid cell fires
r0 (1 + d s tanh(k (z - m))), a bump cell r0 (1 - d + 2 d exp(-(z - mu)^2 / (2 omega^2))), and a
flat cell r0, with every rate capped at ``cap_hz``. The sign s is +1 or -1 at equal odds,
and k, m, mu, omega and the depth d are drawn uniformly from the configured ranges. The
mix of shapes is applied exactly, by count, to each session's cells. The baseline r0 is
log-normal with mu_ln = ln(median) and sigma_ln = ln(Q3 / Q1) / 1.349, from the per-unit
mean firing rate on the Inagaki card (D-85). In the mixed variant, a share of the cells
is labelled FS: sigmoids whose sign is opposite to the majority of the session's other
sigmoids, with baselines from the same distribution.

Spikes are an inhomogeneous Poisson process at the simulator's step: the count in each
step is Poisson with mean rate x dt, at the ball's position at the step's start. Each
cell's spikes come from its own seed, so a cell fires the same way in every subsample.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import numpy.typing as npt

from intention.bio.toy.config import ToyConfig, repo_path

Array = npt.NDArray[np.float64]
#: The interquartile range of a standard normal, used to turn a quartile ratio into a
#: log-normal sigma.
NORMAL_IQR = 1.349
SHAPES = ("sigmoid", "bump", "flat")


def card_rates(path: Path) -> tuple[float, float, float]:
    """(median, 25th percentile, 75th percentile) in Hz from the per-unit mean firing rate
    table of a data card."""
    text = path.read_text(encoding="utf-8")
    section = text.split("### Per-unit mean firing rate", 1)
    if len(section) < 2:
        raise ValueError(f"{path} has no per-unit mean firing rate section")
    header = re.search(r"^\| units with a rate .*$", section[1], re.M)
    if header is None:
        raise ValueError(f"{path}: the rate table is missing")
    lines = section[1][header.start() :].splitlines()
    names = [c.strip() for c in lines[0].strip("|").split("|")]
    values = [c.strip() for c in lines[2].strip("|").split("|")]
    row = dict(zip(names, values, strict=True))
    return (
        float(row["median (Hz)"]),
        float(row["25th percentile (Hz)"]),
        float(row["75th percentile (Hz)"]),
    )


def lognormal(median: float, q1: float, q3: float) -> tuple[float, float]:
    """(mu_ln, sigma_ln) of the log-normal with this median and interquartile range."""
    return float(np.log(median)), float(np.log(q3 / q1) / NORMAL_IQR)


@dataclass(frozen=True)
class Cells:
    """A session's cells. Parameters a shape does not use are NaN."""

    shape: npt.NDArray[np.str_]
    fs: npt.NDArray[np.bool_]
    baseline_hz: Array
    depth: Array
    sign: Array
    slope: Array
    midpoint: Array
    centre: Array
    width: Array
    cap_hz: float
    seed: int

    def __len__(self) -> int:
        return int(self.shape.size)

    def rates(self, z: Array, cells: npt.ArrayLike | None = None) -> Array:
        """Firing rates in Hz, shape (cells, *z.shape), for the given cells or all."""
        idx = np.arange(len(self)) if cells is None else np.asarray(cells)
        z = np.asarray(z, dtype=float)
        out = np.empty((idx.size, *z.shape))
        for row, i in enumerate(idx):
            r0, d = self.baseline_hz[i], self.depth[i]
            if self.shape[i] == "sigmoid":
                f = r0 * (1 + d * self.sign[i] * np.tanh(self.slope[i] * (z - self.midpoint[i])))
            elif self.shape[i] == "bump":
                bump = np.exp(-((z - self.centre[i]) ** 2) / (2 * self.width[i] ** 2))
                f = r0 * (1 - d + 2 * d * bump)
            else:
                f = np.full(z.shape, r0)
            out[row] = np.minimum(f, self.cap_hz)
        return out


def _counts(n: int, shares: dict[str, float]) -> dict[str, int]:
    """Shape counts that follow the shares exactly, the remainder going to the last."""
    counts = {s: round(shares[s] * n) for s in SHAPES[:-1]}
    counts[SHAPES[-1]] = n - sum(counts.values())
    return counts


def draw_cells(config: ToyConfig, seed: int, mixed: bool = False) -> Cells:
    """A session's ``per_session`` cells. ``mixed`` labels the configured share as FS."""
    cfg = config.cells
    rng = np.random.default_rng(seed)
    n = cfg.per_session
    n_fs = round(cfg.fs_fraction * n) if mixed else 0
    counts = _counts(n - n_fs, cfg.mix)
    shape = np.array([s for s in SHAPES for _ in range(counts[s])] + ["sigmoid"] * n_fs)
    fs = np.zeros(n, dtype=bool)
    fs[n - n_fs :] = True
    mu, sigma = lognormal(*card_rates(repo_path(config.cells.baseline_card)))
    baseline = rng.lognormal(mu, sigma, n)
    depth = np.where(shape == "flat", np.nan, rng.uniform(*cfg.depth, n))
    sig = shape == "sigmoid"
    sign = np.where(sig, rng.choice([-1.0, 1.0], n), np.nan)
    if n_fs:
        others = sign[sig & ~fs]
        majority = 1.0 if (others > 0).sum() >= (others < 0).sum() else -1.0
        sign[fs] = -majority
    slope = np.where(sig, rng.uniform(*cfg.sigmoid_slope, n), np.nan)
    midpoint = np.where(sig, rng.uniform(*cfg.sigmoid_midpoint, n), np.nan)
    bump = shape == "bump"
    centre = np.where(bump, rng.uniform(*cfg.bump_centre, n), np.nan)
    width = np.where(bump, rng.uniform(*cfg.bump_width, n), np.nan)
    order = rng.permutation(n)
    return Cells(
        shape=shape[order],
        fs=fs[order],
        baseline_hz=baseline,
        depth=depth[order],
        sign=sign[order],
        slope=slope[order],
        midpoint=midpoint[order],
        centre=centre[order],
        width=width[order],
        cap_hz=cfg.cap_hz,
        seed=seed,
    )


@dataclass(frozen=True)
class Spikes:
    """Spikes of the chosen cells, one entry per spike, in the common format's layout:
    the cell's position in ``cells``, the trial's row, and the time in seconds from sample
    onset, at the start of the step it fell in."""

    cells: npt.NDArray[np.int64]
    unit_index: npt.NDArray[np.int64]
    trial: npt.NDArray[np.int64]
    time_s: Array


def spikes(cells: Cells, z: npt.ArrayLike, chosen: npt.ArrayLike, dt: float) -> Spikes:
    """Poisson spikes of the ``chosen`` cells given the ball's trajectories z, shape
    (trials, steps + 1). Step k uses z at its start."""
    traj = np.asarray(z, dtype=float)[:, :-1]
    chosen = np.asarray(chosen, dtype=np.int64)
    unit, trial, step = [], [], []
    for row, cell in enumerate(chosen.tolist()):
        rng = np.random.default_rng([cells.seed, cell])
        counts = rng.poisson(cells.rates(traj, [cell])[0] * dt)
        tr, st = np.nonzero(counts)
        reps = counts[tr, st]
        unit.append(np.full(int(reps.sum()), row))
        trial.append(np.repeat(tr, reps))
        step.append(np.repeat(st, reps))
    return Spikes(
        cells=chosen,
        unit_index=np.concatenate(unit) if unit else np.zeros(0, np.int64),
        trial=np.concatenate(trial) if trial else np.zeros(0, np.int64),
        time_s=(np.concatenate(step) * dt).astype(np.float64) if step else np.zeros(0),
    )


#: The finest bin for spike counts. Coarser bins sum it, which gives the same Poisson
#: distribution as drawing the coarser bin directly.
BASE_BIN_S = 0.01


def base_counts(
    cells: Cells, z: npt.ArrayLike, chosen: npt.ArrayLike, dt: float
) -> npt.NDArray[np.int32]:
    """Spike counts of the ``chosen`` cells in BASE_BIN_S bins, shape (cells, trials, bins).

    Each count is Poisson with mean equal to the rate summed over the bin's simulator
    steps times dt, which is the distribution of the sum of the steps' Poisson counts
    (Route A, D-89). Step k uses z at its start. Each cell draws from its own seed.
    """
    traj = np.asarray(z, dtype=float)[:, :-1]
    per_bin = round(BASE_BIN_S / dt)
    trials, steps = traj.shape
    if steps % per_bin:
        raise ValueError("the trial length must be a whole number of base bins")
    chosen = np.asarray(chosen, dtype=np.int64)
    out = np.empty((chosen.size, trials, steps // per_bin), dtype=np.int32)
    for row, cell in enumerate(chosen.tolist()):
        rate = cells.rates(traj, [cell])[0].reshape(trials, -1, per_bin).sum(axis=2) * dt
        out[row] = np.random.default_rng([cells.seed, cell, 1]).poisson(rate)
    return out


def coarsen(counts: npt.NDArray[np.int32], factor: int) -> npt.NDArray[np.int32]:
    """Sum ``factor`` neighbouring bins along the last axis."""
    if counts.shape[-1] % factor:
        raise ValueError("the bins do not divide into groups of that size")
    summed: npt.NDArray[np.int32] = counts.reshape(*counts.shape[:-1], -1, factor).sum(axis=-1)
    return summed


def subsample(n_total: int, k: int, seed: int) -> npt.NDArray[np.int64]:
    """k distinct cells out of n_total, sorted."""
    rng = np.random.default_rng(seed)
    return np.sort(rng.choice(n_total, size=k, replace=False)).astype(np.int64)
