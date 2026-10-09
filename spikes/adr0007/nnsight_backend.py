"""Option 2: nnsight (0.7.x) wrapping the same Hugging Face model.

- Block: inside a trace, edit each attention module's `inputs` (the attention_mask kwarg).
- Push: inside a trace, replace each decoder layer's `output`.
- Cache: nnsight has no KV-cache API; the HF DynamicCache is passed through as a kwarg,
  so splicing and branching are the same tensor operations as in the HF option.
Modules must be touched in execution order inside a trace (nnsight >= 0.5 semantics).
"""

from __future__ import annotations

import copy

import torch
from common import Check, Report, build_episode, compare, load, max_diff, timed
from transformers import DynamicCache


def _blocked(offset: int, q_len: int, span, onset: int, device) -> torch.Tensor:
    q_pos = torch.arange(offset, offset + q_len, device=device)
    k_pos = torch.arange(offset + q_len, device=device)
    return (q_pos[:, None] >= onset) & (k_pos[None, :] >= span[0]) & (k_pos[None, :] < span[1])


def trace_forward(lm, ids, offset, cache, n_layers, block=None, push=None, capture=False):
    """One traced forward. block = (span, onset, layers); push = (layer, vector, alphas)."""
    q_len = ids.shape[1]
    attn, outs = {}, {}
    with torch.inference_mode(), lm.trace(ids, past_key_values=cache, use_cache=True):
        for l in range(n_layers):
            layer = lm.model.layers[l]
            if block is not None and l in block[2]:
                args, kwargs = layer.self_attn.inputs
                mask = kwargs["attention_mask"]
                b = _blocked(offset, q_len, block[0], block[1], ids.device)
                kwargs = {
                    **kwargs,
                    "attention_mask": mask.masked_fill(b, torch.finfo(mask.dtype).min),
                }
                layer.self_attn.inputs = (args, kwargs)
            if capture:
                attn[l] = layer.self_attn.output[1].save()
            if push is not None and l == push[0]:
                _, v, alphas = push
                alpha = torch.tensor(
                    [alphas.get(t, 0.0) for t in range(offset, offset + q_len)],
                    device=ids.device,
                )
                out = layer.output
                layer.output = out + (alpha[None, :, None] * v[None, None, :]).to(out.dtype)
            if capture:
                outs[l] = layer.output.save()
        logits = lm.lm_head.output.save()
    return logits, attn, outs


def run(model_key: str, device, dtype, report: Report) -> None:
    from nnsight import LanguageModel

    B = "nnsight"
    model, tok = load(model_key, device, dtype)
    lm = LanguageModel(model, tokenizer=tok)
    geo = build_episode(tok, device)
    ids, T = geo.input_ids, geo.length
    n_layers = len(model.model.layers)
    s0, s1 = geo.span
    w0, w1 = geo.window

    with torch.inference_mode():
        base = model(input_ids=ids).logits

    def fwd(chunk, offset, cache=None, **kw):
        cache = DynamicCache() if cache is None else cache
        logits, attn, outs = trace_forward(lm, chunk, offset, cache, n_layers, **kw)
        return logits, cache, attn, outs

    def decode_each(start, cache, **kw):
        outs = []
        for t in range(start, T):
            logits, cache, _, _ = fwd(ids[:, t : t + 1], t, cache, **kw)
            outs.append(logits)
        return torch.cat(outs, dim=1), cache

    plain, *_ = fwd(ids, 0)
    compare(report, "trace with no edits: logits = baseline", plain, base, dtype, exact=True)

    # (a) block
    blk_spec = ((s0, s1), geo.onset, frozenset(range(n_layers)))
    blk, _, attn, _ = fwd(ids, 0, block=blk_spec, capture=True)
    masked = max(float(attn[l][..., geo.onset :, s0:s1].abs().max()) for l in range(n_layers))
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
    _, cache, _, _ = fwd(ids[:, : geo.onset], 0, block=blk_spec)
    inc, _ = decode_each(geo.onset, cache, block=blk_spec)
    compare(report, "block: incremental decoding = teacher-forced", inc, blk[:, geo.onset :], dtype)

    # (b) push at the output of layer lp
    lp = n_layers // 2
    _, _, _, base_out = fwd(ids, 0, capture=True)
    gen = torch.Generator(device="cpu").manual_seed(0)
    v = torch.randn(base_out[lp].shape[-1], generator=gen)
    v = (v / v.norm()).to(device)
    mean_norm = float(base_out[lp][0].float().norm(dim=-1).mean())
    zero, *_ = fwd(ids, 0, push=(lp, v, {t: 0.0 for t in range(w0, w1)}))
    compare(report, "push: zero size = baseline", zero, base, dtype, exact=True)
    alphas = {t: 4.0 * mean_norm for t in range(w0, w1)}
    pushed, _, _, outs = fwd(ids, 0, push=(lp, v, alphas), capture=True)
    before = max(max_diff(outs[l], base_out[l]) for l in range(lp))
    report.add(
        Check(B, f"push at layer {lp}: layers < {lp} unchanged", before == 0.0, before, 0.0, True)
    )
    _, cache, _, _ = fwd(ids[:, :w0], 0, push=(lp, v, alphas))
    inc, _ = decode_each(w0, cache, push=(lp, v, alphas))
    compare(report, "push: incremental decoding = teacher-forced", inc, pushed[:, w0:], dtype)

    # (d) prefix branch, (c) self-splice through traces
    p = geo.prefix
    _, pcache, _, _ = fwd(ids[:, :p], 0)
    cont, *_ = fwd(ids[:, p:], p, copy.deepcopy(pcache))
    compare(
        report,
        "branch from saved prefix (HF cache through trace) = full run",
        cont,
        base[:, p:],
        dtype,
    )
    report.add(Check(B, "KV-cache splice / recompute API", None,
                     note="none in nnsight; same HF cache tensor surgery as option 1 (verified via the branch check)"))  # fmt: skip

    # timing
    t_plain = timed(lambda: model(input_ids=ids))
    t_trace = timed(lambda: fwd(ids, 0))
    t_active = timed(lambda: fwd(ids, 0, block=blk_spec, push=(lp, v, alphas)))
    report.add(Check(B, "timing: forward pass (s)", None,
                     note=f"plain {t_plain:.4f}, empty trace {t_trace:.4f}, block+push trace {t_active:.4f} (T={T})"))  # fmt: skip
