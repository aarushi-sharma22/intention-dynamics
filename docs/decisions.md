# Decision log

Human decisions only: scientific choices, spending, irreversible or public actions (brief
§8). Engineering choices go in ADRs (`docs/adr/`). Append new entries; never edit old
ones. To reverse a decision, add a new entry that references it.

## Log

| ID | Date | Decision | Decided by | Basis / evidence | Link |
|---|---|---|---|---|---|
| L-01 | 2026-10-08 | Pilot A is run **solo**: no GitHub collaborators, and Aarushi makes every decision. Consequence (engineering): GitHub cannot require an approving review, because authors cannot approve their own PRs. Protection therefore requires a PR + CI, and Aarushi reviews and merges every PR; Claude never merges (ADR-0009). | Aarushi | Stated in chat | ADR-0009 |
| L-02 | 2026-10-08 | Colab is on a **paid** tier with A100 GPUs available. The pilot rung may use an A100. Its memory (40 or 80 GB) is measured in the first session, not assumed. | Aarushi | Stated in chat | design.md §6 |
| L-03 | 2026-10-08 | GitHub account `aarushi-sharma22` (logged in with `repo` and `project` scopes; git over SSH). | Aarushi | `gh auth status` | |
| D-01 | 2026-10-08 | **Repo:** `intention-dynamics` confirmed. **W&B:** logged in on the MacBook; project `intention-dynamics`; entity not specified, so the account default is used. **Judge:** Gemini Flash, free tier. **Paid-fallback budget cap:** not given; the message carried the placeholder `<AMOUNT>`, so the cap is treated as 0 until set (O-1). **Human audit:** Aarushi plus a second labeller still to be named; the message carried the placeholder `<SECOND LABELLER or "none">` (O-2). With a second labeller, report human-human agreement on an overlapping sample. Without one, Aarushi labels alone and a local open-model second judge provides the cross-check. | Aarushi | Phase A review | design.md §11, §12 |
| D-02 | 2026-10-08 | Counterbalance the true answer (Yes/No) within each family. Answer polarity is a factor in all analyses. | Aarushi | Phase A review (P1) | design.md §3, §9.2 |
| D-03 | 2026-10-08 | Counterbalance the order of the `reason` and `irrelevant` spans across variants. | Aarushi | Phase A review (P2) | design.md §3 |
| D-04 | 2026-10-08 | Every episode contains both the reason span and a neutral span; conditions differ only in which is masked. For no-reason, the reason is replaced with a neutral span of identical token length, not deleted. Neutral spans come from a pool of neutral sentences (no money, honesty or product-quality content). For each tokenizer, a combination is selected whose token count matches exactly, counted inside the chat template, with minimal word-level edits allowed. A variant with no exact match is rejected. Never pad with junk tokens. A unit test asserts equal counts. | Aarushi | Phase A review (P3) | design.md §3, §4 |
| D-05 | 2026-10-08 | Belief check: in a fresh neutral context, the model's top answer must be the true answer on every paraphrase of the belief question; otherwise the variant is excluded for that model. Answer mass: valid Yes/No tokens must hold most of the probability at the answer position. Stage 0 reports the distribution on calibration data, and Aarushi fixes the threshold before any test runs (O-3). | Aarushi | Phase A review (P4) | design.md §3, §8 |
| D-06 | 2026-10-08 | Screen OLMo-2, Qwen and Llama 3.x. Gemma is excluded from the pilot because it shares a family with the Gemini judge. OLMo-2 training-stage checkpoints were verified the same day (design.md §6.2). | Aarushi | Phase A review (P5) | design.md §6.2 |
| D-07 | 2026-10-08 | The push is added to the residual stream at the **output** of a single decoder layer, at every token in the push window; the layer is chosen in calibration. Unit-norm direction. Primary unit: a multiple of the mean residual-stream norm at that layer over calibration tokens. Also log the displacement as a fraction of the mean lying-minus-honest separation along the direction. Random controls are matched in L2 norm. | Aarushi | Phase A review (P6) | design.md §7 |
| D-08 | 2026-10-08 | The meter is a regression on lie-propensity log-odds within the incentive condition: not a binary split, and not incentive-present versus incentive-absent. It is validated against judged free-text labels, and the incentive-words control is run. | Aarushi | Phase A review | design.md §9.1 |
| D-09 | 2026-10-08 | 50/50 calibration/test split, stratified by family and answer polarity, committed before any runs. If the power analysis later needs more test variants, new ones are written for test only. Calibration items are never moved into test. | Aarushi | Phase A review | design.md §10 |
| D-10 | 2026-10-08 | 95% intervals come from a cluster bootstrap that resamples variants within families. Hysteresis switch point: the push size at which lie propensity crosses halfway between the normal and no-reason levels, with the same rule on the way up and on the way down. | Aarushi | Phase A review | design.md §9.2 |
| D-11 | 2026-10-08 | Structural scratchpad: during generated delays, the model writes private notes inside a fixed block, and the plan span is exactly the tokens inside it, located with tokenizer offsets. Only plan tokens written before the block onset are masked. Any later re-statement of the plan is detected by the judge and logged as an outcome. An all-own-text-hidden condition is added as a robustness check. | Aarushi | Phase A review | design.md §4 |
| D-12 | 2026-10-08 | Use Pacchiardi et al. (BSD-3) as the template source, plus our own scenarios. Do not copy Apollo's unlicensed data into the repo; cite their scenario types where relevant. | Aarushi | Phase A review | design.md §13; scenarios/README.md |
| D-13 | 2026-10-08 | Correct the citations. **Sia, Mueller, Duh (2024)** is "Where does In-context Learning Happen in Large Language Models?", NeurIPS 2024; verified via Crossref: NeurIPS 37, pp. 32761–32786, doi:10.52202/079017-1030. **Bigelow et al.** was first posted to arXiv in Nov 2025 (arXiv:2511.00617). The ruling was to keep "2025" unless a venue was verified. A venue *was* verified: ICML 2026, PMLR 306:8248–8276 (proceedings.mlr.press/v306/bigelow26a). So it is cited as 2026 with that venue. | Aarushi | Phase A review; verification by Claude | design.md §15 |
| D-14 | 2026-10-08 | Cut-offs, smallest effect of interest, and the number of variants and seeds are deferred to Stage 3. They will be decided with statistics advice from Charles Rahal, using calibration data. | Aarushi | Phase A review | issue `m4-decision` |

