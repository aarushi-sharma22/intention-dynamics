"""Build the stage note of the v2 Chen fit from its run file, with one figure, the three shapes'
fitted drifts (#159).

Reads reports/bio/chen_fit/runs/chen_fit.json.gz and writes reports/bio/chen_fit/fit_note.md, with
the figure under reports/bio/chen_fit/figures/. Every number comes from the run file. The note
reports the fit per session and pooled and does not read it against the law, which waits for the
held-out score after the v2 preregistration is tagged (D-158). A redrawn figure is committed only
after Aarushi has seen it (D-37).

    uv run python scripts/bio/build_chen_fit_note.py
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import splev

from intention.bio.data.registry import REPO_ROOT
from intention.bio.fit import chen
from intention.bio.toy.routes import filtered

OUT = REPO_ROOT / "reports" / "bio" / "chen_fit"
RUN = OUT / "runs" / "chen_fit.json.gz"
INK, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
SERIES = ("#2a78d6", "#eb6834", "#1baf7a")  # palette slots 1 to 3, as the toy report


def _fmt(x: Any, digits: int = 3) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "none"
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, float):
        return f"{x:.{digits}g}"
    if isinstance(x, list | tuple):
        return ", ".join(_fmt(v, digits) for v in x) if x else "none"
    return str(x)


def _table(header: list[str], rows: list[list[Any]]) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(_fmt(c) for c in row) + " |" for row in rows]
    return out


def _curve(beta: list[float], lo: float, hi: float, z: np.ndarray) -> np.ndarray:
    out: np.ndarray = np.asarray(splev(z, filtered.spline_tck(np.asarray(beta), lo, hi)))
    return out


def _axes_style(ax: Any) -> None:
    ax.set_facecolor(SURFACE)
    ax.grid(color=GRID, lw=0.5)
    ax.tick_params(colors=MUTED, labelsize=7)
    for spine in ax.spines.values():
        spine.set_color(GRID)
    ax.axhline(0, color=MUTED, lw=0.8)


def drift_figure(run: dict[str, Any], path: Path) -> None:
    """Two panels, each on its own axis. Left, the three shapes' drifts fitted through the
    filter over the fitted range, with the store's stable and unstable points. Right, the binned
    drift of the decoded recovery pairs, the shared fit at w = 0 that set the range."""
    pooled = run["pooled"]
    lo, hi = pooled["range"]
    coef = pooled["shapes"]["coefficients"]
    z = np.linspace(lo, hi, 400)
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.0, 4.0))
    fig.patch.set_facecolor(SURFACE)
    for ax in (left, right):
        _axes_style(ax)
        ax.set_xlabel("position, training trials end at -1 and +1", color=INK, fontsize=8)
        ax.set_ylabel("drift per second", color=INK, fontsize=8)
    curves = {"store": _curve(coef["store"], lo, hi, z)}
    left.plot(z, curves["store"], color=SERIES[0], lw=1.8, label="store")
    curves["single_well"] = _curve(coef["single_well"], lo, hi, z)
    left.plot(z, curves["single_well"], color=SERIES[1], lw=1.4, label="single_well")
    for key, ls, name in (
        ("cue_driven right", "-", "right cue"),
        ("cue_driven left", "--", "left cue"),
    ):
        curves[key] = _curve(coef[key], lo, hi, z)
        left.plot(z, curves[key], color=SERIES[2], lw=1.1, ls=ls, label=f"cue_driven, {name}")
    points = pooled["shapes"]["fixed_points"]["store"]
    left.plot(
        points["both stable"],
        [0] * len(points["both stable"]),
        "o",
        ms=6,
        color=INK,
        label="store, stable point",
    )
    left.plot(
        points["both unstable"],
        [0] * len(points["both unstable"]),
        "o",
        ms=6,
        mfc=SURFACE,
        mec=INK,
        label="store, unstable point",
    )
    reach = max(float(np.abs(c).max()) for c in curves.values()) * 1.15
    left.set_ylim(-reach, reach)
    left.legend(frameon=False, fontsize=6.5, labelcolor=INK, loc="best")
    left.set_title("Fitted through the filter, the three shapes", fontsize=8, color=INK)
    bins = pooled["bins"]
    right.plot(bins["centres"], bins["drift"], "o", ms=3.5, color=MUTED)
    right.set_title("Binned drift of the decoded recovery pairs, w = 0", fontsize=8, color=INK)
    fig.suptitle(
        f"Chen fit, {pooled['sessions']} sessions, commit {run['commit'][:7]}",
        fontsize=9,
        color=INK,
    )
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


POINT_NAMES = {
    "both stable": "stable",
    "both unstable": "unstable",
    "right stable": "right cue, stable",
    "right unstable": "right cue, unstable",
    "left stable": "left cue, stable",
    "left unstable": "left cue, unstable",
}


def _points(p: dict[str, list[float]]) -> list[list[Any]]:
    return [[POINT_NAMES.get(k, k), p[k]] for k in sorted(p)]


def main() -> int:
    with gzip.open(RUN, "rt", encoding="utf-8") as fh:
        run = json.load(fh)
    sessions = run["sessions"]
    fitted = [s for s in sessions if not s["failure"]]
    failed = [s for s in sessions if s["failure"]]
    pooled = run["pooled"]
    lines = [
        "# Chen fit, the stages that read no outcome: the status before scoring",
        "",
        f"Run at commit {run['commit'][:7]} under D-132 to D-156 in the order of D-158 (#159), "
        f"started {run['started']} and finished {run['finished']}, in {run['seconds']:.0f} s. "
        "The run came before the v2 preregistration was drafted, and the preregistration is not "
        "tagged. The v2 held-out list's SHA-256 "
        f"`{run['list_sha256']}` matched D-157 on every read. Nothing called the held-out "
        "scoring function and no trial of the score half was binned. The record lists every "
        "trial the fit read, and `test_the_fit_record_touched_no_score_half_trial` checks them "
        "against the list. This note reports the fit and does not read it against the law.",
        "",
        "Early licks. v1's Amendment 1 put early-lick trials out. Chen's raw files hold no lick "
        "timestamps apart from the outcome rows: the Chen card's data dictionary, built from all "
        "135 files, lists no lick field, and the only lick information is trialTypeMat's "
        "LickEarly row, which CH2 drops for a silenced trial. So the fit half keeps its early-lick "
        "trials, a difference from v1's Amendment 1, and the undisturbed trials are those "
        "`reading.chen_rows` keeps, correct and incorrect (D-89).",
        "",
        "## The sessions",
        "",
        f"{len(sessions)} standard-task sessions were prepared and {len(fitted)} have a fit. "
        + (
            "The others: " + ", ".join(f"{s['session']}, {s['failure']}" for s in failed) + "."
            if failed
            else "None failed."
        ),
        "",
        "Positions are in the rescaled decode's units, where the training trials' mean over the "
        "last 100 ms of the delay is +1 on right trials and -1 on left. Trials are training / "
        "drift / fit half used. R is the reading error, half the multi-lag intercept, and sigma "
        "the multi-lag sigma, both from the drift trials' last 600 ms of the delay, as the "
        "nuisance table reads them. A session whose intercept-to-slope ratio exceeds 200 bins is "
        "flagged noise-unreliable and stays in, as section 8 of the v2 draft and v1's section 8 "
        "say (D-119). Recovery is the fit-half trials with two or more bins from light off to the "
        "go cue. Pairs are the filter's consecutive bins over all its fitting trials. Light off is "
        "the median from the delay's start.",
        "",
    ]
    rows = []
    for s in sessions:
        if s["failure"]:
            rows.append(
                [
                    s["session"],
                    s["units"],
                    f"no fit: {s['failure']}",
                    s.get("R"),
                    s.get("sigma"),
                    "none",
                    "none",
                    "none",
                    "none",
                    "none",
                    "none",
                ]
            )
            continue
        trials = f"{s['training']} / {s['drift_trials']} / {s['fit_half']}"
        sites = s["fit_half_by_site"]
        rows.append(
            [
                s["session"],
                s["units"],
                trials,
                s["R"],
                s["sigma"],
                _fmt(s["ratio"], 4),
                "yes" if s["ratio"] is not None and s["ratio"] > 200 else "no",
                f"{sites['alm_left']} / {sites['alm_right']} / {sites['alm_both']}",
                s["recovery_trials"],
                s["filter_pairs"],
                s["light_off_from_delay_s"],
            ]
        )
    lines += _table(
        [
            "session",
            "units",
            "trials",
            "R",
            "sigma",
            "ratio",
            "flagged",
            "fit half left / right / both",
            "recovery",
            "pairs",
            "light off (s)",
        ],
        rows,
    )
    totals: dict[str, int] = {}
    for s in sessions:
        for step, n in s["removed"]["fit half"].items():
            totals[step] = totals.get(step, 0) + n
    listed = sum(s["listed"]["fit"] for s in sessions)
    used = sum(s.get("fit_half", 0) for s in fitted)
    lines += [
        "",
        "## The fit half's steps",
        "",
        f"The v2 list puts {listed:,} silenced trials of these sessions in the fit half. Each step "
        "removes the trials no earlier step removed, in this order, and the sessions with a fit "
        f"use {used:,}.",
        "",
        *_table(
            ["step", "what it removes", "trials"],
            [[name, what, totals.get(name, 0)] for name, what in chen.STEPS],
        ),
        "",
        "## The pooled fit",
        "",
    ]
    if pooled.get("failure"):
        lines += [f"The pooled fit failed: {pooled['failure']}.", ""]
    else:
        sh, shapes, rivals = pooled["shared"], pooled["shapes"], pooled["rivals"]
        lo, hi = pooled["range"]
        lines += [
            f"The range is {_fmt(lo)} to {_fmt(hi)}, the first and last kept bin centres of the "
            "shared fit's 25 bins over the 1st to 99th percentile of the start positions of "
            f"{sh['recovery_pairs']:,} decoded recovery pairs at w = 0 (D-132). On those "
            f"pairs single_well's k is {_fmt(sh['single_k'])} and cue_driven's k and c are "
            f"{_fmt(sh['cue_k'])} and {_fmt(sh['cue_c'])}. Through the filter, single_well's k is "
            f"{_fmt(rivals['single_well']['k'])} and cue_driven's k and c are "
            f"{_fmt(rivals['cue_driven']['k'])} and {_fmt(rivals['cue_driven']['c'])}, the start "
            f"of D-148's shapes, fitted on {pooled['coefficients']} coefficients.",
            "",
            *_table(
                [
                    "shape",
                    "edf",
                    "log-likelihood on the fitting trials",
                    "evaluations",
                    "converged",
                ],
                [
                    [
                        m,
                        shapes["edf"][m],
                        f"{shapes['log_likelihood'][m]:,.1f}",
                        shapes["evaluations"][m],
                        shapes["converged"][m],
                    ]
                    for m in ("store", "single_well", "cue_driven")
                ],
            ),
            "",
            "The edf is the store's coefficient count and each constrained shape's distinct "
            "coefficient values, as for an isotonic fit (D-148). The fixed points are the fitted "
            "drift's zeros inside the range, stable where it falls through zero and unstable where "
            "it rises.",
            "",
        ]
        for model in ("store", "single_well", "cue_driven"):
            lines += [
                f"{model}:",
                "",
                *_table(["kind", "position"], _points(shapes["fixed_points"][model])),
                "",
            ]
        lines += [
            f"The store's slope changes sign {shapes['store_slope_turns']} times inside the range.",
            "",
            "Coefficients, on equally spaced knots over the range:",
            "",
            *_table(["shape", "coefficients"], [[k, v] for k, v in shapes["coefficients"].items()]),
            "",
            "The shared fit's bins, which D-155 reads for data on both sides of a stable point:",
            "",
            *_table(
                ["centre", "pairs", "binned drift"],
                [
                    list(r)
                    for r in zip(
                        pooled["bins"]["centres"],
                        pooled["bins"]["pairs"],
                        pooled["bins"]["drift"],
                        strict=True,
                    )
                ],
            ),
            "",
            "![The three shapes' fitted drifts](figures/chen_fit_drifts.png)",
            "",
            "*Left, the three shapes' drifts fitted through the filter over the range, with the "
            "store's stable and unstable points. Right, on its own axis, the binned drift of the "
            "decoded recovery pairs, the shared fit at w = 0 whose bins set the range and give "
            "D-155's data. Source: `reports/bio/chen_fit/runs/chen_fit.json.gz`.*",
            "",
        ]
    lines += [
        "## What waits",
        "",
        "No margin is computed, no pass rule is applied and nothing is scored. The held-out score "
        "runs only after the v2 preregistration is approved and tagged and Aarushi writes score "
        "(D-158).",
        "",
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "fit_note.md").write_text("\n".join(lines), encoding="utf-8")
    if not pooled.get("failure"):
        (OUT / "figures").mkdir(parents=True, exist_ok=True)
        drift_figure(run, OUT / "figures" / "chen_fit_drifts.png")
    print(f"wrote {(OUT / 'fit_note.md').relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
