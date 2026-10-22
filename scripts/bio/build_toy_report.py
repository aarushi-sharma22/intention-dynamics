"""Build the toy mouse report from the run records (Stage 1 brief, section 5, D-90).

Reads reports/toy/runs/grid_<tag>_*.jsonl.gz, one file per variant, and
laser_sweep_<tag>.jsonl.gz, and writes
reports/toy/toy_mouse_report.md, with figures under reports/toy/figures/. Every number
comes from the records, which name their seed, commit and configuration hash. Figures are
committed only after Aarushi has seen them (D-37).

    uv run python scripts/bio/build_toy_report.py --tag small
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy import ablation, report
from intention.bio.toy.config import load_config
from intention.bio.toy.landscapes import make
from intention.bio.toy.predict import MODELS
from intention.bio.toy.seeds import seed_for

RUNS = REPO_ROOT / "reports" / "toy" / "runs"
OUT = REPO_ROOT / "reports" / "toy"
INK, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
SERIES = ("#2a78d6", "#eb6834", "#1baf7a")  # palette slots 1 to 3
DEFAULTS = {"edge": 0.1, "full": 0.9, "floor_mw": 0.1, "min_dip_s": 0.002}
LIGHT = {"full_end_s": "the end of full power", "off_s": "the end of the ramp"}
#: The distinct fits. Route A does not read the light, so one of its variants stands for it.
FITS = (
    ("A", "full_end_s", "Route A"),
    ("A-plus", "full_end_s", "A-plus, light off at the end of full power"),
    ("A-plus", "off_s", "A-plus, light off at the end of the ramp"),
)


def _load(path: Path) -> list[dict[str, Any]]:
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _of(records: list[dict[str, Any]], route: str, light_off: str) -> list[dict[str, Any]]:
    return [r for r in records if r["route"] == route and r["light_off"] == light_off]


def _variants(records: list[dict[str, Any]]) -> list[tuple[str, str]]:
    seen = {(r["route"], r["light_off"]) for r in records}
    order = [("A", "full_end_s"), ("A", "off_s"), ("A-plus", "full_end_s"), ("A-plus", "off_s")]
    return [v for v in order if v in seen]


def _style(ax: Any) -> None:
    ax.set_facecolor(SURFACE)
    ax.grid(color=GRID, lw=0.5)
    ax.tick_params(colors=MUTED, labelsize=7)
    for spine in ax.spines.values():
        spine.set_color(GRID)


def _calibration_figure(records: list[dict[str, Any]], path: Path, stamp: str) -> None:
    variants = _variants(records)
    fig, axes = plt.subplots(1, len(variants), figsize=(3.6 * len(variants), 3.9), sharey=True)
    fig.patch.set_facecolor(SURFACE)
    for ax, (route, light_off) in zip(np.atleast_1d(axes), variants, strict=True):
        _style(ax)
        ax.plot([0, 1], [0, 1], color=MUTED, lw=0.8, ls="--")
        mine = _of(records, route, light_off)
        for model, colour in zip(MODELS, SERIES, strict=True):
            bins = report.calibration(mine, model)
            if bins:
                xs, ys, _ = zip(*bins, strict=True)
                ax.plot(xs, ys, "o-", color=colour, lw=2, ms=6, label=model)
        ax.set_title(f"{route}, light off at\n{LIGHT[light_off]}", fontsize=8, color=INK)
        ax.set_xlabel("predicted switch probability", color=INK, fontsize=8)
        ax.set_xlim(-0.02, 1.02)
        ax.set_ylim(-0.02, 1.02)
    np.atleast_1d(axes)[0].set_ylabel("observed switch fraction", color=INK, fontsize=8)
    np.atleast_1d(axes)[0].legend(frameon=False, fontsize=7, labelcolor=INK)
    fig.suptitle(f"two_wells, all cell counts pooled. {stamp}", fontsize=8, color=INK)
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def _drift_figure(records: list[dict[str, Any]], path: Path, stamp: str) -> None:
    """Fitted drift bins on two_wells at the largest cell count, against the true drift
    mapped onto the projection's axis, for each distinct fit."""
    land = make("two_wells", load_config())
    k = max(r["cells"] for r in records)
    fig, axes = plt.subplots(1, len(FITS), figsize=(4.0 * len(FITS), 3.9), sharey=True)
    fig.patch.set_facecolor(SURFACE)
    z = np.linspace(-1.5, 1.5, 301)
    for ax, (route, light_off, label) in zip(axes, FITS, strict=True):
        _style(ax)
        ax.axhline(0, color=MUTED, lw=0.8)
        for r in (r for r in _of(records, route, light_off) if r["cells"] == k and "fit" in r):
            alpha, beta = r["fit"]["axis_map"]
            bins = r["fit"]["bins"]
            ax.plot(bins["centres"], bins["drift"], "o", ms=3.5, color=SERIES[0], alpha=0.6)
            ax.plot(alpha + beta * z, beta * land.drift(z), color=SERIES[1], lw=1, alpha=0.6)
        ax.set_title(label, fontsize=8, color=INK)
        ax.set_xlabel("position on the projection's axis", color=INK, fontsize=8)
        ax.set_ylim(-6, 6)
    axes[0].set_ylabel("drift per second", color=INK, fontsize=8)
    fig.suptitle(
        f"two_wells at {k} cells, blue fitted bins, orange truth. {stamp}", fontsize=8, color=INK
    )
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


#: Forward runs per trial, the pipeline's Plan.runs, which clips the predictions (D-89).
RUNS_PER_TRIAL = 1000
BUDGET_CELLS = (100, 400)


def _budget(
    records: list[dict[str, Any]], route: str, light_off: str, cells: int
) -> list[dict[str, Any]]:
    """Per error-budget run, in order: the summed log-likelihood of each model, the store's
    pooled calibration slope and its summed four-class confusion."""
    out = []
    for name, true in ablation.configurations():
        mine = [
            r for r in records
            if r["route"] == route and r["light_off"] == light_off and r["cells"] == cells
            and r["configuration"] == name
        ]  # fmt: skip
        if not mine:
            continue
        p = np.concatenate([r["models"]["store"]["p"] for r in mine])
        switched = np.concatenate([np.asarray(r["true_class"]) == "switch" for r in mine])
        confusion = np.sum([r["models"]["store"]["confusion"] for r in mine], axis=0)
        out.append(
            {
                "name": name,
                "true": true,
                "log_likelihood": {
                    m: float(sum(r["models"][m]["log_likelihood"] for r in mine)) for m in MODELS
                },
                "slope": ablation.calibration_slope(p, switched, RUNS_PER_TRIAL),
                "confusion": confusion.tolist(),
                "trials": int(p.size),
            }
        )
    return out


def _budget_table(rows: list[dict[str, Any]]) -> list[str]:
    cumulative = [r for r in rows if r["name"].startswith("true to")]
    single = [r for r in rows if r["name"].startswith("fitted")]
    out = [
        "| Run | Store log-likelihood | Gain from this step | Calibration slope | "
        "single_well | cue_driven |",
        "|---|---|---|---|---|---|",
    ]
    previous = None
    for r in cumulative:
        k = len(r["true"])
        ll = r["log_likelihood"]
        gain = "" if previous is None else f"{ll['store'] - previous:+.1f}"
        label = "every step fitted" if k == 0 else f"true to step {k} ({ablation.STEPS[k - 1]})"
        slope = "none" if r["slope"] is None else f"{r['slope']:.2f}"
        out.append(
            f"| {label} | {ll['store']:.1f} | {gain} | {slope} | {ll['single_well']:.1f} | "
            f"{ll['cue_driven']:.1f} |"
        )
        previous = ll["store"]
    oracle = cumulative[-1]["log_likelihood"]["store"] if cumulative else None
    out += [
        "",
        "| Only this step fitted | Store log-likelihood | Cost against every step true | "
        "Calibration slope |",
        "|---|---|---|---|",
    ]
    for r in single:
        step = (set(range(1, len(ablation.STEPS) + 1)) - set(r["true"])).pop()
        ll = r["log_likelihood"]["store"]
        cost = "" if oracle is None else f"{oracle - ll:.1f}"
        slope = "none" if r["slope"] is None else f"{r['slope']:.2f}"
        out.append(f"| {step}, {ablation.STEPS[step - 1]} | {ll:.1f} | {cost} | {slope} |")
    if cumulative:
        out += [
            "",
            f"Four-class confusion of the store over {cumulative[0]['trials']} scored trials, "
            "rows the true class and columns the predicted, each in the order rewind, pause, "
            f"recover, switch: every step fitted {cumulative[0]['confusion']}, every step true "
            f"{cumulative[-1]['confusion']}.",
        ]
    return out


