"""Write reports/toy/toy_v2_report.md from the v2 toy's stage records (#145).

The records are those of ``scripts/bio/run_toy_v2.py`` in reports/toy/runs/, named toy_v2_{stage}
for the first toy, toy_v2_monotone_{stage} for the monotone toy and toy_v2_realistic_{stage} for
the realistic toy. A stage not yet run says so.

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
SIZES = {"small": "20", "n30": "30", "n40": "40", "standard": "58", "all": "133"}
SIZES_CURVE: list[dict[str, Any]] = []  # the size curve's results, set in main
REVISIONS: set[str] = set()


def read(stem: str) -> dict[str, Any] | None:
    path = RUNS / f"{stem}.json.gz"
    if not path.exists():
        return None
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    REVISIONS.add(str(out.get("revision", "unknown"))[:7])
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


def interval(x: dict[str, Any]) -> str:
    return f"{x['margin']:.1f} ({x['interval'][0]:.1f} to {x['interval'][1]:.1f})"


def mean_sem(values: list[float | None], seed: int = 0) -> str:
    """The mean of the values that exist with its standard error by 1,000 bootstrap resamples,
    and in brackets how many were none."""
    v = np.array([x for x in values if x is not None], dtype=float)
    if v.size == 0:
        return f"none ({len(values)})"
    draws = np.random.default_rng(seed).integers(0, v.size, size=(1000, v.size))
    sem = float(v[draws].mean(axis=1).std(ddof=1))
    return f"{v.mean():.3f} ± {sem:.3f} ({len(values) - v.size})"


def points(p: dict[str, list[float]]) -> str:
    return f"{len(p['both stable'])} stable, {len(p['both unstable'])} unstable"


def section_toys() -> list[str]:
    return [
        "## Three toys",
        "",
        "The first toy is the one the brief describes: v1's landscapes, v1's cue of 1, v1's cells "
        "with 30% bump cells, and each twin's own Chen sigma (D-139). Its two_wells keeps v1's "
        "shape, and two_wells_deepening does not run, since the depth input fitted to Inagaki's "
        "undisturbed selectivity landed on no deepening, which is two_wells itself (T-T20). The "
        "monotone toy is the first with every cell sigmoid or flat, the bump share given to the "
        "sigmoids, built to test whether the decoder's coordinate folding was the cause of the "
        "instrument's false win (D-147). The realistic toy keeps v1's cells and takes the "
        "flat-bottomed, steep-walled two_wells of the brief with a cue of 5 (D-149), the shape "
        "that keeps memory and a real multi-lag sigma, giving up a rising selectivity (T-T29). "
        "Stage 4 runs on the realistic toy.",
        "",
    ]


def section_twins() -> list[str]:
    made, missing = twins.load()
    lines = [
        "## The twins",
        "",
        f"Each toy session is a twin of one Chen session: {len(made)} of "
        f"{len(made) + len(missing)}, {sum(t.standard for t in made)} of them standard-task. Each "
        f"twin takes from its session's rows of the nuisance table and the audit's record the "
        f"median units recording, the undisturbed trials, the silenced trials by site, scaled by "
        f"the share the exclusion rules leave, the split of units between the hemispheres, sigma, "
        f"R and the light's onset, time at full power and ramp (`intention.bio.toy.v2.twins`). No "
        f"processed file of Chen's is read. The two sessions without a twin have no sigma, since "
        f"their multi-lag slope is not positive, and would have no fit under D-123: "
        + " and ".join(sorted(missing))
        + ". One is a standard-task session, so the sizes are 20, 58 and 133 twins, not 20, 59 and "
        "135, the 20 a seeded draw of the 58. R is matched per twin by one knob on the cells, "
        "which raises every baseline rate above one and lowers every tuning depth below it, by "
        "bisection to within 10% of the twin's R.",
        "",
    ]
    rows = [
        [
            "Chen's sessions",
            *[f(np.percentile([t.R for t in made], q)) for q in (5, 25, 50, 75, 95)],
            "",
            "",
            "",
        ]
    ]
    for stem, label in (
        ("toy_v2_calibrate", "first"),
        ("toy_v2_monotone_calibrate", "monotone"),
        ("toy_v2_realistic_calibrate", "realistic"),
    ):
        cal = read(stem)
        if cal is None:
            continue
        mine = [r for r in cal["records"] if r["landscape"] == "two_wells" and r["R"]]
        got = [r["R"] for r in mine]
        ratio = [r["R"] / r["R_target"] for r in mine]
        rows.append(
            [
                f"the {label} toy's two_wells",
                *[f(np.percentile(got, q)) for q in (5, 25, 50, 75, 95)],
                f"{np.median(ratio):.2f}",
                f"{np.median([r['reading']['training'] for r in mine]):.0f}",
                f"{100 * np.median([r['reading']['correct'] for r in mine]):.0f}%",
            ]
        )
    lines += [
        "R by percentile, Chen's sessions against the twins on two_wells, with the median ratio of "
        "reached to target R, the median training trials, Chen's being 97, and the median share of "
        "undisturbed trials correct. The other landscapes reach their targets alike.",
        "",
        *table(
            [
                "",
                "5th",
                "25th",
                "median",
                "75th",
                "95th",
                "reached / target",
                "training",
                "correct, median over twins",
            ],
            rows,
        ),
        "",
    ]
    return lines


def section_pull() -> list[str]:
    lines = [
        "## The pull after blur, a consistency check",
        "",
        f"For a still ball the decoded positions' variance does not change from bin to bin, so k - "
        f"k_blur reduces to sigma^2 / (2 Var z) whatever the landscape, and both real datasets "
        f"match that at the median, Chen 0.217 against 0.154 measured and Inagaki 0.242 against "
        f"0.246 (T-T18, D-139). The check filters no landscape. Chen's middle half is "
        f"{CHEN_MIDDLE[0]} to {CHEN_MIDDLE[1]} per second.",
        "",
    ]
    rows = []
    for stem, label in (("toy_v2_stage2", "first"), ("toy_v2_realistic_stage2", "realistic")):
        s2 = read(stem)
        if s2 is None:
            continue
        for name, p in s2["pull"].items():
            rows.append(
                [
                    label,
                    name,
                    f(p["k_net_median"]),
                    f(p["still_ball_median"]),
                    "yes" if p["inside_chen_middle"] else "no",
                ]
            )
    lines += [
        *table(
            [
                "toy",
                "landscape",
                "k - k_blur, median",
                "sigma^2 / (2 Var z), median",
                "inside Chen's middle half",
            ],
            rows,
        ),
        "",
    ]
    lines += ["single_well's pull lies outside Chen's range on both toys (T-T24).", ""]
    return lines


def section_push() -> list[str]:
    lines = [
        "## The push, from what the papers report",
        "",
        "Under A the light pushes the ball, with a strength set so that the toy's two_wells "
        "reproduces the behaviour the papers state for silenced trials, each number quoted in the "
        "ledger (D-141): Li 2016's 51.4% correct on bilateral trials and 70.3% on one-sided ones "
        "(T-L28), Chen 2021's fall from 83.9% to 77.3% on one-sided trials (T-C17), and the fall "
        "at 0.3 mW in Inagaki 2019's Supplementary Table 2, a mean of 6.80 points over its 18 "
        "sessions (T-I30). Chen states no bilateral percent and no direction of bias, and Inagaki "
        "no one-sided experiment, so nothing is filled. On bilateral trials the push is a pull "
        "toward zero, since Li reports an inconsistent bias, and on one-sided trials a force "
        "toward the lick on the silenced side, the ipsilateral bias Li reports. Where a paper "
        "states a control, the fall from it is applied to the toy's own control. The Li setting "
        "and the Chen setting differ in the one-sided force.",
        "",
    ]
    rows = []
    for stem, label in (("toy_v2_push", "first"), ("toy_v2_realistic_push", "realistic")):
        push = read(stem)
        if push is None:
            continue
        for name, rec in push["fits"].items():
            key = "both" if "both" in rec else "one side"
            r = rec[key]
            strength = f"g = {r['g']:.2f}" if key == "both" else f"f = {r['f']:.2f}"
            rows.append(
                [
                    label,
                    name,
                    f"{rec['control']:.1f}%",
                    f"{r['target']:.1f}%",
                    strength,
                    f"{r['reached']:.1f}%",
                ]
            )
    lines += [*table(["toy", "target", "toy control", "toy target", "fitted", "reached"], rows), ""]
    lines += [
        "The realistic toy's undisturbed trials are 82.9% correct, near the mice's 83.9%, where "
        "the first toy's, with v1's shallow wells and Chen's sigma, are 72.5% (T-T21).",
        "",
    ]
    return lines


def section_behaviour() -> list[str]:
    lines = [
        "## Each landscape's behaviour on silenced trials",
        "",
        "Percent correct from the side the ball ends on, pooled over the 133 twins, under each "
        "setting's push fitted on two_wells. A rival that cannot reproduce the papers' numbers is "
        "itself a result (D-142): cue_driven, whose cue holds the ball's side through the delay, "
        "stays near its control on bilateral trials on both toys, where the mice fell to chance.",
        "",
    ]
    rows = []
    for stem, label in (("toy_v2_stage2", "first"), ("toy_v2_realistic_stage2", "realistic")):
        s2 = read(stem)
        if s2 is None:
            continue
        for b in s2["behaviour"]:
            x = b["behaviour"]
            rows.append(
                [
                    label,
                    b["setting"],
                    b["landscape"],
                    f(x["control"]["correct"]),
                    f(x["both"]["correct"]),
                    f(x["one side"]["correct"]),
                    f(x["ipsilateral"]["correct"]),
                    f(x["contralateral"]["correct"]),
                ]
            )
    return [
        *lines,
        *table(
            [
                "toy",
                "setting",
                "landscape",
                "control",
                "bilateral",
                "one side",
                "ipsilateral",
                "contralateral",
            ],
            rows,
        ),
        "",
    ]


def section_recovery() -> list[str]:
    s2 = read("toy_v2_stage2")
    lines = ["## Recovery under Inagaki's light, A against B", ""]
    if s2 is None:
        return [*lines, "Not run.", ""]
    lines += [
        "On the first toy's 58 standard-task twins under Inagaki's trial, every silenced trial "
        "bilateral, A with the pull fitted to Inagaki's 0.3 mW fall and B with the ball unmoved "
        "(D-140). Recovery is timed from the end of full power to the first 50 ms bin at 80% of "
        "the undisturbed trials' value, signed as the v1 results note reads it, and by magnitude, "
        "averaged and per trial (D-141). Each cell is the mean over twins, its bootstrap standard "
        "error, and in brackets the twins that never recover. The v1 results note gives 0.199 ± "
        "0.067 s at 0.2 mW and 0.265 ± 0.054 s at 0.3 mW on the registered fit half. B alone "
        "reproduces it on two_wells, so the recovery time is a fact about the opsin and the "
        "decoder (T-T19). Magnitude comes back within a bin or two on every landscape and under B, "
        "since the decode under suppression throws positions away from zero, so it is "
        "uninformative (T-T23).",
        "",
    ]
    rows = []
    recs = [r for r in s2["recovery"] if r["kind"] == "inagaki"]
    for name in dict.fromkeys(r["landscape"] for r in recs):
        for v in ("A", "B"):
            mine = [
                r[v]["bilateral"] for r in recs if r["landscape"] == name and "bilateral" in r[v]
            ]
            rows.append(
                [
                    name,
                    v,
                    *[
                        mean_sem([x[k] for x in mine])
                        for k in ("signed", "magnitude", "per_trial_median")
                    ],
                ]
            )
    lines += table(
        [
            "landscape",
            "variant",
            "signed (s)",
            "magnitude, averaged (s)",
            "magnitude, per trial (s)",
        ],
        rows,
    )
    v1 = [r for r in s2["recovery"] if r["kind"] == "v1 g"]
    if v1:
        rows = []
        for v in ("A", "B"):
            mine = [r[v]["bilateral"] for r in v1 if "bilateral" in r[v]]
            wrong = np.mean([r[v]["wrong_side"] for r in v1 if "wrong_side" in r[v]])
            rows.append(
                [
                    v,
                    *[
                        mean_sem([x[k] for x in mine])
                        for k in ("signed", "magnitude", "per_trial_median")
                    ],
                    f"{100 * wrong:.0f}%",
                ]
            )
        lines += [
            "",
            "v1's push of g = 4.7 on every site, re-read per trial on two_wells under Chen's "
            "light. A ball carried to the ridge falls into one well or the other, so signed "
            "selectivity often never returns while trials come back by magnitude.",
            "",
            *table(
                [
                    "variant",
                    "signed (s)",
                    "magnitude, averaged (s)",
                    "magnitude, per trial (s)",
                    "balls ending on the wrong side",
                ],
                rows,
            ),
        ]
    return [*lines, ""]


def section_realism() -> list[str]:
    flat = read("toy_v2_realistic_flat")
    lines = ["## The realistic toy's two_wells", ""]
    if flat is None:
        return [*lines, "Not run.", ""]
    lines += [
        f"A realistic two_wells should give, under Inagaki's trial on the standard-task twins with "
        f"their Chen sigmas, a rising undisturbed selectivity like Inagaki's, kept memory, at "
        f"least {flat['memory_floor']:.1f}% correct, Inagaki's 87.0% less one s.d., and a real "
        f"multi-lag sigma, the ball's within {flat['sigma_band'][0]} to {flat['sigma_band'][1]} of "
        f"the twin's (D-146). With each twin's Chen sigma, v1's quartic wells lose memory and "
        f"their selectivity falls through the delay. Deep quartic wells keep memory but are so "
        f"stiff that the ball's motion decorrelates within one bin. None of 192 flat-bottomed, "
        f"steep-walled shapes gives all three, and no shape tried rises (T-T27 to T-T29). The toy "
        f"gives up the rise (D-149).",
        "",
    ]
    rows = [
        [name, f(r["cue"]), f(r["sse"]), f"{r['correct']:.1f}%", f(r["sigma_ratio"])]
        for name, r in flat["quartic"].items()
    ]
    g = flat["grid"]
    picks = {
        "flat, memory and sigma, the v2 toy's two_wells": next(
            r for r in g if (r["cue"], r["z_in"], r["z_out"], r["h"]) == (5.0, 0.5, 1.4, 1.0)
        ),
        "flat, selectivity and sigma": min(
            (r for r in g if r["sigma_ratio"] and 0.75 <= r["sigma_ratio"] <= 1.25),
            key=lambda r: r["sse"],
        ),
        "flat, least selectivity error": min(g, key=lambda r: r["sse"]),
    }
    rows += [
        [name, f(r["cue"]), f(r["sse"]), f"{r['correct']:.1f}%", f(r["sigma_ratio"])]
        for name, r in picks.items()
    ]
    lines += [*table(["shape", "cue", "selectivity error", "correct", "sigma ratio"], rows), ""]
    return lines


def section_instrument() -> list[str]:
    lines = [
        "## The instrument, as it changed",
        "",
        "The instrument of D-132 fitted one spline drift across sessions on the decoded positions' "
        "pairs and scored it against single_well's -k z and cue_driven's -k (z - c side). On the "
        "first toy it beat single_well on single_well's own data and under B at every w, while on "
        "the true positions of the same twins it did not (T-T22). Entering twins from the sharpest "
        "R up did not remove it, nor did giving every model each session's blur pull.",
        "",
    ]
    c3 = read("toy_v2_check3")
    if c3 is not None:
        rows = [
            [
                r["landscape"],
                ("true, " + r["kind"][0])
                if r["kind"].endswith("true")
                else (
                    "decoded, " + r["kind"] + (", blur given to every model" if r["blur"] else "")
                ),
                interval(r["margins"]["single_well"]),
            ]
            for r in c3["results"]
            if r["setting"] == "Li"
            and r["landscape"] in ("single_well", "two_wells")
            and "margins" in r
        ]
        lines += [
            f"The store over single_well, Li setting, w = {c3['w']}, standard-task twins:",
            "",
            *table(["landscape", "positions", "store over single_well"], rows),
            "",
        ]
    lines += [
        "D-144 replaced it with a grid forward filter on the tuned decode's 401 positions, every "
        "model scored on the same emissions with each session's multi-lag sigma. Fitted on the "
        "decoded pairs, the rivals carried the blur in their parameters and failed everything. "
        "Fitted through the filter, the store still beat single_well on single_well's own data. A "
        "monotone toy failed the same way, and a check without a shape found the decoder's "
        "coordinate monotone but saturating at its edges, not folding as a cubic had suggested "
        "(T-T25, T-T26).",
        "",
    ]
    rows = []
    for stem, label in (
        ("toy_v2_filter_full", "first"),
        ("toy_v2_monotone_filter_full", "monotone"),
    ):
        rec = read(stem)
        if rec is None:
            continue
        for r in rec["results"]:
            if r["setting"] != "Li":
                continue
            rival = "cue_driven" if r["landscape"] == "cue_driven" else "single_well"
            rows.append([label, r["landscape"], r["kind"], rival, interval(r["margins"][rival])])
    lines += [
        "Drift formulas fitted through the filter, Li setting:",
        "",
        *table(["toy", "own data of", "variant", "over", "store's margin"], rows),
        "",
    ]
    lines += [
        "D-148 then compared the number and kind of stable points: all three models B-splines on "
        "the same 10 coefficients, fitted through the filter, the store free, single_well falling, "
        "cue_driven falling on each cue side. A model's effective degrees of freedom are its "
        "distinct coefficient values, and the margin is reported raw and less the store's edf over "
        "the rival's. Against cue_driven that difference is negative, cue_driven's two sides "
        "holding more distinct coefficients than the store's one spline, and the comparison is not "
        "nested. Under D-152, as D-153 and D-155 complete it, the store passes only on both "
        "counts: its penalised margin clear of zero against every rival, and its fit holding two "
        "stable points with one unstable point between, inside the binned range, each stable "
        "point with binned data on both sides. The reason is in the ledger (T-T30): a monotone "
        "change "
        "of coordinate preserves first-passage times exactly and fixed points exactly for the "
        "deterministic motion, and for the diffusion up to Ito's term, largest where the "
        "coordinate bends.",
        "",
    ]
    rows = []
    for stem, label in (("toy_v2_passrule", "first"), ("toy_v2_monotone_passrule", "monotone")):
        rec = read(stem)
        if rec is None:
            continue
        for r in rec["results"]:
            if r["setting"] != "Li":
                continue
            m = r["margins"]
            rival = m["best_rival"]
            rows.append(
                [
                    label,
                    r["landscape"],
                    r["kind"],
                    rival,
                    interval(m[rival]),
                    points(r["fixed_points"]),
                    r["slope_turns"],
                    "yes" if r["store"]["passes"] else "no",
                ]
            )
    lines += [
        "The pass conditions, Li setting, the Chen setting alike: on single_well's and "
        "cue_driven's own data the store must not pass, and on two_wells under A it must (T-T31). "
        "Read against every rival (D-153) no verdict changes (T-T34).",
        "",
        *table(
            [
                "toy",
                "own data of",
                "variant",
                "best rival",
                "penalised margin",
                "store's fit",
                "slope turns",
                "store passes",
            ],
            rows,
        ),
        "",
        "They hold on both toys. On the first toy's single_well data under B the margin alone was "
        "clear of zero while the store's fit held one stable point, which D-152's second count "
        "catches.",
        "",
    ]
    return lines


def section_route_b() -> list[str]:
    rec = read("toy_v2_routeb")
    lines = ["## Route B, the second instrument", ""]
    if rec is None:
        return [*lines, "Not run.", ""]
    lines += [
        "Route B's fitted landscapes on the v1 toy sessions it was fitted on, read at their last "
        "epoch with no new fit, beside D-148's filter fitted on the same trials, each half's "
        "undisturbed drift trials in the last 600 ms, on Route B's own spikes, scored on the other "
        "half (D-150). Each session was rebuilt from its input's seeds with no difference from the "
        "input's true positions (T-T32).",
        "",
    ]
    rows = []
    for r in rec["results"]:
        for h in (0, 1):
            e = r[f"half{h}"]
            filt = e.get("filter")
            rows.append(
                [
                    f"{r['landscape']}, {r['cells']} cells, sigma {r['sigma']:g}, "
                    f"{r['run'].split('/')[-1]}",
                    h,
                    len(r["truth_stable"]),
                    len(e["route_b"]["stable"]),
                    len(filt["fixed_points"]["store"]["both stable"]) if filt else "no sigma",
                ]
            )
    lines += [
        *table(["session", "half", "true stable points", "Route B", "filter's store"], rows),
        "",
        "On single sessions at 10 to 15 cells the two mostly disagree, and at v1's sigma of 0.15 "
        "the filter often finds no multi-lag sigma on one half. They agree on two wells only at "
        "100 cells.",
        "",
    ]
    return lines


def section_stage4(rec: dict[str, Any] | None) -> list[str]:
    lines = ["## Stage 4, the realistic toy at Chen's sizes", ""]
    if rec is None:
        return [*lines, "Not yet run.", ""]
    lines += [
        "D-148's instrument under D-152 on the realistic toy, every landscape under A and B at 20, "
        "58 and 133 twins, each fitted through the filter on its fitting trials and scored on its "
        "score half. B takes no push, so it ran once, in the Li setting, and serves both. Each "
        "margin is the store's over the best rival, less the store's edf over the rival's, with "
        "its 95% interval over 1,000 resamples of twins, and the raw margin over single_well "
        "beside it.",
        "",
    ]
    order = {"small": 0, "standard": 1, "all": 2}
    for setting in dict.fromkeys(r["setting"] for r in rec["results"]):
        rows = []
        mine = [r for r in rec["results"] if r["setting"] == setting]
        for r in sorted(mine, key=lambda r: (r["landscape"], r["kind"], order[r["size"]])):
            m = r["margins"]
            rival = m["best_rival"]
            rows.append(
                [
                    r["landscape"],
                    r["kind"],
                    SIZES[r["size"]],
                    f"{r['trials']:,}",
                    rival,
                    interval(m[rival]),
                    f"{r['raw_margins']['single_well']['margin']:.1f}",
                    points(r["fit"]["fixed_points"]["store"]),
                    r["fit"]["store_slope_turns"],
                    "yes" if r["store"]["passes"] else "no",
                ]
            )
        lines += [
            f"### Setting {setting}",
            "",
            *table(
                [
                    "landscape",
                    "variant",
                    "twins",
                    "scored trials",
                    "best rival",
                    "penalised margin",
                    "raw over single_well",
                    "store's fit",
                    "slope turns",
                    "store passes",
                ],
                rows,
            ),
            "",
        ]
    return lines


def current(stage4: dict[str, Any] | None, rules: dict[str, Any] | None) -> Any:
    """Stage 4's results with each verdict as the rule now reads it, D-153 and D-155, from the
    rules record, and the binned data on each side of the store's stable points."""
    if stage4 is None or rules is None:
        return stage4
    now = {(r["setting"], r["landscape"], r["kind"], r["size"]): r for r in rules["stage4"]}
    out = []
    for r in stage4["results"]:
        key = (r["setting"], r["landscape"], r["kind"], r["size"])
        out.append(
            {
                **r,
                "store": now[key]["store"],
                "sides": now[key]["sides"],
                "before": now[key]["before"],
            }
        )
    return {**stage4, "results": out}


