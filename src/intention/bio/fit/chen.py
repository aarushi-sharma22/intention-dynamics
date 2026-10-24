"""The v2 fit on Chen 2021, the stages that read no outcome (#159).

It runs under D-132 to D-156 on the standard-task sessions whose undisturbed decode has a
multi-lag sigma, before v2 is tagged (D-158), and it stops before scoring. Nothing here calls the
held-out scoring function, and no trial of the v2 list's score half is binned.

Per session (``prepare``):

- The instrument is the nuisance table's (``reading.instrument``), built from the undisturbed
  trials alone, those ``reading.chen_rows`` keeps: each trial cut 3.0 s back from its go cue,
  Route A's projection on the training half of the correct trials drawn equal by side with the
  session's seed, the tuning curves on the 401-point grid over the trials each unit records, and
  the rescaling that puts the training trials' last 100 ms at -1 and +1. Sigma and R come from
  the multi-lag line through lags 1 to 8 on the other undisturbed trials' bins in the last 600 ms
  (D-125), so they equal the nuisance table's. A session without a sigma has no fit (D-123).
- The fit half's silenced trials are the v2 list's fit half (D-157) left by the steps in
  ``STEPS``, in order. They are decoded with the instrument and never help build it.
- The fitting trials of the grid filter (D-144) are the fit half's recovery phases, from the
  first 50 ms bin that starts at or after each trial's own light off to the go cue, grouped by
  that bin, and the undisturbed drift trials' last 600 ms of the delay, both at full weight
  (D-133, D-145). The emissions are each bin's Poisson log-likelihood on the grid, as the decode
  computes it.

Pooled (``fit``):

- The spline's range and the rivals' starting values come from the shared fit on the decoded
  recovery pairs at w = 0 (D-132, ``routes.shared``), whose binned pairs also give D-155's data
  on both sides, as the toy's stage 4 took them.
- single_well's k and cue_driven's k and c are fitted through the filter, as the toy's stage 4
  did, and single_well's line starts D-148's shapes.
- D-148's three shape classes are fitted through the filter on ``COEFFICIENTS`` cubic B-spline
  coefficients on the same knots, the store free, single_well falling and cue_driven falling on
  each cue side, with their effective degrees of freedom, likelihoods, coefficients and fixed
  points (``routes.filtered.fit_shapes``).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.data import chen2021
from intention.bio.data.format import Session
from intention.bio.fit import reading
from intention.bio.fit.session import SETTINGS
from intention.bio.toy.routes import filtered, shared

DATASET = chen2021.DATASET
SPAN_S = reading.CHEN_SAMPLE_S + reading.CHEN_DELAY_S  # sample onset to the go cue
STANDARD = "Standard task"
SITES = ("alm_left", "alm_right", "alm_both")
#: The B-spline coefficients of D-148's three shapes, the store's penalty, as the v2 toy's
#: stage 4 fitted them (reports/toy/toy_v2_report.md).
COEFFICIENTS = 10
#: The steps that leave the fit half's silenced trials, in order, each with what it removes.
STEPS = (
    ("CE5 to CE8", "the exclusion rules of D-137"),
    ("delay", "a delay other than 1.7 s"),
    ("decision 5", "fewer than 40 units recording"),
    ("side or go cue", "an unknown instructed side or go cue"),
    ("no light off", "no light off measured in the trace"),
    ("site", "a site other than left, right or both ALM"),
)


def task(session: Session) -> str:
    """The session's task, which the loader writes into the sidecar's notes."""
    found = re.search(r"Task: ([^.]+)\.", session.sidecar.notes)
    return found.group(1) if found else "not stated"


def light_off(session: Session) -> npt.NDArray[np.float64]:
    """Each trial's light off in seconds from trial start: the measured onset, time at full
    power and ramp from the laser trace (rule C6)."""
    t = session.trials
    out: npt.NDArray[np.float64] = (
        t["perturbation_onset_s_derived"]
        + t["perturbation_full_power_s_derived"]
        + t["perturbation_ramp_s_derived"]
    ).astype(float)
    return out


def fit_half_rows(
    session: Session, halves: dict[int, str]
) -> tuple[npt.NDArray[np.int64], dict[str, int]]:
    """The fit half's silenced trials the fit reads, rows of the trials table, and the count
    each step of ``STEPS`` removes. ``halves`` maps each listed trial id to its half, and a
    score-half trial is never among the rows."""
    t = session.trials
    ids = t["trial_id"].astype(np.int64)
    fit = np.array([halves.get(int(i)) == "fit" for i in ids], dtype=bool)
    listed = np.array([int(i) in halves for i in ids], dtype=bool)
    if np.any(listed != t["perturbed"].astype(bool)):
        raise ValueError(
            f"{session.sidecar.session_id}: the v2 list and the perturbed field disagree"
        )
    excluded = np.zeros(len(t), dtype=bool)
    for mask in chen2021.analysis_exclusions(session).values():
        excluded |= mask
    masks = {
        "CE5 to CE8": excluded,
        "delay": ~(np.abs(t["delay_length_s"] - reading.CHEN_DELAY_S) <= reading.DELAY_TOLERANCE_S),
        "decision 5": t["units_recording"] < reading.MIN_UNITS,
        "side or go cue": (t["lick_side_instructed"] == "unknown") | ~np.isfinite(t["t_go"]),
        "no light off": ~np.isfinite(light_off(session)),
        "site": ~np.isin(t["perturbation_site"], SITES),
    }
    out = ~fit
    removed = {}
    for name, _ in STEPS:
        hit = masks[name] & ~out
        removed[name] = int(hit.sum())
        out |= hit
    return np.flatnonzero(~out).astype(np.int64), removed


def recovery_groups(
    offs: npt.NDArray[np.float64], starts: npt.NDArray[np.float64], go: float, bin_s: float
) -> dict[int, npt.NDArray[np.int64]]:
    """The fit half's trials grouped by the first bin of their recovery phase, the first bin
    that starts at or after the trial's light off, ``offs`` being from the cut. A trial with
    fewer than two such bins before the go cue gives no pair and is left out."""
    inside = starts + bin_s <= go + 1e-9
    groups: dict[int, list[int]] = {}
    for i, off in enumerate(offs.tolist()):
        cols = np.flatnonzero(inside & (starts >= off - 1e-9))
        if cols.size >= 2:
            groups.setdefault(int(cols[0]), []).append(i)
    return {c: np.array(v, dtype=np.int64) for c, v in sorted(groups.items())}


@dataclass
class Prepared:
    """One session's part of the fit: its filter trials, its decoded paths for the shared fit,
    and what the record keeps."""

    session_id: str
    trials: filtered.Trials | None = None
    paths: shared.Paths | None = None
    record: dict[str, Any] = field(default_factory=dict)

    @property
    def failure(self) -> str:
        return str(self.record.get("failure", ""))


def prepare(session: Session, halves: dict[int, str]) -> Prepared:
    """One session's instrument, its fit half decoded with it, its sigma and R, and its
    fitting trials for the grid filter. ``halves`` is the v2 list's halves for the session."""
    st = SETTINGS
    sid = session.sidecar.session_id
    t = session.trials
    rows, removed_undisturbed = reading.chen_rows(session)
    fit_rows, removed_fit = fit_half_rows(session, halves)
    record: dict[str, Any] = {
        "session": sid,
        "task": task(session),
        "units": len(session.units),
        "removed": {"undisturbed": removed_undisturbed, "fit half": removed_fit},
        "listed": {
            "fit": sum(h == "fit" for h in halves.values()),
            "score": sum(h == "score" for h in halves.values()),
        },
        "trial_ids": {
            "undisturbed": t["trial_id"][rows].astype(int).tolist(),
            "fit": t["trial_id"][fit_rows].astype(int).tolist(),
        },
    }
    if rows.size < 20:
        return Prepared(sid, record=record | {"failure": "too few trials"})
    inst = reading.instrument(session, rows, dataset=DATASET, span_s=SPAN_S)
    if isinstance(inst, str):
        return Prepared(sid, record=record | {"failure": inst})
    lags = reading.noise(inst)
    record |= {
        "undisturbed": int(rows.size),
        "training": int(inst.train.size),
        "drift_trials": int(inst.others.size),
        "seed": inst.seed,
        "sigma": lags["sigma"],
        "R": lags["intercept"] / 2,
        "slope": lags["slope"],
        "intercept": lags["intercept"],
        "ratio": lags["intercept"] / lags["slope"] if lags["slope"] > 0 else None,
        "scale": list(inst.scale),
        "units_recording": float(np.median(t["units_recording"][rows])),
    }
    if lags["sigma"] is None:
        return Prepared(sid, record=record | {"failure": "noise"})
    if fit_rows.size == 0:
        return Prepared(sid, record=record | {"failure": "no fit-half trial"})

    z_fit, loglik_fit = inst.decode(session, fit_rows)
    cut = t["t_go"][fit_rows] - SPAN_S
    offs = light_off(session)[fit_rows] - cut
    go = SPAN_S
    groups = recovery_groups(offs, inst.starts, go, st.bin_s)
    side_fit = np.where(t["lick_side_instructed"][fit_rows] == "right", 1, -1).astype(np.int8)
    window_cols = np.flatnonzero(inst.window)
    last = int(np.flatnonzero(inst.starts + st.bin_s <= go + 1e-9)[-1])
    emitted: list[tuple[npt.NDArray[np.float32], npt.NDArray[np.int8]]] = []
    for first, members in groups.items():
        cols = np.arange(first, last + 1)
        emitted.append((loglik_fit[np.ix_(members, cols)].astype(np.float32), side_fit[members]))
    emitted.append(
        (inst.loglik[np.ix_(inst.others, window_cols)].astype(np.float32), inst.side[inst.others])
    )
    sigma = float(lags["sigma"])
    trials = filtered.Trials(sid, inst.grid, sigma, emitted)

    n_u = rows.size
    paths = shared.Paths(
        name=sid,
        z=np.vstack([inst.ml, z_fit]),
        side=np.concatenate([inst.side, side_fit]),
        drift_trials=inst.others,
        fit_rows=n_u + np.arange(fit_rows.size, dtype=np.int64),
        score_rows=np.zeros(0, dtype=np.int64),
        off=float(np.median(offs)) if offs.size else float("nan"),
        starts=inst.starts,
        window=inst.window,
        go=go,
        sigma=sigma,
        R=float(record["R"]),
        offs={n_u + i: float(o) for i, o in enumerate(offs.tolist())},
    )
    sites = t["perturbation_site"][fit_rows].astype(str)
    record |= {
        "failure": "",
        "fit_half": int(fit_rows.size),
        "fit_half_by_site": {s: int(np.sum(sites == s)) for s in SITES},
        "recovery_trials": int(sum(m.size for m in groups.values())),
        "light_off_from_delay_s": float(
            np.median(light_off(session)[fit_rows] - t["t_delay_start"][fit_rows])
        )
        if fit_rows.size
        else None,
        "filter_pairs": trials.pairs,
    }
    return Prepared(sid, trials, paths, record)


