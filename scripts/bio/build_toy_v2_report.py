"""Write reports/toy/toy_v2_report.md from the v2 toy's stage records (#145).

uv run python scripts/bio/build_toy_v2_report.py
"""

from __future__ import annotations

import gzip
import json
import sys
from typing import Any

import numpy as np

from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy.v2 import twins

RUNS = REPO_ROOT / "reports" / "toy" / "runs"
OUT = REPO_ROOT / "reports" / "toy" / "toy_v2_report.md"
CHEN_MIDDLE = (-0.106, 0.372)
CHEN_PULL = 0.162
PAPERS = {"bilateral": ("Li 2016", 51.4), "one side Li": ("Li 2016", 70.3),
          "one side Chen": ("Chen 2021", "6.6 below control")}  # fmt: skip
NAMES = {"standard": "58 standard-task twins", "all": "all 133 twins", "small": "20 twins"}


def read(stage: str) -> dict[str, Any] | None:
    path = RUNS / f"toy_v2_{stage}.json.gz"
    if not path.exists():
        return None
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def f(x: Any, digits: int = 3) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "none"
    if isinstance(x, (int, np.integer)):
        return str(x)
    return f"{x:.{digits}g}"


def table(header: list[str], rows: list[list[Any]]) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return out + ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]


def pct(values: list[float], q: float) -> float:
    return float(np.percentile(values, q))


def mean_sem(values: list[float | None], seed: int = 0) -> tuple[str, int]:
    """The mean of the values that exist and its standard error by 1,000 bootstrap resamples,
    as the v1 results note gives the recovery endpoint, and how many were None."""
    v = np.array([x for x in values if x is not None], dtype=float)
    if v.size == 0:
        return "none", len(values)
    draws = np.random.default_rng(seed).integers(0, v.size, size=(1000, v.size))
    sem = float(v[draws].mean(axis=1).std(ddof=1))
    return f"{v.mean():.3f} ± {sem:.3f}", len(values) - v.size


def section_twins(cal: dict[str, Any] | None) -> list[str]:
    made, missing = twins.load()
    lines = [
        "## The twins against Chen",
        "",
        f"One toy twin per Chen session: {len(made)} of {len(made) + len(missing)}, "
        f"{sum(t.standard for t in made)} of them standard-task. The two without a twin have no "
        "sigma, since their multi-lag slope is not positive, and would have no fit under D-123: "
        + ", ".join(f"{k}" for k in sorted(missing))
        + ". One of them is a standard-task session, so the primary size is 58 twins, not 59. "
        "Each twin takes from its session the median units recording, the undisturbed trials, "
        "the silenced trials by site scaled by the share the exclusion rules leave, the split of "
        "units between hemispheres, sigma, R and the light's onset, time at full power and ramp "
        "(`intention.bio.toy.v2.twins`). The 20 twins of the smallest size are a seeded draw of "
        "the 58.",
        "",
    ]
    if cal is None:
        return [*lines, "Stage 1 has not run.", ""]
    rows = []
    target = [t.R for t in made]
    rows.append(["Chen, the twins' targets", *[f(pct(target, q)) for q in (5, 25, 50, 75, 95)],
                 "", ""])  # fmt: skip
    for name in sorted({r["landscape"] for r in cal["records"]}):
        mine = [r for r in cal["records"] if r["landscape"] == name]
        got = [r["R"] for r in mine if r["R"]]
        ratio = [r["R"] / r["R_target"] for r in mine if r["R"]]
        rows.append([f"toy {name}", *[f(pct(got, q)) for q in (5, 25, 50, 75, 95)],
                     f"{np.median(ratio):.2f} ({pct(ratio, 25):.2f} to {pct(ratio, 75):.2f})",
                     str(sum(1 for r in mine if not r["R"]))])  # fmt: skip
    lines += [
        "R by percentile, Chen's sessions against the toy's twins on each landscape, with the "
        "ratio of reached to target R, median and middle half, and the twins whose knob found no "
        "usable R. The knob scales every baseline rate when above one and every tuning depth when "
        "below, chosen by bisection to within 10% of the target or the nearest of ten tries.",
        "",
        *table(["", "5th", "25th", "median", "75th", "95th", "reached / target", "no R"], rows),
        "",
    ]
    two = [r for r in cal["records"] if r["landscape"] == "two_wells" and r["reading"]]
    lines += [
        "On two_wells the twins' training trials have a median of "
        f"{np.median([r['reading']['training'] for r in two]):.0f} against Chen's "
        f"{np.median([r['chen_training'] for r in two]):.0f}, and their undisturbed trials are "
        f"{100 * np.median([r['reading']['correct'] for r in two]):.0f}% correct at the median, "
        "since each twin's ball moves with its Chen sigma (T-T21).",
        "",
    ]
    return lines


