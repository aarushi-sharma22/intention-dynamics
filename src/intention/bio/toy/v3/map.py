"""The v3 toy twins of DANDI 000363 (D-205, D-206). Nothing here is a result about mice.

One twin per session of the model-based set, the 23 VGAT sessions with a sigma (D-205), each from
its row of the twins record (``scripts/bio/run_toy_v3_map.py twins``): its median units recording a
trial, the undisturbed trials R was read on, its silenced trials by site, R, sigma and its units'
split between the hemispheres. No processed file is read here.

A twin's trial is 000363's: a 0.65 s sample and a 1.2 s delay, the light from the delay's start for
0.5 s at full power with no ramp, since the files store no trace (T-M02). Its truths are Chen's
fitted store as two_wells (D-183), each trial held at its instructed side's stable point through
the sample and read at the unstable point between the wells (``fk.ball``, ``fk.sides``), and
single_well, cue_driven and line as the controls, the toy's landscapes, with the realistic toy's
cue (D-199, D-201).

The light acts as v2's variant A on the same trials and noise: the ball is pushed by a constant
force per site, its sign free, positive toward the right lick (D-206), and the recorded cells on
the silenced side or sides are suppressed to 10% of their rate while it is on (``ss.counts``). The
decode is the nuisance table's, as the v2 toy decodes, with emissions for the grid filter.
"""

from __future__ import annotations

import gzip
import json
import os
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy import cells as toy_cells
from intention.bio.toy import score
from intention.bio.toy.config import ToyConfig
from intention.bio.toy.landscapes import Landscape, make
from intention.bio.toy.routes import projection, shared
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2.twins import Twin

Array = npt.NDArray[np.float64]
TWINS = REPO_ROOT / "reports" / "toy" / "runs" / "toy_v3_map_twins.json.gz"
#: The controls rebuilt with memory (D-209): each one's calibrated landscape parameter and noise.
MEMORY = REPO_ROOT / "reports" / "toy" / "runs" / "toy_v3_map_memory.json.gz"
MEMORY_BASE = {"single_well_mem": ("single_well", "k"), "line_mem": ("line", "flat_half_width")}
TIMING = ss.Timing(0.65, 1.2, 0.0, 0.5, 0.0)
TRUTHS = ("two_wells", "single_well", "cue_driven", "line")
SITES = ("left", "right", "both")
TASK = "000363, early light"
#: The bin after light off whose displacement the push matches, 100 ms after it, once the left-ALM
#: transient has passed (D-206).
PUSH_LAG_BINS = 2
FLAGGED = ("sub-440959_ses-20190223T173853",)  # D-205, the ratio flag
#: A tag on every seed of the toy, empty for the runs before D-210 and "replication 1" for its
#: replication, read from the environment so that every worker sees it.
SEEDS_ENV = "V3_MAP_SEEDS"


def salt() -> tuple[str, ...]:
    tag = os.environ.get(SEEDS_ENV, "")
    return (tag,) if tag else ()


def config() -> ToyConfig:
    return fk.config()


def landscape(name: str, cfg: ToyConfig, pull: float | None = None) -> Landscape:
    """Chen's fitted store for two_wells (D-183), the toy's landscape for each control, and for a
    control rebuilt with memory its base landscape with the calibrated pull, or ``pull`` when
    given (D-209)."""
    if name == "two_wells":
        return fk.store_at(1.0)
    if name not in MEMORY_BASE:
        return make(name, cfg)
    base, key = MEMORY_BASE[name]
    value = memory()[name]["pull"] if pull is None else pull
    land = make(base, cfg)
    return replace(land, params={**land.params, key: float(value)})  # its drift reads its name


def memory() -> dict[str, dict[str, float]]:
    with gzip.open(MEMORY, "rt", encoding="utf-8") as fh:
        out: dict[str, dict[str, float]] = json.load(fh)["chosen"]
    return out


def noise_of(truth: str) -> float:
    """The multiplier on every twin's sigma, one but on a control rebuilt with memory."""
    return float(memory()[truth]["noise"]) if truth in MEMORY_BASE else 1.0


def scaled(twin: Twin, noise: float) -> Twin:
    return replace(twin, sigma=twin.sigma * noise)


