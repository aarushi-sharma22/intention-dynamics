"""The hold share in the mouse (D-383, Part 1c): Finkelstein 2021's fit half, exploratory.

The recipe is `prereg/bio_mouse_hold.md`. Per session an axis is fitted on the axis half of the
plain trials, positions are read on the denominator half and on the fit-half distractor trials,
and the follow share is the Full distractor's displacement over the instruction's at the same
lag. No locked outcome is read: the lock masks them, and this script never looks at the outcome
column of a distractor trial.

    python -I scripts/bio/mouse_hold.py numbers [OUT_DIR] [PROCESSED_SESSIONS_DIR]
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
SENSORY_AXIS_S = (2.5, 2.1)  # the sensory axis: the instruction's pulse, before the go cue
ONSET_TOL_S = 0.05  # a distractor trial is used when its pulse sits within this of its named time
BIN_S = 0.1  # the settling curve's bins
MIN_TRIALS = 10  # a session enters a number with at least this many trials in each group
MIN_SESSIONS = 5  # an interval needs at least this many sessions
SD_FLOOR_HZ = 1.0  # a unit's standard deviation is floored here
SPAN_SHARE = 0.95  # a unit enters when recorded over at least this share of the used trials
MIN_UNITS = 5  # a session enters with at least this many kept units, the authors' own floor
RESAMPLES = 1000
SEED = 20261211
DESIGN_KEYS = (
    "READ_FROM_S",
    "READ_TO_S",
    "PRE_S",
    "ONSETS_BEFORE_GO_S",
    "INSTRUCTION_BEFORE_GO_S",
    "SENSORY_AXIS_S",
    "ONSET_TOL_S",
    "BIN_S",
    "MIN_TRIALS",
    "MIN_SESSIONS",
    "SD_FLOOR_HZ",
    "SPAN_SHARE",
    "MIN_UNITS",
    "RESAMPLES",
    "SEED",
)
AREA = re.compile(r"Recorded area: (ALM|vS1) (left|right)")
RESPONDED = ("correct", "incorrect")
AXES = ("state", "random")


def design() -> dict[str, Any]:
    return {k: globals()[k] for k in DESIGN_KEYS}


# --- one session's trials and spikes ---------------------------------------------------------


def area_of(session: fmt.Session) -> str:
    found = AREA.search(session.sidecar.notes)
    if found is None:
        raise ValueError(f"{session.sidecar.session_id}: no single recorded area in the notes")
    return f"{found.group(1)} {found.group(2)}"


def plain_halves(session: fmt.Session) -> dict[int, str]:
    """The plain responded trials split within instructed side by a seeded permutation, half to
    the axis half and half to the denominator half (rule 1)."""
    t = session.trials
    rng = np.random.default_rng(hd.seed("mouse_hold", "plain", session.sidecar.session_id))
    out: dict[int, str] = {}
    plain = (np.asarray(t["perturbation_label_raw"]) == "") & np.isin(t["outcome"], RESPONDED)
    for side in ("left", "right"):
        ids = np.sort(t["trial_id"][plain & (t["lick_side_instructed"] == side)])
        order = rng.permutation(ids)
        cut = order.size // 2
        out.update({int(x): "axis" for x in order[:cut]})
        out.update({int(x): "denominator" for x in order[cut:]})
    return out


def distractor_trials(session: fmt.Session) -> dict[str, np.ndarray]:
    """The fit-half lick-left Full distractor trials at each onset whose pulse sits at its named
    time, by the lock's halves in ALM and the same seeded split in vS1 (D-172, D-188)."""
    t = session.trials
    sid = session.sidecar.session_id
    halves = lock.listed(DATASET, sid)
    if not halves:
        perturbed = t[np.asarray(t["perturbed"], dtype=bool)]
        halves = lock.split(DATASET, sid, perturbed, lock.FINKELSTEIN_CONDITION)
    fit = np.array([halves.get(int(x)) == "fit" for x in t["trial_id"]])
    out = {}
    for name, before in ONSETS_BEFORE_GO_S.items():
        label = np.asarray(t["perturbation_label_raw"]) == f"l_-{before}Full"
        onset = np.asarray(t["perturbation_onset_s"], dtype=float)
        at_time = np.abs((np.asarray(t["t_go"], dtype=float) - onset) - before) <= ONSET_TOL_S
        out[name] = np.asarray(t["trial_id"])[label & fit & at_time]
    return out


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


