"""Run the blur check of section 10 before scoring (Amendment 2, D-130, #133).

Refits every Inagaki session of the stage 7 note exactly as `scripts/bio/run_inagaki_fit.py`
does, checks that each fitted single_well k equals the run file's, and writes, per session with
a sigma, R, Var(z), k_blur, k and k / k_blur, with the Pearson correlation between k and k_blur,
to reports/bio/inagaki_fit/blur_check.md. It then looks for R in the toy's small-grid records at
40 cells on two_wells and single_well, and computes the same where R is recorded. Positions only,
and nothing here calls the held-out scoring function (D-127).

    caffeinate -i uv run python scripts/bio/run_blur_check.py
"""

from __future__ import annotations

import gzip
import json
import sys
from datetime import UTC, datetime
from typing import Any

import numpy as np

from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import REPO_ROOT
from intention.bio.fit import analysis_set, blur, session

PROCESSED = REPO_ROOT / "data" / "processed" / "inagaki2019"
OUT = REPO_ROOT / "reports" / "bio" / "inagaki_fit"
TOY = REPO_ROOT / "reports" / "toy" / "runs"
TOY_FILES = ("grid_small_A-plus_off_s.jsonl.gz", "grid_small_A-plus_full_end_s.jsonl.gz")
TOY_CELLS = 40


def _fmt(x: float) -> str:
    return f"{x:.3g}"


def toy_records() -> tuple[int, int]:
    """The small-grid records at 40 cells on two_wells and single_well, and how many of them
    record R, the multi-lag intercept."""
    total = with_r = 0
    for name in TOY_FILES:
        with gzip.open(TOY / name, "rt", encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                if r["cells"] != TOY_CELLS or r["landscape"] not in ("two_wells", "single_well"):
                    continue
                total += 1
                lags = (r.get("fit") or {}).get("noise_lags") or {}
                with_r += "intercept" in lags
    return total, with_r


def main() -> int:
    commit = git_commit(REPO_ROOT)
    with gzip.open(OUT / "runs" / "fit.json.gz", "rt", encoding="utf-8") as fh:
        recorded = {s["session"]: s for s in json.load(fh)["sessions"]}
    rows: list[dict[str, Any]] = []
    for path in sorted(PROCESSED.glob("*.npz")):
        s = read_session(path)
        a = analysis_set.build(s)
        if a.count("fit half") + a.count("score half") == 0:
            continue
        fit = session.fit(s, a, lifetime=False)
        result = blur.check(fit)
        if result is None:
            continue
        if not np.isclose(result["k"], recorded[fit.session_id]["single_k"], rtol=1e-12):
            raise ValueError(f"{fit.session_id}: k differs from the stage 7 note's run")
        rows.append(result)
    k = np.array([r["k"] for r in rows])
    k_blur = np.array([r["k_blur"] for r in rows])
    pearson = float(np.corrcoef(k, k_blur)[0, 1])
    ratios = np.array([r["ratio"] for r in rows])
    toy_total, toy_with_r = toy_records()

    table = [
        "| session | R | Var(z) | pairs | k_blur | k | k / k_blur |",
        "|---|---|---|---|---|---|---|",
        *[
            f"| {r['session']} | {_fmt(r['R'])} | {_fmt(r['var_z'])} | {r['pairs']:,} | "
            f"{_fmt(r['k_blur'])} | {_fmt(r['k'])} | {_fmt(r['ratio'])} |"
            for r in rows
        ],
    ]
    toy_text = (
        f"The toy's small-grid records at {TOY_CELLS} cells on two_wells and single_well, "
        f"{toy_total} of them over both light-off readings, record R in {toy_with_r}. "
        + (
            "They predate the multi-lag noise and keep only the one-bin noise, so the computation "
            "cannot run on them, and no toy is rerun (Amendment 2). The path test's records at 40 "
            "cells record R but neither single_well's k nor the start positions' variance, so they "
            "cannot complete it either."
            if toy_with_r == 0
            else "The computation on them is not yet built."
        )
    )
    lines = [
        "# Inagaki fit: the blur check before scoring",
        "",
        f"Run on {datetime.now(UTC):%Y-%m-%d} at commit {commit[:7]} by "
        "`scripts/bio/run_blur_check.py`, through `intention.bio.fit.blur`, under section 10 of "
        "the preregistration as Amendment 2 amends it (D-130, #133). Every session is refitted as "
        "the stage 7 note's run fitted it, and each fitted single_well k equals that run's. "
        "Positions only. The held-out scoring function was not called (D-127).",
        "",
        "R is the reading error, half the multi-lag intercept, in position units squared. Var(z) "
        "is the across-pair variance of the decoded start positions of the pairs the drift is "
        "fitted on, the undisturbed drift trials' consecutive bins in the decision-3 window and "
        "the fit half's recovery pairs from light off to the go cue. k_blur = R / (Var(z) dt), "
        f"with dt = {session.SETTINGS.bin_s:g} s, is the pull to the centre that reading blur "
        "alone gives, and k is single_well's fitted k, both per second. A ratio near 1 means the "
        "fitted drift is what blur alone would produce, and a ratio well above 1 means it holds "
        "pull that blur does not account for (section 10).",
        "",
        "## Inagaki, the sessions with a sigma",
        "",
        *table,
        "",
        f"Over the {len(rows)} sessions, the ratio runs from {ratios.min():.3g} to "
        f"{ratios.max():.3g}, median {np.median(ratios):.3g}, and the Pearson correlation between "
        f"k and k_blur is {pearson:.3f}.",
        "",
        "## The toy at 40 cells",
        "",
        toy_text,
        "",
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "blur_check.md").write_text("\n".join(lines), encoding="utf-8")
    with gzip.open(OUT / "runs" / "blur_check.json.gz", "wt", encoding="utf-8") as fh:
        json.dump(
            {"commit": commit, "sessions": rows, "pearson": pearson,
             "toy": {"records": toy_total, "with_R": toy_with_r}},
            fh, indent=1,
        )  # fmt: skip
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