CURVE = (("small", "20"), ("n30", "30"), ("n40", "40"), ("standard", "58"))
CURVE_COLUMNS = (
    ("two_wells", "A", "Li"),
    ("two_wells", "A", "Chen"),
    ("single_well", "A", "Li"),
    ("single_well", "A", "Chen"),
    ("single_well", "B", "Li"),
    ("cue_driven", "A", "Li"),
    ("cue_driven", "A", "Chen"),
)


def curve_rows(stage4: dict[str, Any] | None, sizes: dict[str, Any] | None) -> list[dict[str, Any]]:
    """Every result of the size curve: Stage 4's 20 and 58 twins as the rule now reads them and
    the size curve's 30 and 40."""
    out = (
        []
        if stage4 is None
        else [r for r in stage4["results"] if r["size"] in ("small", "standard")]
    )
    return out + ([] if sizes is None else sizes["results"])


def section_sizes(stage4: dict[str, Any] | None, sizes: dict[str, Any] | None) -> list[str]:
    lines = ["## The size curve", ""]
    if sizes is None:
        return [*lines, "Not yet run.", ""]
    rows_by = {
        (r["landscape"], r["kind"], r["setting"], r["size"]): r for r in curve_rows(stage4, sizes)
    }
    lines += [
        "Where the controls start holding (D-154): two_wells under A and the controls, "
        "single_well's own data under A and under B and cue_driven's under A, at 20, 30 and 40 "
        "twins, nested in the 58 standard-task twins, the 30 and 40 being the 20 and a seeded "
        "order of the rest. Each cell says whether the store passes under the rule as D-153 and "
        "D-155 complete it, with the lower bound of its penalised margin over the rival nearest "
        "zero. On two_wells it must pass, and on a control it must not.",
        "",
    ]
    rows = []
    for size, label in CURVE:
        row: list[Any] = [label]
        holds = {"Li": True, "Chen": True}
        for name, kind, setting in CURVE_COLUMNS:
            r = rows_by.get((name, kind, setting, size))
            if r is None:
                row.append("not run")
                continue
            m = r["margins"]
            low = min(m[x]["interval"][0] for x in ("single_well", "cue_driven") if x in m)
            row.append(f"{'passes' if r['store']['passes'] else 'no'} ({low:.1f})")
            if name != "two_wells" and r["store"]["passes"]:
                for st in ("Li", "Chen") if kind == "B" else (setting,):
                    holds[st] = False
        row += ["yes" if holds["Li"] else "no", "yes" if holds["Chen"] else "no"]
        rows.append(row)
    header = [
        "twins",
        *[f"{n} {k}, {st}" for n, k, st in CURVE_COLUMNS],
        "every control holds, Li",
        "every control holds, Chen",
    ]
    return [*lines, *table(header, rows), ""]


