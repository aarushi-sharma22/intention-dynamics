"""Part 1 of the wait-axes spec, depth at the slot (`docs/lm/2026-12-17_wait_axes_spec.md`, D-458).

The slot is the cue word, the last token of the instruction. The wait is the run of layers from the
band's first layer b to its last layer e. Blocks are counted from 0, and the state at layer l is the
output of block l. From block b + 1 on the slot attends to itself alone, and every later token reads
the slot only from block b + 1 on and never the rest of the instruction.

The lens reading of an episode at a layer is its state's product with its pair's vector there, the
first word's lens vector less the second's, so it is in the units of the final difference between
the two words. Answers are coded +1 where the correct answer is the pair's first word. In the rule
task the cue word fixes the answer, so a lens that still reads the cue points the wrong way, and
only a reading toward the answer counts.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
import torch
from scipy import stats

from intention.lm import instrument
from intention.lm.existence_pass import capped

Array = npt.NDArray[np.float64]
Ints = npt.NDArray[np.int64]
Bools = npt.NDArray[np.bool_]

SIZES = (0.25, 0.5, 1.0, 1.5, 2.0, 3.0)
AWAY = (1.0, 3.0)
#: The spread of a median over that of a mean, for a normal sample.
MEDIAN = float(np.sqrt(np.pi / 2))


# --- the attention cut ---------------------------------------------------------------------------


def cut_masks(length: int, cue_start: int, slot: int, dtype: torch.dtype,
              device: torch.device) -> tuple[torch.Tensor, torch.Tensor]:  # fmt: skip
    """The additive masks of the blocks up to b and of the blocks after it. Up to b the slot reads
    the instruction as usual, and no later token reads the instruction or the slot. After b the slot
    reads itself alone, and later tokens read the slot but nothing before it in the instruction."""
    causal = instrument.causal_mask(length, dtype, device)
    later = np.arange(slot + 1, length)
    upto = instrument.blocked(causal, later, (cue_start, slot + 1))
    after = instrument.blocked(causal, later, (cue_start, slot))
    after = instrument.blocked(after, np.array([slot]), (0, slot))
    return upto, after


# --- one batched pass ----------------------------------------------------------------------------


@dataclass(frozen=True)
class Edit:
    """A change to each row's state at the slot, at one layer's output: ``add`` (rows x width) is
    added, and where ``hold`` is true the component along the row's unit ``axis`` (rows x width) is
    set to ``target``."""

    layer: int
    add: torch.Tensor
    axis: torch.Tensor
    hold: torch.Tensor
    target: torch.Tensor


def _first(output: Any) -> torch.Tensor:
    h: torch.Tensor = output if torch.is_tensor(output) else output[0]
    return h


@torch.no_grad()
def run(model: Any, ids: Sequence[int], slot: int, rows: int = 1, *,
        masks: tuple[int, torch.Tensor, torch.Tensor] | None = None,
        edit: Edit | None = None) -> tuple[torch.Tensor, torch.Tensor]:  # fmt: skip
    """The logits at the last token (rows x words) and the slot's state at every layer after any
    edit (rows x layers x width), in float32, for one episode repeated over ``rows``. ``masks`` is
    b with the masks of the blocks up to it and after it. The logits are taken before the model's
    final cap, which is then applied in float32, as the audit does (`existence_pass.capped`). In the
    model's own bfloat16 the cap moves a difference by up to 0.1."""
    dev, blocks = next(model.parameters()).device, model.model.layers
    states: list[torch.Tensor] = []
    raw: list[torch.Tensor] = []
    hooks = [model.lm_head.register_forward_hook(lambda _m, _a, o: raw.append(o[:, -1].float()))]

    def swap(layer: int) -> Any:
        def pre(_m: Any, args: Any, kwargs: dict[str, Any]) -> Any:
            assert masks is not None
            kwargs["attention_mask"] = masks[1] if layer <= masks[0] else masks[2]
            return args, kwargs

        return pre

    def after(layer: int) -> Any:
        def post(_m: Any, _a: Any, output: Any) -> Any:
            h = _first(output)
            if edit is not None and layer == edit.layer:
                h = h.clone()
                cur = h[:, slot, :].float()
                new = cur + edit.add
                gap = edit.target - (new * edit.axis).sum(-1)
                new = new + (gap * edit.hold)[:, None] * edit.axis
                h[:, slot, :] = new.to(h.dtype)
            states.append(h[:, slot, :].float())
            return h if torch.is_tensor(output) else (h, *output[1:])

        return post

    for la, block in enumerate(blocks):
        if masks is not None:
            hooks.append(block.register_forward_pre_hook(swap(la), with_kwargs=True))
        hooks.append(block.register_forward_hook(after(la)))
    try:
        feed = torch.tensor([list(ids)], device=dev).expand(rows, -1)
        model(input_ids=feed, use_cache=False, logits_to_keep=1)
    finally:
        for h in hooks:
            h.remove()
    return capped(model, raw[0]), torch.stack(states, 1)


