"""Probe: does the fused SDPA kernel honour a per-layer mask edited by the HF pre-hook?

Brief §6.4 warns that fused kernels may ignore custom masks. We load the same model with
attn_implementation="sdpa", apply the identical block, and compare with eager.
"""

from __future__ import annotations

from common import Check, Report, build_episode, compare, load
from hf_backend import Block, HFInterventions, fwd


def run(model_key: str, device, dtype, report: Report) -> None:
    B = "sdpa-probe"
    eager, tok = load(model_key, device, dtype, attn="eager")
    geo = build_episode(tok, device)
    ids = geo.input_ids
    n_layers = len(eager.model.layers)
    block = Block(geo.span[0], geo.span[1], geo.onset, frozenset(range(n_layers)))

    base_e, _ = fwd(eager, None, ids, 0)
    iv_e = HFInterventions(eager).attach()
    iv_e.blocks = [block]
    blk_e, _ = fwd(eager, iv_e, ids, 0)
    iv_e.detach()
    del eager

    sdpa, _ = load(model_key, device, dtype, attn="sdpa")
    base_s, _ = fwd(sdpa, None, ids, 0)
    compare(report, "sdpa vs eager, no intervention (kernel drift)", base_s, base_e, dtype)
    iv_s = HFInterventions(sdpa).attach()
    iv_s.blocks = [block]
    blk_s, _ = fwd(sdpa, iv_s, ids, 0)
    note = f"mask None on {iv_s.mask_none_seen} layer calls; mask dtypes {sorted(iv_s.mask_dtypes)}"
    compare(
        report,
        "sdpa honours the edited mask (blocked sdpa = blocked eager)",
        blk_s,
        blk_e,
        dtype,
        note=note,
    )
    honoured = float((blk_s.float() - base_s.float()).abs().max())
    report.add(Check(B, "sdpa block changes logits at all (sanity)", honoured > 0, honoured))
    report.add(Check(B, "eager attention weights available under sdpa", None,
                     note="no: sdpa returns None for weights, so the exact-zero check needs eager"))  # fmt: skip