def section_pull(s2: dict[str, Any] | None) -> list[str]:
    lines = [
        "## The pull after blur, a consistency check",
        "",
        "For a still ball the decoded positions' variance does not change from bin to bin, so "
        "k - k_blur reduces to sigma^2 / (2 Var z) whatever the landscape (T-T18, D-139). Both "
        "real datasets match it at the median, Chen 0.217 against 0.154 measured and Inagaki "
        "0.242 against 0.246. The toy's twins carry Chen's sigma and R, so the check asks only "
        "whether the toy is consistent with Chen. It filters no landscape. Chen's pooled median "
        f"is {CHEN_PULL} per second and its middle half {CHEN_MIDDLE[0]} to {CHEN_MIDDLE[1]}.",
        "",
    ]
    if s2 is None:
        return [*lines, "Stage 2 has not run.", ""]
    rows = [
        [
            name,
            f(p["k_net_median"]),
            f"{f(p['k_net_quartiles'][0])} to {f(p['k_net_quartiles'][1])}",
            f(p["still_ball_median"]),
            "yes" if p["inside_chen_middle"] else "no",
        ]
        for name, p in s2["pull"].items()
    ]
    return [
        *lines,
        *table(
            [
                "landscape",
                "k - k_blur, median",
                "middle half",
                "sigma^2 / (2 Var z), median",
                "inside Chen's middle half",
            ],
            rows,
        ),
        "",
    ]


def section_push(push: dict[str, Any] | None) -> list[str]:
    lines = [
        "## The push, from what the papers report",
        "",
        "Under A the light pushes the ball, and its strength is set from the behaviour the "
        "papers state for silenced trials, quoted in the ledger (D-141). On bilateral trials the "
        "push is a pull toward zero, since Li 2016 reports that bilateral silencing biased the "
        "mice inconsistently. On one-sided trials it is a constant force toward the lick on the "
        "silenced side, the ipsilateral bias Li 2016 reports, the same for either hemisphere, "
        "since no paper states them apart. A target with a stated control is matched as the fall "
        "from control, applied to the toy's own control, and otherwise as the percent correct.",
        "",
    ]
    if push is None:
        return [*lines, "The push has not been fitted.", ""]
    rows = []
    for name, rec in push["fits"].items():
        key = "both" if "both" in rec else "one side"
        r = rec[key]
        t = push["targets"][name]
        stated = f"{t['correct']:.1f}%" + ("" if t["control"] is None else
                                          f" against a control of {t['control']:.1f}%")  # fmt: skip
        strength = f"pull g = {r['g']:.3f}" if key == "both" else f"force f = {r['f']:.3f}"
        rows.append([name, t["ledger"], stated, f"{rec['control']:.1f}%", f"{r['target']:.1f}%",
                     strength, f"{r['reached']:.1f}%"])  # fmt: skip
    lines += table(["target", "ledger", "the paper states", "toy control", "toy target",
                    "fitted", "reached"], rows)  # fmt: skip
    lines += [
        "",
        "Two settings follow, since the papers disagree on one-sided silencing. Both take the "
        "bilateral pull from Li 2016, the only stated bilateral percent under this light. The Li "
        "setting takes Li's one-sided force and the Chen setting Chen's. The Inagaki pull serves "
        "only the recovery check under Inagaki's light, which is bilateral.",
        "",
    ]
    return lines


def section_behaviour(s2: dict[str, Any] | None) -> list[str]:
    lines = ["## Each landscape's behaviour on silenced trials", ""]
    if s2 is None:
        return [*lines, "Stage 2 has not run.", ""]
    lines += [
        "Percent correct from the side the ball ends on, pooled over the 133 twins, under each "
        "setting's push fitted on two_wells. A rival that cannot reproduce the papers' numbers "
        "under the push two_wells needs is itself a result (D-142). The papers state 51.4% on "
        "bilateral trials (Li), and on one-sided trials 70.3% (Li) or 6.6 points below control "
        "(Chen).",
        "",
    ]
    rows = []
    for b in s2["behaviour"]:
        x = b["behaviour"]
        drop = x["control"]["correct"] - x["one side"]["correct"]
        rows.append([b["setting"], b["landscape"], f(x["control"]["correct"]),
                     f(x["both"]["correct"]), f(x["one side"]["correct"]), f(drop),
                     f(x["ipsilateral"]["correct"]), f(x["contralateral"]["correct"])])  # fmt: skip
    return [
        *lines,
        *table(
            [
                "setting",
                "landscape",
                "control",
                "bilateral",
                "one side",
                "one-side fall",
                "ipsilateral",
                "contralateral",
            ],
            rows,
        ),
        "",
    ]


