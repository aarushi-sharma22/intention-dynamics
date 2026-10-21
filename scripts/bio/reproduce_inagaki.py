"""Reproduce Inagaki et al.'s endpoint split and recovery time on their 20 fixed-delay sessions
(Phase 1b, Stage 2, D-105, #120). Pre-lock reproduction: the held-out lock of
prereg/bio_phase1.md section 5 is not implemented, no landscape is fitted and no outcome is
predicted.

Selection, as the authors' code makes it (D-46) and as ruled (D-105):
- trials with outcome codes 1 to 4 (correct or incorrect, right or left), all with a 2 s delay,
- only trials that every unit of the session covers (T-I18, choice c),
- unperturbed trials where the raw stim_trial_vector is 0, and perturbed trials where it is
  greater than 1, read from the raw file as the authors' code reads it (T-I05),
- photoinhibition from the start of the delay (bilateral ALM), each power level its own
  condition.

The direction is right lick minus left lick, since the recording hemisphere is unknown (T-I13,
choice a). Recovery selectivity is instructed right minus instructed left along the coding
direction (choice d). Outcome codes are read only to copy the authors' selection (choice e).

    uv run python scripts/bio/reproduce_inagaki.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

from intention.bio.data.format import git_commit, read_session
from intention.bio.data.inagaki2019 import read_units
from intention.bio.data.registry import PROCESSED_ROOT, RAW_ROOT, REPO_ROOT
from intention.bio.reproduction import inagaki as rep

SEED = 120  # draws the coding-direction trials, per session, and seeds the bootstrap
RESAMPLES = 1000
PAPER = (0.784, 0.259)  # recovery time, mean and s.e.m. in seconds (preprint, Results)
OUT = REPO_ROOT / "outputs" / "bio" / "stage2"
REPORT = REPO_ROOT / "reports" / "bio" / "stage2_inagaki_reproduction.md"
DELAY_S = 2.0
HIST = np.round(np.arange(-0.5, 1.5001, 0.1), 2)


def fixed_delay_sessions() -> list[Path]:
    """The processed sessions whose source file lies in the FixedDelayTask folder."""
    out = []
    for npz in sorted((PROCESSED_ROOT / "inagaki2019").glob("*.npz")):
        side = json.loads(npz.with_suffix(".json").read_text(encoding="utf-8"))
        if "/FixedDelayTask/" in side["source_files"][0]["path"]:
            out.append(npz)
    return out


def raw_codes(npz: Path) -> np.ndarray:
    """The authors' stim_trial_vector for the session, from its raw file."""
    side = json.loads(npz.with_suffix(".json").read_text(encoding="utf-8"))
    units = read_units(RAW_ROOT / side["source_files"][0]["path"])
    return np.atleast_1d(np.asarray(units[0].Behavior.stim_trial_vector, dtype=float))


