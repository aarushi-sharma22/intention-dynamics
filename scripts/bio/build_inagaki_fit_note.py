"""Build the stage 7 note of the Inagaki fit from its run file, with the figures section 8 names:
the lag-variance curves of the multi-lag noise and the fitted drifts (#128).

Reads reports/bio/inagaki_fit/runs/fit.json.gz and writes reports/bio/inagaki_fit/fit_note.md, with
figures under reports/bio/inagaki_fit/figures/. Every number comes from the run file. The note
reports the fit and does not read it against the law, which waits for the held-out score (D-127).
Figures are committed only after Aarushi has seen them (D-37).

    uv run python scripts/bio/build_inagaki_fit_note.py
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
from scipy.interpolate import UnivariateSpline

from intention.bio.data.registry import REPO_ROOT
from intention.bio.fit import secondary
from intention.bio.reproduction.inagaki import bootstrap_sem

OUT = REPO_ROOT / "reports" / "bio" / "inagaki_fit"
INK, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
SERIES = ("#2a78d6", "#eb6834", "#1baf7a")  # palette slots 1 to 3, as the toy report
COLUMNS = 7
RESAMPLES = 1000
SEED = 20261022


def _style(ax: Any) -> None:
    ax.set_facecolor(SURFACE)
    ax.grid(color=GRID, lw=0.5)
    ax.tick_params(colors=MUTED, labelsize=6)
    for spine in ax.spines.values():
        spine.set_color(GRID)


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


def _grid(n: int) -> tuple[Any, np.ndarray]:
    rows = int(np.ceil(n / COLUMNS))
    fig, axes = plt.subplots(rows, COLUMNS, figsize=(2.3 * COLUMNS, 2.0 * rows), squeeze=False)
    fig.patch.set_facecolor(SURFACE)
    for ax in axes.ravel()[n:]:
        ax.axis("off")
    return fig, axes.ravel()


def noise_figure(sessions: list[dict[str, Any]], path: Path, stamp: str) -> None:
    """Variance of the position change against lag per session, with the line through lags 1
    to 8 whose slope is sigma^2 dt and whose intercept is 2R (D-125)."""
    fig, axes = _grid(len(sessions))
    lags = np.arange(1, 9)
    for ax, s in zip(axes, sessions, strict=False):
        _style(ax)
        n = s["noise"]
        ax.plot(lags, n["variances"], "o", ms=3.5, color=SERIES[0])
        ax.plot(lags, n["intercept"] + n["slope"] * lags, color=MUTED, lw=1)
        ratio = n["ratio"]
        ax.set_title(
            f"{s['session']}\nsigma {_fmt(n['sigma'])}, R {_fmt(n['R'])}, ratio {_fmt(ratio)}",
            fontsize=6, color=INK,
        )  # fmt: skip
        ax.set_xticks(lags)
    for ax in axes[-COLUMNS:]:
        ax.set_xlabel("lag in bins of 50 ms", color=INK, fontsize=6)
    for ax in axes[::COLUMNS]:
        ax.set_ylabel("variance, position units squared", color=INK, fontsize=6)
    fig.suptitle(
        "Variance of the decoded position's change against lag, on each session's fitting bins, "
        f"with the least-squares line through lags 1 to 8. {stamp}",
        fontsize=7, color=INK,
    )  # fmt: skip
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def _drift_panel(ax: Any, s: dict[str, Any], *, legend: bool = False) -> None:
    _style(ax)
    b = s["bins"]
    c, d = np.asarray(b["centres"]), np.asarray(b["drift"])
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.plot(c, d, "o", ms=3, color=SERIES[0], alpha=0.7, label="binned drift")
    z = np.linspace(s["range"][0], s["range"][1], 200)
    if "weights" in b:
        spline = UnivariateSpline(c, d, w=np.asarray(b["weights"]), k=3, s=float(c.size))
        ax.plot(z, spline(z), color=SERIES[0], lw=1.6, label="store, fitted spline")
    ax.plot(z, -s["single_k"] * z, color=SERIES[1], lw=1.2, label="single_well")
    for side, ls in ((1, "-"), (-1, "--")):
        ax.plot(z, -s["cue_k"] * (z - s["cue_c"] * side), color=SERIES[2], lw=1, ls=ls,
                label=f"cue_driven, {'right' if side == 1 else 'left'} cue")  # fmt: skip
    ax.plot(s["stable"], [0] * len(s["stable"]), "o", ms=5, color=INK, label="stable point")
    ax.plot(s["ridges"], [0] * len(s["ridges"]), "o", ms=5, mfc=SURFACE, mec=INK, label="ridge")
    lim = max(4.0, float(np.nanmax(np.abs(d))) * 1.2) if d.size else 4.0
    ax.set_ylim(-lim, lim)
    if legend:
        ax.legend(frameon=False, fontsize=6, labelcolor=INK, loc="best")


def drift_figure(sessions: list[dict[str, Any]], path: Path, stamp: str) -> None:
    """Each session's binned drift, the store's spline and the two rivals' drifts (D-120)."""
    fitted = [s for s in sessions if not s["failure"]]
    fig, axes = _grid(len(fitted))
    for ax, s in zip(axes, fitted, strict=False):
        _drift_panel(ax, s)
        ax.set_title(s["session"], fontsize=6, color=INK)
    for ax in axes[-COLUMNS:]:
        ax.set_xlabel("position, training ends at -1 and +1", color=INK, fontsize=6)
    for ax in axes[::COLUMNS]:
        ax.set_ylabel("drift per second", color=INK, fontsize=6)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.965), ncol=len(labels),
               frameon=False, fontsize=7, labelcolor=INK)  # fmt: skip
    fig.suptitle(
        "Drift per second against the decoded position in each session: blue the binned drift "
        "and the store's spline, orange single_well, green cue_driven by cue, filled and open "
        f"circles the store's stable points and ridges. {stamp}",
        fontsize=7, color=INK,
    )  # fmt: skip
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def pooled_figure(pooled: dict[str, Any], path: Path, stamp: str) -> None:
    fig, ax = plt.subplots(figsize=(5.2, 3.8))
    fig.patch.set_facecolor(SURFACE)
    _drift_panel(ax, pooled, legend=True)
    ax.set_xlabel("position, training ends at -1 and +1", color=INK, fontsize=7)
    ax.set_ylabel("drift per second", color=INK, fontsize=7)
    ax.set_title(f"All sessions' fitting pairs pooled. {stamp}", fontsize=7, color=INK)
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def _secondary_lines(sessions: list[dict[str, Any]]) -> list[str]:
    fitted = [s for s in sessions if "secondary" in s]
    pooled_ends = [
        x for s in fitted for k in ("right", "left") for x in s["secondary"]["endpoints"][k]
    ]
    lines = [
        "## Secondary outcomes from positions",
        "",
        "Each uses the undisturbed trials and the fit half only. The score half waits for the "
        "scoring step.",
        "",
        "### Bimodality",
        "",
        f"The share of the undisturbed correct drift trials' normalised endpoints between 0.25 and "
        f"0.75, pooled over {len(fitted)} sessions and {len(pooled_ends)} trials, is "
        f"{secondary.middle_share(pooled_ends):.3f}. The endpoint is the mean decoded position "
        "over the last 100 ms of the delay.",
        "",
        "### Funnelling",
        "",
        "Per session and instructed side, the slope of the across-trial variance against time "
        "within the decision-3 window, in position units squared per second, and each model's "
        "predicted rate at the window's first bin, 2 Cov(z, f(z)) + sigma^2.",
        "",
    ]
    rows = []
    for s in fitted:
        for group in ("undisturbed", "fit half"):
            for side in ("right", "left"):
                f = s["secondary"]["funnelling"][group].get(side)
                if f is None:
                    continue
                p = f["predicted_rate"]
                rows.append([s["session"], group, side, f["trials"], f["slope"],
                             p["store"], p["single_well"], p["cue_driven"]])  # fmt: skip
    lines += _table(
        [
            "session",
            "set",
            "side",
            "trials",
            "observed slope",
            "store",
            "single_well",
            "cue_driven",
        ],
        rows,
    )
    lines += [
        "",
        "### The recovery endpoint",
        "",
        "Per power, the time from the end of full power to the centre of the first 50 ms bin "
        "whose fit-half selectivity reaches 80% of the undisturbed drift trials', with the mean "
        f"and its standard error from {RESAMPLES:,} bootstrap resamples of sessions.",
        "",
    ]
    rows = []
    powers = sorted({k for s in fitted for k in s["secondary"]["recovery"] if k != "control"})
    for k, power in enumerate(powers):
        times = [s["secondary"]["recovery"].get(power, {}).get("seconds") for s in fitted]
        entered = [
            s for s in fitted if s["secondary"]["recovery"].get(power, {}).get("selectivity")
        ]
        found = np.array([t for t in times if t is not None], dtype=float)
        mean, sem = (
            bootstrap_sem(found, RESAMPLES, SEED + k) if found.size > 1 else (np.nan, np.nan)
        )
        rows.append([f"{power} mW", len(entered), found.size, mean, sem])
    lines += _table(
        [
            "power",
            "sessions with two trials a side",
            "sessions that recover",
            "mean (s)",
            "s.e.m. (s)",
        ],
        rows,
    )
    return [*lines, ""]


