"""The Finkelstein toy twins (D-173, #202). Nothing here is a result about mice: the twins come
from the committed nuisance record alone, and no processed file of Finkelstein's is read.

- The twins: one per ALM session with a sigma (D-123), each with its session's median units
  recording, its plain trials and their R and sigma, its share of left-hemisphere units, and its
  trials by type for the distractor trials (``reports/bio/runs/finkelstein_nuisance.json.gz``).
- The trial: Finkelstein's, 0.85 s from the sample's start to the delay's start and a 2 s delay.
- The landscape: the v2 toy's flat two_wells (D-149), its drift multiplied by a scale that holds
  at ``s_start`` through the sample, runs linearly to ``s_go`` over the delay and holds after,
  the well's shape fixed and only its depth changing (D-173, ruling 1). ``static`` is (1, 1) and
  ``deepening`` (0.5, 1.5), whose mean scale over the delay is the static one's.
- The distractor: a constant force toward the lick-right well for the 0.4 s pulse, at 0.5, 1 or
  2 times the toy's instruction cue (D-173, ruling 3), a Mini trial's at half a Full one's as
  the files' powers have it (T-F03), on the early-delay and late-delay distractor trials, 0.4
  and 1.2 s into the delay, -1.6 and -0.8 s before the go cue. The presample and sample-time
  distractors are not simulated, since they fall before or inside the sample, where the toy's
  instruction cue acts.
"""

from __future__ import annotations

import gzip
import json
from collections.abc import Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.interpolate import splev

from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy import score
from intention.bio.toy.config import ToyConfig, load_config
from intention.bio.toy.landscapes import Landscape
from intention.bio.toy.routes import filtered, projection
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2.realism import FlatWells
from intention.bio.toy.v2.twins import Twin

Array = npt.NDArray[np.float64]
NUISANCE = REPO_ROOT / "reports" / "bio" / "runs" / "finkelstein_nuisance.json.gz"
TASK = "Finkelstein"
SAMPLE_S, DELAY_S = 0.85, 2.0
TIMING = ss.Timing(SAMPLE_S, DELAY_S, 0.0, 0.0, 0.0)  # no light on an undisturbed trial
#: Each distractor's onset from the delay's start, and the name its trial types carry.
ONSETS = {"early": 0.4, "late": 1.2}
NAMED = {"early": "1.6", "late": "0.8"}
PULSE_S = 0.4
STRENGTHS = (0.5, 1.0, 2.0)  # times the instruction cue (D-173, ruling 3)
MINI = 0.5  # a Mini pulse's force as a share of a Full one's (T-F03)
DEPTHS = {"static": (1.0, 1.0), "deepening": (0.5, 1.5)}
#: The v2 toy's two_wells (D-149), restated since the runner's settings are not importable.
FLAT_SHAPE = {"cue": 5.0, "z_in": 0.5, "z_out": 1.4, "h": 1.0}
FLAT_WALL = 20.0


def config() -> ToyConfig:
    """v1's configuration with the realistic toy's instruction cue."""
    cfg = load_config()
    trial = cfg.trial.model_copy(update={"cue_c0": FLAT_SHAPE["cue"]})
    return cfg.model_copy(update={"trial": trial})


def _read(path: Path) -> dict[str, Any]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def load(nuisance: Path = NUISANCE) -> tuple[list[Twin], dict[str, dict[str, int]], dict[str, str]]:
    """Every ALM session's twin, its distractor trials by side, onset and strength, and the
    sessions without a twin with the reason."""
    twins: list[Twin] = []
    counts: dict[str, dict[str, int]] = {}
    missing: dict[str, str] = {}
    for r in _read(nuisance)["sessions"]:
        sid = r["session"]
        if r.get("failure"):
            reason = "no sigma, the multi-lag slope is not positive (D-123)"
            missing[sid] = reason if r["failure"] == "noise" else r["failure"]
            continue
        twins.append(
            Twin(
                session=sid,
                task=TASK,
                units=round(r["units_recording"]),
                left_share=float(r["left_share"]),
                undisturbed=int(r["trials"]),
                silenced={},
                R=float(r["R"]),
                sigma=float(r["sigma"]),
                onset_s=ONSETS["early"],
                full_s=PULSE_S,
                ramp_s=0.0,
                training=int(r["training"]),
                k_net=float(r["k_net"]),
                sample_s=SAMPLE_S,
                delay_s=DELAY_S,
            )
        )
        counts[sid] = {
            f"{side}_{onset}_{strength}": int(
                r["types"].get(f"{side}_-{NAMED[onset]}{strength}", 0)
            )
            for side in ("l", "r")
            for onset in ONSETS
            for strength in ("Full", "Mini")
        }
    return twins, counts, missing