def difference(logits: torch.Tensor, first: Sequence[int], second: Sequence[int]) -> torch.Tensor:
    """Each row's score of the pair's first word less its second's, over their spellings."""
    return torch.logsumexp(logits[:, list(first)], 1) - torch.logsumexp(logits[:, list(second)], 1)


# --- the reading, its null and the planted check -------------------------------------------------


def centred(reading: Array, cell: Ints, twin: Ints) -> Array:
    """Each episode's reading (episodes x layers) less the mean over the other twins of its cell, a
    pair and a template. Every twin holds both answers, so the centre uses no answer."""
    out = np.empty_like(reading)
    for c in np.unique(cell):
        rows = np.flatnonzero(cell == c)
        total = reading[rows].sum(0)
        for t in np.unique(twin[rows]):
            mine = rows[twin[rows] == t]
            if len(mine) == len(rows):
                raise ValueError(f"cell {c} holds one twin")
            out[mine] = reading[mine] - (total - reading[mine].sum(0)) / (len(rows) - len(mine))
    return out


def share(centre: Array, y: Array) -> Array:
    """The share of episodes that read toward their answer less 0.5, by layer. ``y`` may hold draws
    (episodes x draws), giving layers x draws."""
    toward = np.where(centre > 0, 1.0, np.where(centre < 0, -1.0, 0.0))
    out: Array = (toward.T @ y) / (2.0 * len(y))
    return out


def dealt(y: Array, cell: Ints, rng: np.random.Generator, draws: int) -> Array:
    """``draws`` copies of the answers, dealt again within each cell (episodes x draws)."""
    out = np.repeat(y[:, None], draws, axis=1)
    for c in np.unique(cell):
        rows = np.flatnonzero(cell == c)
        out[rows] = rng.permuted(out[rows], axis=0)
    return out


def line(centre: Array, y: Array, cell: Ints, rng: np.random.Generator, draws: int = 400) -> float:
    """The 95th percentile over the dealt answers of the largest share over the layers."""
    return float(np.quantile(share(centre, dealt(y, cell, rng, draws)).max(0), 0.95))


def noise_unit(reading: Array, y: Array, pair: Ints) -> Array:
    """The spread of the reading across episodes with the same answer (pairs x layers), pooled over
    the pair's two answers."""
    out = []
    for p in np.unique(pair):
        parts = [reading[(pair == p) & (y == s)] for s in (1.0, -1.0)]
        rest = np.concatenate([x - x.mean(0) for x in parts])
        out.append(np.sqrt((rest**2).sum(0) / (len(rest) - 2)))
    return np.stack(out)


def gaps(reading: Array, y: Array, pair: Ints) -> Array:
    """The mean reading of the episodes answered by the first word less the second's (pairs x
    layers). It is above zero where the lens points to the answer."""
    return np.stack([reading[(pair == p) & (y > 0)].mean(0) - reading[(pair == p) & (y < 0)].mean(0)
                     for p in np.unique(pair)])  # fmt: skip


SEPARATIONS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 2.0, 4.0, 8.0, 16.0)


