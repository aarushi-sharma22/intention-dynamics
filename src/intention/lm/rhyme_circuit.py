"""The rhyme smoke test's step 7: removals, when the cue is read, and activation patching
(`docs/lm/2026-12-17_rhyme_step7_spec.md`, D-444 items 6, 9 and 10, D-446).

Places of the prompt are counted from its end: the newline is -1, the cue -2 and the control -3.
Token k is the kth token of line 2. A query is the token that reads, and the last token of the
prompt, the newline, is query 0.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
import torch

from intention.lm import rhyme

Array = npt.NDArray[np.float64]
NEWLINE, CUE, CONTROL = -1, -2, -3


@dataclass(frozen=True)
class Block:
    """``places`` that the queries from ``first`` to ``last`` cannot attend to. Query 0 is the
    newline and query k is token k of line 2."""

    places: tuple[int, ...]
    first: int = 1
    last: int = 10_000

    def at(self, query: int) -> tuple[int, ...]:
        return self.places if self.first <= query <= self.last else ()


#: The spec's section 1, then section 2.
REMOVALS: dict[str, Block | None] = {
    "none": None,
    "newline": Block((NEWLINE,)),
    "cue": Block((CUE,)),
    "both": Block((NEWLINE, CUE)),
    "never read": Block((CUE,), first=0),
    "control": Block((CONTROL,)),
}
TIMES: dict[str, Block | None] = {
    **{f"blocked from token {k} on": Block((CUE,), first=k) for k in (2, 3, 4, 5, 7)},
    **{f"blocked until token {k}": Block((CUE,), last=k - 1) for k in (3, 5, 7)},
}


def positions(mask: torch.Tensor) -> torch.Tensor:
    """Each token's position, from the padding alone, so a block moves nothing."""
    return (mask.cumsum(1) - 1).clamp(min=0)


def seen(mask: torch.Tensor, prompt: int, block: Block | None, query: int) -> torch.Tensor:
    """The attention mask of one query: the padding mask with the block's places out. ``prompt``
    is the padded prompt's length."""
    out = mask.clone()
    for place in block.at(query) if block is not None else ():
        out[:, prompt + place] = 0
    return out


@torch.no_grad()
def write(model: Any, cache: Any, ids: torch.Tensor, mask: torch.Tensor, *, block: Block | None,
          more: Callable[[torch.Tensor], bool], limit: int) -> list[torch.Tensor]:  # fmt: skip
    """Greedy tokens, one tensor a step, for left-padded prompts under a block. ``more`` takes a
    step's tokens and says whether to go on. The newline runs by itself only where it is blocked,
    since every other condition leaves the prompt's own pass as it is."""
    dev, n = next(model.parameters()).device, ids.shape[1]

    def step(feed: torch.Tensor, see: torch.Tensor, pos: torch.Tensor) -> torch.Tensor:
        out = model(input_ids=feed.to(dev), attention_mask=see.to(dev), position_ids=pos.to(dev),
                    past_key_values=cache, use_cache=True, logits_to_keep=1)  # fmt: skip
        top: torch.Tensor = out.logits[:, -1].argmax(-1).cpu()
        return top

    pos = positions(mask)
    if block is not None and block.at(0):
        step(ids[:, :-1], mask[:, :-1], pos[:, :-1])
        new = step(ids[:, -1:], seen(mask, n, block, 0), pos[:, -1:])
    else:
        new = step(ids, mask, pos)
    out = [new]
    for query in range(1, limit):
        if not more(new):
            break
        mask = torch.cat([mask, torch.ones(len(ids), 1, dtype=mask.dtype)], 1)
        new = step(new[:, None], seen(mask, n, block, query), positions(mask)[:, -1:])
        out.append(new)
    else:
        more(new)
    return out


# --- activation patching -------------------------------------------------------------------------


def _first(output: Any) -> torch.Tensor:
    h: torch.Tensor = output if torch.is_tensor(output) else output[0]
    return h


def _same(output: Any, h: torch.Tensor) -> Any:
    return h if torch.is_tensor(output) else (h, *output[1:])


@dataclass(frozen=True)
class Push:
    """A vector for each row, added to one layer's output at one token a row."""

    layer: int
    column: torch.Tensor
    vectors: torch.Tensor


