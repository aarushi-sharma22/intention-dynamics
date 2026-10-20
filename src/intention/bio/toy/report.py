"""Fixed text of the toy mouse report: its opening, its known limits and its notes on the
laser threshold sweep, and the tables the report builds from run records."""

from __future__ import annotations

from typing import Any

import numpy as np

from intention.bio.toy.laser import MEASURES
from intention.bio.toy.predict import MODELS

OPENING = (
    "Nothing in this report is a result about mice. It describes a simulated brain whose "
    "landscape was chosen, run to test the fitting code against a known answer."
)

#: What the toy does not model, each stated as a limit (Stage 1 brief, section 5).
TOY_LIMITS = (
    "The cells carry no non-selective ramp. A cell's rate depends on the ball's position "
    "and on nothing that grows through the delay on its own.",
    "There is no sequential activity. Every cell's rate depends on the ball's position at "
    "the same moment, so no cell fires in a sequence tied to time in the trial.",
    "Spikes are independent given the ball's position, so there is no correlated noise "
    "across cells.",
    "The store is a single variable, z.",
    "The fake sinusoid is a raised cosine, which stays below the 10% line about 5.1 ms per "
    "cycle. Li's real waveform stays below it about 9.4 ms per cycle (T-L25, D-84).",
    "The true rise count is a definition: the number of cycles whose noiseless crest "
    "reaches the 10% line. Near the end of the ramp the crests fade through that line, so a "
    "measured count that differs there is a property of the definition, not an error of "
    "rule C6 (D-88).",
    "The laser noise grows linearly with power, from Li's median before light onset to its "
    "plateau median at the 12 mW peak (D-87). Li's noise was measured only before onset "
    "and on constant-light plateaus, so the line between them is assumed.",
)

#: Route B's limits, which anyone reproducing it will meet (D-91, D-94, T-T05, T-T06).
ROUTE_B_LIMITS = (
    "Route B fits the store only. NeuralFlow cannot fit the constrained rivals without a "
    "change to its code, so Route B is compared with Route A's single_well and cue_driven "
    "fits on the same trials (D-91).",
    "NeuralFlow at commit 508cf7b cannot save a fit to disk. In neuralflow/optimization.py, "
    "Optimization._save_results (lines 472 to 533) creates save_res['results'] at line 508 "
    "and writes to save_res['result'] at lines 513 to 526, so the first save raises a "
    "KeyError, and lines 520 and 524 read the saved parameters from the dict being built. "
    "Route B passes no save path and logs each epoch itself (T-T05, issue #117).",
    "NeuralFlow at commit 508cf7b takes no seed for its minibatch order. In "
    "neuralflow/optimization.py, Optimization.run_optimization (lines 303 to 314) shuffles "
    "the trials with NumPy's global generator. Route B seeds that generator once per "
    "half-fit from the grid seed and records the seed (T-T06, issue #117).",
    "Route B supplies the landscape only. D is not identifiable at these sizes with "
    "NeuralFlow at commit 508cf7b, which clips D at 0.01 after every gradient step "
    "(settings.MINIMUM_D, applied in neuralflow/optimization.py lines 635 to 639), and no "
    "option sets that floor. In Route B's timed fit D reached it by epoch 8 in both halves, "
    "against about 0.021 for the truth. With the floor lowered to 0.001 at runtime, D fell to "
    "that floor at the same epoch (D-97), and over 150 epochs D wandered between 0.010 and "
    "0.133 without settling. Noise and lifetime come from Route A's estimate, which the toy "
    "validates (T-T07, D-98).",
    "NeuralFlow's feature-consistency check gave no usable stopping epoch for two_wells at 100 "
    "cells. At 50 epochs it selected epoch 19, just before a transient divergence at epochs 20 "
    "to 30. At 150 epochs its mirror check flipped half 1 on p0's two nearly equal peaks "
    "(T-T09), and feature complexity fell and then rose again through the run, so models from "
    "different stages were compared. Route B therefore takes each half's result by a "
    "loss-convergence rule with a cap of 200 epochs, proposed for Charlie's review and not yet "
    "fixed, and reports feature consistency as a diagnostic (D-98). On the toy the rule stopped "
    "two_wells at 100 cells at epochs 82 and 105.",
    "Route B drops from a fit any cell that fires no spikes in either half, in both halves, "
    "and records the nominal and used cell counts (D-100). This is a property of the real rate "
    "distribution. The toy's baselines follow the Inagaki card's per-unit mean rates, "
    "log-normal with a median of 3.69 Hz, so a slow cell can stay silent through a half's "
    "trials in the late delay, and NeuralFlow starts such a cell's rate at zero and fails on "
    "its logarithm. Route A keeps such cells, because a zero contributes zero to the "
    "projection, so the two routes differ by those cells.",
)
KNOWN_LIMITS = TOY_LIMITS + ROUTE_B_LIMITS