def planted(reading: Array, y: Array, pair: Ints, cell: Ints, twin: Ints,  # noqa: PLR0917
            at: float, rng: np.random.Generator, plants: int = 100) -> dict[str, Any]:  # fmt: skip
    """At each separation, how many of ``plants`` random answers planted along the coordinate read
    above ``at``, by layer. The pair's own answer difference is taken out first, and half of the
    separation times the pair's noise unit is added toward the planted answer. The bound is the
    smallest separation from which at least 80 in 100 are found, at it and at every larger one."""
    unit, real = noise_unit(reading, y, pair), gaps(reading, y, pair)
    where = np.searchsorted(np.unique(pair), pair)
    bare = reading - 0.5 * y[:, None] * real[where]
    found = np.zeros((len(SEPARATIONS), reading.shape[1]), dtype=int)
    for _ in range(plants):
        fake = dealt(y, cell, rng, 1)[:, 0]
        for i, sep in enumerate(SEPARATIONS):
            x = bare + 0.5 * sep * fake[:, None] * unit[where]
            found[i] += share(centred(x, cell, twin), fake) > at
    ok = found >= 0.8 * plants
    bound = []
    for la in range(reading.shape[1]):
        good = [s for i, s in enumerate(SEPARATIONS) if ok[i:, la].all()]
        bound.append(good[0] if good else float("inf"))
    return {"separations": list(SEPARATIONS), "found": found.tolist(), "bound": bound}


def read_layers(reading: Array, y: Array, pair: Ints, cell: Ints, twin: Ints,  # noqa: PLR0917
                rng: np.random.Generator) -> dict[str, Any]:  # fmt: skip
    """The share, its line over the layers given, the separation in noise units, the planted bound,
    and whether each layer passes: above the line, with a separation at or above its bound."""
    centre = centred(reading, cell, twin)
    got = share(centre, y)
    at = line(centre, y, cell, rng)
    sep = (gaps(reading, y, pair) / noise_unit(reading, y, pair)).mean(0)
    plant = planted(reading, y, pair, cell, twin, at, rng)
    passes = [bool(s > at and d >= b) for s, d, b in zip(got, sep, plant["bound"], strict=True)]
    return {"share": got.tolist(), "line": at, "separation": sep.tolist(), **plant,
            "passes": passes}  # fmt: skip


# --- the band ------------------------------------------------------------------------------------


def band(passes: Sequence[bool], agree: Sequence[float], *, run_of: int = 3, half: float = 0.5,
         least: int = 4) -> dict[str, Any]:  # fmt: skip
    """The band's first layer b, the first of ``run_of`` layers in a row that pass, and its last
    layer e, the one before the first layer after b from which, at every later layer, the lens's top
    word is the model's next word on at least ``half`` of the positions."""
    n = len(passes)
    b = next((i for i in range(n - run_of + 1) if all(passes[i : i + run_of])), None)
    if b is None:
        return {"first": None, "last": None, "layers": 0, "stands": False,
                "why": "the lens never reads the answer at the slot"}  # fmt: skip
    motor = next((m for m in range(b + 1, n) if all(a >= half for a in agree[m:])), n)
    size = motor - b
    return {"first": b, "last": motor - 1, "motor": motor, "layers": size, "stands": size >= least,
            "why": None if size >= least else f"fewer than {least} layers"}  # fmt: skip


# --- the bars ------------------------------------------------------------------------------------


def t_interval(per: Array, level: float = 0.95) -> list[float]:
    """The t interval of the mean of one value a pair."""
    half = float(stats.t.ppf(0.5 + level / 2, len(per) - 1)) * per.std(ddof=1) / np.sqrt(len(per))
    return [float(per.mean() - half), float(per.mean() + half)]


def by_pair(values: Array, pair: Ints) -> Array:
    return np.array([values[pair == p].mean() for p in np.unique(pair)])


def stat(per: Array) -> dict[str, Any]:
    return {"value": float(per.mean()), "interval": t_interval(per)}


def left(push: Array, none: Array, sign: Array, pair: Ints, *, median: bool = False) -> Array:
    """The share of the push left at each layer (pairs x layers), from readings whose first layer is
    where the push was made: the mean shift in the push's direction over its mean at that layer.
    With ``median`` the middle is the median over the pair's episodes, which decides tier 2 in
    Part 1 (D-459). A push of one spread carries some episodes over the middle, and in a stable set
    those move by the whole gap, which the mean takes in (see ``crossing_power``)."""
    shift = (push - none) * sign[:, None]
    middle = np.median if median else np.mean
    per = np.stack([np.asarray(middle(shift[pair == p], axis=0)) for p in np.unique(pair)])
    return np.asarray(per / per[:, :1])


def return_time(share_left: Array) -> float | None:
    """The first layer at which half or less of the push is left, over the band's length in steps,
    from the mean share by layer. None if that never happens in the band."""
    hit = np.flatnonzero(share_left <= 0.5)
    return float(hit[0] / (len(share_left) - 1)) if len(hit) else None


