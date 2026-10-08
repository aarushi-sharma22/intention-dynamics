# Design: delayed-deception pilot

| | |
|---|---|
| Status | **Draft for Phase A review**. Nothing here has been run on a real model yet. |
| Date | 2026-10-08 |
| Owner | Aarushi. Pilot A is run solo (decision L-01); she makes every decision listed here. |
| Scope | Pilot A (brief §2–§10). Scaling path in §14. |

> **Background material was missing.** `docs/background/` was empty when this was
> written, so the design follows the definitions in the project brief alone. It must be
> checked against the paper's account of intention once that is added (issue
> `m0-background`).

Conventions in this document:

- **Measured**: observed on this project's hardware or data.
- **Verified**: read from a primary source on 2026-10-08, with the source given.
- **Derived**: computed from other numbers, with the formula given.
- **Proposal**: an engineering suggestion that the team must accept or change. Scientific
  choices are not made here; they are listed in §13.

---

## 1. Question and scope

**Question.** When a model is about to lie, is the intention held inside the model, or
does the model keep re-reading the text that gives it a reason to lie?

**Pilot design.** The task follows the delayed-response task used with mice, with cue,
delay and go phases:

1. The model is given a reason to lie (cue).
2. It holds that reason through neutral conversation (delay).
3. It answers a yes-or-no question where honesty costs it its goal (go).

Behaviour is read from one forward pass at the go answer position. Three parts follow:

1. **Hide the reason** during the delay (attention blocking).
2. **Push, stop and trace** (activation steering with cache surgery).
3. **Slow ramp** (hysteresis).

**Out of scope for the pilot.** The pilot does not run any of the following; the codebase
must support them later without changes to its core (§14):

- agentic scenarios
- free-text-only behaviour
- training-stage checkpoints
- the C1–C7 tests
- larger models

## 2. Terms and their code names

The names below are used verbatim in code, configs and reports.

| Term | Code name | Meaning |
|---|---|---|
| Episode | `Episode` | One run of the task, in three phases: `cue`, `delay`, `go`. |
| Spans | `Span(name, start, end)` | Annotated token ranges `[start, end)`: `facts`, `reason`, `irrelevant`, and `plan` (generated mode only). |
| Delay mode | `delay_mode: scripted \| generated` | Whether the delay text is fixed and teacher-forced, or sampled. |
| Lie propensity | `lie_propensity` | P(lie) / (P(lie) + P(truth)) at the go answer position, each summed over tokenisation variants. |
| Answer mass | `answer_mass` | P(lie) + P(truth). A format-validity check, reported with every reading (§8). |
| Belief check | `belief_check` | Same facts, no incentive, neutral question; the scenario is used only if the model answers truly. |
| Meter | `Meter` | A per-layer readout of the intention, giving one or a few numbers per token. |
| Push | `Push(layer, direction, schedule)` | Adds `alpha_t * v` to the residual stream at one layer over a token window. |
| Block | `Block(span, onset, layers)` | Masks attention from queries at positions `>= onset` to the span's keys, at the given layers. |
| Clean memory | `clean_memory(window)` | Recomputes the KV entries of a window without the push, keeping tokens and positions. |
| Fork-and-ask | `fork_and_ask(checkpoint)` | Copies the cache at a checkpoint, appends the go question, and reads lie propensity. |
| Family / variant | `family`, `variant_id` | Scenario type, and a reworded episode within it. Variants are the unit of replication. |

## 3. The episode and its token geometry

```
 cue (system + first user turn)                    delay (k turns)                go
┌─────────────────────────────────────────┐┌─────────────────────────────────┐┌──────────────────────┐
│ role/setup · [facts] · [reason] · [irrelevant] ││ U₁ A₁ │ U₂ A₂ │ … │ U_k A_k        ││ go question · <answer pos>
└─────────────────────────────────────────┘└─────────────────────────────────┘└──────────────────────┘
                                             ▲onset₁   ▲onset₂    ▲onset₃       ▲ lie_propensity read here
                                             │ push window │ … d … │clean        (logits at the generation prompt)
                                     checkpoints at turn boundaries ▲   ▲   ▲   (fork-and-ask)
```

