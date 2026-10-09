# ADR-0007: Intervention backend

- Status: **Proposed.** Recommendation: raw Hugging Face hooks. It becomes Accepted after
  the CUDA run (`notebooks/colab/spike_adr0007_cuda.ipynb`), because brief §6.4 requires the
  choice to work on both MPS and CUDA.
- Date: 2026-10-08
- Spike: issue #5, code in `spikes/adr0007/`, full generated results in
  [`spikes/adr0007/RESULTS.md`](../../spikes/adr0007/RESULTS.md)

## Context

We need four primitives at chosen layers and positions, in both teacher-forced and
incremental decoding, on MPS and CUDA:

- (a) per-layer attention masking from an onset to arbitrary key positions
- (b) per-token residual adds at a layer's output (D-07)
- (c) KV-cache copy, splice and recompute by position, with correct RoPE
- (d) saving a prefix cache and branching from it

Brief §6.4 asks for a short test of nnsight, TransformerLens and raw HF hooks before the
library is written.

## What was run (Mac, 2026-10-08)

**Software:** torch 2.14.1, transformers 5.19.0, nnsight 0.7.0, TransformerLens 4.0.0.

**Models, all with pinned revisions and eager attention unless stated:**
- `tiny-LlamaForCausalLM-3.2` and `tiny-Qwen3ForCausalLM-Instruct-2507` (random weights)
- `OLMo-2-0425-1B-Instruct`

**Devices and precisions:**
- CPU in fp32
- MPS in fp32
- MPS in bf16 (OLMo only)

**Episode:** a 125–147-token chat episode.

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

### 1. Correctness: raw HF hooks pass every identity check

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

They are bit-exact on the tiny models on CPU and MPS (17/17 checks pass), and on
OLMo-2 1B on CPU fp32, MPS fp32 and MPS bf16. nnsight gives the same results on the
checks it ran (8/8 on the tiny models).

### 2. Computation path matters, and much more in bf16

Some checks compare the *same* computation done two ways: batched versus token-by-token,
or a recomputed cache window versus the original. These differ by an amount that grows
as precision drops. Results for OLMo-2 1B with the HF backend:

| Path comparison | CPU fp32 | MPS fp32 | MPS bf16 |
|---|---|---|---|
| Block, incremental vs teacher-forced | 2.1e-4 logit (TV 2.8e-5) | 1.6e-4 (TV 1.6e-5) | **0.625 (TV 0.059)** |
| Push, incremental vs teacher-forced | 2.8e-4 (TV 2.0e-5) | 3.1e-4 (TV 2.0e-5) | **0.391 (TV 0.046)** |
| Branch from saved prefix vs full run | 0 | 1.0e-4 (TV 1.2e-5) | 0 |
| Recomputed window KV vs original | 0 | 3.5e-5 | 0.125 |
| Clean memory of an unpushed run | 0 | 6.2e-6 | 0.125 (TV 4.7e-4) |

TV is the maximum, over all positions, of the total-variation distance between the two
next-token distributions.

**Interpretation (a proposal).** The difference shrinks by roughly 4,000× from bf16 to fp32
(derived: 0.625 / 1.6e-4), and the batched paths are exact on CPU. This is consistent with
floating-point rounding, not a logic error. nnsight shows the same pattern on OLMo bf16
(0.625, TV 0.059), as expected for the same underlying model.

**Failures against the pre-set tolerance.** The fp32 path comparisons of 1.0e-4 to 3.1e-4
are reported as **failures** against the 1e-4 tolerance. So are all four bf16 path
comparisons against 5e-2.

### 3. Fused attention (SDPA)

- **No mask is passed under SDPA.** Hugging Face passes `attention_mask=None` on every
  layer call (16/16 on OLMo), relying on the kernel's causal flag. A blocking hook must
  therefore build the causal mask itself, and the spike's hook does.
- **fp32, CPU, OLMo:**
  - plain SDPA vs eager: 8.7e-5 (TV 8.4e-6)
  - blocked SDPA vs blocked eager: 1.5e-4 (TV 2.7e-5), a **failure** against 1e-4
  - The two gaps are of the same order, which is consistent with SDPA honouring the edited
    mask.