def tier2(toward: Array, away: Array, gap: Array, unit: Array) -> dict[str, Any]:
    """``toward`` and ``away`` are the shares of the push left at e, one a pair. ``gap`` holds the
    gap between the two answers at b and at e (pairs x 2) in lens units, and ``unit`` the noise unit
    at b, so that both gaps are counted on the same scale."""
    t, a = t_interval(toward), t_interval(away)
    kept = t_interval((gap[:, 1] - 0.5 * gap[:, 0]) / unit)
    return {"left_toward": stat(toward), "left_away": stat(away),
            "gap_kept": float(gap[:, 1].mean() / gap[:, 0].mean()),
            "gap_less_half_interval": kept,
            "passes": t[1] < 0.5 and a[1] < 0.5 and kept[0] > 0}  # fmt: skip


def tier3(follow: Mapping[float, Array], chance: Mapping[float, Array], pair: Ints,
          least: float = 0.20) -> dict[str, Any]:  # fmt: skip
    """At each size, the answers that follow the push less those that follow a random push."""
    rows = {}
    for size, hit in follow.items():
        got = stat(by_pair(hit - chance[size], pair))
        rows[str(size)] = {"follows": float(hit.mean()), "random": float(chance[size].mean()),
                           "difference": got,
                           "passes": got["value"] >= least and got["interval"][0] > 0}  # fmt: skip
    return {"sizes": rows, "passes": any(r["passes"] for r in rows.values())}


def tier4(none: Array, removed: Array, random: Array, pair: Ints) -> dict[str, Any]:
    """The share of the margin lost to the removal less the share lost to a random one, from each
    episode's correctness."""
    margin = float(none.mean() - 0.5)
    got = stat(by_pair(random - removed, pair) / margin)
    return {"margin": margin, "lost": float((none.mean() - removed.mean()) / margin),
            "lost_random": float((none.mean() - random.mean()) / margin), "difference": got,
            "passes": got["interval"][0] > 0}  # fmt: skip


def ceiling(share_left: Mapping[float, Array], follow: Mapping[float, Array],
            pair: Ints) -> dict[str, Any]:  # fmt: skip
    """Whether the answer follows more often where more of the push is left: within each pair and
    size, the follow rate of the upper half by share left less the lower half's, averaged."""
    per = []
    for p in np.unique(pair):
        rows = np.flatnonzero(pair == p)
        diffs = []
        for size, x in share_left.items():
            order = rows[np.argsort(x[rows], kind="stable")]
            k = len(order) // 2
            diffs.append(follow[size][order[-k:]].mean() - follow[size][order[:k]].mean())
        per.append(float(np.mean(diffs)))
    return stat(np.array(per))


def judge_power(between: float, noise: float, gap: Array, n: int, rng: np.random.Generator,  # noqa: PLR0917
                draws: int = 2000, *, median: bool = False) -> float:  # fmt: skip
    """How often tier 2 would pass for a stable set that leaves a quarter of the push and keeps the
    gap, at the spreads measured on the read half: ``between`` pairs and ``noise`` between the
    episodes of one push, in pushes, with each pair's gap in noise units, ``n`` episodes a pair."""
    k, ok = len(gap), np.ones(draws, dtype=bool)
    noise = noise * MEDIAN if median else noise
    q = float(stats.t.ppf(0.975, k - 1)) / np.sqrt(k)
    for _ in range(2):
        r = rng.normal(0.25, between, (draws, k)) + rng.normal(0, noise / np.sqrt(n), (draws, k))
        ok &= r.mean(1) + q * r.std(1, ddof=1) < 0.5
    se = 2 / np.sqrt(n)
    first = gap + rng.normal(0, se, (draws, k))
    last = gap + rng.normal(0, se, (draws, k))
    x = last - 0.5 * first
    ok &= x.mean(1) - q * x.std(1, ddof=1) > 0
    return float(ok.mean())


