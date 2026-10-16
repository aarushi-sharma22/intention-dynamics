"""Build the toy mouse report from the run records (Stage 1 brief, section 5).

Reads reports/toy/runs/grid_<tag>.jsonl.gz and laser_sweep_<tag>.jsonl.gz and writes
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
from intention.bio.toy import report
from intention.bio.toy.config import load_config
from intention.bio.toy.landscapes import make
from intention.bio.toy.predict import MODELS

RUNS = REPO_ROOT / "reports" / "toy" / "runs"
OUT = REPO_ROOT / "reports" / "toy"
INK, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
SERIES = ("#2a78d6", "#eb6834", "#1baf7a")  # palette slots 1 to 3
DEFAULTS = {"edge": 0.1, "full": 0.9, "floor_mw": 0.1, "min_dip_s": 0.002}


def _load(path: Path) -> list[dict[str, Any]]:
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _calibration_figure(records: list[dict[str, Any]], path: Path, caption: str) -> None:
    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    ax.plot([0, 1], [0, 1], color=MUTED, lw=0.8, ls="--")
    for model, colour in zip(MODELS, SERIES, strict=True):
        bins = report.calibration(records, model)
        if bins:
            xs, ys, _ = zip(*bins, strict=True)
            ax.plot(xs, ys, "o-", color=colour, lw=2, ms=8, label=model)
    ax.set_xlabel("predicted switch probability, decile mean", color=INK, fontsize=9)
    ax.set_ylabel("observed switch fraction", color=INK, fontsize=9)
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.grid(color=GRID, lw=0.5)
    ax.tick_params(colors=MUTED, labelsize=8)
    for spine in ax.spines.values():
        spine.set_color(GRID)
    ax.legend(frameon=False, fontsize=8, labelcolor=INK)
    ax.set_title(caption, fontsize=8, color=INK)
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def _drift_figure(records: list[dict[str, Any]], path: Path, caption: str) -> None:
    """Fitted drift bins on two_wells at the largest cell count, each session in its own
    marker, against the true drift mapped onto the projection's axis."""
    land = make("two_wells", load_config())
    k = max(r["cells"] for r in records)
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    ax.axhline(0, color=MUTED, lw=0.8)
    for r in (r for r in records if r["cells"] == k and "fit" in r):
        alpha, beta = r["fit"]["axis_map"]
        bins = r["fit"]["bins"]
        ax.plot(bins["centres"], bins["drift"], "o", ms=4, color=SERIES[0], alpha=0.6)
        z = np.linspace(-1.5, 1.5, 301)
        ax.plot(alpha + beta * z, beta * land.drift(z), color=SERIES[1], lw=1, alpha=0.6)
    ax.set_xlabel("position on the projection's axis", color=INK, fontsize=9)
    ax.set_ylabel("drift per second", color=INK, fontsize=9)
    ax.set_ylim(-6, 6)
    ax.grid(color=GRID, lw=0.5)
    ax.tick_params(colors=MUTED, labelsize=8)
    for spine in ax.spines.values():
        spine.set_color(GRID)
    ax.set_title(caption, fontsize=8, color=INK)
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def build(tag: str) -> str:
    records = _load(RUNS / f"grid_{tag}.jsonl.gz")
    sweep = _load(RUNS / f"laser_sweep_{tag}.jsonl.gz")
    first = records[0]
    seeds = sorted({r["seed"] for r in records})
    commits = sorted({r["commit"] for r in records})
    hashes = sorted({r["config_hash"] for r in records})
    st = first["settings"]
    tolerances = tuple(
        float(k.split("_", 1)[1]) for k in next(r for r in records if "recovery" in r)["recovery"]
        if k.startswith("tol_")
    )  # fmt: skip
    seed_text = (
        f"grid seed {seeds[0]}" if len(seeds) == 1 else f"grid seeds {seeds[0]} to {seeds[-1]}"
    )
    stamp = (
        f"{seed_text}, commit {', '.join(c[:7] for c in commits)}, config hash {', '.join(hashes)}"
    )
    figures = OUT / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    two_wells = [r for r in records if r["landscape"] == "two_wells"]
    calibration_png = figures / f"calibration_{tag}.png"
    _calibration_figure(two_wells, calibration_png, f"two_wells, all cell counts pooled.\n{stamp}")
    drift_png = figures / f"drift_two_wells_{tag}.png"
    _drift_figure(two_wells, drift_png, f"two_wells, blue fitted bins, orange truth.\n{stamp}")

    sessions = {(r["landscape"], r["trials"], r["sigma"]): r["cap"] for r in records}
    cells = sum(c["cells"] for c in sessions.values())
    above = sum(c["baseline_above_cap"] for c in sessions.values())
    reach = sum(c["rate_reaches_cap"] for c in sessions.values())
    shift = report.tolerance_shift(records, tolerances)
    source = (
        "draft comes from the --small run" if tag == "small" else "report comes from the full grid"
    )
    parts = [
        "# Toy mouse report" + (" (draft)" if tag == "small" else ""),
        "",
        report.OPENING,
        "",
        f"This {source}: "
        f"{len(sessions)} sessions, one per landscape, trial count and noise level, each scored "
        f"at {len(report.cell_counts(records))} cell counts, {stamp}. Route A only. Route B "
        "and the full sweep of decision candidates come later, so no decision is recommended "
        "yet. Built by `scripts/bio/build_toy_report.py` from `reports/toy/runs/`.",
        "",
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
        "The switching prediction gives each silenced trial a fake raised-cosine trace at the "
        "default noise, reads it with rule C6, takes the fitted position over the 50 ms after "
        "the end of full power, and runs 1,000 forward runs to the go cue under each model. A "
        "trial's predicted probability is the fraction of runs that end across the reference "
        "from its position at light onset.",
        "",
        "## Recovery",
        "",
        "Each cell gives, over the sessions of that landscape and cell count, the fits that "
        "found the right number of stable points / invented a stable point / missed one / "
        "found every true ridge and invented none. Wall bowls and neutral stretches are not "
        "counted. The headline tolerance is 0.25.",
        "",
    ]
    for tol in sorted(tolerances, key=lambda t: (t != 0.25, t)):  # the headline first
        parts += [f"### Match tolerance {tol:g}", "", report.recovery_table(records, tol)]
    parts += [
        "Median absolute error of the found bottoms / ridges, on the projection's axis, at the "
        "headline tolerance:",
        "",
        report.errors_table(records, 0.25),
        f"Between tolerances {min(tolerances):g} and {max(tolerances):g}, the share of fits "
        f"that invented or missed a stable point changes by up to {shift:.2f}. The "
        "observations below say where.",
        "",
        "### Where the undisturbed data reach",
        "",
        "Drift is estimated only where undisturbed trials in the late-delay window put the "
        "projection. Each cell gives the median, over sessions, of the widest stretch inside "
        "a fit's binned range that holds no kept bin, in projection units, and then the fits "
        "whose mapped true ridge lies inside that stretch, where the spline's drift is "
        "interpolation.",
        "",
        report.coverage_table(records),
        f"![Fitted drift bins on two_wells at the largest cell count, one marker per session, "
        f"against the true drift mapped onto the projection's axis. {stamp}.]"
        f"(figures/{drift_png.name})",
        "",
        "### Silenced trials by outcome",
        "",
        "Pause and rewind as the simple store produces them on the toy, per session (D-89).",
        "",
        report.outcomes_table(records),
        "## Margin and lifetime",
        "",
        "A margin is a bottom's distance to the ridge over the bottom-to-bottom distance, so "
        "the true margins of both landscapes are 0.5. Each cell gives the narrower fitted "
        "margin, median over sessions, with the number of fits that had two bottoms and a "
        "ridge between them.",
        "",
        report.margin_table(records),
        "Lifetimes are the median first-passage time between the bottoms over 1,000 runs from "
        "each, capped at 60 s. Each cell gives the fitted lifetime, median over the three "
        "trial counts, with the number of fits that had two bottoms.",
        "",
        report.lifetime_table(records),
        "## Switching prediction on two_wells",
        "",
        report.switching_table(two_wells),
        f"![Calibration of the predicted switch probability on two_wells, store and both "
        f"rivals. {stamp}.](figures/{calibration_png.name})",
        "",
        "The same calibration as a table:",
        "",
        report.calibration_table(two_wells),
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
        *[f"- {line}" for line in report.observations(records, sweep)],
        "",
        "## Decision recommendations",
        "",
        report.decisions_markdown(),
        "## Route comparison",
        "",
        "Route B is not built yet. It comes in the third pull request, after its boundary "
        "conditions are recorded in the ledger.",
        "",
        "## Known limits",
        "",
        report.known_limits_markdown().rstrip("\n"),
        f"- Rates are capped at 80 Hz. Of the {cells:,} cells drawn in these sessions, "
        f"{above:,} ({above / cells:.1%}) have a baseline above the cap and {reach:,} "
        f"({reach / cells:.1%}) reach it somewhere on [-1.5, 1.5], where the cap flattens "
        "their tuning.",
        "",
    ]
    return "\n".join(parts)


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
