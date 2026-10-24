"""Held-out scoring of the v2 Chen fit, section 7 of prereg-bio1-v2 (#168). Run once, after
Aarushi wrote "score" (D-158, D-164).

The models are the three shapes the fit recorded (`reports/bio/chen_fit/runs/chen_fit.json.gz`),
rebuilt from their coefficients on the recorded range, and their fixed points are checked against
the record before any trial is read. Each session's instrument is rebuilt as the fit built it
(``reading.instrument``) and its sigma checked against the record before its score half is
decoded. No outcome of a silenced trial is read: every outcome here reads decoded positions, and
bimodality reads undisturbed trials, whose outcomes are not locked.

- The primary outcome. The score half is the v2 list's score half left by section 4's steps
  (``chen.fit_half_rows`` with the halves' names swapped). A trial's scored bins are those of the
  last 600 ms of the delay that start at or after its light off, and its score under a model is
  the grid filter's log-likelihood of its later bins given its first, with the model's drift and
  the session's sigma (``routes.filtered``). Scores are kept per site and per session.
- Pass and fail (D-152, D-153, D-155, D-163). The margin over each rival is the store's pooled
  score less the rival's, raw and less the store's edf over the rival's, with its 95% percentile
  interval over 1,000 resamples of sessions, the fit held fixed (``filtered.margins``). The store
  passes when the penalised interval is wholly above zero against every rival and its fit holds
  two stable points with one unstable point between them, as ``filtered.two_wells`` applies it,
  each stable point with binned data on both sides (``filtered.store_passes``).
- The reversed-task secondary (decision 19, D-160, D-162). cue_driven as fitted on the primary set,
  scored on each reversed session's score half with each trial's drift chosen by its instructed
  lick and, apart, by its pole position, which follows from the instructed lick through the
  session's task (T-C21).
- The recovery endpoint on the fit half and bimodality on the undisturbed correct trials, as v1
  read them (``intention.bio.fit.secondary``, D-161).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.data.format import Session
from intention.bio.fit import chen, reading, secondary
from intention.bio.toy.routes import filtered

Array = npt.NDArray[np.float64]
MODELS = ("store", "single_well", "cue_driven")
RIVALS = ("single_well", "cue_driven")
RESAMPLES = 1000
LEVEL = 0.95
MINIMUM_SESSIONS, MINIMUM_TRIALS = 30, 2074  # section 9 (D-154)
FULL_END_SPREAD_S = 0.02  # v1's check that a set's full power ends at one time
#: Each task's mapping of pole position to lick against the standard task's (T-C21).
SAME_MAPPING = ("Standard task", "Reversed tactile stimulus task")
REVERSED_MAPPING = ("Reversed contingency task", "Fully reversed task")


def seed_of(tag: str) -> int:
    return reading.seed_of(chen.DATASET, "scoring", tag)


def models_from_unchecked(pooled: dict[str, Any]) -> dict[str, filtered.Model]:
    """The three shapes rebuilt from a fit record's coefficients on its range."""
    lo, hi = pooled["range"]
    c = {k: np.asarray(v, dtype=float) for k, v in pooled["shapes"]["coefficients"].items()}
    return {
        "store": filtered.spline_model(c["store"], lo, hi),
        "single_well": filtered.spline_model(c["single_well"], lo, hi, "single_well"),
        "cue_driven": filtered.Model(
            "cue_driven",
            lo=lo,
            hi=hi,
            by_side=(
                filtered.spline_tck(c["cue_driven right"], lo, hi),
                filtered.spline_tck(c["cue_driven left"], lo, hi),
            ),
        ),
    }


def models_from(pooled: dict[str, Any]) -> dict[str, filtered.Model]:
    """The three shapes rebuilt from the fit record's coefficients on its range, refused when
    their fixed points differ from the record's."""
    lo, hi = pooled["range"]
    models = models_from_unchecked(pooled)
    for name, model in models.items():
        got = filtered.fixed_points(model, lo, hi)
        want = pooled["shapes"]["fixed_points"][name]
        same = set(got) == set(want) and all(
            len(got[k]) == len(want[k]) and np.allclose(got[k], want[k]) for k in got
        )
        if not same:
            raise ValueError(f"{name}: the rebuilt model's fixed points differ from the fit record")
    return models


def score_half_rows(
    session: Session, halves: dict[int, str]
) -> tuple[npt.NDArray[np.int64], dict[str, int]]:
    """The score half's silenced trials the scoring reads, rows of the trials table, left by the
    steps the fit half passes through, and each step's count."""
    swapped = {t: "fit" if h == "score" else "score" for t, h in halves.items()}
    return chen.fit_half_rows(session, swapped)


@dataclass(frozen=True)
class Half:
    """Silenced trials decoded with a session's instrument: their rows, sides and sites, their
    log-likelihoods on the grid, and each trial's first scored bin, -1 below two bins."""

    rows: npt.NDArray[np.int64]
    side: npt.NDArray[np.int8]
    site: npt.NDArray[np.str_]
    power: Array
    z: Array
    loglik: Array
    first: npt.NDArray[np.int64]
    last: int