@torch.no_grad()
def run(model: Any, ids: torch.Tensor, mask: torch.Tensor, push: Push | None = None, *,
        patch: tuple[int, torch.Tensor, torch.Tensor] | None = None,
        keep: bool = False) -> dict[str, Any]:  # fmt: skip
    """One pass without a cache: the final state at the last token, and with ``keep`` every
    layer's output and every layer's head outputs at the last token. ``patch`` is a layer, the
    tokens to change (rows x tokens) and the states to put there (rows x tokens x width)."""
    dev, blocks = next(model.parameters()).device, model.model.layers
    states: list[torch.Tensor] = []
    heads: list[torch.Tensor] = []
    hooks = []
    if push is not None:
        rows = torch.arange(len(ids), device=dev)

        def add(_m: Any, _a: Any, output: Any) -> Any:
            h = _first(output).clone()
            h[rows, push.column.to(dev)] += push.vectors.to(h)
            return _same(output, h)

        hooks.append(blocks[push.layer].register_forward_hook(add))
    if patch is not None:
        layer, where, put = patch

        def swap(_m: Any, _a: Any, output: Any) -> Any:
            h = _first(output)
            return _same(output, torch.where(where.to(dev)[..., None], put.to(h), h))

        hooks.append(blocks[layer].register_forward_hook(swap))
    if keep:
        for b in blocks:
            hooks.append(b.register_forward_hook(lambda _m, _a, o: states.append(_first(o))))
            hooks.append(b.self_attn.o_proj.register_forward_pre_hook(
                lambda _m, a: heads.append(a[0][:, -1].clone())))  # fmt: skip
    try:
        out = model.model(input_ids=ids.to(dev), attention_mask=mask.to(dev),
                          position_ids=positions(mask).to(dev), use_cache=False)  # fmt: skip
    finally:
        for h in hooks:
            h.remove()
    return {"last": out.last_hidden_state[:, -1], "states": states, "heads": heads}


@torch.no_grad()
def last_token(model: Any, cache: Any, ids: torch.Tensor, mask: torch.Tensor,
               heads: dict[int, tuple[Sequence[int], torch.Tensor]] | None = None, *,
               weights: bool = False) -> dict[str, Any]:  # fmt: skip
    """The last token's pass on a cache that holds the tokens before it, which is cut back after.
    ``heads`` gives, by layer, the heads to change and every head's output to take them from (rows
    x width). With ``weights``, every layer's attention from this token (rows x heads x tokens)."""
    dev, n = next(model.parameters()).device, ids.shape[1]
    hooks = []
    for layer, (which, put) in (heads or {}).items():
        attn = model.model.layers[layer].self_attn
        size = attn.head_dim

        def swap(_m: Any, a: Any, which: Sequence[int] = which, put: torch.Tensor = put,
                 size: int = size) -> Any:  # fmt: skip
            z = a[0].clone()
            for h in which:
                z[:, -1, h * size : (h + 1) * size] = put[:, h * size : (h + 1) * size].to(z)
            return (z, *a[1:])

        hooks.append(attn.o_proj.register_forward_pre_hook(swap))
    try:
        out = model.model(input_ids=ids[:, -1:].to(dev), attention_mask=mask.to(dev),
                          position_ids=positions(mask)[:, -1:].to(dev), past_key_values=cache,
                          use_cache=True, output_attentions=weights)  # fmt: skip
    finally:
        for h in hooks:
            h.remove()
        cache.crop(n - 1)
    got = [a[:, :, -1].float().cpu() for a in out.attentions] if weights else None
    return {"last": out.last_hidden_state[:, -1], "weights": got}


def _capped(model: Any, x: torch.Tensor) -> torch.Tensor:
    cap = getattr(model.config, "final_logit_softcapping", None)
    return x if cap is None else torch.tanh(x / cap) * cap


@torch.no_grad()
def choice(model: Any, last: torch.Tensor, part: int = 32_768) -> torch.Tensor:
    """The first choice from a final state, at full precision and in parts of the vocabulary."""
    w, h = model.lm_head.weight, last.float()
    best = torch.full((len(h),), -torch.inf, device=h.device)
    out = torch.zeros(len(h), dtype=torch.long, device=h.device)
    for a in range(0, len(w), part):
        top, at = (h @ w[a : a + part].float().T).max(-1)
        out = torch.where(top > best, at + a, out)
        best = torch.maximum(top, best)
    return out


