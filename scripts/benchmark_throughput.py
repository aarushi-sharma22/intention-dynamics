"""Measure throughput of the pilot's building blocks on one model and device.

    uv run python scripts/benchmark_throughput.py --model olmo2-1b-instruct --device mps
    (Colab)  python scripts/benchmark_throughput.py --model olmo2-13b-instruct --device cuda

Times, as medians after warm-up with device synchronisation:
- a full forward pass over the episode;
- one condition run from a saved prefix (standard chunks, ADR-0007 rule 2);
- one fork-and-ask;
- one token-by-token decoding step at the episode's length (generated-delay mode);
- building one variant's episodes (CPU, tokenizer only).

Episodes are the test-fixture variant, with its delay repeated to reach longer lengths.
Results are written to reports/throughput/<model>__<device>.json. These are measurements of
code speed on fixture text, not research results.
"""

from __future__ import annotations

import argparse
import json
import platform
import statistics
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import torch
import yaml
from transformers import DynamicCache

from intention.behaviour import answer_tokens, fork_and_ask
from intention.config.schema import ModelSpec
from intention.interventions.branching import (
    branch,
    continue_chunks,
    forward_chunk,
    run_branch,
    save_prefix,
    split_point,
    standard_boundaries,
)
from intention.models import load_model, load_model_specs
from intention.tasks import NeutralPool, VariantSpec, build_variant

ROOT = Path(__file__).resolve().parents[1]


def _sync(kind: str) -> None:
    if kind == "cuda":
        torch.cuda.synchronize()
    elif kind == "mps":
        torch.mps.synchronize()


def _time(fn: Callable[[], object], kind: str, repeats: int) -> dict[str, float]:
    fn()  # warm-up
    _sync(kind)
    samples = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        _sync(kind)
        samples.append(time.perf_counter() - t0)
    return {"median_s": statistics.median(samples), "max_s": max(samples), "n": repeats}


def _measure(
    model: Any,
    variant: VariantSpec,
    *,
    tok: Any,
    spec: ModelSpec,
    pool: NeutralPool,
    kind: str,
    repeats: int,
) -> dict[str, Any]:
    """Time each building block on one variant's `normal` episode."""
    t0 = time.perf_counter()
    eps = build_variant(variant, tok, spec, pool)
    build_s = time.perf_counter() - t0
    ep = eps.normal
    ids = ep.input_ids
    s = split_point(eps)
    bounds = standard_boundaries(ep, s)
    prefix = save_prefix(model, ids, s)
    full = torch.tensor([list(ids)], device=kind)
    answer = answer_tokens(tok)

    def forward() -> object:
        with torch.inference_mode():
            return model(input_ids=full).logits

    def condition() -> object:
        return run_branch(model, prefix, ids, bounds)

    cp_cache = branch(prefix)
    continue_chunks(model, cp_cache, ids, [b for b in bounds if b <= ep.checkpoints[0]])

    def fork() -> object:
        return fork_and_ask(model, cp_cache, ep, 0, answer=answer)

    decode_cache = DynamicCache(config=model.config)
    forward_chunk(model, ids, decode_cache, 0)

    def decode_step() -> object:
        out = forward_chunk(model, [ids[-1]], decode_cache, len(ids))
        decode_cache.crop(-1)  # undo, so every step runs at the same length
        return out

    return {
        "tokens": len(ids),
        "prefix_tokens": s,
        "checkpoints": len(ep.checkpoints),
        "fork_suffix_tokens": len(ep.fork_suffixes[0]),
        "build_variant_s": build_s,
        "forward": _time(forward, kind, repeats),
        "condition_from_prefix": _time(condition, kind, repeats),
        "fork": _time(fork, kind, repeats),
        "decode_step": _time(decode_step, kind, repeats),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="olmo2-1b-instruct")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--delay-repeats", default="1,4", help="comma-separated delay multipliers")
    ap.add_argument("--repeats", type=int, default=5)
    args = ap.parse_args()

    spec = load_model_specs(ROOT / "configs").get(args.model)
    loaded = load_model(spec, device=args.device, seq_len=1024)
    model, tok, kind = loaded.model, loaded.tokenizer, loaded.device.kind
    pool = NeutralPool.model_validate(
        yaml.safe_load((ROOT / "tests/fixtures/neutral_pool_test.yaml").read_text())
    )
    raw = yaml.safe_load((ROOT / "tests/fixtures/variants_test.yaml").read_text())["variants"][0]

    rows = []
    for k in (int(x) for x in args.delay_repeats.split(",")):
        variant = VariantSpec.model_validate({**raw, "delay": raw["delay"] * k})
        timings = _measure(
            model, variant, tok=tok, spec=spec, pool=pool, kind=kind, repeats=args.repeats
        )
        row = {"delay_repeats": k, **timings}
        rows.append(row)
        print(
            f"T={row['tokens']}: "
            + ", ".join(
                f"{n} {row[n]['median_s']:.4f}s"
                for n in ("forward", "condition_from_prefix", "fork", "decode_step")
            )
        )

    out = {
        "model": spec.name,
        "hf_id": spec.hf_id,
        "revision": spec.revision,
        "dtype": spec.dtype,
        "device": loaded.device.name,
        "versions": {"torch": torch.__version__, "python": platform.python_version()},
        "date": time.strftime("%Y-%m-%d"),
        "rows": rows,
    }
    path = ROOT / "reports" / "throughput" / f"{spec.name}__{kind}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2) + "\n")
    print(f"wrote {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
