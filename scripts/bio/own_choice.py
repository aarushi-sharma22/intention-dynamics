"""The own-choice share on read data, the goal test version 2 (D-387, D-388).

On the trials where the instruction and the lick disagree, the state is read at the end of the
delay along an axis fitted on separate correct trials, and placed between the value matching the
instruction and the value matching the lick, as a share of the distance between them
(`prereg/bio_goal_test_v2.md`). Undisturbed trials only, outcomes open under every lock, sessions
read through ``fmt.read_session``, which locks every listed trial: the fit half's undisturbed
trials in 000363, the plain trials in Finkelstein, which neither half lists, every undisturbed
trial in Inagaki and Chen. Li 2016 is out (D-388 items 2 and 9). Every number is exploratory.

Fly part: in Mussells Pires 2024's read recordings the input is the bar the compass tracks and
the goal angle is defined from behaviour alone, the mean heading of an undisturbed closed-loop
stretch. At frames where the bar sits more than 45° from that goal, each state's phase is placed
between the bar-matching and the goal-matching phase, with the state's bar offset fitted on the
agreeing frames of separate stretches. The bar-jump moments are kept apart (D-388, 8).

    uv run python scripts/bio/own_choice.py mouse OUT PROCESSED_ROOT DATASET [DATASET ...]
    uv run python scripts/bio/own_choice.py fly [OUT] [FLY_ROOT]
    uv run python scripts/bio/own_choice.py fly-built [OUT] [FLY_ROOT]
    uv run python scripts/bio/own_choice.py slim FULL_RECORD SLIM_RECORD
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_hold_drive as hd
import mouse_hold as mh
import named_datasets as nd
import scout_mussellspires2024_step4 as s4

from intention.bio.data import format as fmt
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT

OUT = REPO_ROOT / "reports" / "bio" / "own_choice"
#: The mouse datasets D-388 item 9 named for the own-choice share. A run names its own and fails
#: on any other (D-389 item 1). Li 2016 is not named.
NAMED = ("inagaki2019", "chen2021", "map2024", "finkelstein2021")
RULING = "D-388 item 9"
READ_S = (-0.4, 0.0)  # the end of the wait, relative to the go cue
EARLY_READ_S = (-0.8, -0.4)  # the movement check window
BIN_S = 0.2
DELAY_TOL_S = 0.05
MIN_DELAY_S = 0.8  # where the delay varies, trials at least this long enter
FIXED_SHARE = 0.8  # a session's delay is fixed when this share of trials sit at its median
SPAN_SHARE = 0.95
MIN_UNITS = 5
SD_FLOOR_HZ = 1.0
MIN_SIDE_TRIALS = 10  # read-half correct trials per side for the separation test
D_MIN = 0.5  # the separation test's standardised distance
MIN_ERRORS = 5  # a session needs this many incorrect trials to give a share (review S5, I15)
MIN_SESSIONS = 5
MIN_MICE = 5  # three mice give ten distinct resamples (review S10)
MIN_PERFORMANCE = 0.6  # a session's correct share on its kept trials (review B19)
LATE_RISING = 0.2  # late less early share above this marks the state "late rising" (S16)
SENSITIVITY_OWN = (0.6, 0.4)  # the calls again at these thresholds (reviews on seed 8)
RESAMPLES = 1000
NULL_DRAWS = 400
HIGH, LOW = 0.5, 0.5  # the own-choice share's fixed thresholds
#: The state of both hemispheres together, where a session records both (D-389 item 9b).
BOTH = "both ALM"
#: The axes a state is read on. "rate removed" is the state axis with the mean rate of its units
#: projected out, which is the axis fitted on rates with each trial's average removed (D-389 9a),
#: and "mean" is that average alone.
AXES = ("state", "rate removed", "random", "mean")
#: The field's own split (D-389 9f), by the rule in Inagaki 2019's methods (bioRxiv 203448 v3,
#: pages 33 and 34): a cell is selective when a rank-sum test on its delay-epoch spike counts
#: tells the two correct trial types apart at p < 0.05. Its selectivity on correct and on
#: incorrect trials is the rate difference between the two instructed trial types over the last
#: 1 s of the delay. With r the root of the two squared and theta the arctangent of correct over
#: incorrect, a preparatory cell has r > 2 and theta between -67.5 and -22.5 degrees, so its
#: selectivity on errors follows the lick. The mirror wedge, +22.5 to +67.5, follows the
#: instruction and is counted beside.
PREP_P = 0.05
PREP_LAST_S = 1.0
PREP_R = 2.0
PREP_WEDGE_DEG = (22.5, 67.5)
RANDOM_REFUSAL = 0.9
SEED = 20261211
OUTCOMES = ("correct", "incorrect")
SIDES = ("left", "right")
#: Chen's four tasks, each apart (D-388 item 3). The reversed tactile task is the standard
#: mapping by construction (D-162, review B7) and is kept apart and so marked.
TASK_GROUPS = {
    "Standard task": "standard",
    "Fully reversed task": "fully reversed",
    "Reversed contingency task": "reversed contingency",
    "Reversed tactile stimulus task": "reversed tactile (standard mapping)",
}
UNSEEN = REPO_ROOT / "reports" / "bio" / "prediction_split" / "unseen_trials.json"
# the fly
FLY_ROOT = (
    REPO_ROOT.parent / "rp-3-expts" / "data" / "raw" / "mussellspires2024_scout" / "zenodo_10145317"
    / "extracted" / "shared_data"
)  # fmt: skip
TRIM_S = 12.0  # dropped after each jump or light before a stretch begins
MIN_WALK_S = 60.0  # a stretch needs this much walking
MAX_SPREAD_DEG = 60.0  # and a heading spread under this, so that a goal exists
AGREE_DEG = 15.0
DISAGREE_DEG = 45.0
MIN_OFFSET_FRAMES = 20
MIN_FLIES = 5
NULL_OFF_DEG = 90.0  # the fly's shuffled label: agreeing frames read against a goal this far off
LOCAL_GOAL_S = 10.0  # an excursion's goal: the bar over the walking frames this long before it
MIN_LOCAL_GOAL_S = 2.0  # of which at least this much
RETURN_S = 20.0  # the bar must come back within AGREE_DEG of that goal this soon, or the
#: excursion is a goal change and is not read (review B9)
HELD_S = 1.0  # the held read skips this much of each excursion, past a lagged follower (I16)


def design() -> dict[str, Any]:
    keys = (
        "READ_S", "EARLY_READ_S", "BIN_S", "DELAY_TOL_S", "MIN_DELAY_S", "FIXED_SHARE",
        "SPAN_SHARE", "MIN_UNITS", "SD_FLOOR_HZ", "MIN_SIDE_TRIALS", "D_MIN", "MIN_SESSIONS",
        "MIN_MICE", "RESAMPLES", "NULL_DRAWS", "HIGH", "LOW", "RANDOM_REFUSAL", "SEED",
        "TRIM_S", "MIN_WALK_S", "MAX_SPREAD_DEG", "AGREE_DEG", "DISAGREE_DEG", "MIN_OFFSET_FRAMES",
        "MIN_FLIES", "NULL_OFF_DEG", "MIN_ERRORS", "MIN_PERFORMANCE", "LATE_RISING",
        "SENSITIVITY_OWN", "LOCAL_GOAL_S", "MIN_LOCAL_GOAL_S", "RETURN_S", "HELD_S",
    )  # fmt: skip
    return {k: globals()[k] for k in keys}


# --- trials and states -------------------------------------------------------------------------


def candidate_mask(session: fmt.Session) -> tuple[np.ndarray, dict[str, Any]]:
    """The one trial rule for agreeing and disagreeing trials alike: undisturbed, outcome correct
    or incorrect with a lick side, and the delay within the session's rule. Returns the mask and
    what each step dropped."""
    t = session.trials
    n = len(t)
    undisturbed = ~np.asarray(t["perturbed"], dtype=bool)
    if session.sidecar.dataset == "finkelstein2021":
        undisturbed &= np.asarray(t["perturbation_label_raw"]) == ""
    # the authors' flag that the mouse was performing (Chen's GoodTrials, review B4)
    undisturbed &= np.asarray(t["performing"]) != "no"
    outcome = np.asarray(t["outcome"])
    actual = np.asarray(t["lick_side_actual"])
    scored = np.isin(outcome, OUTCOMES) & np.isin(actual, SIDES)
    delay = np.asarray(t["t_go"], dtype=float) - np.asarray(t["t_delay_start"], dtype=float)
    finite = np.isfinite(delay) & np.isfinite(np.asarray(t["t_go"], dtype=float))
    base = undisturbed & scored & finite
    med = float(np.median(delay[base])) if base.any() else float("nan")
    at_median = np.abs(delay - med) <= DELAY_TOL_S
    fixed = bool(base.any() and at_median[base].mean() >= FIXED_SHARE)
    delay_ok = at_median if fixed else delay >= MIN_DELAY_S
    keep = base & delay_ok
    dropped = {
        "trials": int(n),
        "silenced_distractor_or_not_performing": int((~undisturbed).sum()),
        "no_scored_outcome": int((undisturbed & ~scored).sum()),
        "no_times": int((undisturbed & scored & ~finite).sum()),
        "delay_rule": int((base & ~delay_ok).sum()),
        "kept": int(keep.sum()),
        "delay_fixed": fixed,
        "delay_median_s": med,
    }
    return keep, dropped


_PROTOCOLS: dict[str, str] = {}


def map_protocol(session_id: str) -> str:
    """000363's light protocol per session from the reserve's bookkeeping (review I10)."""
    if not _PROTOCOLS:
        for r in json.loads(UNSEEN.read_text(encoding="utf-8"))["map2024"]:
            _PROTOCOLS[r["session"]] = r["protocol"]
    return {"early light": "early-light sessions", "late light": "late-light sessions"}.get(
        _PROTOCOLS.get(session_id, ""), "sessions with no light"
    )


def task_group(session: fmt.Session, dropped: dict[str, Any]) -> str:
    """Chen's four tasks, Inagaki's fixed and random delays (review B5), 000363's two light
    protocols (review I10), and the one task elsewhere."""
    ds = session.sidecar.dataset
    if ds == "inagaki2019":
        return "fixed delay" if dropped.get("delay_fixed") else "random delay"
    if ds == "map2024":
        return map_protocol(session.sidecar.session_id)
    if ds != "chen2021":
        return "task"
    notes = session.sidecar.notes
    for name, group in TASK_GROUPS.items():
        if name in notes:
            return group
    return "unnamed task"


def state_units(session: fmt.Session) -> dict[str, np.ndarray]:
    """The states a session offers: its units grouped by hemisphere, or the session's one area
    (Finkelstein), or Inagaki's ALM, whose units table says unknown. The published paper puts
    those recordings in left ALM (D-389), and the state keeps the name the table gives."""
    hem = np.asarray(session.units["hemisphere"])
    if session.sidecar.dataset == "finkelstein2021":
        return {mh.area_of(session): np.ones(hem.size, dtype=bool)}
    if session.sidecar.dataset == "inagaki2019":
        return {"ALM": np.ones(hem.size, dtype=bool)}
    out = {f"{h} ALM": hem == h for h in SIDES if (hem == h).sum() > 0}
    if len(out) == 2:
        # both hemispheres as one state, beside the drive share of removing both (D-389 9b)
        out[BOTH] = np.isin(hem, SIDES)
    return out


def halves(session: fmt.Session, ids: np.ndarray, side: np.ndarray) -> np.ndarray:
    """The seeded split of the correct trials into the axis half (True) and the read half, per
    instructed side, with the odd trial to the read half."""
    axis = np.zeros(ids.size, dtype=bool)
    for s in SIDES:
        rows = np.flatnonzero(side == s)
        rng = np.random.default_rng(hd.seed("own_choice", session.sidecar.session_id, s))
        order = rng.permutation(rows)
        axis[order[: rows.size // 2]] = True
    return axis


# --- one session, one state --------------------------------------------------------------------


class Axis:
    """A fitted axis with its standardiser, projecting any trials' rates in any window."""

    def __init__(self, sp: mh.Spikes, w: np.ndarray, mu: np.ndarray, sd: np.ndarray) -> None:
        self.sp, self.w, self.mu, self.sd = sp, w, mu, sd

    def project(self, ids: np.ndarray, win: tuple[float, float]) -> np.ndarray:
        return np.asarray(((self.sp.rates(ids, *win) - self.mu) / self.sd) @ self.w)


