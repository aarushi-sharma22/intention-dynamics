"""Option 3: TransformerLens 4.x TransformerBridge wrapping the same Hugging Face model.

- Block: `blocks.{l}.attn.hook_attn_scores` (pre-softmax) set to the dtype minimum.
- Push: `blocks.{l}.hook_resid_post` (output of decoder layer l, D-07).
- Cache: whatever the bridge passes through to the HF model; probed, not assumed.
Each probe is wrapped so an unsupported feature is recorded as a result, not a crash.
"""

from __future__ import annotations

import copy
import traceback

import torch
from common import Check, Report, build_episode, compare, load, max_diff, timed


def run(model_key: str, device, dtype, report: Report) -> None:
    from transformer_lens.model_bridge import TransformerBridge

    B = "tl"
    model, tok = load(model_key, device, dtype)
    geo = build_episode(tok, device)
    ids, T = geo.input_ids, geo.length
    n_layers = len(model.model.layers)
    s0, s1 = geo.span
    w0, w1 = geo.window
    with torch.inference_mode():
        base = model(input_ids=ids).logits

    try:
        bridge = TransformerBridge.boot_transformers(
            model.config._name_or_path, hf_model=model, tokenizer=tok, device=device, dtype=dtype
        )
    except Exception as err:
        report.add(
            Check(
                B,
                "boot TransformerBridge from the loaded HF model",
                False,
                note=f"{type(err).__name__}: {err}"[:400],
            )
        )
        return
    report.add(Check(B, "boot TransformerBridge from the loaded HF model", True))

    def run_hooks(chunk, hooks, **kw):
        with torch.inference_mode():
            return bridge.run_with_hooks(chunk, fwd_hooks=hooks, **kw)

    def probe(name, fn):
        try:
            fn()
        except Exception as err:
            report.add(Check(B, name, False, note=f"{type(err).__name__}: {err}"[:400]))
            traceback.print_exc()

    plain = run_hooks(ids, [])
    compare(report, "bridge with no hooks: logits = HF baseline", plain, base, dtype)

    # (a) block via pre-softmax scores
    attn_store: dict[int, torch.Tensor] = {}

    def block_hook(scores, hook, onset=geo.onset):
        q_len, kv_len = scores.shape[-2], scores.shape[-1]
        q_pos = torch.arange(kv_len - q_len, kv_len, device=scores.device)
        k_pos = torch.arange(kv_len, device=scores.device)
        m = (q_pos[:, None] >= onset) & (k_pos[None, :] >= s0) & (k_pos[None, :] < s1)
        return scores.masked_fill(m, torch.finfo(scores.dtype).min)

    def save_pattern(l):
        def fn(pattern, hook):
            attn_store[l] = pattern.detach().clone()

        return fn

    hooks = [(f"blocks.{l}.attn.hook_attn_scores", block_hook) for l in range(n_layers)]
    hooks += [(f"blocks.{l}.attn.hook_pattern", save_pattern(l)) for l in range(n_layers)]

    def check_block():
        blk = run_hooks(ids, hooks)
        masked = max(
            float(attn_store[l][..., geo.onset :, s0:s1].abs().max()) for l in range(n_layers)
        )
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

    probe("block via hook_attn_scores", check_block)

    # (b) push at hook_resid_post of layer lp
    lp = n_layers // 2
    outs: dict[int, torch.Tensor] = {}

    def save_resid(l):
        def fn(x, hook):
            outs[l] = x.detach().clone()

        return fn

    def check_push():
        run_hooks(ids, [(f"blocks.{l}.hook_resid_post", save_resid(l)) for l in range(n_layers)])
        base_out = dict(outs)
        gen = torch.Generator(device="cpu").manual_seed(0)
        v = torch.randn(base_out[lp].shape[-1], generator=gen)
        v = (v / v.norm()).to(device)
        mean_norm = float(base_out[lp][0].float().norm(dim=-1).mean())

        def push_hook(size):
            def fn(x, hook):
                alpha = torch.zeros(x.shape[-2], device=x.device, dtype=x.dtype)
                alpha[w0:w1] = size
                return x + alpha[None, :, None] * v.to(x.dtype)[None, None, :]

            return fn

        zero = run_hooks(ids, [(f"blocks.{lp}.hook_resid_post", push_hook(0.0))])
        compare(report, "push: zero size = baseline", zero, plain, dtype, exact=True)
        hooks_p = [(f"blocks.{lp}.hook_resid_post", push_hook(4.0 * mean_norm))]
        hooks_p += [(f"blocks.{l}.hook_resid_post", save_resid(l)) for l in range(lp)]
        run_hooks(ids, hooks_p)
        before = max(max_diff(outs[l], base_out[l]) for l in range(lp))
        report.add(
            Check(
                B, f"push at layer {lp}: layers < {lp} unchanged", before == 0.0, before, 0.0, True
            )
        )

    probe("push via hook_resid_post", check_push)

    # (c)/(d) cache: probe whether the bridge passes an HF cache through.
    def check_cache():
        from transformers import DynamicCache

        p = geo.prefix
        cache = DynamicCache()
        with torch.inference_mode():
            bridge(ids[:, :p], past_key_values=cache, use_cache=True)
        n = cache.get_seq_length()
        if n != p:
            report.add(
                Check(
                    B,
                    "HF cache passes through the bridge",
                    False,
                    note=f"cache length {n}, expected {p}",
                )
            )
            return
        with torch.inference_mode():
            cont = bridge(ids[:, p:], past_key_values=copy.deepcopy(cache), use_cache=True)
        compare(
            report,
            "branch from saved prefix (HF cache through bridge) = full run",
            cont,
            base[:, p:],
            dtype,
        )

    probe("HF cache passes through the bridge", check_cache)

    t_plain = timed(lambda: model(input_ids=ids))
    t_bridge = timed(lambda: run_hooks(ids, []))
    report.add(
        Check(
            B,
            "timing: forward pass (s)",
            None,
            note=f"plain HF {t_plain:.4f}, bridge no hooks {t_bridge:.4f} (T={T})",
        )
    )
