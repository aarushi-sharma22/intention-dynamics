"""One forward pass of the existence test (`prereg/lm_existence.md`, D-395), every pass of the test
on one path: the cue block, the edits at the gap and the readout.

The block keeps every position after the gap from the cue and from the separator after it, which
has read the cue and would otherwise carry it around the gap (D-303). An edit moves the residual
stream at every gap position of a layer before the next layer reads it, either setting the
component along a unit axis to a target or adding a given amount of a unit direction. Each edit
records the amount it asked for and the share of it that survives rounding to the model's own
dtype. Every layer's output at the gap's last position is kept after its edit. The logits are
capped in float32 where the model caps them (D-295), and the readout is the pair's first word's
score less its second's, each the log-sum-exp of its single-token spellings.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import torch

from intention.lm import instrument, task

#: An edit at one layer: ("set", unit axis, target per position) or ("add", unit direction, amount
#: per position).
Edit = tuple[str, torch.Tensor, torch.Tensor]


@dataclass(frozen=True)
class Pass:
    diff: float  # the pair's first word's score less its second's
    top: bool  # whether the top token is one of the pair's spellings
    last: np.ndarray  # layers x width, the gap's last position after any edit
    asked: dict[int, np.ndarray]  # layer to the amount asked at each gap position
    kept: dict[int, float]  # layer to the share of the asked amount left after rounding


def capped(m: Any, out: torch.Tensor) -> torch.Tensor:
    cap = getattr(m.config, "final_logit_softcapping", None)
    return cap * torch.tanh(out / cap) if cap else out


def score_first(logits: torch.Tensor, frm: task.Frame, ep: task.Episode) -> tuple[float, bool]:
    """The pair's first word's score less its second's, and whether the top token is one of them."""
    x = logits.detach().float().reshape(-1)
    a, b = list(frm.words[ep.pair[0]]), list(frm.words[ep.pair[1]])
    diff = float(torch.logsumexp(x[a], 0) - torch.logsumexp(x[b], 0))
    return diff, int(x.argmax()) in a + b


def cue_block(m: Any, ep: task.Episode, keys: str = "cue_sep") -> torch.Tensor:
    """The additive mask keeping every position after the gap (the separator, the go line, the
    template's closing and the answer) from the cue and the separator after it, or from the cue
    alone when ``keys`` is "cue"."""
    dtype, device = next(m.parameters()).dtype, instrument.device_of(m)
    causal = instrument.causal_mask(len(ep.ids), dtype, device)
    span = (ep.cue[0], ep.gap[0]) if keys == "cue_sep" else (ep.cue[0], ep.cue[1])
    return instrument.blocked(causal, np.arange(ep.gap[1], len(ep.ids)), span)


def run_pass(m: Any, frm: task.Frame, ep: task.Episode, mask: torch.Tensor | None = None,
             edit: dict[int, Edit] | None = None) -> Pass:  # fmt: skip
    dev = instrument.device_of(m)
    ids = torch.tensor([ep.ids], device=dev)
    inputs: Any = ids if mask is None else {"input_ids": ids, "attention_mask": mask}
    pos = torch.arange(ep.gap[0], ep.gap[1], device=dev)
    last = ep.gap[1] - 1
    kept: list[Any] = []
    asked: dict[int, Any] = {}
    sums: dict[int, Any] = {}
    with torch.no_grad(), m.trace(inputs, logits_to_keep=1):
        for layer in range(instrument.n_layers(m)):
            out = m.model.layers[layer].output
            if edit is not None and layer in edit:
                kind, direction, value = edit[layer]
                d = direction.to(dev, torch.float32)
                cur = out[:, pos, :].float()
                v = value.to(dev, torch.float32)
                amount: Any = v - (cur * d).sum(-1) if kind == "set" else v.expand(1, -1)
                new = (cur + amount[..., None] * d).to(out.dtype)
                got = ((new.float() - cur) * d).sum(-1)
                out[:, pos, :] = new
                asked[layer] = amount.save()
                pair: Any = torch.stack([(got * amount).sum(), (amount * amount).sum()])
                sums[layer] = pair.save()
            kept.append(out[0, last, :].save())
        logits = m.lm_head.output.save()
    diff, top = score_first(capped(m, logits[0, -1].float()), frm, ep)
    share: dict[int, float] = {}
    for layer, s in sums.items():
        num, den = (float(x) for x in s.float().cpu())
        share[layer] = num / den if den > 0 else float("nan")
    return Pass(
        diff=diff,
        top=top,
        last=torch.stack([k.float() for k in kept]).cpu().numpy(),
        asked={la: a.float().cpu().numpy().reshape(-1) for la, a in asked.items()},
        kept=share,
    )