def separation(left: np.ndarray, right: np.ndarray) -> dict[str, Any]:
    """The read half's two means and their standardised distance."""
    pooled = np.sqrt((left.var(ddof=1) * (left.size - 1) + right.var(ddof=1) * (right.size - 1))
                     / max(left.size + right.size - 2, 1))  # fmt: skip
    d = float((right.mean() - left.mean()) / pooled) if pooled > 0 else float("nan")
    return {
        "v_left": float(left.mean()),
        "v_right": float(right.mean()),
        "n_left": int(left.size),
        "n_right": int(right.size),
        "d": d,
        "present": bool(
            left.size >= MIN_SIDE_TRIALS and right.size >= MIN_SIDE_TRIALS and d >= D_MIN
        ),
    }


def shares_of(
    x: np.ndarray, instructed: np.ndarray, actual: np.ndarray, v: dict[str, float]
) -> np.ndarray:
    """Per disagreeing trial, (x less v_input) over (v_behaviour less v_input)."""
    v_in = np.where(instructed == "left", v["v_left"], v["v_right"])
    v_beh = np.where(actual == "left", v["v_left"], v["v_right"])
    return np.asarray((x - v_in) / (v_beh - v_in))


def shuffled_null(
    read_x: dict[str, np.ndarray], n_err: int, v: dict[str, float], rng: np.random.Generator
) -> list[float]:
    """The shuffled disagreeing-trial labels: n_err read-half correct trials drawn at random, read
    as if the lick had gone to the other side. Each draw's mean share, NULL_DRAWS times. It reads
    the trials that set the input value, so its mean is 0 by construction and it is a noise floor,
    not a test (statistics review S6)."""
    xs = np.concatenate([read_x["left"], read_x["right"]])
    if n_err < 1 or n_err > xs.size:
        return []
    sides = np.array(["left"] * read_x["left"].size + ["right"] * read_x["right"].size)
    other = np.where(sides == "left", "right", "left")
    picks = np.argsort(rng.random((NULL_DRAWS, xs.size)), axis=1)[:, :n_err]
    s = shares_of(xs[picks], sides[picks], other[picks], v)
    return [float(x) for x in s.mean(axis=1)]


