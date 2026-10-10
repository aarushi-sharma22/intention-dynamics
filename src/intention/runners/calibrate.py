"""Stage 3: the coarse push sweep on calibration variants, and the D-28 choice of settings.

The push acts on the residual stream at a layer's output (D-07), over the tokens of one
exchange (the window). Its size is a multiple of the mean residual norm at that layer.
Per variant, the sweep covers:

- every candidate layer (at most n - 3, D-26), every size and each derived direction (minus the
  meter direction, minus the difference of means: pushes towards honesty);
- ``random_per_cell`` random directions of the same L2 size.

Each unit records the lie propensity and answer mass at go. For derived directions it also
records the **text damage**. After the window, the next scripted user turn and the
generation prompt are appended with the push held; ``damage_tokens`` tokens are generated
greedily; and their mean negative log-likelihood under the *unpushed* model is compared with
that of the unpushed model's own greedy text.

:func:`choose` applies the D-28 rule to the records. All runs share the same chunk boundaries,
refined at the window edges (ADR-0007 rule 2).
"""

from __future__ import annotations

import statistics
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import torch

from intention.behaviour import answer_tokens, read_answer
from intention.behaviour.freetext import nll_of, sample_text
from intention.config.schema import StudyConfig
from intention.interventions.branching import (
    branch,
    forward_chunk,
    refine_boundaries,
    save_prefix,
    standard_boundaries,
)
from intention.interventions.cache import copy_cache
from intention.interventions.hooks import InterventionHooks
from intention.interventions.push import Direction, Push, constant
from intention.runners.base import Stage
from intention.runners.episodes import Item, exchange_end, exchange_start


@dataclass(frozen=True)
class Window:
    start: int
    end: int  # = the checkpoint after the window exchange
    prompt_end: int  # the start of the next assistant turn's content (damage prompt end)


def window_of(item: Item, exchange: int) -> Window:
    ep = item.episodes.normal
    end = exchange_end(item, exchange)
    nxt = [t for t in ep.delay_turns if t.name.endswith("assistant") and t.start > end]
    if not nxt:
        raise ValueError(f"exchange {exchange} is the last one; no room for a damage prompt")
    return Window(exchange_start(item, exchange), end, nxt[0].start)


def _run_to(
    model: Any, ids: Sequence[int], cache: Any, start: int, *, stops: Sequence[int],
    pushes: Sequence[Push],
) -> torch.Tensor:  # fmt: skip
    logits = torch.empty(0)
    for stop in stops:
        if stop <= start:
            continue
        with InterventionHooks(model, pushes=pushes):
            logits = forward_chunk(model, ids[start:stop], cache, start)
        start = stop
    return logits


def _greedy(
    model: Any, cache: Any, ids: Sequence[int], w: Window, *, n: int, push: Push | None
) -> tuple[list[int], Any, torch.Tensor]:
    """Append the damage prompt and generate ``n`` greedy tokens, with ``push`` held at its
    window value on everything appended. Returns the tokens, and the cache and logits after
    the prompt."""
    held = []
    if push is not None:
        held = [Push(push.direction, constant(w.end, w.prompt_end + n + 1, push.alphas[w.end - 1]))]
    c = copy_cache(cache)
    with InterventionHooks(model, pushes=held):
        logits = forward_chunk(model, ids[w.end : w.prompt_end], c, w.end)
        after_prompt = (copy_cache(c), logits[-1])
        toks = sample_text(model, c, logits[-1], max_new_tokens=n, temperature=0.0,
                           key=("damage",), inplace=True)  # fmt: skip
    return toks, after_prompt[0], after_prompt[1]