def _budget_figure(records: list[dict[str, Any]], path: Path, stamp: str) -> None:
    combos = [(lo, k) for lo in ("full_end_s", "off_s") for k in BUDGET_CELLS]
    fig, axes = plt.subplots(2, len(combos), figsize=(3.4 * len(combos), 6.2), sharey="row")
    fig.patch.set_facecolor(SURFACE)
    for col, (light_off, cells) in enumerate(combos):
        rows = _budget(records, "A-plus", light_off, cells)
        cumulative = [r for r in rows if r["name"].startswith("true to")]
        single = [r for r in rows if r["name"].startswith("fitted")]
        top, bottom = axes[0, col], axes[1, col]
        _style(top)
        _style(bottom)
        ks = [len(r["true"]) for r in cumulative]
        for model, colour in zip(MODELS, SERIES, strict=True):
            ys = [r["log_likelihood"][model] for r in cumulative]
            style = "o-" if model == "store" else "s--"
            top.plot(ks, ys, style, color=colour, lw=2, ms=5, label=model)
        top.set_xticks(range(len(ablation.STEPS) + 1))
        top.set_title(f"{cells} cells, light off at\n{LIGHT[light_off]}", fontsize=8, color=INK)
        top.set_xlabel("steps taken from the truth, 1 to k", color=INK, fontsize=8)
        oracle = cumulative[-1]["log_likelihood"]["store"]
        steps = [(set(range(1, 8)) - set(r["true"])).pop() for r in single]
        costs = [oracle - r["log_likelihood"]["store"] for r in single]
        bottom.set_axisbelow(True)
        bottom.bar(steps, costs, color=SERIES[0], width=0.6)
        bottom.axhline(0, color=MUTED, lw=0.8)
        bottom.set_xticks(range(1, 8))
        bottom.set_xlabel("the one step left fitted", color=INK, fontsize=8)
    axes[0, 0].set_ylabel("summed log-likelihood of switching", color=INK, fontsize=8)
    axes[1, 0].set_ylabel("cost against every step true", color=INK, fontsize=8)
    axes[0, 0].legend(frameon=False, fontsize=7, labelcolor=INK)
    fig.suptitle(
        "Error budget of A-plus's switching prediction on two_wells. Steps: "
        + ", ".join(f"{i} {name}" for i, name in enumerate(ablation.STEPS, start=1))
        + f". {stamp}",
        fontsize=7,
        color=INK,
        wrap=True,
    )
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


DECODERS = {
    "linear": "linear projection",
    "tuned": "tuned decode",
    "tuned_filter": "tuned decode, filtered",
}


PRE_D108 = RUNS / "pre_d108"  # the error budget's first run, whose linear reads leaked


def _ablation(
    tag: str, decoder: str = "linear", runs: Path = RUNS, noise: str = "one_bin"
) -> list[dict[str, Any]]:
    """The error budget's records whose step 1 used ``decoder`` and whose noise ``noise``.
    Runs before T-T12 name no decoder and used the linear projection, and runs before D-113
    name no noise estimator and used the one-bin noise."""
    paths = sorted(runs.glob(f"ablation_{tag}_*.jsonl.gz"))
    return [
        r
        for path in paths
        for r in _load(path)
        if r.get("decoder", "linear") == decoder and r.get("noise_estimator", "one_bin") == noise
    ]


def _decoder_section(tag: str) -> list[str]:
    """The cost of step 1 under each decoder of A-plus (T-T12, D-107)."""
    by = {d: _ablation(tag, d) for d in DECODERS}
    if not by["tuned"]:
        return []
    error_path = RUNS / f"decode_error_{tag}.jsonl.gz"
    errors = _load(error_path) if error_path.exists() else []
    commits = sorted(
        {r["commit"][:7] for d in DECODERS for r in by[d]} | {e["commit"][:7] for e in errors}
    )
    cost_rows, fitted_rows, error_rows = [], [], []
    for light_off in ("full_end_s", "off_s"):
        for cells in BUDGET_CELLS:
            costs, fitted = [], []
            for d in DECODERS:
                rows = {r["name"]: r for r in _budget(by[d], "A-plus", light_off, cells)}
                if "true to 7" not in rows or "fitted 1 only" not in rows:
                    costs.append("none")
                    fitted.append("none")
                    continue
                true = rows["true to 7"]["log_likelihood"]["store"]
                costs.append(f"{true - rows['fitted 1 only']['log_likelihood']['store']:.1f}")
                ll = rows["true to 0"]["log_likelihood"]
                beats = "yes" if ll["store"] > max(ll[m] for m in MODELS[1:]) else "no"
                fitted.append(", ".join(f"{ll[m]:.1f}" for m in MODELS) + f" ({beats})")
            label = [LIGHT[light_off], cells]
            cost_rows.append([*label, *costs])
            fitted_rows.append([*label, *fitted])
            mine = [e for e in errors if e["light_off"] == light_off and e["cells"] == cells]
            if mine:
                error_rows.append(
                    label
                    + [
                        ", ".join(
                            f"{np.mean([e['errors'][d][key] for e in mine]):.3f}"
                            for key in ("read", "late_delay", "pooled_noise")
                        )
                        for d in DECODERS
                    ]
                )
    names = [DECODERS[d] for d in DECODERS]
    out = [
        "### A second position decoder for A-plus (T-T12)",
        "",
        "The tuned decode keeps Route A's linear projection as its initial estimate. Per cell, "
        "the tuning curve is the mean rate in a bin against the bin's projected position over "
        "every bin of the training trials from sample onset to the go cue, smoothed in "
        "position by a Gaussian kernel of standard deviation 0.1 in the projection's units, "
        "where the training trials' ends sit at +1 and -1, and floored at 0.1 Hz. Each bin's "
        "position is the value on a grid of 401 positions, spanning the 0.5th to 99.5th "
        "percentile of the training bins' projected positions, that maximises the Poisson "
        "likelihood of the bin's raw counts under the curves. The filtered decode adds the "
        "temporal smoother: the same likelihoods filtered forward in time, so that each bin's "
        "position uses that bin and earlier ones and never a later bin, which would carry the "
        "trial's outcome into the read after light off. Its step from one bin to the next is "
        "Gaussian with the drift and noise of A-plus fitted on the unsmoothed tuned decode, "
        "the first bin's prior is flat, and the position is the posterior mean "
        "(`intention.bio.toy.routes.tuned`). The filter serves only the read: under both "
        "tuned decodes the dynamics are fitted on the unsmoothed decode, so they are never "
        "fitted on positions the filter has shaped (D-108). The fitted scaling applies Route "
        "A's rescaling rule to the decoded positions. The linear projection is read under "
        "D-108 as well, from the one-sided version of its smoothing (T-T13), so all three "
        "columns obey the same read rule.",
        "",
        "The cost of step 1 is the store's summed log-likelihood with every step true less "
        "its log-likelihood with only the position fitted, on A-plus's scored trials of the "
        "nine two_wells sessions.",
        "",
        report.table(["Light off at", "Cells", *names], cost_rows),
        "With every step fitted, the store's summed log-likelihood next to single_well's and "
        "cue_driven's under each decoder, and whether the store beats both:",
        "",
        report.table(["Light off at", "Cells", *names], fitted_rows),
    ]
    if error_rows:
        out += [
            "Position error of each decoder after step 2's least-squares map onto the true "
            "position, as the mean over the nine sessions of each session's root mean square "
            "error, first at the scored trials' reads after the measured light off and then "
            "over the drift trials' late-delay bins. The late-delay error is that of the "
            "positions the dynamics are fitted on, which for the filtered decode are the "
            "unsmoothed tuned decode's. The third number is A-plus's pooled noise fitted on "
            "those positions, in the true position's units, as the mean over the nine "
            "sessions, whose true sigma averages "
            f"{np.mean([e['errors']['linear']['sigma'] for e in errors]):.2f}:",
            "",
            report.table(["Light off at", "Cells", *names], error_rows),
        ]
    out += [f"Records at commit {', '.join(commits)}.", ""]
    return out


RESAMPLES = 1000  # bootstrap resamples over the sessions of one size (D-112)
PATH_RUN = "path_test_d120"  # D-120's run of the path test, T-T14
PATH_LANDS = ("two_wells", "single_well", "cue_driven")
GENERATOR = {"two_wells": "store", "single_well": "single_well", "cue_driven": "cue_driven"}
PATH_ROWS = (
    ("every step fitted", "Every step fitted"),
    ("true positions", "True positions, the ceiling"),
    ("every step true", "Every step true"),
)