def preparatory(
    sp: mh.Spikes, ids: np.ndarray, correct: np.ndarray, instructed: np.ndarray,
    units: np.ndarray, *, delay_s: float,
) -> dict[str, Any]:  # fmt: skip
    """One state's count of delay-selective cells and of those whose selectivity on incorrect
    trials follows the lick (the field's preparatory cells) or the instruction (D-389 9f)."""
    from scipy import stats  # noqa: PLC0415

    err = ~correct
    sides_ok = all(((err & (instructed == k)).sum() > 0) for k in SIDES)
    delay_rates = sp.rates(ids[correct], -delay_s, 0.0)[:, units]
    side_c = instructed[correct]
    last = (-min(PREP_LAST_S, delay_s), 0.0)
    rate = sp.rates(ids, *last)[:, units]
    s_cor = rate[correct & (instructed == "right")].mean(axis=0) - rate[
        correct & (instructed == "left")].mean(axis=0)  # fmt: skip
    out: dict[str, Any] = {"units": int(units.sum()), "errors_on_both_sides": sides_ok}
    selective = np.zeros(int(units.sum()), dtype=bool)
    for u in range(selective.size):
        a, b = delay_rates[side_c == "right", u], delay_rates[side_c == "left", u]
        if a.size and b.size and (a.std() > 0 or b.std() > 0 or a.mean() != b.mean()):
            selective[u] = bool(stats.mannwhitneyu(a, b).pvalue < PREP_P)
    out["selective"] = int(selective.sum())
    if not sides_ok:
        return out
    s_err = rate[err & (instructed == "right")].mean(axis=0) - rate[
        err & (instructed == "left")].mean(axis=0)  # fmt: skip
    r = np.hypot(s_cor, s_err)
    with np.errstate(divide="ignore", invalid="ignore"):
        theta = np.degrees(np.arctan(s_cor / s_err))
    lo, hi = PREP_WEDGE_DEG
    big = selective & (r > PREP_R)
    out["r_above"] = int(big.sum())
    out["follows_lick"] = int((big & (theta < -lo) & (theta > -hi)).sum())
    out["follows_instruction"] = int((big & (theta > lo) & (theta < hi)).sum())
    return out


def one_state(  # noqa: PLR0915
    session: fmt.Session, sp: mh.Spikes, units: np.ndarray, keep_trials: np.ndarray, name: str
) -> dict[str, Any] | None:
    """One session's reading of one state on the state axis and on the random axis."""
    t = session.trials
    ids = np.asarray(t["trial_id"])[keep_trials]
    outcome = np.asarray(t["outcome"])[keep_trials]
    instructed = np.asarray(t["lick_side_instructed"])[keep_trials]
    actual = np.asarray(t["lick_side_actual"])[keep_trials]
    keep_units, ok = sp.span(ids)
    keep_units &= units
    if keep_units.sum() < MIN_UNITS:
        return {"name": name, "refused": f"{int(keep_units.sum())} units kept"}
    perturbed = np.asarray(t["perturbed"], dtype=bool)
    after_light = np.concatenate([[False], perturbed[:-1]])[keep_trials][ok]
    ids, outcome, instructed, actual = ids[ok], outcome[ok], instructed[ok], actual[ok]
    correct = outcome == "correct"
    axis_half = np.zeros(ids.size, dtype=bool)
    axis_half[correct] = halves(session, ids[correct], instructed[correct])
    read_half = correct & ~axis_half
    delay_s = float(np.median(np.asarray(t["delay_length_s"], dtype=float)[keep_trials]))
    mu, sd = mh.standardiser(sp, ids[axis_half], READ_S)
    sd = np.where(keep_units, sd, np.inf)  # units not kept weigh nothing
    sd = np.maximum(sd, SD_FLOOR_HZ)
    z_axis = (sp.rates(ids[axis_half], *READ_S) - mu) / sd
    side_axis = instructed[axis_half]
    w_state = z_axis[side_axis == "right"].mean(axis=0) - z_axis[side_axis == "left"].mean(axis=0)
    w_state = np.where(keep_units, w_state, 0.0)
    norm = float(np.linalg.norm(w_state))
    if norm == 0:
        return {"name": name, "refused": "a zero axis"}
    w_state /= norm
    rng_r = np.random.default_rng(hd.seed("own_choice", session.sidecar.session_id, name, "random"))
    w_random = np.where(keep_units, rng_r.standard_normal(keep_units.size), 0.0)
    # orthogonal to the state axis, so that the control carries no fitted choice (review S7)
    w_random -= float(w_random @ w_state) * w_state
    w_random /= float(np.linalg.norm(w_random))
    # the mean rate of the same units, signed the way the axis half gives (review B22)
    w_mean = keep_units.astype(float)
    sign = np.sign((z_axis[side_axis == "right"].mean(axis=0) - z_axis[side_axis == "left"]
                    .mean(axis=0)) @ w_mean) or 1.0  # fmt: skip
    w_mean *= sign / float(np.linalg.norm(w_mean))
    # the state axis less its part along the mean rate (D-389 9a). On standardised rates, the
    # projection of a trial on it equals the projection of that trial with its average over the
    # kept units removed on the axis fitted the same way.
    along = float(w_state @ w_mean)
    w_flat = w_state - along * w_mean
    flat_norm = float(np.linalg.norm(w_flat))
    out: dict[str, Any] = {
        "name": name,
        "units": int(keep_units.sum()),
        "rate_part": along**2,
        "preparatory": preparatory(
            sp, ids, correct, instructed, keep_units, delay_s=delay_s
        ),
        "trials": {
            "axis_half": int(axis_half.sum()),
            "read_half": int(read_half.sum()),
            "incorrect": int((~correct).sum()),
            "incorrect_by_instruction": {
                s: int(((~correct) & (instructed == s)).sum()) for s in SIDES
            },
        },
        "delay_s": delay_s,
    }  # fmt: skip
    err = ~correct
    axes = [("state", w_state), ("random", w_random), ("mean", w_mean)]
    if flat_norm > 1e-9:
        axes.insert(1, ("rate removed", w_flat / flat_norm))
    for axis, w in axes:
        ax = Axis(sp, w, mu, sd)
        rows: dict[str, Any] = {}
        for wname, win in (("late", READ_S), ("early", EARLY_READ_S)):
            x_read = {s: ax.project(ids[read_half & (instructed == s)], win) for s in SIDES}
            v = separation(x_read["left"], x_read["right"])
            r: dict[str, Any] = {"separation": v}
            if err.sum() >= MIN_ERRORS and v["n_left"] > 0 and v["n_right"] > 0:
                x_err = ax.project(ids[err], win)
                s_err = shares_of(x_err, instructed[err], actual[err], v)
                side_e = instructed[err]
                light_e = after_light[err]
                r["shares"] = {
                    "mean": float(s_err.mean()),
                    "n": int(s_err.size),
                    "by_instruction": {
                        s: float(s_err[side_e == s].mean()) for s in SIDES if (side_e == s).any()
                    },
                    "by_instruction_n": {s: int((side_e == s).sum()) for s in SIDES},
                    "after_light": {"sum": float(s_err[light_e].sum()), "n": int(light_e.sum())},
                    "not_after_light": {
                        "sum": float(s_err[~light_e].sum()),
                        "n": int((~light_e).sum()),
                    },
                }
                if wname == "late":
                    rng = np.random.default_rng(
                        hd.seed("own_choice", session.sidecar.session_id, name, axis, "null")
                    )
                    r["null"] = shuffled_null(x_read, int(err.sum()), v, rng)
            rows[wname] = r
        if axis != "state":
            out[axis] = rows
            continue
        # the time course: bins from the delay's start to the go cue
        course = []
        n_bins = round(delay_s / BIN_S)
        for b in range(n_bins):
            win = (-delay_s + b * BIN_S, -delay_s + (b + 1) * BIN_S)
            x_read = {s: ax.project(ids[read_half & (instructed == s)], win) for s in SIDES}
            v = separation(x_read["left"], x_read["right"])
            cell: dict[str, Any] = {"to_go_s": win[1], "d": v["d"]}
            if err.sum() >= MIN_ERRORS and v["n_left"] > 0 and v["n_right"] > 0:
                x_err = ax.project(ids[err], win)
                cell["share"] = float(shares_of(x_err, instructed[err], actual[err], v).mean())
            course.append(cell)
        rows["course"] = course
        out[axis] = rows
    return out


