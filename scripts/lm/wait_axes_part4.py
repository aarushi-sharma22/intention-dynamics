"""Part 4 of the wait-axes spec on Huginn, tomg-group-umd/huginn-0125 (D-489): one block applied
again and again in depth.

Steps:
    check     size, memory and time on the Mac, the first gate of Part 4, before anything else
    driver    the model run part by part with masks, against its own forward, on the same text

The model runs with the code of its own repository, read and pinned to REVISION before it ran.
Nothing here reads a task episode. The check uses a counting sequence of digits as its text.
"""

from __future__ import annotations

import json
import os
import resource
import sys
import time
from pathlib import Path
from typing import Any

import torch
from transformers import PreTrainedTokenizerFast
from transformers.dynamic_module_utils import get_class_from_dynamic_module

from intention.lm import huginn as hg

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_audit as ta

REPO = "tomg-group-umd/huginn-0125"
REVISION = "bb6621b65e90b6a4b9b29ef88dc83866d450470c"  # pragma: allowlist secret
OUT = Path(__file__).resolve().parents[2] / "reports" / "lm" / "wait_axes"
TEXT = " ".join(str(n) for n in range(1, 200))
LENGTH = 64
STEPS = (32, 64)
BATCHES = (1, 8)


def load() -> tuple[Any, Any, dict[str, Any]]:
    """The model in 16 bits on the Mac's GPU, from the pinned revision, offline.

    The repository's code declares its tied weights as a list, the form of transformers 4.44.
    Transformers 5 reads a mapping, so the class is given the same tie in that form before it
    loads. The repository's file is not changed. Missing and unexpected weights are returned.
    The tokenizer is loaded by its standard class, which its configuration names (D-490 item 1).
    """
    tok = PreTrainedTokenizerFast.from_pretrained(REPO, revision=REVISION, token=False)
    cls: Any = get_class_from_dynamic_module(
        "raven_modeling_minimal.RavenForCausalLM", REPO, revision=REVISION, token=False
    )
    cls._tied_weights_keys = {"lm_head.weight": "transformer.wte.weight"}
    model, info = cls.from_pretrained(
        REPO, revision=REVISION, token=False, dtype=torch.bfloat16, output_loading_info=True
    )
    tied = model.lm_head.weight.data_ptr() == model.transformer.wte.weight.data_ptr()
    loading = {k: sorted(map(str, v)) for k, v in info.items()} | {"head_tied_to_embedding": tied}
    return tok, model.to("mps").eval(), loading


def _screened() -> None:
    """Stops if the text holds a held-out word. Only the count is ever shown."""
    words = {w.strip(".,").lower() for w in TEXT.split()}
    if words & {w.lower() for w in ta._held_out_words()}:
        raise SystemExit("the text holds a held-out word")


def _ids(tok: Any) -> torch.Tensor:
    """The text, cut to LENGTH tokens."""
    ids: list[int] = []
    while len(ids) < LENGTH:
        ids += tok(TEXT + " ", add_special_tokens=False)["input_ids"]
    return torch.tensor([ids[:LENGTH]])


def _rss_gb() -> float:
    """Peak resident memory of this process so far, in GB (macOS reports bytes)."""
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9


def _pass(model: Any, ids: torch.Tensor, steps: int, seed: int, scale: float = 1.0) -> torch.Tensor:
    """One forward pass at a number of iterations, seeded, returning the last position's logits."""
    torch.manual_seed(seed)
    with torch.no_grad():
        out = model(input_ids=ids.to("mps"), num_steps=steps, init_scale=scale)
    last: torch.Tensor = out.logits[:, -1].float().cpu()
    return last


def check() -> dict[str, Any]:
    """Size, memory and time, and whether the starting state of the block changes the output."""
    snap = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface"))
    shards = sorted(
        (snap / "hub" / "models--tomg-group-umd--huginn-0125" / "snapshots" / REVISION).glob(
            "*.safetensors"
        )
    )
    _screened()
    t0 = time.time()
    tok, model, loading = load()
    torch.mps.synchronize()
    out: dict[str, Any] = {
        "repo": REPO,
        "revision": REVISION,
        "disk_bytes": sum(p.stat().st_size for p in shards),
        "parameters": sum(p.numel() for p in model.parameters()),
        "load_s": round(time.time() - t0, 1),
        "loading": loading,
        "gpu_gb_after_load": round(torch.mps.driver_allocated_memory() / 1e9, 2),
        "config": {
            k: getattr(model.config, k)
            for k in (
                "n_layers_in_prelude",
                "n_layers_in_recurrent_block",
                "n_layers_in_coda",
                "mean_recurrence",
                "n_embd",
                "test_time_noise",
                "state_init",
            )
        },
        "length": LENGTH,
    }
    ids = _ids(tok)
    _pass(model, ids, 4, 0)
    times: dict[str, float] = {}
    for b in BATCHES:
        batch = ids.repeat(b, 1)
        for n in STEPS:
            torch.mps.synchronize()
            t = time.time()
            _pass(model, batch, n, 0)
            torch.mps.synchronize()
            times[f"batch {b}, {n} iterations"] = round(time.time() - t, 2)
    out["seconds_per_pass"] = times
    out["seconds_per_episode_at_64"] = round(
        times[f"batch {BATCHES[-1]}, 64 iterations"] / BATCHES[-1], 2
    )
    same = {}
    for n in STEPS:
        a, b2 = _pass(model, ids, n, 1), _pass(model, ids, n, 1)
        c = _pass(model, ids, n, 2)
        z = _pass(model, ids, n, 1, scale=0.0)
        same[str(n)] = {
            "same_seed_max_difference": float((a - b2).abs().max()),
            "two_seeds_max_difference": float((a - c).abs().max()),
            "zero_start_against_seed_1": float((a - z).abs().max()),
            "logit_spread": float(a.std()),
            "same_top_token_two_seeds": bool(a.argmax() == c.argmax()),
        }
    out["starting_state"] = same
    out["gpu_gb_peak"] = round(torch.mps.driver_allocated_memory() / 1e9, 2)
    out["process_peak_gb"] = round(_rss_gb(), 2)
    out["wall_s"] = round(time.time() - t0, 1)
    return out