def _path_table() -> dict[str, Any] | None:
    """T-T14 under D-120: per generating landscape, cell count and configuration, the
    generating model's pooled held-out path log-likelihood over the best other model, with a
    95% percentile interval from bootstrap resamples of sessions, and on single_well data the
    store's likelihood ratio over single_well against the summed effective degrees of freedom
    of its spline (D-116, D-121)."""
    path = RUNS / f"path_{PATH_RUN}_A-plus_tuned_filter_multi_lag.jsonl.gz"
    if not path.exists():
        return None
    records = _load(path)
    failed = [r for r in records if r.get("failure")]
    rows: list[list[Any]] = []
    verdict: dict[tuple[str, int], bool] = {}
    commits = sorted({r["commit"][:7] for r in records})
    for land in PATH_LANDS:
        for cells in sorted({r["cells"] for r in records}):
            cell: list[Any] = [land, cells]
            ratio_text: list[str] = []
            for name, _ in PATH_ROWS:
                mine = sorted(
                    (
                        r for r in records
                        if r["landscape"] == land and r["cells"] == cells
                        and r.get("configuration") == name and not r.get("failure")
                    ),
                    key=lambda r: r["seed"],
                )  # fmt: skip
                if len(cell) == 2:
                    cell.append(len(mine))
                    cell.append(f"{sum(r['fit']['store']['pairs'] for r in mine):,}")
                arr = np.array([[r["fit"][m]["log_likelihood"] for m in MODELS] for r in mine])
                g = MODELS.index(GENERATOR[land])
                others = [i for i in range(len(MODELS)) if i != g]
                total = arr.sum(axis=0)
                rng = np.random.default_rng(seed_for(0, "bootstrap", PATH_LANDS.index(land), cells))
                boot = arr[rng.integers(0, len(mine), size=(RESAMPLES, len(mine)))].sum(axis=1)
                low, high = np.percentile(boot[:, g] - boot[:, others].max(axis=1), [2.5, 97.5])
                margin = total[g] - total[others].max()
                cell.append(f"{margin:+.1f} [{low:.1f}, {high:.1f}]")
                if land == "single_well" and name in ("every step fitted", "true positions"):
                    penalty = sum(r["store_edf"] for r in mine)
                    ratio_text.append(f"{total[0] - total[1]:+.1f} against {penalty:.1f}")
                if name == "every step fitted":
                    penalty = sum(r["store_edf"] for r in mine)
                    ratio = total[0] - total[1]
                    verdict[land, cells] = {
                        "two_wells": low > 0,
                        "single_well": ratio <= penalty,
                        "cue_driven": margin > 0,
                    }[land]
            rows.append([*cell, "; ".join(ratio_text)])
    cell_counts = sorted({c for _, c in verdict})
    passing = [c for c in cell_counts if all(verdict[land, c] for land in PATH_LANDS)]
    return {
        "rows": rows,
        "passing": passing,
        "cells": cell_counts,
        "failed": len(failed),
        "pairs": len({(r["landscape"], r["seed"], r["cells"]) for r in records}),
        "commits": commits,
    }


def _path_section() -> list[str]:
    t = _path_table()
    if t is None:
        return []
    return [
        "## The primary test on the toy (T-T14, D-121)",
        "",
        "The held-out path log-likelihood of D-115: for each held-out silenced trial and bin "
        "of the decision-3 window from light off, the log density of the next decoded "
        "position given the current one under each model, scored on every bin (D-120), on "
        "two_wells, single_well and cue_driven data at 400 trials per session, sigma 0.3, "
        "50 ms bins and 5 seeds. Each cell gives the generating model's pooled margin over "
        "the best other model with its 95% interval from bootstrap resamples of sessions. "
        "The true-positions column, each model fitted on the true positions, is the "
        "ceiling, because every step true is not a ceiling for a binned likelihood (D-121). "
        "On single_well data the store's spline nests single_well, so the last column gives "
        "the store's likelihood ratio over single_well against its summed effective degrees "
        "of freedom, with every step fitted and then with true positions (D-116). "
        "Transitions are the scored pairs of consecutive bins. In "
        f"{t['failed']} of the {t['pairs']} sessions and cell counts the multi-lag slope was "
        "negative, so the filter had no sigma, and those sessions are left out (T-T16, D-123).",
        "",
        report.table(
            [
                "Data",
                "Cells",
                "Sessions",
                "Transitions",
                *(label for _, label in PATH_ROWS),
                "Store over single_well, against the penalty",
            ],
            t["rows"],
        ),
        f"Records at commit {', '.join(t['commits'])}.",
        "",
    ]


def _ceiling_by_size(records: list[dict[str, Any]], tag: str) -> dict[str, Any]:
    """The ceiling per light-off reading and trials per session: each model's summed
    log-likelihood with every step true, the store's margin over the best rival, and a 95%
    percentile interval of that margin from bootstrap resamples of the sessions of that size.
    Each session's log-likelihoods are the mean over its cell counts, which differ only in the
    forward runs' seeds because the ceiling uses no spike (D-112)."""
    true = [r for r in records if r["route"] == "A-plus" and r["configuration"] == "true to 7"]
    sizes = sorted({r["trials"] for r in true})
    out: dict[str, Any] = {"rows": [], "small": {}, "scored": 0, "pooled": {}}
    for i, light_off in enumerate(("full_end_s", "off_s")):
        mine = [r for r in true if r["light_off"] == light_off]
        sessions: dict[tuple[int, float], list[list[float]]] = {}
        scored: dict[tuple[int, float], int] = {}
        for r in mine:
            key = (r["trials"], r["sigma"])
            sessions.setdefault(key, []).append([r["models"][m]["log_likelihood"] for m in MODELS])
            scored[key] = len(r["true_class"])
        mean = {key: np.mean(v, axis=0) for key, v in sessions.items()}
        every = np.array([mean[k] for k in sorted(mean)])
        pooled = every.sum(axis=0)
        rng = np.random.default_rng(seed_for(0, "bootstrap", i, 0))
        boot = every[rng.integers(0, len(every), size=(RESAMPLES, len(every)))].sum(axis=1)
        out["pooled"][light_off] = (
            pooled[0] - pooled[1:].max(),
            *np.percentile(boot[:, 0] - boot[:, 1:].max(axis=1), [2.5, 97.5]),
        )
        out["scored"] = sum(scored.values())
        for size in sizes:
            keys = sorted(k for k in mean if k[0] == size)
            arr = np.array([mean[k] for k in keys])  # sessions x models
            total = arr.sum(axis=0)
            rng = np.random.default_rng(seed_for(0, "bootstrap", i, size))
            picks = rng.integers(0, len(keys), size=(RESAMPLES, len(keys)))
            boot = arr[picks].sum(axis=1)
            margins = boot[:, 0] - boot[:, 1:].max(axis=1)
            low, high = np.percentile(margins, [2.5, 97.5])
            small = bool(low <= 0 <= high)
            out["small"][light_off, size] = small
            wins = int(sum(row[0] > row[1:].max() for row in arr))
            out["rows"].append(
                [
                    LIGHT[light_off], size, len(keys), sum(scored[k] for k in keys),
                    *(f"{v:.1f}" for v in total), f"{total[0] - total[1:].max():.1f}",
                    f"{low:.1f} to {high:.1f}", "small" if small else "not small",
                    f"{wins} of {len(keys)}",
                ]
            )  # fmt: skip
    out["sizes"] = sizes
    return out


def _path_finding() -> str:
    t = _path_table()
    if t is None:
        return ""
    passing = t["passing"]
    failing = [c for c in t["cells"] if c not in passing]
    text = (
        "On the toy, the primary test, the pooled held-out path log-likelihood, passes the "
        "rival criterion at "
        + " and ".join(f"{c} cells" for c in passing)
        + (f" and fails at {' and '.join(f'{c} cells' for c in failing)}" if failing else "")
        + " (T-T14, D-121)."
    )
    return text