class ScaledWells(FlatWells):
    """The flat two_wells with its drift scaled linearly through the delay (D-173, ruling 1)."""

    def scale(self, t: float) -> float:
        p = self.params
        frac = min(max((t - self.sample_s) / self.delay_s, 0.0), 1.0)
        return float(p["s_start"] + (p["s_go"] - p["s_start"]) * frac)

    def potential(self, z: Array, t: float = 0.0, side: npt.ArrayLike | None = None) -> Array:
        out: Array = self.scale(t) * super().potential(z, t, side)
        return out

    def drift(self, z: Array, t: float = 0.0, side: npt.ArrayLike | None = None) -> Array:
        out: Array = self.scale(t) * super().drift(z, t, side)
        return out


def wells(name: str) -> ScaledWells:
    s_start, s_go = DEPTHS[name]
    return ScaledWells(
        name=name,
        params={
            "z_in": FLAT_SHAPE["z_in"],
            "z_out": FLAT_SHAPE["z_out"],
            "h": FLAT_SHAPE["h"],
            "k_wall": FLAT_WALL,
            "s_start": s_start,
            "s_go": s_go,
        },
        bound=ss.BOUND,
        sample_s=SAMPLE_S,
        delay_s=DELAY_S,
    )


def flips(
    twins: Sequence[Twin],
    counts: dict[str, dict[str, int]],
    landscape: ScaledWells,
    cfg: ToyConfig,
    strength: float,
) -> dict[str, Any]:
    """The share of lick-left distractor trials whose ball ends on the right, by onset, pooled
    over the twins, each twin with its own trials of each onset and strength and its own
    sigma, the push ``strength`` times the instruction cue on a Full trial and half that on a
    Mini one."""
    full = strength * cfg.trial.cue_c0
    push = ss.Push(force={"left": MINI * full, "right": 0.0, "both": full})
    out: dict[str, Any] = {}
    for onset, at in ONSETS.items():
        timing = ss.Timing(SAMPLE_S, DELAY_S, at, PULSE_S, 0.0)
        right = total = 0
        for twin in twins:
            c = counts[twin.session]
            n_full, n_mini = c[f"l_{onset}_Full"], c[f"l_{onset}_Mini"]
            if n_full + n_mini == 0:
                continue
            site = np.array(
                [ss.SITE_CODES["both"]] * n_full + [ss.SITE_CODES["left"]] * n_mini, dtype=np.int8
            )
            side = np.full(site.size, -1, dtype=np.int8)
            z = ss.ball(
                landscape,
                timing,
                side,
                site,
                twin.sigma,
                push=push,
                seed=ss.seed_of(twin.session, "finkelstein flip", onset, strength),
                config=cfg,
            )
            right += int(np.sum(z[:, -1] >= 0))
            total += site.size
        out[onset] = {"right": right, "trials": total, "share": right / total if total else None}
    return out


