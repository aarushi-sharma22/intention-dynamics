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
KNOWN_LIMITS = (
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


def tolerance_shift(records: list[dict[str, Any]], tolerances: tuple[float, ...]) -> float:
    """The largest change, over landscapes and cell counts, in the share of fits that
    invented or missed a stable point, between the smallest and largest tolerance."""
    lo, hi = min(tolerances), max(tolerances)
    largest = 0.0
    for name in {r["landscape"] for r in records}:
        for k in {r["cells"] for r in records}:
            scored = [
                r["recovery"]
                for r in records
                if r["landscape"] == name and r["cells"] == k and "recovery" in r
            ]
            if not scored:
                continue
            for field_name in ("stable_invented", "stable_missed"):
                share = [
                    sum(s[f"tol_{t:g}"][field_name] > 0 for s in scored) / len(scored)
                    for t in (lo, hi)
                ]
                largest = max(largest, abs(share[1] - share[0]))
    return largest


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


def lifetime_table(records: list[dict[str, Any]]) -> str:
    """Fitted against true margins and lifetimes, per landscape and cell count."""
    rows = []
    for name in ("two_wells", "two_wells_deepening"):
        for k in _order(records, "cells"):
            mine = [
                r for r in records if r["landscape"] == name and r["cells"] == k and "lifetime" in r
            ]
            if not mine:
                continue
            fitted_m = [m for r in mine for m in r["margins"]["fitted"] if np.isfinite(m)]
            fitted_l = [
                r["lifetime"]["fitted_median_s"] for r in mine if "fitted_median_s" in r["lifetime"]
            ]
            true_l = [r["lifetime"]["true_median_s"] for r in mine]
            rows.append([
                name, k, len(mine), _median(fitted_m), 0.5,
                f"{len(fitted_l)} of {len(mine)}", _median(fitted_l), _median(true_l),
            ])  # fmt: skip
    return table(
        ["landscape", "cells", "sessions", "fitted margin, median", "true margin",
         "fits with two bottoms", "fitted lifetime, median s", "true lifetime, median s"],
        rows,
    )  # fmt: skip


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