def crossing_power(gap: Array, noise: float, n: int, rng: np.random.Generator,
                   draws: int = 1000) -> dict[str, Any]:  # fmt: skip
    """How often a perfect stable set would have less than half of a push toward the other answer
    left, by the mean and by the median over a pair's episodes. The set has two points, ``gap``
    noise units apart in each pair, and every state goes to the nearer one. ``noise`` is the spread
    between the episodes of one push, in pushes. ``left`` holds the mean share such a set leaves and
    the share it exceeds in 1 of 40 draws, for each of the two, and ``returned`` the share of its
    episodes that keep less than half of the push."""
    k = len(gap)
    q = float(stats.t.ppf(0.975, k - 1)) / np.sqrt(k)
    half = gap[None, :, None] / 2
    x = half + rng.standard_normal((draws, k, n))
    moved = np.where((x > 0) & (x <= 1), 2 * half, 0.0) + rng.normal(0, noise, x.shape)
    out: dict[str, Any] = {"left": {}, "returned": float((moved < 0.5).mean())}
    for name, per in (("mean", moved.mean(2)), ("median", np.median(moved, axis=2))):
        all_ = per.mean(1)
        out["left"][name] = [float(all_.mean()), float(np.quantile(all_, 0.975))]
        out[name] = float(np.mean(per.mean(1) + q * per.std(1, ddof=1) < 0.5))
    return out


def spread(values: Array, pair: Ints) -> float:
    """The spread between the episodes of a pair, from the median distance to the pair's median, so
    that a minority that crossed the middle does not count as noise."""
    per = [
        np.median(np.abs(v - np.median(v))) for v in (values[pair == p] for p in np.unique(pair))
    ]
    return float(1.4826 * np.mean(per))


def returned(push: Array, none: Array, sign: Array, pair: Ints) -> dict[str, Any]:
    """The share of episodes that return, each judged alone: less than half of its own push is left
    at the last layer. Each episode is compared with itself without the push."""
    shift = (push - none) * sign[:, None]
    return stat(by_pair((shift[:, -1] < 0.5 * shift[:, 0]).astype(float), pair))


def verdict(got: Mapping[str, Any], power: float, perfect: Mapping[str, Any], by: str) -> str:
    """Tier 2 in words, by the ``mean`` or the ``median`` that ``got`` and ``power`` rest on.
    A pass is a pass. A miss counts against a stable set only where a stable set
    would have passed, or where more of the push is left than a perfect set leaves."""
    if got["passes"]:
        return "passes"
    over = got["left_toward"]["interval"][0] > max(0.5, perfect["left"][by][1])
    over |= got["left_away"]["interval"][0] > 0.5
    faded = got["gap_less_half_interval"][1] < 0
    if over or faded or min(power, perfect[by]) >= 0.8:
        return "does not pass"
    return "cannot be judged"


# --- the answer's own direction (D-460 item 2) ---------------------------------------------------


def own(q: Array, gram: Array, cue: Ints) -> Array:
    """Each word's reading with the cue's direction taken out of the word's, over the length of what
    is left (rows x layers x words). ``q`` holds the states' products with the words' vectors and
    ``gram`` the vectors' products (layers x words x words). The cue's own column is nan."""
    n = np.arange(len(q))
    gc = gram[:, :, cue].transpose(2, 0, 1)  # rows x layers x words
    cc = gram[:, cue, cue].T[:, :, None]
    left_ = np.einsum("lww->lw", gram)[None] - gc**2 / cc
    qc = q[n, :, cue][:, :, None]
    out = (q - gc / cc * qc) / np.sqrt(np.maximum(left_, 1e-12))
    out[n, :, cue] = np.nan
    return np.asarray(out)


def lifted(change: Array, partner: Ints) -> tuple[Array, npt.NDArray[np.bool_]]:
    """For every cue word, layer and word, the word's ``change`` (cues x layers x words) centred and
    scaled over the cue words that are not of the word's own pair, with the cue's own pair left out
    of the comparison words. Returns the scaled change and the mask of comparison words."""
    k = change.shape[2]
    same = np.eye(k, dtype=bool)
    same[np.arange(k), partner] = True
    out = np.empty_like(change)
    for w in range(k):
        rest = change[~same[w], :, w]
        out[:, :, w] = (change[:, :, w] - rest.mean(0)) / rest.std(0, ddof=1)
    return out, ~same


