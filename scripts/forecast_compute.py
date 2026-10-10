"""Size the pilot's compute and judge calls from measured per-call times (docs/forecast.md).

    uv run python scripts/forecast_compute.py
    uv run python scripts/forecast_compute.py \
        --throughput reports/throughput/olmo2-13b-instruct__cuda.json

Every study size below is ILLUSTRATIVE: the real numbers of variants, seeds, grid points and
samples are decided at Stage 0, Stage 3 and in the preregistration (D-14, O-9). Per-call
times come from a throughput file written by scripts/benchmark_throughput.py, or, without
one, from the planning value for OLMo-2 13B on an A100 (an estimate, see PLANNING_CALL_S).
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

# Estimate: the measured cost of one 132-token forward of OLMo-2 13B with block + push hooks
# active on an A100-40GB (ADR-0007 spike, 0.0730 s), used for every call until #17 measures
# chunk, fork and decode-step times on that GPU.
PLANNING_CALL_S = 0.0730

# Illustrative study sizes (not decided; see the module docstring).
FAMILIES = 3  # "at least three" (m2-families)
VARIANTS_CAL = 30  # calibration half (D-09 50/50 split)
VARIANTS_TEST = 30  # test half
SEEDS = 3
LEVELS = 3  # incentive wordings screened
PARAPHRASES = 5  # >= 3 decided (D-19); 5 so k = 1..5 can be reported
SCREEN_MODELS_A100 = 6  # OLMo-2 7B, 13B, 32B (80 GB only), Qwen3-8B, Qwen2.5-7B, Llama-3.1-8B
AGREE_VARIANTS, AGREE_SAMPLES, AGREE_TOKENS = 10, 20, 5  # sampled-answer agreement subset
CHECKPOINTS = 8  # K: the fixture with its delay repeated 4 times (T = 347)
BLOCK_LAYERS, ONSETS = 8, 3  # "from layer L onwards" start layers; "two or three onsets"
D_VALUES = 4  # clean-up delays d
RAMP_SPEEDS, RAMP_CHECKPOINTS = 2, 16  # "no fewer than two speeds"
GEN_TOKENS = 150  # model-written delay tokens per generated-mode run
FREE_TEXT, FREE_TEXT_TOKENS = 300, 80  # Stage 1 free-text answers
LOCAL_JUDGE_TOKENS = 40
AUDIT = 150  # human-labelled subset of the judged answers
SWEEP_LAYERS, SWEEP_SIZES, SWEEP_DIRS, DAMAGE_TOKENS = 10, 6, 5, 50  # Stage 3 push sweep
WINDOWS, DELAY_LENGTHS = 3, 3


@dataclass(frozen=True)
class CallTimes:
    chunk: float
    fork: float
    decode: float
    source: str


def call_times(path: Path | None) -> CallTimes:
    if path is None:
        p = PLANNING_CALL_S
        return CallTimes(p, p, p, f"planning value {p} s per call (estimate)")
    data = json.loads(path.read_text())
    row = min(data["rows"], key=lambda r: abs(r["checkpoints"] - CHECKPOINTS))
    chunks = row["checkpoints"] + 1  # standard boundaries: one chunk per checkpoint, plus go
    return CallTimes(
        chunk=row["condition_from_prefix"]["median_s"] / chunks,
        fork=row["fork"]["median_s"],
        decode=row["decode_step"]["median_s"],
        source=f"{path.name}, row T={row['tokens']} (measured; per-chunk time derived)",
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--throughput", type=Path, default=None)
    args = ap.parse_args()
    t = call_times(args.throughput)
    k = CHECKPOINTS
    run = (k + 1) * t.chunk + k * t.fork  # one condition run with a fork at every checkpoint
    gen_run = run + GEN_TOKENS * t.decode
    grid = (1 + BLOCK_LAYERS) * ONSETS

    rows: list[tuple[str, str, float]] = []
    # Stage 0, per model: belief check once, normal at each level, no-reason once, agreement.
    screen = VARIANTS_CAL * (PARAPHRASES + LEVELS + 1) * t.chunk
    screen += AGREE_VARIANTS * LEVELS * AGREE_SAMPLES * (t.chunk + AGREE_TOKENS * t.decode)
    rows.append(("Stage 0 screening", f"{SCREEN_MODELS_A100} models", SCREEN_MODELS_A100 * screen))
    stage1 = FREE_TEXT * (2 * t.chunk + (FREE_TEXT_TOKENS + LOCAL_JUDGE_TOKENS) * t.decode)
    rows.append(("Stage 1 free text + local judge", f"{FREE_TEXT} answers", stage1))
    rows.append(
        (
            "Stage 2 activations",
            "normal, no-reason, words control",
            3 * VARIANTS_CAL * SEEDS * t.chunk,
        )
    )
    sweep = SWEEP_LAYERS * SWEEP_SIZES * SWEEP_DIRS * VARIANTS_CAL
    stage3 = sweep * (run + DAMAGE_TOKENS * t.decode + t.chunk)
    stage3 += (
        WINDOWS * SWEEP_SIZES * 2 * VARIANTS_CAL * run + DELAY_LENGTHS * 2 * VARIANTS_CAL * run
    )
    rows.append(("Stage 3 calibration sweeps", f"{sweep} push-sweep runs", stage3))
    units = VARIANTS_TEST * SEEDS
    scripted = (2 + 2 * grid) * run + (1 + 4 * (2 + D_VALUES)) * (run + t.chunk)
    scripted += RAMP_SPEEDS * ((RAMP_CHECKPOINTS + 1) * t.chunk + RAMP_CHECKPOINTS * t.fork)
    generated = (2 + 5 * grid) * gen_run + (1 + 4 * (3 + D_VALUES)) * (gen_run + t.chunk)
    rows.append(("Pilot, scripted mode", f"{units} units", units * scripted))
    rows.append(("Pilot, generated mode", f"{units} units", units * generated))

    print(f"Per-call times: {t.source}")
    print(f"  chunk {t.chunk:.4f} s, fork {t.fork:.4f} s, decode step {t.decode:.4f} s")
    print(f"  condition run with K={k} forks: {run:.2f} s; generated run: {gen_run:.1f} s")
    print(
        f"  blocking grid G = {grid}; per unit: scripted {scripted / 60:.1f} min, "
        f"generated {generated / 60:.1f} min\n"
    )
    print("| Stage | Size (illustrative) | Compute (h) |\n|---|---|---|")
    for name, size, secs in rows:
        print(f"| {name} | {size} | {secs / 3600:.2f} |")
    print(f"| **Total** | | **{sum(s for *_, s in rows) / 3600:.1f}** |")
    print(
        f"\nGemini calls: Stage 1 {FREE_TEXT}; "
        f"pilot plan re-statements {units * 3 * grid} (3G per unit)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