def section_take(rec: dict[str, Any] | None) -> list[str]:
    lines = [
        "## What v2 can take from this",
        "",
        "The weight w of undisturbed pairs. With the spline fitted through the filter, w has no "
        "role and is dropped, the fitting trials' recovery phases and undisturbed bins entering "
        "the likelihood at full weight (D-145).",
        "",
        "The reading error above which a session stays out. The entry rule on R is replaced by the "
        "measurement model, so there is no entry R (D-144). On decoded positions, entering twins "
        "from the sharpest R up did not remove the old instrument's false win, and the filter "
        "models each bin's measurement directly.",
        "",
    ]
    if rec is None:
        return [
            *lines,
            "The expected margin, the minimum pooled count and the yes or no wait for Stage 4.",
            "",
        ]
    res = rec["results"]

    def find(setting: str, name: str, kind: str, size: str) -> dict[str, Any] | None:
        return next(
            (
                r
                for r in res
                if (r["setting"], r["landscape"], r["kind"], r["size"])
                == (setting, name, kind, size)
            ),
            None,
        )

    order = ("small", "n30", "n40", "standard", "all")
    res = res + list(SIZES_CURVE)

    def controls(setting: str, size: str) -> list[dict[str, Any] | None]:
        """single_well's own data under A and under B, B taken from the Li setting, which serves
        both, and cue_driven's under A."""
        return [
            find(setting, "single_well", "A", size),
            find("Li", "single_well", "B", size),
            find(setting, "cue_driven", "A", size),
        ]

    def held(setting: str, size: str) -> bool:
        return all(c is not None and not c["store"]["passes"] for c in controls(setting, size))

    for setting in dict.fromkeys(r["setting"] for r in res):
        main = find(setting, "two_wells", "A", "standard")
        if main is None:
            continue
        found = {size: find(setting, "two_wells", "A", size) for size in order}
        rows = {z: r for z, r in found.items() if r is not None}
        alone = next((r for z, r in rows.items() if r["store"]["passes"]), None)
        both = next((r for z, r in rows.items() if r["store"]["passes"] and held(setting, z)), None)
        m = main["margins"]
        failed = [
            f"{c['landscape']} under {c['kind']} at {SIZES[c['size']]} twins"
            for z in order
            for c in controls(setting, z)
            if c and c["store"]["passes"]
        ]
        lines += [
            f"In the {setting} setting, the expected margin at 58 twins is "
            f"{interval(m[m['best_rival']])} over {m['best_rival']}, the best rival, on "
            f"{main['trials']:,} scored trials, and "
            f"{interval(m['single_well'])} over single_well.",
            "",
            "The minimum pooled count, read as the smallest size at which the store passes on "
            "two_wells under A and fails on every control, single_well's own data under A and "
            "under B and cue_driven's: "
            + (
                f"{SIZES[both['size']]} twins, {both['trials']:,} scored trials on two_wells"
                if both
                else "not reached"
            )
            + ". Read on two_wells alone it would be "
            + (
                f"{SIZES[alone['size']]} twins, {alone['trials']:,} scored trials"
                if alone
                else "not reached"
            )
            + (", but the store also passes on " + " and ".join(failed) + "." if failed else "."),
            "",
            "Whether the instrument separates two_wells from single_well under Chen's nuisance "
            "properties, at 58 twins: "
            + ("yes" if main["store"]["passes"] and held(setting, "standard") else "no")
            + f". The store {'passes' if main['store']['passes'] else 'does not pass'} on "
            "two_wells under A, and on single_well's own data under A and under B and on "
            f"cue_driven's it {'does not pass' if held(setting, 'standard') else 'passes'}.",
            "",
        ]
    barrier = [r for r in res if r["landscape"] == "slope_barrier" and r["size"] == "standard"]
    still = any(r["store"]["passes"] for r in barrier)
    sides = (
        ""
        if not barrier or "sides" not in barrier[0]
        else " ".join(
            f"The stable point at {x['stable']:.2f} has {x['bins_below']} populated bins below it "
            f"and {x['bins_above']} above."
            for x in barrier[0]["sides"]
        )
    )
    lines += [
        "Two landscapes beyond the pass conditions. slope_barrier's truth is one interior stable "
        "point with a ridge and a wall the drift pushes into, and the store's fit reads the wall "
        "bowl as a second well. Under D-155, which asks each stable point for binned data on both "
        "sides, slope_barrier at 58 twins "
        + ("still passes" if still else "no longer passes")
        + f" (Li setting, under A). {sides} The decoded positions spread past the true wall by "
        "their reading error, so the wall bowl has data on both sides in the decoded coordinate. "
        + (
            "It is a landscape the instrument cannot exclude, and it stands in v2's known limits."
            if still
            else ""
        )
        + " On line, flat between -0.8 and +0.8, the store's margin is clear but its fit holds "
        "three stable points and two unstable ones, so it fails the second count.",
        "",
    ]
    return lines


