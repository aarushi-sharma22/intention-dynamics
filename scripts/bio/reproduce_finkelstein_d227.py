"""D-227: Finkelstein 2021 reproduced with the authors' own method on our loaded data (D-222's
rule): no per-trial decode, no filter and no held-out outcome.

The method is the preprint's (bioRxiv 10.1101/2019.12.14.876425 v1, read on 30 October 2026
through the fetch tool), quoted in the note this writes. Per ALM session, every unit the file
holds:

- Spike rates relative to the go cue, each neuron's baseline subtracted, its mean rate over the 1 s
  before the sample on correct lick-left trials without photostimulation.
- The choice mode: the mean rate of lick-right outcomes less lick-left outcomes over the delay's
  last 0.2 s, from four categories of equal size, correct left and error right for lick-left,
  correct right and error left for lick-right, or, with fewer than 10 trials in the smallest,
  lick-left and lick-right outcomes matched, normalised by its norm. Built from plain trials alone,
  since every distractor trial's outcome is locked.
- Projections of the baseline-subtracted rates, smoothed by a causal 0.5 s boxcar in 0.1 s steps,
  each session's divided by the largest value its correct lick-right trajectory reaches before the
  go cue.
- The distractor's impact on the choice mode: the trial-averaged projection of each distractor
  trial type, aligned to the distractor's onset, less the projection on control correct lick-left
  trials, for 0.8 s from the onset, by onset.

Distractor trials are grouped by onset, pulse and instructed side, and read whatever their outcome.
Beside the authors' quantities, D-224's reading: each instructed side's position along the choice
mode as a share of the choice separation, 0 at the control correct lick-left trajectory and 1 at
the lick-right one at the same time, at the pulse's end, 0.8 s after the onset and at the go cue,
pooled as the sum over sessions of the differences over the sum of the separations. The behavioural
flip rate by onset is S5's one-session table, the only distractor outcomes read (D-172, D-192).

Writes reports/bio/finkelstein_reproduction_d227.md and its run file.

    uv run python scripts/bio/reproduce_finkelstein_d227.py
"""

from __future__ import annotations

import gzip
import json
import re
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reproduce_chen_d225 import counts, spike_index

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT

OUT = REPO_ROOT / "reports" / "bio"
SEED, RESAMPLES = 20261030, 1000
DELAY_S, SAMPLE_FROM_GO = 2.0, 2.85
STEP, BOX, CM_W = 0.1, 0.5, 0.2
ENDS = np.round(np.arange(-4.0, 0.0 + 1e-9, STEP), 3)  # boxcar ends, seconds from the go cue
ONSET_OF = {"3.8": "presample", "1.6": "early", "0.8": "late"}
TOKEN = re.compile(r"^([lr])_-(\d\.\d)(Full|Mini)$")
PULSE_S = 0.4
S5 = "sub-353936_ses-20170617"
#: S5's lick-left trials with a response and no early lick ending in a right lick, by onset, as the
#: scout counted them (`docs/bio/scouting_finkelstein2021.md`, D-172, D-192).
S5_TABLE = {"none": (19, 51), "presample": (56, 58), "early": (35, 55), "late": (25, 63)}
POP = "Methods, Population dynamics in neural activity space"
QUOTES = (
    (POP, "Choice mode was defined as a n × 1 "  # noqa: RUF001
     "vector of trial-averaged spike rate differences of n neurons"),
    (POP, "averaged within a 0.2 s window at "
     "the end of the Delay epoch, before the Go cue"),
    (POP, "Specifically, we used 4 categories of "
     "trials (correct left and error right trials"),
    (POP, "both resulting in lick-left "
     "outcome;"),
    (POP, "correct right and error left trials"),
    (POP, "both resulting in lick-right "
     "outcome), with the same number of trials in each category."),
    (POP, "If a session did not have at least "
     "10 trials in the smallest category (including trials with distractors), we matched the "
     "number of trials with left and right outcome, irrespective if they came from correct or "
     "error trials."),
    (POP, "was normalized by its ℓ2 norm, "  # noqa: RUF001
     "resulting in a vector of weights (one weight per neuron)"),
    ("Methods, Population-average spike rate and selectivity", "Baseline activity was defined as "
     "the trial-averaged activity computed on correct lick-left trials"),
    ("Methods, Population-average spike rate and selectivity", "without photostimulation, averaged "
     "over the 1 s window preceding the sample epoch"),
    ("Methods", "Spike rates were computed in 5 ms time bins, with spike-time in each trial "
     "defined "
     "relative to the Go cue."),
    ("Methods", "The projections to each mode were smoothed with a causal sliding boxcar window of "
     "length 0.5 s with 0.1 s steps."),
    ("Methods", "the resulting averaged projection was normalized to its maximum value reached at "
     "any time before the Go cue on lick-right correct trials."),
    ("Methods, Distractor impact on Choice mode", "We aligned the trajectories to distractor onset "
     "and subtracted the projection on control correct trials (lick-left trials without "
     "distractors)."),
    ("Methods, Distractor impact on Choice mode", "This was done separately for trials with "
     "distractors delivered during early-delay or late-delay."),
    ("Methods, Distractor impact on Choice mode", "We limited this analysis to 0.8 s from "
     "distractor onset"),
    ("Methods, Behavioral data analysis", "we calculated, for each session, the change in "
     "proportion of lick-right responses on trials with stimulus or distractors relative to "
     "control trials"),
    ("Figure 2 legend, E and F", "Session-averaged neural activity of left ALM projected on "
     "Stimulus (E, all trials) and Choice (F, correct trials only) modes in response to vS1 "
     "photostimulation."),
    ("Results, Figure 2A", "Distractors during sample or early delay significantly increased "
     "lick-right responses compared to no-stimulus trials."),
    ("Results, Figure 2B", "strong early-delay distractors often resulted in a right lick, while "
     "late-delay distractors did not affect behavior"),
    ("Results, Figure 2F", "distractors delivered during delay did not initiate lick-right "
     "trajectories in ALM"),
    ("Methods", "distractor-trained mice with strong distractors (n = 4 mice, 67 sessions)"),
)  # fmt: skip


def choice_mode(
    rate: np.ndarray, cats: list[np.ndarray], rng: np.random.Generator
) -> tuple[np.ndarray, str] | str:
    """The unit choice mode from the four plain categories, correct left, error right, correct
    right and error left, of equal size, or lick-left and lick-right outcomes matched when the
    smallest has fewer than 10 trials."""
    smallest = min(c.size for c in cats)
    if smallest >= 10:
        pick = [rng.choice(c, smallest, replace=False) for c in cats]
        lick_left, lick_right = np.concatenate(pick[:2]), np.concatenate(pick[2:])
        rule = "four categories"
    else:
        left_all, right_all = np.concatenate(cats[:2]), np.concatenate(cats[2:])
        m = min(left_all.size, right_all.size)
        lick_left = rng.choice(left_all, m, replace=False)
        lick_right = rng.choice(right_all, m, replace=False)
        rule = "outcomes matched"
    cm = rate[:, lick_right].mean(axis=1) - rate[:, lick_left].mean(axis=1)
    norm = float(np.linalg.norm(cm))
    if norm == 0:
        return "choice mode of zero length"
    return cm / norm, rule