# --- the axis, the positions, the numbers ----------------------------------------------------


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
    """The state's axis: each unit's mean standardised rate on lick-right less lick-left axis-half
    trials over the window, normalised to unit length over the kept units."""
    w = ((sp.rates(right, *window) - mu) / sd).mean(axis=0) - (
        (sp.rates(left, *window) - mu) / sd
    ).mean(axis=0)
    w = np.where(keep, w, 0.0)
    norm = float(np.linalg.norm(w))
    return np.asarray(w / norm if norm > 0 else w)


def random_vector(session_id: str, keep: np.ndarray) -> np.ndarray:
    rng = np.random.default_rng(hd.seed("mouse_hold", "random", session_id))
    w = np.where(keep, rng.standard_normal(keep.size), 0.0)
    return np.asarray(w / float(np.linalg.norm(w)))


def positions(  # noqa: PLR0917
    sp: Spikes, ids: np.ndarray, w: np.ndarray, mu: np.ndarray, sd: np.ndarray, t0: float, t1: float
) -> np.ndarray:
    return np.asarray(((sp.rates(ids, t0, t1) - mu) / sd) @ w)


def displacement(  # noqa: PLR0917
    sp: Spikes, ids: np.ndarray, w: np.ndarray, mu: np.ndarray, sd: np.ndarray, onset: float
) -> np.ndarray:
    """Per trial the position in the read window less the position in the pre window, for an
    input at `onset` seconds relative to the go cue."""
    read = positions(sp, ids, w, mu, sd, onset + READ_FROM_S, onset + READ_TO_S)
    pre = positions(sp, ids, w, mu, sd, onset - PRE_S, onset)
    return np.asarray(read - pre)


def settle_curve(  # noqa: PLR0917
    sp: Spikes, right: np.ndarray, left: np.ndarray, w: np.ndarray, mu: np.ndarray, sd: np.ndarray
) -> dict[str, Any]:
    """The instruction's displacement on the axis half, right less left, in bins of BIN_S from
    the instruction's onset to the read window's end: how the response settles inside the lag."""
    onset = -INSTRUCTION_BEFORE_GO_S
    bins = np.arange(0.0, READ_TO_S + 1e-9, BIN_S)
    pre_r = positions(sp, right, w, mu, sd, onset - PRE_S, onset)
    pre_l = positions(sp, left, w, mu, sd, onset - PRE_S, onset)
    curve = []
    for b in bins:
        pr = positions(sp, right, w, mu, sd, onset + b, onset + b + BIN_S)
        pl = positions(sp, left, w, mu, sd, onset + b, onset + b + BIN_S)
        curve.append(float((pr - pre_r).mean() - (pl - pre_l).mean()))
    return {"bins_s": bins.tolist(), "right_less_left": curve}


def numbers_on_axis(  # noqa: PLR0917
    sp: Spikes,
    w: np.ndarray,
    mu: np.ndarray,
    sd: np.ndarray,
    groups: dict[str, np.ndarray],
    rng: np.random.Generator,
) -> dict[str, Any]:
    """One session's numbers on one axis: the instruction's change at its own lag, the same-time
    separation, each distractor's change, the follow shares, and the shuffled-label sham."""
    onset_i = -INSTRUCTION_BEFORE_GO_S
    d_right = displacement(sp, groups["den_right"], w, mu, sd, onset_i)
    d_left = displacement(sp, groups["den_left"], w, mu, sd, onset_i)
    out: dict[str, Any] = {
        "instruction_change": float(d_right.mean() - d_left.mean()),
        "instruction_change_sd": float(
            np.sqrt(d_right.var() / d_right.size + d_left.var() / d_left.size)
        ),
    }
    for name, before in ONSETS_BEFORE_GO_S.items():
        onset = -before
        plain = displacement(sp, groups["den_left"], w, mu, sd, onset)
        dis = displacement(sp, groups[name], w, mu, sd, onset)
        change = float(dis.mean() - plain.mean())
        pos_r = positions(
            sp, groups["den_right"], w, mu, sd, onset + READ_FROM_S, onset + READ_TO_S
        )
        pos_l = positions(sp, groups["den_left"], w, mu, sd, onset + READ_FROM_S, onset + READ_TO_S)
        same_time = float(pos_r.mean() - pos_l.mean())
        # the shuffled labels: the distractor's label on a random half of the plain lick-left
        # trials, read against the other half
        perm = rng.permutation(plain.size)
        half = perm.size // 2
        sham = float(plain[perm[:half]].mean() - plain[perm[half:]].mean())
        out[name] = {
            "trials": int(dis.size),
            "distractor_change": change,
            "pre_difference": float(
                positions(sp, groups[name], w, mu, sd, onset - PRE_S, onset).mean()
                - positions(sp, groups["den_left"], w, mu, sd, onset - PRE_S, onset).mean()
            ),
            "follow": change / out["instruction_change"],
            "same_time_separation": same_time,
            "follow_same_time": change / same_time if same_time != 0 else float("nan"),
            "sham_change": sham,
            "sham_follow": sham / out["instruction_change"],
        }
    return out