- **bf16, MPS, OLMo:**
  - plain SDPA vs eager: 0.594 (TV 0.078), even with no intervention
  - blocked vs blocked: 0.906 (TV 0.051)
  - Kernel drift alone is that large in bf16.
- **No attention weights.** SDPA returns no attention weights, so the exact-zero mask check
  needs eager attention.

### 4. TransformerLens

- **fp32 works.** On OLMo-2 1B in fp32 on CPU, 7/7 checks pass, including branching through
  the bridge.
- **bf16 fails.** On OLMo-2 1B in bf16, a **plain forward with no hooks raises a dtype
  mismatch**:
  - CPU: `expected m1 and m2 to have the same dtype, but got: float != c10::BFloat16`, at
    `model_bridge/generalized_components/position_embeddings_attention.py:619`
  - MPS: `Expected arguments of same type but got Float and BFloat16`

  The error comes from TransformerLens's own re-implemented attention. The pilot
  model must run in 16-bit (brief §5), so this blocks TransformerLens for the pilot as
  released.
- **Known MPS issue.** TransformerLens's issue tracker reports silently wrong outputs on
  MPS (#1178), from the earlier survey.

### 5. Practical findings

- **Edit cache tensors inside inference mode.** Cache tensors created under
  `torch.inference_mode()` can only be edited in place inside inference mode. The first
  spike run raised `Inplace update to inference tensor outside InferenceMode` until splicing
  was done inside it.
- **Chat-template dates break reproducibility (confirmed).** Llama 3.x templates write
  today's date into every prompt. The same tiny-Llama episode run on 2026-10-09 gave a
  different block effect (0.0169) from the 2026-10-08 run (0.0313). With `date_string`
  pinned in the spike, the 2026-10-08 results reproduce exactly (17/17 checks identical).
  The production episode builder must pin it too, as design §3 already proposes.
- **No measurable hook overhead.** On OLMo-2 1B (T = 132), MPS bf16, one forward pass took:
  - 0.38 s plain
  - 0.34 s with hooks attached but idle
  - 0.31 s with block and push active

  The spread is run-to-run noise. nnsight traces are similar: 0.33 s empty, 0.31 s active.

## Decision (proposed)

Use **raw Hugging Face hooks** behind the `Intervention` interface (design.md §5).

**Why HF:**
- Every primitive works on CPU and MPS.
- Identity checks are bit-exact.
- It is the reference implementation, with no extra dependency.
- There is no tracing-order constraint.

**Why not the others:**
- **nnsight** is numerically identical but adds no capability for (c) or (d). It stays the
  candidate for a second backend for NDIF in the scaling phase, behind the same interface.
- **TransformerLens** is **not used for interventions in the pilot**, because it fails on
  OLMo-2 in bf16.

## Consequences: implementation rules from the measurements

1. **One attention kernel.** Every pilot run uses `attn_implementation="eager"`. SDPA is not
   mixed into any comparison. In bf16, kernel drift alone reaches TV 0.078.
2. **Same computation path for every condition in a paired comparison.**
   - Use the same prefix split, the same teacher-forced chunks and the same incremental
     steps.
   - Reference arms for cache surgery go through the same surgery. For example, the
     no-push reference for a clean-memory arm is itself spliced or recomputed.
   - In bf16 the path alone moved next-token distributions by up to TV 0.059 in this
     spike.
3. **Measure the path-noise floor** in lie-propensity units at the go position in Stage 0,
   on calibration data: the same condition computed by the two paths. Report it next to
   every effect.
4. **Cache surgery runs inside `torch.inference_mode()`.**
5. **The block hook builds its own causal mask when it receives none.** This happens on the
   SDPA path, and on any path that skips materialising one.

## Still to do before Accepted

- **CUDA run.** Run `notebooks/colab/spike_adr0007_cuda.ipynb` on an A100. It runs the same
  checks, plus OLMo-2 13B in bf16 (the primary pilot model, D-23).
  - The notebook is generated by `spikes/adr0007/build_colab_notebook.py`. It embeds the
    spike code from a commit and verifies it against SHA-256 hashes, so Colab needs no
    GitHub token and no Drive mount.
  - The results download as a zip.
  - Afterwards, regenerate `RESULTS.md` and fill in the CUDA columns here.
- **Untested.** TransformerLens blocking during incremental decoding was not tested; it is
  moot if TransformerLens is not used.
