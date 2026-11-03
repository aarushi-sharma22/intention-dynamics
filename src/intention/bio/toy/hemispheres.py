"""Twins for D-245: one store read by both hemispheres, or two coupled stores, one a hemisphere.
Nothing here is a result about mice.

Each twin is the v2 twin of its Chen session (``v2.twins``), its units, their split between the
hemispheres, its undisturbed trials and R, on Chen's fitted store (D-183, ``fk.store_at``), each
run held at its instructed side's stable point through the sample.

- One store: one ball at the session's read sigma, as the v2 twins run it (D-184), read by every
  cell, and the lick read where the ball ends against the store's unstable point.
- Two stores: two balls, one for each hemisphere's cells, each at the session's read sigma, each
  pulled toward the well the other sits in, kappa (well of the other - this one), so that each
  covers for the other, and the lick read where the pair's mean ends. kappa is one number for all
  twins, set so that the pair's lifetime, the median time for the pair's mean to cross the store's
  unstable point from both balls in one well, matches the mice's 36.5 s at the pooled read sigma
  (D-239).
"""

from __future__ import annotations

from dataclasses import replace
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.toy.config import ToyConfig
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2.twins import Twin
from intention.bio.toy.v3 import map as v3map

Array = npt.NDArray[np.float64]
SALT = "hemispheres d245"


def seed_of(twin: Twin, tag: str) -> int:
    return ss.seed_of(twin.session, SALT, tag)


def _wells(land: fk.StoreWells, z: Array) -> Array:
    out: Array = np.where(z >= land.boundary, land.right, land.left)
    return out


def pair_balls(
    land: fk.StoreWells, timing: ss.Timing, side: npt.NDArray[np.int8], *, sigma: float,
    kappa: float, seed: int,
) -> tuple[npt.NDArray[np.float32], npt.NDArray[np.float32]]:  # fmt: skip
    """The two coupled balls of each trial at every 1 ms step, held at the instructed side's
    stable point through the sample, then run through the delay, reflecting at the range's ends."""
    held = round(timing.sample_s / ss.DT_S)
    steps = round(timing.delay_s / ss.DT_S)
    start = np.where(side == 1, land.right, land.left).astype(float)
    a, b = start.copy(), start.copy()
    rng = np.random.default_rng([seed, 7])
    za = np.empty((side.size, held + steps + 1), dtype=np.float32)
    zb = np.empty_like(za)
    za[:, : held + 1], zb[:, : held + 1] = start[:, None], start[:, None]
    kick = sigma * np.sqrt(ss.DT_S)
    for k in range(steps):
        t = timing.sample_s + k * ss.DT_S
        na = a + (land.drift(a, t) + kappa * (_wells(land, b) - a)) * ss.DT_S
        nb = b + (land.drift(b, t) + kappa * (_wells(land, a) - b)) * ss.DT_S
        na += kick * rng.standard_normal(side.size)
        nb += kick * rng.standard_normal(side.size)
        for x in (na, nb):
            np.copyto(x, np.where(x > land.hi, 2 * land.hi - x, x))
            np.copyto(x, np.where(x < land.lo, 2 * land.lo - x, x))
        a, b = na, nb
        za[:, held + k + 1], zb[:, held + k + 1] = a, b
    return za, zb


def pair_lifetime(
    land: fk.StoreWells, sigma: float, kappa: float, *, runs: int = 400, cap_s: float = 600.0,
    seed: int = 0,
) -> float:  # fmt: skip
    """The median time for the pair's mean, which the lick reads, to cross the store's unstable
    point from both balls in one well, over ``runs`` runs from each well pooled, as
    ``predict.lifetime`` pools its two directions, the delay's scale held at one. For one ball
    crossing that point and reaching the other well nearly coincide, so this is the lifetime D-239
    matched, read where the lick reads the pair. Both directions run together and stop once more
    than half of all runs have crossed, which fixes the pooled median."""
    rng = np.random.default_rng(seed)
    start = np.concatenate([np.full(runs, land.left), np.full(runs, land.right)])
    rightward = start < land.boundary
    a, b = start.copy(), start.copy()
    done = np.full(start.size, np.nan)
    kick = sigma * np.sqrt(ss.DT_S)
    t = 0.0
    while t < cap_s and np.isnan(done).sum() >= runs:
        na = a + (land.drift(a, land.sample_s) + kappa * (_wells(land, b) - a)) * ss.DT_S
        nb = b + (land.drift(b, land.sample_s) + kappa * (_wells(land, a) - b)) * ss.DT_S
        a = np.clip(na + kick * rng.standard_normal(start.size), land.lo, land.hi)
        b = np.clip(nb + kick * rng.standard_normal(start.size), land.lo, land.hi)
        t += ss.DT_S
        m = (a + b) / 2
        hit = np.where(rightward, m >= land.boundary, m <= land.boundary)
        done[np.isnan(done) & hit] = t
    return float(np.median(np.where(np.isnan(done), cap_s, done)))


