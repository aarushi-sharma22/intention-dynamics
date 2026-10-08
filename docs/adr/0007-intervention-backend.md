# ADR-0007: Intervention backend

- Status: **Proposed. To be decided by the M1 spike (issue `m1-spike`).**
- Date: 2026-10-08

## Context
We need four primitives at chosen layers and positions, in teacher-forced and incremental
decoding, on MPS and CUDA:

- (a) per-layer attention masking from an onset to arbitrary key positions
- (b) per-token residual adds
- (c) KV-cache copy, splice and recompute by position with correct RoPE
- (d) saving a prefix cache and branching from it

Brief §6.4 asks for a short test of nnsight, TransformerLens and raw Hugging Face hooks
before writing the library.

## Evidence so far

From docs, source and PyPI on 2026-10-08. Nothing has been run yet.

| | Raw HF transformers 5.19.0 | nnsight 0.7.0 (0.8.0rc1 is a rewrite) | TransformerLens 4.0.0 |
|---|---|---|---|
| (a) per-layer mask | Custom function via `AttentionInterface`, which receives `module.layer_idx`. A matching `AttentionMaskInterface` entry must also be registered, or the causal mask is silently dropped. | Edit the mask passed into `attention_interface_0` through `.source` | `hook_attn_scores` (pre-softmax) set to −∞ |
| (b) residual add | Forward pre-hook on the decoder layer | `.input` / `.output` edits | `hook_resid_pre` |
| (c) splice / recompute | Direct tensor assignment on `cache.layers[i].keys/values`. Keys are post-RoPE; `position_ids` sets RoPE; no splice API. | No KV-cache API; same HF tensors underneath | Uses the HF cache object, so the same as HF |
| (d) prefix + branch | Documented `copy.deepcopy(prompt_cache)` recipe | Branching UNVERIFIED | Branching UNVERIFIED |
| MPS | MPS fallbacks in source; no open mask bug found | UNVERIFIED | Not auto-selected; issue #1178 reports silently wrong outputs on MPS |
| Families | Reference implementation for all | Anything that loads in HF | Registry marks Olmo-3-7B-Instruct as **failed** |
| Remote (NDIF) | No | Yes, but custom attention functions would not reach the hosted model (inferred, unverified). NDIF stays on 0.7. | No |

## Leaning (to be tested, not decided)
Build on **raw HF** behind a small backend interface (`Intervention` protocol, design.md
§5):

- custom attention function plus mask function for (a)
- forward pre-hooks for (b)
- direct cache tensor surgery for (c) and (d)

**Why HF:** it is the reference numerics, and it covers all four primitives without a
second abstraction. TransformerLens's MPS warnings and nnsight's missing cache API both
count against them here.

**NDIF later:** an nnsight backend can be added behind the same interface, expressing
block and push as trace edits. Cache surgery remotely is an open question for the scaling
path.

## Spike plan (time-boxed, about 2 days)
For each option, on the tiny model and on OLMo-2 1B, on CPU, MPS and (Colab) CUDA:

1. Implement (a)–(d) minimally.
2. Run the brief §6.4 identity tests.
3. Measure the logit difference from the plain HF forward pass.
4. Check SDPA and flash behaviour with custom masks.
5. Record time per forward pass.

Fill in a results table here, then mark the ADR Accepted.