def load(path: Path = TWINS) -> list[Twin]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        rows = json.load(fh)["twins"]
    return [
        Twin(
            session=r["session"],
            task=TASK,
            units=int(r["units"]),
            left_share=float(r["left_share"]),
            undisturbed=int(r["undisturbed"]),
            silenced={s: int(r["silenced"][s]) for s in SITES},
            R=float(r["R"]),
            sigma=float(r["sigma"]),
            onset_s=TIMING.onset_s,
            full_s=TIMING.full_s,
            ramp_s=TIMING.ramp_s,
            training=int(r["training"]),
            k_net=float(r["k_net"]),
            sample_s=TIMING.sample_s,
            delay_s=TIMING.delay_s,
        )
        for r in rows
    ]


def push_of(force: dict[str, float]) -> ss.Push:
    """The constant force per site of D-206, with no pull toward zero."""
    return ss.Push(collapse={s: 0.0 for s in SITES}, force={s: float(force[s]) for s in SITES})


def seeds(twin: Twin) -> dict[str, int]:
    return {tag: ss.seed_of(twin.session, "v3 map", *salt(), tag) for tag in ss.TAGS}


def subset(cells: toy_cells.Cells, keep: npt.NDArray[np.int64]) -> toy_cells.Cells:
    """The cells ``keep`` of a twin's cells, every parameter cut alike."""
    return replace(
        cells,
        shape=cells.shape[keep],
        fs=cells.fs[keep],
        baseline_hz=cells.baseline_hz[keep],
        depth=cells.depth[keep],
        sign=cells.sign[keep],
        slope=cells.slope[keep],
        midpoint=cells.midpoint[keep],
        centre=cells.centre[keep],
        width=cells.width[keep],
    )


# --- the knob ---------------------------------------------------------------------------------


def knob_for(twin: Twin, land: Landscape, cfg: ToyConfig) -> dict[str, Any]:
    """The knob that brings the twin's undisturbed R nearest its session's R, as v2's
    ``ss.knob_for`` finds it, on 000363's trial and with Chen's store held at its wells."""
    sd = seeds(twin)
    side, site = ss.layout(twin, sd["layout"], {})
    z = fk.ball(land, TIMING, side, site, twin.sigma, push=None, seed=sd["ball"], config=cfg)
    cells = ss.draw(cfg, twin.units, sd["cells"])
    left = ss.hemispheres(twin.units, twin.left_share)
    correct = fk.sides(land, z[:, -1]) == side
    readings: dict[float, dict[str, Any] | None] = {}

    def measure(value: float) -> float | None:
        base = ss.counts(ss.knob(cells, value), z, left, site, TIMING.light())
        dec = ss.decode(base, side, correct, np.zeros(side.size, dtype=bool), go=TIMING.go,
                        split_seed=sd["training"])  # fmt: skip
        if isinstance(dec, str):
            readings[value] = None
            return None
        got = ss.reading(dec)
        if not (np.isfinite(got["R"]) and got["R"] > 0):
            readings[value] = None
            return None
        readings[value] = got | {"training": int(dec.train.size), "correct": float(correct.mean())}
        return float(got["R"])

    lam, reached, tried = ss.calibrate(measure, twin.R)
    return {"lam": lam, "R": reached, "tried": tried, "reading": readings.get(lam)}


# --- a built session ------------------------------------------------------------------------


@dataclass
class Built:
    """One twin's session on one truth: its trials, the ball binned like the decode, the side
    each ball ends on, the decode with emissions, the reading and the halves of its silenced
    trials."""

    twin: str
    truth: str
    side: npt.NDArray[np.int8]
    site: npt.NDArray[np.int8]
    lam: float
    z_true: Array
    lick: npt.NDArray[np.int8]
    decoded: ss.Decoded | str
    reading: dict[str, Any]
    halves: dict[str, npt.NDArray[np.int64]]