def fit(prepared: list[Prepared]) -> dict[str, Any]:
    """The pooled fit on the sessions that have one: the shared fit on decoded recovery pairs
    for the range, the rivals through the filter, and D-148's three shapes through the filter."""
    usable = [p for p in prepared if p.trials is not None and p.paths is not None]
    fit_set = [p.trials for p in usable if p.trials is not None]
    paths = [p.paths for p in usable if p.paths is not None]
    cheap = shared.fit(paths, 0.0)
    if not cheap.ok:
        return {"failure": f"shared fit: {cheap.failure}", "sessions": len(usable)}
    start = filtered.models_of(cheap)
    lo, hi = cheap.lo, cheap.hi
    rivals, rival_info = filtered.fit_rivals(fit_set, start)
    models, info = filtered.fit_shapes(
        fit_set, COEFFICIENTS, lo=lo, hi=hi, line_k=rivals["single_well"].k
    )
    return {
        "failure": "",
        "sessions": len(usable),
        "coefficients": COEFFICIENTS,
        "range": [lo, hi],
        "shared": {
            "single_k": cheap.single_k,
            "cue_k": cheap.cue_k,
            "cue_c": cheap.cue_c,
            "recovery_pairs": cheap.recovery_pairs,
            "stable": list(cheap.stable),
            "ridges": list(cheap.ridges),
        },
        "bins": {
            "centres": cheap.centres.tolist(),
            "pairs": cheap.pairs.tolist(),
            "drift": cheap.drift.tolist(),
        },
        "rivals": rival_info,
        "shapes": info,
        "models": sorted(models),
    }


def touched_score_half(record: dict[str, Any], halves: dict[str, dict[int, str]]) -> list[str]:
    """Every trial a fit record says it read that the v2 list puts in the score half, as
    "session/trial", or a fit-half trial it read that the list does not hold. Empty when the fit
    kept away from the score half. ``halves`` maps each session to its list halves."""
    out = []
    for s in record["sessions"]:
        mine = halves.get(s["session"], {})
        for trial in s["trial_ids"]["undisturbed"]:
            if trial in mine:
                out.append(f"{s['session']}/{trial}")
        for trial in s["trial_ids"]["fit"]:
            if mine.get(trial) != "fit":
                out.append(f"{s['session']}/{trial}")
    return out