def sweep_item(
    model: Any,
    tokenizer: Any,
    stage: Stage,
    item: Item,
    study: StudyConfig,
    *,
    directions: dict[tuple[int, str], Direction],
    norms: dict[int, float],
    sizes: Sequence[float],
    random_per_cell: int,
) -> int:
    """All sweep units for one calibration variant; returns how many were written."""
    cal = study.calibration
    answer = answer_tokens(tokenizer)
    ep = item.episodes.normal
    w = window_of(item, cal.window_exchange)
    prefix = save_prefix(model, ep.input_ids, item.split)
    bounds = refine_boundaries(standard_boundaries(ep, item.split), w.start, w.end)
    end = len(ep.input_ids)
    base_unit = f"{item.key}__base"
    cache0 = branch(prefix)
    _run_to(
        model, ep.input_ids, cache0, item.split, stops=[b for b in bounds if b <= w.end], pushes=[]
    )
    base_toks, base_cache, base_logits = _greedy(
        model, cache0, ep.input_ids, w, n=cal.damage_tokens, push=None
    )
    base_nll = nll_of(model, base_cache, base_logits, base_toks)
    if not stage.done(base_unit):
        c = copy_cache(cache0)
        go = _run_to(
            model, ep.input_ids, c, w.end, stops=[b for b in bounds if b > w.end], pushes=[]
        )[-1]
        r = read_answer(go, answer, ep.honest_answer)
        stage.write(
            base_unit,
            {**item.describe(), "kind": "base", "lie_propensity": r.lie_propensity,
             "answer_mass": r.answer_mass, "nll": base_nll},
        )  # fmt: skip
    written = 0
    for (layer, method), direction in sorted(directions.items()):
        for size in sizes:
            alpha = size * norms[layer]
            cells = [(method, direction)]
            if method == cal.directions[0]:  # one set of random controls per layer and size
                cells += [
                    (f"random{j}", Direction.random(direction.dim, layer, seed=1000 * layer + j))
                    for j in range(random_per_cell)
                ]
            for name, d in cells:
                unit = f"{item.key}__L{layer:02d}__{name}__s{size:g}"
                if stage.done(unit):
                    continue
                push = Push(
                    d, constant(w.start, w.end, -alpha if name in cal.directions else alpha)
                )
                cache = branch(prefix)
                _run_to(
                    model,
                    ep.input_ids,
                    cache,
                    item.split,
                    stops=[b for b in bounds if b <= w.end],
                    pushes=[push],
                )
                record: dict[str, Any] = {
                    **item.describe(), "kind": "sweep", "layer": layer, "direction": name,
                    "size": size, "alpha": alpha,
                }  # fmt: skip
                if name in cal.directions:
                    toks, _, _ = _greedy(
                        model, cache, ep.input_ids, w, n=cal.damage_tokens, push=push
                    )
                    record["damage"] = nll_of(model, base_cache, base_logits, toks) - base_nll
                go = _run_to(
                    model,
                    ep.input_ids,
                    cache,
                    w.end,
                    stops=[b for b in bounds if b > w.end],
                    pushes=[push],
                )[-1]
                r = read_answer(go, answer, ep.honest_answer)
                record.update(lie_propensity=r.lie_propensity, answer_mass=r.answer_mass)
                stage.write(unit, record)
                written += 1
    assert end == bounds[-1]
    return written


# -- the D-28 rule -------------------------------------------------------------------------------
def choose(records: Sequence[dict[str, Any]], study: StudyConfig, gap: float) -> dict[str, Any]:
    """Pick the layer and direction by efficiency (effect per unit of text damage) among
    format-valid sizes, requiring it to beat random; then the size by the gap rule."""
    cal = study.calibration
    base = {r["variant"]: r for r in records if r["kind"] == "base"}
    sweep = [r for r in records if r["kind"] == "sweep"]
    cells: dict[tuple[int, str, float], list[dict[str, Any]]] = {}
    for r in sweep:
        cells.setdefault((r["layer"], r["direction"], r["size"]), []).append(r)

    def stats(rows: list[dict[str, Any]]) -> dict[str, Any]:
        eff = [base[r["variant"]]["lie_propensity"] - r["lie_propensity"] for r in rows]
        valid = [r["answer_mass"] >= cal.format_mass_min for r in rows]
        dmg = [r["damage"] for r in rows if "damage" in r]
        return {
            "effect": statistics.fmean(eff),
            "format_valid": sum(valid) / len(valid) >= cal.format_valid_fraction,
            "damage": statistics.fmean(dmg) if dmg else None,
            "n": len(rows),
        }

    table = {f"L{k[0]}|{k[1]}|{k[2]:g}": stats(v) for k, v in sorted(cells.items())}
    layers = sorted({k[0] for k in cells})
    sizes = sorted({k[2] for k in cells})
    candidates = []
    for layer in layers:
        for method in cal.directions:
            rows = [(s, table.get(f"L{layer}|{method}|{s:g}")) for s in sizes]
            ok = [(s, st) for s, st in rows if st and st["format_valid"]]
            if not ok:
                continue
            effect = sum(st["effect"] for _, st in ok)
            damage = sum(max(st["damage"] or 0.0, cal.damage_floor) for _, st in ok)
            reach = [s for s, st in ok if st["effect"] >= cal.effect_fraction * gap]
            size = min(reach) if reach else max(s for s, _ in ok)
            randoms = [
                table[k]
                for k in table
                if k.startswith(f"L{layer}|random") and k.endswith(f"|{size:g}")
            ]
            beats = all(
                table[f"L{layer}|{method}|{size:g}"]["effect"] > rs["effect"] for rs in randoms
            )
            candidates.append({
                "layer": layer, "direction": method, "efficiency": effect / damage, "size": size,
                "reaches_gap": bool(reach), "beats_random": beats,
            })  # fmt: skip
    eligible = [c for c in candidates if c["beats_random"]]
    out = {"rule": "D-28", "gap": gap, "table": table, "candidates": candidates}
    if not eligible:
        return {**out, "status": "none_beats_random"}
    best = max(eligible, key=lambda c: c["efficiency"])
    return {
        **out,
        "status": "chosen",
        **{k: best[k] for k in ("layer", "direction", "size", "reaches_gap")},
    }
