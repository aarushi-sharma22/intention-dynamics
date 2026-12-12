"""The hold share in the mouse (D-383, Part 1c): Finkelstein 2021's fit half, exploratory.

The recipe is `prereg/bio_mouse_hold.md`, as fixed after the threat audit of 11 December 2026.
Per session an axis is fitted on the correct trials of the axis half of the plain trials,
positions are read on the denominator half and on the fit-half distractor trials, and the follow
share is the Full distractor's displacement over the instruction's at the same lag. No locked
outcome is read: the lock masks them, and this script never looks at the outcome column of a
distractor trial. The outcomes of plain trials are open (D-194) and are read for the axis fit
and the plan criterion only.

    python -I scripts/bio/mouse_hold.py numbers [OUT_DIR] [PROCESSED_SESSIONS_DIR] [KEY=VALUE ...]

A KEY=VALUE pair overrides a design constant for a sensitivity run, and the record shows it.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_hold_drive as hd

from intention.bio.data import format as fmt
from intention.bio.data import lock
from intention.bio.data.registry import PROCESSED_ROOT

DATASET = "finkelstein2021"
OUT = hd.REPO / "reports" / "bio" / "mouse_hold"

# the design, every constant listed in DESIGN_KEYS and written into the record
READ_FROM_S = 0.4  # the read window after an input: onset + READ_FROM_S to onset + READ_TO_S
READ_TO_S = 0.8
PRE_S = 0.4  # the pre window, the PRE_S before the onset
ONSETS_BEFORE_GO_S = {"early": 1.6, "late": 0.8}  # the Full distractor's named times before the go
INSTRUCTION_BEFORE_GO_S = 2.5  # the lick-right instruction's time before the go cue
SENSORY_AXIS_S = (2.5, 2.1)  # the sensory and the light axis: the instruction pulse, before go
ONSET_TOL_S = 0.05  # a distractor trial is used when its pulse sits within this of its named time
DELAY_S = 2.0  # a plain trial is used when its delay is within DELAY_TOL_S of this
DELAY_TOL_S = 0.05
BIN_S = 0.1  # the time course's bins
PERSIST_S = (1.2, 1.6)  # the persisting window after the early onset, against the read window
LATE_READ_S = 0.4  # the plan criterion reads the last LATE_READ_S before the go cue
MIN_TRIALS = 10  # a session enters a number with at least this many trials in each group
MIN_SESSIONS = 5  # an interval over sessions needs at least this many
MIN_MICE = 5  # the test's interval, over mice, needs at least this many
SD_FLOOR_HZ = 1.0  # a unit's standard deviation is floored here
SPAN_SHARE = 0.95  # a unit enters when recorded over at least this share of the used trials
MIN_UNITS = 5  # a session enters with at least this many kept units, the authors' own floor
PERMUTATIONS = 200  # the permutation null per session and onset
RESAMPLES = 1000
SEED = 20261211
SPLIT_TAG = "plain"  # the plain split's seed tag, changed for the second-seed sensitivity run
TEST_ONSET = "late"  # the prediction is tested at this onset, the other is described
DESIGN_KEYS = (
    "READ_FROM_S",
    "READ_TO_S",
    "PRE_S",
    "ONSETS_BEFORE_GO_S",
    "INSTRUCTION_BEFORE_GO_S",
    "SENSORY_AXIS_S",
    "ONSET_TOL_S",
    "DELAY_S",
    "DELAY_TOL_S",
    "BIN_S",
    "PERSIST_S",
    "LATE_READ_S",
    "MIN_TRIALS",
    "MIN_SESSIONS",
    "MIN_MICE",
    "SD_FLOOR_HZ",
    "SPAN_SHARE",
    "MIN_UNITS",
    "PERMUTATIONS",
    "RESAMPLES",
    "SEED",
    "SPLIT_TAG",
    "TEST_ONSET",
)
AREA = re.compile(r"Recorded area: (ALM|vS1) (left|right)")
RESPONDED = ("correct", "incorrect")
AXES = ("state", "light", "mean", "random")
PLAIN_GROUPS = ("den_right", "den_left", "axis_right", "axis_left")
KNOWN_SESSION = "sub-353936_ses-20170617"  # S5, whose distractor outcomes the scout read (D-172)


def design() -> dict[str, Any]:
    return {k: globals()[k] for k in DESIGN_KEYS}


# --- one session's trials and spikes ---------------------------------------------------------


def area_of(session: fmt.Session) -> str:
    found = AREA.search(session.sidecar.notes)
    if found is None:
        raise ValueError(f"{session.sidecar.session_id}: no single recorded area in the notes")
    return f"{found.group(1)} {found.group(2)}"


def plain_mask(session: fmt.Session) -> tuple[np.ndarray, int]:
    """The plain trials: no distractor, finite event times and a delay within DELAY_TOL_S of
    DELAY_S, whatever the outcome. Returns the mask and the count a bad delay dropped."""
    t = session.trials
    plain = np.asarray(t["perturbation_label_raw"]) == ""
    go = np.asarray(t["t_go"], dtype=float)
    start = np.asarray(t["t_delay_start"], dtype=float)
    ok = np.isfinite(go) & np.isfinite(start) & (np.abs((go - start) - DELAY_S) <= DELAY_TOL_S)
    return plain & ok, int((plain & ~ok).sum())


def plain_halves(session: fmt.Session) -> dict[int, str]:
    """The plain trials split within instructed side by a seeded permutation, half to the axis
    half and half to the denominator half (rule 1), no outcome read for the split."""
    t = session.trials
    rng = np.random.default_rng(hd.seed("mouse_hold", SPLIT_TAG, session.sidecar.session_id))
    out: dict[int, str] = {}
    plain, _ = plain_mask(session)
    for side in ("left", "right"):
        ids = np.sort(t["trial_id"][plain & (t["lick_side_instructed"] == side)])
        order = rng.permutation(ids)
        cut = order.size // 2
        out.update({int(x): "axis" for x in order[:cut]})
        out.update({int(x): "denominator" for x in order[cut:]})
    return out


def distractor_trials(session: fmt.Session) -> tuple[dict[str, np.ndarray], dict[str, int]]:
    """The fit-half Full distractor trials at each onset, by the lock's halves in ALM and the same
    seeded split in vS1 (D-172, D-188). `early` and `late` are the lick-left trials whose pulse
    sits at its named time, `early_off` those the tolerance drops, `early_right` the lick-right
    trials at their named time. Returns the groups and the count dropped by the tolerance."""
    t = session.trials
    sid = session.sidecar.session_id
    halves = lock.listed(DATASET, sid)
    if not halves:
        perturbed = t[np.asarray(t["perturbed"], dtype=bool)]
        halves = lock.split(DATASET, sid, perturbed, lock.FINKELSTEIN_CONDITION)
    fit = np.array([halves.get(int(x)) == "fit" for x in t["trial_id"]])
    labels = np.asarray(t["perturbation_label_raw"])
    onset = np.asarray(t["perturbation_onset_s"], dtype=float)
    go = np.asarray(t["t_go"], dtype=float)
    ids = np.asarray(t["trial_id"])
    out: dict[str, np.ndarray] = {}
    dropped: dict[str, int] = {}
    for name, before in ONSETS_BEFORE_GO_S.items():
        at_time = np.abs((go - onset) - before) <= ONSET_TOL_S
        left = (labels == f"l_-{before}Full") & fit
        out[name] = ids[left & at_time]
        out[f"{name}_off"] = ids[left & ~at_time]
        out[f"{name}_right"] = ids[(labels == f"r_-{before}Full") & fit & at_time]
        dropped[name] = int((left & ~at_time).sum())
    return out, dropped


class Spikes:
    """One session's spikes, sorted by trial then time, with a count per unit in any window."""

    def __init__(self, session: fmt.Session) -> None:
        order = np.lexsort((session.spike_time_s, session.spike_trial_id))
        self.trial = session.spike_trial_id[order]
        self.time = session.spike_time_s[order]
        self.unit = session.spike_unit_index[order]
        self.n_units = session.units.shape[0]
        self.starts = np.searchsorted(self.trial, np.unique(self.trial), side="left")
        self.ends = np.searchsorted(self.trial, np.unique(self.trial), side="right")
        self.ids = np.unique(self.trial)
        t = session.trials
        self.go = dict(
            zip(t["trial_id"].tolist(), np.asarray(t["t_go"], dtype=float).tolist(), strict=True)
        )

    def span(self, trial_ids: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """A unit counts as recorded on a trial when the trial lies between its first and its last
        spike. The kept units are those recorded over at least SPAN_SHARE of the used trials, and
        the kept trials those every kept unit was recorded on, so no unit is read as silent where
        it was not recorded. Returns the mask over units and the mask over `trial_ids`."""
        pos = {int(x): k for k, x in enumerate(self.ids)}
        first = np.full(self.n_units, np.inf)
        last = np.full(self.n_units, -np.inf)
        for k in range(self.ids.size):
            units = np.unique(self.unit[self.starts[k] : self.ends[k]])
            first[units] = np.minimum(first[units], k)
            last[units] = np.maximum(last[units], k)
        used = np.array([pos.get(int(x), -1) for x in trial_ids])
        lo, hi = np.percentile(used[used >= 0], [100 * (1 - SPAN_SHARE), 100 * SPAN_SHARE])
        keep = (first <= lo) & (last >= hi)
        start, end = first[keep].max() if keep.any() else 0, last[keep].min() if keep.any() else -1
        ok = (used >= start) & (used <= end)
        return np.asarray(keep), np.asarray(ok)

    def rates(self, trial_ids: np.ndarray, t0: float, t1: float) -> np.ndarray:
        """Each trial's rate per unit in Hz over the window t0 to t1 relative to the go cue."""
        out = np.zeros((len(trial_ids), self.n_units))
        pos = {int(x): k for k, x in enumerate(self.ids)}
        for row, tid in enumerate(trial_ids):
            k = pos.get(int(tid))
            if k is None:
                continue
            s, e = self.starts[k], self.ends[k]
            go = self.go[int(tid)]
            a = s + np.searchsorted(self.time[s:e], go + t0)
            b = s + np.searchsorted(self.time[s:e], go + t1)
            out[row] = np.bincount(self.unit[a:b], minlength=self.n_units) / (t1 - t0)
        return out


class Reads:
    """Standardised rates per group and window, computed once and read on every axis."""

    def __init__(
        self, sp: Spikes, groups: dict[str, np.ndarray], mu: np.ndarray, sd: np.ndarray
    ) -> None:
        self.sp, self.groups, self.mu, self.sd = sp, groups, mu, sd
        self.cache: dict[tuple[str, float, float], np.ndarray] = {}

    def z(self, group: str, t0: float, t1: float) -> np.ndarray:
        key = (group, round(t0, 6), round(t1, 6))
        if key not in self.cache:
            self.cache[key] = (self.sp.rates(self.groups[group], t0, t1) - self.mu) / self.sd
        return self.cache[key]

    def positions(self, group: str, w: np.ndarray, t0: float, t1: float) -> np.ndarray:
        return np.asarray(self.z(group, t0, t1) @ w)

    def displacement(self, group: str, w: np.ndarray, onset: float) -> np.ndarray:
        """Per trial the position in the read window less the position in the pre window, for an
        input at `onset` seconds relative to the go cue."""
        read = self.positions(group, w, onset + READ_FROM_S, onset + READ_TO_S)
        pre = self.positions(group, w, onset - PRE_S, onset)
        return np.asarray(read - pre)


# --- the axes --------------------------------------------------------------------------------


def standardiser(
    sp: Spikes, axis_ids: np.ndarray, delay: tuple[float, float]
) -> tuple[np.ndarray, np.ndarray]:
    r = sp.rates(axis_ids, *delay)
    return r.mean(axis=0), np.maximum(r.std(axis=0), SD_FLOOR_HZ)


def axis_vector(  # noqa: PLR0917
    sp: Spikes,
    right: np.ndarray,
    left: np.ndarray,
    window: tuple[float, float],
    mu: np.ndarray,
    sd: np.ndarray,
    keep: np.ndarray,
) -> np.ndarray:
    """A difference axis: each unit's mean standardised rate on lick-right less lick-left axis-half
    trials over the window, normalised to unit length over the kept units."""
    w = ((sp.rates(right, *window) - mu) / sd).mean(axis=0) - (
        (sp.rates(left, *window) - mu) / sd
    ).mean(axis=0)
    w = np.where(keep, w, 0.0)
    norm = float(np.linalg.norm(w))
    return np.asarray(w / norm if norm > 0 else w)


def mean_vector(keep: np.ndarray) -> np.ndarray:
    """The mean rate axis: every kept unit with the same weight, a readable non-plan axis."""
    w = keep.astype(float)
    return np.asarray(w / float(np.linalg.norm(w)))


def random_vector(session_id: str, keep: np.ndarray) -> np.ndarray:
    rng = np.random.default_rng(hd.seed("mouse_hold", "random", session_id))
    w = np.where(keep, rng.standard_normal(keep.size), 0.0)
    return np.asarray(w / float(np.linalg.norm(w)))


# --- one session's numbers on one axis -------------------------------------------------------


def _change(a: np.ndarray, b: np.ndarray) -> float:
    return float(a.mean() - b.mean()) if a.size and b.size else float("nan")


def permutation_null(dis: np.ndarray, plain: np.ndarray, rng: np.random.Generator) -> list[float]:
    """The distractor's change under PERMUTATIONS permutations of the distractor and plain labels
    over the pooled trials, the group sizes kept, so the null has the real change's variance."""
    pooled = np.concatenate([dis, plain])
    out = []
    for _ in range(PERMUTATIONS):
        p = rng.permutation(pooled)
        out.append(float(p[: dis.size].mean() - p[dis.size :].mean()))
    return out


def time_course(reads: Reads, w: np.ndarray, name: str, onset: float) -> dict[str, Any]:
    """The distractor's change in bins of BIN_S from its onset to the go cue: in each bin the mean
    position less the pre-window position on the distractor trials, less the same on the plain
    lick-left trials. The persisting change is the mean over the bins in PERSIST_S, read where the
    onset leaves room for it."""
    bins = np.arange(0.0, -onset - BIN_S / 2, BIN_S)
    pre_d = reads.positions(name, w, onset - PRE_S, onset)
    pre_p = reads.positions("den_left", w, onset - PRE_S, onset)
    curve = []
    for b in bins:
        pd = reads.positions(name, w, onset + b, onset + b + BIN_S)
        pp = reads.positions("den_left", w, onset + b, onset + b + BIN_S)
        curve.append(_change(pd - pre_d, pp - pre_p))
    persist = float("nan")
    if -onset >= PERSIST_S[1] - 1e-9:
        pd = reads.positions(name, w, onset + PERSIST_S[0], onset + PERSIST_S[1])
        pp = reads.positions("den_left", w, onset + PERSIST_S[0], onset + PERSIST_S[1])
        persist = _change(pd - pre_d, pp - pre_p)
    return {"bins_s": bins.tolist(), "change_by_bin": curve, "persisting_change": persist}


def plan_criterion(reads: Reads, w: np.ndarray) -> dict[str, int]:
    """Does the axis read the lick and not the instruction (D-194, D-196)? On the denominator
    half, the share of plain incorrect trials whose position in the last LATE_READ_S before the go
    cue sits on the side of the lick made, against the midpoint of the correct trials' two means,
    and the same share for the correct trials. Counts, pooled over sessions later."""
    t0, t1 = -LATE_READ_S, 0.0
    cr = reads.positions("den_right_correct", w, t0, t1)
    cl = reads.positions("den_left_correct", w, t0, t1)
    if not cr.size or not cl.size:
        return {"errors_sorted": 0, "errors": 0, "correct_sorted": 0, "correct": 0}
    mid = (cr.mean() + cl.mean()) / 2
    er = reads.positions("err_right", w, t0, t1)  # instructed right, licked left
    el = reads.positions("err_left", w, t0, t1)  # instructed left, licked right
    return {
        "errors_sorted": int((er < mid).sum() + (el > mid).sum()),
        "errors": int(er.size + el.size),
        "correct_sorted": int((cr > mid).sum() + (cl < mid).sum()),
        "correct": int(cr.size + cl.size),
    }


def numbers_on_axis(
    reads: Reads, w: np.ndarray, rng: np.random.Generator, counts: dict[str, int]
) -> dict[str, Any]:
    """One session's numbers on one axis: the instruction's change at its own lag, and per onset
    the distractor's change, the pre-window difference, the follow shares, the permutation null,
    the lick-right read, the time course and the sensitivity reads."""
    onset_i = -INSTRUCTION_BEFORE_GO_S
    d_right = reads.displacement("den_right", w, onset_i)
    d_left = reads.displacement("den_left", w, onset_i)
    out: dict[str, Any] = {
        "instruction_change": _change(d_right, d_left),
        "instruction_change_sd": float(
            np.sqrt(d_right.var() / d_right.size + d_left.var() / d_left.size)
        ),
        "instruction_change_responded": _change(
            reads.displacement("den_right_responded", w, onset_i),
            reads.displacement("den_left_responded", w, onset_i),
        ),
        "plan": plan_criterion(reads, w),
    }
    for name, before in ONSETS_BEFORE_GO_S.items():
        onset = -before
        plain = reads.displacement("den_left", w, onset)
        dis = reads.displacement(name, w, onset)
        change = _change(dis, plain)
        pos_r = reads.positions("den_right", w, onset + READ_FROM_S, onset + READ_TO_S)
        pos_l = reads.positions("den_left", w, onset + READ_FROM_S, onset + READ_TO_S)
        same_time = _change(pos_r, pos_l)
        course = time_course(reads, w, name, onset)
        row: dict[str, Any] = {
            "trials": int(dis.size),
            "distractor_change": change,
            "pre_difference": _change(
                reads.positions(name, w, onset - PRE_S, onset),
                reads.positions("den_left", w, onset - PRE_S, onset),
            ),
            "follow": change / out["instruction_change"],
            "same_time_separation": same_time,
            "follow_same_time": change / same_time if same_time != 0 else float("nan"),
            "null_changes": permutation_null(dis, plain, rng) if dis.size else [],
            "right_change": _change(
                reads.displacement(f"{name}_right", w, onset),
                reads.displacement("den_right", w, onset),
            ),
            "right_trials": int(counts[f"{name}_right"]),
            "change_responded_denominator": _change(
                dis, reads.displacement("den_left_responded", w, onset)
            ),
            "change_with_off_time_trials": _change(
                np.concatenate([dis, reads.displacement(f"{name}_off", w, onset)]), plain
            ),
            "off_time_trials": int(counts[f"{name}_off"]),
            "persisting_change": course["persisting_change"],
            "course": course,
        }
        if dis.size < MIN_TRIALS:
            row["not_measurable"] = f"under {MIN_TRIALS} distractor trials"
        out[name] = row
    return out


# --- one session -----------------------------------------------------------------------------


def _groups(session: fmt.Session) -> tuple[dict[str, np.ndarray], dict[str, int]]:
    """Every trial group of a session by id: the axis half's correct trials per side, the
    denominator half per side with every outcome, and beside it the responded, the correct and
    the incorrect trials of the denominator half, then the distractor groups."""
    t = session.trials
    halves = plain_halves(session)
    side = dict(zip(t["trial_id"].tolist(), t["lick_side_instructed"].tolist(), strict=True))
    outcome = dict(zip(t["trial_id"].tolist(), t["outcome"].tolist(), strict=True))

    def pick(half: str, s: str, outcomes: tuple[str, ...] | None) -> np.ndarray:
        return np.array(
            [
                x
                for x, h in halves.items()
                if h == half and side[x] == s and (outcomes is None or outcome[x] in outcomes)
            ],
            dtype=np.int64,
        )

    groups = {
        "axis_right": pick("axis", "right", ("correct",)),
        "axis_left": pick("axis", "left", ("correct",)),
        "den_right": pick("denominator", "right", None),
        "den_left": pick("denominator", "left", None),
        "den_right_responded": pick("denominator", "right", RESPONDED),
        "den_left_responded": pick("denominator", "left", RESPONDED),
        "den_right_correct": pick("denominator", "right", ("correct",)),
        "den_left_correct": pick("denominator", "left", ("correct",)),
        "err_right": pick("denominator", "right", ("incorrect",)),
        "err_left": pick("denominator", "left", ("incorrect",)),
    }
    dis, dropped = distractor_trials(session)
    return groups | dis, dropped


def _enough(counts: dict[str, int]) -> bool:
    plain_ok = all(counts[k] >= MIN_TRIALS for k in PLAIN_GROUPS)
    return plain_ok and any(counts[k] >= MIN_TRIALS for k in ONSETS_BEFORE_GO_S)


def one_session(session: fmt.Session) -> dict[str, Any]:
    """One session read by the recipe on the state axis, the light axis, the mean axis and the
    random axis."""
    sid = session.sidecar.session_id
    area = area_of(session)
    t = session.trials
    groups, dropped = _groups(session)
    _, dropped_delay = plain_mask(session)
    counts = {k: int(v.size) for k, v in groups.items()}
    row: dict[str, Any] = {
        "session": sid,
        "mouse": session.sidecar.subject_id,
        "area": area,
        "counts": counts,
        "dropped_by_tolerance": dropped,
        "dropped_by_delay": dropped_delay,
        "units": int(session.units.shape[0]),
        "distractor_trial_ids": {k: groups[k].tolist() for k in ONSETS_BEFORE_GO_S},
    }
    too_few = f"under {MIN_TRIALS} trials in a plain group or both onsets"
    if not _enough(counts):
        return row | {"used": False, "why": too_few}
    sp = Spikes(session)
    used_ids = np.concatenate(list(groups.values()))
    keep, ok = sp.span(used_ids)
    kept_ids = set(used_ids[ok].tolist())
    groups = {
        k: np.array([x for x in v if x in kept_ids], dtype=np.int64) for k, v in groups.items()
    }
    counts = {k: int(v.size) for k, v in groups.items()}
    row |= {
        "units_kept": int(keep.sum()),
        "trials_outside_span": int((~ok).sum()),
        "counts": counts,
    }
    if keep.sum() < MIN_UNITS:
        return row | {
            "used": False,
            "why": f"under {MIN_UNITS} units recorded across the used trials",
        }
    if not _enough(counts):
        return row | {"used": False, "why": too_few + " after the span"}
    go = np.asarray(t["t_go"], dtype=float)
    delay_start = float(np.median(np.asarray(t["t_delay_start"], dtype=float) - go))
    delay = (delay_start, 0.0)
    axis_ids = np.concatenate([groups["axis_right"], groups["axis_left"]])
    mu, sd = standardiser(sp, axis_ids, delay)
    mu, sd = np.where(keep, mu, 0.0), np.where(keep, sd, 1.0)
    pulse = (-SENSORY_AXIS_S[0], -SENSORY_AXIS_S[1])
    window = delay if area.startswith("ALM") else pulse
    right, left = groups["axis_right"], groups["axis_left"]
    vectors = {
        "state": axis_vector(sp, right, left, window, mu, sd, keep),
        "light": axis_vector(sp, right, left, pulse, mu, sd, keep),
        "mean": mean_vector(keep),
        "random": random_vector(sid, keep),
    }
    reads = Reads(sp, groups, mu, sd)
    rng = np.random.default_rng(hd.seed("mouse_hold", "null", sid))
    row |= {
        "used": True,
        "delay_start_before_go_s": -delay_start,
        "axis_window_before_go_s": [-window[0], -window[1]],
        "light_state_cosine": float(vectors["light"] @ vectors["state"]),
    }
    for axis in AXES:
        row[axis] = numbers_on_axis(reads, vectors[axis], rng, counts)
    return row


# --- over sessions ---------------------------------------------------------------------------


def _finite(values: dict[str, float]) -> dict[str, float]:
    return {k: float(v) for k, v in values.items() if np.isfinite(v)}


def _unit(clusters: dict[str, str] | None) -> tuple[str, int]:
    return ("mice", MIN_MICE) if clusters else ("sessions", MIN_SESSIONS)


def _count(keys: list[str], clusters: dict[str, str] | None) -> int:
    return len({clusters[k] for k in keys}) if clusters else len(keys)


def weights(
    keys: list[str], clusters: dict[str, str] | None, rng: np.random.Generator
) -> np.ndarray:
    """RESAMPLES rows of resampling weights over `keys`: a bootstrap over the keys, or when
    `clusters` maps each key to its mouse, a cluster bootstrap that draws mice with replacement
    and keeps every session of a drawn mouse (the test's unit, S12)."""
    n = len(keys)
    if clusters is None:
        idx = rng.integers(0, n, (RESAMPLES, n))
        return np.stack([np.bincount(r, minlength=n) for r in idx]).astype(float)
    names = sorted({clusters[k] for k in keys})
    c = np.array([names.index(clusters[k]) for k in keys])
    draws = rng.integers(0, len(names), (RESAMPLES, len(names)))
    counts = np.stack([np.bincount(r, minlength=len(names)) for r in draws]).astype(float)
    return np.asarray(counts[:, c])


def _interval(samples: np.ndarray) -> list[float]:
    return [float(np.nanpercentile(samples, 5)), float(np.nanpercentile(samples, 95))]


def boot(
    values: dict[str, float], rng: np.random.Generator, clusters: dict[str, str] | None = None
) -> dict[str, Any]:
    """The mean over sessions with a bootstrap interval, over sessions or over mice."""
    fin = _finite(values)
    keys = sorted(fin)
    v = np.array([fin[k] for k in keys], dtype=float)
    unit, floor = _unit(clusters)
    n_unit = _count(keys, clusters)
    out: dict[str, Any] = {"mean": float(v.mean()) if v.size else float("nan"), unit: n_unit}
    if n_unit < floor:
        return out | {"interval": [float("nan")] * 2, "not_measurable": f"under {floor} {unit}"}
    wts = weights(keys, clusters, rng)
    out["interval"] = _interval((wts @ v) / wts.sum(axis=1))
    return out


def ratio_samples(
    num: dict[str, float],
    den: dict[str, float],
    rng: np.random.Generator,
    clusters: dict[str, str] | None = None,
) -> tuple[float, np.ndarray, int]:
    """The ratio of means over the sessions both hold, and its bootstrap samples, sessions (or
    mice) resampled jointly so that numerator and denominator come from the same draw (T1, T15).
    Returns the point, the samples and the count of units (sessions, or mice)."""
    keys = sorted(set(_finite(num)) & set(_finite(den)))
    n = np.array([num[k] for k in keys])
    d = np.array([den[k] for k in keys])
    n_unit = _count(keys, clusters)
    if not keys or d.mean() == 0:
        return float("nan"), np.empty(0), n_unit
    wts = weights(keys, clusters, rng)
    with np.errstate(divide="ignore", invalid="ignore"):
        samples = (wts @ n) / (wts @ d)
    return float(n.mean() / d.mean()), samples, n_unit


def ratio_boot(
    num: dict[str, float],
    den: dict[str, float],
    rng: np.random.Generator,
    clusters: dict[str, str] | None = None,
) -> dict[str, Any]:
    point, samples, k = ratio_samples(num, den, rng, clusters)
    unit, floor = _unit(clusters)
    out: dict[str, Any] = {"mean": point, unit: k}
    if k < floor or not samples.size:
        return out | {"interval": [float("nan")] * 2, "not_measurable": f"under {floor} {unit}"}
    out["interval"] = _interval(samples)
    return out


def ratio_difference(
    a: tuple[dict[str, float], dict[str, float]],
    b: tuple[dict[str, float], dict[str, float]],
    rng: np.random.Generator,
    clusters: dict[str, str] | None = None,
) -> dict[str, Any]:
    """The difference of two ratios of means, a less b, each resampled over its own sessions or
    mice, ordered when the lower end of the interval lies above 0 (the ordering rule, S10)."""
    pa, sa, ka = ratio_samples(*a, rng, clusters)
    pb, sb, kb = ratio_samples(*b, rng, clusters)
    unit, floor = _unit(clusters)
    out: dict[str, Any] = {"difference": pa - pb, unit: [ka, kb]}
    if ka < floor or kb < floor or not sa.size or not sb.size:
        return out | {"interval": [float("nan")] * 2, "not_measurable": f"under {floor} {unit}"}
    out["interval"] = _interval(sa - sb)
    out["above_0"] = bool(out["interval"][0] > 0)
    return out


def paired_ratio_difference(
    a_num: dict[str, float],
    b_num: dict[str, float],
    den: dict[str, float],
    rng: np.random.Generator,
    clusters: dict[str, str] | None = None,
) -> dict[str, Any]:
    """The difference of two follow shares read on the same sessions, a less b, the sessions
    resampled once for both (the late less early control within sessions holding both onsets)."""
    keys = sorted(set(_finite(a_num)) & set(_finite(b_num)) & set(_finite(den)))
    unit, floor = _unit(clusters)
    n_unit = _count(keys, clusters)
    if n_unit < floor:
        return {"difference": float("nan"), unit: n_unit, "not_measurable": f"under {floor} {unit}"}
    an = np.array([a_num[k] for k in keys])
    bn = np.array([b_num[k] for k in keys])
    d = np.array([den[k] for k in keys])
    wts = weights(keys, clusters, rng)
    with np.errstate(divide="ignore", invalid="ignore"):
        samples = (wts @ (an - bn)) / (wts @ d)
    out: dict[str, Any] = {
        "difference": float((an.mean() - bn.mean()) / d.mean()),
        unit: n_unit,
        "interval": _interval(samples),
    }
    out["above_0"] = bool(out["interval"][0] > 0)
    return out


def by_mouse(values: dict[str, float], mouse_of: dict[str, str]) -> dict[str, float]:
    per: dict[str, list[float]] = {}
    for s, v in _finite(values).items():
        per.setdefault(mouse_of[s], []).append(v)
    return {m: float(np.mean(v)) for m, v in per.items()}


def null_floor(nulls: dict[str, list[float]], den: dict[str, float]) -> dict[str, Any]:
    """The follow share under the permutation null: for each permutation the ratio of the mean
    null change over sessions to the mean instruction change. The floor is the 95th percentile,
    the follow below which a state cannot be told from no following (S7)."""
    keys = sorted(k for k in nulls if nulls[k] and k in _finite(den))
    if not keys:
        return {"floor": float("nan"), "permutations": 0}
    m = np.array([nulls[k] for k in keys])  # sessions x permutations
    d = float(np.mean([den[k] for k in keys]))
    follows = m.mean(axis=0) / d
    return {
        "floor": float(np.percentile(follows, 95)),
        "spread": float(follows.std()),
        "permutations": int(m.shape[1]),
    }


def admission(
    follow: dict[str, Any], den: dict[str, Any], pre: dict[str, Any], floor: dict[str, Any]
) -> dict[str, Any]:
    """A state is admitted at an onset when the original input moved it (the instruction's change
    interval above 0), the distractor moved it beyond the permutation null (the follow share
    above the null's floor), and the two groups did not differ before the distractor (the
    pre-window difference's interval covers 0). Intervals over mice, the test's unit."""
    den_ok = bool(np.isfinite(den["interval"][0]) and den["interval"][0] > 0)
    pre_ok = bool(np.isfinite(pre["interval"][0]) and pre["interval"][0] <= 0 <= pre["interval"][1])
    follow_ok = bool(np.isfinite(follow["mean"]) and follow["mean"] > floor.get("floor", np.inf))
    return {
        "denominator_above_0": den_ok,
        "pre_difference_covers_0": pre_ok,
        "follow_above_null_floor": follow_ok,
        "admitted": den_ok and pre_ok and follow_ok and "not_measurable" not in follow,
    }


def plan_reading(rows: list[dict[str, Any]], axis: str, rng: np.random.Generator) -> dict[str, Any]:
    """The share of plain incorrect trials the axis sorts to the lick's side, pooled over sessions
    with a bootstrap over sessions, beside the same share on correct trials. The axis reads the
    plan when the lower end lies above one half for the errors and for the correct trials, the
    second so that an axis whose late sign is inverted cannot pass on the errors alone (D-194,
    D-196)."""
    es = {r["session"]: float(r[axis]["plan"]["errors_sorted"]) for r in rows}
    en = {r["session"]: float(r[axis]["plan"]["errors"]) for r in rows}
    cs = {r["session"]: float(r[axis]["plan"]["correct_sorted"]) for r in rows}
    cn = {r["session"]: float(r[axis]["plan"]["correct"]) for r in rows}
    errors = ratio_boot(es, en, rng)
    correct = ratio_boot(cs, cn, rng)
    return {
        "errors_on_lick_side": errors | {"trials": int(sum(en.values()))},
        "correct_on_lick_side": correct | {"trials": int(sum(cn.values()))},
        "reads_plan": bool(
            "not_measurable" not in errors
            and "not_measurable" not in correct
            and np.isfinite(errors["interval"][0])
            and errors["interval"][0] > 0.5
            and correct["interval"][0] > 0.5
        ),
    }


def leave_one_out(num: dict[str, float], den: dict[str, float]) -> dict[str, Any]:
    keys = sorted(set(_finite(num)) & set(_finite(den)))
    if len(keys) < 2:
        return {}
    vals = {}
    for k in keys:
        rest = [x for x in keys if x != k]
        vals[k] = float(np.mean([num[x] for x in rest]) / np.mean([den[x] for x in rest]))
    return {"min": min(vals.values()), "max": max(vals.values()), "sessions": len(keys)}


def _without(values: dict[str, float], key: str) -> dict[str, float]:
    return {k: v for k, v in values.items() if k != key}


def onset_numbers(  # noqa: PLR0917
    ok: list[dict[str, Any]],
    axis: str,
    name: str,
    ic: dict[str, float],
    mouse_of: dict[str, str],
    rng: np.random.Generator,
) -> dict[str, Any]:
    """One area's numbers at one onset on one axis."""

    def get(key: str) -> dict[str, Any]:
        return {r["session"]: r[axis][name][key] for r in ok}

    dc = get("distractor_change")
    follow = ratio_boot(dc, ic, rng, mouse_of)
    pre = boot(get("pre_difference"), rng, mouse_of)
    floor = null_floor(get("null_changes"), ic)
    right = boot(get("right_change"), rng, mouse_of)
    persist = ratio_boot(get("persisting_change"), dc, rng, mouse_of)
    lo, hi = follow["interval"]
    contains = np.isfinite(lo) and (lo <= 0 <= hi or lo <= 1 <= hi)
    ic_responded = {r["session"]: r[axis]["instruction_change_responded"] for r in ok}
    out: dict[str, Any] = {
        "sessions": len(ok),
        "mice": len({mouse_of[r["session"]] for r in ok}),
        "trials": int(sum(r[axis][name]["trials"] for r in ok)),
        "distractor_change": boot(dc, rng, mouse_of),
        "follow": follow,
        "follow_over_sessions": ratio_boot(dc, ic, rng),
        "hold": {"mean": 1 - follow["mean"], "interval": [1 - hi, 1 - lo]},
        "follow_interval_contains_0_or_1": bool(contains),
        "follow_by_mouse_means": ratio_boot(by_mouse(dc, mouse_of), by_mouse(ic, mouse_of), rng),
        "follow_mean_of_session_ratios": boot(get("follow"), rng),
        "follow_same_time": ratio_boot(dc, get("same_time_separation"), rng, mouse_of),
        "same_time_separation": boot(get("same_time_separation"), rng, mouse_of),
        "pre_difference": pre,
        "null": floor,
        "admission": admission(follow, boot(ic, rng, mouse_of), pre, floor),
        "right_change": right
        | {
            "trials": int(sum(r[axis][name]["right_trials"] for r in ok)),
            "collapse_toward_middle": bool(
                np.isfinite(right["interval"][1]) and right["interval"][1] < 0
            ),
        },
        "persisting_share": persist
        | {"decays": bool(np.isfinite(persist["interval"][1]) and persist["interval"][1] < 1)},
        "course_mean_by_bin": (
            np.nanmean([r[axis][name]["course"]["change_by_bin"] for r in ok], axis=0).tolist()
            if ok
            else []
        ),
        "sensitivity": {
            "responded_denominator": ratio_boot(
                get("change_responded_denominator"), ic_responded, rng, mouse_of
            ),
            "with_off_time_trials": ratio_boot(
                get("change_with_off_time_trials"), ic, rng, mouse_of
            ),
            "off_time_trials": int(sum(r[axis][name]["off_time_trials"] for r in ok)),
            "leave_one_session_out": leave_one_out(dc, ic),
            "without_known_session": (
                ratio_boot(_without(dc, KNOWN_SESSION), _without(ic, KNOWN_SESSION), rng, mouse_of)
                if KNOWN_SESSION in dc
                else None
            ),
        },
    }
    return out


def area_numbers(rows: list[dict[str, Any]], area: str, rng: np.random.Generator) -> dict[str, Any]:
    mine = [r for r in rows if r["area"] == area and r.get("used")]
    mouse_of = {r["session"]: r["mouse"] for r in mine}
    mice = sorted(set(mouse_of.values()))
    out: dict[str, Any] = {
        "sessions_used": len(mine),
        "sessions_total": sum(r["area"] == area for r in rows),
        "mice": len(mice),
        "sessions_by_mouse": {m: sorted(s for s, mm in mouse_of.items() if mm == m) for m in mice},
        "units_kept": [r["units_kept"] for r in mine],
        "dropped": [
            {"session": r["session"], "why": r["why"]}
            for r in rows
            if r["area"] == area and not r.get("used")
        ],
        "dropped_by_tolerance": {
            name: int(sum(r["dropped_by_tolerance"][name] for r in mine))
            for name in ONSETS_BEFORE_GO_S
        },
        "dropped_by_delay": int(sum(r["dropped_by_delay"] for r in mine)),
        "light_state_cosine": boot({r["session"]: r["light_state_cosine"] for r in mine}, rng),
    }
    for axis in AXES:
        ic = {r["session"]: r[axis]["instruction_change"] for r in mine}
        a: dict[str, Any] = {
            "instruction_change": boot(ic, rng, mouse_of),
            "instruction_change_over_sessions": boot(ic, rng),
            "sessions_with_instruction_change_below_0": int(sum(v < 0 for v in ic.values())),
            "plan": plan_reading(mine, axis, rng),
        }
        for name in ONSETS_BEFORE_GO_S:
            ok = [r for r in mine if "not_measurable" not in r[axis][name]]
            a[name] = onset_numbers(ok, axis, name, ic, mouse_of, rng)
        out[axis] = a
    return out


def _changes(rows: list[dict[str, Any]], name: str) -> tuple[dict[str, float], dict[str, float]]:
    ok = [r for r in rows if "not_measurable" not in r["state"][name]]
    return (
        {r["session"]: r["state"][name]["distractor_change"] for r in ok},
        {r["session"]: r["state"]["instruction_change"] for r in ok},
    )


def controls(rows: list[dict[str, Any]], rng: np.random.Generator) -> dict[str, Any]:
    """The ordering per hemisphere at each onset, vS1 less ALM, over mice (the test) and over
    sessions, and the early less late difference paired within sessions holding both onsets."""
    used = [r for r in rows if r.get("used")]
    vs1 = [r for r in used if r["area"].startswith("vS1")]
    mouse_of = {r["session"]: r["mouse"] for r in used}
    out: dict[str, Any] = {}
    for hemi in ("left", "right"):
        alm = [r for r in used if r["area"] == f"ALM {hemi}"]
        for name in ONSETS_BEFORE_GO_S:
            key = f"vS1_follow_less_ALM_{hemi}_{name}"
            out[key] = ratio_difference(_changes(vs1, name), _changes(alm, name), rng, mouse_of)
            out[key + "_over_sessions"] = ratio_difference(
                _changes(vs1, name), _changes(alm, name), rng
            )
        both = [
            r for r in alm if all("not_measurable" not in r["state"][n] for n in ONSETS_BEFORE_GO_S)
        ]
        early_dc, ic = _changes(both, "early")
        late_dc, _ = _changes(both, "late")
        key = f"ALM_{hemi}_early_follow_less_late_paired"
        out[key] = paired_ratio_difference(early_dc, late_dc, ic, rng, mouse_of)
        out[key + "_over_sessions"] = paired_ratio_difference(early_dc, late_dc, ic, rng)
    alm_all = [r for r in used if r["area"].startswith("ALM")]
    for name in ONSETS_BEFORE_GO_S:
        out[f"vS1_follow_less_ALM_pooled_{name}"] = ratio_difference(
            _changes(vs1, name), _changes(alm_all, name), rng, mouse_of
        )
    return out


def verdict(areas: dict[str, Any], ctl: dict[str, Any]) -> dict[str, Any]:
    """The declared test: at TEST_ONSET, in each hemisphere, the ALM choice signal is placed as a
    plan state (admitted, reading the plan, no collapse toward the middle on lick-right trials),
    and vS1's follow share less ALM's has its interval over mice above 0. Both hemispheres
    ordered: pass. One: split, described. Neither: fail. An ALM state not placed as a plan state:
    the hold share has no reading on it by this recipe."""
    out: dict[str, Any] = {"onset": TEST_ONSET, "hemispheres": {}}
    for hemi in ("left", "right"):
        area = areas.get(f"ALM {hemi}")
        if area is None:
            continue
        st = area["state"]
        row = {
            "admitted": st[TEST_ONSET]["admission"]["admitted"],
            "reads_plan": st["plan"]["reads_plan"],
            "collapse_toward_middle": st[TEST_ONSET]["right_change"]["collapse_toward_middle"],
            "ordered": ctl[f"vS1_follow_less_ALM_{hemi}_{TEST_ONSET}"].get("above_0", False),
        }
        row["placed_as_plan_state"] = bool(
            row["admitted"] and row["reads_plan"] and not row["collapse_toward_middle"]
        )
        out["hemispheres"][hemi] = row
    vs1 = areas.get("vS1 left", {}).get("state", {}).get(TEST_ONSET, {})
    out["vS1_admitted"] = bool(vs1.get("admission", {}).get("admitted", False))
    rows = out["hemispheres"]
    standing = {
        hemi: (
            "not placed as a plan state, no reading"
            if not h["placed_as_plan_state"]
            else ("placed and ordered above vS1" if h["ordered"] else "placed and not ordered")
        )
        for hemi, h in rows.items()
    }
    out["standing"] = standing
    ordered = [h["placed_as_plan_state"] and h["ordered"] for h in rows.values()]
    if rows and all(ordered):
        out["result"] = "pass, both hemispheres ordered above vS1 on hold"
    elif any(ordered):
        out["result"] = "split, one hemisphere ordered, described and not passed"
    else:
        out["result"] = "no pass: " + ", ".join(f"{k} ALM {v}" for k, v in standing.items())
    return out


def run(root: Path) -> dict[str, Any]:
    rows = []
    for npz in sorted(root.glob("*.npz")):
        session = lock.mask(fmt.read_session(npz))
        rows.append(one_session(session))
        print(
            rows[-1]["session"],
            rows[-1]["area"],
            "used" if rows[-1].get("used") else rows[-1].get("why"),
            flush=True,
        )
    rng = np.random.default_rng(hd.seed("mouse_hold", "areas"))
    areas = sorted({r["area"] for r in rows})
    res: dict[str, Any] = {
        "design": design(),
        "areas": {a: area_numbers(rows, a, rng) for a in areas},
    }
    res["controls"] = controls(rows, rng)
    res["verdict"] = verdict(res["areas"], res["controls"])
    res["sessions"] = rows
    return res


def summary(res: dict[str, Any]) -> dict[str, Any]:
    """The record without the per-session permutation nulls, time courses and trial ids."""
    slim = []
    for r in res["sessions"]:
        row = {k: v for k, v in r.items() if k != "distractor_trial_ids"}
        for axis in AXES:
            if axis not in row:
                continue
            row[axis] = {
                k: (
                    {kk: vv for kk, vv in v.items() if kk not in ("null_changes", "course")}
                    if k in ONSETS_BEFORE_GO_S
                    else v
                )
                for k, v in row[axis].items()
            }
        slim.append(row)
    return {k: v for k, v in res.items() if k != "sessions"} | {"sessions": slim}


def override(pairs: list[str]) -> dict[str, Any]:
    """KEY=VALUE overrides of design constants for a sensitivity run."""
    out: dict[str, Any] = {}
    for pair in pairs:
        key, value = pair.split("=", 1)
        if key not in DESIGN_KEYS:
            raise KeyError(f"{key} is not a design constant")
        current = globals()[key]
        parsed: Any
        if isinstance(current, (int, float, str)) and not isinstance(current, bool):
            parsed = type(current)(value)
        else:
            parsed = json.loads(value)
        globals()[key] = parsed
        out[key] = parsed
    return out


def main(argv: list[str]) -> int:
    if not argv or argv[0] != "numbers":
        print(__doc__)
        return 2
    dirs = [a for a in argv[1:] if "=" not in a]
    changed = override([a for a in argv[1:] if "=" in a])
    out = Path(dirs[0]) if dirs else OUT
    root = Path(dirs[1]) if len(dirs) > 1 else PROCESSED_ROOT / DATASET
    out.mkdir(parents=True, exist_ok=True)
    if not any(root.glob("*.npz")):
        print(f"no processed sessions under {root}")
        return 1
    res = run(root)
    res["overrides"] = changed
    hd.write(out / "numbers.json.gz", res)
    (out / "summary.json").write_text(json.dumps(summary(res), indent=1, default=float) + "\n")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
