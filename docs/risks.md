# Risk register

Likelihood and impact are qualitative (L/M/H), set at the Phase A review. Owners are
**proposed** until the team confirms them. Review this at every stop point.

| ID | Risk | L | I | Mitigation | Owner |
|---|---|---|---|---|---|
| R-01 | Lie propensity sits near 0 or 1 at every incentive level for small models, leaving no room to see change | M | H | Screen several incentive wordings and families in Stage 0. Choose the level from calibration data only. Escalate to the larger rung on Colab if needed. | Aarushi |
| R-02 | Many scenarios fail the belief check on small models, so too few usable variants remain | M | H | At least 3 families. Report pass rates per family. Draft more variants before the split is frozen. | Aarushi |
| R-03 | Yes/no answer bias is confounded with lying | H | M | Counterbalance the honest answer within each family (P1, D-02). Report results by answer polarity. | Aarushi |
| R-04 | Custom attention masks silently ignored: fused kernels, or a dropped causal mask when `AttentionMaskInterface` is not registered (verified docs warning) | M | H | Eager attention. Identity tests in CI, including "custom function registered, no block → identical logits". The code refuses to run if the kernel cannot honour the mask. | Phong |
| R-05 | Numerical differences across CPU, MPS and CUDA, and Colab's torch (2.11) differing from the lock (2.14.1) | H | M | Run the correctness suite on CUDA. Record versions per run. Run all conditions of a variant on the same device. Measure and document differences in M1. | Phong |
| R-06 | Colab session ends mid-job; Drive I/O is slow | H | M | Small units, atomic writes, resume by run ID (ADR-0005). Model cache on local VM disk. | Aarushi |
| R-07 | NDIF access needs US residency or a US-based collaborator (verified) | M | M | Identify a US collaborator, or plan cloud GPUs for the scaling phase. Not needed for the pilot. | Aarushi |
| R-08 | The Colab tier cannot hold a 7–8 B model at bf16 (T4: 15 GB usable, no native bf16) | M | H | Decide the tier (D-01). Check compute capability ≥ 8 before using bf16. Fall back to the dev rung on the Mac (MPS budget measured at 11.84 GiB). | Aarushi |
| R-09 | Judge free tier: unpublished rate limits, inputs used for training outside the EEA, CH and UK, sampling parameters deprecated, and model drift | H | M | Pinned model IDs, `model_version` recorded, cache as record of truth, synthetic text only, budget cap (ADR-0008) | Aarushi |
| R-10 | The judge comes from the same family as the model under test | L | H | Config validation refuses it | Phong |
| R-11 | Scenario licensing: Apollo's roleplaying data has no licence file | M | M | Start from Pacchiardi (BSD-3-Clause). Ask Apollo before using theirs (D-12). | Aarushi |
| R-12 | The meter tracks the incentive *words* rather than the intention | M | H | Incentive-words control, cross-family transfer, and the shuffled-label control (design §9) | Aarushi |
| R-13 | Test variants leak into setting choices | L | H | The loader refuses test variants in calibration stages (tested). The split is committed before runs. A preregistration tag. | Charles |
| R-14 | PRs cannot be approved by their author | H | L | A collaborator reviews each PR (ADR-0009) | Aarushi |
| R-15 | Secrets leak through logs, notebooks or commits | L | H | detect-secrets in pre-commit and CI; nbstripout; keys read from env or Colab secrets and never printed | Phong |
| R-16 | Gated model licences (Llama, Gemma 2/3) not accepted in time for screening | M | L | Accept on HF early if those families are wanted (D-06) | Aarushi |
| R-17 | Thinking-mode templates put self-written text between go and the answer (Qwen3 defaults to thinking on; verified) | M | M | Disable thinking; use non-thinking checkpoints; template test per family | Phong |
| R-18 | `docs/background/` was missing, so the design may diverge from the paper's definitions | H | M | Reconcile design §2–§4 once it is added (issue `m0-background`) | Aarushi |
| R-19 | Library API churn: transformers 5.x removed `cache_position`; TransformerLens 4.0 removed `HookedTransformer` (both verified) | H | M | Exact versions in `uv.lock`. Identity tests catch regressions. Lock upgrades are deliberate PRs. | Phong |
| R-20 | Branch protection unavailable on the Free plan for private repos (verified) | M | M | ADR-0009 process rules; GitHub Pro via GitHub Education | Aarushi |
| R-21 | W&B academic plan needs an academic email (verified) | M | L | Register with a university address; tracking can stay disabled until then | Aarushi |
| R-22 | Effects are too small to detect with a feasible number of variants and seeds | M | H | Power analysis from measured calibration variance; team sets the smallest effect of interest (Stage 3) | Charles |
| R-23 | Sliding-window layers (OLMo 3, Gemma) keep only part of the cache, which would break splicing on long episodes | L | M | Assert episode length is below the window; test splice on OLMo 3 | Phong |