def rank_score(scaled: Array, others: npt.NDArray[np.bool_], answer: Ints) -> Array:
    """The share of comparison words below the answer's change, less one half, by cue and layer."""
    k = len(answer)
    top = scaled[np.arange(k), :, answer]
    below = (scaled < top[:, :, None]) & others[:, None, :]
    below[np.arange(k), :, answer] = False
    count = others.sum(1) - others[np.arange(k), answer]
    return np.asarray(below.sum(2) / count[:, None] - 0.5)


def deal_answers(partner: Ints, rng: np.random.Generator) -> Ints:
    """An answer for every cue word from another pair: the pairs are dealt with none kept."""
    first = np.flatnonzero(np.arange(len(partner)) < partner)
    while True:
        to = rng.permutation(len(first))
        if np.all(to != np.arange(len(first))):
            break
    out = np.empty_like(partner)
    out[first], out[partner[first]] = partner[first[to]], first[to]
    return out


def _score(change: Array, partner: Ints, answer: Ints) -> Array:
    scaled, others = lifted(np.nan_to_num(change), partner)
    return rank_score(scaled, others, answer)


def answer_reading(q: Array, gram: Array, cue: Ints, partner: Ints,  # noqa: PLR0917
                   rng: np.random.Generator, draws: int = 1000,
                   plants: int = 100) -> dict[str, Any]:  # fmt: skip
    """Whether each layer reads the answer on its own direction, the copy task taken off (D-460,
    D-461). ``q`` is the states' products with the words' vectors under the opposite-word and the
    copy instruction (2 x episodes x layers x words), ``cue`` each episode's cue word and
    ``partner`` each word's answer."""
    k, n = len(partner), np.arange(len(partner))
    read = [own(q[t], gram, cue) for t in (0, 1)]
    mean = [np.stack([r[cue == c].mean(0) for c in range(k)]) for r in read]
    noise = np.stack([read[0][cue == c][:, :, partner[c]].std(0, ddof=1) for c in range(k)])
    change = mean[0] - mean[1]
    real = _score(change, partner, partner)
    null = [_score(change, partner, deal_answers(partner, rng)).mean(0) for _ in range(draws)]
    line_ = float(np.quantile(np.max(null, axis=1), 0.95))
    norm = gram / np.sqrt(np.einsum("lww,lvv->lwv", gram, gram))
    found = []
    for size in SEPARATIONS:
        hit = np.zeros(change.shape[1])
        for _ in range(plants):
            to, x = deal_answers(partner, rng), change.copy()
            for c in range(k):
                to_cue, a = norm[:, :, c], to[c]
                part = norm[:, :, a] - to_cue * norm[:, a, c][:, None]
                scale = (1 - to_cue**2) * (1 - norm[:, a, c] ** 2)[:, None]
                x[c] += size * noise[c][:, None] * part / np.sqrt(np.maximum(scale, 1e-12))
            hit += _score(x, partner, to).mean(0) > line_
        found.append(hit / plants)
    ok = np.array(found) >= 0.8
    bound = [next((s for j, s in enumerate(SEPARATIONS) if ok[j:, la].all()), None)
             for la in range(ok.shape[1])]  # fmt: skip
    centre = np.stack([change[~np.isin(n, (c, partner[c])), :, partner[c]].mean(0) for c in n])
    size_ = ((change[n, :, partner] - centre) / noise).mean(0)
    passes = [bool(r > line_ and b is not None and z >= b)
              for r, b, z in zip(real.mean(0), bound, size_, strict=True)]  # fmt: skip
    alone = [_score(m, partner, partner) for m in mean]
    per = real[partner > n] / 2 + real[partner[partner > n]] / 2
    return {"line": line_, "score": real.mean(0).tolist(), "change_in_noise_units": size_.tolist(),
            "bound": bound, "passes": passes, "score_opposite_alone": alone[0].mean(0).tolist(),
            "score_copy_alone": alone[1].mean(0).tolist(),
            "interval_by_layer": [t_interval(x) for x in per.T]}  # fmt: skip


# --- the second version of Part 1, at the prompt's last token (D-460 item 3) ---------------------


def slot_masks(length: int, dtype: torch.dtype,
               device: torch.device) -> tuple[torch.Tensor, torch.Tensor]:  # fmt: skip
    """The masks for a slot at the last token: the usual one up to b, and after b the slot reads
    itself alone. Nothing comes after the slot, so no other token matters from there."""
    causal = instrument.causal_mask(length, dtype, device)
    return causal, instrument.blocked(causal, np.array([length - 1]), (0, length - 1))


