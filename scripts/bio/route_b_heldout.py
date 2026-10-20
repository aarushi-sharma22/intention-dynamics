"""Score a finished Route B fit on held-out trials, epoch by epoch (D-102, T-T10).

For each saved epoch, half 0's model is scored on half 1's trials and half 1's model on half
0's trials, with NeuralFlow's negative log-likelihood (lower is better). The truth, scored on
the same trials with route_b_truth_loglik.py's true model, is the reference. The report gives
the full held-out curve, the epoch at which each direction is best, and the stable points and
ridge of each half's model at that epoch, mapped onto the true z through that half's own
decoded paths as in the timed report, against the truth. No new fit is run.

    uv run --group toy python -I scripts/bio/route_b_heldout.py INPUT.npz RUN_DIR --out REPORT.md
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
from neuralflow.gradients import Grads

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy import cells

HERE = Path(__file__).parent


def _module(name: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def curves(
    fit: Any, d: Any, results: list[dict[str, Any]], grid: Any, most: int | None = None
) -> dict[str, Any]:
    """Each half's model at every saved epoch, or the first ``most``, scored on the other
    half's trials."""
    keep = fit.kept_cells(d)
    data = [fit.spike_data(d, h)[0] for h in (0, 1)]
    grad = Grads(fit.GRID, fit.BOUNDARY, num_neuron=keep.size, with_trial_end=True)
    last = min(len(np.asarray(r["logliks"])[0]) for r in results) - 1
    if most is not None:
        last = min(last, most - 1)
    out: dict[str, list[float]] = {"model0_on_half1": [], "model1_on_half0": []}
    start = time.time()
    for e in range(last + 1):
        for h, key in ((0, "model0_on_half1"), (1, "model1_on_half0")):
            model, _ = fit.model_at(results[h], e, grid)
            out[key].append(float(grad.get_grad_data(data[1 - h].data, model, 0, "loglik")))
        if e % 10 == 0:
            print(
                f"epoch {e}: {out['model0_on_half1'][-1]:.1f} {out['model1_on_half0'][-1]:.1f} "
                f"({time.time() - start:.0f} s)",
                flush=True,
            )
    return {"epochs": list(range(last + 1)), **out}


def build(args: argparse.Namespace) -> tuple[str, dict[str, Any]]:
    fit, report = _module("route_b_fit_halves"), _module("route_b_timed_report")
    d = np.load(args.input)
    run = Path(args.run)
    results = []
    for h in (0, 1):
        with (run / f"results_half{h}.pkl").open("rb") as f:
            results.append(pickle.load(f))
    grid = neuralflow.GLLgrid(**fit.GRID)
    held = curves(fit, d, results, grid, args.epochs)
    truth = json.loads((run / "truth_loglik.json").read_text(encoding="utf-8"))
    ctx = {
        "grid": grid,
        "x_grid": np.asarray(grid.x_d),
        "drawn": cells.draw_cells(report.session_config(d), seed=int(d["cells_seed"])),
        "chosen": np.asarray(d["chosen"])[fit.kept_cells(d)],
    }
    best, points = {}, {}
    for h, key in ((0, "model0_on_half1"), (1, "model1_on_half0")):
        e = int(np.argmin(held[key]))
        best[h] = e
        pt = report.points_at(fit, d, h, res=results[h], epoch=e, ctx=ctx)
        points[h] = {
            k: pt[k] for k in ("epoch", "a", "b", "r2", "stable_z", "ridges_z", "recovery")
        }
    loss = [np.asarray(r["logliks"])[0] for r in results]
    stops = [fit.stop_epoch(x) for x in loss]
    n_true = len(d["stable"])
    both = {h: points[h]["recovery"][0.25]["stable_found"] == n_true for h in (0, 1)}
    meta = [str(m) for m in d["meta"]]
    lines = [
        f"# {args.title}",
        "",
        "Draft for Aarushi. This is the toy mouse, not a result about any mouse. Each half's "
        "saved model at every epoch is scored on the other half's trials, which it never saw, "
        "with NeuralFlow's negative log-likelihood (lower is better), and nothing is refitted "
        "(D-102). The truth is scored on the same trials as the reference (T-T10).",
        "",
        f"Input: {meta[0]}. Report built at {git_commit(REPO_ROOT)[:7]}.",
        "",
        "## The held-out optimum",
        "",
        "| Direction | Best epoch | Held-out score there | Truth on the same trials | "
        "Stopping-rule epoch of the model | Its held-out score |",
        "|---|---|---|---|---|---|",
    ]
    for h, key in ((0, "model0_on_half1"), (1, "model1_on_half0")):
        on = 1 - h
        stop = min(stops[h], len(held[key]) - 1)
        lines.append(
            f"| Half {h}'s model on half {on}'s trials | {best[h]} | {held[key][best[h]]:.1f} | "
            f"{truth[f'half{on}']['truth_kernel_p0']:.1f} | {stops[h]} | {held[key][stop]:.1f} |"
        )
    truth_pts = ", ".join(f"{v:g}" for v in d["stable"])
    lines += [
        "",
        "## Stable points and ridge at the held-out optimum",
        "",
        f"Mapped onto the true z through each half's own decoded paths. The truth has stable "
        f"points at {truth_pts} and ridges at {', '.join(f'{v:g}' for v in d['ridges'])}.",
        "",
        "| Half | Epoch | Map z = a + b x | Stable points (z) | Ridges (z) | Within 0.25 | "
        "All stable points present |",
        "|---|---|---|---|---|---|---|",
    ]
    for h in (0, 1):
        p = points[h]
        r = p["recovery"][0.25]
        stable = ", ".join(f"{v:.3f}" for v in p["stable_z"]) or "none"
        ridges = ", ".join(f"{v:.3f}" for v in p["ridges_z"]) or "none"
        lines.append(
            f"| {h} | {p['epoch']} | {p['a']:.3f} + {p['b']:.3f} x | {stable} | {ridges} | "
            f"bottoms {r['stable_found']} of {n_true}, ridges {r['ridges_found']} of "
            f"{len(d['ridges'])}, invented {r['invented']} | {'yes' if both[h] else 'no'} |"
        )
    lines += [
        "",
        "## The held-out curve, every epoch",
        "",
        "| Epoch | Half 0's model on half 1 | Half 1's model on half 0 | Half 0 in-sample | "
        "Half 1 in-sample |",
        "|---|---|---|---|---|",
    ]
    for e in held["epochs"]:
        lines.append(
            f"| {e} | {held['model0_on_half1'][e]:.1f} | {held['model1_on_half0'][e]:.1f} | "
            f"{loss[0][e]:.1f} | {loss[1][e]:.1f} |"
        )
    summary = {"held_out": held, "best": best, "points": points, "stops": stops, "both": both}
    return "\n".join(lines) + "\n", summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", type=Path)
    ap.add_argument("run", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--title", default="Route B: held-out scores by epoch")
    ap.add_argument("--epochs", type=int, help="score only the first EPOCHS, for a check")
    args = ap.parse_args(argv)
    text, summary = build(args)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    (args.run / "heldout.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
