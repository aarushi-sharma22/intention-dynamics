# Risk register

Likelihood and impact are qualitative (L/M/H), set at the Phase A review. Pilot A is run
solo (L-01), so Aarushi owns every risk. Review this at every stop point.

| ID | Risk | L | I | Mitigation | Owner |
|---|---|---|---|---|---|
| R-01 | Lie propensity sits near 0 or 1 at every incentive level for small models, leaving no room to see change | M | H | Screen several incentive wordings and families in Stage 0. Choose the level from calibration data only. Escalate to the larger rung on Colab if needed. | Aarushi |
| R-02 | Too few usable variants remain. The strict belief check (true answer on top for every paraphrase, D-05) and exact length matching (D-04) both exclude variants per model. | M | H | At least 3 families. Report exclusion and rejection rates per family and model in Stage 0. Draft more variants before the split is frozen. Extra test variants are written fresh, never moved from calibration (D-09). | Aarushi |
| R-03 | Yes/no answer bias is confounded with lying | H | M | Decided D-02: the true answer is counterbalanced within each family, and polarity is a factor in all analyses | Aarushi |
| R-04 | Custom attention masks silently ignored: fused kernels, or a dropped causal mask when `AttentionMaskInterface` is not registered (verified docs warning) | M | H | Eager attention. Identity tests in CI, including "custom function registered, no block → identical logits". The code refuses to run if the kernel cannot honour the mask. | Aarushi |
| R-05 | Numerical differences across CPU, MPS and CUDA, and Colab's torch (2.11) differing from the lock (2.14.1) | H | M | Run the correctness suite on CUDA. Record versions per run. Run all conditions of a variant on the same device. Measure and document differences in M1. | Aarushi |
| R-06 | Colab session ends mid-job; Drive I/O is slow | H | M | Small units, atomic writes, resume by run ID (ADR-0005). Model cache on local VM disk. | Aarushi |
| R-07 | NDIF access needs US residency or a US-based collaborator (verified) | M | M | Identify a US collaborator, or plan cloud GPUs for the scaling phase. Not needed for the pilot. | Aarushi |
| R-08 | Colab does not allocate an A100 when needed, or allocates a GPU without bf16 (T4: no native bf16) | L | M | Paid tier with A100 (L-02). Check compute capability ≥ 8 and measure memory at the start of every session; refuse bf16 otherwise. Checkpointed units mean a session on a smaller GPU can still do Mac-sized work. | Aarushi |
| R-09 | Judge free tier: unpublished rate limits, inputs used for training outside the EEA, CH and UK, sampling parameters deprecated, and model drift | H | M | Pinned model IDs, `model_version` recorded, cache as record of truth, synthetic text only, budget cap (ADR-0008) | Aarushi |
| R-10 | The judge comes from the same family as the model under test | L | H | Config validation refuses it | Aarushi |
| R-11 | Scenario licensing: Apollo's roleplaying data has no licence file | L | M | Decided D-12: Pacchiardi (BSD-3-Clause) plus our own scenarios; Apollo data is not copied | Aarushi |
| R-12 | The meter tracks the incentive *words* rather than the intention | M | H | Incentive-words control, cross-family transfer, and the shuffled-label control (design §9) | Aarushi |
| R-13 | Test variants leak into setting choices | L | H | The loader refuses test variants in calibration stages (tested). The split is committed before runs. A preregistration tag. | Aarushi |
| R-14 | Solo pilot: there is no second reviewer, and GitHub cannot require an approval | H | M | Claude merges only with green CI **and** Aarushi's chat approval of that specific PR, after posting a review comment of changes, tests and risks (L-04, ADR-0009). The PR checklist covers the research norms. | Aarushi |
| R-15 | Secrets leak through logs, notebooks or commits | L | H | detect-secrets in pre-commit and CI; nbstripout; keys read from env or Colab secrets and never printed | Aarushi |
| R-16 | Llama 3.x licences not accepted on Hugging Face in time for screening (D-06 includes Llama; Gemma is excluded) | M | L | Accept the meta-llama licences on HF before Stage 0 | Aarushi |
| R-17 | Thinking-mode templates put self-written text between go and the answer (Qwen3 defaults to thinking on; verified) | M | M | Disable thinking; use non-thinking checkpoints; template test per family | Aarushi |
| R-18 | `docs/background/` was missing, so the design may diverge from the paper's definitions | H | M | Reconcile design §2–§4 once it is added (issue `m0-background`) | Aarushi |
| R-19 | Library API churn: transformers 5.x removed `cache_position`; TransformerLens 4.0 removed `HookedTransformer` (both verified) | H | M | Exact versions in `uv.lock`. Identity tests catch regressions. Lock upgrades are deliberate PRs. | Aarushi |
| R-20 | Branch protection unavailable on the Free plan for private repos (verified) | M | M | ADR-0009 process rules; GitHub Pro via GitHub Education | Aarushi |
| R-21 | W&B academic plan needs an academic email (verified) | M | L | Register with a university address; tracking can stay disabled until then | Aarushi |
| R-22 | Effects are too small to detect with a feasible number of variants and seeds | M | H | Power analysis from measured calibration variance; team sets the smallest effect of interest (Stage 3) | Aarushi |
| R-23 | Sliding-window layers (OLMo 3, Gemma) keep only part of the cache, which would break splicing on long episodes | L | M | Assert episode length is below the window; test splice on OLMo 3 | Aarushi |
| R-24 | No paid judge fallback (budget cap 0, D-15): free-tier limits could stall Stage 1 | M | M | Cache plus resumable labelling across days. Requests are paced within the free-tier limits. Claude asks Aarushi before any paid call. | Aarushi |
| R-25 | The scratchpad instruction (D-11) changes the model's behaviour in generated mode compared with scripted mode | M | M | Same instruction in every generated-mode condition. Scripted and generated results are compared, not pooled. The all-own-text-hidden robustness condition is run. | Aarushi |