def analyse(npz: Path, index: int) -> dict[str, Any]:
    s = read_session(npz)
    t = s.trials
    codes = raw_codes(npz)
    if codes.size != len(t):
        raise ValueError(f"{npz.name}: {codes.size} codes for {len(t)} trials")
    n_units = len(s.units)
    behaved = np.isin(t["outcome"], ["correct", "incorrect"])
    covered = t["units_recording"] == n_units
    base = behaved & covered
    if not np.allclose(t["delay_length_s"][base], DELAY_S, atol=0.01):
        raise ValueError(f"{npz.name}: a kept trial's delay is not {DELAY_S} s")
    unperturbed = base & (codes == 0)
    first_half = np.isclose(t["perturbation_onset_s_inferred"], t["t_delay_start"], atol=1e-6)
    silenced = base & (codes > 1) & first_half
    right_instructed = t["lick_side_instructed"] == "right"
    correct = t["outcome"] == "correct"

    rng = np.random.default_rng([SEED, index])
    pool = np.flatnonzero(unperturbed & correct)
    cd_rows = np.sort(rng.choice(pool, size=round(rep.CD_SHARE * pool.size), replace=False))
    rest = np.setdiff1d(np.flatnonzero(unperturbed | silenced), cd_rows)
    rows = np.concatenate([cd_rows, rest])
    e = rep.window_ends(-DELAY_S, 0.0)
    rates = rep.window_rates(
        s.spike_time_s, s.spike_trial_id, s.spike_unit_index, t["trial_id"][rows],
        n_units=n_units, ends=t["t_go"][rows][:, None] + e[None, :],
    )  # fmt: skip
    last = e - rep.WINDOW_S >= -rep.CD_LAST_S - 1e-9
    n_cd = cd_rows.size
    cd = rep.coding_direction(rates[:, :n_cd], right_instructed[cd_rows], last)
    proj = rep.project(rates[:, n_cd:], cd)

    unp, sil = unperturbed[rest], silenced[rest]
    right, corr = right_instructed[rest], correct[rest]
    lick_right = t["lick_side_actual"][rest] == "right"
    ends = rep.endpoint_medians(proj[unp & corr, -1], right[unp & corr])
    norm = ends.normalise(proj)
    endpoint = norm[:, -1]

    control = rep.selectivity(norm[unp], right[unp])
    recovery: dict[str, Any] = {}
    powers = t["perturbation_power"][rest]
    for power in sorted({float(p) for p in powers[sil] if np.isfinite(p)}):
        mine = sil & np.isclose(powers, power)
        if min(int(np.sum(mine & right)), int(np.sum(mine & ~right))) < 2:
            continue
        sel = rep.selectivity(norm[mine], right[mine])
        recovery[f"{power:g}"] = {
            "trials": int(mine.sum()),
            "seconds": rep.recovery_time(sel, control, e, -DELAY_S + rep.FULL_POWER_S),
        }
    return {
        "session": s.sidecar.session_id,
        "units": n_units,
        "trials_codes_1_to_4": int(behaved.sum()),
        "trials_kept": int(base.sum()),
        "cd_trials": n_cd,
        "unperturbed_correct_projected": {
            "right": int(np.sum(unp & corr & right)), "left": int(np.sum(unp & corr & ~right)),
        },
        "endpoint_medians_raw": {"right": ends.right, "left": ends.left},
        "endpoints": {
            "correct_right": endpoint[unp & corr & right].tolist(),
            "correct_left": endpoint[unp & corr & ~right].tolist(),
            "incorrect_lick_right": endpoint[unp & ~corr & lick_right].tolist(),
            "incorrect_lick_left": endpoint[unp & ~corr & ~lick_right].tolist(),
        },
        "silenced_codes": sorted({float(c) for c in codes[silenced]}),
        "recovery": recovery,
    }  # fmt: skip


def _share_middle(values: list[float]) -> float:
    v = np.asarray(values)
    return float(np.mean((v > 0.25) & (v < 0.75))) if v.size else float("nan")


def summarise(sessions: list[dict[str, Any]]) -> dict[str, Any]:
    correct = [
        x for s in sessions for k in ("correct_right", "correct_left") for x in s["endpoints"][k]
    ]
    hist = {
        key: np.histogram(
            np.clip([x for s in sessions for x in s["endpoints"][key]], HIST[0], HIST[-1] - 1e-9),
            bins=HIST,
        )[0].tolist()
        for key in ("correct_right", "correct_left", "incorrect_lick_right", "incorrect_lick_left")
    }
    by_power: dict[str, Any] = {}
    for power in sorted({p for s in sessions for p in s["recovery"]}, key=float):
        times = [s["recovery"][power]["seconds"] for s in sessions if power in s["recovery"]]
        done = [x for x in times if x is not None]
        mean, sem = rep.bootstrap_sem(np.asarray(done), RESAMPLES, SEED) if done else (None, None)
        by_power[power] = {
            "sessions": len(times), "recovered": len(done), "mean_s": mean, "sem_s": sem,
            "seconds": times,
        }  # fmt: skip
    per_session = [
        float(np.mean(done))
        for s in sessions
        if (done := [v["seconds"] for v in s["recovery"].values() if v["seconds"] is not None])
    ]
    pooled = rep.bootstrap_sem(np.asarray(per_session), RESAMPLES, SEED) if per_session else None
    return {
        "endpoint_histogram_edges": HIST.tolist(),
        "endpoint_histogram": hist,
        "share_correct_endpoints_between_0_25_and_0_75": _share_middle(correct),
        "recovery_by_power": by_power,
        "recovery_sessions_pooled": {"sessions": len(per_session), "mean_sem_s": pooled},
    }


