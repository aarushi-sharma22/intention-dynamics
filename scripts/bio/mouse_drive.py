"""The mouse drive share from behaviour alone, Part 1b of the hold and drive law (D-385).

The drive share (D-376) is the fall in goal-matching licks under silencing in the delay, as a
share of how far control performance stood above chance. It is computed here on the silenced
outcomes already read through the lock and on nothing unread.

Late delay: DANDI 000363's late-light score half of the 46 model-based sessions D-264 scored. The
counts by site, instructed side and outcome come from the committed record
``reports/bio/d259/runs/score.json.gz`` and no outcome is decoded again. Control performance is
those sessions' fit-half undisturbed trials, whose outcomes the lock leaves open (D-204). Both
ALM silenced gives the drive share, one ALM a lower bound (D-376).

Early delay: Inagaki 2019's 503 score-half trials D-131 scored, in 19 sessions of 7 mice, both
ALM silenced at 0.2 or 0.3 mW in the delay's first half. Each session's declared list is the
analysis set's score half, as D-131 declared it, and its count is checked against D-131's record
before any outcome is decoded. The outcomes then pass through ``score_held_out``, the lock's
scoring path, to a function that writes counts by power, instructed side and outcome and nothing
per trial. This is a second read of trials D-131 read once, disclosed in the protocol. Control
performance is those sessions' undisturbed trials, open under the lock. Inagaki's light was 0.2 or
0.3 mW against 1.5 mW a spot in Li 2016 and Chen 2021, and the paper's methods could not be read,
so its share is labelled a lower bound under rule 4 (D-388, 7a).

The goal-matching share is the mean over the two instructed sides of each side's correct over
correct and incorrect, no-response and early-lick trials set aside, the no-response rate reported
as its own line, and the interval over mice is primary (D-388, 7b and 7c).

Not used: Chen 2021, whose silenced outcomes were never decoded (D-165 read positions only), Li
2016, never scored and whole in the measure set (D-320), and every fit half's silenced outcomes,
which section 5 of the lock closes. Every number here is exploratory (D-385).

    uv run python scripts/bio/mouse_drive.py numbers [OUT] [PROCESSED_ROOT]
    uv run python scripts/bio/mouse_drive.py summary [OUT]

``summary`` recomputes every number from the per-session counts kept in OUT's record and opens no
data file.
"""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_hold_drive as hd

from intention.bio.data import format as fmt
from intention.bio.data import lock
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set
from intention.bio.score import heldout

KINDS = ("correct", "incorrect", "no_response", "early_lick")
SIDES = ("left", "right")
CHANCE = 0.5
RESAMPLES = 1000
SEED = 20261211
MAP_RECORD = REPO_ROOT / "reports" / "bio" / "d259" / "runs" / "score.json.gz"
INAGAKI_RECORD = REPO_ROOT / "reports" / "bio" / "inagaki_fit" / "runs" / "score.json.gz"
OUT = REPO_ROOT / "reports" / "bio" / "mouse_drive"
#: The MAP sites and how D-376 reads each.
MAP_SITES = {"both": "drive share", "left": "lower bound", "right": "lower bound"}
#: Inagaki's powers, each its own condition (D-105), and the pool reported beside.
POWERS = (0.2, 0.3)

Counts = dict[str, int]


def empty() -> Counts:
    return dict.fromkeys(KINDS, 0)


def add(into: Counts, more: Counts) -> None:
    for k in KINDS:
        into[k] += int(more.get(k, 0))


def share(counts: Counts, responded: bool = True) -> float | None:
    """The goal-matching share: correct over correct and incorrect, or with ``responded`` false
    over every trial that reached the go cue, no-response trials counted as not matching."""
    den = counts["correct"] + counts["incorrect"] + (0 if responded else counts["no_response"])
    return counts["correct"] / den if den else None