@torch.no_grad()
def margin(model: Any, last: torch.Tensor, a: torch.Tensor, b: torch.Tensor) -> Array:
    """The logit of each row's word ``a`` less that of its ``b``, at full precision."""
    w, h = model.lm_head.weight, last.float()
    x, y = (_capped(model, (h * w[i.to(h.device)].float()).sum(-1)) for i in (a, b))
    out: Array = (x - y).cpu().numpy().astype(np.float64)
    return out


# --- rates and shares ----------------------------------------------------------------------------


def weights_of_words(word: npt.NDArray[np.int64], family: npt.NDArray[np.int64],
                     draws: int, rng: np.random.Generator) -> Array:  # fmt: skip
    """How often each row counts in each draw, the cue words being drawn with replacement within
    their families (draws x rows). ``word`` and ``family`` index each row."""
    words, at = np.unique(word, return_inverse=True)
    fam = np.array([family[word == w][0] for w in words])
    out = np.zeros((draws, len(words)))
    for f in np.unique(fam):
        mine = np.flatnonzero(fam == f)
        pick = mine[rng.integers(len(mine), size=(draws, len(mine)))]
        for j in range(pick.shape[1]):
            np.add.at(out, (np.arange(draws), pick[:, j]), 1.0)
    return out[:, at]


def _middle(x: Array) -> list[float]:
    lo, hi = np.percentile(x, [2.5, 97.5])
    return [float(lo), float(hi)]


def rates(hit: dict[str, Array], w: Array) -> dict[str, dict[str, Any]]:
    """Each condition's rate and interval."""
    return {k: {"rate": float(v.mean()), "interval": _middle(w @ v / w.sum(1))}
            for k, v in hit.items()}  # fmt: skip


def shares(hit: dict[str, Array], w: Array, least: float = 0.2,
           near_one: float = 0.8) -> dict[str, Any]:  # fmt: skip
    """The outside share and the newline's share, each over none less both, read only where that
    gap is at least ``least`` and its interval excludes zero."""
    drawn = {k: w @ v / w.sum(1) for k, v in hit.items()}
    point = {k: float(v.mean()) for k, v in hit.items()}
    gap, gaps = point["none"] - point["both"], drawn["none"] - drawn["both"]
    ci = _middle(gaps)
    out: dict[str, Any] = {"gap": gap, "gap_interval": ci, "read": gap >= least and ci[0] > 0}
    if not out["read"]:
        return out
    for name, kept in (("outside", "newline"), ("newline", "cue")):
        out[name] = {"share": (point[kept] - point["both"]) / gap,
                     "interval": _middle((drawn[kept] - drawn["both"]) / gaps)}  # fmt: skip
    out["outside_near_one"] = out["outside"]["interval"][0] > near_one
    return out


def chance(made: Sequence[Sequence[str]], family: Sequence[str]) -> float:
    """The rate when the lines' families are dealt again: every second line against every line's
    family."""
    count = {f: sum(f in m for m in made) / len(made) for f in rhyme.NAMES}
    return float(np.mean([count[f] for f in family]))


def recovered(plain: Array, pushed: Array, patched: Array, w: Array) -> dict[str, Any]:
    """The mean change under a patch over the mean change under the push, and its interval."""
    num, den = patched - plain, pushed - plain
    return {"share": float(num.mean() / den.mean()), "interval": _middle((w @ num) / (w @ den))}


def joint(order: Sequence[tuple[int, int]], k: int) -> dict[int, list[int]]:
    """The first ``k`` (layer, head) pairs of a ranking, by layer."""
    out: dict[int, list[int]] = {}
    for layer, head in order[:k]:
        out.setdefault(layer, []).append(head)
    return out


def random_heads(like: dict[int, list[int]], layers: int, n_heads: int,
                 rng: np.random.Generator) -> dict[int, list[int]]:  # fmt: skip
    """As many heads, none of them in ``like``, drawn from the same layers. A layer with too few
    left gives what it has, and the rest come from the other layers."""
    out: dict[int, list[int]] = {}
    for layer, used in like.items():
        free = [h for h in range(n_heads) if h not in used]
        n = min(len(used), len(free))
        out[layer] = sorted(int(h) for h in rng.permutation(free)[:n])
    short = sum(map(len, like.values())) - sum(map(len, out.values()))
    rest = [(la, h) for la in range(layers) if la not in like for h in range(n_heads)]
    for i in rng.choice(len(rest), short, replace=False) if short else []:
        out.setdefault(rest[int(i)][0], []).append(rest[int(i)][1])
    return out
