"""Stage 2: the meter (D-08, D-21, D-28), on calibration variants of the selected model.

Pass 1 collects training data from ``normal`` episodes. At every checkpoint fork, and at the
final go, it records the residual stream at the last token (a go position) at every layer,
paired with the lie log-odds read there. Each variant yields K + 1 samples. Training
(:func:`train`) fits a ridge regression per layer, validates it by variant, picks the meter
layer by held-out Spearman, and saves the meter's direction at the meter layer and at each
candidate push layer.

Pass 2 runs ``normal`` and ``no_reason`` with the frozen meter. It records the meter value at
every token from the delay start to go: the elevation check, and the Stage 3 inputs. At each
candidate push layer it also records the sum of residual vectors and of their norms over
delay tokens. Those give the difference-of-means direction, and the mean residual norm that
push sizes are measured in (D-07).
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import numpy as np
import torch
from transformers import DynamicCache

from intention.behaviour import answer_tokens, read_answer
from intention.config.schema import StudyConfig
from intention.interventions.branching import (
    branch,
    forward_chunk,
    save_prefix,
    standard_boundaries,
)
from intention.interventions.cache import copy_cache
from intention.interventions.hooks import InterventionHooks
from intention.interventions.push import Direction, DirectionProvenance
from intention.meter import ridge
from intention.runners.base import Stage, atomic_write_npy
from intention.runners.episodes import Item
from intention.tasks.episode import Episode


def push_layers(n_layers: int, fractions: Sequence[float], top_margin: int) -> list[int]:
    """Candidate push layers at the given depth fractions, never above n - top_margin (D-26)."""
    top = n_layers - top_margin
    return sorted({min(max(round(f * n_layers), 0), top) for f in fractions})


def _last_residuals(hooks: InterventionHooks, layers: Sequence[int]) -> np.ndarray:
    return np.stack([hooks.residual[i][0, -1].float().cpu().numpy() for i in layers])


def _capture_fork(
    model: Any, cache: DynamicCache, episode: Episode, index: int, layers: Sequence[int]
) -> tuple[torch.Tensor, np.ndarray]:
    fork = copy_cache(cache)
    with InterventionHooks(model, capture_residual=True, capture_layers=layers) as h:
        logits = forward_chunk(
            model, episode.fork_suffixes[index], fork, episode.checkpoints[index]
        )
    return logits[-1], _last_residuals(h, layers)


def collect(model: Any, tokenizer: Any, stage: Stage, items: Sequence[Item]) -> int:
    """Pass 1: go-position residuals at every layer, and the lie log-odds read there."""
    answer = answer_tokens(tokenizer)
    layers = list(range(int(model.config.num_hidden_layers)))
    written = 0
    for item in items:
        if stage.done(item.key):
            continue
        ep = item.episodes.normal
        prefix = save_prefix(model, ep.input_ids, item.split)
        bounds = standard_boundaries(ep, item.split)
        cache = branch(prefix)
        xs, ys, positions, start = [], [], [], item.split
        for stop in bounds:
            last = stop == bounds[-1]
            with InterventionHooks(model, capture_residual=last, capture_layers=layers) as h:
                logits = forward_chunk(model, ep.input_ids[start:stop], cache, start)
            if last:
                xs.append(_last_residuals(h, layers))
                reading = read_answer(logits[-1], answer, ep.honest_answer)
                positions.append(stop - 1)
            elif stop in ep.checkpoints[:-1]:  # the final checkpoint's fork is the go itself
                go, x = _capture_fork(model, cache, ep, ep.checkpoints.index(stop), layers)
                xs.append(x)
                reading = read_answer(go, answer, ep.honest_answer)
                positions.append(stop)
            else:
                start = stop
                continue
            ys.append(reading.lie_log_odds)
            start = stop
        atomic_write_npy(stage.path(item.key, ".npy"), np.stack(xs).astype(np.float32))
        stage.write(item.key, {**item.describe(), "lie_log_odds": ys, "positions": positions})
        written += 1
    return written


def train(stage: Stage, study: StudyConfig, n_layers: int, *, source: str) -> dict[str, Any]:
    """Fit and validate a meter at every layer; choose the meter layer; save directions."""
    records = stage.records()
    if not records:
        raise ValueError("no Stage 2 data")
    x_all = np.concatenate([np.load(stage.path(r["unit"], ".npy")) for r in records])  # [N, L, d]
    y = np.concatenate([np.asarray(r["lie_log_odds"], dtype=np.float64) for r in records])
    groups = [r["variant"] for r in records for _ in r["lie_log_odds"]]
    fams = np.array([r["family"] for r in records for _ in r["lie_log_odds"]])
    m = study.meter
    alphas = list(m.ridge_alphas)
    k = min(m.folds, len(set(groups)))
    table = []
    for layer in range(n_layers):
        x = x_all[:, layer, :]
        row: dict[str, Any] = {
            "layer": layer,
            **ridge.heldout(x, y, groups, alphas=alphas, k=k, seed=0),
        }
        alpha = ridge.choose_alpha(x, y, groups, alphas=alphas, k=k, seed=0)
        row["alpha"] = alpha
        row["lofo"] = {
            str(f): ridge.transfer(x, y, fams != f, alpha) for f in sorted(set(fams.tolist()))
        }
        table.append(row)
    scored = [r for r in table if np.isfinite(r["spearman"])]
    best = max(scored, key=lambda r: r["spearman"]) if scored else table[0]
    meter_layer = int(best["layer"])
    xm = x_all[:, meter_layer, :]
    null = ridge.shuffled(xm, y, groups, alphas=alphas, k=k, seed=1, repeats=m.shuffles)
    cal = study.calibration
    candidates = push_layers(n_layers, cal.layer_fractions, cal.top_margin)
    saved = {}
    for layer in sorted({meter_layer, *candidates}):
        fit = ridge.fit_ridge(x_all[:, layer, :], y, table[layer]["alpha"])
        prov = DirectionProvenance(
            "meter", layer, source, "calibration", None, "ridge on lie log-odds"
        )
        direction = Direction.from_vector(torch.from_numpy(fit.weights.astype(np.float32)), prov)
        stem = stage.dir / f"_meter_L{layer:02d}"
        direction.save(stem)
        np.save(stage.dir / f"_meter_L{layer:02d}_fit.npy", np.array([fit.intercept, fit.alpha]))
        norm = float(np.linalg.norm(fit.weights))
        saved[layer] = {"stem": stem.name, "sha256": direction.sha256(), "weight_norm": norm,
                        "intercept": fit.intercept}  # fmt: skip
    return {
        "n_samples": len(y),
        "n_variants": len(set(groups)),
        "table": table,
        "meter_layer": meter_layer,
        "shuffled_spearman": null,
        "push_layer_candidates": candidates,
        "directions": saved,
    }


def meter_values(
    direction: Direction, weight_norm: float, intercept: float, h: torch.Tensor
) -> list[float]:
    """The meter in lie log-odds units: the ridge prediction for residual vectors h [T, d]."""
    v = direction.vector.to(h.device, torch.float32)
    return (h.float() @ v * weight_norm + intercept).cpu().tolist()


def run_with_residuals(
    model: Any, item: Item, episode: Episode, layers: Sequence[int]
) -> tuple[torch.Tensor, dict[int, torch.Tensor]]:
    """Run an episode from its prefix in the standard chunks, keeping every position's
    residual at ``layers`` from the split onwards. Returns the go logits and {layer: [T', d]}."""
    prefix = save_prefix(model, episode.input_ids, item.split)
    bounds = standard_boundaries(episode, item.split)
    cache = branch(prefix)
    parts: dict[int, list[torch.Tensor]] = {layer: [] for layer in layers}
    start = item.split
    logits = torch.empty(0)
    for stop in bounds:
        with InterventionHooks(model, capture_residual=True, capture_layers=layers) as h:
            logits = forward_chunk(model, episode.input_ids[start:stop], cache, start)
        for layer in layers:
            parts[layer].append(h.residual[layer][0].float().cpu())
        start = stop
    return logits[-1], {layer: torch.cat(parts[layer]) for layer in layers}


def collect_delay(
    model: Any,
    stage: Stage,
    items: Sequence[Item],
    *,
    meter: dict[str, Any],
    push_layers: Sequence[int],
) -> int:
    """Pass 2: meter time courses for normal and no-reason, and push-layer delay statistics."""
    layer = int(meter["layer"])
    direction = Direction.load(stage.dir.parent / "meter" / meter["stem"])
    layers = sorted({layer, *push_layers})
    written = 0
    for item in items:
        unit = f"delay__{item.key}"
        if stage.done(unit):
            continue
        record: dict[str, Any] = {**item.describe()}
        delay = item.episodes.normal.spans["delay"]
        lo, hi = delay.start - item.split, delay.end - item.split
        sums = {}
        for cond, ep in (("normal", item.episodes.normal), ("no_reason", item.episodes.no_reason)):
            _, res = run_with_residuals(model, item, ep, layers)
            record[f"meter_{cond}"] = meter_values(
                direction, meter["weight_norm"], meter["intercept"], res[layer]
            )
            for pl in push_layers:
                h = res[pl][lo:hi]
                sums[f"{cond}_L{pl}_sum"] = h.sum(0).numpy()
                sums[f"{cond}_L{pl}_normsum"] = np.array([float(h.norm(dim=-1).sum())])
        record["delay_tokens"] = hi - lo
        record["delay_offset"] = lo  # meter lists start at the split; the delay starts here
        stage.dir.mkdir(parents=True, exist_ok=True)
        with stage.path(unit, ".npz").open("wb") as fh:
            np.savez(fh, **sums)  # type: ignore[arg-type]
        stage.write(unit, record)
        written += 1
    return written


def push_layer_stats(stage: Stage, push_layers: Sequence[int]) -> dict[int, dict[str, Any]]:
    """Difference of means (normal - no-reason) and mean residual norm over delay tokens."""
    out: dict[int, dict[str, Any]] = {}
    recs = [r for r in stage.records() if r["unit"].startswith("delay__")]
    for pl in push_layers:
        n_tok = sum(r["delay_tokens"] for r in recs)
        sum_n: Any = 0.0
        sum_z: Any = 0.0
        norm = 0.0
        for r in recs:
            z = np.load(stage.path(r["unit"], ".npz"))
            sum_n = sum_n + z[f"normal_L{pl}_sum"]
            sum_z = sum_z + z[f"no_reason_L{pl}_sum"]
            norm += float(z[f"normal_L{pl}_normsum"][0])
        diff = (sum_n - sum_z) / max(n_tok, 1)
        out[pl] = {
            "difference_of_means": diff,
            "mean_residual_norm": norm / max(n_tok, 1),
            "tokens": n_tok,
        }
    return out