def section_recovery(s2: dict[str, Any] | None) -> list[str]:
    lines = ["## Recovery under Inagaki's light, A against B", ""]
    if s2 is None:
        return [*lines, "Stage 2 has not run.", ""]
    lines += [
        "On the 58 standard-task twins with Inagaki's trial, a 2 s delay and the light from its "
        "start at full power for 0.6 s with a 0.4 s ramp, every silenced trial bilateral, A with "
        "the pull fitted to Inagaki's 0.3 mW trials (T-I30) and B with the ball unmoved. Recovery "
        "is timed from the end of full power to the first 50 ms bin at 80% of the undisturbed "
        "trials' value, read signed as the v1 results note does, by magnitude averaged over "
        "trials, and by magnitude per trial (D-141). Each cell is the mean over twins with its "
        "standard error by bootstrap, and in brackets the twins that never recover. The v1 "
        "results note gives Inagaki 0.199 ± 0.067 s at 0.2 mW and 0.265 ± 0.054 s at 0.3 mW on "
        "the registered fit half, 0.166 ± 0.039 s and 0.283 ± 0.060 s on the score half.",
        "",
    ]
    rows = []
    recs = [r for r in s2["recovery"] if r["kind"] == "inagaki"]
    for name in dict.fromkeys(r["landscape"] for r in recs):
        for v in ("A", "B"):
            mine = [r[v]["bilateral"] for r in recs if r["landscape"] == name and "bilateral" in
                    r[v]]  # fmt: skip
            cells = []
            for key in ("signed", "magnitude", "per_trial_median"):
                m, missing = mean_sem([x[key] for x in mine])
                cells.append(f"{m} ({missing})")
            never = np.mean([x["per_trial_never"] for x in mine])
            rows.append([name, v, *cells, f"{100 * never:.0f}%"])
    lines += table(["landscape", "variant", "signed (s)", "magnitude, averaged (s)",
                    "magnitude, per trial median (s)", "trials never back"], rows)  # fmt: skip
    v1 = [r for r in s2["recovery"] if r["kind"] == "v1 g"]
    if v1:
        lines += ["", "### v1's push of g = 4.7, re-read per trial", "",
                  "two_wells on the 58 standard-task twins under Chen's light with v1's pull of "
                  "4.7 on every site, the push behind the probe where signed selectivity never "
                  "returned. Bilateral trials, read the three ways.", ""]  # fmt: skip
        rows = []
        for v in ("A", "B"):
            mine = [r[v]["bilateral"] for r in v1 if "bilateral" in r[v]]
            cells = []
            for key in ("signed", "magnitude", "per_trial_median"):
                m, missing = mean_sem([x[key] for x in mine])
                cells.append(f"{m} ({missing})")
            never = np.mean([x["per_trial_never"] for x in mine])
            rows.append([v, *cells, f"{100 * never:.0f}%"])
        lines += table(["variant", "signed (s)", "magnitude, averaged (s)",
                        "magnitude, per trial median (s)", "trials never back"], rows)  # fmt: skip
    return [*lines, ""]


def _margin(m: dict[str, Any], rival: str) -> str:
    x = m[rival]
    return f"{x['margin']:.1f} ({x['interval'][0]:.1f} to {x['interval'][1]:.1f})"


def section_w(s3: dict[str, Any] | None) -> list[str]:
    lines = ["## The weight w of undisturbed pairs", ""]
    if s3 is None:
        return [*lines, "Stage 3 has not run.", ""]
    lines += [
        "The shared fit on the 58 standard-task twins at each weight, decoded positions. Each "
        "margin is the pooled held-out path log-likelihood of the store less the rival's, over "
        "single_well less the store's effective degrees of freedom paid once, with its 95% "
        "interval over 1,000 resamples of twins (D-132, D-133). The weight is fixed where the "
        "two_wells margin over single_well under A is largest with B's margin nearest zero.",
        "",
    ]
    rows = []
    for r in s3["results"]:
        if "margins" not in r:
            rows.append([r["setting"], r["landscape"], r["kind"], r["w"], "failed", "", "", ""])
            continue
        m = r["margins"]
        rows.append([r["setting"], r["landscape"], r["kind"], r["w"], _margin(m, "single_well"),
                     _margin(m, "cue_driven"), f(m["likelihood_ratio_single_well"], 4),
                     f(m["penalty"])])  # fmt: skip
    lines += table(["setting", "landscape", "variant", "w", "over single_well",
                    "over cue_driven", "likelihood ratio", "penalty"], rows)  # fmt: skip
    choices = [
        f"in the {s} setting the largest A margin is at w = {c['largest A margin']} and B's "
        f"margin is nearest zero at w = {c['B margin nearest zero']}"
        for s, c in s3["choice"].items()
    ]
    lines += ["", "By setting, " + ", and ".join(choices) + ".", ""]
    return lines