def _ceiling_finding(tag: str) -> list[str]:
    """The ceiling's finding in plain words, the report's first line after the opening
    sentence (D-112)."""
    records = _ablation(tag)
    if not any(r["route"] == "A-plus" for r in records):
        return []
    c = _ceiling_by_size(records, tag)
    small = [s for s in c["sizes"] if any(c["small"][lo, s] for lo in ("full_end_s", "off_s"))]
    clear = [s for s in c["sizes"] if s not in small]
    pooled = c["pooled"]
    margins = [v[0] for v in pooled.values()]

    def names(sizes: list[int]) -> str:
        words = [str(s) for s in sizes]
        joined = words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]
        return joined + " trials per session"

    pooled_small = all(low <= 0 <= high for _, low, high in pooled.values())
    path = _path_finding()
    text = (
        (path + " Under switching, the secondary outcome, w" if path else "W")
        + "ith every quantity taken from the truth, the store beats both rivals on two_wells by "
        f"{min(margins):.1f} to {max(margins):.1f} in log-likelihood pooled over the nine "
        f"sessions' {c['scored']} scored trials, the two light-off readings giving the range."
    )
    if small:
        text += (
            f" At {names(small)} the margin is small: a bootstrap interval over the sessions of "
            "that size includes zero, so even with perfect information the store cannot be "
            "told from the rivals by per-session switching prediction, and the held-out test "
            "on real data must be scored pooled across sessions (decision 4, D-112)."
        )
    if clear:
        text += f" At {names(clear)} it is not small."
    intervals = " and ".join(f"{low:.1f} to {high:.1f}" for _, low, high in pooled.values())
    text += (
        " Pooled over all nine sessions the interval "
        + ("also includes zero" if pooled_small else "excludes zero")
        + f", {intervals}"
        + (", so on the toy nine sessions pooled are not enough either." if pooled_small else ".")
    )
    return [text, ""]


def _ceiling(tag: str) -> list[str]:
    """The ceiling by trials per session, the error budget's every-step-true row (D-112)."""
    records = _ablation(tag)
    if not any(r["route"] == "A-plus" for r in records):
        return []
    c = _ceiling_by_size(records, tag)
    return [
        "## The ceiling by trials per session (D-112)",
        "",
        "The error budget's every-step-true row is the best the store can do on the toy "
        "(T-T11): A-plus's switching prediction with every quantity taken from the truth, on "
        "the scored trials of the nine two_wells sessions, next to the rivals', which keep "
        "their own drift and noise fitted on the true positions. The ceiling uses no spike, so "
        "it is given by trials per session, and each session's log-likelihoods are the mean "
        "of its two cell counts, which differ only in the forward runs' seeds. The margin is "
        "small at a session size when the 95% percentile interval of the margin, from "
        f"{RESAMPLES:,} bootstrap resamples of the sessions of that size, includes zero.",
        "",
        report.table(
            [
                "Light off at",
                "Trials per session",
                "Sessions",
                "Scored trials",
                "Store",
                "single_well",
                "cue_driven",
                "Margin over the best rival",
                "95% interval",
                "Margin",
                "Sessions the store wins",
            ],
            c["rows"],
        ),
        "With three sessions of a size, the interval includes zero whenever the store loses one "
        "session, because one resample in 27 draws that session three times.",
        "",
    ]


def _noise_figure(errors: list[dict[str, Any]], path: Path, stamp: str) -> None:
    """Variance of the position change against lag, per session, scaled by the truth's
    sigma^2 dt, for each series of the noise check (D-110)."""
    cells_list = sorted({e["cells"] for e in errors})
    size = (3.2 * len(NOISE_SERIES), 3.0 * len(cells_list))
    fig, axes = plt.subplots(
        len(cells_list), len(NOISE_SERIES), figsize=size, sharex=True, squeeze=False
    )
    fig.patch.set_facecolor(SURFACE)
    sigmas = sorted({e["sigma"] for e in errors})
    for row, cells in enumerate(cells_list):
        mine = [e for e in errors if e["cells"] == cells and e["light_off"] == "full_end_s"]
        for col, (label, decoder, which) in enumerate(NOISE_SERIES):
            ax = axes[row, col]
            _style(ax)
            for e in mine:
                ml = e["noise"][decoder][which]["multi_lag"]
                lags = np.arange(1, len(ml["variances"]) + 1)
                scale = e["sigma"] ** 2 * BIN_S
                colour = SERIES[sigmas.index(e["sigma"])]
                ax.plot(lags, np.array(ml["variances"]) / scale, "o-", color=colour, lw=1.2, ms=3)
            ax.plot([1, 8], [1, 8], "--", color=MUTED, lw=0.8)
            # the last lag of the fit: 8 for the estimator, 4 also shown for the linear decode
            ax.axvline(
                4 if decoder == "linear" and which == "fit" else 8, color=MUTED, lw=0.8, ls=":"
            )
            ax.set_title(f"{label}, {cells} cells", fontsize=8, color=INK)
            if row == len(cells_list) - 1:
                ax.set_xlabel("lag in bins", color=INK, fontsize=8)
        axes[row, 0].set_ylabel("variance over true sigma^2 dt", color=INK, fontsize=8)
    for sigma, colour in zip(sigmas, SERIES, strict=False):
        axes[0, 0].plot([], [], "o-", color=colour, label=f"true sigma {sigma}")
    axes[0, 0].legend(frameon=False, fontsize=7, labelcolor=INK)
    fig.suptitle(
        "Lag-variance curves of the noise check, one line per session. A walk with the true "
        f"sigma rises with slope 1, parallel to the dashed line. {stamp}",
        fontsize=7, color=INK, wrap=True,
    )  # fmt: skip
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


NOISE_SERIES = (
    ("true positions", "linear", "true"),
    ("linear decode", "linear", "fit"),
    ("tuned decode", "tuned", "fit"),
    ("filtered read", "tuned_filter", "read"),
)
BIN_S = 0.05  # the noise check's bin width, decision 1's current setting


def _noise_section(tag: str) -> list[str]:
    """The multi-lag noise estimate against the truth, and D-110's verdict."""
    path = RUNS / f"decode_error_{tag}.jsonl.gz"
    errors = [e for e in _load(path) if "noise" in e] if path.exists() else []
    if not errors:
        return []
    commits = sorted({e["commit"][:7] for e in errors})
    stamp = f"two_wells, grid seed 0, commit {', '.join(commits)}"
    png = OUT / "figures" / f"noise_lags_{tag}.png"
    _noise_figure(errors, png, stamp)
    rows: list[list[Any]] = []
    verdict: dict[tuple[int, str], int] = {}
    for cells in sorted({e["cells"] for e in errors}):
        for light_off in ("full_end_s", "off_s"):
            mine = sorted(
                (e for e in errors if e["cells"] == cells and e["light_off"] == light_off),
                key=lambda e: (e["trials"], e["sigma"]),
            )
            for label, decoder, which in NOISE_SERIES:
                ratios: dict[str, list[float | None]] = {"multi_lag": [], "multi_lag_4": []}
                one_bin = []
                for e in mine:
                    check = e["noise"][decoder][which]
                    for key, values in ratios.items():
                        sigma = check.get(key, {}).get("sigma")
                        values.append(None if sigma is None else sigma / e["sigma"])
                    one_bin.append(check["one_bin"] / e["sigma"])
                within = {
                    key: sum(x is not None and abs(x - 1) <= 0.25 for x in values)
                    for key, values in ratios.items()
                }
                if decoder == "tuned" and which == "fit":
                    verdict[cells, light_off] = within["multi_lag"]
                rows.append(
                    [
                        cells, LIGHT[light_off], label,
                        ", ".join("none" if x is None else f"{x:.2f}" for x in ratios["multi_lag"]),
                        f"{within['multi_lag']} of {len(mine)}",
                        f"{within['multi_lag_4']} of {len(mine)}"
                        if decoder == "linear" and which == "fit"
                        else "",
                        f"{min(one_bin):.2f} to {max(one_bin):.2f}",
                    ]
                )  # fmt: skip
    recovered = all(v >= 7 for v in verdict.values())
    failing = sorted({c for (c, _), v in verdict.items() if v < 7})

    return [
        "### The noise estimate (D-110)",
        "",
        "The multi-lag estimate replaces row 4's one-bin noise only if it recovers the truth. "
        "For lags of 1 to 8 bins (D-125), the variance of the position change is pooled over "
        "A-plus's "
        "fitting bins in the decision-3 window, the drift trials' window and the window from "
        "each fit-half silenced trial's measured light off, and a line is fitted through "
        "variance against lag. Under the toy's convention, dz = f dt + sigma dW, its slope is "
        "sigma^2 dt and its intercept absorbs the decoder's per-bin error "
        "(`projection.multi_lag_noise`). Positions are first mapped onto the true position by "
        "step 2's least-squares line. The tolerance, set before looking, is 25% of the true "
        "sigma in at least 7 of the 9 sessions at each cell count, on the unsmoothed tuned "
        "decode that A-plus's dynamics are fitted on under D-108. Each row gives the "
        "multi-lag sigma over the true sigma per session, ordered by trial count and then "
        "noise, the sessions within tolerance, for the linear decode also under a line through "
        "lags 1 to 4, and the one-bin estimate's range over the truth:",
        "",
        report.table(
            [
                "Cells",
                "Light off at",
                "Positions",
                "Multi-lag sigma over true sigma",
                "Within 25%",
                "Within 25%, lags 1 to 4",
                "One-bin sigma over true sigma",
            ],
            rows,
        ),
        (
            "The multi-lag sigma is recovered and becomes A-plus's noise estimator."
            if recovered
            else "The multi-lag sigma is not recovered: on the tuned decode it lies within "
            "25% of the truth in fewer than 7 of the 9 sessions at "
            + " and ".join(f"{c} cells" for c in failing)
            + ". D-113 closes D-110: from the true positions the estimate is within 25% in "
            "every session, so the method is sound and the tuned decode's per-bin error at 100 "
            "cells is the limit. The multi-lag sigma becomes A-plus's noise estimator, reported "
            "with each session's intercept-to-slope ratio, and the error budget under it "
            "follows."
        ),
        "",
        f"![Lag-variance curves of the noise check. {stamp}](figures/{png.name})",
        "",
        "The dotted line marks the last lag of the fit: 8 for the estimator, and 4 for the "
        "linear decode's second fit. The unsmoothed tuned decode is the column the "
        "preregistration estimates sigma from. The filtered read is shown because it is the "
        "column the light-off read uses. Its better sigma recovery cannot be used for the "
        "estimator, since the filter steps with sigma and the measurement would be partly "
        "circular (D-108). The linear decode is reported under both fits because its "
        "correlated error makes neither reliable, which is one reason it is not the "
        "estimator (D-125).",
        "",
    ]