def analyse(path: str) -> dict[str, Any]:
    s = read_session(Path(path))
    sid = s.sidecar.session_id
    out: dict[str, Any] = {"session": sid}
    if not lock.in_alm(s):
        return out | {"failure": "not ALM"}
    t = s.trials
    ok = (np.isfinite(t["t_go"]) & np.isin(t["lick_side_instructed"], ["left", "right"])
          & (np.abs(t["delay_length_s"] - DELAY_S) <= 0.01))  # fmt: skip
    labels = t["perturbation_label_raw"].astype(str)
    right = t["lick_side_instructed"] == "right"
    plain = ok & (labels == "") & np.isin(t["outcome"], ["correct", "incorrect"])
    correct = t["outcome"] == "correct"
    group = np.full(len(t), "", dtype=object)
    for i in np.flatnonzero(ok & (labels != "")):
        m = TOKEN.match(labels[i])
        if m and m.group(2) in ONSET_OF:
            group[i] = f"{ONSET_OF[m.group(2)]}|{m.group(3)}|{'right' if right[i] else 'left'}"
    if np.any(np.isin(t["outcome"][group != ""], ["correct", "incorrect"])):
        raise RuntimeError(f"{sid}: a distractor trial's outcome is readable")
    rows = np.flatnonzero(plain | (group != ""))
    units = np.arange(len(s.units))
    index = spike_index(s)
    base_rate = counts(s, index, rows=rows, units=units, e=np.array([-SAMPLE_FROM_GO]),
                       width=1.0)[:, :, 0]  # fmt: skip
    cm_rate = counts(s, index, rows=rows, units=units, e=np.array([0.0]), width=CM_W)[:, :, 0]
    cm_rate = cm_rate / CM_W
    box = counts(s, index, rows=rows, units=units, e=ENDS, width=BOX) / BOX
    p, k, r, g = plain[rows], correct[rows], right[rows], group[rows]
    cl, cr = p & k & ~r, p & k & r
    er, el = p & ~k & r, p & ~k & ~r  # error right licks left, error left licks right
    if min(cl.sum(), cr.sum()) < 5:
        return out | {"failure": "fewer than 5 correct plain trials a side"}
    baseline = base_rate[:, cl].mean(axis=1)
    rng = np.random.default_rng([SEED, zlib.crc32(sid.encode())])
    got = choice_mode(cm_rate, [np.flatnonzero(x) for x in (cl, er, cr, el)], rng)
    if isinstance(got, str):
        return out | {"failure": got}
    cm, rule = got
    proj = np.einsum("utw,u->tw", box - baseline[:, None, None], cm)
    scale = float(proj[cr].mean(axis=0).max())
    if scale <= 0:
        return out | {"failure": "correct lick-right trajectory never rises above baseline"}
    proj = proj / scale
    traj = {
        "control|left": proj[cl].mean(axis=0).tolist(),
        "control|right": proj[cr].mean(axis=0).tolist(),
    }
    n = {"control|left": int(cl.sum()), "control|right": int(cr.sum())}
    for side, m in (("left", p & ~r), ("right", p & r)):
        traj[f"plain|{side}"] = proj[m].mean(axis=0).tolist()
        n[f"plain|{side}"] = int(m.sum())
    for name in sorted({x for x in g if x}):
        mine = g == name
        traj[name] = proj[mine].mean(axis=0).tolist()
        n[name] = int(mine.sum())
    hemi = sorted({str(h) for h in s.units["hemisphere"]})
    return out | {"failure": "", "hemisphere": "+".join(hemi), "units": int(units.size),
                  "rule": rule, "traj": traj, "n": n}  # fmt: skip


def _ratio(num: np.ndarray, den: np.ndarray, rng: np.random.Generator) -> dict[str, Any]:
    keep = np.isfinite(num) & np.isfinite(den)
    num, den = num[keep], den[keep]
    if not num.size:
        return {"value": float("nan"), "interval": [float("nan")] * 2, "n": 0}
    draws = rng.integers(0, num.size, size=(RESAMPLES, num.size))
    lo, hi = np.percentile(num[draws].sum(axis=1) / den[draws].sum(axis=1), [2.5, 97.5])
    return {"value": float(num.sum() / den.sum()), "interval": [float(lo), float(hi)],
            "n": int(num.size)}  # fmt: skip