def one_session(session: fmt.Session) -> dict[str, Any]:
    """One session read by the recipe on the state axis and the random axis."""
    sid = session.sidecar.session_id
    area = area_of(session)
    t = session.trials
    halves = plain_halves(session)
    side = dict(zip(t["trial_id"].tolist(), t["lick_side_instructed"].tolist(), strict=True))
    axis_right = np.array([x for x, h in halves.items() if h == "axis" and side[x] == "right"])
    axis_left = np.array([x for x, h in halves.items() if h == "axis" and side[x] == "left"])
    groups = {
        "den_right": np.array(
            [x for x, h in halves.items() if h == "denominator" and side[x] == "right"]
        ),
        "den_left": np.array(
            [x for x, h in halves.items() if h == "denominator" and side[x] == "left"]
        ),
    } | distractor_trials(session)
    counts = {k: int(v.size) for k, v in groups.items()} | {
        "axis_right": int(axis_right.size),
        "axis_left": int(axis_left.size),
    }
    row: dict[str, Any] = {
        "session": sid,
        "mouse": session.sidecar.subject_id,
        "area": area,
        "counts": counts,
        "units": int(session.units.shape[0]),
    }
    enough = all(
        counts[k] >= MIN_TRIALS for k in ("den_right", "den_left", "axis_right", "axis_left")
    )
    if not enough or all(counts[k] < MIN_TRIALS for k in ONSETS_BEFORE_GO_S):
        return row | {
            "used": False,
            "why": f"under {MIN_TRIALS} trials in a plain group or both onsets",
        }
    sp = Spikes(session)
    used_ids = np.concatenate([axis_right, axis_left, *groups.values()])
    keep, ok = sp.span(used_ids)
    kept_ids = set(used_ids[ok].tolist())
    axis_right = np.array([x for x in axis_right if x in kept_ids])
    axis_left = np.array([x for x in axis_left if x in kept_ids])
    groups = {k: np.array([x for x in v if x in kept_ids]) for k, v in groups.items()}
    counts = {k: int(v.size) for k, v in groups.items()} | {
        "axis_right": int(axis_right.size),
        "axis_left": int(axis_left.size),
    }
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
    enough = all(
        counts[k] >= MIN_TRIALS for k in ("den_right", "den_left", "axis_right", "axis_left")
    )
    if not enough or all(counts[k] < MIN_TRIALS for k in ONSETS_BEFORE_GO_S):
        return row | {
            "used": False,
            "why": f"under {MIN_TRIALS} trials in a plain group or both onsets after the span",
        }
    go = np.asarray(t["t_go"], dtype=float)
    delay_start = float(np.median(np.asarray(t["t_delay_start"], dtype=float) - go))
    delay = (delay_start, 0.0)
    mu, sd = standardiser(sp, np.concatenate([axis_right, axis_left]), delay)
    mu, sd = np.where(keep, mu, 0.0), np.where(keep, sd, 1.0)
    window = delay if area.startswith("ALM") else (-SENSORY_AXIS_S[0], -SENSORY_AXIS_S[1])
    w_state = axis_vector(sp, axis_right, axis_left, window, mu, sd, keep)
    w_random = random_vector(sid, keep)
    rng = np.random.default_rng(hd.seed("mouse_hold", "sham", sid))
    row |= {
        "used": True,
        "delay_start_before_go_s": -delay_start,
        "axis_window_before_go_s": [-window[0], -window[1]],
        "settle": settle_curve(sp, axis_right, axis_left, w_state, mu, sd),
        "state": numbers_on_axis(sp, w_state, mu, sd, groups, rng),
        "random": numbers_on_axis(sp, w_random, mu, sd, groups, rng),
    }
    for axis in AXES:
        for name in ONSETS_BEFORE_GO_S:
            if counts[name] < MIN_TRIALS:
                row[axis][name]["not_measurable"] = f"under {MIN_TRIALS} distractor trials"
    return row


