"""Report Route B's timed fit (D-92, D-93): the time per fit, the epoch log, feature
consistency, the recovery of two_wells, and each cell's fitted rate curve against its true
tuning function, by tuning type, which measures the cost of freezing C.

For each half, the model is taken at the epoch feature consistency selects. That half's trials
are decoded with NeuralFlow's most-likely-path decoder, and a least-squares line from the
decoded latent x to the true z at the decoded times maps the fit onto the truth (Route B
setting 6). The truth is used for scoring only.

    uv run --group toy python scripts/bio/route_b_timed_report.py --input INPUT.npz \
        --run RUN_DIR [--gpu-run GPU_RUN_DIR] [--out reports/toy/route_b_timed_fit.md]
"""

from __future__ import annotations

import argparse
import importlib.util
import itertools
import json
import pickle
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import neuralflow
import numpy as np
from neuralflow.gradients import Grads
from neuralflow.settings import MINIMUM_D
from neuralflow.viterbi import Viterbi

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy import cells
from intention.bio.toy.config import load_config
from intention.bio.toy.report import ROUTE_B_LIMITS
from intention.bio.toy.score import match

OUT = REPO_ROOT / "reports" / "toy" / "route_b_timed_fit.md"
RUNS = REPO_ROOT / "reports" / "toy" / "runs"
TOLERANCES = (0.15, 0.25, 0.35)
#: My working criterion for "markedly worse", for Aarushi to change: the median relative
#: error of sigmoids with their low side at the frozen edge is at least this many times the
#: median of a comparison group, in either half.
MARKEDLY = 1.5
LOW, HIGH = "sigmoid, low side at frozen edge", "sigmoid, high side at frozen edge"
#: How near a decoded position must lie to a ridge to count as visiting it, in units of z.
NEAR = 0.1
#: My reading of "the ridge is off" (D-94), for Aarushi to change: the fitted ridge nearest
#: zero is not within this distance of the true ridge, or lies outside the data range.
RIDGE_TOLERANCE = 0.25
GROUPS = (LOW, HIGH, "bump", "flat")