def build(
    twin: Twin,
    cfg: ToyConfig,
    *,
    mode: str,
    lam: float,
    kappa: float = 0.0,
    lapse: float = 0.0,
    info: dict[str, float] | None = None,
) -> dict[str, Any] | str:
    """One twin's undisturbed session in ``mode``, "one" or "two", each hemisphere decoded from
    its own cells, with the drift trials' positions over the delay's last 100 ms per hemisphere,
    their instructed sides and licks, and the weight of a correct drift trial. ``lapse`` is the
    share of trials whose lick goes to the wrong side whatever the store holds, an error the store
    does not cause (D-246), and ``info`` scales each hemisphere's cells' R knob, so that each
    hemisphere's read carries its own noise (D-246)."""
    timing = ss.chen_timing(twin)
    land = fk.store_at(1.0)
    side, site = ss.layout(twin, seed_of(twin, "layout"), {})
    cells = ss.draw(cfg, twin.units, seed_of(twin, "cells"))
    info = info or {"left": 1.0, "right": 1.0}
    left = ss.hemispheres(twin.units, twin.left_share)
    if mode == "one":
        z = fk.ball(land, timing, side, site, twin.sigma, push=None, seed=seed_of(twin, "ball"),
                    config=cfg)  # fmt: skip
        paths = {"left": z, "right": z}
        lick = fk.sides(land, z[:, -1])
    else:
        za, zb = pair_balls(land, timing, side, sigma=twin.sigma, kappa=kappa,
                            seed=seed_of(twin, "ball"))  # fmt: skip
        paths = {"left": za, "right": zb}
        lick = fk.sides(land, (za[:, -1] + zb[:, -1]) / 2)
    lapsed = np.random.default_rng(seed_of(twin, "lapse")).random(side.size) < lapse
    lick = np.where(lapsed, -side, lick).astype(np.int8)
    correct = lick == side
    out: dict[str, Any] = {"session": twin.session, "side": None, "lick": None}
    drift = None
    for h, mine in (("left", left), ("right", ~left)):
        keep = np.flatnonzero(mine)
        # each hemisphere's cells draw their spikes from a stream of their own, since the
        # streams follow a cell's index and the two subsets would otherwise share them
        sub = replace(ss.knob(v3map.subset(cells, keep), lam * info[h]),
                      seed=seed_of(twin, f"spikes {h}"))  # fmt: skip
        base = ss.counts(sub, paths[h], np.ones(keep.size, dtype=bool) if h == "left"
                         else np.zeros(keep.size, dtype=bool), site, timing.light())  # fmt: skip
        dec = ss.decode(base, side, correct, np.zeros(side.size, dtype=bool), go=timing.go,
                        split_seed=seed_of(twin, "training"))  # fmt: skip
        if isinstance(dec, str):
            return f"{h} ALM: {dec}"
        if drift is None:
            drift = dec.drift_trials
        elif not np.array_equal(drift, dec.drift_trials):
            return "the two decodes' drift trials differ"
        last = np.flatnonzero(dec.window)[-2:]
        out[h] = {"tail": dec.z[np.ix_(dec.drift_trials, last)].mean(axis=1).tolist()}
    assert drift is not None
    out["side"] = side[drift].astype(int).tolist()
    out["lick"] = lick[drift].astype(int).tolist()
    out["correct_weight"] = float(correct.sum() / max(int(correct[drift].sum()), 1))
    out["errors_all"] = float(1 - correct.mean())
    return out


def full_reading(twin: Twin, cfg: ToyConfig, lam: float) -> float | None:
    """The one-line R of the one-store twin read from all its cells, for the R knob."""
    timing = ss.chen_timing(twin)
    land = fk.store_at(1.0)
    side, site = ss.layout(twin, seed_of(twin, "layout"), {})
    cells = ss.knob(ss.draw(cfg, twin.units, seed_of(twin, "cells")), lam)
    left = ss.hemispheres(twin.units, twin.left_share)
    z = fk.ball(land, timing, side, site, twin.sigma, push=None, seed=seed_of(twin, "ball"),
                config=cfg)  # fmt: skip
    correct = fk.sides(land, z[:, -1]) == side
    base = ss.counts(cells, z, left, site, timing.light())
    dec = ss.decode(base, side, correct, np.zeros(side.size, dtype=bool), go=timing.go,
                    split_seed=seed_of(twin, "training"))  # fmt: skip
    if isinstance(dec, str):
        return None
    r = ss.reading(dec)["R"]
    return float(r) if np.isfinite(r) and r > 0 else None