def build(
    twin: Twin,
    truth: str,
    land: Landscape,
    cfg: ToyConfig,
    push: ss.Push,
    *,
    lam: float,
    units: int | None = None,
    emissions: bool = True,
) -> Built:
    """The twin's session on ``truth`` under ``push`` at knob ``lam``. With ``units`` the
    calibrated cells are cut at random down to that count, the same draw at every truth."""
    sd = seeds(twin)
    side, site = ss.layout(twin, sd["layout"])
    z = fk.ball(land, TIMING, side, site, twin.sigma, push=push, seed=sd["ball"], config=cfg)
    lick = fk.sides(land, z[:, -1])
    correct = lick == side
    cells = ss.knob(ss.draw(cfg, twin.units, sd["cells"]), lam)
    left = ss.hemispheres(twin.units, twin.left_share)
    if units is not None and units < twin.units:
        keep = np.sort(
            np.random.default_rng(ss.seed_of(twin.session, "v3 map units", *salt(), units)).choice(
                twin.units, size=units, replace=False
            )
        )
        cells, left = subset(cells, keep), left[keep]
    base = ss.counts(cells, z, left, site, TIMING.light())
    dec = ss.decode(base, side, correct, site > 0, go=TIMING.go, split_seed=sd["training"],
                    emissions=emissions)  # fmt: skip
    return Built(
        twin=twin.session,
        truth=truth,
        side=side,
        site=site,
        lam=float(lam),
        z_true=score.binned_truth(z, ss.SETTINGS.bin_s, ss.DT_S),
        lick=lick,
        decoded=dec,
        reading=ss.reading(dec) if not isinstance(dec, str) else {},
        halves=ss.halves(side, site, sd["halves"]),
    )


def off_col(dec: ss.Decoded) -> int:
    """The first 50 ms bin that starts at or after light off."""
    return int(np.flatnonzero(dec.starts >= TIMING.light().off_s - 1e-9)[0])


def displacement(built: list[Built], lag: int = PUSH_LAG_BINS) -> dict[str, dict[str, Any]]:
    """The fit half's decoded displacement ``lag`` bins after light off, per site and instructed
    side, the silenced trials' mean less the undisturbed drift trials' mean in the same bin,
    pooled over the twins as the real displacement is (D-206)."""
    sil: dict[str, list[float]] = {}
    ref: dict[str, list[float]] = {}
    for b in built:
        dec = b.decoded
        if isinstance(dec, str):
            continue
        col = off_col(dec) + lag
        fit = b.halves["fit"]
        for name, code in ss.SITE_CODES.items():
            for sd, label in ((1, "right"), (-1, "left")):
                key = f"alm_{name} {label}"
                rows = fit[(b.site[fit] == code) & (b.side[fit] == sd)]
                sil.setdefault(key, []).extend(dec.z[rows, col].tolist())
                drift = dec.drift_trials[b.side[dec.drift_trials] == sd]
                ref.setdefault(key, []).extend(dec.z[drift, col].tolist())
    return {
        k: {"trials": len(sil[k]), "shift": float(np.mean(sil[k]) - np.mean(ref[k]))} for k in sil
    }


# --- the grid filter's trials ---------------------------------------------------------------


def paths(b: Built, true: bool = False) -> shared.Paths | str:
    """The shared fit's view of a built session, on its decode or, with ``true``, on the ball
    binned like it, as v2's ``ss.paths`` gives the true-position ceiling (D-207). The ball's own
    positions carry no reading error, so their R is held at zero or above, where the multi-lag
    intercept can fall just below zero and make a pair's variance negative."""
    dec = b.decoded
    if isinstance(dec, str):
        return dec
    z = b.z_true if true else dec.z
    lags = shared.noise(z, dec.drift_trials, dec.window, dec.starts)
    if lags["sigma"] is None:
        return "noise"
    return shared.Paths(
        name=b.twin, z=z, side=b.side, drift_trials=dec.drift_trials,
        fit_rows=b.halves["fit"], score_rows=b.halves["score"], off=TIMING.light().off_s,
        starts=dec.starts, window=dec.window, go=dec.go, sigma=float(lags["sigma"]),
        R=max(float(lags["intercept"]) / 2, 0.0) if true else float(lags["intercept"]) / 2,
    )  # fmt: skip


def filter_trials(b: Built, half: str, recovery_only: bool = False) -> Any:
    """The session's trials for the grid filter: for ``fit``, the fit half's recovery phases from
    light off to the go cue and the undisturbed drift trials' last 600 ms of the delay, as v2's
    full filter fits them (D-145), and for ``score``, the score half's bins in the last 600 ms of
    the delay, all after light off here. A string names what failed."""
    from intention.bio.toy.routes import filtered  # noqa: PLC0415
    from intention.bio.toy.v2 import finkelstein_path as fp  # noqa: PLC0415

    dec = b.decoded
    if isinstance(dec, str):
        return dec
    lags = shared.noise(dec.z, dec.drift_trials, dec.window, dec.starts)
    if lags["sigma"] is None:
        return "noise"
    assert dec.loglik is not None and dec.grid is not None
    grid, loglik = fp.ascending(dec.grid, dec.loglik)
    off = TIMING.light().off_s
    window_cols = np.flatnonzero(dec.window)
    if half == "fit":
        recovery = np.flatnonzero(
            (dec.starts >= off - 1e-9) & (dec.starts + ss.SETTINGS.bin_s <= dec.go + 1e-9)
        )
        rows = b.halves["fit"]
        groups = [(loglik[np.ix_(rows, recovery)], b.side[rows])]
        if not recovery_only:  # w = 0 drops the undisturbed pairs (D-207)
            groups.append((loglik[np.ix_(dec.drift_trials, window_cols)], b.side[dec.drift_trials]))
    else:
        rows = b.halves["score"]
        groups = [(loglik[np.ix_(rows, window_cols)], b.side[rows])]
    return filtered.Trials(b.twin, grid, float(lags["sigma"]), groups)