RATIO_PROPOSED = 200.0  # bins: the noise-unreliable threshold proposed from the nine sessions


def _model_slope(runs: list[dict[str, Any]], model: str) -> float | None:
    p = np.concatenate([r["models"][model]["p"] for r in runs])
    switched = np.concatenate([np.asarray(r["true_class"]) == "switch" for r in runs])
    return ablation.calibration_slope(p, switched, RUNS_PER_TRIAL)


def _instrument_section(tag: str) -> list[str]:
    """The error budget under the current instrument: the tuned decode's filtered read at
    step 1 and the multi-lag sigma at step 4 (D-113), pooled over the nine sessions."""
    records = _ablation(tag, "tuned_filter", noise="multi_lag")
    if not records:
        return []
    ceiling = _ceiling_by_size(_ablation(tag), tag)
    pooled = ceiling["pooled"]
    commits = sorted({r["commit"][:7] for r in records})
    fitted_rows: list[list[Any]] = []
    slope_rows: list[list[Any]] = []
    cost_rows: list[list[Any]] = []
    verdict: dict[int, list[bool]] = {}
    for light_off in ("full_end_s", "off_s"):
        for cells in BUDGET_CELLS:
            runs = {r["name"]: r for r in _budget(records, "A-plus", light_off, cells)}
            if "true to 0" not in runs or "true to 7" not in runs:
                continue
            ll = runs["true to 0"]["log_likelihood"]
            beats = ll["store"] > max(ll[m] for m in MODELS[1:])
            verdict.setdefault(cells, []).append(beats)
            label = [LIGHT[light_off], cells]
            fitted_rows.append(
                [*label, *(f"{ll[m]:.1f}" for m in MODELS),
                 f"{ll['store'] - max(ll[m] for m in MODELS[1:]):.1f}", "yes" if beats else "no"]
            )  # fmt: skip
            every = [
                r for r in records
                if r["light_off"] == light_off and r["cells"] == cells
                and r["configuration"] == "true to 0"
            ]  # fmt: skip
            truth = [
                r for r in records
                if r["light_off"] == light_off and r["cells"] == cells
                and r["configuration"] == "true to 7"
            ]  # fmt: skip
            slopes = [_model_slope(every, m) for m in MODELS] + [_model_slope(truth, "store")]
            slope_rows.append([*label, *("none" if x is None else f"{x:.2f}" for x in slopes)])
            oracle = runs["true to 7"]["log_likelihood"]["store"]
            costs = [
                oracle - runs[f"fitted {k} only"]["log_likelihood"]["store"]
                if f"fitted {k} only" in runs
                else None
                for k in range(1, len(ablation.STEPS) + 1)
            ]
            cost_rows.append([*label, *("none" if x is None else f"{x:.1f}" for x in costs)])
    ratios = sorted(
        {
            (r["trials"], r["sigma"], r["cells"], r["light_off"]): r["noise_lags"].get("ratio")
            for r in records
            if r["configuration"] == "true to 0" and "noise_lags" in r
        }.items()
    )
    ratio_rows: list[list[Any]] = []
    flagged = counted = 0
    for cells in BUDGET_CELLS:
        mine = [(k, v) for k, v in ratios if k[2] == cells and k[3] == "full_end_s"]
        flagged += sum(v is None or v > RATIO_PROPOSED for _, v in mine)
        counted += len(mine)
        ratio_rows.append([cells, ", ".join("none" if v is None else f"{v:.1f}" for _, v in mine)])
    plain = " ".join(
        f"At {cells} cells the store "
        + (
            "beats both rivals with every step fitted under both light-off readings."
            if all(v)
            else "beats both rivals with every step fitted under neither light-off reading."
            if not any(v)
            else "beats both rivals with every step fitted under one light-off reading only."
        )
        for cells, v in verdict.items()
    )
    margins = [v[0] for v in pooled.values()]
    return [
        "## The error budget under the current instrument (D-113)",
        "",
        f"Ceiling: with every step true the store beats both rivals by {min(margins):.1f} to "
        f"{max(margins):.1f} pooled over the nine sessions, a margin whose bootstrap interval "
        "includes zero at every session size and pooled (D-112, D-113).",
        "",
        "The instrument, by the rows it changes (D-111): row 1 is the tuned decode with its "
        "forward-filtered read, whose filter now steps with the multi-lag sigma, and row 4 is "
        "the multi-lag sigma, constant in position, for the store and both rivals (D-110, "
        "D-113). Every number below is pooled over the nine sessions' scored trials, since "
        f"per session cannot show the difference at these sizes. {plain}",
        "",
        "With every step fitted, each model's summed log-likelihood:",
        "",
        report.table(
            ["Light off at", "Cells", "Store", "single_well", "cue_driven",
             "Store over the best rival", "Store beats both"],
            fitted_rows,
        ),
        "Calibration slopes with every step fitted, for each model, and the store's with every "
        "step true:",
        "",
        report.table(
            ["Light off at", "Cells", "Store", "single_well", "cue_driven", "Store, every step "
             "true"],
            slope_rows,
        ),
        "The cost of each step, the store's log-likelihood with every step true less its "
        "log-likelihood with only that step fitted:",
        "",
        report.table(
            ["Light off at", "Cells", *(f"{k} {n}" for k, n in enumerate(ablation.STEPS, 1))],
            cost_rows,
        ),
        "The intercept-to-slope ratio of each session's multi-lag fit, in bins, with every step "
        "fitted, per cell count, ordered by trial count and then noise. "
        f"{flagged} of {counted} exceed the proposed "
        f"threshold of {RATIO_PROPOSED:.0f} bins, which is not yet fixed:",
        "",
        report.table(["Cells", "Ratio per session"], ratio_rows),
        f"Records at commit {', '.join(commits)}.",
        "",
    ]  # fmt: skip