def drive(control: float | None, silenced: float | None) -> float | None:
    """D-376's drive share: the fall in the goal-matching share under silencing over how far
    the control share stood above chance. None when either share is missing or the control
    does not stand above chance."""
    if control is None or silenced is None or control <= CHANCE:
        return None
    return (control - silenced) / (control - CHANCE)


def pooled(sessions: list[dict[str, Any]], key: str, sides: tuple[str, ...] = SIDES) -> Counts:
    out = empty()
    for s in sessions:
        for side in sides:
            add(out, s[key][side])
    return out


def side_mean(sessions: list[dict[str, Any]], key: str, sides: tuple[str, ...]) -> float | None:
    """The goal-matching share as the mean over the instructed sides of each side's pooled share
    (D-388, 7c), or one side's share when one side is asked for."""
    shares = [share(pooled(sessions, key, (side,))) for side in sides]
    if any(x is None for x in shares):
        return None
    return float(np.mean([x for x in shares if x is not None]))


def point(sessions: list[dict[str, Any]], sides: tuple[str, ...] = SIDES) -> float | None:
    return drive(side_mean(sessions, "control", sides), side_mean(sessions, "silenced", sides))


def resample(
    sessions: list[dict[str, Any]], by: str, rng: np.random.Generator
) -> list[dict[str, Any]]:
    """Sessions drawn with replacement, or every session of mice drawn with replacement."""
    if by == "sessions":
        idx = rng.integers(0, len(sessions), len(sessions))
        return [sessions[int(i)] for i in idx]
    mice = sorted({s["mouse"] for s in sessions})
    drawn = rng.integers(0, len(mice), len(mice))
    return [s for i in drawn for s in sessions if s["mouse"] == mice[int(i)]]


def draws_of(
    sessions: list[dict[str, Any]], by: str, seed: int, sides: tuple[str, ...] = SIDES
) -> tuple[list[float], int]:
    """RESAMPLES drive shares and the count dropped because the control share fell to chance
    (statistics review S22)."""
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(RESAMPLES):
        d = point(resample(sessions, by, rng), sides)
        if d is not None:
            draws.append(d)
    return draws, RESAMPLES - len(draws)


def interval(
    sessions: list[dict[str, Any]], by: str, seed: int, sides: tuple[str, ...] = SIDES
) -> tuple[float, float] | None:
    draws, _ = draws_of(sessions, by, seed, sides)
    if len(draws) < RESAMPLES * 0.9:
        return None
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return float(lo), float(hi)


def t_interval(
    sessions: list[dict[str, Any]], seed: int, sides: tuple[str, ...] = SIDES
) -> tuple[float, float] | None:
    """The interval over mice on Student's t: the point plus or minus t on mice less one degrees
    of freedom times the spread of the draws over mice, scaled up by the root of mice over mice
    less one. Reported beside the percentile interval, which covered 0.84 to 0.93 in the 1,000
    twins of D-388 (7c), as a proposal for her ruling. Same draws and seed as ``interval``."""
    from scipy import stats  # noqa: PLC0415

    draws, _ = draws_of(sessions, "mice", seed, sides)
    centre = point(sessions, sides)
    mice = len({s["mouse"] for s in sessions})
    if centre is None or len(draws) < RESAMPLES * 0.9 or mice < 2:
        return None
    half = (
        float(stats.t.ppf(0.975, mice - 1))
        * float(np.std(draws, ddof=1))
        * float(np.sqrt(mice / (mice - 1)))
    )
    return centre - half, centre + half


def difference(
    a: list[dict[str, Any]], b: list[dict[str, Any]], seed: int, by: str = "mice"
) -> dict[str, Any]:
    """``a`` less ``b`` in drive share, each resampled over its own mice (D-388, 7c), or over its
    own sessions."""
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(RESAMPLES):
        x, y = point(resample(a, by, rng)), point(resample(b, by, rng))
        if x is not None and y is not None:
            draws.append(x - y)
    pa, pb = point(a), point(b)
    out: dict[str, Any] = {"point": None if pa is None or pb is None else pa - pb, "by": by}
    out["dropped"] = RESAMPLES - len(draws)
    if len(draws) >= RESAMPLES * 0.9:
        lo, hi = np.percentile(draws, [2.5, 97.5])
        out["interval"] = [float(lo), float(hi)]
    return out


