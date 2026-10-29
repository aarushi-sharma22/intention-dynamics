"""Build the results note of the Inagaki held-out scoring (D-131, #128).

Reads reports/bio/inagaki_fit/runs/score.json.gz, the stage 7 run's fit.json.gz for the
registered secondary outcomes and blur_check.json.gz for Amendment 2's table, and writes
reports/bio/inagaki_fit/results_note.md. The first paragraph states the primary result as
sections 7 and 9 define pass and fail, and the second sets Amendment 2's check beside it in the
words Aarushi chose before scoring. Everything after is stated as found.

    uv run python scripts/bio/build_inagaki_results_note.py
"""

from __future__ import annotations

import gzip
import json
from typing import Any

import numpy as np

from intention.bio.data.registry import REPO_ROOT
from intention.bio.fit import exploratory, secondary
from intention.bio.reproduction.inagaki import bootstrap_sem
from intention.bio.toy.simulate import SILENCED_CLASSES

OUT = REPO_ROOT / "reports" / "bio" / "inagaki_fit"
MODELS = ("store", "single_well", "cue_driven")
MINIMUM = 250
SEED = 20261022


def _load(name: str) -> Any:
    with gzip.open(OUT / "runs" / name, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def _f(x: float | None, digits: int = 1) -> str:
    return "none" if x is None else f"{x:,.{digits}f}"


def _table(header: list[str], rows: list[list[Any]]) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return out + ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]


def _sem(values: list[float], seed: int) -> tuple[float, float]:
    if len(values) < 2:
        return float("nan"), float("nan")
    return bootstrap_sem(np.asarray(values, dtype=float), 1000, seed)