def one_session(session: fmt.Session) -> dict[str, Any]:
    keep, dropped = candidate_mask(session)
    rec: dict[str, Any] = {
        "session": session.sidecar.session_id,
        "mouse": session.sidecar.subject_id,
        "dataset": session.sidecar.dataset,
        "task": task_group(session, dropped),
        "dropped": dropped,
        "states": [],
    }
    if keep.sum() == 0:
        return rec
    correct = np.asarray(session.trials["outcome"])[keep] == "correct"
    rec["performance"] = float(correct.mean())
    if rec["performance"] < MIN_PERFORMANCE:
        rec["refused"] = f"performance {rec['performance']:.2f} below {MIN_PERFORMANCE}"
        return rec
    sp = mh.Spikes(session)
    for name, units in state_units(session).items():
        r = one_state(session, sp, units, keep, name)
        if r is not None:
            rec["states"].append(r)
    return rec


# --- pooling ------------------------------------------------------------------------------------


def _interval(values: list[float]) -> list[float] | None:
    if len(values) < RESAMPLES * 0.9:
        return None
    return [float(x) for x in np.percentile(values, [2.5, 97.5])]


def _t_interval(point: float, values: list[float], clusters: int) -> list[float] | None:
    """The interval over mice: the point plus or minus Student's t on clusters less one degrees
    of freedom times the resampled spread, scaled up by the root of clusters over clusters less
    one. The percentile interval under-covered in the phase 3 twins (0.86 to 0.95)."""
    from scipy import stats  # noqa: PLC0415

    if len(values) < RESAMPLES * 0.9 or clusters < 2:
        return None
    half = (
        float(stats.t.ppf(0.975, clusters - 1))
        * float(np.std(values, ddof=1))
        * float(np.sqrt(clusters / (clusters - 1)))
    )
    return [point - half, point + half]


def _side_sums(rows: list[dict[str, Any]], axis: str, window: str) -> np.ndarray:
    """Per row, for each instructed side, the sum of the shares and their count, columns left
    sum, left n, right sum, right n. Rows with no share give zeros."""
    out = np.zeros((len(rows), 4))
    for i, r in enumerate(rows):
        s = r[axis][window].get("shares")
        if not s:
            continue
        for k, side in enumerate(SIDES):
            n = s.get("by_instruction_n", {}).get(side, 0)
            if n:
                out[i, 2 * k] = s["by_instruction"][side] * n
                out[i, 2 * k + 1] = n
    return out


def _side_mean(sums: np.ndarray) -> np.ndarray:
    """The mean over the two instructed sides of each side's pooled share, on summed rows."""
    sums = np.atleast_2d(sums)
    left = np.divide(sums[:, 0], sums[:, 1], out=np.full(len(sums), np.nan), where=sums[:, 1] > 0)
    right = np.divide(sums[:, 2], sums[:, 3], out=np.full(len(sums), np.nan), where=sums[:, 3] > 0)
    return np.asarray((left + right) / 2)


def pooled_share(rows: list[dict[str, Any]], axis: str, window: str) -> float | None:
    """The primary number: the mean over the two instructed sides of each side's share, pooled
    over sessions by incorrect trials (review B2, as D-388 7c did for the drive share)."""
    v = float(_side_mean(_side_sums(rows, axis, window).sum(axis=0))[0])
    return v if np.isfinite(v) else None


def error_weighted(rows: list[dict[str, Any]], axis: str, window: str) -> float | None:
    """The draft's number, every incorrect trial weighed alike, reported beside."""
    num = den = 0.0
    for r in rows:
        s = r[axis][window].get("shares")
        if s:
            num += s["mean"] * s["n"]
            den += s["n"]
    return num / den if den else None


def resampled(
    rows: list[dict[str, Any]], axis: str, window: str, by: str, rng: np.random.Generator
) -> list[float]:
    """RESAMPLES primary shares, drawing sessions or whole mice with replacement."""
    sums = _side_sums(rows, axis, window)
    if by == "mice":
        mice = sorted({r["mouse"] for r in rows})
        of = np.array([mice.index(r["mouse"]) for r in rows])
        grouped = np.zeros((len(mice), 4))
        np.add.at(grouped, of, sums)
        sums = grouped
    picks = rng.integers(0, sums.shape[0], (RESAMPLES, sums.shape[0]))
    v = _side_mean(sums[picks].sum(axis=1))
    return [float(x) for x in v[np.isfinite(v)]]


def pool(rows: list[dict[str, Any]], axis: str, window: str, name: str) -> dict[str, Any]:
    """One state's number from its present sessions: the mean of the two sides' shares, the
    interval over mice (primary, Student's t) and over sessions (percentile) beside, each side,
    the error-weighted share, and the shuffled-label floor."""
    point = pooled_share(rows, axis, window)
    sums = _side_sums(rows, axis, window).sum(axis=0)
    mice = len({r["mouse"] for r in rows})
    out: dict[str, Any] = {
        "share": point,
        "sessions": len(rows),
        "mice": mice,
        "incorrect_trials": int(sums[1] + sums[3]),
        "by_side": {
            side: (float(sums[2 * k] / sums[2 * k + 1]) if sums[2 * k + 1] else None)
            for k, side in enumerate(SIDES)
        },
        "by_side_n": {side: int(sums[2 * k + 1]) for k, side in enumerate(SIDES)},
        "error_weighted": error_weighted(rows, axis, window),
    }
    for by in ("mice", "sessions"):
        rng = np.random.default_rng(hd.seed("own_choice", name, axis, window, by))
        draws = resampled(rows, axis, window, by, rng)
        if by == "mice":
            out["over_mice"] = None if point is None else _t_interval(point, draws, mice)
            out["over_mice_percentile"] = _interval(draws)
        else:
            out["over_sessions"] = _interval(draws)
    if window == "late":
        nulls = [r[axis][window].get("null", []) for r in rows]
        weights = np.array(
            [r[axis][window]["shares"]["n"] if r[axis][window].get("shares") else 0 for r in rows],
            dtype=float,
        )
        k = min((len(n) for n in nulls if n), default=0)
        if k and weights.sum() > 0:
            arr = np.array([n[:k] for n in nulls if n])
            w = weights[[bool(n) for n in nulls]]
            pooled_null = (arr * w[:, None]).sum(axis=0) / w.sum()
            out["null"] = {
                "mean": float(pooled_null.mean()),
                "interval": [float(x) for x in np.percentile(pooled_null, [2.5, 97.5])],
                "draws": int(k),
            }
            iv = out["null"]["interval"]
            out["null"]["fails"] = bool(iv[1] > 0.1)
        light = {"after_light": [0.0, 0], "not_after_light": [0.0, 0]}
        for r in rows:
            sh = r[axis][window].get("shares") or {}
            for key, acc in light.items():
                if key in sh:
                    acc[0] += sh[key]["sum"]
                    acc[1] += sh[key]["n"]
        out["after_light"] = {
            key: {"share": (v[0] / v[1]) if v[1] else None, "n": int(v[1])}
            for key, v in light.items()
        }
    return out


def call(share: dict[str, Any], high: float = HIGH, low: float = LOW) -> str:
    """The fixed call on the primary interval over mice."""
    iv = share.get("over_mice")
    if share.get("share") is None or iv is None:
        return "no number"
    if iv[0] > high:
        return "high"
    if iv[1] < low:
        return "low"
    return "undecided"