def no_response_rate(counts: Counts) -> float | None:
    """The no-response trials over every trial that reached the go cue (D-388, 7b)."""
    den = counts["correct"] + counts["incorrect"] + counts["no_response"]
    return counts["no_response"] / den if den else None


def summarise(name: str, sessions: list[dict[str, Any]], reading: str) -> dict[str, Any]:
    """One group's drive share, the goal-matching share being the mean of the two instructed
    sides, with the interval over mice primary and over sessions beside, each side's own number,
    and the no-response rate as its own line (D-388, 7b and 7c)."""
    control, silenced = pooled(sessions, "control"), pooled(sessions, "silenced")
    rows: dict[str, Any] = {
        "reading": reading,
        "sessions": len(sessions),
        "mice": len({s["mouse"] for s in sessions}),
        "control": control,
        "silenced": silenced,
        "control_share": side_mean(sessions, "control", SIDES),
        "silenced_share": side_mean(sessions, "silenced", SIDES),
        "drive": point(sessions),
        "over_mice": interval(sessions, "mice", hd.seed("mouse_drive", name, "m")),
        "over_mice_t": t_interval(sessions, hd.seed("mouse_drive", name, "m")),
        "over_sessions": interval(sessions, "sessions", hd.seed("mouse_drive", name, "s")),
        "over_mice_dropped": draws_of(sessions, "mice", hd.seed("mouse_drive", name, "m"))[1],
        "by_side": {},
        "no_response_rate": {
            "control": no_response_rate(control),
            "silenced": no_response_rate(silenced),
        },
        "early_lick_share": {
            "control": control["early_lick"] / max(1, sum(control.values())),
            "silenced": silenced["early_lick"] / max(1, sum(silenced.values())),
        },
    }
    for side in SIDES:
        c, s = pooled(sessions, "control", (side,)), pooled(sessions, "silenced", (side,))
        rows["by_side"][side] = {
            "control_share": share(c),
            "silenced_share": share(s),
            "drive": point(sessions, (side,)),
            "over_mice": interval(sessions, "mice", hd.seed("mouse_drive", name, side), (side,)),
            "over_mice_t": t_interval(sessions, hd.seed("mouse_drive", name, side), (side,)),
        }
    return rows


# --- late delay, DANDI 000363, from D-264's record ------------------------------------------


def undisturbed_by_side(session: fmt.Session, fit_only: bool) -> dict[str, Counts]:
    """The undisturbed trials' outcome counts per instructed side, the fit half's only when
    ``fit_only``, read through the lock so that locked outcomes count as nothing."""
    t = session.trials
    keep = ~np.asarray(t["perturbed"], dtype=bool)
    if fit_only:
        halves = lock.listed(session.sidecar.dataset, session.sidecar.session_id)
        keep &= np.array([halves.get(int(i)) == "fit" for i in t["trial_id"]], dtype=bool)
    out = {side: empty() for side in SIDES}
    outcome, instructed = np.asarray(t["outcome"]), np.asarray(t["lick_side_instructed"])
    for side in SIDES:
        mine = keep & (instructed == side)
        for k in KINDS:
            out[side][k] = int(((outcome == k) & mine).sum())
    return out