def _choices(run: dict[str, Any]) -> list[str]:
    """The choices the fit made where the tagged plan is silent or open."""
    sessions = run["sessions"]
    delay = sum(s["removed"]["delay"] for s in sessions)
    lost = [s for s in sessions if not s["noise"]["has_sigma"]]
    kept = run["scored_silenced"] - sum(s["score half"] for s in lost)
    low = run["scored_by_power"].get("0.2 mW", 0)
    return [
        "## Choices the plan does not settle",
        "",
        "Each is a choice the fit made where the tagged plan is silent or open, listed for a "
        "ruling before scoring.",
        "",
        "1. One trial clock. Only trials with the silenced trials' 2 s delay enter, the delay the "
        "authors' random-delay code selects for its panels by trial type (section 2, T-I17). In "
        f"the fitted sessions this leaves out {delay:,} trials of other delays, all in the "
        "random-delay sessions. The other course is to cut every trial back from its go cue and "
        "keep the delays long enough to hold the decision-3 window.",
        "2. Units. A unit outside its recording span counts as unrecorded on that trial, in the "
        "tuning curves and in the likelihood, and takes its mean rate in Route A's initial "
        "projection. Every unit in the files counts as passing the authors' isolation, since the "
        "files hold the single units the authors sorted and no isolation field (T-I14).",
        "3. Recovery pairs run from light off to the go cue, as `projection.fit_on_positions` "
        "takes them and as the toy's path test fitted them. Section 8's sentence can also be "
        "read as limiting them to the decision-3 window. The multi-lag noise uses the window "
        "only, as `projection.fitting_bins` does.",
        "4. The sigma gate. D-126's gate compares sigma with the truth, which real data lacks, so "
        "the gate column applies its treatment: a sigma exists (D-123) and the ratio is at most "
        "the proposed 200.",
        "5. Power levels. Each session's drift pools the fit half's 0.2 and 0.3 mW recovery "
        "phases. Section 7 leaves open whether the path score pools them. Scored alone, 0.2 mW "
        f"holds {low} trials, below the minimum of 250.",
        f"6. Sessions without a sigma. {' and '.join(s['session'] for s in lost)} have a negative "
        "multi-lag slope, so D-123 leaves their "
        f"{sum(s['score half'] for s in lost)} score-half trials out of the pooled score, which "
        f"then holds {kept}.",
        "7. Early licks. A silenced trial with an early lick has no inferred light off (D-82), so "
        "it leaves the analysis set in both halves alike. Its blank timing shows that class "
        "although the lock hides the outcome.",
        "8. The secondary outcomes use the undisturbed trials and the fit half only. The recovery "
        "endpoint reads the tuned decode in 50 ms bins on every fit-half trial, where Stage 2 "
        "read the authors' projection in 100 ms windows on correct and incorrect trials only. The "
        "funnelling rate is evaluated on decoded positions, whose variance includes the reading "
        "error R.",
        "",
    ]