# --- over sessions ---------------------------------------------------------------------------


def _finite(values: dict[str, float]) -> dict[str, float]:
    return {k: float(v) for k, v in values.items() if np.isfinite(v)}


def boot(
    values: dict[str, float], rng: np.random.Generator, unit: str = "sessions"
) -> dict[str, Any]:
    """The mean over sessions with a bootstrap interval over sessions."""
    v = np.array(list(_finite(values).values()), dtype=float)
    out: dict[str, Any] = {"mean": float(v.mean()) if v.size else float("nan"), unit: int(v.size)}
    if v.size < MIN_SESSIONS:
        out |= {
            "interval": [float("nan"), float("nan")],
            "not_measurable": f"under {MIN_SESSIONS} {unit}",
        }
        return out
    means = v[rng.integers(0, v.size, (RESAMPLES, v.size))].mean(axis=1)
    out["interval"] = [float(np.percentile(means, 5)), float(np.percentile(means, 95))]
    return out


def ratio_samples(
    num: dict[str, float], den: dict[str, float], rng: np.random.Generator
) -> tuple[float, np.ndarray, int]:
    """The ratio of means over the sessions both hold, and its bootstrap samples, sessions
    resampled jointly so that numerator and denominator come from the same sessions (T1, T15)."""
    keys = sorted(set(_finite(num)) & set(_finite(den)))
    n = np.array([num[k] for k in keys])
    d = np.array([den[k] for k in keys])
    if not keys or d.mean() == 0:
        return float("nan"), np.empty(0), len(keys)
    idx = rng.integers(0, len(keys), (RESAMPLES, len(keys)))
    dm = d[idx].mean(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        samples = n[idx].mean(axis=1) / dm
    return float(n.mean() / d.mean()), samples, len(keys)


def ratio_boot(
    num: dict[str, float], den: dict[str, float], rng: np.random.Generator, unit: str = "sessions"
) -> dict[str, Any]:
    point, samples, k = ratio_samples(num, den, rng)
    out: dict[str, Any] = {"mean": point, unit: k}
    if k < MIN_SESSIONS:
        return out | {
            "interval": [float("nan"), float("nan")],
            "not_measurable": f"under {MIN_SESSIONS} {unit}",
        }
    out["interval"] = [float(np.nanpercentile(samples, 5)), float(np.nanpercentile(samples, 95))]
    return out


def by_mouse(values: dict[str, float], mouse_of: dict[str, str]) -> dict[str, float]:
    per: dict[str, list[float]] = {}
    for s, v in _finite(values).items():
        per.setdefault(mouse_of[s], []).append(v)
    return {m: float(np.mean(v)) for m, v in per.items()}


def admission(
    real: dict[str, float], sham: dict[str, float], den: dict[str, Any], rng: np.random.Generator
) -> dict[str, Any]:
    """A state is admitted at an onset when the original input moved it, the instruction's change
    interval over sessions above 0, and the distractor moved it beyond the shuffled labels, the
    real less the sham change per session with its interval over sessions above 0."""
    diff = {s: real[s] - sham[s] for s in _finite(real) if s in sham and np.isfinite(sham[s])}
    out = boot(diff, rng)
    out["denominator_above_0"] = bool(np.isfinite(den["interval"][0]) and den["interval"][0] > 0)
    out["admitted"] = bool(
        out["sessions"] >= MIN_SESSIONS and out["interval"][0] > 0 and out["denominator_above_0"]
    )
    return out


def area_numbers(rows: list[dict[str, Any]], area: str, rng: np.random.Generator) -> dict[str, Any]:
    mine = [r for r in rows if r["area"] == area and r.get("used")]
    mouse_of = {r["session"]: r["mouse"] for r in mine}
    out: dict[str, Any] = {
        "sessions_used": len(mine),
        "sessions_total": sum(r["area"] == area for r in rows),
        "mice": len(set(mouse_of.values())),
        "units_kept": [r["units_kept"] for r in mine],
        "dropped": [
            {"session": r["session"], "why": r["why"]}
            for r in rows
            if r["area"] == area and not r.get("used")
        ],
    }
    for axis in AXES:
        ic = {r["session"]: r[axis]["instruction_change"] for r in mine}
        a: dict[str, Any] = {"instruction_change": boot(ic, rng)}
        for name in ONSETS_BEFORE_GO_S:
            ok = [r for r in mine if "not_measurable" not in r[axis][name]]
            dc = {r["session"]: r[axis][name]["distractor_change"] for r in ok}
            sc = {r["session"]: r[axis][name]["sham_change"] for r in ok}
            st = {r["session"]: r[axis][name]["same_time_separation"] for r in ok}
            follow = ratio_boot(dc, ic, rng)
            a[name] = {
                "sessions": len(ok),
                "trials": int(sum(r[axis][name]["trials"] for r in ok)),
                "distractor_change": boot(dc, rng),
                "follow": follow,
                "hold": {
                    "mean": 1 - follow["mean"],
                    "interval": [1 - follow["interval"][1], 1 - follow["interval"][0]],
                },
                "follow_by_mouse": ratio_boot(
                    by_mouse(dc, mouse_of), by_mouse(ic, mouse_of), rng, "mice"
                ),
                "follow_mean_of_session_ratios": boot(
                    {r["session"]: r[axis][name]["follow"] for r in ok}, rng
                ),
                "follow_same_time": ratio_boot(dc, st, rng),
                "same_time_separation": boot(st, rng),
                "sham_follow": ratio_boot(sc, ic, rng),
                "admission": admission(dc, sc, a["instruction_change"], rng),
                "pre_difference": boot(
                    {r["session"]: r[axis][name]["pre_difference"] for r in ok}, rng
                ),
            }
        out[axis] = a
    return out


def ratio_difference(
    a: tuple[dict[str, float], dict[str, float]],
    b: tuple[dict[str, float], dict[str, float]],
    rng: np.random.Generator,
) -> dict[str, Any]:
    """The difference of two ratios of means, a less b, each resampled over its own sessions."""
    pa, sa, ka = ratio_samples(*a, rng)
    pb, sb, kb = ratio_samples(*b, rng)
    out: dict[str, Any] = {"difference": pa - pb, "sessions": [ka, kb]}
    if ka < MIN_SESSIONS or kb < MIN_SESSIONS:
        return out | {
            "interval": [float("nan"), float("nan")],
            "not_measurable": f"under {MIN_SESSIONS} sessions",
        }
    d = sa - sb
    out["interval"] = [float(np.nanpercentile(d, 5)), float(np.nanpercentile(d, 95))]
    out["above_0"] = bool(out["interval"][0] > 0)
    return out


def _changes(rows: list[dict[str, Any]], name: str) -> tuple[dict[str, float], dict[str, float]]:
    ok = [r for r in rows if "not_measurable" not in r["state"][name]]
    return (
        {r["session"]: r["state"][name]["distractor_change"] for r in ok},
        {r["session"]: r["state"]["instruction_change"] for r in ok},
    )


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
    alm = [r for r in rows if r["area"].startswith("ALM") and r.get("used")]
    vs1 = [r for r in rows if r["area"].startswith("vS1") and r.get("used")]
    res["controls"] = {}
    for name in ONSETS_BEFORE_GO_S:
        res["controls"][f"sensory_above_choice_{name}"] = ratio_difference(
            _changes(vs1, name), _changes(alm, name), rng
        )
    for hemi in ("left", "right"):
        mine = [r for r in alm if r["area"].endswith(hemi)]
        res["controls"][f"ALM_{hemi}_late_follow_less_early"] = ratio_difference(
            _changes(mine, "late"), _changes(mine, "early"), rng
        )
    res["sessions"] = rows
    return res


def summary(res: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in res.items() if k != "sessions"} | {
        "sessions": [{k: v for k, v in r.items() if k not in ("settle",)} for r in res["sessions"]]
    }


def main(argv: list[str]) -> int:
    if not argv or argv[0] != "numbers":
        print(__doc__)
        return 2
    out = Path(argv[1]) if len(argv) > 1 else OUT
    root = Path(argv[2]) if len(argv) > 2 else PROCESSED_ROOT / DATASET
    out.mkdir(parents=True, exist_ok=True)
    if not any(root.glob("*.npz")):
        print(f"no processed sessions under {root}")
        return 1
    res = run(root)
    hd.write(out / "numbers.json.gz", res)
    (out / "summary.json").write_text(json.dumps(summary(res), indent=1, default=float) + "\n")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