def _most(a: torch.Tensor, b: torch.Tensor) -> float:
    return float((a - b).abs().max())


def driver() -> dict[str, Any]:
    """The part by part run against the repository's forward, on the digit text. The cue is a
    stand-in span of three positions, changed to other digits where the test needs it."""
    _screened()
    t0 = time.time()
    tok, model, _ = load()
    hg.dense_attention(model)
    dev = torch.device("mps")
    text = _ids(tok)[0]
    width, short, cue = LENGTH, LENGTH - 5, (20, 23)
    other = text.clone()
    other[cue[0] : cue[1]] = text[cue[0] + 30 : cue[1] + 30]
    if torch.equal(other[cue[0] : cue[1]], text[cue[0] : cue[1]]):
        raise SystemExit("the changed cue is the same")
    pad = int(model.config.pad_token_id)

    def batch(rows: list[torch.Tensor]) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        ids = torch.full((len(rows), width), pad, dtype=torch.long)
        for i, r in enumerate(rows):
            ids[i, : len(r)] = r
        slot = torch.tensor([len(r) - 1 for r in rows])
        span = torch.tensor([cue] * len(rows))
        return ids.to(dev), slot.to(dev), span.to(dev)

    def go(rows: list[torch.Tensor], seeds: list[int], reads: tuple[int, ...], arm: str,
           cut_from: int = hg.OPEN_STEPS) -> dict[int, torch.Tensor]:  # fmt: skip
        ids, slot, span = batch(rows)
        st = hg.start(model, [len(r) for r in rows], seeds, width)
        m = hg.masks(slot, span, width) if arm != "none" else {"prelude": None, "cut": None}
        if arm == "causal":
            m = hg.masks(slot, torch.full_like(span, width), width)
        return hg.run(model, ids, slot, st, reads, prelude=m["prelude"],
                      block=lambda k: m["cut"] if k >= cut_from else None,
                      coda=lambda n: m["cut"] if n > cut_from else None)["scores"]  # fmt: skip

    out: dict[str, Any] = {"repo": REPO, "revision": REVISION, "length": width, "cue": list(cue)}
    st = hg.start(model, [width], [1], width)
    with torch.no_grad():
        ref = model(input_ids=text[None].to(dev), input_states=st.to(dev), num_steps=32)
    ref_last = ref.logits[:, -1].float().cpu()
    plain = go([text], [1], (32,), "none")[32]
    causal = go([text], [1], (32,), "causal", cut_from=0)[32]
    alone = go([text[:short]], [2], (20, 32), "masked")
    padded = go([text[:short], text], [2, 1], (20, 32), "masked")
    deep = go([text], [1], (32, 64), "masked")
    never = [go([t], [1], (20,), "masked", cut_from=0)[20] for t in (text, other)]
    seen = [go([t], [1], (20,), "masked")[20] for t in (text, other)]
    out["max_difference"] = {
        "forward_against_driver_no_mask": _most(ref_last, plain),
        "causal_dense_mask_against_no_mask": _most(plain, causal),
        "alone_against_padded_in_a_batch_at_20": _most(alone[20], padded[20][:1]),
        "alone_against_padded_in_a_batch_at_32": _most(alone[32], padded[32][:1]),
        "read_at_32_in_a_run_to_64_against_a_run_to_32": _most(
            deep[32], go([text], [1], (32,), "masked")[32]
        ),
        "cue_changed_never_read_by_the_slot": _most(never[0], never[1]),
        "cue_changed_read_for_16_iterations": _most(seen[0], seen[1]),
    }
    out["logit_spread"] = float(plain.std())
    times = {}
    rows = [text] * 8
    for arm in ("none", "masked"):
        for n in STEPS:
            torch.mps.synchronize()
            t = time.time()
            go(rows, list(range(8)), (n,), arm)
            torch.mps.synchronize()
            times[f"{arm}, batch 8, {n} iterations, per episode"] = round((time.time() - t) / 8, 2)
    out["seconds"] = times
    out["gpu_gb_peak"] = round(torch.mps.driver_allocated_memory() / 1e9, 2)
    out["wall_s"] = round(time.time() - t0, 1)
    return out


def main() -> None:
    step = sys.argv[1]
    steps = {"check": check, "driver": driver}
    if step not in steps:
        raise SystemExit(f"unknown step {step}")
    out = steps[step]()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"part4_{step}.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