def _fit_module() -> Any:
    path = Path(__file__).with_name("route_b_fit_halves.py")
    spec = importlib.util.spec_from_file_location("route_b_fit_halves", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def model_at(res: dict[str, Any], epoch: int, grid: Any) -> tuple[Any, int]:
    """The model a half had after ``epoch`` epochs, and its index in the results."""
    idx = int(np.flatnonzero(np.asarray(res["iter_num"]) == epoch)[0])
    model = neuralflow.model(
        peq=np.asarray(res["peq"][idx]),
        p0=np.asarray(res["p0"][idx]),
        D=np.asarray(res["D"][idx]),
        fr=np.asarray(res["fr"][idx]),
        params_size={"peq": 1, "D": 1, "fr": 1, "p0": 1},
        grid=grid,
    )
    return model, idx


def decode(fit: Any, d: Any, which: int, model: Any) -> tuple[np.ndarray, np.ndarray]:
    """Decoded latent x and true z at each decoded time, over the half's trials."""
    sd, _, _ = fit.spike_data(d, which)
    grad = Grads(fit.GRID, fit.BOUNDARY, num_neuron=int(d["k"]), with_trial_end=True)
    paths, _ = Viterbi(grad).run_viterbi(sd, model)
    rows = np.flatnonzero(d["half"] == which)
    z_window, dt = d["z_window"], float(d["dt_s"])
    xs, zs = [], []
    for j, row in enumerate(rows):
        times = np.concatenate(([0.0], np.cumsum(sd.data[j][0])))
        steps = np.minimum(np.round(times / dt).astype(int), z_window.shape[1] - 1)
        xs.append(np.asarray(paths[j], dtype=float))
        zs.append(z_window[row, steps].astype(float))
    return np.concatenate(xs), np.concatenate(zs)


def extrema(values: np.ndarray, x: np.ndarray) -> tuple[list[float], list[float]]:
    """Interior local minima and maxima of a curve on the grid x."""
    v = np.asarray(values)
    inner = np.arange(1, v.size - 1)
    minima = inner[(v[inner] < v[inner - 1]) & (v[inner] < v[inner + 1])]
    maxima = inner[(v[inner] > v[inner - 1]) & (v[inner] > v[inner + 1])]
    return [float(x[i]) for i in minima], [float(x[i]) for i in maxima]


def tuning_rows(
    drawn: cells.Cells, chosen: np.ndarray, fr: np.ndarray, x_grid: np.ndarray, line: Any
) -> list[dict[str, Any]]:
    """Each cell's fitted rate curve against its true tuning function, on the stretch of z
    the half's trials visit (1st to 99th percentile) that the latent's range covers.
    ``line`` holds the map's a and b and the true z at the decoded times."""
    a, b, z_seen = line["a"], line["b"], line["z"]
    lo_lat, hi_lat = sorted((a - b, a + b))
    lo = max(float(np.percentile(z_seen, 1)), lo_lat)
    hi = min(float(np.percentile(z_seen, 99)), hi_lat)
    z = np.linspace(lo, hi, 201)
    x = (z - a) / b
    z_edge = a - b  # where the frozen edge, x = -1, falls on the true z axis
    edge_end = 0 if b > 0 else -1
    rows = []
    for c, cell in enumerate(np.asarray(chosen).tolist()):
        fitted = np.interp(x, x_grid, fr[:, c])
        true = drawn.rates(z, [cell])[0]
        shape = str(drawn.shape[cell])
        group = shape
        if shape == "sigmoid":
            group = LOW if true[edge_end] < true[-1 - edge_end] else HIGH
        corr = float(np.corrcoef(fitted, true)[0, 1]) if np.std(true) > 1e-9 else None
        rows.append(
            {
                "cell": int(cell),
                "shape": shape,
                "group": group,
                "mean_true_hz": float(true.mean()),
                "rel_rms": float(np.sqrt(np.mean((fitted - true) ** 2)) / true.mean()),
                "corr": corr,
                "edge_fitted_hz": float(fr[0, c]),
                "edge_true_hz": float(drawn.rates(np.array([z_edge]), [cell])[0, 0]),
            }
        )
    return rows


def epoch_times(log: Path) -> list[list[float]]:
    """Seconds per epoch for each half, from NeuralFlow's iteration lines. The last epoch
    of each half has no following start, so it is not timed."""
    starts: list[list[tuple[int, datetime]]] = []
    for line in log.read_text(encoding="utf-8").splitlines():
        if not line.endswith(", Iteration 0"):
            continue
        stamp = datetime.strptime(line[:23], "%Y-%m-%d %H:%M:%S,%f")
        epoch = int(line.split("Epoch ")[1].split(",")[0])
        if not starts or epoch <= starts[-1][-1][0]:
            starts.append([])
        starts[-1].append((epoch, stamp))
    return [[(b[1] - a[1]).total_seconds() for a, b in itertools.pairwise(half)] for half in starts]


def points_at(
    fit: Any, d: Any, h: int, *, res: dict[str, Any], epoch: int, ctx: dict[str, Any]
) -> dict[str, Any]:
    """One half's model after ``epoch`` epochs: its map onto the true z, its stable points
    and ridges on that axis, and how many of the truth's it finds."""
    model, idx = model_at(res, epoch, ctx["grid"])
    x, z = decode(fit, d, h, model)
    b, a = np.polyfit(x, z, 1)
    r2 = 1 - np.sum((z - (a + b * x)) ** 2) / np.sum((z - z.mean()) ** 2)
    diffusion = float(np.ravel(res["D"][idx])[0])
    phi = -np.log(np.asarray(res["peq"][idx])[0]) * diffusion
    minima, maxima = extrema(phi, ctx["x_grid"])
    stable_z = sorted(float(a + b * m) for m in minima)
    ridges_z = sorted(float(a + b * m) for m in maxima)
    recovery = {}
    for tol in TOLERANCES:
        sf, si, _, _ = match(tuple(stable_z), tuple(d["stable"]), tol)
        rf, ri, _, _ = match(tuple(ridges_z), tuple(d["ridges"]), tol)
        recovery[tol] = {"stable_found": sf, "ridges_found": rf, "invented": si + ri}
    return {
        "epoch": epoch,
        "idx": idx,
        "x": x,
        "z": z,
        "a": float(a),
        "b": float(b),
        "r2": float(r2),
        "D": diffusion,
        "stable_z": stable_z,
        "ridges_z": ridges_z,
        "recovery": recovery,
    }


def half_summary(
    fit: Any, d: Any, h: int, *, res: dict[str, Any], fc: dict[str, Any], ctx: dict[str, Any]
) -> dict[str, Any]:
    """Map, recovery, ridge check and tuning rows of one half at its selected epoch, and its
    map and recovery at the last epoch."""
    last = int(np.asarray(res["iter_num"])[-1])
    epoch = fc[f"selected_epoch_half{h}"]
    sel = points_at(fit, d, h, res=res, epoch=last if epoch is None else epoch, ctx=ctx)
    final = sel if sel["epoch"] == last else points_at(fit, d, h, res=res, epoch=last, ctx=ctx)
    a, b, x, z = sel["a"], sel["b"], sel["x"], sel["z"]
    z_decoded = a + b * x  # each decoded position on the true axis
    lo, hi = (float(v) for v in np.percentile(z_decoded, [1, 99]))
    ridge = min(sel["ridges_z"], key=abs) if sel["ridges_z"] else None
    true_ridge = float(d["ridges"][0])
    ridge_check: dict[str, Any] = {
        "data_range": [lo, hi],
        "ridge": ridge,
        "inside": ridge is not None and lo < ridge < hi,
        "error": None if ridge is None else abs(ridge - true_ridge),
        "decoded_near_fitted": (
            None if ridge is None else float(np.mean(np.abs(z_decoded - ridge) <= NEAR))
        ),
        "true_near_true": float(np.mean(np.abs(z - true_ridge) <= NEAR)),
    }
    ridge_check["off"] = not (
        ridge_check["inside"]
        and ridge_check["error"] is not None
        and ridge_check["error"] <= RIDGE_TOLERANCE
    )
    d_path = [float(np.ravel(v)[0]) for v in res["D"]]
    at_floor = next((e for e, v in enumerate(d_path) if v <= MINIMUM_D * (1 + 1e-9)), None)
    fr = np.asarray(res["fr"][sel["idx"]])[0]
    rows = tuning_rows(ctx["drawn"], ctx["chosen"], fr, ctx["x_grid"], {"a": a, "b": b, "z": z})
    keep = ("epoch", "a", "b", "r2", "D", "stable_z", "ridges_z", "recovery")
    return {
        **{k: sel[k] for k in keep},
        "final": {k: final[k] for k in keep},
        "ridge_check": ridge_check,
        "D_path": d_path,
        "D_first_at_floor": at_floor,
        "rows": rows,
    }


def compare_groups(halves: list[dict[str, Any]]) -> dict[str, Any]:
    """Relative errors by group and half, and the low-side sigmoids' ratios to the others."""
    groups: dict[str, list[list[float]]] = {g: [[], []] for g in GROUPS}
    for h, half in enumerate(halves):
        for row in half["rows"]:
            groups[row["group"]][h].append(row["rel_rms"])
    ratios: dict[str, list[float | None]] = {"other sigmoids": [], "all other tuned cells": []}
    for h in (0, 1):
        low = groups[LOW][h]
        for name, vals in (
            ("other sigmoids", groups[HIGH][h]),
            ("all other tuned cells", groups[HIGH][h] + groups["bump"][h]),
        ):
            ratio = float(np.median(low) / np.median(vals)) if low and vals else None
            ratios[name].append(ratio)
    flagged = any(r is not None and r >= MARKEDLY for rs in ratios.values() for r in rs)
    return {"groups": groups, "ratios": ratios, "flagged": flagged}


def _q(values: list[float]) -> str:
    if not values:
        return "none"
    q1, q2, q3 = np.percentile(values, [25, 50, 75])
    return f"{q2:.3f} ({q1:.3f} to {q3:.3f})"


def _timing_section(ctx: dict[str, Any]) -> list[str]:
    timing, gpu = ctx["timing"], ctx["gpu"]
    total = timing["total_seconds"]

    def row(t: dict[str, Any]) -> str:
        halves = " | ".join(
            f"{t[f'half{h}']['seconds']:.0f} s ({t[f'half{h}']['trials']} trials, "
            f"{t[f'half{h}']['spikes']} spikes)"
            for h in (0, 1)
        )
        both = t["total_seconds"]
        return f"| {t['device']} | {halves} | {both:.0f} s ({both / 60:.1f} min) |"

    out = ["## Time per fit", "", "| Device | Half 0 | Half 1 | Both halves |", "|---|---|---|---|"]
    out.append(row(timing))
    if gpu:
        out += [row(gpu), "", f"Measured speedup of the GPU: {total / gpu['total_seconds']:.2f}."]
    out += [
        "",
        "Seconds per epoch on the CPU, from NeuralFlow's own timestamps. The line search on D "
        "runs at the start of the epochs it is scheduled for.",
        "",
        "| Half | Epochs timed | Median | Slowest three |",
        "|---|---|---|---|",
    ]
    for h, secs in enumerate(ctx["epoch_s"]):
        if secs:
            top = ", ".join(f"{s:.1f}" for s in sorted(secs)[-3:][::-1])
            out.append(f"| {h} | {len(secs)} | {np.median(secs):.1f} s | {top} s |")
    return out


def _loss_section(losses: list[dict[int, float]]) -> list[str]:
    out = [
        "## (1) Loss by epoch",
        "",
        "NeuralFlow's training loss, the negative log-likelihood, after each epoch.",
        "",
        "| Epochs done | Half 0 | Half 1 |",
        "|---|---|---|",
    ]
    for e in sorted(set(losses[0]) | set(losses[1])):
        vals = [f"{losses[h][e]:.1f}" if e in losses[h] else "" for h in (0, 1)]
        out.append(f"| {e} | {vals[0]} | {vals[1]} |")
    for h in (0, 1):
        ep = sorted(losses[h])
        if len(ep) > 11:
            whole = losses[h][ep[-1]] - losses[h][ep[0]]
            last = losses[h][ep[-1]] - losses[h][ep[-11]]
            out += [
                "",
                f"Half {h}: the last 10 epochs moved the loss by {last:.1f}, which is "
                f"{100 * last / whole:.1f}% of its whole change of {whole:.1f}.",
            ]
    return out


def _fit_sections(d: Any, halves: list[dict[str, Any]]) -> list[str]:
    out = [
        "## Recovery of two_wells",
        "",
        "Each half's latent is mapped onto the true z by the least-squares line from the decoded "
        "latent to the true z at the decoded times. The stable points and ridges are the interior "
        "minima and maxima of the fitted potential, mapped the same way. The truth has stable "
        f"points at {', '.join(f'{v:g}' for v in d['stable'])} and a ridge at "
        f"{', '.join(f'{v:g}' for v in d['ridges'])}.",
        "",
        "| Half | Epoch | Map z = a + b x | R squared | Stable points (z) | Ridges (z) | "
        + " | ".join(f"Within {t}" for t in TOLERANCES)
        + " |",
        "|---|---|---|---|---|---|" + "---|" * len(TOLERANCES),
    ]
    for h, half in enumerate(halves):
        points = [half] if half["final"]["epoch"] == half["epoch"] else [half, half["final"]]
        for pt in points:
            found = [
                f"bottoms {r['stable_found']} of 2, ridge {r['ridges_found']} of 1, "
                f"invented {r['invented']}"
                for r in (pt["recovery"][t] for t in TOLERANCES)
            ]
            stable = ", ".join(f"{v:.3f}" for v in pt["stable_z"]) or "none"
            ridges = ", ".join(f"{v:.3f}" for v in pt["ridges_z"]) or "none"
            label = "selected" if pt is half else "last"
            out.append(
                f"| {h} | {pt['epoch']} ({label}) | {pt['a']:.3f} + {pt['b']:.3f} x | "
                f"{pt['r2']:.3f} | {stable} | {ridges} | " + " | ".join(found) + " |"
            )
    return out


def fc_reading(fc: dict[str, Any]) -> dict[str, Any]:
    """The divergence curve read epoch by epoch: the stretches above the threshold, the first
    crossing the package's rule uses, whether the halves came back below the threshold
    afterwards, and the last epoch below it."""
    js, ep1 = fc["JS"], fc["min_inds_1"]
    thres, n = fc["JS_thres"], len(fc["min_inds_1"])
    spans: list[list[int]] = []
    for i in range(n):
        if js[i] > thres:
            if spans and spans[-1][1] == ep1[i - 1]:
                spans[-1][1] = ep1[i]
            else:
                spans.append([ep1[i], ep1[i]])
    above = [i for i in range(n) if js[i] > thres and ep1[i] >= fc["epoch_offset"]]
    below = [ep1[i] for i in range(n) if js[i] <= thres]
    first_above = ep1[above[0]] if above else None
    return {
        "spans": spans,
        "first_above": first_above,
        "transient": first_above is not None and bool(below) and below[-1] > first_above,
        "last_below": below[-1] if below else None,
    }


def mirror_check(
    fc: dict[str, Any], results: list[dict[str, Any]], halves: list[dict[str, Any]], x: np.ndarray
) -> dict[str, Any]:
    """The evidence behind the package's mirror check (fc_base.py, NeedToReflect): each half's
    p0 peaks on either side at the saved model it compares, and the signs of the two halves'
    decoded maps at the last epoch. A flip against maps of the same sign is suspect."""
    idx = min(500, int(results[0]["iter_num"][-1]) - 1, int(results[1]["iter_num"][-1]) - 1)
    peaks = []
    for res in results:
        p0 = np.asarray(res["p0"][idx])[0]
        peaks.append({"left": float(p0[x < 0].max()), "right": float(p0[x > 0].max())})
    slopes = [half["final"]["b"] for half in halves]
    suspect = bool(fc["invert_half1"]) and bool(np.sign(slopes[0]) == np.sign(slopes[1]))
    return {"index": idx, "peaks": peaks, "slopes": slopes, "suspect": suspect}


def _agreement_section(
    fc: dict[str, Any], halves: list[dict[str, Any]], mirror: dict[str, Any]
) -> list[str]:
    """When the two halves' potentials agreed under the package's feature-consistency check."""
    js, ep1, ep2 = fc["JS"], fc["min_inds_1"], fc["min_inds_2"]
    thres, n = fc["JS_thres"], len(fc["min_inds_1"])
    reading = fc_reading(fc)
    spans, first_above = reading["spans"], reading["first_above"]
    above_text = (
        "The smoothed divergence was above the threshold at "
        + ("epoch " if len(spans) == 1 and spans[0][0] == spans[0][1] else "epochs ")
        + ", ".join(f"{a} to {b}" if a != b else f"{a}" for a, b in spans)
        + f" and at or below it at every other epoch up to {ep1[-1]}."
        if spans
        else "The smoothed divergence was at or below the threshold at every epoch up to "
        f"{ep1[-1]}."
    )
    if first_above is None:
        verdict = (
            "The divergence never exceeded the threshold, so the halves never parted and the "
            "check returns the last model, as the package does when its threshold is not crossed."
        )
    else:
        verdict = (
            f"The divergence first exceeded the threshold at epoch {first_above}, so the check "
            "selects the model just before it."
        )
    if mirror["suspect"]:
        (p, q), (b0, b1) = mirror["peaks"], mirror["slopes"]
        verdict += (
            " The package's mirror check flipped half 1 before comparing. It compares where each "
            f"half's p0 peaks at saved model {mirror['index']}. There p0 has two peaks, left and "
            f"right, of {p['left']:.3f} and {p['right']:.3f} in half 0 and {q['left']:.3f} and "
            f"{q['right']:.3f} in half 1, so the taller one lies on opposite sides by a small "
            "margin. The decoded maps of both halves have the same sign at the last epoch "
            f"(slopes {b0:.3f} and {b1:.3f}), so by their decoded paths the halves are not mirror "
            "images. The curve therefore compares half 0 with a flipped half 1, and neither its "
            "crossings nor the selected epochs test the halves' agreement, so the transient "
            "reading does not apply."
        )
    elif reading["transient"]:
        verdict += (
            " The divergence then fell back below the threshold, so the check selected an epoch "
            "before a transient divergence. The package's rule assumes a single divergence. For "
            "information only, the last epoch below the threshold is "
            f"{reading['last_below']}, which the rule proposed for Charlie's review would select "
            "(D-95). The package's rule is unchanged."
        )
    out = [
        "## (2) When the two halves' potentials agreed",
        "",
        "The package's feature-consistency check compares each saved model of half 0 with the "
        f"half-1 models of nearby feature complexity (stride {fc['FC_stride']}) and keeps the "
        "smallest Jensen-Shannon divergence between them, smoothed over "
        f"{fc['smoothing_kernel']} models. The halves count as agreeing while the divergence "
        f"stays at or below {thres}. Both halves start from the same initial model, so they "
        "agree from the first comparison, and the check selects the last model before the "
        "divergence first exceeds the threshold, ignoring the first "
        f"{fc['epoch_offset']} epochs. Settings are the package example's, with terminal time "
        f"{fc['terminal_time']}. The package's smoothing leaves the last "
        f"{fc['smoothing_kernel'] // 2} values unsmoothed (fc_base.py, moving_average), so a "
        "crossing there rests on single models.",
        "",
        f"{above_text} {verdict} Selected epochs: "
        f"{halves[0]['epoch']} for half 0 and {halves[1]['epoch']} for half 1. The package's "
        f"mirror check {'flipped' if fc['invert_half1'] else 'did not flip'} half 1.",
        "",
        "The full curve, one row per saved epoch:",
        "",
        "| Half 0 epoch | Matched half 1 epoch | Divergence (smoothed) |",
        "|---|---|---|",
    ]
    out += [f"| {ep1[i]} | {ep2[i]} | {js[i]:.6f} |" for i in range(n)]
    return out


def _ridge_section(d: Any, halves: list[dict[str, Any]]) -> list[str]:
    """Whether the fitted ridge sits inside the data range, against the truth."""
    true_ridge = float(d["ridges"][0])
    out = [
        "## (3) The ridge against the data",
        "",
        "The fitted ridge is the interior maximum of the potential nearest zero, mapped onto the "
        "true z. The data range is the 1st to 99th percentile of the half's decoded positions on "
        f"the same axis. The true ridge is at {true_ridge:g}. Visits count the share of decoded "
        f"positions within {NEAR} of the fitted ridge, and of true positions within {NEAR} of the "
        "true ridge. My reading of the ridge being off, for Aarushi to change: not within "
        f"{RIDGE_TOLERANCE} of the truth, or outside the data range.",
        "",
        "| Half | Data range (z) | Fitted ridge (z) | Inside | Error | Decoded visits | "
        "True visits | Off |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for h, half in enumerate(halves):
        c = half["ridge_check"]
        ridge = "none" if c["ridge"] is None else f"{c['ridge']:.3f}"
        err = "none" if c["error"] is None else f"{c['error']:.3f}"
        near = c["decoded_near_fitted"]
        visits = "none" if near is None else f"{near:.3f}"
        lo, hi = c["data_range"]
        out.append(
            f"| {h} | {lo:.3f} to {hi:.3f} | {ridge} | {'yes' if c['inside'] else 'no'} | "
            f"{err} | {visits} | {c['true_near_true']:.3f} | {'yes' if c['off'] else 'no'} |"
        )
    return out


def _noise_section(d: Any, halves: list[dict[str, Any]]) -> list[str]:
    """The fitted noise D against NeuralFlow's floor and the truth's equivalent."""
    sigma = float(str(d["meta"][0]).split("sigma=")[1].split()[0])
    out = [
        "## Noise",
        "",
        "NeuralFlow's latent moves as dx = D F(x) dt + sqrt(2 D) dW, and the toy's ball as "
        f"dz = drift dt + sigma dW with sigma {sigma:g}. Through a half's map z = a + b x, the "
        "truth's noise corresponds to D = (sigma / b) squared / 2. NeuralFlow clips D at "
        f"{MINIMUM_D:g} (its settings.MINIMUM_D).",
        "",
        "| Half | D at the selected epoch | First epoch at the floor | Truth's equivalent D |",
        "|---|---|---|---|",
    ]
    for h, half in enumerate(halves):
        first = half["D_first_at_floor"]
        equivalent = (sigma / half["b"]) ** 2 / 2
        out.append(
            f"| {h} | {half['D']:.4f} | {'never' if first is None else first} | {equivalent:.4f} |"
        )
    out += ["", "D's path, after each epoch:", ""]
    for h, half in enumerate(halves):
        path = half["D_path"]
        first = half["D_first_at_floor"]
        early = range(min(len(path), (first or 0) + 2 if first is not None else 11))
        later = range(10 * -(-len(early) // 10), len(path), 10)
        shown = sorted(set(early) | set(later) | {len(path) - 1})
        out.append(f"- Half {h}: " + ", ".join(f"epoch {e} {path[e]:.4f}" for e in shown) + ".")
    return out


def _tuning_section(halves: list[dict[str, Any]], cmp: dict[str, Any]) -> list[str]:
    groups, ratios = cmp["groups"], cmp["ratios"]
    out = [
        "## The cost of freezing C",
        "",
        "D-93 keeps each cell's rate at the left edge of the latent (x = -1) at its data-based "
        "start. Each cell's fitted rate curve is compared with its true tuning function on the "
        "stretch of z the half's trials visit (1st to 99th percentile of the true z at the "
        "decoded times). The relative error is the root mean square of the difference divided "
        "by the cell's mean true rate there. Which side of a sigmoid lies at the frozen edge "
        "depends on the sign of each half's map.",
        "",
        "| Group | Half 0 cells | Half 0 relative error, median (quartiles) | Half 1 cells | "
        "Half 1 relative error, median (quartiles) |",
        "|---|---|---|---|---|",
    ]
    for g in GROUPS:
        out.append(
            f"| {g} | {len(groups[g][0])} | {_q(groups[g][0])} | {len(groups[g][1])} | "
            f"{_q(groups[g][1])} |"
        )
    out += [
        "",
        "Ratio of the median relative error of sigmoids with their low side at the frozen edge "
        "to the median of each comparison group, half 0 then half 1:",
        "",
    ]
    for name, rs in ratios.items():
        out.append(f"- {name}: " + ", ".join("none" if r is None else f"{r:.2f}" for r in rs))
    verdict = (
        "Flagged: the frozen edge costs the low-side sigmoids markedly more, so D-93 is to be "
        "revisited."
        if cmp["flagged"]
        else "Not flagged by that criterion."
    )
    out += [
        "",
        f"Working criterion for markedly worse, for Aarushi to change: a ratio of {MARKEDLY} or "
        f"more in either half. {verdict}",
        "",
        "### Per cell",
        "",
        "Relative error, the correlation of the fitted with the true curve (none for flat cells), "
        "and the rate at the frozen edge, fitted against true.",
        "",
        "| Cell | Shape | Half 0 group | Half 0 error | Half 0 r | Half 0 edge Hz, fitted / true "
        "| Half 1 group | Half 1 error | Half 1 r | Half 1 edge Hz, fitted / true |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]

    def part(r: dict[str, Any]) -> str:
        corr = "none" if r["corr"] is None else f"{r['corr']:.2f}"
        edge = f"{r['edge_fitted_hz']:.2f} / {r['edge_true_hz']:.2f}"
        return f"{r['group']} | {r['rel_rms']:.3f} | {corr} | {edge}"

    for r0, r1 in zip(halves[0]["rows"], halves[1]["rows"], strict=True):
        out.append(f"| {r0['cell']} | {r0['shape']} | {part(r0)} | {part(r1)} |")
    return out


def build(args: argparse.Namespace) -> tuple[str, dict[str, Any]]:
    fit = _fit_module()
    d = np.load(args.input)
    run = Path(args.run)
    timing = json.loads((run / "timing.json").read_text(encoding="utf-8"))
    fc = json.loads((run / "fc.json").read_text(encoding="utf-8"))
    results = []
    for h in (0, 1):
        with (run / f"results_half{h}.pkl").open("rb") as f:
            results.append(pickle.load(f))
    losses: list[dict[int, float]] = [{}, {}]
    for line in (run / "epochs.tsv").read_text(encoding="utf-8").splitlines():
        parts = line.split("\t")
        if parts[0] in ("0", "1"):
            losses[int(parts[0])][int(parts[1])] = float(parts[2])

    grid = neuralflow.GLLgrid(**fit.GRID)
    ctx = {
        "grid": grid,
        "x_grid": np.asarray(grid.x_d),
        "drawn": cells.draw_cells(load_config(), seed=int(d["cells_seed"])),
        "chosen": np.asarray(d["chosen"]),
    }
    halves = [half_summary(fit, d, h, res=results[h], fc=fc, ctx=ctx) for h in (0, 1)]
    cmp = compare_groups(halves)
    mirror = mirror_check(fc, results, halves, ctx["x_grid"])
    gpu = None
    if args.gpu_run:
        gpu = json.loads((Path(args.gpu_run) / "timing.json").read_text(encoding="utf-8"))
    meta = [str(m) for m in d["meta"]]
    deviation = [
        f"Stated deviation for this run: {line.split(chr(9), 1)[1]}. Its results answer the "
        "diagnostic's question only.\n"
        for line in (run / "epochs.tsv").read_text(encoding="utf-8").splitlines()
        if line.startswith("# deviation\t")
    ]
    # A full commit hash reads as a secret to the repository's scanner, so the report
    # names the short form.
    meta[1] = " ".join(
        f"revision={w.split('=')[1][:7]}" if w.startswith("revision=") else w
        for w in meta[1].split()
    )
    lines = [
        f"# {args.title}",
        "",
        "Draft for Aarushi. This is the toy mouse, not a result about any mouse. The run fits "
        f"NeuralFlow to two_wells at {int(d['k'])} cells under D-92 and D-93: a grid of 16 "
        "elements, no line search on C, C out of Adam's update, the line search on D at the "
        f"package example's epochs, {timing['epochs']} epochs and the example's "
        "feature-consistency settings. Both halves run one after the other in one process, "
        + (
            "with no other fit running."
            if args.concurrent == 1
            else f"with {args.concurrent} fits running at once on the machine, so its times are "
            "not a clean timing."
        ),
        "",
        *deviation,
        f"Input: {meta[0]}. {meta[1]}. Seeds: {meta[2].removeprefix('seeds ')}. Report built at "
        f"{git_commit(REPO_ROOT)[:7]}. NeuralFlow at 508cf7b.",
        "",
        *_loss_section(losses),
        "",
        *_agreement_section(fc, halves, mirror),
        "",
        *_ridge_section(d, halves),
        "",
        *_fit_sections(d, halves),
        "",
        *_noise_section(d, halves),
        "",
        *_tuning_section(halves, cmp),
        "",
        *_timing_section(
            {"timing": timing, "gpu": gpu, "epoch_s": epoch_times(run / "iterations.log")}
        ),
        "",
        "## Known limits",
        "",
        *[f"- {limit}" for limit in ROUTE_B_LIMITS],
    ]
    summary = {
        "timing": timing,
        "gpu_timing": gpu,
        "fc": {k: v for k, v in fc.items() if not isinstance(v, list)},
        "ratios": cmp["ratios"],
        "flagged": cmp["flagged"],
        "mirror": mirror,
        "halves": halves,
    }
    return "\n".join(lines) + "\n", summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--gpu-run", type=Path)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--record", type=Path, default=RUNS / "route_b_timed")
    ap.add_argument("--concurrent", type=int, default=1, help="fits running at once")
    ap.add_argument("--title", default="Route B: the timed fit")
    args = ap.parse_args(argv)
    text, summary = build(args)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    args.record.mkdir(parents=True, exist_ok=True)
    runs = [("cpu", args.run)] + ([("gpu", args.gpu_run)] if args.gpu_run else [])
    for device, run in runs:
        for name in ("epochs.tsv", "timing.json", "fc.json"):
            text = (run / name).read_text(encoding="utf-8")
            text = text if text.endswith("\n") else text + "\n"
            (args.record / f"{device}_{name}").write_text(text, encoding="utf-8")
    summary_text = json.dumps(summary, indent=1, default=str) + "\n"
    (args.record / "summary.json").write_text(summary_text, encoding="utf-8")
    print(f"wrote {args.out} and {args.record}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
