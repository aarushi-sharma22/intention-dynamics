"""Option 1: raw Hugging Face hooks (transformers 5.x, eager attention).

- Block: forward *pre*-hook on each attention module that edits that layer's
  `attention_mask` kwarg. No custom attention function is registered, so the
  "custom attention silently drops the causal mask" pitfall cannot occur.
- Push: forward hook on the decoder layer that adds alpha_t * v to its output (D-07).
- Cache: direct tensor assignment on `cache.layers[l].keys/values`; branching by deepcopy.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass
from functools import partial

import torch
from common import Check, Geometry, Report, compare, max_diff, timed


@dataclass
class Block:
    start: int
    end: int
    onset: int
    layers: frozenset[int]


@dataclass
class Push:
    layer: int
    vector: torch.Tensor  # [hidden], unit norm
    alphas: dict[int, float]  # absolute position -> size


class HFInterventions:
    def __init__(self, model) -> None:
        self.model = model
        self.layers = model.model.layers
        self.blocks: list[Block] = []
        self.pushes: list[Push] = []
        self.offset = 0
        self.capture = False
        self.attn: dict[int, torch.Tensor] = {}
        self.pre_add: dict[int, torch.Tensor] = {}
        self.layer_out: dict[int, torch.Tensor] = {}
        self.mask_none_seen = 0
        self.mask_dtypes: set[str] = set()
        self._handles: list = []

    def attach(self) -> HFInterventions:
        for i, layer in enumerate(self.layers):
            h1 = layer.self_attn.register_forward_pre_hook(
                partial(self._attn_pre, i), with_kwargs=True
            )
            h2 = layer.self_attn.register_forward_hook(partial(self._attn_post, i))
            h3 = layer.register_forward_hook(partial(self._layer_post, i))
            self._handles += [h1, h2, h3]
        return self

    def detach(self) -> None:
        for h in self._handles:
            h.remove()
        self._handles = []

    # -- hooks ----------------------------------------------------------------------------
    def _attn_pre(self, i, module, args, kwargs):
        active = [b for b in self.blocks if i in b.layers]
        mask = kwargs.get("attention_mask")
        if mask is not None:
            self.mask_dtypes.add(str(mask.dtype))
        if not active:
            return None
        hs = kwargs["hidden_states"] if "hidden_states" in kwargs else args[0]
        q_len = hs.shape[-2]
        kv_len = self.offset + q_len
        if mask is not None and mask.shape[-1] != kv_len:
            raise RuntimeError(f"layer {i}: mask kv_len {mask.shape[-1]} != offset+q {kv_len}")
        dev = hs.device
        q_pos = torch.arange(self.offset, kv_len, device=dev)
        k_pos = torch.arange(kv_len, device=dev)
        blocked = torch.zeros(q_len, kv_len, dtype=torch.bool, device=dev)
        for b in active:
            blocked |= (
                (q_pos[:, None] >= b.onset) & (k_pos[None, :] >= b.start) & (k_pos[None, :] < b.end)
            )
        if mask is None:
            # Some paths skip materialising a mask (e.g. a single new token); build a causal one.
            self.mask_none_seen += 1
            mask = torch.zeros(1, 1, q_len, kv_len, dtype=hs.dtype, device=dev)
            mask = mask.masked_fill(k_pos[None, :] > q_pos[:, None], torch.finfo(hs.dtype).min)
        if mask.dtype == torch.bool:  # True = may attend
            new_mask = mask & ~blocked
        else:
            new_mask = mask.masked_fill(blocked, torch.finfo(mask.dtype).min)
        kwargs["attention_mask"] = new_mask
        return args, kwargs

    def _attn_post(self, i, module, args, output):
        if self.capture and isinstance(output, tuple) and output[1] is not None:
            self.attn[i] = output[1].detach().clone()

    def _layer_post(self, i, module, args, output):
        hs = output if isinstance(output, torch.Tensor) else output[0]
        if self.capture:
            self.pre_add[i] = hs.detach().clone()
        for p in (p for p in self.pushes if p.layer == i):
            q_len = hs.shape[-2]
            pos = range(self.offset, self.offset + q_len)
            alpha = torch.tensor(
                [p.alphas.get(t, 0.0) for t in pos], dtype=hs.dtype, device=hs.device
            )
            hs = hs + alpha[None, :, None] * p.vector.to(hs.dtype)[None, None, :]
        if self.capture:
            self.layer_out[i] = hs.detach().clone()
        return hs if isinstance(output, torch.Tensor) else (hs, *output[1:])


# -- driving the model ------------------------------------------------------------------------
@torch.inference_mode()
def fwd(model, iv: HFInterventions | None, ids: torch.Tensor, start: int, cache=None):
    if cache is not None:
        assert cache.get_seq_length() == start, (cache.get_seq_length(), start)
    if iv is not None:
        iv.offset = start
    out = model(input_ids=ids, past_key_values=cache, use_cache=True)
    return out.logits, out.past_key_values


def decode_each(model, iv, ids, start, cache):
    """Feed tokens ids[:, start:] one at a time; return stacked logits."""
    outs = []
    for t in range(start, ids.shape[1]):
        logits, cache = fwd(model, iv, ids[:, t : t + 1], t, cache)
        outs.append(logits)
    return torch.cat(outs, dim=1), cache


@torch.inference_mode()  # cache tensors made under inference mode can only be edited inside it
def splice(dst, src, i: int, j: int) -> None:
    for ld, ls in zip(dst.layers, src.layers, strict=True):
        ld.keys[:, :, i:j] = ls.keys[:, :, i:j]
        ld.values[:, :, i:j] = ls.values[:, :, i:j]


# -- the checks -------------------------------------------------------------------------------
def run(model, geo: Geometry, dtype: torch.dtype, report: Report) -> None:
    B = "hf"
    ids, T = geo.input_ids, geo.length
    n_layers = len(model.model.layers)
    s0, s1 = geo.span
    w0, w1 = geo.window

    base, _ = fwd(model, None, ids, 0)
    iv = HFInterventions(model).attach()

    # ---------------- (a) block
    empty, _ = fwd(model, iv, ids, 0)
    compare(
        report, "hooks attached, nothing active: logits = baseline", empty, base, dtype, exact=True
    )

    iv.blocks = [Block(s0, s1, geo.onset, frozenset(range(n_layers)))]
    iv.capture = True
    blk, _ = fwd(model, iv, ids, 0)
    masked = max(float(iv.attn[l][..., geo.onset :, s0:s1].abs().max()) for l in range(n_layers))
    report.add(
        Check(
            B,
            "block: attention to masked keys is exactly 0 (all layers)",
            masked == 0.0,
            masked,
            0.0,
            True,
        )
    )
    compare(
        report,
        "block: rows before onset = baseline",
        blk[:, : geo.onset],
        base[:, : geo.onset],
        dtype,
    )
    effect = max_diff(blk[:, geo.onset :], base[:, geo.onset :])
    report.add(
        Check(
            B, "block: changes logits after onset (sanity)", effect > 0, effect, note="must be > 0"
        )
    )

    iv.capture = False
    iv.mask_none_seen = 0
    _, cache = fwd(model, iv, ids[:, : geo.onset], 0)
    inc, _ = decode_each(model, iv, ids, geo.onset, cache)
    compare(report, "block: incremental decoding = teacher-forced", inc, blk[:, geo.onset :], dtype,
            note=f"(mask None on {iv.mask_none_seen} calls; mask dtypes {sorted(iv.mask_dtypes)})")  # fmt: skip

    lb = n_layers // 2
    iv.blocks = [Block(s0, s1, geo.onset, frozenset(range(lb, n_layers)))]
    iv.capture = True
    fwd(model, iv, ids, 0)
    below = min(float(iv.attn[l][..., geo.onset :, s0:s1].abs().max()) for l in range(lb))
    above = max(float(iv.attn[l][..., geo.onset :, s0:s1].abs().max()) for l in range(lb, n_layers))
    report.add(Check(B, f"block from layer {lb}: zero at >= {lb}, untouched below", above == 0.0 and below > 0,
                     above, 0.0, True, f"min below-layer weight {below:.3g}"))  # fmt: skip
    iv.blocks = []

    # ---------------- (b) push at the output of layer lp (D-07)
    lp = n_layers // 2
    fwd(model, iv, ids, 0)  # capture baseline per-layer outputs
    base_out = dict(iv.layer_out)
    hidden = base_out[lp].shape[-1]
    gen = torch.Generator(device="cpu").manual_seed(0)
    v = torch.randn(hidden, generator=gen)
    v = (v / v.norm()).to(ids.device)
    mean_norm = float(base_out[lp][0].float().norm(dim=-1).mean())

    iv.pushes = [Push(lp, v, {t: 0.0 for t in range(w0, w1)})]
    zero, _ = fwd(model, iv, ids, 0)
    compare(report, "push: zero size = baseline", zero, base, dtype, exact=True)

    alphas = {t: 4.0 * mean_norm for t in range(w0, w1)}
    iv.pushes = [Push(lp, v, alphas)]
    pushed, _ = fwd(model, iv, ids, 0)
    before = max(max_diff(iv.layer_out[l], base_out[l]) for l in range(lp))
    report.add(
        Check(B, f"push at layer {lp}: layers < {lp} unchanged", before == 0.0, before, 0.0, True)
    )
    own = max_diff(iv.pre_add[lp], base_out[lp])
    report.add(Check(B, f"push at layer {lp}: layer {lp} own computation unchanged before the add",
                     own == 0.0, own, 0.0, True))  # fmt: skip
    eff = max_diff(pushed[:, w0:], base[:, w0:])
    report.add(
        Check(
            B, "push: changes logits from the window on (sanity)", eff > 0, eff, note="must be > 0"
        )
    )
    iv.capture = False
    _, cache = fwd(model, iv, ids[:, :w0], 0)
    inc, _ = decode_each(model, iv, ids, w0, cache)
    compare(report, "push: incremental decoding = teacher-forced", inc, pushed[:, w0:], dtype)
    iv.pushes = []

    # ---------------- (d) prefix save and branch
    p = geo.prefix
    _, pcache = fwd(model, iv, ids[:, :p], 0)
    b1, b2 = copy.deepcopy(pcache), copy.deepcopy(pcache)
    snap = [(lay.keys.clone(), lay.values.clone()) for lay in b2.layers]
    cont, _ = fwd(model, iv, ids[:, p:], p, b1)
    compare(report, "branch from saved prefix = full run", cont, base[:, p:], dtype)
    alias = max(
        max(max_diff(lay.keys, k), max_diff(lay.values, vv))
        for lay, (k, vv) in zip(b2.layers, snap, strict=True)
    )
    same_len = b2.get_seq_length() == p
    report.add(
        Check(B, "branches do not alias each other", alias == 0.0 and same_len, alias, 0.0, True)
    )

    # ---------------- (c) splice and clean memory
    _, full = fwd(model, iv, ids[:, : T - 1], 0)
    last, _ = fwd(model, iv, ids[:, T - 1 :], T - 1, copy.deepcopy(full))
    c2 = copy.deepcopy(full)
    splice(c2, full, w0, w1)
    last2, _ = fwd(model, iv, ids[:, T - 1 :], T - 1, c2)
    compare(report, "splice a cache with itself = baseline", last2, last, dtype, exact=True)

    _, wcache = fwd(model, iv, ids[:, :w0], 0)
    _, wcache = fwd(model, iv, ids[:, w0:w1], w0, wcache)  # recompute window KV, no push
    kdiff = max(
        max_diff(a.keys[:, :, w0:w1], b.keys[:, :, w0:w1])
        for a, b in zip(wcache.layers, full.layers, strict=True)
    )
    tol = {torch.float32: 1e-4}.get(dtype, 5e-2)
    report.add(
        Check(
            B, "recomputed window KV at same positions = original (RoPE)", kdiff <= tol, kdiff, tol
        )
    )
    c3 = copy.deepcopy(full)
    splice(c3, wcache, w0, w1)
    last3, _ = fwd(model, iv, ids[:, T - 1 :], T - 1, c3)
    compare(report, "clean memory of an unpushed run changes nothing", last3, last, dtype)

    # Full push-stop-continue-then-clean path (functional; no independent reference exists).
    d = 3
    iv.pushes = [Push(lp, v, alphas)]
    _, pc = fwd(model, iv, ids[:, :w0], 0)
    _, pc = fwd(model, iv, ids[:, w0:w1], w0, pc)
    iv.pushes = []
    _, pc = fwd(model, iv, ids[:, w1 : w1 + d], w1, pc)
    splice(pc, wcache, w0, w1)
    _, pc = fwd(model, iv, ids[:, w1 + d :], w1 + d, pc)
    report.add(
        Check(
            B,
            "push-stop-continue-then-clean path runs end to end",
            pc.get_seq_length() == T,
            note="functional only",
        )
    )

    # ---------------- timing
    iv.detach()
    t_plain = timed(lambda: fwd(model, None, ids, 0))
    iv.attach()
    t_idle = timed(lambda: fwd(model, iv, ids, 0))
    iv.blocks = [Block(s0, s1, geo.onset, frozenset(range(n_layers)))]
    iv.pushes = [Push(lp, v, alphas)]
    t_active = timed(lambda: fwd(model, iv, ids, 0))
    iv.detach()
    report.add(
        Check(
            B,
            "timing: forward pass (s)",
            None,
            note=f"plain {t_plain:.4f}, hooks idle {t_idle:.4f}, block+push {t_active:.4f} (T={T})",
        )
    )