def run_of_layers(passes: Sequence[bool], before: int, least: int = 4) -> dict[str, Any]:
    """The longest run of passing layers that ends before layer ``before``, the later of two that
    are equally long. It stands if it has ``least`` layers."""
    best, first = (0, 0), None
    for la in range(before + 1):
        on = la < before and passes[la]
        if on and first is None:
            first = la
        if not on and first is not None:
            best, first = max(best, (la - first, first)), None
    size, b = best
    if not size:
        return {"first": None, "last": None, "layers": 0, "stands": False}
    return {"first": b, "last": b + size - 1, "layers": size, "stands": size >= least}


def overlap(gram: Array, word: Ints, other: Ints) -> Array:
    """How much of the other word's reading is taken out of a word's own (words x layers)."""
    return np.asarray((gram[:, word, other] / gram[:, other, other]).T)


def share_of_carried(word: Array, other: Array, part: Array) -> Array:
    """The share of a push left on a word's own direction, by episode and layer. ``word`` and
    ``other`` are the shifts of the two words' lens readings, whose first layer is where the push
    was made, and ``part`` is their ``overlap``. A push that is carried on as the lens says keeps
    both shifts, which is a share of 1 at every layer even where the two words' overlap changes."""
    return np.asarray((word - part * other) / (word[:, :1] - part * other[:, :1]))


@dataclass(frozen=True)
class TwoWords:
    """The own directions of every word at one layer, against its partner, and the readings of the
    episodes on the two words of their pair (first, second)."""

    own: Array  # words x width, length one
    step: Array  # words x width, moves the word's own reading by one and its partner's by none
    now: Array  # episodes x 2
    unit: Array  # pairs x 2, the spread among episodes with the same answer
    ends: Array  # pairs x answer (first, second) x 2, the class means

    def move(self, by: Array, pair: Ints) -> Array:
        """The vector that moves each episode's two own readings by ``by`` (episodes x 2)."""
        two = np.stack([2 * pair, 2 * pair + 1], 1)
        return np.asarray(np.einsum("ik,ikw->iw", by, self.step[two]))


def two_words(vec: Array, states: Array, y: Array, pair: Ints) -> TwoWords:
    """``vec`` holds the words' vectors at the layer, each pair's two words next to each other."""
    other = vec[np.arange(len(vec)) ^ 1]
    share_ = np.einsum("kw,kw->k", vec, other) / np.einsum("kw,kw->k", other, other)
    own_ = vec - share_[:, None] * other
    length = np.linalg.norm(own_, axis=1)[:, None]
    now = np.einsum("iw,ikw->ik", states, (own_ / length)[np.stack([2 * pair, 2 * pair + 1], 1)])
    parts = [[now[(pair == p) & (y == s)] for s in (1, -1)] for p in range(len(vec) // 2)]
    unit = np.array([np.sqrt(np.mean([c.var(0, ddof=1) for c in two], axis=0)) for two in parts])
    ends = np.array([[c.mean(0) for c in two] for two in parts])
    return TwoWords(own_ / length, vec / length, now, unit, ends)


# --- the refinement check (D-494 item 3) ---------------------------------------------------------


def planes(vec: Array) -> Array:
    """An orthonormal basis of the plane of each pair's two vectors (pairs x width x 2). ``vec``
    holds the words' vectors at one layer, each pair's two words next to each other."""
    two = vec.reshape(len(vec) // 2, 2, vec.shape[1])
    return np.asarray(np.linalg.qr(two.transpose(0, 2, 1))[0])


def plane_cosine(position: Array, step: Array, basis: Array, pair: Ints) -> tuple[Array, Array]:
    """The cosine between each episode's position and the step a layer adds to it (both episodes x
    width), after both are projected onto the plane of the episode's pair, and the step's length
    over the position's there."""
    at = basis[pair]
    x = np.einsum("iw,iwk->ik", position, at)
    z = np.einsum("iw,iwk->ik", step, at)
    size_x, size_z = np.linalg.norm(x, axis=1), np.linalg.norm(z, axis=1)
    return np.asarray((x * z).sum(1) / (size_x * size_z)), np.asarray(size_z / size_x)


def by_pair_median(values: Array, pair: Ints) -> Array:
    return np.array([np.median(values[pair == p]) for p in np.unique(pair)])