def _d_median(rows: list[dict[str, Any]], axis: str = "state") -> float | None:
    return float(np.median([r[axis]["late"]["separation"]["d"] for r in rows])) if rows else None


def _present(rows: list[dict[str, Any]], axis: str) -> list[dict[str, Any]]:
    return [
        r
        for r in rows
        if axis in r and r[axis]["late"]["separation"]["present"] and r[axis]["late"].get("shares")
    ]


def prep_pool(rows: list[dict[str, Any]], name: str) -> dict[str, Any]:
    """The field's split pooled over sessions (D-389 9f): of the delay-selective cells in
    sessions with incorrect trials on both instructed sides, the share whose selectivity on
    errors follows the lick, and the share that follows the instruction, with the interval over
    mice by the own-choice rule."""
    used = [r for r in rows if r.get("preparatory", {}).get("errors_on_both_sides")]
    keys = ("selective", "r_above", "follows_lick", "follows_instruction")
    tot = {k: sum(r["preparatory"][k] for r in used) for k in keys}
    out: dict[str, Any] = {
        "sessions": len(used),
        "sessions_without_errors_on_both_sides": len(rows) - len(used),
        "mice": len({r["mouse"] for r in used}),
        "units": sum(r["preparatory"]["units"] for r in used),
    } | tot
    if not tot["selective"]:
        return out
    mice = sorted({r["mouse"] for r in used})
    by = np.zeros((len(mice), 3))
    for r in used:
        k = mice.index(r["mouse"])
        pr = r["preparatory"]
        by[k] += (pr["selective"], pr["follows_lick"], pr["follows_instruction"])
    rng = np.random.default_rng(hd.seed("own_choice", name, "preparatory"))
    picks = rng.integers(0, len(mice), (RESAMPLES, len(mice)))
    summed = by[picks].sum(axis=1)
    ok = summed[:, 0] > 0
    for j, key in ((1, "follows_lick"), (2, "follows_instruction")):
        point = tot[key] / tot["selective"]
        draws = list(summed[ok, j] / summed[ok, 0])
        out[f"{key}_share"] = point
        out[f"{key}_over_mice"] = _t_interval(point, draws, len(mice))
    return out


def rate_removed(read: list[dict[str, Any]], name: str) -> dict[str, Any]:
    """The state's number on the axis with the mean rate removed (D-389 9a), by the state's own
    presence rule applied on that axis: its d median over every read session, then the sessions
    and mice that pass."""
    rows = [r for r in read if "rate removed" in r]
    present = _present(rows, "rate removed")
    d_all = _d_median(rows, "rate removed")
    parts = [r["rate_part"] for r in read if "rate_part" in r]
    out: dict[str, Any] = {
        "sessions_read": len(rows),
        "sessions_present": len(present),
        "mice_present": len({r["mouse"] for r in present}),
        "d_median_all": d_all,
        "rate_part_median": float(np.median(parts)) if parts else None,
    }
    enough = len(present) >= MIN_SESSIONS and out["mice_present"] >= MIN_MICE
    if enough and d_all is not None and d_all >= D_MIN:
        out["late"] = pool(present, "rate removed", "late", name + "/rate removed")
        out["early"] = pool(present, "rate removed", "early", name + "/rate removed")
        out["call"] = call(out["late"])
        out["call_at_0.6_0.4"] = call(out["late"], *SENSITIVITY_OWN)
    else:
        out["call"] = "fading or too thin"
    return out


def state_numbers(
    records: list[dict[str, Any]], dataset: str, task: str, state: str
) -> dict[str, Any]:
    """Every session's reading of one state in one dataset and task group, pooled. The state has
    a number when the median d over every read session reaches D_MIN (so that a fading state whose
    sessions pass by chance stays fading, phase 3 twins) and MIN_SESSIONS sessions of MIN_MICE
    mice pass the session test with MIN_ERRORS incorrect trials each."""
    rows = [
        {**s, "mouse": r["mouse"], "session": r["session"]}
        for r in records
        if r["dataset"] == dataset and r["task"] == task
        for s in r["states"]
        if s["name"] == state
    ]
    refused = [r for r in rows if "refused" in r]
    read = [r for r in rows if "refused" not in r]
    present = _present(read, "state")
    absent = [r for r in read if not r["state"]["late"]["separation"]["present"]]
    random_admitted = _present(read, "random")
    mean_present = _present(read, "mean")
    name = f"{dataset}/{task}/{state}"
    d_all = _d_median(read)
    out: dict[str, Any] = {
        "dataset": dataset,
        "task": task,
        "state": state,
        "sessions_refused_performance": sum(
            1 for r in records
            if r["dataset"] == dataset and r["task"] == task and "refused" in r
        ),
        "sessions_read": len(read),
        "sessions_refused_units": len(refused),
        "sessions_not_present": len(absent),
        "sessions_present": len(present),
        "mice_present": len({r["mouse"] for r in present}),
        "d_median_present": _d_median(present),
        "d_median_all": d_all,
        "random_axis": {
            "refusal_share": 1 - len(random_admitted) / len(read) if read else None,
            "admitted_sessions": len(random_admitted),
        },
        "mean_axis": {"present_sessions": len(mean_present)},
    }  # fmt: skip
    enough = len(present) >= MIN_SESSIONS and out["mice_present"] >= MIN_MICE
    if enough and d_all is not None and d_all >= D_MIN:
        out["late"] = pool(present, "state", "late", name)
        out["early"] = pool(present, "state", "early", name)
        out["call"] = call(out["late"])
        out["call_at_0.6_0.4"] = call(out["late"], *SENSITIVITY_OWN)
        rise = (out["late"]["share"] or 0.0) - (out["early"]["share"] or 0.0)
        out["late_rising"] = bool(rise > LATE_RISING)
        out["course"] = course_pool(present)
    else:
        out["call"] = "fading or too thin"
        out["reason"] = (
            f"{len(present)} sessions of {out['mice_present']} mice present at the end of the wait,"
            f" d median over read sessions {d_all if d_all is None else round(d_all, 2)},"
            f" {len(absent)} not separated, {len(refused)} refused on units"
        )
    if len(random_admitted) >= MIN_SESSIONS:
        r_late = pool(random_admitted, "random", "late", name + "/random")
        out["random_axis"]["late"] = r_late
        out["random_axis"]["call"] = call(r_late)
    mice_mean = len({r["mouse"] for r in mean_present})
    if len(mean_present) >= MIN_SESSIONS and mice_mean >= MIN_MICE:
        m_late = pool(mean_present, "mean", "late", name + "/mean")
        out["mean_axis"]["late"] = m_late
        out["mean_axis"]["call"] = call(m_late)
    out["rate_removed_axis"] = rate_removed(read, name)
    flat_present = _present(read, "rate removed")
    out["preparatory"] = {
        "read_sessions": prep_pool(read, name + "/read"),
        "share_sessions": prep_pool(flat_present, name + "/share"),
    }
    return out