def start(p: list[shared.Paths]) -> tuple[dict[str, Any], projection.Fit]:
    """The shared fit on the twins' pairs at full weight, whose range, binned pairs and models
    start the filter's fits, as v2's stage 4 starts them."""
    from intention.bio.toy.routes import filtered  # noqa: PLC0415

    fit = shared.fit(p, 1.0)
    return filtered.models_of(fit), fit


# --- the pooled tests' endpoints, along the coding direction (D-199, D-200) -------------------


@dataclass
class Endpoints:
    """One twin's endpoints along Route A's coding direction with no per-trial decode, the mean
    over the last 100 ms of the delay, normalised so that its undisturbed correct drift trials'
    right median is 1 and left median 0, as Inagaki 2019 normalised them, with each trial's side,
    site, the side its ball ends on and whether it is an undisturbed drift trial."""

    twin: str
    endpoint: Array
    side: npt.NDArray[np.int8]
    site: npt.NDArray[np.int8]
    lick: npt.NDArray[np.int8]
    drift: npt.NDArray[np.bool_]
    R: float | None  # the tuned decode's R on the same spikes, as the unit cut leaves it


def endpoints(
    twin: Twin, truth: str, land: Landscape, cfg: ToyConfig, push: ss.Push, *, lam: float,
    units: int,
) -> Endpoints | str:  # fmt: skip
    """The twin's endpoints on ``truth`` with its calibrated cells cut to ``units``."""
    from scipy.ndimage import gaussian_filter1d  # noqa: PLC0415

    sd = seeds(twin)
    side, site = ss.layout(twin, sd["layout"])
    z = fk.ball(land, TIMING, side, site, twin.sigma, push=push, seed=sd["ball"], config=cfg)
    lick = fk.sides(land, z[:, -1])
    correct = lick == side
    cells = ss.knob(ss.draw(cfg, twin.units, sd["cells"]), lam)
    left = ss.hemispheres(twin.units, twin.left_share)
    if units < twin.units:
        keep = np.sort(
            np.random.default_rng(ss.seed_of(twin.session, "v3 map units", *salt(), units)).choice(
                twin.units, size=units, replace=False
            )
        )
        cells, left = subset(cells, keep), left[keep]
    base = ss.counts(cells, z, left, site, TIMING.light())
    st = ss.SETTINGS
    binned = toy_cells.coarsen(base, round(st.bin_s / toy_cells.BASE_BIN_S))
    rates = gaussian_filter1d(binned.astype(float) / st.bin_s, st.smooth_bins, axis=2,
                              mode="nearest")  # fmt: skip
    starts = np.arange(binned.shape[2], dtype=float) * st.bin_s
    go = TIMING.go
    window = (starts >= go - st.window_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    end = (starts >= go - st.end_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    silenced = site > 0
    train = projection.split(side, ~silenced & correct, st.train_fraction, sd["training"])
    projected = projection._project(rates, side, train, window, end)
    if isinstance(projected, str):
        return projected
    _, zp, _ = projected
    tail = zp[:, end].mean(axis=1)
    drift = np.zeros(side.size, dtype=bool)
    drift[np.setdiff1d(np.flatnonzero(~silenced), train)] = True
    ref = drift & correct
    right, left_ = ref & (side == 1), ref & (side == -1)
    if not right.any() or not left_.any():
        return "no reference trials"
    m_right, m_left = float(np.median(tail[right])), float(np.median(tail[left_]))
    if m_right == m_left:
        return "normalising"
    dec = ss.decode(base, side, correct, silenced, go=go, split_seed=sd["training"])
    r_read = None if isinstance(dec, str) else ss.reading(dec)["R"]
    norm = (tail - m_left) / (m_right - m_left)
    got = float(r_read) if r_read is not None and np.isfinite(r_read) else None
    return Endpoints(twin.session, norm, side, site, lick, drift, got)


def separation(b: Built) -> dict[str, Any] | str:
    """The undisturbed drift trials' two sides at the delay's end, the mean over its last 100 ms,
    on the ball's positions and on the decode's before its rescaling, each as the sides' means,
    their pooled standard deviation and the separation in its units, with the stretch the
    rescaling applies, rescaled units per decode unit (D-207)."""
    dec = b.decoded
    if isinstance(dec, str):
        return dec
    rows = dec.drift_trials
    m_right, m_left = dec.scale
    raw = (dec.z * (m_right - m_left) + (m_right + m_left)) / 2.0
    out: dict[str, Any] = {"stretch": 2.0 / (m_right - m_left)}
    for name, z in (("ball", b.z_true), ("decode", raw)):
        end = z[np.ix_(rows, np.flatnonzero(dec.end))].mean(axis=1)
        side = b.side[rows]
        r, lf = end[side == 1], end[side == -1]
        sd = float(np.sqrt((r.var(ddof=1) + lf.var(ddof=1)) / 2))
        out[name] = {"right": float(r.mean()), "left": float(lf.mean()), "sd": sd,
                     "separation": float((r.mean() - lf.mean()) / sd)}  # fmt: skip
    return out


def kept_and_separation(twin: Twin, land: Landscape, cfg: ToyConfig, lam: float) -> dict[str, Any]:
    """The twin's undisturbed trials at knob ``lam``: the share whose ball ends on its instructed
    side, the kept memory, and the separation of the two sides' decoded positions at the delay's
    end over their pooled standard deviation, as the real targets read them (D-209)."""
    sd = seeds(twin)
    side, site = ss.layout(twin, sd["layout"], {})
    z = fk.ball(land, TIMING, side, site, twin.sigma, push=None, seed=sd["ball"], config=cfg)
    correct = fk.sides(land, z[:, -1]) == side
    cells = ss.knob(ss.draw(cfg, twin.units, sd["cells"]), lam)
    left = ss.hemispheres(twin.units, twin.left_share)
    base = ss.counts(cells, z, left, site, TIMING.light())
    dec = ss.decode(base, side, correct, np.zeros(side.size, dtype=bool), go=TIMING.go,
                    split_seed=sd["training"])  # fmt: skip
    out: dict[str, Any] = {"kept": float(correct.mean()), "separation": None}
    if isinstance(dec, str):
        return out
    end = dec.z[np.ix_(dec.drift_trials, np.flatnonzero(dec.end))].mean(axis=1)
    s_ = side[dec.drift_trials]
    r, lf = end[s_ == 1], end[s_ == -1]
    pooled_sd = float(np.sqrt((r.var(ddof=1) + lf.var(ddof=1)) / 2))
    out["separation"] = float((r.mean() - lf.mean()) / pooled_sd)
    return out


def true_trials(b: Built, half: str, grid: Array, width: float) -> Any:
    """The filter's ceiling (D-209): the session's trials for the grid filter with each bin's
    emission a Gaussian of ``width`` about the ball's binned position on ``grid``, in place of the
    decode's, the trials and bins as ``filter_trials`` takes them, and the sigma of the ball's own
    multi-lag line."""
    from intention.bio.toy.routes import filtered  # noqa: PLC0415

    dec = b.decoded
    if isinstance(dec, str):
        return dec
    lags = shared.noise(b.z_true, dec.drift_trials, dec.window, dec.starts)
    if lags["sigma"] is None:
        return "noise"
    emissions = (-0.5 * ((grid[None, None, :] - b.z_true[:, :, None]) / width) ** 2).astype(
        np.float32
    )
    off = TIMING.light().off_s
    window_cols = np.flatnonzero(dec.window)
    if half == "fit":
        recovery = np.flatnonzero(
            (dec.starts >= off - 1e-9) & (dec.starts + ss.SETTINGS.bin_s <= dec.go + 1e-9)
        )
        rows = b.halves["fit"]
        groups = [
            (emissions[np.ix_(rows, recovery)], b.side[rows]),
            (emissions[np.ix_(dec.drift_trials, window_cols)], b.side[dec.drift_trials]),
        ]
    else:
        rows = b.halves["score"]
        groups = [(emissions[np.ix_(rows, window_cols)], b.side[rows])]
    return filtered.Trials(b.twin, grid, float(lags["sigma"]), groups)