def map_late(root: Path = PROCESSED_ROOT) -> dict[str, list[dict[str, Any]]]:
    """Per MAP site, the 46 sessions' silenced counts from D-264's record beside their fit-half
    undisturbed counts."""
    with gzip.open(MAP_RECORD, "rt", encoding="utf-8") as fh:
        record = json.load(fh)
    groups: dict[str, list[dict[str, Any]]] = {site: [] for site in MAP_SITES}
    for entry in record["per_session"]:
        sid = entry["session"]
        session = fmt.read_session(root / "map2024" / f"{sid}.npz")
        control = undisturbed_by_side(session, fit_only=True)
        for site in MAP_SITES:
            silenced = {
                side: {k: int(entry["counts"][site][side].get(k, 0)) for k in KINDS}
                for side in SIDES
            }
            if sum(sum(v.values()) for v in silenced.values()) == 0:
                continue
            groups[site].append(
                {
                    "session": sid,
                    "mouse": session.sidecar.subject_id,
                    "control": control,
                    "silenced": silenced,
                }
            )
    return groups


# --- early delay, Inagaki 2019, D-131's trials read again through the lock -------------------


class DeclaredMismatchError(Exception):
    """A session's declared list differs in size from D-131's record, so nothing is decoded."""


def inagaki_declared(
    session: fmt.Session, recorded_trials: int
) -> tuple[list[int], dict[int, tuple[float, str]]]:
    """D-131's declared list for one session, the analysis set's score half, and each trial's
    power and instructed side. Raises before any outcome is read if the count differs."""
    aset = analysis_set.build(session)
    rows = aset.rows["score half"]
    if rows.size != recorded_trials:
        raise DeclaredMismatchError(
            f"{session.sidecar.session_id}: {rows.size} score-half rows against"
            f" {recorded_trials} in D-131's record"
        )
    t = session.trials
    ids = [int(i) for i in t["trial_id"][rows]]
    power = np.asarray(t["perturbation_power"], dtype=float)[rows]
    side = np.asarray(t["lick_side_instructed"])[rows]
    labels = {i: (round(float(p), 2), str(s)) for i, p, s in zip(ids, power, side, strict=True)}
    return ids, labels


def counter(labels: dict[int, tuple[float, str]]) -> Any:
    """The function ``score_held_out`` calls: counts by power and instructed side, nothing per
    trial."""

    def count(outcomes: dict[int, tuple[str, str]]) -> dict[str, dict[str, Counts]]:
        out: dict[str, dict[str, Counts]] = {}
        for trial, (outcome, _actual) in outcomes.items():
            power, side = labels[trial]
            cell = out.setdefault(str(power), {s: empty() for s in SIDES})
            if outcome in KINDS:
                cell[side][outcome] += 1
            else:
                cell[side].setdefault("unknown", 0)
                cell[side]["unknown"] += 1
        return out

    return count


def inagaki_early(root: Path = PROCESSED_ROOT) -> dict[str, list[dict[str, Any]]]:
    """Per power and pooled, the 19 sessions' silenced counts read through the lock's scoring
    path beside their undisturbed counts."""
    with gzip.open(INAGAKI_RECORD, "rt", encoding="utf-8") as fh:
        record = {s["session"]: s for s in json.load(fh)["sessions"]}
    groups: dict[str, list[dict[str, Any]]] = {str(p): [] for p in POWERS}
    groups["pooled"] = []
    for sid, rec in sorted(record.items()):
        session = fmt.read_session(root / "inagaki2019" / f"{sid}.npz")
        declared, labels = inagaki_declared(session, int(rec["path"]["trials"]))
        counts = heldout.score_held_out(analysis_set.DATASET, sid, declared, counter(labels))
        control = undisturbed_by_side(session, fit_only=False)
        pool = {side: empty() for side in SIDES}
        for p in POWERS:
            cell = counts.get(str(p))
            if cell is None:
                continue
            silenced = {side: {k: int(cell[side].get(k, 0)) for k in KINDS} for side in SIDES}
            for side in SIDES:
                add(pool[side], silenced[side])
            groups[str(p)].append(
                {
                    "session": sid,
                    "mouse": session.sidecar.subject_id,
                    "control": control,
                    "silenced": silenced,
                }
            )
        groups["pooled"].append(
            {
                "session": sid,
                "mouse": session.sidecar.subject_id,
                "control": control,
                "silenced": pool,
            }
        )
    return groups


