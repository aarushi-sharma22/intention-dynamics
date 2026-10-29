"""Build the stage note of the Finkelstein fit from its run file (D-188).

Reads reports/bio/finkelstein_fit/runs/finkelstein_fit.json.gz and writes
reports/bio/finkelstein_fit/fit_note.md. Every number comes from the run file. The note reports
the fit per session and pooled, on the fit half alone, and does not read it against the gate,
which waits for the held-out score after the Finkelstein preregistration is tagged.

    uv run python scripts/bio/build_finkelstein_fit_note.py
"""

from __future__ import annotations

import gzip
import json
import sys
from typing import Any

import numpy as np

from intention.bio.data.registry import REPO_ROOT
from intention.bio.fit import finkelstein
from intention.bio.toy.routes import filtered

OUT = REPO_ROOT / "reports" / "bio" / "finkelstein_fit"
RATIO_LIMIT = 200.0  # bins, the noise-unreliable flag (v2 section 8, D-119)


def _f(v: Any, digits: int = 3) -> str:
    return "none" if v is None else f"{v:.{digits}f}"


def _points(f: dict[str, Any], pooled: dict[str, Any], kind: str) -> str:
    """The fitted drift's stable or unstable points inside the spline's range."""
    lo, hi = pooled["range"]
    model = filtered.spline_model(np.asarray(f["beta"], dtype=float), lo, hi)
    found = filtered.fixed_points(model, lo, hi)[f"both {kind}"]
    return ", ".join(f"{z:.3f}" for z in found) or "none"


def _share(s: dict[str, Any]) -> str:
    if s.get("mini_reference") in (None, "no Mini trial"):
        return "none"
    return f"{s['mini_share']:.3f}"


def _mini_sentence(fitted: list[dict[str, Any]]) -> str:
    """The Mini shares' range and what each was set against (D-189)."""
    if "mini_share" not in fitted[0]:
        return "A Mini pulse takes half a Full one's push."
    used = [s for s in fitted if s["mini_reference"] != "no Mini trial"]
    by = {
        ref: sum(s["mini_reference"] == ref for s in used)
        for ref in ("Full distractors", "instruction")
    }
    shares = [s["mini_share"] for s in used]
    return (
        f"A Mini pulse takes {min(shares):.3f} to {max(shares):.3f} of a Full one's push, by its "
        f"session's measured power, set against the session's Full distractors in "
        f"{by['Full distractors']} sessions and against its instruction pulse in "
        f"{by['instruction']} (D-189). {len(fitted) - len(used)} sessions hold no Mini trial."
    )


def main() -> int:
    with gzip.open(OUT / "runs" / "finkelstein_fit.json.gz", "rt", encoding="utf-8") as fh:
        run = json.load(fh)
    pooled = run["pooled"]
    fits = pooled["fits"]
    base = fits["neither"]["log_likelihood"]
    sessions = run["sessions"]
    fitted = [s for s in sessions if not s["failure"]]
    failed = [s for s in sessions if s["failure"]]
    flagged = [s["session"] for s in fitted if s["ratio"] is not None and s["ratio"] > RATIO_LIMIT]
    classes = list(fitted[0]["fit_half_by_class"])
    totals = {c: sum(s["fit_half_by_class"][c] for s in fitted) for c in classes}
    lines = [
        "# The Finkelstein fit, the stages that read no outcome",
        "",
        f"Run at commit {run['commit'][:7]} from {run['started']} to {run['finished']}, "
        f"{run['seconds'] / 60:.0f} minutes, by `scripts/bio/run_finkelstein_fit.py` under "
        f"{run['decisions']}, the list's SHA-256 `{run['list_sha256'][:12]}` matching D-188. "
        "Every ALM session was read through the lock. The fit read the plain trials and the fit "
        "half's distractor trials, and no trial of the score half, which the runner checks "
        "before it writes the record. The held-out scoring function was not called. These are "
        "fits on the fit half and say nothing about the gate, which waits for the held-out score "
        "after the preregistration is tagged.",
        "",
        "## Pooled",
        "",
        f"{len(sessions)} ALM sessions, {len(fitted)} with a fit. The fitting trials are "
        f"{sum(s['drift_trials'] for s in fitted):,} plain drift trials and "
        f"{sum(s['fit_half'] for s in fitted):,} fit-half distractor trials, "
        + ", ".join(f"{totals[c]:,} {c}" for c in classes)
        + f". The spline's range is {pooled['range'][0]:.2f} to {pooled['range'][1]:.2f}, the 5th "
        f"to 95th percentile, where v2's 1st to 99th would give {pooled['v2_range'][0]:.2f} to "
        f"{pooled['v2_range'][1]:.2f} (D-181).",
        "",
        "| form | parameters | fit log-likelihood | over neither, fit half, raw | evaluations "
        "| converged | depth ratio | gain at the delay's start and end | stable points | unstable "
        "points |",
        "|---|---|---|---|---|---|---|---|---|---|",
        *[
            f"| {form} | {f['edf']} | {f['log_likelihood']:.1f} | "
            f"{f['log_likelihood'] - base:+.1f} | {f['evaluations']} | "
            f"{'yes' if f['converged'] else 'no'} | {f['ratio']:.3f} | {f['gain'][0]:.3f}, "
            f"{f['gain'][1]:.3f} | {_points(f, pooled, 'stable')} | "
            f"{_points(f, pooled, 'unstable')} |"
            for form, f in fits.items()
        ],
        "",
        "The gain is in the rescaled units of the coordinate per second, on a Full pulse. "
        + _mini_sentence(fitted)
        + " The likelihoods are on the fit half, where every form was fitted, so a difference "
        "here is not a held-out margin.",
        "",
        "## By session",
        "",
        f"Sessions without a fit: {len(failed)}, "
        + ", ".join(f"{s['session']} ({s['failure']})" for s in failed)
        + ". "
        + (
            f"Flagged noise-unreliable, an intercept-to-slope ratio above {RATIO_LIMIT:.0f} "
            f"bins, and kept in the pooled fit: {', '.join(flagged)}."
            if flagged
            else "No session is flagged noise-unreliable."
        ),
        "",
        "| session | plain trials | training | drift trials | sigma | R | ratio | Mini share | "
        "fit half | " + " | ".join(classes) + " |",
        "|---|---|---|---|---|---|---|---|---|" + "---|" * len(classes),
        *[
            f"| {s['session']} | {s['plain']} | {s['training']} | {s['drift_trials']} | "
            f"{_f(s['sigma'])} | {_f(s['R'], 4)} | {_f(s['ratio'], 1)} | {_share(s)} | "
            f"{s['fit_half']} | "
            + " | ".join(str(s["fit_half_by_class"][c]) for c in classes)
            + " |"
            for s in fitted
        ],
        "",
        "Steps that left the fit half's distractor trials, summed over the sessions with a fit: "
        + ", ".join(
            f"{name} {sum(s['removed']['fit half'][name] for s in fitted)}"
            for name, _ in finkelstein.STEPS
        )
        + ".",
        "",
    ]
    (OUT / "fit_note.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:16]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