def course_pool(present: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The time course pooled over present sessions, each bin's share weighted by the incorrect
    trials and its d as a median."""
    n = min(len(r["state"]["course"]) for r in present)
    out = []
    for b in range(n):
        cells = [r["state"]["course"][-n + b] for r in present]
        w = np.array([r["state"]["late"]["shares"]["n"] for r in present], dtype=float)
        shares = np.array([c.get("share", np.nan) for c in cells])
        ok = np.isfinite(shares)
        out.append(
            {
                "to_go_s": float(np.median([c["to_go_s"] for c in cells])),
                "share": float((shares[ok] * w[ok]).sum() / w[ok].sum()) if ok.any() else None,
                "d_median": float(np.nanmedian([c["d"] for c in cells])),
            }
        )
    return out


def run(root: Path, datasets: tuple[str, ...]) -> dict[str, Any]:
    datasets = nd.check(datasets, NAMED, RULING)
    clock = time.time()
    records = []
    for ds in datasets:
        for npz in sorted((root / ds).glob("*.npz")):
            records.append(one_session(fmt.read_session(npz)))
            print(f"{ds} {npz.stem}: {len(records[-1]['states'])} states", flush=True)
    keys = sorted({(r["dataset"], r["task"], s["name"]) for r in records for s in r["states"]})
    numbers = [state_numbers(records, *k) for k in keys]
    return {
        "design": design(),
        "numbers": numbers,
        "sessions": records,
        "seconds": round(time.time() - clock, 1),
    }


def summary(res: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    keys = (
        "dataset", "task", "state", "sessions_refused_performance", "sessions_read",
        "sessions_present", "mice_present", "d_median_all", "call", "call_at_0.6_0.4",
        "late_rising", "reason",
    )  # fmt: skip
    for n in res["numbers"]:
        row = {k: n.get(k) for k in keys}
        if "late" in n:
            late, early = n["late"], n["early"]
            row |= {
                "share": late["share"],
                "over_mice": late["over_mice"],
                "over_mice_percentile": late["over_mice_percentile"],
                "over_sessions": late["over_sessions"],
                "by_side": late["by_side"],
                "by_side_n": late["by_side_n"],
                "error_weighted": late["error_weighted"],
                "incorrect_trials": late["incorrect_trials"],
                "null": late.get("null"),
                "after_light": late.get("after_light"),
                "early_window_share": early["share"],
                "early_over_mice": early["over_mice"],
            }
        row["random_axis"] = {
            k: v for k, v in n["random_axis"].items() if k != "late"
        } | ({"share": n["random_axis"]["late"]["share"],
              "over_mice": n["random_axis"]["late"]["over_mice"]}
             if "late" in n["random_axis"] else {})  # fmt: skip
        row["mean_axis"] = {k: v for k, v in n["mean_axis"].items() if k != "late"} | (
            {"share": n["mean_axis"]["late"]["share"],
             "over_mice": n["mean_axis"]["late"]["over_mice"]}
            if "late" in n["mean_axis"] else {}
        )  # fmt: skip
        flat = n["rate_removed_axis"]
        row["rate_removed_axis"] = {
            k: v for k, v in flat.items() if k not in ("late", "early")
        } | ({"share": flat["late"]["share"], "over_mice": flat["late"]["over_mice"],
              "early_window_share": flat["early"]["share"],
              "early_over_mice": flat["early"]["over_mice"]}
             if "late" in flat else {})  # fmt: skip
        row["preparatory"] = n["preparatory"]
        out.append(row)
    return out


def fmt_iv(x: Any) -> str:
    return "none" if not x else f"({x[0]:.3f} to {x[1]:.3f})"


def print_summary(rows: list[dict[str, Any]]) -> None:
    for r in rows:
        d = r["d_median_all"]
        head = (
            f"{r['dataset']} {r['task']} {r['state']}: {r['sessions_present']}/{r['sessions_read']}"
            f" sessions present ({r['sessions_refused_performance']} below the performance floor),"
            f" {r['mice_present']} mice, d median {'none' if d is None else round(d, 2)}"
        )
        ra, ma, fa = r["random_axis"], r["mean_axis"], r["rate_removed_axis"]
        tail = (
            f", random axis refused {ra['refusal_share']:.2f} call {ra.get('call', 'none')},"
            f" mean axis {ma.get('share', 'none')} call {ma.get('call', 'none')},"
            f" rate removed {fa.get('share', 'none')} {fmt_iv(fa.get('over_mice'))}"
            f" call {fa.get('call')}"
        )
        if "share" in r:
            null = r["null"] or {}
            print(
                f"{head}: share {r['share']:.3f} over mice {fmt_iv(r['over_mice'])} over sessions"
                f" {fmt_iv(r['over_sessions'])}, sides {r['by_side']}, {r['incorrect_trials']}"
                f" errors, early {r['early_window_share']:.3f}, floor"
                f" {fmt_iv(null.get('interval'))}, call {r['call']}"
                f" (at 0.6/0.4 {r['call_at_0.6_0.4']}), late rising {r['late_rising']}" + tail
            )
        else:
            print(f"{head}: {r['call']}, {r.get('reason')}" + tail)


# --- the fly ------------------------------------------------------------------------------------


def stretches(r: dict[str, Any]) -> list[dict[str, Any]]:
    """The undisturbed closed-loop stretches of one recording: the time between jumps or lights,
    trimmed of TRIM_S after each, with the goal angle from behaviour alone (the circular mean of
    the bar over walking frames) and its spread. Entered when the walking time and the spread meet
    the rule. Odd stretches fit the offset, even ones are read."""
    t = r["t"]
    events = sorted(
        [j["onset"] + hd.JUMP_S for j in hd.jumps(r)]
        + [t[li["end"] - 1] for li in r["lights"]]
    )  # fmt: skip
    starts = [t[0], *[e + TRIM_S for e in events]]
    ends = [*[j["onset"] for j in sorted(hd.jumps(r), key=lambda j: j["onset"])], t[-1]]
    light_starts = sorted(t[li["start"]] for li in r["lights"])
    ends = sorted([*ends, *light_starts])[: len(starts)] if light_starts else ends
    walking = r["walking_frames"] & ~r["under_light"]
    out = []
    k = 0
    for a, b in zip(starts, ends, strict=False):
        if b <= a:
            continue
        frames = (t >= a) & (t < b)
        walk = frames & walking
        walk_s = float(walk.sum() * r["dt"])
        goal = s4.cmean(r["bar"][walk]) if walk.any() else float("nan")
        spread = s4.csd(r["bar"][walk]) if walk.any() else float("nan")
        entered = bool(walk_s >= MIN_WALK_S and np.isfinite(spread) and spread < MAX_SPREAD_DEG)
        if entered:
            k += 1
        out.append(
            {
                "start_s": float(a),
                "end_s": float(b),
                "walking_s": walk_s,
                "goal_deg": goal,
                "spread_deg": spread,
                "entered": entered,
                "half": ("fit" if k % 2 else "read") if entered else None,
                "frames": frames,
            }
        )
    return out


def fly_offset(r: dict[str, Any], sts: list[dict[str, Any]], axis: str) -> float:
    """The state's phase-to-bar offset on the agreeing walking frames of the fit stretches."""
    ph, _, ok = hd.state_of(r, axis)
    m = np.zeros(r["t"].size, dtype=bool)
    for st in sts:
        if st["half"] == "fit":
            m |= st["frames"] & (np.abs(s4.wrap(r["bar"] - st["goal_deg"])) <= AGREE_DEG)
    m &= ok & r["walking_frames"]
    return s4.cmean(s4.wrap(ph[m] - r["bar"][m])) if m.sum() >= MIN_OFFSET_FRAMES else float("nan")


def excursions(r: dict[str, Any], st: dict[str, Any]) -> tuple[list[dict[str, Any]], int]:
    """The off-goal excursions of one read stretch, each with its own goal from the bar over the
    walking frames in the LOCAL_GOAL_S before it (review B9, S17), kept only when the bar comes
    back within AGREE_DEG of that goal within RETURN_S after it ends. Returns the kept excursions
    and the count dropped as goal changes."""
    t, bar = r["t"], r["bar"]
    walk = st["frames"] & r["walking_frames"]
    off = s4.wrap(bar - st["goal_deg"])
    kept, changed = [], 0
    for a, b in _runs(walk & (np.abs(off) > DISAGREE_DEG)):
        before = walk & (t >= t[a] - LOCAL_GOAL_S) & (t < t[a])
        if before.sum() * r["dt"] < MIN_LOCAL_GOAL_S:
            continue
        goal = s4.cmean(bar[before])
        after = st["frames"] & (t > t[b - 1]) & (t <= t[b - 1] + RETURN_S)
        if not (np.abs(s4.wrap(bar[after] - goal)) <= AGREE_DEG).any():
            changed += 1
            continue
        frames = np.zeros(t.size, dtype=bool)
        frames[a:b] = True
        frames &= np.abs(s4.wrap(bar - goal)) > DISAGREE_DEG
        if frames.any():
            kept.append({"goal_deg": goal, "frames": frames, "start_s": float(t[a])})
    return kept, changed


def fly_shares(
    r: dict[str, Any], st: dict[str, Any], axis: str, offset: float, null: bool = False
) -> dict[str, Any] | None:
    """One read stretch's shares at its off-goal frames: the signed angle from the bar-matching
    phase to the state's phase over the signed angle from the bar-matching to the goal-matching
    phase, the goal each excursion's own. The numerator is wrapped about half the denominator, so
    that a goal-matching phase reads 1 at any excursion size (review S19). With ``null`` the
    agreeing frames are read against a goal NULL_OFF_DEG off, the share at chance. The first half
    of each excursion and the frames past its first HELD_S are read apart."""
    ph, _, ok = hd.state_of(r, axis)
    walk = st["frames"] & r["walking_frames"]
    if null:
        off = s4.wrap(r["bar"] - st["goal_deg"])
        m = walk & ok & (np.abs(off) <= AGREE_DEG)
        if m.sum() == 0:
            return None
        sign = np.where(np.arange(off.size) % 2 == 0, 1.0, -1.0)
        den = NULL_OFF_DEG * sign
        num = s4.wrap(ph - r["bar"] - offset)
        return {"mean": float((num[m] / den[m]).mean()), "frames": int(m.sum())}
    exc, changed = excursions(r, st)
    den = np.full(r["t"].size, np.nan)
    m = np.zeros(r["t"].size, dtype=bool)
    first = np.zeros(r["t"].size, dtype=bool)
    held = np.zeros(r["t"].size, dtype=bool)
    off_frames = np.zeros(r["t"].size, dtype=bool)
    for e in exc:
        f = e["frames"]
        off_frames |= f
        den[f] = -s4.wrap(r["bar"][f] - e["goal_deg"])
        idx = np.flatnonzero(f)
        first[idx[: max(1, idx.size // 2)]] = True
        held |= f & (r["t"] >= e["start_s"] + HELD_S)
    m = off_frames & ok
    out: dict[str, Any] = {
        "excursions": len(exc),
        "goal_changes": changed,
        "readable_off_goal": float(ok[off_frames].mean()) if off_frames.any() else None,
        "readable_on_goal": float(
            ok[walk & (np.abs(s4.wrap(r["bar"] - st["goal_deg"])) <= AGREE_DEG)].mean()
        ) if (walk & (np.abs(s4.wrap(r["bar"] - st["goal_deg"])) <= AGREE_DEG)).any() else None,
    }  # fmt: skip
    if m.sum() == 0:
        return out | {"frames": 0}
    num = s4.wrap(ph - r["bar"] - offset - den / 2) + den / 2
    share = num / den
    out |= {"mean": float(share[m].mean()), "frames": int(m.sum())}
    for key, sel in (("first_half", first & ok), ("held", held & ok)):
        if sel.any():
            out[f"{key}_mean"] = float(share[sel].mean())
            out[f"{key}_frames"] = int(sel.sum())
    return out


def _runs(mask: np.ndarray) -> list[tuple[int, int]]:
    edges = np.flatnonzero(np.diff(np.concatenate([[0], mask.astype(int), [0]])))
    return [(int(a), int(b)) for a, b in zip(edges[::2], edges[1::2], strict=True)]


def fly_recording(r: dict[str, Any]) -> dict[str, Any]:
    sts = stretches(r)
    out: dict[str, Any] = {
        "recording": r["recording"],
        "fly": r["fly"],
        "stretches": [{k: v for k, v in st.items() if k != "frames"} for st in sts],
        "entered": sum(st["entered"] for st in sts),
    }
    for axis in ("state", "random"):
        offset = fly_offset(r, sts, axis)
        reads = [
            fly_shares(r, st, axis, offset) for st in sts if st["half"] == "read"
        ]  # fmt: skip
        nulls = [fly_shares(r, st, axis, offset, null=True) for st in sts if st["half"] == "read"]
        out[axis] = {
            "offset_deg": offset,
            "stretches": [x for x in reads if x],
            "null": [x for x in nulls if x],
        }
    return out


def fly_pool(recs: list[dict[str, Any]], axis: str, key: str, name: str) -> dict[str, Any]:
    """Per fly the mean over its read stretches, the number the mean over flies with its interval
    over flies, and the same over recordings beside."""
    per_fly: dict[str, list[float]] = {}
    per_rec: dict[str, float] = {}
    frames = 0
    for r in recs:
        vals = (
            [x[key] for x in r[axis]["stretches"] if key in x]
            if key != "null"
            else [x["mean"] for x in r[axis]["null"]]
        )
        frames += sum(
            x.get("frames", 0) for x in (r[axis]["stretches"] if key != "null" else r[axis]["null"])
        )
        if vals and np.isfinite(r[axis]["offset_deg"]):
            per_fly.setdefault(r["fly"], []).append(float(np.mean(vals)))
            per_rec[r["recording"]] = float(np.mean(vals))
    flies = {f: float(np.mean(v)) for f, v in per_fly.items()}
    out: dict[str, Any] = {"flies": len(flies), "recordings": len(per_rec), "frames": frames}
    if len(flies) < MIN_FLIES:
        out["share"] = None
        out["reason"] = f"{len(flies)} flies with readable frames"
        return out
    vals_f = np.array(list(flies.values()))
    rng = np.random.default_rng(hd.seed("own_choice", "fly", name, axis, key))
    draws = [
        float(vals_f[rng.integers(0, vals_f.size, vals_f.size)].mean()) for _ in range(RESAMPLES)
    ]
    vals_r = np.array(list(per_rec.values()))
    draws_r = [
        float(vals_r[rng.integers(0, vals_r.size, vals_r.size)].mean()) for _ in range(RESAMPLES)
    ]
    out |= {
        "share": float(vals_f.mean()),
        "over_flies": _interval(draws),
        "over_recordings": _interval(draws_r),
        "per_fly": flies,
    }
    return out


def _mean_of(recs: list[dict[str, Any]], key: str) -> float | None:
    vals = [x[key] for r in recs for x in r["state"]["stretches"] if x.get(key) is not None]
    return float(np.mean(vals)) if vals else None


def fly_run(root: Path) -> dict[str, Any]:
    clock = time.time()
    res: dict[str, Any] = {"design": design(), "states": {}, "recordings": {}}
    for name, g in hd.STATES.items():
        rows = [row for row in hd.rows_of(root, "EPG_FC2_imaging") if row["genotype"] == g]
        recs = [fly_recording(hd.load(root, row)) for row in rows]
        res["recordings"][name] = recs
        st: dict[str, Any] = {
            "recordings": len(recs),
            "flies": len({r["fly"] for r in recs}),
            "stretches_entered": int(sum(r["entered"] for r in recs)),
            "excursions": int(
                sum(x.get("excursions", 0) for r in recs for x in r["state"]["stretches"])
            ),
            "goal_changes": int(
                sum(x.get("goal_changes", 0) for r in recs for x in r["state"]["stretches"])
            ),
            "readable_off_goal": _mean_of(recs, "readable_off_goal"),
            "readable_on_goal": _mean_of(recs, "readable_on_goal"),
        }
        for axis in ("state", "random"):
            st[axis] = {
                "late": fly_pool(recs, axis, "mean", name),
                "first_half": fly_pool(recs, axis, "first_half_mean", name),
                "held": fly_pool(recs, axis, "held_mean", name),
                "null": fly_pool(recs, axis, "null", name),
            }
            if st[axis]["null"].get("share") is not None:
                iv = st[axis]["null"]["over_flies"]
                st[axis]["null"]["fails"] = bool(iv and iv[1] > 0.1)
        late = st["state"]["late"]
        st["call"] = call({"share": late.get("share"), "over_mice": late.get("over_flies")})
        res["states"][name] = st
        print(
            f"fly {name}: {st['flies']} flies, {st['stretches_entered']} stretches,"
            f" share {late.get('share')} over flies {late.get('over_flies')},"
            f" first half {st['state']['first_half'].get('share')},"
            f" held {st['state']['held'].get('share')} {st['state']['held'].get('over_flies')},"
            f" null {st['state']['null'].get('over_flies')},"
            f" random {st['random']['late'].get('share')} {st['random']['late'].get('over_flies')},"
            f" call {st['call']}",
            flush=True,
        )
    res["seconds"] = round(time.time() - clock, 1)
    return res


#: States built from the bar alone, the false routes the audit named: a follower of the bar, a
#: lagged follower (instrument review I16) and slow integrators of heading (statistics review S18).
BUILT = (
    ("follower", 0.0, 0.0),
    ("lag 0.3 s", 0.3, 0.0),
    ("lag 1 s", 1.0, 0.0),
    ("low pass 2 s", 0.0, 2.0),
    ("low pass 10 s", 0.0, 10.0),
    ("low pass 30 s", 0.0, 30.0),
)
BUILT_NOISE_DEG = 10.0
BUILT_OFFSET_DEG = 37.0


def built_phase(
    r: dict[str, Any], lag_s: float, tau_s: float, rng: np.random.Generator
) -> np.ndarray:
    """A state built from the bar: lagged by ``lag_s``, or smoothed as a unit vector with time
    constant ``tau_s``, then turned by a fixed offset with von Mises noise of about
    BUILT_NOISE_DEG. It carries no goal by construction."""
    bar = np.deg2rad(np.asarray(r["bar"], dtype=float))
    if lag_s > 0:
        k = max(1, round(lag_s / r["dt"]))
        bar = np.concatenate([np.full(k, bar[0]), bar[:-k]])
    if tau_s > 0:
        a = float(np.exp(-r["dt"] / tau_s))
        z = np.exp(1j * bar)
        out = np.empty_like(z)
        acc = z[0]
        for i, v in enumerate(z):
            acc = a * acc + (1 - a) * v
            out[i] = acc
        bar = np.angle(out)
    noise = rng.vonmises(0.0, 1 / np.deg2rad(BUILT_NOISE_DEG) ** 2, bar.size)
    return np.asarray(s4.wrap(np.rad2deg(bar + noise) + BUILT_OFFSET_DEG))


def fly_built(root: Path) -> dict[str, Any]:
    """The built states read by the fly recipe on every recording's real behaviour."""
    clock = time.time()
    res: dict[str, Any] = {"design": design(), "built": {}}
    for name, g in hd.STATES.items():
        rows = [row for row in hd.rows_of(root, "EPG_FC2_imaging") if row["genotype"] == g]
        loaded = [hd.load(root, row) for row in rows]
        res["built"][name] = {}
        for label, lag_s, tau_s in BUILT:
            recs = []
            for r in loaded:
                rng = np.random.default_rng(hd.seed("own_choice", "built", label, r["recording"]))
                ph = built_phase(r, lag_s, tau_s, rng)
                ones = np.ones(ph.size, dtype=bool)
                rb = r | {"phase": ph, "amp": ones.astype(float), "readable": ones}
                rb |= {
                    "random_phase": ph,
                    "random_amp": ones.astype(float),
                    "random_readable": ones,
                }
                recs.append(fly_recording(rb))
            late = fly_pool(recs, "state", "mean", f"{name}/{label}")
            first = fly_pool(recs, "state", "first_half_mean", f"{name}/{label}")
            held = fly_pool(recs, "state", "held_mean", f"{name}/{label}")
            row = {"late": late, "first_half": first, "held": held, "lag_s": lag_s, "tau_s": tau_s}
            row["call"] = call({"share": late.get("share"), "over_mice": late.get("over_flies")})
            res["built"][name][label] = row
            print(
                f"built on {name} flies, {label}: {late['flies']} flies, share {late.get('share')}"
                f" {late.get('over_flies')}, first half {first.get('share')}, held"
                f" {held.get('share')}, call {row['call']}",
                flush=True,
            )
    res["seconds"] = round(time.time() - clock, 1)
    return res


def slim(res: dict[str, Any]) -> dict[str, Any]:
    """The mouse record without each session's shuffled-label draws, which hold it under the
    repository's 1 MB limit for one file. Every pooled number, the floors included, stays in
    ``numbers``, and the twins read only each session's separations and shares. The full record
    is kept outside the repository, its SHA-256 written into the slim record."""
    out: dict[str, Any] = json.loads(json.dumps(res, default=float))
    for r in out["sessions"]:
        for st in r["states"]:
            for axis in AXES:
                for window in st.get(axis, {}).values():
                    if isinstance(window, dict):
                        window.pop("null", None)
    return out


def main(argv: list[str]) -> int:
    if argv and argv[0] == "slim":
        import gzip  # noqa: PLC0415
        import hashlib  # noqa: PLC0415

        full, target = Path(argv[1]), Path(argv[2])
        with gzip.open(full, "rt", encoding="utf-8") as fh:
            res = slim(json.load(fh))
        res["design"]["null_draws"] = (
            "each session's 400 shuffled-label draws are dropped from this record to keep it under"
            " 1 MB, the full record's SHA-256 is " + hashlib.sha256(full.read_bytes()).hexdigest()
        )
        hd.write(target, res)
        return 0
    if argv and argv[0] == "fly-built":
        out = Path(argv[1]) if len(argv) > 1 else OUT
        root = Path(argv[2]) if len(argv) > 2 else FLY_ROOT
        res = fly_built(root)
        hd.write(out / "fly_built.json.gz", res)
        print(f"{res['seconds']} s")
        return 0
    if argv and argv[0] == "fly":
        out = Path(argv[1]) if len(argv) > 1 else OUT
        root = Path(argv[2]) if len(argv) > 2 else FLY_ROOT
        res = fly_run(root)
        hd.write(out / "fly_numbers.json.gz", res)
        out.mkdir(parents=True, exist_ok=True)
        (out / "fly_summary.json").write_text(
            json.dumps(res["states"], indent=1, default=float) + "\n"
        )
        print(f"{res['seconds']} s")
        return 0
    if not argv or argv[0] != "mouse":
        print(__doc__)
        return 1
    out = Path(argv[1]) if len(argv) > 1 else OUT
    root = Path(argv[2]) if len(argv) > 2 else PROCESSED_ROOT
    datasets = nd.check(tuple(argv[3:]), NAMED, RULING)
    res = run(root, datasets)
    hd.write(out / "mouse_numbers.json.gz", res)
    out.mkdir(parents=True, exist_ok=True)
    rows = summary(res)
    (out / "mouse_summary.json").write_text(json.dumps(rows, indent=1, default=float) + "\n")
    print_summary(rows)
    print(f"{res['seconds']} s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
