"""The Jacobian lens direction (D-416, D-417, D-418, `prereg/lm_existence.md`).

The lens (Gurnee and colleagues, 2026, arXiv 2607.15495, public code at
github.com/anthropics/jacobian-lens) reads a state ``h`` at the output of block ``l`` as
``unembed(J_l h)``. A token's vector at layer ``l`` is ``J_l^T (g * u_t)``, with ``u_t`` its row of
the output head and ``g`` the final norm's weight as the norm applies it, so the difference of two
tokens' lens logits has the sign of the state's projection on the difference of their vectors. At
the last layer ``J`` is the identity. A word's vector is the mean of its scored tokens' vectors
(D-417 item 1), and since the vector is linear in what multiplies ``J_l^T``, that is
``J_l^T (g * mean_t u_t)``.

The reading projects each episode's state on its own pair's unit direction, ``v(a)-v(b)`` with
``a`` the pair's first word, which the labels code +1. Building each layer's Gram matrices from
those projections alone (rank one) makes `intention.lm.existence`'s reading, null and centring
and scaling read the projection on this fixed line, with the centre and the signed scale taken
again on every draw and nothing else fitted.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
import numpy.typing as npt
import torch

from intention.lm import existence as ex

Array = npt.NDArray[np.float64]


def cotangents(norm_weight: Array, rows: Mapping[str, Array]) -> dict[str, Array]:
    """Each word's ``g * mean_t u_t``: ``rows`` maps a word to its scored tokens' rows of the
    output head (tokens x width), and ``norm_weight`` is the final norm's effective weight."""
    return {w: norm_weight * np.asarray(r, dtype=np.float64).mean(axis=0) for w, r in rows.items()}


def from_lens(jacobians: Mapping[int, Array], cot: Mapping[str, Array],
              n_layers: int) -> dict[str, Array]:  # fmt: skip
    """Each word's vector at every layer (layers x width) from a lens's maps, layer to
    ``J_l`` (width x width, target by source), the last layer's map the identity."""
    if any(layer not in jacobians for layer in range(n_layers - 1)):
        raise ValueError("the lens lacks a map below the last layer")
    words = list(cot)
    c = np.stack([np.asarray(cot[w], dtype=np.float64) for w in words], axis=1)  # width x words
    per = []
    for layer in range(n_layers):
        j = jacobians.get(layer) if layer < n_layers - 1 else None
        per.append(c if j is None else np.asarray(j, dtype=np.float64).T @ c)
    stacked = np.stack(per)  # layers x width x words
    return {w: stacked[:, :, i] for i, w in enumerate(words)}


def pair_directions(vectors: Mapping[str, Array], pairs: Sequence[str]) -> dict[str, Array]:
    """Each pair's unit direction at every layer (layers x width), its first word less its
    second, the pair named "first/second"."""
    out = {}
    for p in sorted(set(pairs)):
        a, b = p.split("/")
        d = vectors[a] - vectors[b]
        out[p] = d / np.linalg.norm(d, axis=1, keepdims=True).clip(1e-12)
    return out


def projections(states: npt.NDArray[np.floating], pairs: Sequence[str],
                dirs: Mapping[str, Array]) -> Array:  # fmt: skip
    """Each episode's state projected on its own pair's direction at every layer (episodes x
    layers), in float64."""
    out = np.empty((states.shape[0], states.shape[1]))
    for p in sorted(set(pairs)):
        idx = np.flatnonzero(np.asarray(pairs) == p)
        x = np.asarray(states[idx], dtype=np.float64)  # eps x layers x width
        out[idx] = np.einsum("ilw,lw->il", x, dirs[p])
    return out


def spreads(states: Array, dirs: Mapping[str, Array]) -> dict[str, Array]:
    """For each pair's direction, the standard deviation over every episode of the states'
    projection on it, by layer, ``states`` in float64 (episodes x layers x width)."""
    return {p: np.einsum("ilw,lw->il", states, d).std(axis=0) for p, d in dirs.items()}


def rank1_grams(proj: Array, fit: npt.NDArray[np.bool_]) -> list[ex.Grams]:
    """Each layer's Gram matrices of the projections alone, so the reading reads them."""
    out = []
    for layer in range(proj.shape[1]):
        f, m = proj[fit, layer], proj[~fit, layer]
        out.append(ex.Grams(np.outer(f, f), np.outer(m, f)))
    return out


def cosines(axes: Array, dirs: Mapping[str, Array]) -> dict[str, Array]:
    """Each pair's per-layer cosine between its unit lens direction and ``axes`` (layers x
    width), the rehearsal's difference-of-means direction with the first word at its positive
    end."""
    unit = axes / np.linalg.norm(axes, axis=1, keepdims=True).clip(1e-12)
    return {p: np.einsum("lw,lw->l", unit, d) for p, d in dirs.items()}


# --- the route: the vectors computed with the lens's own estimator, for the declared words only --

#: The estimator leaves out the first positions, attention sinks, and the last (the public code's
#: SKIP_FIRST_N_POSITIONS and its mask).
SKIP_FIRST = 16


def valid_positions(seq_len: int, skip_first: int = SKIP_FIRST) -> npt.NDArray[np.int64]:
    """The positions the estimator averages over and places the cotangent at."""
    if seq_len <= skip_first + 1:
        raise ValueError("the prompt is too short")
    return np.arange(skip_first, seq_len - 1, dtype=np.int64)


def route_prompt(model: Any, blocks: Sequence[Any], ids: Any, cot: Any,
                 batch: int = 8) -> Any:  # fmt: skip
    """One prompt's ``J_l^T c`` for every word's cotangent ``c`` (words x width, a tensor on the
    model's device and dtype) at every layer but the last (layers - 1 x words x width, float32
    on the CPU), by the lens's estimator: ``c`` placed at every valid position of the last
    block's output, one backward pass per batch of words, the gradient at each block's output
    averaged over the valid positions. The first block's output roots the graph."""
    n_layers = len(blocks)
    seq = int(ids.shape[-1])
    pos = torch.as_tensor(valid_positions(seq), device=cot.device)
    acts: dict[int, Any] = {}

    def make(i: int) -> Any:
        def hook(_mod: Any, _args: Any, output: Any) -> Any:
            t = output if torch.is_tensor(output) else output[0]
            if i == 0:
                t = t.detach().requires_grad_(True)
                acts[i] = t
                return t if torch.is_tensor(output) else (t, *output[1:])
            acts[i] = t
            return None

        return hook

    words, width = int(cot.shape[0]), int(cot.shape[1])
    out = torch.zeros(n_layers - 1, words, width, dtype=torch.float32)
    k = min(batch, words)
    handles = [b.register_forward_hook(make(i)) for i, b in enumerate(blocks)]
    try:
        with torch.enable_grad():
            model(input_ids=ids.expand(k, -1), use_cache=False)
            target = acts[n_layers - 1]
            sources = [acts[i] for i in range(n_layers - 1)]
            starts = list(range(0, words, k))
            for n, s in enumerate(starts):
                m = min(k, words - s)
                grad_out = torch.zeros_like(target)
                grad_out[:m, pos, :] = cot[s : s + m, None, :]
                grads = torch.autograd.grad(target, sources, grad_outputs=grad_out,
                                            retain_graph=n < len(starts) - 1)  # fmt: skip
                for la, g in enumerate(grads):
                    out[la, s : s + m] = g[:m, pos, :].float().mean(dim=1).cpu()
                del grads
    finally:
        for h in handles:
            h.remove()
        acts.clear()
    return out