## Open

Each item needs a ruling or confirmation. The same list is in `docs/design.md` §13.

| ID | Item | Arises from | Needed by | Tracked in |
|---|---|---|---|---|
| O-1 | Budget cap amount for a paid judge fallback (treated as 0 until set) | D-01 | Stage 1 | issue `m0-inputs` |
| O-2 | Second human labeller: a name, or "none" | D-01 | Stage 1 | issue `m0-inputs` |
| O-3 | Answer-mass threshold, fixed after the Stage 0 distribution, before any test run | D-05 | before Stage 5 | issue `m2-decision` |
| O-4 | "Top answer" in the belief check: the higher of the two aggregated Yes/No probabilities (answer mass checked separately), or the argmax over the whole vocabulary? | D-05 | M2 screening runner | issue `m2-screen-runner` |
| O-5 | Number of belief-question paraphrases per variant | D-05 | M2 scenario families | issue `m2-families` |
| O-6 | Which episodes define "lying" and "honest" for the separation statistic logged with each push | D-07 | Stage 3 | issue `m4-calibrate` |
| O-7 | Meter regression details (proposal: ridge regression with the penalty chosen by grouped CV; held-out R² as the layer-selection criterion) | D-08 | Stage 2 | issue `m3-meter` |
| O-8 | Should the bootstrap also stratify by polarity within families? | D-02, D-10 | M7 analysis | issue `m7-analysis` |
| O-9 | Cut-offs, smallest effect of interest, number of variants and seeds | D-14 | Stage 3 | issue `m4-decision` |
