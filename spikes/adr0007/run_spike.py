"""Run the ADR-0007 spike for one backend, model and device.

    uv run python spikes/adr0007/run_spike.py --backend hf --model tiny-llama --device cpu
    uv run --with nnsight python spikes/adr0007/run_spike.py --backend nnsight ...
    uv run --with transformer-lens python spikes/adr0007/run_spike.py --backend tl ...

Writes spikes/adr0007/results/<backend>__<model>__<device>__<dtype>.json.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).parent))

from common import (
    Check,
    Report,
    build_episode,
    load,
    pick_device,
    pick_dtype,
    versions,
)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["hf", "nnsight", "tl", "sdpa-probe"], required=True)
    ap.add_argument("--model", default="tiny-llama")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--dtype", default="float32")
    args = ap.parse_args()

    device = pick_device(args.device)
    dtype = pick_dtype(args.dtype)
    torch.manual_seed(0)
    report = Report(args.backend, args.model, device.type, args.dtype, versions())
    print(f"== {args.backend} | {args.model} | {device} | {args.dtype}")

    try:
        if args.backend == "hf":
            import hf_backend

            model, tok = load(args.model, device, dtype)
            hf_backend.run(model, build_episode(tok, device), dtype, report)
        elif args.backend == "sdpa-probe":
            import sdpa_probe

            sdpa_probe.run(args.model, device, dtype, report)
        elif args.backend == "nnsight":
            import nnsight_backend

            nnsight_backend.run(args.model, device, dtype, report)
        else:
            import tl_backend

            tl_backend.run(args.model, device, dtype, report)
    except Exception as err:  # record failures in full: they are results too
        report.add(
            Check(args.backend, "backend run", False, note=f"{type(err).__name__}: {err}"[:500])
        )
        path = report.save()
        print(f"saved {path} (with failure)")
        raise
    path = report.save()
    failed = [c.check for c in report.checks if c.passed is False]
    print(f"saved {path}; {len(failed)} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