def _mean(x: list[np.ndarray], rng: np.random.Generator) -> dict[str, Any]:
    a = np.array(x)
    draws = rng.integers(0, a.shape[0], size=(RESAMPLES, a.shape[0]))
    boot = a[draws].mean(axis=1)
    return {"value": a.mean(axis=0).tolist(), "low": np.percentile(boot, 2.5, axis=0).tolist(),
            "high": np.percentile(boot, 97.5, axis=0).tolist(), "n": int(a.shape[0])}  # fmt: skip


ONSET_S = {"presample": -3.8, "early": -1.6, "late": -0.8}


def col(t: float) -> int:
    return int(np.argmin(np.abs(ENDS - t)))


def separations(ok: list[dict[str, Any]]) -> dict[str, dict[str, float]]:
    """The mean separation of the plain lick-right and lick-left trajectories, per hemisphere."""
    out: dict[str, dict[str, float]] = {}
    marks = (("early pulse end", -1.2), ("late pulse end", -0.4), ("go cue", 0.0))
    for scope in ("all", "left", "right"):
        mine = [g for g in ok if scope == "all" or g["hemisphere"] == scope]
        out[scope] = {
            when: float(np.mean([g["traj"]["plain|right"][col(t_)]
                                 - g["traj"]["plain|left"][col(t_)] for g in mine]))
            for when, t_ in marks
        }  # fmt: skip
    return out


def summarise(sessions: list[dict[str, Any]]) -> dict[str, Any]:
    rng = np.random.default_rng(SEED)
    ok = [g for g in sessions if g.get("failure") == ""]
    out: dict[str, Any] = {"sessions": len(ok), "hemispheres": {}, "rules": {}}
    for g in ok:
        out["hemispheres"][g["hemisphere"]] = out["hemispheres"].get(g["hemisphere"], 0) + 1
        out["rules"][g["rule"]] = out["rules"].get(g["rule"], 0) + 1
    impact, shares = {}, {}
    for scope in ("all", "left", "right"):
        mine = [g for g in ok if scope == "all" or g["hemisphere"] == scope]
        for onset, at in ONSET_S.items():
            for pulse in ("Full", "Mini", "both"):
                # the authors' impact: lick-left distractor trials less control correct lick-left
                curves, keyed = [], []
                for g in mine:
                    names = [f"{onset}|{q}|left" for q in (("Full", "Mini") if pulse == "both"
                                                           else (pulse,))]  # fmt: skip
                    have = [x for x in names if g["n"].get(x, 0) >= 5]
                    if not have:
                        continue
                    m = np.mean([g["traj"][x] for x in have], axis=0)
                    c = np.array(g["traj"]["control|left"])
                    span = [col(at + d) for d in np.arange(0, 0.8 + 1e-9, STEP)]
                    curves.append((m - c)[span])
                    keyed.append(g)
                if curves:
                    impact[f"{scope}|{onset}|{pulse}"] = _mean(curves, rng)
                # D-224's reading, each instructed side as a share of the choice separation
                for side in ("left", "right"):
                    for when, t_ in (
                        ("pulse end", at + PULSE_S),
                        ("0.8 s", at + 0.8),
                        ("go cue", 0.0),
                    ):
                        num, den = [], []
                        for g in mine:
                            names = [f"{onset}|{q}|{side}" for q in (("Full", "Mini")
                                     if pulse == "both" else (pulse,))]  # fmt: skip
                            have = [x for x in names if g["n"].get(x, 0) >= 5]
                            if not have:
                                continue
                            j = col(min(t_, 0.0))
                            m = float(np.mean([g["traj"][x][j] for x in have]))
                            cl, cr = g["traj"]["plain|left"][j], g["traj"]["plain|right"][j]
                            num.append(m - cl)
                            den.append(cr - cl)
                        if num:
                            shares[f"{scope}|{onset}|{pulse}|{side}|{when}"] = _ratio(
                                np.array(num), np.array(den), rng)  # fmt: skip
    out["impact"], out["shares"] = impact, shares
    out["separation"] = separations(ok)
    return out


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    paths = [str(p) for p in sorted((PROCESSED_ROOT / "finkelstein2021").glob("*.npz"))]
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(analyse, paths))
    summary = summarise(got)
    record = {"commit": commit, "ends": ENDS.tolist(), "summary": summary,
              "sessions": [{k: v for k, v in g.items() if k != "traj"}
                           | ({"traj": {k: [round(x, 4) for x in v] for k, v in g["traj"].items()}}
                              if "traj" in g else {}) for g in got]}  # fmt: skip
    with gzip.open(OUT / "runs" / "finkelstein_reproduction_d227.json.gz", "wt",
                   encoding="utf-8") as fh:  # fmt: skip
        fh.write(json.dumps(record) + "\n")
    write_note(commit, summary)
    return 0