# --- the run ---------------------------------------------------------------------------------


def run(root: Path = PROCESSED_ROOT) -> dict[str, Any]:
    return assemble(map_late(root), inagaki_early(root))


def assemble(
    late: dict[str, list[dict[str, Any]]], early: dict[str, list[dict[str, Any]]]
) -> dict[str, Any]:
    """Every number from the per-session counts, so the record can be summarised again without
    decoding any outcome (the ``summary`` command)."""
    results: dict[str, Any] = {
        "late": {
            site: summarise(f"map_late_{site}", late[site], reading)
            for site, reading in MAP_SITES.items()
        },
        "early": {
            name: summarise(f"inagaki_early_{name}", sessions, "lower bound")
            for name, sessions in early.items()
        },
        "early_less_late": difference(
            early["pooled"], late["both"], hd.seed("mouse_drive", "early_less_late")
        ),
        "sessions": {"late": late, "early": early},
        "design": {
            "chance": CHANCE,
            "resamples": RESAMPLES,
            "seed": SEED,
            "map_record": str(MAP_RECORD.relative_to(REPO_ROOT)),
            "inagaki_record": str(INAGAKI_RECORD.relative_to(REPO_ROOT)),
            "powers": list(POWERS),
        },
    }
    return results


def summary(results: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for epoch in ("late", "early"):
        for name, r in results[epoch].items():
            out[f"{epoch}_{name}"] = {
                k: r[k]
                for k in (
                    "reading",
                    "sessions",
                    "mice",
                    "control_share",
                    "silenced_share",
                    "drive",
                    "over_mice",
                    "over_mice_t",
                    "over_sessions",
                    "no_response_rate",
                    "over_mice_dropped",
                )
            }
            out[f"{epoch}_{name}"]["by_side"] = {
                s: (v["drive"], v["over_mice"], v["over_mice_t"]) for s, v in r["by_side"].items()
            }
    out["early_less_late"] = results["early_less_late"]
    return out


def fmt_interval(x: tuple[float, float] | list[float] | None) -> str:
    return "no interval" if x is None else f"({x[0]:.3f} to {x[1]:.3f})"


def fmt_share(x: float | None) -> str:
    return "none" if x is None else f"{x:.3f}"


def print_summary(s: dict[str, Any]) -> None:
    for name, r in s.items():
        if name == "early_less_late":
            print(f"early less late: {fmt_share(r['point'])} {fmt_interval(r.get('interval'))}")
            continue
        print(
            f"{name}: {r['reading']}, {r['sessions']} sessions, {r['mice']} mice,"
            f" control {fmt_share(r['control_share'])}, silenced {fmt_share(r['silenced_share'])},"
            f" drive {fmt_share(r['drive'])} over mice {fmt_interval(r['over_mice'])}"
            f" t {fmt_interval(r['over_mice_t'])}"
            f" over sessions {fmt_interval(r['over_sessions'])},"
            f" no-response rate control {fmt_share(r['no_response_rate']['control'])}"
            f" silenced {fmt_share(r['no_response_rate']['silenced'])}"
        )
        for side, (d, iv, ivt) in r["by_side"].items():
            print(f"    {side}: {fmt_share(d)} {fmt_interval(iv)} t {fmt_interval(ivt)}")


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("numbers", "summary"):
        print(__doc__)
        return 1
    out = Path(argv[1]) if len(argv) > 1 else OUT
    if argv[0] == "summary":
        with gzip.open(out / "numbers.json.gz", "rt", encoding="utf-8") as fh:
            kept = json.load(fh)["sessions"]
        results = assemble(kept["late"], kept["early"])
    else:
        results = run(Path(argv[2]) if len(argv) > 2 else PROCESSED_ROOT)
    s = summary(results)
    hd.write(out / "numbers.json.gz", results)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(s, indent=1, default=float) + "\n")
    print_summary(s)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