#: Notes printed with the laser threshold sweep.
SWEEP_NOTES = (
    "The rise-wait grid, 0, 1, 2, 4, 6, 8, 10 and 12 ms, brackets the toy's 5.1 ms and Li's "
    "9.4 ms below the 10% line per cycle (D-86).",
    "The stress level applies Li's plateau 95th percentile in the same way as the default: "
    "the noise grows with power and reaches it at the 12 mW peak (D-87).",
)


def known_limits_markdown() -> str:
    return "\n".join(f"- {limit}" for limit in KNOWN_LIMITS) + "\n"


# --- Tables built from run records --------------------------------------------------------

#: Prereg decisions the toy informs, and the two it does not settle (Stage 1 brief, 5).
DECISIONS = (
    (1, "time bin width"),
    (2, "training and projection fractions"),
    (3, "late-delay window"),
    (5, "minimum units recording a trial"),
    (6, "which moment counts as light off"),
    (8, "read window after light off"),
    (9, "the four thresholds of rule C6"),
    (10, "cell types in the store's variable"),
)
NOT_THE_TOY_S = ((4, "the score and the rule for beating both rivals"), (7, "the 0.1 mW trials"))


def table(header: list[str], rows: list[list[Any]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines) + "\n"


def _order(records: list[dict[str, Any]], key: str) -> list[Any]:
    return sorted({r[key] for r in records})


def cell_counts(records: list[dict[str, Any]]) -> list[int]:
    return _order(records, "cells")


def recovery_table(records: list[dict[str, Any]], tolerance: float) -> str:
    """Per landscape and cell count, over the sessions of the run: how many fits found the
    right number of stable points, invented one, missed one, and found every ridge."""
    landscapes = [n for n in LANDSCAPE_ORDER if n in {r["landscape"] for r in records}]
    cells = _order(records, "cells")
    rows = []
    for name in landscapes:
        row: list[Any] = [name]
        for k in cells:
            mine = [r for r in records if r["landscape"] == name and r["cells"] == k]
            scored = [r["recovery"] for r in mine if "recovery" in r]
            at = [s[f"tol_{tolerance:g}"] for s in scored]
            right = sum(s["right_number"] for s in scored)
            invented = sum(a["stable_invented"] > 0 for a in at)
            missed = sum(a["stable_missed"] > 0 for a in at)
            ridges = sum(a["ridges_missed"] == 0 and a["ridges_invented"] == 0 for a in at)
            failed = len(mine) - len(scored)
            row.append(
                f"{right} / {invented} / {missed} / {ridges}"
                + (f" ({failed} failed)" if failed else "")
            )
        rows.append(row)
    return table(["landscape", *[f"{k} cells" for k in cells]], rows)


def errors_table(records: list[dict[str, Any]], tolerance: float) -> str:
    """Median absolute error of the found bottoms and ridges, per landscape and cell count."""
    landscapes = [n for n in LANDSCAPE_ORDER if n in {r["landscape"] for r in records}]
    cells = _order(records, "cells")
    rows = []
    for name in landscapes:
        row: list[Any] = [name]
        for k in cells:
            at = [
                r["recovery"][f"tol_{tolerance:g}"]
                for r in records
                if r["landscape"] == name and r["cells"] == k and "recovery" in r
            ]
            bottoms = [e for a in at for e in a["bottom_errors"]]
            ridges = [e for a in at for e in a["ridge_errors"]]
            row.append(f"{_median(bottoms)} / {_median(ridges)}")
        rows.append(row)
    return table(["landscape", *[f"{k} cells" for k in cells]], rows)


def tolerance_shifts(
    records: list[dict[str, Any]], tolerances: tuple[float, ...]
) -> list[tuple[str, int, str, float, float]]:
    """For each landscape, cell count and measure (a stable point invented, or missed), the
    share of fits at the smallest and the largest tolerance."""
    lo, hi = min(tolerances), max(tolerances)
    out = []
    for name in [n for n in LANDSCAPE_ORDER if n in {r["landscape"] for r in records}]:
        for k in _order(records, "cells"):
            scored = [
                r["recovery"]
                for r in records
                if r["landscape"] == name and r["cells"] == k and "recovery" in r
            ]
            if not scored:
                continue
            for measure in ("stable_invented", "stable_missed"):
                share = [
                    sum(s[f"tol_{t:g}"][measure] > 0 for s in scored) / len(scored)
                    for t in (lo, hi)
                ]
                out.append((name, k, measure, share[0], share[1]))
    return out


def tolerance_shift(records: list[dict[str, Any]], tolerances: tuple[float, ...]) -> float:
    """The largest change in any share given by ``tolerance_shifts``."""
    return max((abs(b - a) for *_, a, b in tolerance_shifts(records, tolerances)), default=0.0)


def empty_stretch(record: dict[str, Any]) -> tuple[float, bool | None]:
    """The widest stretch inside a fit's binned range that holds no kept bin, in
    projection units, and whether the mapped true ridge lies in it (None without a ridge)."""
    centres = np.asarray(record["fit"]["bins"]["centres"])
    if centres.size < 2:  # a stretch needs two bins
        return float("nan"), None
    steps = np.diff(centres)
    width = float(steps.min())
    i = int(np.argmax(steps))
    stretch = float(steps[i] - width)
    stretch = 0.0 if stretch < 1e-9 else stretch  # equal steps differ only by rounding
    ridges = record["recovery"]["true_ridges_mapped"]
    if not ridges:
        return stretch, None
    inside = stretch > 0 and any(centres[i] < r < centres[i + 1] for r in ridges)
    return stretch, bool(inside)


def ridge_covered(record: dict[str, Any]) -> bool | None:
    """Whether the mapped true ridge lies inside the fit's binned range and outside its
    widest empty stretch. None for a landscape without a ridge or a failed fit."""
    if "recovery" not in record or not record["recovery"]["true_ridges_mapped"]:
        return None
    lo, hi = record["fit"]["range"]
    inside = all(lo < r < hi for r in record["recovery"]["true_ridges_mapped"])
    return inside and not empty_stretch(record)[1]


def coverage_table(records: list[dict[str, Any]]) -> str:
    """Per landscape and cell count: the median widest empty stretch in the binned range,
    and how many fits have the true ridge inside it."""
    landscapes = [n for n in LANDSCAPE_ORDER if n in {r["landscape"] for r in records}]
    cells = _order(records, "cells")
    rows = []
    for name in landscapes:
        row: list[Any] = [name]
        for k in cells:
            mine = [
                empty_stretch(r)
                for r in records
                if r["landscape"] == name and r["cells"] == k and "recovery" in r
            ]
            widths = [w for w, _ in mine if np.isfinite(w)]
            flags = [f for _, f in mine if f is not None]
            ridge = f" / {sum(flags)} of {len(flags)}" if flags else ""
            row.append(f"{_median(widths)}{ridge}")
        rows.append(row)
    return table(["landscape", *[f"{k} cells" for k in cells]], rows)


def outcomes_table(records: list[dict[str, Any]]) -> str:
    """Silenced trials by outcome class, per session."""
    seen, rows = set(), []
    for r in sorted(
        records, key=lambda r: (LANDSCAPE_ORDER.index(r["landscape"]), r["trials"], r["sigma"])
    ):
        key = (r["landscape"], r["trials"], r["sigma"])
        if key in seen:
            continue
        seen.add(key)
        o = r["outcomes"]
        silenced = sum(o[c] for c in ("rewind", "pause", "recover", "switch"))
        rows.append([*key, silenced, o["rewind"], o["pause"], o["recover"], o["switch"]])
    return table(
        ["landscape", "trials", "sigma", "silenced", "rewind", "pause", "recover", "switch"], rows
    )


def margin_table(records: list[dict[str, Any]]) -> str:
    """The narrower of the two fitted margins, median over sessions, per cell count."""
    rows = []
    for name in ("two_wells", "two_wells_deepening"):
        row: list[Any] = [name]
        for k in _order(records, "cells"):
            narrow = [
                min(r["margins"]["fitted"])
                for r in records
                if r["landscape"] == name and r["cells"] == k and "margins" in r
                and all(np.isfinite(r["margins"]["fitted"]))
            ]  # fmt: skip
            row.append(f"{_median(narrow)} ({len(narrow)})")
        rows.append(row)
    return table(["landscape", *[f"{k} cells" for k in _order(records, "cells")]], rows)


def lifetime_table(records: list[dict[str, Any]]) -> str:
    """Fitted lifetime, median over trial counts, per landscape, noise and cell count,
    against the true lifetime."""
    rows = []
    for name in ("two_wells", "two_wells_deepening"):
        for sigma in _order(records, "sigma"):
            mine = [r for r in records if r["landscape"] == name and r["sigma"] == sigma]
            true = [r["lifetime"]["true_median_s"] for r in mine if "lifetime" in r]
            row: list[Any] = [name, sigma, _median(true)]
            for k in _order(records, "cells"):
                fitted = [
                    r["lifetime"]["fitted_median_s"]
                    for r in mine
                    if r["cells"] == k and "fitted_median_s" in r.get("lifetime", {})
                ]
                row.append(f"{_median(fitted)} ({len(fitted)})")
            rows.append(row)
    cells = _order(records, "cells")
    return table(["landscape", "sigma", "true", *[f"{k} cells" for k in cells]], rows)


def switching_table(records: list[dict[str, Any]]) -> str:
    """Summed log-likelihood of the silenced trials' outcomes under each model."""
    rows = []
    for k in _order(records, "cells"):
        mine = [r["switching"] for r in records if r["cells"] == k and "switching" in r]
        if not mine:
            continue
        trials = sum(s["trials"] for s in mine)
        switched = sum(sum(s["switched"]) for s in mine)
        lls = [round(sum(s[m]["log_likelihood"] for s in mine), 1) for m in MODELS]
        rows.append([k, len(mine), trials, switched, *lls])
    return table(
        [
            "cells",
            "sessions",
            "silenced trials",
            "switched",
            *[f"log-likelihood, {m}" for m in MODELS],
        ],
        rows,
    )


def calibration(records: list[dict[str, Any]], model: str) -> list[tuple[float, float, int]]:
    """(mean predicted, observed switch fraction, trials) per decile of the prediction."""
    p, y = [], []
    for r in records:
        s = r.get("switching")
        if s:
            p += s[model]["p"]
            y += s["switched"]
    if not p:
        return []
    pa, ya = np.asarray(p), np.asarray(y)
    edges = np.unique(np.quantile(pa, np.linspace(0, 1, 11)))
    which = np.clip(np.searchsorted(edges, pa, side="right") - 1, 0, max(edges.size - 2, 0))
    return [
        (float(pa[which == b].mean()), float(ya[which == b].mean()), int((which == b).sum()))
        for b in range(max(edges.size - 1, 1))
        if (which == b).any()
    ]


def calibration_table(records: list[dict[str, Any]]) -> str:
    """The calibration figure as a table: per model and decile of the prediction, the mean
    prediction, the observed switch fraction and the number of trials."""
    rows = []
    for model in MODELS:
        for i, (p, y, n) in enumerate(calibration(records, model), start=1):
            rows.append([model, i, f"{p:.2f}", f"{y:.2f}", n])
    return table(["model", "decile", "mean prediction", "observed switch fraction", "trials"], rows)


def laser_table(rows: list[dict[str, Any]], defaults: dict[str, float]) -> str:
    """Rule C6's median absolute errors at its default thresholds, by trace kind and noise."""
    keep = [r for r in rows if all(abs(r[k] - v) < 1e-12 for k, v in defaults.items())]
    out = []
    for r in sorted(keep, key=lambda r: (r["level"], r["kind"])):
        out.append([
            r["level"], r["kind"], r["no_whole_light"],
            *[f"{r[f'{m}_median_abs_error']:.4g}" for m in MEASURES],
        ])  # fmt: skip
    return table(["noise", "kind", "no whole light", *[f"{m} error" for m in MEASURES]], out)


def rise_wait_table(rows: list[dict[str, Any]], defaults: dict[str, float]) -> str:
    """The rise count's median absolute error against the rise wait, other thresholds at
    their defaults."""
    others = {k: v for k, v in defaults.items() if k != "min_dip_s"}
    keep = [r for r in rows if all(abs(r[k] - v) < 1e-12 for k, v in others.items())]
    waits = sorted({r["min_dip_s"] for r in keep})
    out = []
    for level in ("default", "stress"):
        for kind in ("step", "sinusoid"):
            mine = {r["min_dip_s"]: r for r in keep if r["level"] == level and r["kind"] == kind}
            out.append([level, kind, *[f"{mine[w]['rises_median_abs_error']:.3g}" for w in waits]])
    return table(["noise", "kind", *[f"{w * 1000:g} ms" for w in waits]], out)


def _scored(records: list[dict[str, Any]], name: str, k: int) -> list[dict[str, Any]]:
    return [r for r in records if r["landscape"] == name and r["cells"] == k and "recovery" in r]


def _recovery_lines(records: list[dict[str, Any]], label: str) -> list[str]:
    cells = _order(records, "cells")
    two = []
    for k in cells:
        mine = _scored(records, "two_wells", k)
        clean = sum(
            r["recovery"]["tol_0.25"]["stable_found"] == len(r["truth"]["stable"])
            and r["recovery"]["tol_0.25"]["stable_invented"] == 0
            for r in mine
        )
        two.append(f"{clean} of {len(mine)}")
    out = [
        f"At the headline tolerance, {label} found every bottom of two_wells and invented "
        f"none in {', '.join(two)} sessions at {', '.join(map(str, cells))} cells."
    ]
    for name in ("cue_driven", "line", "slope_barrier"):
        at = [
            r["recovery"]["tol_0.25"] for r in records if r["landscape"] == name and "recovery" in r
        ]
        if at:
            invented = sum(a["stable_invented"] > 0 for a in at)
            out.append(
                f"On {name}, {label} invented at least one stable point in {invented} of "
                f"{len(at)} fits across all cell counts."
            )
    return out


def _ridge_lines(records: list[dict[str, Any]]) -> list[str]:
    out = []
    for k in _order(records, "cells")[-2:]:
        flags = [
            f for r in _scored(records, "two_wells", k) if (f := empty_stretch(r)[1]) is not None
        ]
        gap = sum(flags)
        out.append(
            f"At {k} cells, the true ridge of two_wells lies in the widest empty stretch of "
            f"the binned range in {gap} of {len(flags)} sessions, so the fitted ridge and the "
            "drift around it are the spline's interpolation."
            if gap
            else f"At {k} cells, the true ridge of two_wells lies in no empty stretch of the "
            f"binned range in any of {len(flags)} sessions."
        )
    return out


def _switching_sides(records: list[dict[str, Any]]) -> tuple[list[int], list[int]]:
    """Cell counts where the store's summed log-likelihood is below both rivals', and where
    it is above both."""
    below, above = [], []
    for k in _order(records, "cells"):
        rows = [r["switching"] for r in records if r["cells"] == k and "switching" in r]
        if rows:
            lls = [sum(x[m]["log_likelihood"] for x in rows) for m in MODELS]
            if lls[0] < min(lls[1:]):
                below.append(k)
            elif lls[0] > max(lls[1:]):
                above.append(k)
    return below, above


def _rise_wait_line(sweep: list[dict[str, Any]]) -> list[str]:
    defaults = {"edge": 0.1, "full": 0.9, "floor_mw": 0.1}
    sine = [
        r for r in sweep
        if r["kind"] == "sinusoid" and r["level"] == "default"
        and all(abs(r[k] - v) < 1e-12 for k, v in defaults.items())
    ]  # fmt: skip
    exact = sorted(r["min_dip_s"] * 1000 for r in sine if r["rises_median_abs_error"] == 0)
    merged = [r["min_dip_s"] * 1000 for r in sine if r["rises_median_abs_error"] > 0]
    if not (exact and merged):
        return []
    return [
        "On the fake sinusoid at the default noise, the rise count is exact for rise waits of "
        f"{', '.join(f'{w:g}' for w in exact)} ms and merges cycles from {min(merged):g} ms."
    ]


def observations(
    records: list[dict[str, Any]],
    sweep: list[dict[str, Any]],
    label: str = "Route A",
    explain: bool = True,
) -> list[str]:
    """What the run shows for one fit, each with its numbers from the records. Proposals
    and the notes shared by every fit appear only when ``explain`` is set."""
    out = _recovery_lines(records, label)
    if explain:
        out.append(
            "A proposal: the rescaled projection of the rivals' undisturbed trials ends in two "
            "clusters, one per side, and the binned drift reads each cluster as a well, while "
            "a wall the ball rests against looks the same as an interior stable point."
        )
    out += _ridge_lines(records)
    below, above = _switching_sides(records)
    out.append(
        "On two_wells the store's switching log-likelihood is below both rivals' at "
        f"{', '.join(map(str, below)) or 'no'} cell counts and above both at "
        f"{', '.join(map(str, above)) or 'no'} cell counts."
    )
    if explain and below:
        out.append(
            "A proposal: this is consistent with the empty stretch around the ridge, where the "
            "switch is decided, and with reading light off at the end of full power while the "
            "toy's push goes on through the ramp."
        )
    shifts = tolerance_shifts(records, (0.15, 0.35))
    big = [x for x in shifts if abs(x[4] - x[3]) >= 0.2]  # the cut stated in the text
    out.append(
        f"The rates move a lot across the match tolerances: {len(big)} of {len(shifts)} "
        "landscape, cell count and measure combinations change by 0.2 or more between 0.15 "
        "and 0.35."
    )
    if explain:
        out.append(
            "A proposal: the fit often places a point between 0.15 and 0.35 from the truth, so "
            "how sharply it locates points is itself a result of this stage."
        )
        out += _rise_wait_line(sweep)
    return out


def overprediction(records: list[dict[str, Any]]) -> dict[str, float]:
    """Over the silenced trials of the switching records: each model's mean predicted
    switch probability, the observed switch fraction, and the share that ended as rewind or
    pause, which the prediction's side rule does not separate from a switch."""
    p: dict[str, list[float]] = {m: [] for m in MODELS}
    switched: list[int] = []
    for r in records:
        s = r.get("switching")
        if s:
            switched += s["switched"]
            for m in MODELS:
                p[m] += s[m]["p"]
    sessions = {
        (r["landscape"], r["trials"], r["sigma"]): r["outcomes"]
        for r in records
        if "switching" in r
    }
    silenced = sum(
        o[c] for o in sessions.values() for c in ("rewind", "pause", "recover", "switch")
    )
    middle = sum(o["rewind"] + o["pause"] for o in sessions.values())
    out = {m: float(np.mean(v)) for m, v in p.items() if v}
    out["observed"] = float(np.mean(switched)) if switched else float("nan")
    out["rewind_or_pause"] = middle / silenced if silenced else float("nan")
    return out


def decisions_markdown() -> str:
    pending = [(n, what, "pending the full grid") for n, what in DECISIONS]
    others = [(n, what, "not the toy's to settle") for n, what in NOT_THE_TOY_S]
    rows: list[list[Any]] = [
        [n, what, value, "", ""] for n, what, value in sorted(pending + others)
    ]
    return table(["decision", "what", "recommended value", "criterion", "support"], rows)


def _median(values: list[float]) -> str:
    return f"{float(np.median(values)):.3g}" if values else "none"


LANDSCAPE_ORDER = (
    "two_wells",
    "two_wells_deepening",
    "single_well",
    "cue_driven",
    "slope_barrier",
    "line",
)