def decode_half(session: Session, inst: reading.Instrument, rows: npt.NDArray[np.int64]) -> Half:
    """``rows`` decoded with ``inst``, with each trial's scored bins: those of the last 600 ms of
    the delay that start at or after its light off."""
    t = session.trials
    z, loglik = inst.decode(session, rows)
    offs = chen.light_off(session)[rows] - (t["t_go"][rows] - chen.SPAN_S)
    first = np.full(rows.size, -1, dtype=np.int64)
    for i, off in enumerate(offs.tolist()):
        cols = np.flatnonzero(inst.window & (inst.starts >= off - 1e-9))
        if cols.size >= 2:
            first[i] = int(cols[0])
    side = np.where(t["lick_side_instructed"][rows] == "right", 1, -1).astype(np.int8)
    return Half(
        rows=rows,
        side=side,
        site=t["perturbation_site"][rows].astype(str),
        power=t["perturbation_power_derived"][rows].astype(float),
        z=z,
        loglik=loglik,
        first=first,
        last=int(np.flatnonzero(inst.window)[-1]),
    )


def filter_trials(
    inst: reading.Instrument,
    half: Half,
    sigma: float,
    *,
    mask: npt.NDArray[np.bool_],
    side: npt.NDArray[np.int8],
) -> filtered.Trials:
    """The trials of ``half`` under ``mask`` for the grid filter, each with the drift side
    ``side``, grouped by their first scored bin."""
    groups = []
    for first in sorted({int(f) for f in half.first[mask & (half.first >= 0)]}):
        members = np.flatnonzero(mask & (half.first == first))
        cols = np.arange(first, half.last + 1)
        groups.append((half.loglik[np.ix_(members, cols)].astype(np.float32), side[members]))
    return filtered.Trials(inst.session_id, inst.grid, sigma, groups)


def cue_sides(side: npt.NDArray[np.int8], task: str) -> npt.NDArray[np.int8]:
    """The drift side each trial's pole position names under the standard task's mapping: its
    instructed side in a task with the standard mapping, the other side in a reversed one."""
    if task in SAME_MAPPING:
        return side.copy()
    if task in REVERSED_MAPPING:
        out: npt.NDArray[np.int8] = (-side).astype(np.int8)
        return out
    raise ValueError(f"no mapping is recorded for the task {task!r}")


def score_session(
    session: Session,
    halves: dict[int, str],
    models: dict[str, filtered.Model],
    recorded: dict[str, Any] | None,
) -> dict[str, Any]:
    """One session's held-out scores. A standard-task session with a fit record gets the primary
    scores per site, the recovery endpoint on its fit half and its bimodality endpoints. A
    reversed-task session gets cue_driven's scores under both indexings."""
    t = session.trials
    sid = session.sidecar.session_id
    task = chen.task(session)
    out: dict[str, Any] = {"session": sid, "task": task}
    rows_u, _ = reading.chen_rows(session)
    if rows_u.size < 20:
        return out | {"failure": "too few trials"}
    inst = reading.instrument(session, rows_u, dataset=chen.DATASET, span_s=chen.SPAN_S)
    if isinstance(inst, str):
        return out | {"failure": inst}
    lags = reading.noise(inst)
    if lags["sigma"] is None:
        return out | {"failure": "noise"}
    sigma = float(lags["sigma"])
    if recorded is not None and sigma != recorded["sigma"]:
        raise ValueError(f"{sid}: sigma {sigma} differs from the fit record's {recorded['sigma']}")
    rows, removed = score_half_rows(session, halves)
    half = decode_half(session, inst, rows)
    scored = half.first >= 0
    out |= {
        "failure": "",
        "sigma": sigma,
        "R": lags["intercept"] / 2,
        "removed": removed,
        "trial_ids": t["trial_id"][rows].astype(int).tolist(),
        "trials": int(scored.sum()),
        "unscored": int((~scored).sum()),
    }
    if task == chen.STANDARD:
        if recorded is None:
            return out | {"failure": "no fit record"}
        sites = {}
        for site in chen.SITES:
            mask = scored & (half.site == site)
            trials = filter_trials(inst, half, sigma, mask=mask, side=half.side)
            power = half.power[mask]
            sites[site] = {
                "trials": int(mask.sum()),
                "pairs": trials.pairs,
                "power": power[np.isfinite(power)].tolist(),
                **{m: filtered.log_likelihood(models[m], trials) for m in MODELS},
            }
        out["sites"] = sites
        out["pairs"] = int(sum(s["pairs"] for s in sites.values()))
        for m in MODELS:
            out[m] = float(sum(s[m] for s in sites.values()))
        out["recovery"] = recovery(session, halves, inst)
        out["endpoints"] = endpoints(session, rows_u, inst)
    else:
        cue = models["cue_driven"]
        lick = filter_trials(inst, half, sigma, mask=scored, side=half.side)
        by_cue = filter_trials(inst, half, sigma, mask=scored, side=cue_sides(half.side, task))
        out["pairs"] = lick.pairs
        out["lick"] = filtered.log_likelihood(cue, lick)
        out["cue"] = filtered.log_likelihood(cue, by_cue)
    return out


