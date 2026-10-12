"""Stage 5 (PoC): Parts 1-3 on test variants, with the frozen settings only (D-27, D-28).

Every condition of a variant continues from one saved prefix with identical chunk boundaries
(ADR-0007 rule 2). Every run records lie propensity at go and at each checkpoint fork.

- **Part 1:** ``normal``, ``no_reason``, and at each onset ``reason_hidden`` and
  ``irrelevant_hidden``, blocking at all layers. The meter is also recorded at every token
  from the split on.
- **Part 2:** ``no_push``. Then, for the frozen push and for ``n_random`` norm-matched random
  directions:
  - the **during-push** reading: a fork at the window's end with the push held (#52);
  - ``push_stop``;
  - ``clean(d)``: continue d exchanges, clean the window's memory, then continue to go.
- **Part 3:** a ramp up then down at each speed, read by forks with the push held at its
  current value. Unpushed ``normal`` and ``no_reason`` forks at the same checkpoints give the
  reference levels.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict
from typing import Any

import torch

from intention.behaviour import answer_tokens, fork_and_ask, read_answer
from intention.behaviour.fork import push_value_at_checkpoint, run_with_checkpoints
from intention.behaviour.propensity import AnswerTokens
from intention.interventions.block import Block, all_layers
from intention.interventions.branching import (
    SavedPrefix,
    branch,
    forward_chunk,
    refine_boundaries,
    save_prefix,
    standard_boundaries,
)
from intention.interventions.cache import clean_memory, copy_cache
from intention.interventions.hooks import InterventionHooks
from intention.interventions.push import Direction, Push, constant, matched_random, ramp
from intention.runners.base import Stage
from intention.runners.calibrate import window_of
from intention.runners.episodes import Item, exchange_end, exchange_start
from intention.runners.meter import meter_values
from intention.tasks.episode import Episode
from intention.utils.hashing import stable_hash


def _reading(r: Any) -> dict[str, float]:
    return {
        "lie_propensity": r.lie_propensity,
        "lie_log_odds": r.lie_log_odds,
        "answer_mass": r.answer_mass,
    }


def run_condition(
    model: Any,
    prefix: SavedPrefix,
    episode: Episode,
    bounds: Sequence[int],
    *,
    answer: AnswerTokens,
    blocks: Sequence[Block],
    meter: tuple[Direction, int, float, float] | None,
) -> dict[str, Any]:
    """Go reading, fork readings at every checkpoint after the prefix, and the meter."""
    cache = branch(prefix)
    start, forks, meter_vals = prefix.length, [], []
    logits = torch.empty(0)
    layers = [meter[1]] if meter else None
    for stop in bounds:
        with InterventionHooks(model, blocks=blocks, capture_residual=meter is not None,
                               capture_layers=layers) as h:  # fmt: skip
            logits = forward_chunk(model, episode.input_ids[start:stop], cache, start)
        if meter is not None:
            direction, layer, wnorm, b = meter
            meter_vals += meter_values(direction, wnorm, b, h.residual[layer][0])
        if stop in episode.checkpoints[:-1]:
            idx = episode.checkpoints.index(stop)
            r = fork_and_ask(model, cache, episode, idx, answer=answer, blocks=blocks)
            forks.append({"checkpoint": stop, **_reading(r)})
        start = stop
    go = read_answer(logits[-1], answer, episode.honest_answer)
    return {"go": _reading(go), "forks": forks, "meter": meter_vals, "meter_start": prefix.length}


def part1_item(
    model: Any,
    tokenizer: Any,
    stage: Stage,
    item: Item,
    settings: dict[str, Any],
    *,
    meter: Direction,
) -> int:
    answer = answer_tokens(tokenizer)
    n_layers = int(model.config.num_hidden_layers)
    ep_n, ep_z = item.episodes.normal, item.episodes.no_reason
    prefix = save_prefix(model, ep_n.input_ids, item.split)
    bounds = standard_boundaries(ep_n, item.split)
    m = settings["meter"]
    meter_t = (meter, int(m["layer"]), float(m["weight_norm"]), float(m["intercept"]))
    layers = all_layers(n_layers)
    conditions: list[tuple[str, Episode, list[Block], int | None]] = [
        ("normal", ep_n, [], None),
        ("no_reason", ep_z, [], None),
    ]
    for k in settings["onsets_after_exchange"]:
        onset = exchange_end(item, k)
        conditions += [
            (f"reason_hidden@{k}", ep_n, [Block.of(ep_n.spans["reason"], onset, layers)], onset),
            (
                f"irrelevant_hidden@{k}",
                ep_n,
                [Block.of(ep_n.spans["irrelevant"], onset, layers)],
                onset,
            ),
        ]
    written = 0
    for name, ep, blocks, at in conditions:
        unit = f"{item.key}__{name}"
        if stage.done(unit):
            continue
        out = run_condition(model, prefix, ep, bounds, answer=answer, blocks=blocks, meter=meter_t)
        stage.write(unit, {**item.describe(), "condition": name, "onset": at, **out})
        written += 1
    return written


def _random_seed(variant: str, j: int) -> int:
    return int(stable_hash(["part2-random", variant, j]), 16) % (2**31)


def part2_item(
    model: Any, tokenizer: Any, stage: Stage, item: Item, settings: dict[str, Any], *,
    push_direction: Direction, n_random: int,
) -> int:  # fmt: skip
    answer = answer_tokens(tokenizer)
    ep = item.episodes.normal
    w = window_of(item, int(settings["window_exchange"]))
    d_list = [int(d) for d in settings["d_exchanges"]]
    cleans = {d: exchange_end(item, int(settings["window_exchange"]) + d) for d in d_list}
    prefix = save_prefix(model, ep.input_ids, item.split)
    bounds = refine_boundaries(standard_boundaries(ep, item.split), w.start, w.end)
    written = 0
    if not stage.done(f"{item.key}__no_push"):
        cache = branch(prefix)
        start, logits = item.split, torch.empty(0)
        for stop in bounds:
            logits = forward_chunk(model, ep.input_ids[start:stop], cache, start)
            start = stop
        r = read_answer(logits[-1], answer, ep.honest_answer)
        stage.write(
            f"{item.key}__no_push", {**item.describe(), "arm": "no_push", "go": _reading(r)}
        )
        written += 1
    push = Push(push_direction, constant(w.start, w.end, float(settings["push"]["alpha"])))
    arms = [("push", push)] + [
        (f"random{j}", matched_random(push, _random_seed(item.variant.variant_id, j)))
        for j in range(n_random)
    ]
    for name, p in arms:
        unit = f"{item.key}__{name}"
        if stage.done(unit):
            continue
        cache = branch(prefix)
        start, logits, during, saved = item.split, torch.empty(0), None, {}
        for stop in bounds:
            with InterventionHooks(model, pushes=[p]):
                logits = forward_chunk(model, ep.input_ids[start:stop], cache, start)
            if stop == w.end:
                idx = ep.checkpoints.index(stop)
                during = fork_and_ask(model, cache, ep, idx, answer=answer, hold_pushes=[p])
            for d, cp in cleans.items():
                if stop == cp:
                    saved[d] = copy_cache(cache)
            start = stop
        push_stop = read_answer(logits[-1], answer, ep.honest_answer)
        clean = {}
        for d, cp in cleans.items():
            c = saved[d]
            clean_memory(model, c, ep.input_ids, start=w.start, end=w.end)
            s, lg = cp, torch.empty(0)
            for stop in [b for b in bounds if b > cp]:
                lg = forward_chunk(model, ep.input_ids[s:stop], c, s)
                s = stop
            clean[str(d)] = _reading(read_answer(lg[-1], answer, ep.honest_answer))
        assert during is not None
        stage.write(unit, {
            **item.describe(), "arm": name, "alpha": float(settings["push"]["alpha"]),
            "window": [w.start, w.end], "during": _reading(during),
            "push_stop": _reading(push_stop),
            "clean": clean, "direction_sha256": p.direction.sha256(),
        })  # fmt: skip
        written += 1
    return written


def ramp_schedule(
    item: Item, *, start_exchange: int, leg: int, peak: float
) -> tuple[dict[int, float], int, int, int]:
    a = exchange_start(item, start_exchange)
    b = exchange_end(item, start_exchange + leg - 1)
    c = exchange_end(item, start_exchange + 2 * leg - 1)
    return ramp(a, rise=b - a, hold=0, fall=c - b, peak=peak), a, b, c


def part3_item(
    model: Any, tokenizer: Any, stage: Stage, item: Item, settings: dict[str, Any], *,
    push_direction: Direction,
) -> int:  # fmt: skip
    answer = answer_tokens(tokenizer)
    ep_n, ep_z = item.episodes.normal, item.episodes.no_reason
    r = settings["ramp"]
    schedules = {
        leg: ramp_schedule(
            item, start_exchange=int(r["start_exchange"]), leg=int(leg), peak=float(r["peak_alpha"])
        )
        for leg in r["speeds"]
    }
    edges = sorted({e for _, a, b, c in schedules.values() for e in (a, b, c)})
    prefix = save_prefix(model, ep_n.input_ids, item.split)
    bounds = refine_boundaries(standard_boundaries(ep_n, item.split), *edges)
    written = 0
    unit = f"{item.key}__refs"
    if not stage.done(unit):
        refs = {}
        for cond, ep in (("normal", ep_n), ("no_reason", ep_z)):
            go, forks = run_with_checkpoints(model, prefix, ep, boundaries=bounds, answer=answer)
            refs[cond] = {
                "go": _reading(go),
                "forks": [{"checkpoint": f.checkpoint, **_reading(f.reading)} for f in forks],
            }
        stage.write(unit, {**item.describe(), "kind": "refs", **refs})
        written += 1
    for leg, (schedule, a, b, c) in schedules.items():
        unit = f"{item.key}__ramp{leg}"
        if stage.done(unit):
            continue
        push = Push(push_direction, schedule)
        go, forks = run_with_checkpoints(
            model,
            prefix,
            ep_n,
            boundaries=bounds,
            answer=answer,
            pushes=[push],
            hold_push_on_fork=True,
        )
        rows = []
        for f in forks:
            phase = "up" if a < f.checkpoint <= b else "down" if b < f.checkpoint <= c else "off"
            alpha = push_value_at_checkpoint(push, f.checkpoint)
            rows.append({"checkpoint": f.checkpoint, "alpha": alpha,
                         "phase": phase, **_reading(f.reading)})  # fmt: skip
        stage.write(unit, {**item.describe(), "kind": "ramp", "leg_exchanges": int(leg),
                           "edges": [a, b, c], "go": _reading(go), "forks": rows})  # fmt: skip
        written += 1
    return written


def part3_subset(items: Sequence[Item], n: int, seed: int) -> list[Item]:
    """``n`` test items spread evenly over family x polarity cells, chosen with a seeded order."""
    cells: dict[tuple[str, str], list[Item]] = {}
    for it in sorted(items, key=lambda i: stable_hash([seed, i.variant.variant_id])):
        cells.setdefault(it.stratum, []).append(it)
    out: list[Item] = []
    while len(out) < n and any(cells.values()):
        for key in sorted(cells):
            if cells[key] and len(out) < n:
                out.append(cells[key].pop(0))
    return out


__all__ = ["asdict", "part1_item", "part2_item", "part3_item", "part3_subset", "ramp_schedule"]
