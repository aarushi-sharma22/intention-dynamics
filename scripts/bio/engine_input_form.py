"""D-218 and D-219: the input channel's two parameters on Finkelstein's fit half, a signed push and
a pull toward the ridge, fitted jointly to the eight recorded displacements under D-206's rule.

The sessions, bundles and engine are D-215's (`scripts/bio/d215_prediction.py`): Chen's fitted
store for the landscape's shape, each session's own read sigma, the gain falling through the delay
to 1/10, each fit-half distractor trial started from its own posterior at its pulse's onset. Each
trial's engine displacement in the bin 100 ms after its pulse ends is read on a grid of pushes and
pulls, both scaled by the gain and the pulse's share (``distractor.form_table``), and the two
parameters fit the cells' mean decoded displacements, onset, pulse and side, every cell counted
once, the pull held at zero or above, with 1,000 refits on resamples of the fit-half trials as
D-169 and D-215 resampled them. Positions only, and no score-half trial is read.

Writes reports/bio/engine/input_form.md and reports/bio/engine/runs/input_form.json.gz, the
engine's cell means on the grid and not each trial's table, which would pass the repository's
size limit. That first run, D-219's, left every lick-left cell with the wrong sign, since the
posterior starts at the onset sit left of the ridge on both instructed sides. With ``--stable``
each trial starts at its instructed side's stable point, -1.51 or +1.49, the cross-lab
prediction's second variant (D-169, D-220), and the outputs are input_form_stable.md and its run
file.

    caffeinate -i uv run python scripts/bio/engine_input_form.py
    caffeinate -i uv run python scripts/bio/engine_input_form.py --stable
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from typing import Any

import numpy as np

from intention.bio.data import lock
from intention.bio.data.format import git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.engine import distractor as dx
from intention.bio.fit import chen_scoring as cs
from intention.bio.fit import crosslab, d215, reading

OUT = REPO_ROOT / "reports" / "bio" / "engine"
CHEN_FIT = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "chen_fit.json.gz"
FINKELSTEIN_FIT = (
    REPO_ROOT / "reports" / "bio" / "finkelstein_fit" / "runs" / "finkelstein_fit.json.gz"
)
NUISANCE = REPO_ROOT / "reports" / "bio" / "runs" / "finkelstein_nuisance.json.gz"
PUSH = REPO_ROOT / "reports" / "bio" / "d215" / "runs" / "push.json.gz"
RESAMPLES, SEED = 1000, 20261030


def _gz(path: Any) -> Any:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


@cache
def drift() -> dx.Drift:
    fit = _gz(CHEN_FIT)
    lo, hi = fit["pooled"]["range"]
    _, ridge, _ = crosslab.ridge(fit)
    store = cs.models_from(fit["pooled"])["store"]
    return dx.Drift.tabulate(lambda z: store.drift(z, 0), float(lo), float(hi), ridge)


def one(job: tuple[str, bool]) -> dict[str, Any]:
    sid, stable_starts = job
    s = read_session(PROCESSED_ROOT / d215.DATASET / f"{sid}.npz")
    latency = next(
        r.get("lick_latency_s") for r in _gz(NUISANCE)["sessions"] if r["session"] == sid
    )
    if not lock.in_alm(s) or latency is None:
        return {"session": sid, "failure": "not an ALM session or no latency"}
    b = d215.bundle(s, lock.listed(d215.DATASET, sid), float(latency), parts=("fit",))
    if isinstance(b, str):
        return {"session": sid, "failure": b}
    rng = np.random.default_rng(reading.seed_of(d215.DATASET, sid, "d219 form"))
    stable = None
    if stable_starts:
        left, _, right = crosslab.ridge(_gz(CHEN_FIT))
        stable = (left, right)
    return {
        "session": sid, "failure": "", "codes": b.fit_codes, "side": b.fit_side,
        "real": b.fit_displacement, "table": dx.form_table(b, drift(), rng, stable),
    }  # fmt: skip


def main() -> int:
    stable = "--stable" in sys.argv[1:]
    name = "input_form_stable" if stable else "input_form"
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    if lock.sha256(lock.FINKELSTEIN_LIST_FILE) != lock.recorded_finkelstein_sha256():
        print("the Finkelstein list's hash differs from D-188's")
        return 1
    started = time.time()
    sids = [s["session"] for s in _gz(FINKELSTEIN_FIT)["sessions"] if not s["failure"]]
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(one, [(s, stable) for s in sids]))
    ok = [g for g in got if not g["failure"]]
    real = np.concatenate([g["real"] for g in ok])
    table = np.concatenate([g["table"] for g in ok])
    cell = dx.cells(
        np.concatenate([g["codes"] for g in ok]), np.concatenate([g["side"] for g in ok])
    )
    keep = np.isfinite(real) & np.isfinite(table).all(axis=(1, 2))
    real, table, cell = real[keep], table[keep], cell[keep]
    push, pull = dx.best_form(real, table, cell)
    rng = np.random.default_rng(SEED)
    n = real.size
    boot = [
        dx.best_form(
            real, table, cell, np.bincount(rng.integers(0, n, n), minlength=n).astype(np.float64)
        )
        for _ in range(RESAMPLES)
    ]
    b = np.array(boot)
    _, means = dx.form_cells(table, cell, np.ones(n))
    record = {
        "commit": commit,
        "starts": "stable points" if stable else "posterior",
        "seconds": round(time.time() - started, 1),
        "sessions": len(ok),
        "trials": int(n),
        "failed": {g["session"]: g["failure"] for g in got if g["failure"]},
        "push": push,
        "push_interval": np.percentile(b[:, 0], [2.5, 97.5]).tolist(),
        "pull": pull,
        "pull_interval": np.percentile(b[:, 1], [2.5, 97.5]).tolist(),
        "boot": b.round(6).tolist(),
        "cells": dx.form_cell_means(real, table, cell, push, pull),
        "grid": {"pushes": dx.FORM_PUSHES.tolist(), "pulls": dx.FORM_PULLS.tolist()},
        "cell_means_on_grid": np.round(means, 5).tolist(),
    }
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / "runs" / f"{name}.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")
    write_note(record, name)
    return 0


def write_note(r: dict[str, Any], name: str) -> None:
    stable = r["starts"] == "stable points"
    push_only = _gz(PUSH)["pooled"]
    signed = {(c["onset"], c["pulse"], c["side"]): c["engine"] for c in push_only["cells"]}
    starts = (
        "Each trial starts at its instructed side's stable point, -1.51 or +1.49, the cross-lab "
        "prediction's second variant (D-169, D-220), since through the posterior starts of the "
        "first run, `input_form.md`, both sides sit left of the ridge at the onset."
        if stable
        else "Each trial starts from draws of its own posterior at its pulse's onset."
    )
    lines = [
        "# The input channel's push and pull on Finkelstein's fit half (D-218, D-219"
        + (", D-220)" if stable else ")"),
        "",
        f"Built by `scripts/bio/engine_input_form.py` at {r['commit'][:7]} in {r['seconds']:.0f} "
        f"s, on {r['trials']:,} fit-half distractor trials in {r['sessions']} sessions, positions "
        "only, with D-215's engine and bundles. The push is per second on a Full pulse at gain 1, "
        "and the pull is a rate toward the ridge at -0.257 per second at gain 1, both scaled by "
        "the gain falling to 1/10 and by a Mini pulse's share. Fitted jointly to the eight cells' "
        "mean displacements, every cell counted once, with 1,000 refits on resampled trials. "
        + starts,
        "",
        f"The push is {r['push']:+.3f} per second ({r['push_interval'][0]:+.3f} to "
        f"{r['push_interval'][1]:+.3f}), and the pull {r['pull']:.3f} per second "
        f"({r['pull_interval'][0]:.3f} to {r['pull_interval'][1]:.3f}).",
        "",
        "| onset | pulse | instructed | trials | decoded | push and pull | signed push alone, "
        "D-215 |",
        "|---|---|---|---|---|---|---|",
        *[
            f"| {c['onset']} | {c['pulse']} | {c['side']} | {c['trials']} | {c['real']:+.3f} | "
            f"{c['engine']:+.3f} | {signed[(c['onset'], c['pulse'], c['side'])]:+.3f} |"
            for c in r["cells"]
        ],
        "",
        f"Sessions without a bundle: {r['failed'] or 'none'}.",
        "",
    ]
    (OUT / f"{name}.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    sys.exit(main())