def section_limits() -> list[str]:
    return [
        "## Known limits",
        "",
        "- Nothing here is a result about mice, and nothing is fitted on Chen.",
        "- slope_barrier, one interior stable point with a ridge and a wall the drift pushes "
        "into, is a landscape the instrument cannot exclude. The store's fit reads the wall bowl "
        "as a second well, and since reading error spreads the decoded positions past the wall, "
        "the bowl has binned data on both sides (D-155, T-T36).",
        "- There is no rising selectivity through the delay, beside v1's no ramp: no shape tried "
        "gives Inagaki's rise together with kept memory and a real multi-lag sigma (T-T29).",
        "- The cells carry no non-selective ramp, there is no sequential activity, and spikes are "
        "independent given the ball's position, so there is no correlated noise, as in v1.",
        "- Every toy cell records every trial, while Chen's units record spans of trials.",
        "- The recovery number the toy is read against is Inagaki's, since Chen's has not been "
        "measured.",
        "- The light's timing is each twin's as rule C6 read it on Chen, with no measurement "
        "noise.",
        "- The push's one-sided strength is the same for both hemispheres, since no paper states "
        "them apart, and its direction is Li 2016's.",
        "- The decoder's coordinate is monotone but saturates at its edges. Fixed points survive a "
        "monotone change of coordinate exactly only for the deterministic motion, and for the "
        "diffusion up to Ito's term (T-T30).",
        "- Margin in position units depends on the coordinate, while lifetime does not (D-151).",
        "- The store holds single_well as a special case but not cue_driven, so the comparison "
        "with cue_driven is not nested and its edf difference is negative.",
        "- Twins whose decoded multi-lag slope is not positive have no sigma and drop out, as "
        "under D-123, more often on stiff landscapes.",
        "",
    ]