def section_path(s4: dict[str, Any] | None) -> list[str]:
    lines = ["## The path test at Chen's sizes", ""]
    if s4 is None:
        return [*lines, "Stage 4 has not run.", ""]
    lines += [
        f"At w = {s4['w']}, every landscape under A and B, on decoded positions and on the true "
        "positions as the ceiling, at 20, 58 and 133 twins. single_well and any rival that fails "
        "a check are carried as the control where the store should not win (D-142).",
        "",
    ]
    for setting in dict.fromkeys(r["setting"] for r in s4["results"]):
        lines += [f"### Setting {setting}", ""]
        rows = []
        for r in s4["results"]:
            if r["setting"] != setting:
                continue
            if "margins" not in r:
                rows.append([r["landscape"], r["kind"], NAMES[r["size"]], "failed", "", "", ""])
                continue
            m = r["margins"]
            rows.append([r["landscape"], r["kind"], f"{NAMES[r['size']]}, {m['trials']} trials",
                         _margin(m, "single_well"), _margin(m, "cue_driven"),
                         f(m["likelihood_ratio_single_well"], 4), f(m["penalty"])])  # fmt: skip
        lines += [*table(["landscape", "positions", "twins", "over single_well",
                          "over cue_driven", "likelihood ratio", "penalty"], rows), ""]  # fmt: skip
    return lines


def section_entry(s4: dict[str, Any] | None) -> list[str]:
    lines = ["## The entry curve by R", ""]
    if s4 is None:
        return [*lines, "Stage 4 has not run.", ""]
    lines += [
        "two_wells, twins entering from the sharpest R up, the shared fit refitted at each count "
        "from 5 on (D-136). The entry R is the R of the twin whose entry gives the best rival's "
        "highest lower bound. Every fifth count is shown with the last.",
        "",
    ]
    for e in s4["entry"]:
        lines += [f"### {e['setting']}, {e['kind']}, {NAMES[e['size']]}", ""]
        curve = e["curve"]
        shown = [c for i, c in enumerate(curve) if i % 5 == 0 or i == len(curve) - 1]
        rows = [[c["sessions"], f(c["R"]), c.get("trials"), c["best_rival"],
                 _margin(c, c["best_rival"]) if c.get("best_rival") else c["failure"]]
                for c in shown]  # fmt: skip
        entry = e["entry"]
        lines += [*table(["twins", "R of the last", "scored trials", "best rival", "margin"],
                         rows), "",
                  "Entry R: " + ("none" if entry is None else
                                 f"{f(entry['R'])}, at {entry['sessions']} twins, lower bound "
                                 f"{entry['lower_bound']:.1f}") + ".", ""]  # fmt: skip
    return lines


def section_record(s4: dict[str, Any] | None) -> list[str]:
    lines = ["## For the record: the per-session ridge count and k over k_blur", ""]
    if s4 is None:
        return [*lines, "Stage 4 has not run.", ""]
    lines += ["v1's per-session A-plus fit on each standard-task twin under A, reported once and "
              "used for nothing, as #137 found both uninformative.", ""]  # fmt: skip
    rows = []
    for key, recs in s4["ridges"].items():
        ok = [r for r in recs if "ratio" in r]
        rows.append([key, f"{sum(r['ridge_inside'] for r in ok)} of {len(ok)}",
                     f(float(np.median([r["ratio"] for r in ok]))) if ok else "none",
                     len(recs) - len(ok)])  # fmt: skip
    return [*lines, *table(["setting and landscape", "ridge inside", "k / k_blur, median",
                            "failed"], rows), ""]  # fmt: skip


def main() -> int:
    cal, push, s2, s3, s4 = (read(s) for s in ("calibrate", "push", "stage2", "stage3",
                                               "stage4"))  # fmt: skip
    revisions = sorted({r["revision"][:7] for r in (cal, push, s2, s3, s4) if r})
    lines = [
        "# The v2 toy",
        "",
        "Nothing in this report is a result about mice. It describes a simulated brain built to "
        "Chen's measured properties and tests the instrument v2 will use, the shared-landscape "
        "fit of D-132, on it. Nothing here is fitted on Chen.",
        "",
        "Built by `scripts/bio/build_toy_v2_report.py` from the records of "
        "`scripts/bio/run_toy_v2.py` in `reports/toy/runs/toy_v2_*.json.gz`, run at "
        + ", ".join(revisions)
        + " (#145).",
        "",
        *section_twins(cal),
        *section_pull(s2),
        *section_push(push),
        *section_behaviour(s2),
        *section_recovery(s2),
        *section_w(s3),
        *section_path(s4),
        *section_entry(s4),
        *section_record(s4),
    ]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
