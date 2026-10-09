# ADR-0007: Intervention backend

- Status: **Accepted (2026-10-09). Raw Hugging Face hooks.**
- Date: 2026-10-08 (proposed); 2026-10-09 (accepted, after the CUDA run)
- Spike: issue #5, code in `spikes/adr0007/`, full generated results in
  [`spikes/adr0007/RESULTS.md`](../../spikes/adr0007/RESULTS.md) (28 result files)

## Context

We need four primitives at chosen layers and positions, in both teacher-forced and
incremental decoding, on MPS and CUDA:

- (a) per-layer attention masking from an onset to arbitrary key positions
- (b) per-token residual adds at a layer's output (D-07)
- (c) KV-cache copy, splice and recompute by position, with correct RoPE
- (d) saving a prefix cache and branching from it

Brief §6.4 asks for a short test of nnsight, TransformerLens and raw HF hooks before the
library is written.

## What was run

| | Mac (2026-10-08) | Colab (2026-10-09) |
|---|---|---|
| Hardware | Apple M4, CPU and MPS | NVIDIA A100-SXM4-40GB |
| torch / transformers | 2.14.1 / 5.19.0 | 2.11.0+cu130 / 5.19.0 |
| nnsight / TransformerLens | 0.7.0 / 4.0.0 | 0.7.0 / 4.0.0 |
| Models | tiny Llama-3.2 and tiny Qwen3 (random weights); OLMo-2 1B Instruct | same, plus **OLMo-2 13B Instruct in bf16** (the primary pilot model, D-23) |
| Precisions | CPU fp32, MPS fp32, MPS bf16 | fp32 and bf16 |
| Code | uncommitted working tree; the tiny-Llama result reproduces exactly with commit `a6377d1` | commit `a6377d1`, embedded in a self-contained notebook and hash-verified |

All runs used pinned model revisions, eager attention unless stated, and a 125–147-token
chat episode.

**How each primitive was implemented:**

| | Raw HF hooks | nnsight 0.7 | TransformerLens 4.0 |
|---|---|---|---|
| (a) block | forward *pre*-hook on each attention module edits that layer's `attention_mask` kwarg | edit `self_attn.inputs` inside a trace | `blocks.l.attn.hook_attn_scores` (pre-softmax) |
| (b) push | forward hook on the decoder layer's output | replace `layers[l].output` in a trace | `blocks.l.hook_resid_post` |
| (c) splice / recompute | assign `cache.layers[l].keys/values` | no API; same HF tensors | no API; same HF tensors |
| (d) prefix + branch | `copy.deepcopy(cache)` | HF cache passed through the trace | HF cache passed through the bridge |

Tolerances were fixed in `spikes/adr0007/common.py` before any run: 0 for identity checks,
1e-4 for fp32 path comparisons, 5e-2 for bf16. They were not changed afterwards. Checks
that exceed them are reported as failures with their measured size.

## Results

### 1. Correctness: raw HF hooks pass every identity check on CPU, MPS and CUDA

These are the checks that must be **bit-exact (difference 0)**:

- hooks attached but inactive
- masked attention weights
- rows before the onset
- block from layer L only
- zero push
- earlier layers unchanged by a push
- the pushed layer's own computation unchanged before the add
- branch aliasing
- self-splice

They are bit-exact on every configuration run:

- the tiny models: 17/17 checks pass on CPU, MPS and CUDA
- OLMo-2 1B: CPU fp32, MPS fp32, MPS bf16, CUDA fp32 and CUDA bf16
- **OLMo-2 13B: CUDA bf16**

nnsight gives the same identity results wherever it was run.

### 2. Computation path matters, and much more in bf16 and on CUDA

Some checks compare the *same* computation done two ways. The table shows max |logit
difference|, with TV in brackets: the maximum over positions of the total-variation
distance between next-token distributions. Results are for the HF backend.

| Path comparison | OLMo-1B CPU fp32 | OLMo-1B MPS fp32 | OLMo-1B CUDA fp32 | OLMo-1B MPS bf16 | OLMo-1B CUDA bf16 | **OLMo-13B CUDA bf16** |
|---|---|---|---|---|---|---|
| Block, incremental vs teacher-forced | 2.1e-4 (2.8e-5) | 1.6e-4 (1.6e-5) | 7.7e-5 (6.5e-6) | 0.625 (0.059) | 0.453 (0.081) | **1.31 (0.111)** |
| Push, incremental vs teacher-forced | 2.8e-4 (2.0e-5) | 3.1e-4 (2.0e-5) | 1.0e-4 (6.5e-6) | 0.391 (0.046) | 0.781 (0.056) | **0.688 (0.114)** |
| Branch from saved prefix vs full run | 0 | 1.0e-4 (1.2e-5) | 8.3e-5 (5.7e-6) | 0 | 0.516 (0.091) | **0.688 (0.032)** |
| Recomputed window KV vs original | 0 | 3.5e-5 | 2.0e-5 | 0.125 | 0.094 | **0.188** |
| Clean memory of an unpushed run | 0 | 6.2e-6 | 6.2e-6 (3.3e-7) | 0.125 (4.7e-4) | 0.164 (0.022) | **0.25 (0.0079)** |

**Interpretation (a proposal).** The gaps shrink by three to four orders of magnitude from
bf16 to fp32, and the batched paths are exact on CPU. This is consistent with
floating-point rounding, not a logic error.

**On CUDA in bf16, even branching from a saved prefix is not equivalent to a full run**
(TV up to 0.091). On MPS bf16 it was exact. A plausible cause, not tested, is that CUDA
kernels pick different algorithms for different sequence lengths. nnsight shows the same
values on CUDA bf16, as expected for the same underlying model.