def undisturbed(twins: Sequence[Twin], landscape: ScaledWells, cfg: ToyConfig) -> dict[str, Any]:
    """The share of undisturbed balls ending on their cue's side and the median ratio of the
    ball's multi-lag sigma to the twin's own, under Finkelstein's trial, as the v2 toy's
    realism reads them (``realism.evaluate``)."""
    st = ss.SETTINGS
    hits = total = 0
    ratios = []
    for twin in twins:
        side, site = ss.layout(twin, ss.seed_of(twin.session, "layout"), {})
        z = ss.ball(
            landscape,
            TIMING,
            side,
            site,
            twin.sigma,
            push=None,
            seed=ss.seed_of(twin.session, "ball"),
            config=cfg,
        )
        hits += int(np.sum(np.where(z[:, -1] >= 0, 1, -1) == side))
        total += side.size
        binned = score.binned_truth(z, st.bin_s, ss.DT_S)
        starts = np.arange(binned.shape[1], dtype=float) * st.bin_s
        go = TIMING.go
        window = (starts >= go - st.window_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
        usable = projection.fitting_bins(binned.shape, np.arange(side.size), window, starts, None)
        lags = projection.multi_lag_noise(binned, usable, bin_s=st.bin_s)
        ratios.append(np.nan if lags["sigma"] is None else lags["sigma"] / twin.sigma)
    ratio = np.array(ratios)
    return {
        "correct": 100.0 * hits / total,
        "sigma_ratio": float(np.nanmedian(ratio)) if np.isfinite(ratio).any() else None,
        "no_sigma": int(np.sum(~np.isfinite(ratio))),
    }


# --- the sweep of D-174 to D-176 ----------------------------------------------------------------

#: The deepening's end-to-start ratios over the delay (D-176), each with the mean scale over the
#: delay held at 1, so a ratio of 1 is the static landscape.
RATIOS = (1.0, 2.0, 3.0, 5.0, 10.0)


def load_with_latency(
    nuisance: Path = NUISANCE,
) -> tuple[list[Twin], dict[str, dict[str, int]], dict[str, float], dict[str, str]]:
    """``load``'s twins, counts and missing sessions, with each twin's median first-lick latency
    after the go cue on its session's responded plain trials (D-174)."""
    twins, counts, missing = load(nuisance)
    rows = {r["session"]: r for r in _read(nuisance)["sessions"]}
    latency = {t.session: float(rows[t.session]["lick_latency_s"]) for t in twins}
    return twins, counts, latency, missing


def wells_at(ratio: float, h: float = FLAT_SHAPE["h"]) -> ScaledWells:
    """The flat two_wells whose depth runs from s to ``ratio`` times s over the delay, the mean
    of the two being 1 (D-176), with the barrier between the bottoms ``h`` high (D-180)."""
    s_start = 2.0 / (1.0 + ratio)
    return ScaledWells(
        name=f"ratio {ratio:g}, h {h:g}",
        params={
            "z_in": FLAT_SHAPE["z_in"],
            "z_out": FLAT_SHAPE["z_out"],
            "h": h,
            "k_wall": FLAT_WALL,
            "s_start": s_start,
            "s_go": ratio * s_start,
        },
        bound=ss.BOUND,
        sample_s=SAMPLE_S,
        delay_s=DELAY_S,
    )


def at_lick(timing: ss.Timing, latency: float) -> ss.Timing:
    """``timing`` run on past the go cue to the lick, so that the ball's side is read there
    (D-174). The landscape's own sample and delay set its depth, which holds after the go cue."""
    return ss.Timing(
        timing.sample_s, timing.delay_s + latency, timing.onset_s, timing.full_s, timing.ramp_s
    )


def knob_at_lick(
    twin: Twin, landscape: Landscape, cfg: ToyConfig, latency: float
) -> dict[str, Any]:
    """``session.knob_for`` with the undisturbed trials' outcomes read at the lick (D-174): the
    ball runs on to the lick, its side there marks a trial correct for the decode's training
    trials, and the decode reads only the bins up to the go cue, as every reading does."""
    seeds = {tag: ss.seed_of(twin.session, tag) for tag in ss.TAGS}
    side, site = ss.layout(twin, seeds["layout"], {})
    z = ball(
        landscape,
        at_lick(TIMING, latency),
        side,
        site,
        twin.sigma,
        push=None,
        seed=seeds["ball"],
        config=cfg,
    )
    correct = sides(landscape, z[:, -1]) == side
    z = z[:, : round(TIMING.go / ss.DT_S) + 1]
    cells = ss.draw(cfg, twin.units, seeds["cells"])
    left = ss.hemispheres(twin.units, twin.left_share)
    readings: dict[float, dict[str, Any] | None] = {}

    def measure(value: float) -> float | None:
        base = ss.counts(ss.knob(cells, value), z, left, site, TIMING.light())
        dec = ss.decode(
            base,
            side,
            correct,
            np.zeros(side.size, dtype=bool),
            go=TIMING.go,
            split_seed=seeds["training"],
        )
        got = None if isinstance(dec, str) else ss.reading(dec)
        if got is not None and not (np.isfinite(got["R"]) and got["R"] > 0):
            got = None
        readings[value] = got
        return None if got is None else float(got["R"])

    lam, reached, tried = ss.calibrate(measure, twin.R)
    return {
        "lam": lam,
        "R": reached,
        "tried": tried,
        "reading": readings.get(lam),
        "correct": float(correct.mean()),
    }


def flips_at_lick(
    twins: Sequence[Twin],
    counts: dict[str, dict[str, int]],
    latency: dict[str, float],
    landscape: Landscape,
    cfg: ToyConfig,
    *,
    strength: float,
    gain_ratio: float = 1.0,
    mini: dict[str, float] | None = None,
) -> dict[str, Any]:
    """``flips`` with each twin's side read at its session's lick latency (D-174), and with
    ``gain_ratio`` the gate form's falling push gain (D-177), 1 being a constant gain. ``mini``
    gives a twin's Mini share by session (D-189, D-190), half a Full pulse when absent."""
    out: dict[str, Any] = {}
    for onset, at in ONSETS.items():
        full = strength * cfg.trial.cue_c0 * gain_at(gain_ratio, onset)
        right = total = 0
        for twin in twins:
            share = (mini or {}).get(twin.session, MINI)
            push = ss.Push(force={"left": share * full, "right": 0.0, "both": full})
            c = counts[twin.session]
            n_full, n_mini = c[f"l_{onset}_Full"], c[f"l_{onset}_Mini"]
            if n_full + n_mini == 0:
                continue
            timing = at_lick(ss.Timing(SAMPLE_S, DELAY_S, at, PULSE_S, 0.0), latency[twin.session])
            site = np.array(
                [ss.SITE_CODES["both"]] * n_full + [ss.SITE_CODES["left"]] * n_mini, dtype=np.int8
            )
            side = np.full(site.size, -1, dtype=np.int8)
            z = ball(
                landscape,
                timing,
                side,
                site,
                twin.sigma,
                push=push,
                seed=ss.seed_of(twin.session, "finkelstein flip", onset, strength),
                config=cfg,
            )
            right += int(np.sum(sides(landscape, z[:, -1]) == 1))
            total += site.size
        out[onset] = {"right": right, "trials": total, "share": right / total if total else None}
    return out


def undisturbed_at_lick(
    twins: Sequence[Twin], latency: dict[str, float], landscape: Landscape, cfg: ToyConfig
) -> dict[str, Any]:
    """``undisturbed`` with each ball's side read at the lick (D-174). The ball's own sigma is
    still read in the delay's last 600 ms before the go cue, reported beside the read sigma
    (D-175)."""
    st = ss.SETTINGS
    hits = total = 0
    ratios = []
    for twin in twins:
        side, site = ss.layout(twin, ss.seed_of(twin.session, "layout"), {})
        z = ball(
            landscape,
            at_lick(TIMING, latency[twin.session]),
            side,
            site,
            twin.sigma,
            push=None,
            seed=ss.seed_of(twin.session, "ball"),
            config=cfg,
        )
        hits += int(np.sum(sides(landscape, z[:, -1]) == side))
        total += side.size
        binned = score.binned_truth(z[:, : round(TIMING.go / ss.DT_S) + 1], st.bin_s, ss.DT_S)
        starts = np.arange(binned.shape[1], dtype=float) * st.bin_s
        go = TIMING.go
        window = (starts >= go - st.window_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
        usable = projection.fitting_bins(binned.shape, np.arange(side.size), window, starts, None)
        lags = projection.multi_lag_noise(binned, usable, bin_s=st.bin_s)
        ratios.append(np.nan if lags["sigma"] is None else lags["sigma"] / twin.sigma)
    ratio = np.array(ratios)
    return {
        "correct": 100.0 * hits / total,
        "true_sigma_ratio": float(np.nanmedian(ratio)) if np.isfinite(ratio).any() else None,
    }


# --- the two further forms of D-177 ---------------------------------------------------------------

#: T-T28's quartic two_wells, the curved-bottom shape tried at the realistic toy's cue of 5, a = b =
#: 32 at its end, here the mean of its scale over the delay (D-177).
QUARTIC_DEPTH = 32.0
#: The gate form's end-to-start push gain ratios over the delay, falling (D-177).
GATE_RATIOS = (1.0, 1 / 2, 1 / 3, 1 / 5, 1 / 10)


def _scale(start: float, end: float, t: float) -> float:
    frac = min(max((t - SAMPLE_S) / DELAY_S, 0.0), 1.0)
    return start + (end - start) * frac


def _mean_one(ratio: float) -> tuple[float, float]:
    """The start and end of a linear schedule whose end is ``ratio`` times its start and whose
    two ends average 1."""
    start = 2.0 / (1.0 + ratio)
    return start, ratio * start


class ScaledQuartic(Landscape):
    """two_wells, a z - b z^3, its drift scaled linearly through the delay as ``ScaledWells``."""

    def scale(self, t: float) -> float:
        return _scale(self.params["s_start"], self.params["s_go"], t)

    def drift(self, z: Array, t: float = 0.0, side: npt.ArrayLike | None = None) -> Array:
        out: Array = self.scale(t) * super().drift(z, t, side)
        return out


def quartic_at(ratio: float) -> ScaledQuartic:
    """T-T28's quartic two_wells whose depth runs from s to ``ratio`` times s over the delay, the
    mean of the two being 1 (D-177)."""
    s_start, s_go = _mean_one(ratio)
    return ScaledQuartic(
        name="two_wells",
        params={"a": QUARTIC_DEPTH, "b": QUARTIC_DEPTH, "s_start": s_start, "s_go": s_go},
        bound=ss.BOUND,
        sample_s=SAMPLE_S,
        delay_s=DELAY_S,
    )


def gain_at(ratio: float, onset: str) -> float:
    """The gate form's push gain over a distractor's pulse (D-177): a gain falling linearly
    through the delay from g to ``ratio`` times g, the two ends averaging 1, taken at the pulse's
    middle, which for a linear gain is its mean over the pulse."""
    g_start, g_end = _mean_one(ratio)
    middle = ONSETS[onset] + PULSE_S / 2
    return g_start + (g_end - g_start) * middle / DELAY_S


# --- D-178: the true sigma calibrated so the read sigma matches the session's ---------------------

SIGMA_LOW, SIGMA_HIGH, SIGMA_TOLERANCE, SIGMA_STEPS = 0.25, 8.0, 0.05, 10


def knob_and_sigma(
    twin: Twin, landscape: Landscape, cfg: ToyConfig, latency: float
) -> dict[str, Any]:
    """The twin's true sigma and R knob together (D-178): an outer bisection on log m sets the
    ball's sigma, m times the session's read sigma, so that the toy's read sigma, the multi-lag
    sigma of its decoded plain trials at the R knob, comes within 5% of the session's, and at each
    m the R knob is calibrated as ``knob_at_lick`` does. The read sigma rises with m. Returns m,
    the true sigma, the knob, R and the read sigma reached, and every step tried."""
    lo, hi = np.log(SIGMA_LOW), np.log(SIGMA_HIGH)
    guess = 0.0
    tried: list[dict[str, Any]] = []
    for _ in range(SIGMA_STEPS):
        m = float(np.exp(guess))
        got = knob_at_lick(replace(twin, sigma=m * twin.sigma), landscape, cfg, latency)
        reading = got["reading"]
        read = None if not reading or reading["sigma"] is None else reading["sigma"] / twin.sigma
        tried.append(
            {
                "m": m,
                "lam": got["lam"],
                "R": got["R"],
                "read_ratio": read,
                "reading": reading,
                "correct": got["correct"],
            }
        )
        if read is not None and abs(read - 1.0) <= SIGMA_TOLERANCE:
            break
        if read is None or read < 1.0:
            lo = guess
        else:
            hi = guess
        guess = (lo + hi) / 2
    good = [t for t in tried if t["read_ratio"] is not None and t["R"]]
    if not good:
        return {
            "m": None,
            "sigma_true": None,
            "lam": None,
            "R": None,
            "read_ratio": None,
            "reading": None,
            "tried": tried,
        }
    best = min(good, key=lambda t: abs(np.log(t["read_ratio"])))
    return {
        "m": best["m"],
        "sigma_true": best["m"] * twin.sigma,
        "lam": best["lam"],
        "R": best["R"],
        "read_ratio": best["read_ratio"],
        "reading": best["reading"],
        "correct": best["correct"],
        "tried": tried,
    }


# --- D-182: the read sigma taken apart, and a spread of ramps injected ----------------------------

#: The ramp's spread (D-182): each trial's ramp is a constant velocity drawn from a normal whose
#: standard deviation is the twin's true sigma over the square root of 0.4 s, so that at lag 8,
#: 0.4 s, it adds as much variance as the noise that drives the ball.
RAMP_LAG_S = 0.4


def decomposition(
    twin: Twin, landscape: Landscape, cfg: ToyConfig, latency: float, *, lam: float, ramp: bool
) -> dict[str, Any]:
    """D-182 at one twin and knob ``lam``: the read sigma, the multi-lag line of the decode,
    beside the same line on the ball's own binned positions, rescaled as the decode is, over
    every drift trial and over the drift trials that stay inside one well through the window,
    so that the read splits into movement inside a well, crossings and decode error. With
    ``ramp`` the cells read the ball plus a ramp from the window's start, each trial's at its own
    velocity, the ball itself unchanged, and the line on those positions is given too. Each line
    comes with D-182's quadratic fit (``projection.multi_lag_curvature``)."""
    st = ss.SETTINGS
    seeds = {tag: ss.seed_of(twin.session, tag) for tag in ss.TAGS}
    side, site = ss.layout(twin, seeds["layout"], {})
    z = ss.ball(
        landscape,
        at_lick(TIMING, latency),
        side,
        site,
        twin.sigma,
        push=None,
        seed=seeds["ball"],
        config=cfg,
    )
    correct = np.where(z[:, -1] >= 0, 1, -1) == side
    z = np.asarray(z[:, : round(TIMING.go / ss.DT_S) + 1], dtype=float)
    t = np.arange(z.shape[1], dtype=float) * ss.DT_S
    spread = twin.sigma / np.sqrt(RAMP_LAG_S) if ramp else 0.0
    velocity = np.random.default_rng(ss.seed_of(twin.session, "ramp")).normal(0.0, 1.0, side.size)
    seen = z + spread * velocity[:, None] * np.clip(t - (TIMING.go - st.window_s), 0.0, None)
    cells = ss.knob(ss.draw(cfg, twin.units, seeds["cells"]), lam)
    left = ss.hemispheres(twin.units, twin.left_share)
    base = ss.counts(cells, seen, left, site, TIMING.light())
    dec = ss.decode(
        base,
        side,
        correct,
        np.zeros(side.size, dtype=bool),
        go=TIMING.go,
        split_seed=seeds["training"],
    )
    if isinstance(dec, str):
        return {"twin": twin.session, "ramp": ramp, "failure": dec}
    ball, (m_right, m_left) = ss._rescale(
        score.binned_truth(z, st.bin_s, ss.DT_S), dec.end, side, dec.train
    )
    seen_binned = (2.0 * score.binned_truth(seen, st.bin_s, ss.DT_S) - (m_right + m_left)) / (
        m_right - m_left
    )
    scale = 2.0 / (m_right - m_left)
    usable = projection.fitting_bins(dec.z.shape, dec.drift_trials, dec.window, dec.starts, None)
    signs = np.sign(ball[np.ix_(dec.drift_trials, np.flatnonzero(dec.window))])
    stay = dec.drift_trials[np.all(signs == signs[:, :1], axis=1)]
    inside = projection.fitting_bins(dec.z.shape, stay, dec.window, dec.starts, None)
    seed = ss.seed_of(twin.session, "curvature", ramp)

    def fit(x: Array, mask: npt.NDArray[np.bool_]) -> dict[str, Any]:
        return projection.multi_lag_curvature(x, mask, bin_s=st.bin_s, seed=seed)

    return {
        "twin": twin.session,
        "ramp": ramp,
        "failure": "",
        "sigma_true_rescaled": twin.sigma * scale,
        "ramp_sd_rescaled": spread * scale,
        "expected_quadratic": (spread * scale * st.bin_s) ** 2,
        "crossing_share": 1.0 - stay.size / dec.drift_trials.size,
        "read": fit(dec.z, usable),
        "ball": fit(ball, usable),
        "within": fit(ball, inside),
        "seen": fit(seen_binned, usable),
    }


# --- D-183: Chen's fitted store as the twins' landscape -----------------------------------------

#: The v2 Chen fit (D-183): its record, committed beside the fit, and the commit that built it.
CHEN_FIT = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "chen_fit.json.gz"
CHEN_FIT_COMMIT = "650ea8e"


@dataclass(frozen=True)
class StoreWells(Landscape):
    """Chen's fitted store as the twins' landscape (D-183): the v2 fit's spline as fitted over its
    fitted range, held at its edges outside it, its drift scaled linearly through the delay as
    the depth form scales a landscape (D-176), the mean scale 1. A trial is held at its
    instructed side's stable point through the sample and runs from there (``ball``), the ball
    reflecting at the range's ends, and its side is read at the unstable point between the two
    wells, as #183 read an error."""

    tck: tuple[Array, Array, int] | None = None
    lo: float = float("nan")
    hi: float = float("nan")
    left: float = float("nan")
    right: float = float("nan")
    boundary: float = 0.0

    def scale(self, t: float) -> float:
        p = self.params
        frac = min(max((t - self.sample_s) / self.delay_s, 0.0), 1.0)
        return float(p["s_start"] + (p["s_go"] - p["s_start"]) * frac)

    def drift(self, z: Array, t: float = 0.0, side: npt.ArrayLike | None = None) -> Array:
        assert self.tck is not None
        f = np.asarray(splev(np.clip(np.asarray(z, dtype=float), self.lo, self.hi), self.tck))
        out: Array = self.scale(t) * f
        return out


def store_at(ratio: float = 1.0) -> StoreWells:
    """Chen's fitted store whose depth runs from s to ``ratio`` times s over the delay, the mean
    of the two being 1, from the fit record of 650ea8e."""
    fit = _read(CHEN_FIT)
    if not str(fit["commit"]).startswith(CHEN_FIT_COMMIT):
        raise ValueError(f"the Chen fit record is from {fit['commit']}, not {CHEN_FIT_COMMIT}")
    lo, hi = (float(v) for v in fit["pooled"]["range"])
    shapes = fit["pooled"]["shapes"]
    beta = np.asarray(shapes["coefficients"]["store"], dtype=float)
    points = shapes["fixed_points"]["store"]
    left = max(s for s in points["both stable"] if s < 0)
    right = min(s for s in points["both stable"] if s > 0)
    boundary = next(u for u in points["both unstable"] if left < u < right)
    s_start, s_go = _mean_one(ratio)
    return StoreWells(
        name=f"Chen's store, ratio {ratio:g}",
        params={"s_start": s_start, "s_go": s_go},
        bound=max(abs(lo), abs(hi)),
        sample_s=SAMPLE_S,
        delay_s=DELAY_S,
        tck=filtered.spline_tck(beta, lo, hi),
        lo=lo,
        hi=hi,
        left=left,
        right=right,
        boundary=boundary,
    )


def ball(
    landscape: Landscape,
    timing: ss.Timing,
    side: npt.NDArray[np.int8],
    site: npt.NDArray[np.int8],
    sigma: float,
    *,
    push: ss.Push | None,
    seed: int,
    config: ToyConfig,
) -> npt.NDArray[np.float32]:
    """``ss.ball`` on the landscape, or, on Chen's store (D-183), each trial held at its
    instructed side's stable point through the sample and run from there with no cue, the push
    timed from the delay's start as before and the ball reflecting at the store's range."""
    if not isinstance(landscape, StoreWells):
        return ss.ball(landscape, timing, side, site, sigma, push=push, seed=seed, config=config)
    held = round(timing.sample_s / ss.DT_S)
    delay = ss.Timing(0.0, timing.delay_s, timing.onset_s, timing.full_s, timing.ramp_s)
    start = np.where(side == 1, landscape.right, landscape.left)
    z = ss.ball(
        replace(landscape, sample_s=0.0),
        delay,
        side,
        site,
        sigma,
        push=push,
        seed=seed,
        config=config,
        start=start,
        edges=(landscape.lo, landscape.hi),
    )
    out: npt.NDArray[np.float32] = np.concatenate([np.repeat(z[:, :1], held, axis=1), z], axis=1)
    return out


def sides(landscape: Landscape, z_end: npt.ArrayLike) -> npt.NDArray[np.int8]:
    """The side each ball is read on: right at or past the store's unstable point between its
    wells (D-183), at or past zero on every other landscape."""
    boundary = landscape.boundary if isinstance(landscape, StoreWells) else 0.0
    out: npt.NDArray[np.int8] = np.where(np.asarray(z_end) >= boundary, 1, -1).astype(np.int8)
    return out