def _v(x: dict[str, Any], f: str = "+.2f") -> str:
    if not x["n"]:
        return "none"
    return f"{x['value']:{f}} ({x['interval'][0]:{f}} to {x['interval'][1]:{f}})"


def write_note(commit: str, r: dict[str, Any]) -> None:
    sh = r["shares"]
    behaviour = []
    base = S5_TABLE["none"][0] / S5_TABLE["none"][1]
    for onset in ("presample", "early", "late"):
        k, n = S5_TABLE[onset]
        change = 100 * (k / n - base)
        behaviour.append(f"| {onset} | {k} of {n}, {100 * k / n:.0f}% | {change:+.0f} "
                         "points |")  # fmt: skip
    lines = [
        "# D-227: Finkelstein 2021 reproduced with the authors' method",
        "",
        f"Built by `scripts/bio/reproduce_finkelstein_d227.py` at {commit[:7]}, on our loaded "
        f"data, {r['sessions']} ALM sessions with a choice mode, by recorded hemisphere "
        f"{r['hemispheres']}, the choice mode by {r['rules']}. Spikes only, with no per-trial "
        "decode, no filter and no held-out outcome: every distractor trial's outcome reads locked "
        "and none is read, and the behaviour is S5's one-session table. Intervals are 95% over "
        "1,000 resamples of sessions.",
        "",
        "## The method, in the authors' words",
        "",
        "From bioRxiv 10.1101/2019.12.14.876425 v1, read on 30 October 2026 through the fetch "
        "tool, "
        "since its published version's Methods are behind a paywall and Europe PMC returned an "
        "error. Each line is one passage, verbatim.",
        "",
        *[f'- {where}: "{text}"' for where, text in QUOTES],
        "",
        "## Differences from the authors' method",
        "",
        "- The choice mode is built from plain trials alone, where the authors' four categories "
        "include distractor trials, whose outcomes the lock holds.",
        "- Distractor trials are grouped by onset, pulse and instructed side whatever their "
        "outcome, so they are not split into correct and switching trials as Figure 2F splits "
        "them, and the trajectories of Figure 2F, correct trials only, cannot be drawn for them.",
        "- Every unit the file holds enters, of every quality, and every ALM session of either "
        "hemisphere, where Figure 2E and F show left ALM. The preprint's unit criteria were not "
        "read.",
        "- Rates are counted in the 0.5 s boxcar directly, which equals averaging 5 ms bins over "
        "it, and the baseline is each neuron's rate over the 1 s before the sample's start, 2.85 s "
        "before the go cue (T-F02).",
        "- Only trials with the 2 s delay within 0.01 s enter (T-F05).",
        "- The behavioural flip rate is S5's alone, by Aarushi's answer, since every other "
        "distractor outcome is locked (D-172, D-188, D-192).",
        "",
        "## Behaviour by onset, against Figure 2B",
        "",
        'The paper states no number by onset in its text: "strong early-delay distractors often '
        "resulted in a right lick, while late-delay distractors did not affect behavior\". S5's "
        f"lick-left trials, with {S5_TABLE['none'][0]} of {S5_TABLE['none'][1]} right licks "
        "without "
        "a distractor:",
        "",
        "| onset | right licks | change from no distractor |",
        "|---|---|---|",
        *behaviour,
        "",
        "## The distractor's impact on the choice mode, the authors' measure",
        "",
        "Lick-left distractor trials less control correct lick-left trials, in units of the "
        "correct lick-right trajectory's largest value before the go cue, from the onset in 0.1 s "
        "steps of the 0.5 s causal boxcar, Full and Mini pooled. Left ALM, as Figure 2F shows, "
        "then every session. Each value at the onset already holds the 0.5 s before it.",
        "",
        "| sessions | onset | "
        + " | ".join(f"+{d:.1f} s" for d in np.arange(0, 0.8 + 1e-9, STEP))
        + " |",
        "|---|---|" + "---|" * 9,
        *[
            f"| {scope} | {onset} | "
            + " | ".join(f"{v:+.2f}" for v in r["impact"][f"{scope}|{onset}|both"]["value"])
            + " |"
            for scope in ("left", "all")
            for onset in ONSET_S
            if f"{scope}|{onset}|both" in r["impact"]
        ],
        "",
        "## Collapse point and pull along the choice mode, D-224's reading",
        "",
        "Each instructed side's position as a share of the choice separation, 0 at the plain "
        "lick-left trials' trajectory and 1 at the plain lick-right trials', correct and incorrect "
        "alike as the distractor trials are, so that both sides of the comparison hold their "
        "errors, as the Inagaki and Chen reproductions read it (D-222, D-225). The presample pulse "
        "ends before the sample, when the plain trials have no choice separation yet, so its share "
        "there is not defined. Left ALM leads, as the authors' Figure 2 does. In right ALM a few "
        "sessions' units are small, since each session's are set by its own correct lick-right "
        "trajectory's largest value before the go cue and in S5 and some others that value is "
        "small, so their positions run large and the pooled shares follow them, and right ALM and "
        "the pool of every session stand only as sensitivities. The mean separation, in the "
        "authors' units:",
        "",
        "| sessions | n | at the early pulse's end | at the late pulse's end | at the go cue |",
        "|---|---|---|---|---|",
        *[
            f"| {scope} | {r['sessions'] if scope == 'all' else r['hemispheres'].get(scope, 0)} | "
            + " | ".join(
                f"{r['separation'][scope][w]:.2f}"
                for w in ("early pulse end", "late pulse end", "go cue")
            )
            + " |"
            for scope in ("left", "right", "all")
        ],
        "",
        *[
            line
            for scope in ("left", "right", "all")
            for pulse, name in (("both", "Full and Mini"), ("Full", "Full pulses alone"))
            for line in (
                f"{scope} ALM sessions, {name}:" if scope != "all" else f"Every session, {name}:",
                "",
                "| onset | instructed | at the pulse's end | 0.8 s after onset | at the go cue |",
                "|---|---|---|---|---|",
                *[
                    f"| {onset} | {side} | "
                    + (
                        "not defined | not defined | "
                        if onset == "presample"
                        else f"{_v(sh[f'{scope}|{onset}|{pulse}|{side}|pulse end'])} | "
                        f"{_v(sh[f'{scope}|{onset}|{pulse}|{side}|0.8 s'])} | "
                    )
                    + f"{_v(sh[f'{scope}|{onset}|{pulse}|{side}|go cue'])} |"
                    for onset in ONSET_S
                    for side in ("left", "right")
                    if f"{scope}|{onset}|{pulse}|{side}|go cue" in sh
                ],
                "",
            )
        ],
    ]
    (OUT / "finkelstein_reproduction_d227.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[40:]))


if __name__ == "__main__":
    sys.exit(main())