def _headline(tag: str) -> tuple[list[str], list[str]]:
    """The error budget's finding, which heads the report (D-107, T-T11), and the costs of
    the position before D-108, which close it."""
    records = _ablation(tag)
    if not records:
        return [], []
    rows: list[str] = []
    earlier_rows: list[str] = []
    drift: dict[str, list[float]] = {"A-plus": [], "A": []}
    position: dict[str, list[float]] = {"before": [], "after": []}
    earlier = _ablation(tag, runs=PRE_D108)

    exceptions: dict[str, list[str]] = {"before": [], "after": []}
    cases = true_wins = fitted_beats_any = 0

    def single_costs(runs: list[dict[str, Any]]) -> dict[int, float]:
        """The store's cost of leaving each step as the only fitted one."""
        named = {r["name"]: r["log_likelihood"]["store"] for r in runs}
        if "true to 7" not in named:
            return {}
        return {
            k: float(named["true to 7"] - named[f"fitted {k} only"])
            for k in range(1, len(ablation.STEPS) + 1)
            if f"fitted {k} only" in named
        }

    def exception(costs: dict[int, float], label: str) -> str | None:
        """The case, if leaving another step fitted costs more than the position."""
        other = max((k for k in costs if k != 1), key=costs.__getitem__)
        if costs[other] <= costs[1]:
            return None
        return (
            f"{label}, where the {ablation.STEPS[other - 1]} costs {costs[other]:.1f} and the "
            f"position {costs[1]:.1f}"
        )

    for route in ("A-plus", "A"):
        for light_off in ("full_end_s", "off_s"):
            for cells in BUDGET_CELLS:
                runs = _budget(records, route, light_off, cells)
                cumulative = [r for r in runs if r["name"].startswith("true to")]
                single = {
                    int(r["name"].split()[1]): r["log_likelihood"]["store"]
                    for r in runs
                    if r["name"].endswith("only")
                }
                if not cumulative or not {1, 3} <= set(single):
                    continue
                fitted, true = cumulative[0]["log_likelihood"], cumulative[-1]["log_likelihood"]
                cost = {k: true["store"] - v for k, v in single.items()}
                other = max((k for k in cost if k != 1), key=cost.__getitem__)
                drift[route].append(cost[3])
                name = "Route A" if route == "A" else route
                label = f"{name} at {cells} cells with the light off at {LIGHT[light_off]}"
                cases += 1
                true_wins += true["store"] > max(true[m] for m in MODELS[1:])
                fitted_beats_any += fitted["store"] > min(fitted[m] for m in MODELS[1:])
                if (found := exception(cost, label)) is not None:
                    exceptions["after"].append(found)
                earlier_costs = single_costs(_budget(earlier, route, light_off, cells))
                before = earlier_costs.get(1)
                if before is not None:
                    position["before"].append(before)
                    position["after"].append(cost[1])
                    if (found := exception(earlier_costs, label)) is not None:
                        exceptions["before"].append(found)
                rows.append(
                    f"| {route} | {LIGHT[light_off]} | {cells} | "
                    + ", ".join(f"{fitted[m]:.1f}" for m in MODELS)
                    + " | "
                    + ", ".join(f"{true[m]:.1f}" for m in MODELS)
                    + f" | {cost[1]:.1f} | {cost[3]:.1f} | "
                    + f"{ablation.STEPS[other - 1]}, {cost[other]:.1f} |"
                )
                if before is not None:
                    earlier_rows.append(
                        f"| {route} | {LIGHT[light_off]} | {cells} | {before:.1f} | {cost[1]:.1f} |"
                    )
    if not drift["A-plus"] or not drift["A"]:
        return [], []

    def share(n: int) -> str:
        return "every case" if n == cases else f"{n} of the {cases} cases"

    fitted_text = (
        "beats neither rival in any case"
        if fitted_beats_any == 0
        else f"beats at least one rival in {share(fitted_beats_any)}"
    )

    def largest(found: list[str]) -> str:
        if not found:
            return f"in all {cases} cases"
        return f"in {cases - len(found)} of the {cases} cases, the exception being " + " and ".join(
            found
        )

    earlier_lines = (
        [
            "The error budget's numbers were recomputed under D-108, which reads the start "
            "position from bins up to the end of the read window only. The earlier run read it "
            "from the projection smoothed on both sides, which also weighed the bins after the "
            "read (T-T13). Leaving only the position fitted cost "
            f"{min(position['before']):.1f} to {max(position['before']):.1f} then and costs "
            f"{min(position['after']):.1f} to {max(position['after']):.1f} now, row by row in the "
            "table. Before D-108 the position was the largest single cost "
            f"{largest(exceptions['before'])}.",
            "",
            "| Route | Light off at | Cells | Cost of the position alone before D-108 | "
            "Cost of the position alone now |",
            "|---|---|---|---|---|",
            *earlier_rows,
            "",
        ]
        if position["before"]
        else []
    )
    return [
        "## Headline",
        "",
        "On the toy's two_wells landscape the store is the right model, the landscape fit is "
        "adequate (leaving "
        f"only the drift fitted costs A-plus {min(drift['A-plus']):.1f} to "
        f"{max(drift['A-plus']):.1f} in log-likelihood against up to {max(drift['A']):.1f} "
        "for Route A, evidence for A-plus), and the position decode from spikes is the "
        "limiting step (T-T11, D-107). With every quantity of the switching prediction "
        f"taken from the truth, the store beats both rivals in {share(true_wins)} below. With "
        f"every quantity fitted it {fitted_text}. Leaving only the position fitted costs more "
        "log-likelihood than leaving any other single step fitted "
        f"{largest(exceptions['after'])}. The error-budget section gives every step, and the "
        "section Earlier versions of the read gives the costs before D-108.",
        "",
        "| Route | Light off at | Cells | Every step fitted: store, single_well, cue_driven | "
        "Every step true: store, single_well, cue_driven | Cost of the position alone | "
        "Cost of the drift alone | Largest step alone other than the position |",
        "|---|---|---|---|---|---|---|---|",
        *rows,
        "",
    ], earlier_lines


def _budget_section(tag: str, stamp: str) -> list[str]:
    records = _ablation(tag)
    if not records:
        return []
    commits = sorted({r["commit"] for r in records})
    stamp = f"grid seed 0, commit {', '.join(c[:7] for c in commits)}, config hash " + ", ".join(
        sorted({r["config_hash"] for r in records})
    )
    png = OUT / "figures" / f"error_budget_{tag}.png"
    _budget_figure(records, png, stamp)
    out = [
        "## Error budget of the switching prediction (T-T11)",
        "",
        "The switching prediction rests on seven estimated quantities: the position from "
        "spikes, the scaling to +1 and -1, the drift, the noise, the light timing, the ridge "
        "reference and the forward simulation. Each run takes the truth at steps 1 to k and the "
        "fitted quantity after, so the gain from k - 1 to k is what fitting step k costs once "
        "the steps before it are true. A second set takes the truth everywhere except one "
        "fitted step. True quantities are expressed in the coordinates the position steps "
        "produce, and the rivals share every step except their own drift and noise "
        "(`intention.bio.toy.ablation`). Every scored silenced trial of the two_wells sessions "
        "is pooled.",
        "",
        f"![Error budget of A-plus's switching prediction. {stamp}](figures/{png.name})",
        "",
    ]
    for route in ("A-plus", "A"):
        for light_off in ("full_end_s", "off_s"):
            for cells in BUDGET_CELLS:
                rows = _budget(records, route, light_off, cells)
                if rows:
                    out += [
                        f"### {route}, {cells} cells, light off at {LIGHT[light_off]}",
                        "",
                        *_budget_table(rows),
                        "",
                    ]
    return [
        *out,
        *_decoder_section(tag),
        *_noise_section(tag),
        *_instrument_section(tag),
        *_d114_section(),
    ]


#: D-114's pooled test of the instrument at 20 ms: the instrument's run at 7f4b3bd and the
#: ceiling over all five seeds at c6db226, read as committed (decision 1).
D114 = {
    "instrument": "ablation_pooled_test_A-plus_tuned_filter_multi_lag.jsonl.gz",
    "noise": "decode_error_pooled_test_multi_lag.jsonl.gz",
    "ceiling": "ablation_pooled_test_ceiling_A-plus_multi_lag.jsonl.gz",
}