def build() -> str:
    run = _load("score.json.gz")
    fit_run = _load("fit.json.gz")
    blur = _load("blur_check.json.gz")
    sessions = run["sessions"]
    m = run["margins"]
    sw, cue = m["single_well"], m["cue_driven"]
    trials = sum(s["path"]["trials"] for s in sessions)
    pairs = sum(s["path"]["pairs"] for s in sessions)
    lost = run["excluded"]
    best = m["best_rival"]
    side = {"above zero": "wholly above zero", "below zero": "wholly below zero",
            "across zero": "across zero"}[m["interval_side"]]  # fmt: skip
    verdict = "passes" if m["verdict"] == "pass" else "fails"
    first = (
        f"The store {verdict} the primary test (section 7, If the store fails, and section 9, "
        f"as ruled before scoring, D-131). Scored on {trials} held-out silenced trials in "
        f"{len(sessions)} sessions, {pairs:,} transitions, its pooled path log-likelihood exceeds "
        f"single_well's by {_f(m['likelihood_ratio_single_well'])}, against a nested penalty, the "
        f"store spline's effective degrees of freedom summed over sessions, of {_f(m['penalty'])}, "
        f"so its margin over single_well is {_f(sw['margin'])}, 95% interval "
        f"{_f(sw['interval'][0])} to {_f(sw['interval'][1])} from {m['resamples']:,} bootstrap "
        "resamples of sessions. Its "
        f"margin over cue_driven is {_f(cue['margin'])}, interval {_f(cue['interval'][0])} to "
        f"{_f(cue['interval'][1])}. The best rival is {best}, whose margin's interval lies {side}, "
        "and the store passes only when that interval lies wholly above zero. "
        + " and ".join(x["session"] for x in lost)
        + f", which have no sigma, are left out with their {sum(x['score half'] for x in lost)} "
        "score-half trials (D-123)."
    )
    ratios = [r["ratio"] for r in blur["sessions"]]
    low = min(blur["sessions"], key=lambda r: r["ratio"])
    high = max(blur["sessions"], key=lambda r: r["ratio"])
    second = (
        "Amendment 2's check stands beside it. Over the same "
        f"{len(blur['sessions'])} sessions, the ratio of single_well's fitted k to the pull that "
        f"reading blur alone gives, k / k_blur, runs from {min(ratios):.3g} to {max(ratios):.3g}, "
        f"median {np.median(ratios):.3g}, and k and k_blur correlate at {blur['pearson']:.3f}. "
        f"{low['session']} at {low['ratio']:.3g} and {high['session']} at {high['ratio']:.3g} lie "
        "furthest from 1. In the preregistration's words, a ratio near 1 means the fitted drift "
        "is what blur alone would produce. The primary result on Inagaki is therefore a result "
        "about the instrument at this reading quality and not about the landscape."
    )

    primary = _table(
        ["comparison", "pooled margin", "95% interval", "note"],
        [
            ["store over single_well", _f(sw["margin"]),
             f"{_f(sw['interval'][0])} to {_f(sw['interval'][1])}",
             f"likelihood ratio {_f(m['likelihood_ratio_single_well'])} less penalty "
             f"{_f(m['penalty'])}"],
            ["store over cue_driven", _f(cue["margin"]),
             f"{_f(cue['interval'][0])} to {_f(cue['interval'][1])}", "no penalty"],
        ],
    )  # fmt: skip
    conditions = _table(
        ["condition", "scored trials", "transitions", *MODELS, "store less single_well",
         "store less cue_driven", "against the minimum on its own"],
        [
            [f"alm_both {p} mW", c["trials"], f"{c['pairs']:,}",
             *[_f(c[k]) for k in MODELS], _f(c["store"] - c["single_well"]),
             _f(c["store"] - c["cue_driven"]),
             "below the minimum" if c["trials"] < MINIMUM else "at or above it"]
            for p, c in sorted(run["conditions"].items())
        ],
    )  # fmt: skip
    contributions = _table(
        ["session", "scored trials", "transitions", *MODELS, "edf",
         "margin over single_well", "margin over cue_driven"],
        [
            [s["session"], s["path"]["trials"], s["path"]["pairs"],
             *[_f(s["path"][k]) for k in MODELS], _f(s["path"]["edf"], 2),
             _f(s["path"]["store"] - s["path"]["single_well"] - s["path"]["edf"]),
             _f(s["path"]["store"] - s["path"]["cue_driven"])]
            for s in sorted(sessions,
                            key=lambda s: s["path"]["store"] - s["path"]["single_well"]
                            - s["path"]["edf"])
        ],
    )  # fmt: skip
    blur_table = _table(
        ["session", "R", "Var(z)", "k_blur", "k", "k / k_blur"],
        [[r["session"], f"{r['R']:.3g}", f"{r['var_z']:.3g}", f"{r['k_blur']:.3g}",
          f"{r['k']:.3g}", f"{r['ratio']:.3g}"] for r in blur["sessions"]],
    )  # fmt: skip

    # switching
    sws = [s["switching"] for s in sessions]
    observed = [o for x in sws for o in x["observed"]]
    power = np.concatenate([x["power"] for x in sws])
    switched = np.array(observed) == "switch"
    switch_rows = []
    for model in MODELS:
        p = np.concatenate([x[model]["p"] for x in sws])
        switch_rows.append([model, _f(sum(x[model]["log_likelihood"] for x in sws)),
                            f"{p.mean():.3f}"])  # fmt: skip
    per_power = []
    for q in sorted({float(v) for v in power}):
        k = np.isclose(power, q)
        means = [np.concatenate([x[mm]["p"] for x in sws])[k].mean() for mm in MODELS]
        per_power.append([f"{q:g} mW", int(k.sum()), f"{switched[k].mean():.3f}",
                          *[f"{v:.3f}" for v in means]])  # fmt: skip
    confusions = []
    for model in MODELS:
        conf = np.sum([x[model]["confusion"] for x in sws], axis=0)
        confusions += [f"{model}:", "", *_table(
            ["observed", *[f"predicted {c}" for c in SILENCED_CLASSES]],
            [[c, *conf[i].tolist()] for i, c in enumerate(SILENCED_CLASSES)
             if c in ("recover", "switch")],
        ), ""]  # fmt: skip

    # bimodality
    registered = [x for s in fit_run["sessions"] if "secondary" in s
                  for k in ("right", "left") for x in s["secondary"]["endpoints"][k]]  # fmt: skip
    held = [x for s in sessions for k in ("right", "left") for x in s["endpoints"][k]]

    # funnelling on the score half
    funnel_rows = [
        [s["session"], side_name, f["trials"], f"{f['slope']:.3g}",
         *[f"{f['predicted_rate'][mm]:.3g}" for mm in MODELS]]
        for s in sessions for side_name in ("right", "left")
        if (f := s["funnelling"].get(side_name)) is not None
    ]  # fmt: skip
    negative = sum(float(r[3]) < 0 for r in funnel_rows)

    # recovery, registered fit half and score half
    rec_rows = []
    for j, level in enumerate(("0.2", "0.3")):
        reg = [s["secondary"]["recovery"].get(level, {}).get("seconds")
               for s in fit_run["sessions"] if "secondary" in s]  # fmt: skip
        new = [s["recovery"].get(level, {}).get("seconds") for s in sessions]
        for label, values in (("fit half, registered", reg), ("score half", new)):
            found = [v for v in values if v is not None]
            mean, sem = _sem(found, SEED + j)
            rec_rows.append([f"{level} mW", label, len(values), len(found),
                             f"{mean:.3f}", f"{sem:.3f}"])  # fmt: skip

    no_response = sum(x["no_response"] for x in sws)
    lines = [
        "# Inagaki fit: the held-out result",
        "",
        first,
        "",
        second,
        "",
        "## How it was scored",
        "",
        f"Run once at commit {run['commit'][:7]}, started {run['started']}, by "
        "`scripts/bio/score_inagaki.py` through `intention.bio.fit.scoring`, after Aarushi wrote "
        "score in chat. The held-out list's SHA-256 read at scoring matched section 5. Each "
        "session was refitted exactly as the stage 7 run fitted it, and its score half decoded "
        "with its own tuning curves, rescaling and filter. Before scoring Aarushi ruled the "
        "reading of section 9, the margin over single_well being the likelihood ratio less the "
        "summed effective degrees of freedom and a pass needing the interval wholly above zero, "
        "and the observed class of switching, switch when the lick lies on the other side of "
        "zero from the trial's decoded position at light onset, with no-response trials left "
        "out (D-131).",
        "",
        "## The primary outcome",
        "",
        *primary,
        "",
        "Each condition, the sum of the path log-likelihoods over the scored sessions. The "
        "penalty belongs to each session's spline and is not split by condition.",
        "",
        *conditions,
        "",
        "Each session's contribution, ordered by its margin over single_well.",
        "",
        *contributions,
        "",
        "## Amendment 2's check",
        "",
        *blur_table,
        "",
        "## Secondary outcomes",
        "",
        "### Switching",
        "",
        f"{len(observed)} scored trials, {observed.count('switch')} observed as switch and "
        f"{observed.count('recover')} as recover, with {no_response} no-response trials left "
        "out. The binary log-likelihood of switch against not switch, summed over sessions, and "
        "the mean predicted switch probability:",
        "",
        *_table(["model", "log-likelihood", "mean predicted switch"], switch_rows),
        "",
        "Per power, the observed switch fraction and each model's mean predicted switch "
        "probability:",
        "",
        *_table(["power", "trials", "observed", *MODELS], per_power),
        "",
        "Four-class confusion, observed against predicted. A lick shows recover or switch only.",
        "",
        *confusions,
        "### Bimodality",
        "",
        f"Registered, on the undisturbed correct drift trials: {len(registered)} endpoints, a "
        f"share of {secondary.middle_share(registered):.3f} between 0.25 and 0.75. On the score "
        "half's correct silenced trials, normalised by each session's undisturbed medians: "
        f"{len(held)} endpoints, a share of {secondary.middle_share(held):.3f}.",
        "",
        "### Funnelling",
        "",
        "On the score half, per session and instructed side, the slope of the across-trial "
        "variance against time within the decision-3 window and each model's predicted rate at "
        f"the window's first bin. {negative} of the {len(funnel_rows)} slopes are negative. The "
        "registered table on the undisturbed trials and the fit half is in `fit_note.md`.",
        "",
        *_table(["session", "side", "trials", "observed slope", *MODELS], funnel_rows),
        "",
        "### The recovery endpoint",
        "",
        "From the end of full power to the centre of the first 50 ms bin whose selectivity "
        "reaches 80% of the undisturbed drift trials', the mean over sessions and its standard "
        "error from 1,000 bootstrap resamples. A session is read when it holds two trials a side "
        "at that power. The registered version reads the fit half (section 7, Amendment 1, item "
        "16), and the score half is set beside it.",
        "",
        *_table(
            [
                "power",
                "set",
                "sessions with the power",
                "sessions that recover",
                "mean (s)",
                "s.e.m. (s)",
            ],
            rec_rows,
        ),
        "",
        *exploratory.delay_prediction_lines(
            "## Exploratory: a prediction from Chen's lifetime on the random-delay sessions"
        ),
    ]
    text = "\n".join(lines)
    (OUT / "results_note.md").write_text(text, encoding="utf-8")
    return text


if __name__ == "__main__":
    build()
    print(f"wrote {(OUT / 'results_note.md').relative_to(REPO_ROOT)}")