def recovery(session: Session, halves: dict[int, str], inst: reading.Instrument) -> dict[str, Any]:
    """The recovery endpoint on the fit half, per site, against the undisturbed drift trials'
    selectivity, as v1 read it (``secondary.recovery_times``)."""
    t = session.trials
    fit_rows, _ = chen.fit_half_rows(session, halves)
    z, _ = inst.decode(session, fit_rows)
    control = secondary._selectivity(inst.ml[inst.others], inst.side[inst.others])
    full_end = (
        t["perturbation_onset_s_derived"]
        + t["perturbation_full_power_s_derived"]
        - (t["t_go"] - chen.SPAN_S)
    )[fit_rows].astype(float)
    side = np.where(t["lick_side_instructed"][fit_rows] == "right", 1, -1).astype(np.int8)
    site = t["perturbation_site"][fit_rows].astype(str)
    out: dict[str, Any] = {}
    for name in chen.SITES:
        mine = site == name
        entry: dict[str, Any] = {"trials": int(mine.sum()), "read": False, "seconds": None}
        sides = side[mine]
        if min(int(np.sum(sides == 1)), int(np.sum(sides == -1))) >= 2:
            ends = full_end[mine]
            if np.ptp(ends) > FULL_END_SPREAD_S + 1e-9:
                entry["failure"] = "full power ends at different times"
            else:
                entry["read"] = True
                sel = secondary._selectivity(z[mine], sides)
                entry["seconds"] = secondary._first_recovered(
                    sel, control, inst.starts, float(ends.mean())
                )
        out[name] = entry
    return out


def endpoints(
    session: Session, rows_u: npt.NDArray[np.int64], inst: reading.Instrument
) -> dict[str, list[float]]:
    """The undisturbed correct drift trials' endpoints, the mean over the last 100 ms of the
    delay, normalised so that the session's right median is 1 and its left median 0, by
    instructed side, as v1's bimodality reads them (``secondary.endpoints``)."""
    correct = session.trials["outcome"][rows_u] == "correct"
    drift = inst.others[correct[inst.others]]
    end = inst.ml[np.ix_(drift, np.flatnonzero(inst.end))].mean(axis=1)
    right = inst.side[drift] == 1
    if right.sum() < 1 or (~right).sum() < 1:
        return {"right": [], "left": []}
    m_right, m_left = float(np.median(end[right])), float(np.median(end[~right]))
    norm = (end - m_left) / (m_right - m_left)
    return {"right": norm[right].tolist(), "left": norm[~right].tolist()}


def bootstrap(terms: Array, seed: int) -> dict[str, Any]:
    """A sum of per-session terms with its 95% percentile interval over 1,000 resamples of
    sessions."""
    draws = np.random.default_rng(seed).integers(0, terms.size, size=(RESAMPLES, terms.size))
    lo_q, hi_q = 100 * (1 - LEVEL) / 2, 100 * (1 + LEVEL) / 2
    lo, hi = np.percentile(terms[draws].sum(axis=1), [lo_q, hi_q])
    return {
        "margin": float(terms.sum()),
        "interval": [float(lo), float(hi)],
        "sessions": int(terms.size),
    }


def against_minimum(sessions: int, trials: int) -> str:
    """Section 9's minimum, 30 sessions and 2,074 scored trials, read on a set of its own."""
    return (
        "at or above it"
        if sessions >= MINIMUM_SESSIONS and trials >= MINIMUM_TRIALS
        else "below it"
    )


def fixed_point_table(
    points: dict[str, list[float]], lo: float, hi: float, bins: tuple[list[float], list[int]]
) -> list[dict[str, Any]]:
    """Each fixed point of a side-blind fit: its kind and position, its distance from each edge of
    the range, and the populated bins of D-155, at least 20 pairs, centred below and above it."""
    centres, pairs = np.asarray(bins[0], dtype=float), np.asarray(bins[1])
    kept = centres[pairs >= 20]
    rows = []
    for kind in ("both stable", "both unstable"):
        for p in points[kind]:
            below, above = int(np.sum(kept < p)), int(np.sum(kept > p))
            rows.append(
                {
                    "kind": kind.split()[1],
                    "position": float(p),
                    "from_lower_edge": float(p - lo),
                    "from_upper_edge": float(hi - p),
                    "bins_below": below,
                    "bins_above": above,
                    "both_sides": below > 0 and above > 0,
                }
            )
    return sorted(rows, key=lambda r: r["position"])