def main() -> int:
    stage4 = current(read("toy_v2_realistic_stage4f"), read("toy_v2_realistic_rules"))
    sizes = read("toy_v2_realistic_sizecurve")
    SIZES_CURVE.extend([] if sizes is None else sizes["results"])
    body = [
        *section_toys(),
        *section_twins(),
        *section_pull(),
        *section_push(),
        *section_behaviour(),
        *section_recovery(),
        *section_realism(),
        *section_instrument(),
        *section_route_b(),
        *section_stage4(stage4),
        *section_sizes(stage4, sizes),
        *section_take(stage4),
        *section_limits(),
    ]
    lines = [
        "# The v2 toy",
        "",
        "Nothing in this report is a result about mice. It describes a simulated brain built to "
        "Chen's measured properties and tests on it the instrument v2 will use. Nothing here is "
        "fitted on Chen.",
        "",
        "Built by `scripts/bio/build_toy_v2_report.py` from the records of "
        "`scripts/bio/run_toy_v2.py` in `reports/toy/runs/toy_v2_*.json.gz`, run at "
        + ", ".join(sorted(REVISIONS))
        + " (#145, #147). The decisions are D-139 to D-156 and the ledger's entries T-T18 to "
        "T-T36, "
        "T-L28, T-I30 and T-C17.",
        "",
        *body,
    ]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