def build() -> str:
    with gzip.open(OUT / "runs" / "fit.json.gz", "rt", encoding="utf-8") as fh:
        run = json.load(fh)
    sessions = run["sessions"]
    stamp = f"Inagaki, commit {run['commit'][:7]}"
    figures = OUT / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    noise_figure(sessions, figures / "noise_lags.png", stamp)
    drift_figure(sessions, figures / "drift.png", stamp)
    if not run["pooled"]["failure"]:
        pooled_figure({**run["pooled"], "failure": ""}, figures / "drift_pooled.png", stamp)

    gate = [s["noise"] for s in sessions]
    rows = []
    for s in sessions:
        n, t = s["noise"], s["trials"]
        rows.append([
            s["session"], s["units"],
            f"{t['training']} / {t['drift']} / {t['fit half']} / {s['score half']}",
            n["R"], n["sigma"], n["ratio"], n["gate_pass"],
            s.get("ridge_inside") if not s["failure"] else f"no fit: {s['failure']}",
            s.get("margin"), s.get("lifetime_s"),
        ])  # fmt: skip
    detail = [
        [s["session"], s.get("range"), s.get("stable"), s.get("ridges"), s.get("single_k"),
         s.get("cue_k"), s.get("cue_c"), s.get("store_edf"), s["recovery_pairs"]]
        for s in sessions
    ]  # fmt: skip
    p = run["pooled"]
    lines = [
        "# Inagaki fit, stages 1 to 6: the status before scoring",
        "",
        f"Run at commit {run['commit'][:7]} on the plan tagged {run['tag']} (D-128, #128), "
        f"finished {run['finished']} in {run['seconds']} s. The held-out list's SHA-256 matched "
        "the preregistration on every read. The held-out scoring function was not called (D-127). "
        "This note reports the fit and does not read it against the law.",
        "",
        "## Stage 1, the analysis set",
        "",
        f"The score half holds {run['scored_silenced']} silenced trials at 0.2 and 0.3 mW, "
        + ", ".join(f"{v} at {k}" for k, v in sorted(run["scored_by_power"].items()))
        + ", against the minimum of 250 in section 9. The counts by session and rule are in "
        "`analysis_set.md`.",
        "",
        "## Stages 2 to 5, per session",
        "",
        "Positions are in the rescaled decode's units, where the training trials' mean over the "
        "last 100 ms of the delay is +1 on right trials and -1 on left. Trials are training / "
        "drift / fit half / score half. R is the reading error, half the multi-lag intercept, in "
        "position units squared, and sigma the multi-lag noise per square root of a second. The "
        f"ratio is the intercept over the slope, in bins. A session passes the gate when its slope "
        f"is positive, so that it has a sigma (D-123), and its ratio is at most "
        f"{run['ratio_limit']:g}, the threshold section 8 proposes and leaves unfixed. The margin "
        "is the narrower of the two, and the lifetime the median first passage between the two "
        "bottoms in seconds, both only where the store has two bottoms and a ridge between them.",
        "",
        *_table(
            [
                "session",
                "units",
                "trials",
                "R",
                "sigma",
                "ratio",
                "gate pass",
                "ridge inside the data",
                "margin",
                "lifetime (s)",
            ],
            rows,
        ),
        "",
        f"Sessions with a sigma: {sum(g['has_sigma'] for g in gate)} of {len(gate)}. Flagged above "
        f"the ratio: {sum(g['flagged'] for g in gate)}. Passing the gate: "
        f"{sum(g['gate_pass'] for g in gate)} of {len(gate)}.",
        "",
        "The fitted landscapes: the binned range, the store's stable points and ridges, "
        "single_well's k, cue_driven's k and c, the store's effective degrees of freedom, its "
        "nested penalty (D-116), and the fit half's recovery pairs.",
        "",
        *_table(
            [
                "session",
                "range",
                "stable",
                "ridges",
                "single_well k",
                "cue_driven k",
                "cue_driven c",
                "store edf",
                "recovery pairs",
            ],
            detail,
        ),
        "",
        "Pooled over sessions, as a description only: sigma "
        f"{_fmt(p['noise'].get('sigma'))}, R {_fmt(p['noise'].get('intercept', np.nan) / 2)}, "
        f"stable points {_fmt(p['stable'])}, ridges {_fmt(p['ridges'])}, margins "
        f"{_fmt(p['margins'])}, lifetime {_fmt(p['lifetime_s'])} s, single_well k "
        f"{_fmt(p['single_k'])}, cue_driven k {_fmt(p['cue_k'])} and c {_fmt(p['cue_c'])}.",
        "",
        "![Lag-variance curves](figures/noise_lags.png)",
        "",
        "![Fitted drifts](figures/drift.png)",
        "",
        "![Pooled drift](figures/drift_pooled.png)",
        "",
        *_secondary_lines(sessions),
        *_choices(run),
    ]
    text = "\n".join(lines)
    (OUT / "fit_note.md").write_text(text, encoding="utf-8")
    return text


if __name__ == "__main__":
    build()
    print(f"wrote {(OUT / 'fit_note.md').relative_to(REPO_ROOT)}")