def _d114_section() -> list[str]:
    """D-114's pooled test at 20 ms, decision 1's evidence, from its committed records."""
    paths = {k: RUNS / v for k, v in D114.items()}
    if not all(p.exists() for p in paths.values()):
        return []
    fitted = {r["seed"]: r for r in _load(paths["instrument"]) if r["configuration"] == "true to 0"}
    true = {r["seed"]: r for r in _load(paths["ceiling"]) if r["configuration"] == "true to 7"}
    noise = {r["seed"]: r["noise"]["tuned"]["fit"]["multi_lag"] for r in _load(paths["noise"])}
    first = _load(paths["noise"])[0]

    def lls(r: dict[str, Any] | None) -> str:
        if r is None:
            return "no prediction"
        return ", ".join(f"{r['models'][m]['log_likelihood']:.1f}" for m in MODELS)

    rows = [
        [seed, f"{noise[seed]['slope']:.6f}", "none" if noise[seed]["sigma"] is None
         else f"{noise[seed]['sigma']:.3f}", lls(fitted.get(seed)), lls(true.get(seed))]
        for seed in sorted(noise)
    ]  # fmt: skip
    fitted_sum = {m: sum(r["models"][m]["log_likelihood"] for r in fitted.values()) for m in MODELS}
    true_sum = {m: sum(r["models"][m]["log_likelihood"] for r in true.values()) for m in MODELS}
    undefined = [s for s in sorted(noise) if noise[s]["sigma"] is None]
    commits = sorted({r["commit"][:7] for p in paths.values() for r in _load(p)})
    return [
        "## D-114's pooled test at 20 ms",
        "",
        "Decision 1's evidence. D-114 ran one pooled test of the instrument on two_wells at "
        f"{first['trials']} trials, sigma {first['sigma']:g}, {first['cells']} cells and 5 seeds, "
        "at 20 ms bins, with the tuned filtered read, the multi-lag sigma and the light off at "
        "the end of the ramp, scored by switching. The table copies the committed records "
        "(7f4b3bd for the instrument, c6db226 for the ceiling over all five seeds) and nothing "
        "is rerun. The slope is the multi-lag line's on the tuned decode the dynamics are "
        "fitted on, in the true position's units squared per bin, and sigma its noise against "
        f"the truth's {first['sigma']:g}. A seed whose slope is negative has no sigma, so its "
        "filter has no dynamics and the instrument makes no prediction.",
        "",
        report.table(
            [
                "Seed",
                "Multi-lag slope",
                "Sigma",
                "Every step fitted: store, single_well, cue_driven",
                "Every step true: store, single_well, cue_driven",
            ],
            rows,
        ),
        f"The slope was negative in {len(undefined)} of {len(noise)} sessions, seed "
        f"{', '.join(str(s) for s in undefined)}. Summed over the {len(fitted)} seeds with a "
        "prediction, the switching log-likelihoods with every step fitted were "
        + ", ".join(f"{fitted_sum[m]:.1f}" for m in MODELS)
        + f" for the store, single_well and cue_driven, and with every step true, summed over "
        f"all {len(true)}, "
        + ", ".join(f"{true_sum[m]:.1f}" for m in MODELS)
        + f". Records at commit {', '.join(commits)} (T-T17).",
        "",
    ]


def _ridge_answer(records: list[dict[str, Any]]) -> list[str]:
    """For two_wells at the two largest cell counts: per variant, the sessions whose true
    ridge lies inside the data, and the summed log-likelihoods against the rivals."""
    rows = []
    for k in report.cell_counts(records)[-2:]:
        for route, light_off in _variants(records):
            mine = [
                r
                for r in _of(records, route, light_off)
                if r["landscape"] == "two_wells" and r["cells"] == k
            ]
            covered = [c for r in mine if (c := report.ridge_covered(r)) is not None]
            sw = [r["switching"] for r in mine if "switching" in r]
            lls = [round(sum(s[m]["log_likelihood"] for s in sw), 1) for m in MODELS]
            beats = "yes" if lls[0] > max(lls[1:]) else "no"
            rows.append(
                [k, route, LIGHT[light_off], f"{sum(covered)} of {len(covered)}", *lls, beats]
            )
    return [
        report.table(
            [
                "cells",
                "route",
                "light off",
                "ridge inside the data",
                *[f"log-likelihood, {m}" for m in MODELS],
                "store beats both",
            ],
            rows,
        )
    ]