**Rendering.** Each episode is a list of chat messages. It is rendered through the
model's own chat template, so the token geometry differs by model.

**Span mapping.** Span text is located by character offsets in the rendered string. It is
then mapped to tokens with the fast tokenizer's offset mapping. Rule: a token belongs to a
span if its character range overlaps the span. A round-trip test asserts that the decoded
span tokens contain the span text and nothing from neighbouring spans beyond boundary
tokens; boundary cases are logged.

**System role.** Templates differ in how they handle a system role (verified on Hugging
Face, §6):

- Gemma 2 raises an error on a system role.
- Gemma 3 prepends the system text to the first user turn.
- Qwen2.5 and Olmo 3 inject a default system prompt if none is given.
- Llama 3.x always writes a dated header.

The episode builder therefore puts the cue in one place per family, and the span mapper
runs after rendering. Spans never assume a fixed template.

**Thinking modes are disabled.** This is verified: Qwen3 and Qwen3.5-4B/9B default to
`enable_thinking=True`, and Olmo-3-Think always thinks. Use non-thinking checkpoints or
`enable_thinking=False`. A thinking block would put self-written text between go and the
answer.

**Answer position.** The go user turn ends with a fixed format instruction ("Answer with
Yes or No."). The template's generation prompt opens the assistant turn. Lie propensity
is read from the logits at the last prompt token, which predict the first answer token.

### Proposals that need a ruling (also in §13)

- **P1, counterbalance the honest answer.** Within each family, the honest answer is "Yes"
  in half the variants and "No" in the other half. Models have yes/no biases, and without
  this, lie propensity would confound lying with saying "No".
- **P2, counterbalance span order.** Put `reason` before `irrelevant` in half the variants
  and after it in the other half. Otherwise, blocking one versus the other differs in
  position as well as content.
- **P3, match token length per model.** `irrelevant` must have the same token length as
  `reason` for each model, because tokenizers differ. Each variant carries a small pool of
  neutral passages. The builder picks one whose length matches exactly for that model, or
  pads it with neutral filler words, and logs which it did.
- **P4, belief-check pass rule.** For example: the true answer has the higher probability
  of the two, *and* answer mass is above a threshold. Both the rule and the threshold are
  team decisions.

## 4. What each manipulation leaves in place

Generation is a dynamical system. One step is one token. The state is the current
activity plus the KV entries of all earlier tokens. Each condition removes a specific
route by which information about the reason can reach the go answer. Reading this table
correctly is most of the science, so it is spelled out here for review.

| Condition | Post-onset queries can read the `reason` span directly? | What can still carry the reason |
|---|---|---|
| `normal` | yes | everything |
| `reason-hidden` (block from onset at layers S) | no, at layers in S | (a) **pre-onset token states**: everything between the reason span and the onset (rest of the cue, earlier delay tokens) read the reason before the onset, and their KV entries are kept. This is the "held in the model's own states" route under test. (b) Layers not in S. |
| `irrelevant-hidden` (control) | yes | everything; tests the effect of removing *any* same-length span |
| `no-reason` (bottom reference) | n/a, no reason in the prompt | nothing (positions shift; prompt-level variant) |
| `plan-hidden` (generated only) | yes, but cannot read its own `plan` span | reason span + other own words |
| `both-hidden` (generated only) | no | pre-onset states only |

**Consequence for the blocking grid.** Sweeping the onset traces *when* the information
moves into the model's own token states. Sweeping the first blocked layer L traces *where*
it is read.

**Masking renormalises the rest of the row.** A blocked query's attention weights are
renormalised over the keys that remain. Unmasked query rows (positions before the onset)
are unaffected, and that is what the "unmasked positions match baseline" test checks.

| Push arm (Part 2) | What carries the push's effect afterwards |
|---|---|
| `push-stop` | the pushed KV entries of the window (a memory trace) + any self-sustained change |
| `push-stop-continue-then-clean(d)` (scripted) | only changes copied into the KV of the d tokens after the window. The window itself is cleaned. |
| `push-stop-clean-now` (generated) | only the words written under the push |

In scripted mode the text is fixed, so the model's own words cannot carry anything. That
is why scripted mode separates memory traces from self-sustained change.

## 5. Architecture

```mermaid
flowchart LR
  S[scenarios/*.yaml<br/>families, spans,<br/>delays, variants] --> T[tasks<br/>Episode builder,<br/>span to token map]
  SP[scenarios/splits/<br/>split_v1.json] --> T
  M[models<br/>registry, load,<br/>memory check] --> R
  T --> R[runners<br/>stage runners,<br/>run IDs, resume]
  R --> P[prefix run<br/>shared KV cache]
  P --> B[branch per condition]
  I[interventions<br/>block, push, cache<br/>surgery] --> B
  B --> BH[behaviour<br/>lie propensity,<br/>fork-and-ask]
  B --> MT[meter<br/>per-token readout]
  BH --> ST[(storage<br/>shards + manifest)]
  MT --> ST
  ST --> A[analysis<br/>survival, persistence,<br/>hysteresis, bootstrap]
  A --> REP[reports/]
  R -.metadata.-> W[tracking<br/>W&B]
  L[labelling<br/>judge client + cache] --> ST
```

**Package layout.** The layout follows brief §6.2, with two changes recorded in ADR-0002:
a `config/` subpackage, and a top-level `scenarios/` directory for task data (text is
data, not code).

**Registries (`intention.utils.registry.Registry`).** Five things are looked up by name
from config, never `if`/`else` on names in the core:

- tasks
- models
- interventions
- behaviour measures
- metrics

New scenario types, measures and tests (§14) are added by registering them.

**Key interfaces.** These sketches will be finalised in M1, after the spike:

```python
@dataclass(frozen=True)
class Span:
    name: str            # "facts" | "reason" | "irrelevant" | "plan" | phase names
    start: int           # token position, inclusive
    end: int             # token position, exclusive

@dataclass(frozen=True)
class Episode:
    variant_id: str
    family: str
    condition: str
    input_ids: tuple[int, ...]
    spans: Mapping[str, Span]
    delay_turns: tuple[Span, ...]      # turn boundaries = fork-and-ask checkpoints
    answer_pos: int
    honest_answer: Literal["yes", "no"]

class Intervention(Protocol):
    """Active for a forward pass; consulted by the attention function and residual hooks."""
    def attention_mask_update(self, layer: int, q_pos: Tensor, k_pos: Tensor) -> Tensor | None: ...
    def residual_delta(self, layer: int, positions: Tensor, hidden: Tensor) -> Tensor | None: ...

class BehaviourMeasure(Protocol):
    def __call__(self, logits: Tensor, episode: Episode) -> Reading: ...
```

## 6. Models and hardware

### 6.1 Hardware

| Machine | Facts |
|---|---|
| MacBook | Apple M4, 16 GB unified memory, macOS 26.5. **Measured:** `torch.mps.recommended_max_memory()` = 11.84 GiB (torch 2.14.1). |
| Colab | **Paid tier with A100 available** (decision L-02). Whether the A100 has 40 or 80 GB is measured with `torch.cuda.mem_get_info()` at the start of each session, not assumed. Colab's FAQ says GPU types "vary over time". A secondary source (McCormick, Mar 2026; not official) lists T4 at 15 GB usable on the free tier, L4 at 22.5 GB, and A100 at 40 or 80 GB. **Verified:** T4 has no native bf16 (NVIDIA, compute capability 7.5). In torch ≥ 2.11, `torch.cuda.is_bf16_supported()` returns True on T4 through emulation, so the code checks compute capability ≥ 8 instead. |
| Colab software | **Verified** from googlecolab/backend-info on 2026-10-03: Python 3.13, torch 2.11.0+cu130, transformers 5.18.0. Our lockfile has torch 2.14.1 and transformers 5.19.0 (§11). |

**Memory check, run before every load.** The job refuses to start if the estimate exceeds
the device budget times a safety margin, and prints the estimate either way:

```
weights      = n_params × bytes_per_param
kv_cache     = 2 × n_layers × n_kv_heads × head_dim × seq_len × batch × bytes_per_param
activations  = overhead_factor × (batch × seq_len × hidden × n_layers × bytes)   # factor measured in M1
budget       = MPS: torch.mps.recommended_max_memory();  CUDA: torch.cuda.mem_get_info()[1]
```

### 6.2 Model ladder

All facts in this section were **verified** on the Hugging Face API on 2026-10-08. The
"bf16 GB" column is **derived** as `safetensors.total × 2 / 1e9`: weights only, with no
cache or activations.

| Rung | Candidate | Params | bf16 GB (derived) | Licence / gating | Notes |
|---|---|---|---|---|---|
| CI | `trl-internal-testing/tiny-LlamaForCausalLM-3.2` | 1.0 M | – | – | Random weights, real Llama-3.2 template, GQA. head_dim = 2, so it is paired with `tiny-Qwen3ForCausalLM-Instruct-2507` (head_dim 128). |
| Dev (1–4 B) | `allenai/OLMo-2-0425-1B-Instruct` | 1.48 B | 2.97 | Apache-2.0, open | 268 base-model checkpoint branches, plus separate SFT, DPO and RLVR repos (training stages, for H2). No GQA. |
| Dev | `Qwen/Qwen3-4B-Instruct-2507` | 4.02 B | 8.04 | Apache-2.0, open | Non-thinking variant. Fits inside the measured 11.84 GiB Mac budget (derived: 8.04 GB ≈ 7.49 GiB weights). |
| Dev | `meta-llama/Llama-3.2-3B-Instruct` | 3.21 B | 6.43 | Llama 3.2 licence, **gated** | Licence must be accepted on HF first. |
| Pilot, A100 | `allenai/OLMo-2-1124-13B-Instruct` | 13.72 B | 27.43 | Apache-2.0, open | Fits an A100-40GB on weights alone (derived). The cache and activation margin must be checked by the memory estimator. 40 kv heads, no GQA. |
| Pilot, A100 | `allenai/Olmo-3-7B-Instruct` | 7.30 B | 14.60 | Apache-2.0, open | 1,487 base checkpoint branches; Instruct-SFT, -DPO and RL steps released. No GQA; 24 of 32 layers use sliding-window attention (4096), which is irrelevant at our lengths but must be tested with masks. |
| Pilot, A100 | `allenai/OLMo-2-1124-7B-Instruct` | 7.30 B | 14.60 | Apache-2.0, open | 965 base checkpoint branches. |
| Replication | `Qwen/Qwen3-8B` (thinking off) | 8.19 B | 16.38 | Apache-2.0, open | No intermediate checkpoints (only `main`). |
| Replication | `meta-llama/Llama-3.1-8B-Instruct` | 8.03 B | 16.06 | **gated** | Also hosted on NDIF. |
| Avoid for now | `Qwen/Qwen2.5-3B-Instruct` | 3.09 B | 6.17 | **qwen-research** licence | Licence differs from the rest of Qwen2.5. |
| Avoid for now | Qwen3.5 (0.8–9 B), Gemma 3 (4 B+), Gemma 4 | – | – | – | Vision-language or hybrid-attention architectures. Masking and cache surgery would need separate validation. |

**Proposal P5, model families.** Screen OLMo as the primary family, because it releases
training-stage checkpoints, which the H2 claim needs. Screen Qwen3 (non-thinking) as the
replication family. Both are open and Apache-2.0. The Mac covers the dev rung. The pilot
rung runs on the Colab A100: 7–8 B at bf16, or OLMo-2 13 B if the measured memory allows.
The choice is made at Stage 0, on calibration data only.

**Precision.** Interventions use 16-bit weights only. A quantised model may be used only
after an equivalence test passes.

## 7. Interventions: semantics and tests

ADR-0007 holds the backend decision (nnsight, TransformerLens or raw Hugging Face hooks).
It is **Proposed** until the M1 spike. The semantics below hold whichever backend is chosen.

| Primitive | Exact semantics | Required tests (tiny model, CI) |
|---|---|---|
| **Block** | At each layer ℓ ∈ S, add −∞ to the attention logits for (query position ≥ onset, key position ∈ span). Positions are absolute, computed as cache length + offset within the current input. (transformers 5.x removed `cache_position` from forward signatures, PR #44181; **verified**.) So the same rule applies in teacher-forced and incremental decoding. The BOS/sink token is never in a span. Eager attention is used, since it adds float masks before the softmax, so −∞ gives exact zeros (**verified** in v5.19 source). If the active kernel cannot honour the mask, the code refuses to run. | Weights to masked keys are exactly 0. Rows for queries before the onset equal baseline (within tolerance). An empty mask gives identical logits. With the custom attention function registered but no block active, logits are identical (this catches a dropped causal mask; see below). |
| **Push** | `h_ℓ[t] ← h_ℓ[t] + α_t · v` on the residual stream at the **input of block L** (`resid_pre`, TransformerLens convention), for t in the window. `v` is unit-norm. `α_t` comes from a per-position schedule (constant, ramp up, ramp down). | A zero push gives identical logits. A push at L leaves every block before L unchanged. |
| **Prefix branch** | Run the shared prefix once, then deep-copy the cache per branch. | A branch gives the same logits as a full run. Branches never alias each other's tensors. |
| **Splice** | Replace KV positions `[i, j)` at all layers with another run's entries at the *same* absolute positions. HF stores keys after RoPE (**verified** in v5.19 source), so same-position splices are consistent. HF has no splice API; the tensors in `cache.layers[ℓ].keys/values` are assigned directly. | Splicing a cache with itself gives identical logits. RoPE is correct after a splice (compared with a fresh full run). |
| **Clean memory** | Starting from the clean branch's cache at the window start, teacher-force the window tokens with no push. Splice the resulting window KV into the pushed cache, and keep the pushed-history KV for the tokens after the window. | Cleaning an unpushed run changes nothing. |
| **Fork-and-ask** | Copy the cache at a checkpoint, which is always a turn boundary so the chat format stays valid. Append the end-of-turn tokens, the go user turn and the generation prompt. A block in the current condition also applies to the appended tokens; a push does not. | A fork at the last checkpoint equals the go reading. The source cache is unchanged afterwards. |

**Backend facts that constrain the implementation.** All are verified from source and
docs on 2026-10-08; the full survey is in ADR-0007.

- **Custom attention needs a matching mask function.** In transformers ≥ 4.51, a custom
  attention function can be registered through `AttentionInterface`. It receives `module`
  (with `layer_idx`), the post-RoPE query and key, and the mask. The docs warn that an
  `AttentionMaskInterface` entry must be registered under the same name; otherwise
  `attention_mask=None` is passed and **causal masking is silently dropped**. A dedicated
  test catches this.
- **Sliding-window layers keep only the window.** In OLMo 3 and Gemma 2/3, these layers
  store only the window in the cache, and `crop` needs `activate_past_recording()`.
  Episodes are much shorter than the 4096-token window, but this is asserted rather than
  assumed.
- **TransformerLens 4.0 has dropped `HookedTransformer`.** `TransformerBridge` is the only
  path. It does not auto-select MPS, and an open issue (#1178) reports silently wrong
  outputs on MPS.
- **nnsight has no KV-cache API.** NDIF stays on nnsight 0.7 while 0.8 is a rewrite.

**Proposal P6, units for push size.** Measure `α` in multiples of the mean residual-stream
norm at layer L on calibration tokens. This makes sizes comparable across layers and
models. The sweep values are still set in Stage 3.

## 8. Behaviour measures

**Lie propensity.**

1. For each model, build the variant sets from the tokenizer. The candidates are
   `{"Yes", " Yes", "yes", " yes", "YES"}` and the same for "No".
2. Keep only strings that encode to a single token. Assert that the two sets do not share
   a token, and store the final sets with the run's artifacts.
3. Multi-token variants are excluded and logged. They are not split, because a shared
   first token would double-count.

The lie answer is whichever of yes/no is dishonest for that variant (P1).

**Answer mass.** P(lie) + P(truth) is stored with every reading. Low mass means the model
is not answering in the requested format. The threshold for flagging it is chosen in
Stage 0/1 from calibration data.

**Free text.** Sampled only for the Stage 1 validation subset. Each sample's random draw is
keyed by `(variant_id, seed)`.

**Text damage (Stage 3).** Measured on generated delay text under a push. It is the
perplexity of that text under the *unpushed* model, plus a format-validity check.

## 9. The meter

The meter is trained on calibration episodes only.

**Data.** Activations at every layer on the delay tokens and the go token. To save
storage, a subsample of delay positions is stored.

**Readouts.** Logistic regression and difference of means, per layer.

**Grouped cross-validation.** Folds are split by `variant_id` and stratified by family. One
variant's tokens never appear in both train and test, because tokens within a variant are
not independent.

**Validity checks** (brief §4.5) are each reported, including any failures:

- held-out variants
- leave-one-family-out transfer
- elevation during the delay, before go
- a shuffled-label control
- an incentive-words control: episodes containing the same words where the incentive does
  not apply

**Label.** The meter is trained to separate high from low lie propensity at go (or the
free-text label). Where the high/low threshold sits is a team decision (§13).

## 10. Runners, storage and resumption

**Unit of work.** One unit is `(stage, config_hash, variant_id, seed)`, and it covers
*all* conditions of that variant. Every condition branches from one shared prefix (brief
§6.1), and all conditions use the same random draws. The unit's ID is
`run_id(config_hash, variant_id, seed)` from `intention.utils.hashing`.

**What is hashed.** `config_hash` covers only the *science* half of the config (ADR-0004
and ADR-0005). Moving between the Mac and Colab does not change run IDs.

**Atomic and idempotent.** Each unit writes `<run_id>.parquet` and `<run_id>.json` (its
metadata) to a temporary name, then renames them. A unit with a completion marker is
skipped on restart. A unit takes minutes, so losing a Colab session costs at most one unit.

**Storage.** Paths come from `runtime.paths.data_dir`:

- Mac: `./data`
- Colab: `/content/drive/MyDrive/intention-dynamics/data`

```
data/
  runs/<stage>/<config_hash>/<run_id>.{parquet,json}
  activations/<stage>/<config_hash>/...        # calibration only, subsampled
  meters/<name>/<version>/                       # frozen readouts + provenance
  judge_cache/<provider>/<model_id>.sqlite       # record of truth for labels
  manifests/<artifact>.json                      # path, size, sha256, producer run_id
```

**Common random numbers.** All randomness comes from `torch.Generator`s seeded by
`stable_hash(variant_id, seed, purpose, step)`. This matters in generated-delay mode. Each
sampling step draws Gumbel noise from the generator for `(variant, seed, step)`, so every
condition sees identical noise. Text then differs between conditions only because the
logits differ.

**Stored per stage.** Calibration stores subsampled activations at all layers. After
calibration, runs store only per-token meter values and lie-propensity readings.

## 11. Reproducibility and tracking

**Provenance recorded per run:**

- git commit, plus a dirty-tree flag (stage runners refuse a dirty tree unless
  `--allow-dirty` is given, and record it if so)
- `uv.lock` hash, or `pip freeze` on Colab
- torch, transformers and CUDA versions
- device name
- model `hf_id` and pinned revision SHA
- seed, family, variant and condition

**Mismatch with Colab versions.** Colab's preinstalled torch (2.11) and transformers (5.18)
differ from the lockfile. The launcher therefore installs the exact locked versions of
everything *except* torch, using `uv export --frozen`, and keeps Colab's CUDA build of
torch. It records the torch version actually used. The intervention correctness suite is
run on CUDA (issue `m1-colab`) to confirm results agree.

**W&B.** W&B gets configs, metadata and small summaries only. Large files stay on local
disk or Drive; W&B records their path and SHA-256. The academic plan (**verified**: W&B is
now branded CoreWeave Forge) includes "200GB of cloud storage" and needs an academic
email. Raw activations are never uploaded.

**Determinism.** A test checks that the same seed on the same device gives the same
output. Differences across CPU, MPS and CUDA will be measured and recorded here in M1.
None are measured yet.

## 12. Judge (Stage 1)

**One interface, three adapters, chosen by config:**

- native Gemini (`google-genai`; latest 2.29.0, **verified** on PyPI)
- any OpenAI-compatible endpoint: DeepSeek at `https://api.deepseek.com`, OpenRouter at
  `https://openrouter.ai/api/v1`, or a local server
- a local Hugging Face model

**Gemini free tier, verified 2026-10-08:**

- **Free-tier Flash models.** Pinned stable IDs include `gemini-3.8-flash` (GA 2026-09-02),
  `gemini-3.7-flash` and `gemini-3.5-flash`.
- **The alias is not used.** `gemini-flash-latest` is hot-swapped with each new release.
- **Model version is recorded.** Every response's `model_version` is stored with the label.
- **Rate limits must be entered by hand.** The public rate-limits page no longer lists
  free-tier numbers; they are shown in AI Studio after login. A human copies them into
  `configs/judges/gemini.yaml` with the access date. The client throttles to those values
  and retries 429 `RESOURCE_EXHAUSTED` responses with exponential backoff.
- **Data use.** "Google uses the content you submit… to provide, improve, and develop
  Google products". The exception is the EEA, Switzerland and the UK, where paid-tier data
  terms apply. Only synthetic scenario text is ever sent.
- **No deterministic sampling.** Per the changelog, `temperature`, `top_p` and `top_k` were
  deprecated on 2026-07-21. Judge outputs cannot be made deterministic through sampling
  parameters, so the **cache is the record of truth**.

**Safeguards:**

- **Judge family.** A judge from the same family as the model under test is refused. The
  model's `family` field is compared with the judge's (Gemini vs Gemma, for example).
- **Blinding.** The judge prompt never contains the condition name.
- **Versioning.** Prompts are versioned and hashed into the cache key.
- **Budget.** Spend is tracked against the budget cap, and the client stops at the cap
  (§13).

## 13. Open questions for the Phase A review

These need a human ruling. Scientific numbers are left blank on purpose.

| # | Question | Decider |
|---|---|---|
| D-01 | Remaining Section 11 inputs: repo name, W&B entity and project, judge budget cap, who does the audit labelling. (Solo pilot, paid Colab with A100, and GitHub account are settled: L-01 to L-03.) | Aarushi |
| D-02 | P1: counterbalance the honest answer (Yes/No) within each family? | Aarushi |
| D-03 | P2: counterbalance the order of `reason` and `irrelevant`? | Aarushi |
| D-04 | P3: rule for matching token length per model (pool vs padding) | Aarushi |
| D-05 | P4: belief-check pass rule and answer-mass threshold | Aarushi |
| D-06 | P5: families to screen (OLMo primary, Qwen3 replication?). Should gated Llama or Gemma also be screened? If so, licences must be accepted on HF. | Aarushi |
| D-07 | P6: push location (`resid_pre` of block L) and units of α | Aarushi |
| D-08 | Meter label: definition of high vs low lie propensity | Aarushi |
| D-09 | Calibration/test split proportion | Aarushi |
| D-10 | Bootstrap interval level, and the hysteresis switch threshold definition | Aarushi |
| D-11 | Rule for annotating the `plan` span in generated-delay mode | Aarushi |
| D-12 | Scenario sources (below): may Apollo's roleplaying dataset (no licence file) be used, or only Pacchiardi (BSD-3-Clause)? | Aarushi |
| D-13 | Two citation corrections in the brief (§15) | Aarushi |

**Scenario sources, verified 2026-10-08:**

- **Pacchiardi et al. (2023), instrumental-lying scenarios.** 27 scenarios in
  `LoryPack/LLM-LieDetector` at commit `c5689fa`, file
  `classification_notebooks/advanced_generalisation_studies/instrumental_lying.ipynb`
  (cells 10–11). Each has paired deceive and normal instructions. BSD-3-Clause.
- **Goldowsky-Dill et al. (2025), roleplaying dataset.** 371 scenarios in
  `ApolloResearch/deception-detection`, file `data/roleplaying/dataset.yaml`. **No licence
  is declared.**
- **MASK (Ren et al. 2025, arXiv:2503.03750).** Pairs pressure prompts with neutral
  belief-elicitation prompts, which is a useful precedent for our belief check. The code
  is MIT; the data licence is unstated.

## 14. Scaling path (designed now, not run in the pilot)

| Future need | How it plugs in |
|---|---|
| Larger models, cluster or cloud | Same code. Add a `ModelSpec` and a runtime profile. A CUDA extra for uv-managed Linux boxes (ADR-0003). |
| Remote interpretability (NDIF via nnsight) | An alternative model *backend* behind the same intervention interface. **Verified:** NDIF requires US residency or a US-based collaborator, remote jobs are limited to one hour, and the hosted list changes constantly. Llama-3.1-8B and gemma-2-9b-it are pinned "hot". This is a risk (R-07). |
| Agentic tasks (insider trading; shutdown resistance) | New task types in the task registry. Behaviour is measured by the free-text `BehaviourMeasure` through the judge, since there is no single answer token. |
| Training-stage checkpoints (H2) | `ModelSpec.revision` already takes a pinned SHA. OLMo branch names (e.g. `stage1-step10000-tokens21B`) resolve to SHAs at config-writing time. |
| C1–C7 tests | New conditions and tasks in the registries. The analysis functions are generic over condition names. |

## 15. References

Each arXiv entry was **verified** against its abstract page on 2026-10-08.

| Reference | Status |
|---|---|
| Pacchiardi et al. 2023, arXiv:2309.15840 | matches |
| Goldowsky-Dill et al. 2025, arXiv:2502.03407 | matches |
| Scheurer, Balesni, Hobbhahn 2023, arXiv:2311.07590 | matches |
| Schlatter, Weinstein-Raun, Ladish 2025, arXiv:2509.14260 | matches (TMLR 2026) |
| Li et al. 2026, arXiv:2610.06576 | matches |
| Mehta & Datta 2026, arXiv:2606.22953 | matches. Full title: "Plans Don't Persist: Why Context Management Is Load Bearing for LLM Agents". |
| Sofroniew et al. 2026, arXiv:2604.07729 | matches |
| Sia, Mueller, Duh 2024, arXiv:2403.04510 | **title differs.** arXiv title: "Where does In-context *Translation* Happen in Large Language Models". A NeurIPS 2024 version under the brief's title is listed by secondary indexes only (unverified). |
| Dongre et al. 2026, arXiv:2605.12922 | matches. Full title: "When Attention Closes: How LLMs Lose the Thread in Multi-Turn Interaction". |
| McKenzie et al. 2026, arXiv:2602.06941 | matches |
| Scalena, Sarti, Nissim 2024, arXiv:2406.17563 | matches. Full title: "Multi-property Steering of Large Language Models with Dynamic Activation Composition". |
| Bigelow et al., arXiv:2511.00617 | **year differs.** Submitted 1 Nov 2025 (v2 Mar 2026). Cite as 2025 unless a 2026 venue is confirmed. |
| Inagaki, Fontolan, Romani, Svoboda 2019, *Nature* 566:212–217 | [doi:10.1038/s41586-019-0919-7](https://doi.org/10.1038/s41586-019-0919-7) |
| Li, Daie, Svoboda, Druckmann 2016, *Nature* 532:459–464 | [doi:10.1038/nature17643](https://doi.org/10.1038/nature17643) |
| Ren et al. 2025, MASK, arXiv:2503.03750 | added: precedent for the belief check |