def report(sessions: list[dict[str, Any]], summary: dict[str, Any], commit: str) -> str:
    lines = [
        "# Stage 2: Inagaki's endpoint split and recovery time, reproduced",
        "",
        "Draft for Aarushi. This is pre-lock reproduction (D-105, #120): it uses Inagaki et "
        "al.'s own data and settings, fits no landscape and predicts no outcome. The held-out "
        "lock of `prereg/bio_phase1.md` section 5 is still not implemented. Settings and "
        "choices are in `scripts/bio/reproduce_inagaki.py`, and the source is bioRxiv "
        f"10.1101/203448 v3, Methods. Built at {commit[:7]}.",
        "",
        "## Sessions",
        "",
        "| Session | Units | Trials, codes 1 to 4 | Kept, every unit covers | Direction trials | "
        "Projected correct, right / left | Silenced codes |",
        "|---|---|---|---|---|---|---|",
    ]
    for s in sessions:
        pc = s["unperturbed_correct_projected"]
        codes = ", ".join(f"{c:g}" for c in s["silenced_codes"]) or "none"
        lines.append(
            f"| {s['session']} | {s['units']} | {s['trials_codes_1_to_4']} | {s['trials_kept']} | "
            f"{s['cd_trials']} | {pc['right']} / {pc['left']} | {codes} |"
        )
    edges = summary["endpoint_histogram_edges"]
    hist = summary["endpoint_histogram"]
    lines += [
        "",
        "## The endpoint split",
        "",
        "Endpoints are the normalised projection in the last window before the go cue, with "
        "each session's right median at 1 and left median at 0, for the unperturbed trials not "
        "used to build the direction. Values outside -0.5 to 1.5 are counted in the end bins. "
        f"The share of correct trials' endpoints between 0.25 and 0.75 is "
        f"{summary['share_correct_endpoints_between_0_25_and_0_75']:.3f}.",
        "",
        "| Endpoint bin | Correct, right | Correct, left | Incorrect, licked right | "
        "Incorrect, licked left |",
        "|---|---|---|---|---|",
    ]
    for k in range(len(edges) - 1):
        lines.append(
            f"| {edges[k]:.1f} to {edges[k + 1]:.1f} | {hist['correct_right'][k]} | "
            f"{hist['correct_left'][k]} | {hist['incorrect_lick_right'][k]} | "
            f"{hist['incorrect_lick_left'][k]} |"
        )
    lines += [
        "",
        "## Recovery time",
        "",
        "Selectivity is the mean normalised projection of instructed-right minus instructed-left "
        "trials. Recovery is the centre of the first window starting at or after the end of full "
        "power, 1.4 s before the go cue, whose silenced selectivity reaches 80% of the "
        "unperturbed trials' selectivity at the same time, measured from the end of full power. "
        "A session with no such window by the go cue has not recovered. The s.e.m. is from 1,000 "
        f"bootstrap resamples of sessions. The paper reports {PAPER[0] * 1000:.0f} ± "
        f"{PAPER[1] * 1000:.0f} ms (mean ± s.e.m.).",
        "",
        "| Power (mW) | Sessions | Recovered | Mean (ms) | s.e.m. (ms) |",
        "|---|---|---|---|---|",
    ]
    for power, r in summary["recovery_by_power"].items():
        mean = "none" if r["mean_s"] is None else f"{1000 * r['mean_s']:.0f}"
        sem = "none" if r["sem_s"] is None else f"{1000 * r['sem_s']:.0f}"
        lines.append(f"| {power} | {r['sessions']} | {r['recovered']} | {mean} | {sem} |")
    pooled = summary["recovery_sessions_pooled"]
    if pooled["mean_sem_s"]:
        m, e = pooled["mean_sem_s"]
        lines += [
            "",
            f"Each session's recovery averaged over its powers: {1000 * m:.0f} ± {1000 * e:.0f} ms "
            f"over {pooled['sessions']} sessions.",
        ]
    return "\n".join(lines) + "\n"


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty"):
        print("the tree has uncommitted changes: commit first, so the results name the code")
        return 1
    sessions = []
    for index, npz in enumerate(fixed_delay_sessions()):
        sessions.append(analyse(npz, index))
        print(f"{npz.stem}: kept {sessions[-1]['trials_kept']}", flush=True)
    summary = summarise(sessions)
    OUT.mkdir(parents=True, exist_ok=True)
    result = {"revision": commit, "seed": SEED, "sessions": sessions, "summary": summary}
    (OUT / "inagaki_reproduction.json").write_text(json.dumps(result) + "\n", encoding="utf-8")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(report(sessions, summary, commit), encoding="utf-8")
    print(f"wrote {REPORT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
