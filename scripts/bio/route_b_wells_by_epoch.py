"""When each true well first appears in a Route B fit, epoch by epoch (D-99).

For each half and each saved epoch, the half's model decodes the half's trials, a least-squares
line maps the decoded latent onto the true z, and the interior minima and maxima of the fitted
potential are mapped the same way, as in the timed report. A true well is present at an epoch
when a fitted stable point lies within the tolerance of it (0.25, Route A's unit-test tolerance,
D-89), matched one to one. The output gives, per half, the first epoch each true well is
present, whether all are present together at some epoch and at the last, and the epochs at
which they are. No new fit is run.

    uv run --group toy python -I scripts/bio/route_b_wells_by_epoch.py INPUT.npz RUN_DIR
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import pickle
import sys
import time
from pathlib import Path
from typing import Any

import neuralflow
import numpy as np

TOLERANCE = 0.25
HERE = Path(__file__).parent


def _module(name: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def present(stable: list[float], truth: list[float]) -> list[bool]:
    """Which true points have a fitted point within the tolerance, matched one to one, the
    closest pairs first."""
    pairs = sorted((abs(f - t), i, j) for i, f in enumerate(stable) for j, t in enumerate(truth))
    used_f: set[int] = set()
    found = [False] * len(truth)
    for err, i, j in pairs:
        if err <= TOLERANCE and i not in used_f and not found[j]:
            used_f.add(i)
            found[j] = True
    return found


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", type=Path)
    ap.add_argument("run", type=Path)
    ap.add_argument("--epochs", type=int, help="only the first EPOCHS, for a check")
    args = ap.parse_args(argv)
    fit, report = _module("route_b_fit_halves"), _module("route_b_timed_report")
    d = np.load(args.input)
    truth = [float(v) for v in d["stable"]]
    grid = neuralflow.GLLgrid(**fit.GRID)
    x_grid = np.asarray(grid.x_d)
    out: dict[str, Any] = {"truth_stable": truth, "tolerance": TOLERANCE}
    start = time.time()
    for h in (0, 1):
        with (args.run / f"results_half{h}.pkl").open("rb") as f:
            res = pickle.load(f)
        last = len(np.asarray(res["logliks"])[0]) - 1
        if args.epochs is not None:
            last = min(last, args.epochs - 1)
        rows = []
        for e in range(last + 1):
            model, idx = fit.model_at(res, e, grid)
            x, z = fit.decode(d, h, model)
            b, a = np.polyfit(x, z, 1)
            diffusion = float(np.ravel(res["D"][idx])[0])
            phi = -np.log(np.asarray(res["peq"][idx])[0]) * diffusion
            minima, maxima = report.extrema(phi, x_grid)
            stable = sorted(float(a + b * m) for m in minima)
            rows.append(
                {
                    "epoch": e,
                    "stable_z": stable,
                    "ridges_z": sorted(float(a + b * m) for m in maxima),
                    "present": present(stable, truth),
                }
            )
            if e % 20 == 0:
                print(f"half {h} epoch {e}: {rows[-1]['present']} ({time.time() - start:.0f} s)")
        first = [
            next((r["epoch"] for r in rows if r["present"][j]), None) for j in range(len(truth))
        ]
        together = [r["epoch"] for r in rows if all(r["present"])]
        out[f"half{h}"] = {
            "last_epoch": last,
            "first_present": first,
            "all_present_epochs": together,
            "all_present_at_last": bool(rows[-1]["present"] and all(rows[-1]["present"])),
            "rows": rows,
        }
        print(
            f"half {h}: first epochs {first}, all present at {len(together)} epochs "
            f"(first {together[0] if together else None}), at the last "
            f"{out[f'half{h}']['all_present_at_last']}",
            flush=True,
        )
    (args.run / "wells_by_epoch.json").write_text(json.dumps(out) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