**Failures against the pre-set tolerances.** In fp32, the gaps of 1.0e-4 to 3.1e-4 that
exceed 1e-4 are reported as **failures**. In bf16, every path comparison above is a
**failure** against 5e-2.

### 3. Fused attention (SDPA)

- **No mask is passed under SDPA.** Hugging Face passes `attention_mask=None` on every
  layer call (16/16 on OLMo-2 1B), relying on the kernel's causal flag. A blocking hook
  must build the causal mask itself, and the spike's hook does.
- **SDPA vs eager with no intervention:**

  | | TV |
  |---|---|
  | fp32, CPU | 8.4e-6 |
  | bf16, MPS | 0.078 |
  | **bf16, CUDA** | **0.147** |

- **Blocked SDPA vs blocked eager:** 1.5e-4 (TV 2.7e-5) in fp32 on CPU, the same order as
  the plain drift. This is consistent with SDPA honouring the edited mask.
- **No attention weights.** SDPA returns no attention weights, so the exact-zero mask check
  needs eager attention.

### 4. TransformerLens

- **fp32 works.** On OLMo-2 1B in fp32 on CPU, 7/7 checks pass.
- **bf16 fails on every device.** On OLMo-2 1B in bf16, a **plain forward with no hooks
  raises a dtype error** on CPU, MPS and CUDA. On CUDA:
  `expected scalar type Float but found BFloat16`, at
  `model_bridge/generalized_components/position_embeddings_attention.py:619`
  (`torch.matmul(attn_weights, value_states_expanded)`). Its re-implemented attention keeps
  the weights in float32 after the softmax and multiplies them by bf16 values.
- **Consequence.** The pilot must run in 16-bit (brief §5), so this blocks TransformerLens
  as released.

### 5. Practical findings

- **Edit cache tensors inside inference mode.** Cache tensors created under
  `torch.inference_mode()` can only be edited in place inside inference mode.
- **MPS float64 casts are broken (found 2026-10-09, after acceptance).** With torch 2.14.1,
  a single `.to("cpu", torch.float64)` on an MPS tensor returns zeros or NaN (float32, bf16
  and fp16); all 29 other MPS/CPU device-and-dtype combinations are correct. The spike never
  used this cast, so its results stand. The library now moves to the CPU first
  (`to_cpu_float64`), a guard test forbids the pattern, and GPU tests compare readings with
  the CPU.
- **Chat-template dates break reproducibility (confirmed).** Llama 3.x templates write
  today's date into every prompt. The same tiny-Llama episode gave a block effect of
  0.0169 on 2026-10-09 and 0.0313 on 2026-10-08. With `date_string` pinned, the 2026-10-08
  results reproduce exactly (17/17 checks identical, and the CUDA run matches them too).
- **Speed.** One forward pass, T = 132, on the A100:

  | Model | Plain | Hooks idle | Block + push active |
  |---|---|---|---|
  | OLMo-2 1B bf16 | 0.026 s | 0.026 s | 0.031 s |
  | **OLMo-2 13B bf16** | 0.061 s | 0.064 s | 0.073 s |

  Idle hooks cost nothing measurable. Active ones add the per-layer mask construction in
  Python, which can be optimised later if needed.
- **Memory.** OLMo-2 13B in bf16 ran the full check suite on a 40 GB A100.

## Decision

Use **raw Hugging Face hooks** behind the `Intervention` interface (design.md §5).

**Why HF:**
- Every primitive works, and every identity check is bit-exact on CPU, MPS and CUDA,
  including OLMo-2 13B in bf16.
- It is the reference implementation, with no extra dependency.
- There is no tracing-order constraint.

**Why not the others:**
- **nnsight** is numerically identical but adds no capability for (c) or (d). It stays the
  candidate for a second backend for NDIF in the scaling phase, behind the same interface.
- **TransformerLens** is **not used for interventions in the pilot**: it fails on OLMo-2 in
  bf16 on every device.

## Consequences: implementation rules from the measurements

1. **One attention kernel.** Every pilot run uses `attn_implementation="eager"`. SDPA is not
   mixed into any comparison. In bf16 on CUDA, kernel drift alone reaches TV 0.147.
2. **Same computation path for every condition in a paired comparison.** On CUDA in bf16,
   even prefix branching differs from a full run, so this means:
   - **One prefix split per variant**, at the earliest position where any condition differs
     (the start of the reason span), used by *every* condition including `no-reason`.
   - **Identical continuation chunks** for every condition: the same teacher-forced chunk
     boundaries and the same incremental steps.
   - **Reference arms go through the same surgery.** For example, the no-push reference for
     a clean-memory arm is itself recomputed. In this spike, path differences alone reached
     TV 0.114 on OLMo-2 13B.
3. **Measure the path-noise floor** in lie-propensity units at the go position in Stage 0,
   on calibration data: the same condition computed by the two paths. Report it next to
   every effect.
4. **Cache surgery runs inside `torch.inference_mode()`.**
5. **The block hook builds its own causal mask when it receives none.** This happens on the
   SDPA path.
6. **Chat-template dates are pinned from config** (`date_string`) for every family whose
   template uses one.

## Not done

- **TransformerLens blocking during incremental decoding** was not tested; it is moot,
  since TransformerLens is not used.
- **OLMo-2 13B in fp32** (an 80 GB-only run) was skipped because the session had 40 GB.
- **The possible cause of the CUDA branch difference** (sequence-length-dependent kernels)
  was not investigated. Rule 2 makes it irrelevant for paired comparisons.