def build(tag: str) -> str:
    records = [r for path in sorted(RUNS.glob(f"grid_{tag}_*.jsonl.gz")) for r in _load(path)]
    sweep = _load(RUNS / f"laser_sweep_{tag}.jsonl.gz")
    first = records[0]
    seeds = sorted({r["seed"] for r in records})
    commits = sorted({r["commit"] for r in records})
    hashes = sorted({r["config_hash"] for r in records})
    st = first["settings"]
    tolerances = tuple(
        float(k.split("_", 1)[1])
        for k in next(r for r in records if "recovery" in r)["recovery"]
        if k.startswith("tol_")
    )
    seed_text = (
        f"grid seed {seeds[0]}" if len(seeds) == 1 else f"grid seeds {seeds[0]} to {seeds[-1]}"
    )
    stamp = (
        f"{seed_text}, commit {', '.join(c[:7] for c in commits)}, config hash {', '.join(hashes)}"
    )
    figures = OUT / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    two_wells = [r for r in records if r["landscape"] == "two_wells"]
    headline, earlier = _headline(tag)
    calibration_png = figures / f"calibration_matched_{tag}.png"
    _calibration_figure(two_wells, calibration_png, stamp)
    drift_png = figures / f"drift_held_out_{tag}.png"
    _drift_figure(two_wells, drift_png, stamp)

    route_a = _of(records, "A", "full_end_s")
    sessions = {(r["landscape"], r["trials"], r["sigma"]): r["cap"] for r in route_a}
    cells = sum(c["cells"] for c in sessions.values())
    above = sum(c["baseline_above_cap"] for c in sessions.values())
    reach = sum(c["rate_reaches_cap"] for c in sessions.values())
    source = (
        "draft comes from the --small run" if tag == "small" else "report comes from the full grid"
    )
    parts = [
        "# Toy mouse report" + (" (draft)" if tag == "small" else ""),
        "",
        report.OPENING,
        "",
        *_ceiling_finding(tag),
        *_path_section(),
        *_ceiling(tag),
        f"This {source}: {len(sessions)} sessions, one per landscape, trial count and noise "
        f"level, each scored at {len(report.cell_counts(records))} cell counts, {stamp}. It "
        "covers Route A and A-plus, each with light off read at the end of full power and at "
        "the end of the ramp (D-90). Route B and the full sweep of decision candidates come "
        "later, so no decision is recommended yet. Built by `scripts/bio/build_toy_report.py` "
        "from `reports/toy/runs/`.",
        "",
        "Route A's invented wells, its unobserved ridge and its weak switching prediction, "
        "below, are findings about the method, not bugs (T-T01 to T-T03, D-90). A-plus and "
        "Route B are the two responses to the unobserved ridge.",
        "",
        *headline,
        "## Methods",
        "",
        f"Each session simulates the ball by Euler-Maruyama at 1 ms under one of six "
        f"landscapes, with a quarter of each side's trials silenced under the half_delay "
        f"protocol and the push strength g = {first['g']:g} (D-84). Each session draws 400 "
        "cells, and each cell count draws its own subsample. Route A counts spikes per bin "
        "as one Poisson draw whose mean is the rate summed over the bin's 1 ms steps, which "
        "has the same distribution as summing the 1 ms counts (D-89). The training trials that "
        "build the coding direction are never reused for the drift fit, and every record "
        "lists its training split (D-89). The real-data held-out test will need the same "
        "separation.",
        "",
        f"Route A's settings here: bins of {st['bin_s'] * 1000:g} ms smoothed by a Gaussian "
        f"of {st['smooth_bins']:g} bin, a training fraction of {st['train_fraction']:g}, the "
        f"last {st['window_s'] * 1000:g} ms of the delay, rescaling on its last "
        f"{st['end_s'] * 1000:g} ms, {st['bins']} drift bins with at least {st['min_pairs']} "
        "pairs each, and a cubic smoothing spline. The true points are mapped onto the "
        "projection's axis by a line fitted to the true z, used for scoring only. On "
        "two_wells_deepening the truth is the landscape at the middle of the fit's window.",
        "",
        "Each session's silenced trials split at random, equal by side, into a fit half and "
        "a score half, and every record lists the split (D-91). A-plus adds to the drift fit "
        "the recovery phase of each fit-half trial, the pairs from the first bin that starts "
        "at or after its measured light off to the go cue, from positions only. Tests show its "
        "drift estimate is unchanged when the silenced trials' simulated outcomes are "
        "shuffled, and that it reads no score-half trial. Switching is scored on the score "
        "half only, for every variant.",
        "",
        "The switching prediction gives each silenced trial a fake raised-cosine trace at the "
        "default noise, reads it with rule C6, takes the fitted position over the 50 ms after "
        "the measured light off, and runs 1,000 forward runs from there to the go cue under "
        "each model. Each run is classified by the truth's rule in the fit's own coordinates "
        "(D-91): rewind when it ends within 0.2 of the trial's fitted position at sample "
        "onset, otherwise pause when it ends within 0.2 of zero, otherwise recover or switch "
        "by its side of the reference against the trial's side at light onset. A trial's "
        "predicted switch probability is its share of runs classified switch, and its "
        "predicted class is the class with most runs.",
        "",
        "## The ridge and the switching prediction on two_wells",
        "",
        "Per variant, at the two largest cell counts: the sessions whose true ridge lies inside "
        "the fit's binned range and outside its widest empty stretch, and the summed "
        "log-likelihood of the silenced trials' outcomes under the store and both rivals.",
        "",
        *_ridge_answer(records),
        "## Recovery",
        "",
        "Each cell gives, over the sessions of that landscape and cell count, the fits that "
        "found the right number of stable points / invented a stable point / missed one / "
        "found every true ridge and invented none. Wall bowls and neutral stretches are not "
        "counted. The headline tolerance is 0.25.",
        "",
    ]
    for route, light_off, label in FITS:
        mine = _of(records, route, light_off)
        shift = report.tolerance_shift(mine, tolerances)
        parts += [f"### {label}", ""]
        for tol in sorted(tolerances, key=lambda t: (t != 0.25, t)):  # the headline first
            parts += [f"Match tolerance {tol:g}:", "", report.recovery_table(mine, tol)]
        parts += [
            "Median absolute error of the found bottoms / ridges at the headline tolerance:",
            "",
            report.errors_table(mine, 0.25),
            f"Between tolerances {min(tolerances):g} and {max(tolerances):g}, the share of "
            f"fits that invented or missed a stable point changes by up to {shift:.2f}.",
            "",
            "Where the data reach: the median widest empty stretch of the binned range, and "
            "the fits whose mapped true ridge lies inside it.",
            "",
            report.coverage_table(mine),
        ]
    parts += [
        f"![Fitted drift bins on two_wells at the largest cell count against the true drift, "
        f"for each fit. {stamp}.](figures/{drift_png.name})",
        "",
        "## Silenced trials by outcome",
        "",
        "Pause and rewind as the simple store produces them on the toy, per session (D-89).",
        "",
        report.outcomes_table(route_a),
        "## Margin and lifetime",
        "",
        "A margin is a bottom's distance to the ridge over the bottom-to-bottom distance, so "
        "the true margins of both landscapes are 0.5. Each cell gives the narrower fitted "
        "margin, median over sessions, with the number of fits that had two bottoms and a "
        "ridge between them. Lifetimes are the median first-passage time between the bottoms "
        "over 1,000 runs from each, capped at 60 s, as the median over the three trial counts "
        "with the number of fits that had two bottoms.",
        "",
    ]
    for route, light_off, label in FITS:
        mine = _of(records, route, light_off)
        parts += [
            f"### {label}",
            "",
            report.margin_table(mine),
            report.lifetime_table(mine),
        ]
    parts += ["## Switching prediction on two_wells", ""]
    for route, light_off in _variants(two_wells):
        mine = _of(two_wells, route, light_off)
        parts += [
            f"### {route}, light off at {LIGHT[light_off]}",
            "",
            report.switching_table(mine),
            "Four-class confusion, pooled per cell count. Each cell gives, for one true class, "
            "the trials predicted rewind / pause / recover / switch.",
            "",
            report.confusion_table(mine),
            report.calibration_table(mine),
        ]
    parts += [
        f"![Calibration of the predicted switch probability on two_wells, store and both "
        f"rivals, per variant. {stamp}.](figures/{calibration_png.name})",
        "",
        "## Laser threshold sweep",
        "",
        f"Rule C6 on {sweep[0]['traces']} noisy fake traces per kind and noise level. At its "
        "default thresholds (10%, 90%, 0.1 mW, 2 ms):",
        "",
        report.laser_table(sweep, DEFAULTS),
        "The rise count's median absolute error against the rise wait:",
        "",
        report.rise_wait_table(sweep, DEFAULTS),
        *[f"{note}\n" for note in report.SWEEP_NOTES],
        "## Observations on this draft",
        "",
    ]
    for route, light_off, label in FITS:
        lines = report.observations(
            _of(records, route, light_off), sweep, label, explain=route == "A"
        )
        parts += [f"### {label}", "", *[f"- {line}" for line in lines], ""]
    parts += [
        "Between the fits: A-plus puts the ridge of two_wells inside the data, but at 10 to 40 "
        "cells it finds both bottoms in fewer sessions than Route A, and it still invents "
        "wells on the rivals. On switching, the cue_driven rival is refitted on the same "
        "pooled pairs as the store, and the silenced trials' recovery phases drift towards "
        "their cued side, which a drift by side describes. Both are proposals.",
        "",
    ]
    lean = [report.overprediction(_of(two_wells, r, o)) for r, o in _variants(two_wells)]
    shares = [report.middle_share(_of(two_wells, r, o)) for r, o in _variants(two_wells)]
    mid = [v for x in shares for m, v in x.items() if m in MODELS]
    true_mid = shares[0]["true"]
    means = [v for x in lean for m, v in x.items() if m in MODELS]
    parts += [
        "With the runs classified like the truth, the mean predicted switch probability on "
        f"two_wells lies between {min(means):.2f} and {max(means):.2f} across models and "
        f"variants, against an observed switch fraction of {lean[0]['observed']:.2f} on the "
        "scored trials. In the run at dd6f1d6, before D-91, every run that ended across the "
        "reference counted as a switch, and the predictions lay between 0.44 and 0.49 against "
        "0.26.",
        "",
        "The models rarely name rewind or pause as a trial's most likely class: across "
        "variants and cell counts, they predict it for "
        f"{min(mid):.0%} to {max(mid):.0%} of the scored trials, while "
        f"{true_mid:.0%} of them truly ended so. A proposal: runs that start near the middle "
        "spread out over the second before the go cue, so few of them stay within 0.2 of the "
        "start or of zero.",
        "",
    ]
    parts += [
        "## Decision recommendations",
        "",
        report.decisions_markdown(),
        "## Four-class confusion of the store per grid cell",
        "",
        "Each cell gives, for one true class, the scored trials the store predicted rewind / "
        "pause / recover / switch. The rivals' confusions per grid cell are in the records.",
        "",
        *[
            f"### {route}, light off at {LIGHT[light_off]}\n\n"
            + report.confusion_grid(_of(two_wells, route, light_off))
            for route, light_off in _variants(two_wells)
        ],
        *_budget_section(tag, stamp),
        "## Route comparison",
        "",
        "Route B is not built yet. It comes next, after its boundary conditions are recorded "
        "in the ledger.",
        "",
        "## Known limits",
        "",
        report.known_limits_markdown().rstrip("\n"),
        f"- Rates are capped at 80 Hz. Of the {cells:,} cells drawn in these sessions, "
        f"{above:,} ({above / cells:.1%}) have a baseline above the cap and {reach:,} "
        f"({reach / cells:.1%}) reach it somewhere on [-1.5, 1.5], where the cap flattens "
        "their tuning.",
        "- Switching is scored on half the silenced trials of each session, so its counts "
        "are half what the whole set would give (D-91).",
        "- Li's recordings sit below the instrument's working range. The path test failed at "
        "20 cells (T-T14), and over Li's 58 analysable sessions the median of each session's "
        "median units recording is 15.5. Decision 5 applies to Li, and at 40 units recording it "
        "leaves 101 of Li's trials, all in one session, so no position-based outcome runs on Li "
        "under the preregistration (section 9, D-129). This is a limit of the recordings, not of "
        "the model. Li's part in Phase 1 is the reproductions, the silencing-trace work and the "
        "cross-dataset checks, and Chen 2021 is the second dataset for the position-based "
        "outcomes.",
        "",
        *_earlier_section(tag, earlier),
    ]
    return "\n".join(parts)


def _earlier_section(tag: str, earlier: list[str]) -> list[str]:
    """The passages about the read before D-108, which closes the report (D-129)."""
    pre = OUT / "figures" / f"error_budget_{tag}_pre_d108.png"
    figure = (
        [
            f"The earlier figure, [{pre.name}](figures/{pre.name}), predates D-108: its "
            "linear reads came from the projection smoothed on both sides, which weighed the "
            "bins after the read window (T-T13). It is kept in the records and not redrawn.",
            "",
        ]
        if pre.exists()
        else []
    )
    if not earlier and not figure:
        return []
    return [
        "## Earlier versions of the read",
        "",
        "The first error budget read the position at light off from bins after the read "
        "window. The leak is T-T13 in `docs/bio/traps.md`, the rule that closed it D-108, and "
        "the fix and the rerun D-109. The earlier run's records are in "
        "`reports/toy/runs/pre_d108/`.",
        "",
        *earlier,
        *figure,
    ]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--tag", default="small")
    args = ap.parse_args(argv)
    text = build(args.tag)
    path = OUT / "toy_mouse_report.md"
    path.write_text(text, encoding="utf-8")
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
