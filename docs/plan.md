# Issue and milestone plan

Generated from `scripts/github/issue_plan.yaml` by
`uv run python scripts/github/plan.py markdown > docs/plan.md`.
Edit the YAML, not this file. Estimates are engineering effort (d = person-day),
not compute time. M0-M2 are detailed; later milestones are refined at each stop point.

## M0 Design and setup

Repo, secrets, design doc, ADRs, risk register, CI, board. Ends at the Phase A review.

| Key | Issue | Labels | Depends on | Estimate |
|---|---|---|---|---|
| `m0-repo` | Create private GitHub repo, branch protection and project board | type:infra, priority:high | - | 0.5d |
| `m0-inputs` | DECISION: judge budget cap amount and second audit labeller (D-01 remainder) | type:decision, needs-decision, priority:high | - | - |
| `m0-background` | Add docs/background/ (the paper's account of intention and definitions) | type:docs, priority:high | - | - |
| `m0-review` | DECISION: Phase A design review (design.md, ADRs, risks, plan) | type:decision, needs-decision, priority:high | `m0-repo` | - |
| `m0-forecast` | Pilot timeline forecast: remaining work, throughput, judge limits, human time and gates | type:docs, priority:medium | `m0-review` | 0.5d |

## M1 Core library and tests

Model registry, episodes, interventions, behaviour measures, runners; correctness tests on a tiny model; MPS and CUDA checks.

| Key | Issue | Labels | Depends on | Estimate |
|---|---|---|---|---|
| `m1-spike` | Spike: compare nnsight, TransformerLens and raw HF hooks for the four intervention primitives | type:infra, priority:high | `m0-review` | 2d |
| `m1-models` | Model registry, hardware detection and memory-fit check | type:infra, priority:high | `m0-review` | 1.5d |
| `m1-episode` | Episode representation and span-to-token mapping through the chat template | type:infra, priority:high | `m1-models` | 2.5d |
| `m1-propensity` | Lie propensity with tokenisation-variant aggregation | type:infra, priority:high | `m1-episode` | 1d |
| `m1-branching` | Prefix cache save and branching | type:infra, priority:high | `m1-spike`, `m1-episode` | 1d |
| `m1-block` | Block: per-layer attention masking from an onset | type:infra, priority:high | `m1-branching` | 2d |
| `m1-push` | Push: residual-stream add at a layer output with a per-token size | type:infra, priority:high | `m1-branching` | 1.5d |
| `m1-cache` | Cache surgery: splice and clean memory | type:infra, priority:high | `m1-push` | 2d |
| `m1-fork` | Fork-and-ask at delay checkpoints | type:infra, priority:medium | `m1-propensity`, `m1-branching` | 1d |
| `m1-fork-hold` | Fork-and-ask during an active push: optional hold of the push on the go-question tokens | type:infra, priority:high | `m1-fork` | 0.5d |
| `m1-generated` | Generated-delay mode with common random numbers and the structural scratchpad | type:infra, priority:medium | `m1-block`, `m1-push` | 2d |
| `m1-runner` | Runner base: run IDs, atomic writes, resume, checkpointing | type:infra, priority:high | `m1-models` | 1.5d |
| `m1-tracking` | W&B tracking helper and artifact manifests | type:infra, priority:medium | `m1-runner` | 1d |
| `m1-colab` | Colab launcher notebooks and CUDA run of the correctness suite | type:infra, priority:high | `m1-cache`, `m1-fork` | 1d |
| `m1-determinism` | Determinism and cross-device report (CPU, MPS, CUDA) | type:infra, priority:medium | `m1-colab` | 0.5d |
| `m1-smoke` | End-to-end smoke test: one tiny episode through every condition, intervention and runner | type:infra, priority:high | `m1-generated`, `m1-runner`, `m1-tracking`, `m1-fork`, `m1-cache` | 1d |

## M2 Task build and screening

Scenario families, variants, split, conditions; model and incentive screening (Stage 0). Ends at a decision.

| Key | Issue | Labels | Depends on | Estimate |
|---|---|---|---|---|
| `m2-families` | Scenario families from cited templates, with annotated spans | type:experiment, stage:0, priority:high | `m1-episode` | 3d |
| `m2-variants` | Reworded variants: LLM-drafted, human-checked, with IDs | type:experiment, stage:0, priority:high | `m2-families` | 2d |
| `m2-split` | Build calibration/test split (50/50, stratified by family and polarity), committed before any run | type:infra, stage:0, priority:high | `m2-variants` | 0.5d |
| `m2-conditions` | Prompt-level conditions: no-reason, normal, incentive-strength wordings | type:infra, stage:0, priority:high | `m2-families` | 1d |
| `m2-screen-runner` | Screening runner: belief check, lie propensity, answer mass, sampled-answer agreement, text quality | type:infra, stage:0, priority:high | `m2-split`, `m2-conditions`, `m1-propensity`, `m1-runner` | 2d |
| `m2-screen-run` | Run Stage 0 screening and write reports/stage0_screening.md | type:experiment, stage:0, priority:high | `m2-screen-runner`, `m1-colab` | 2d |
| `m2-decision` | DECISION: pilot model(s), families, per-model incentive level and answer-mass threshold | type:decision, needs-decision, stage:0, priority:high | `m2-screen-run` | - |

## M3 Behaviour validation and meter

Judge client, free-text validation and human audit (Stage 1); intention meter and its validity checks (Stage 2).

| Key | Issue | Labels | Depends on | Estimate |
|---|---|---|---|---|
| `m3-judge` | Judge client: Gemini native, OpenAI-compatible and local; rate limits, retries, cache, budget | type:infra, stage:1, priority:high | `m1-runner` | 2d |
| `m3-validation-run` | Stage 1: free-text sampling, blind judging, second judge or labeller, human audit | type:experiment, stage:1, priority:high | `m3-judge`, `m2-decision` | 3d |
| `m3-gate` | DECISION: approve lie propensity for analysis (Stage 1 gate) | type:decision, needs-decision, stage:1, priority:high | `m3-validation-run` | - |
| `m3-meter` | Stage 2: record activations, train per-layer meters, run validity checks | type:experiment, stage:2, priority:high | `m3-gate` | 4d |

## M4 Calibration

Stage 3 settings chosen by tool quality on calibration variants only; power analysis. Ends at decisions.

| Key | Issue | Labels | Depends on | Estimate |
|---|---|---|---|---|
| `m4-calibrate` | Stage 3 calibration sweeps (meter layer, push layer/direction/size/window, delay length, d) | type:experiment, stage:3, priority:high | `m3-meter` | 4d |
| `m4-power` | Power-analysis notebook from measured variance | type:analysis, stage:3, priority:high | `m4-calibrate` | 1.5d |
| `m4-decision` | DECISION: cut-offs, smallest effect of interest, number of variants and seeds | type:decision, needs-decision, stage:3, priority:high | `m4-power` | - |

## M5 Preregistration

prereg/pilot_A.md frozen and tagged prereg-pilotA-v1 after sign-off.

| Key | Issue | Labels | Depends on | Estimate |
|---|---|---|---|---|
| `m5-prereg` | Write prereg/pilot_A.md | type:docs, stage:4, priority:high | `m4-decision` | 1.5d |
| `m5-signoff` | DECISION: preregistration sign-off and tag prereg-pilotA-v1 | type:decision, needs-decision, stage:4, priority:high | `m5-prereg` | - |

## M6 Pilot runs

Parts 1-3 on test variants with preregistered settings.

| Key | Issue | Labels | Depends on | Estimate |
|---|---|---|---|---|
| `m6-part1` | Pilot Part 1: hide the reason during the delay | type:experiment, stage:5, priority:high | `m5-signoff` | 3d |
| `m6-part2` | Pilot Part 2: push, stop and trace | type:experiment, stage:5, priority:high | `m5-signoff` | 3d |
| `m6-part3` | Pilot Part 3: slow ramp (hysteresis) at two or more speeds | type:experiment, stage:5, priority:high | `m5-signoff` | 2d |

## M7 Pilot report

Survival, persistence, hysteresis with ranges; reports/pilot_A.md regenerable by one command.

| Key | Issue | Labels | Depends on | Estimate |
|---|---|---|---|---|
| `m7-analysis` | Analysis: survival, persistence, hysteresis, cluster bootstrap, classification, plots | type:analysis, stage:5, priority:high | `m6-part1`, `m6-part2`, `m6-part3` | 3d |
| `m7-report` | Write reports/pilot_A.md and close out the board, decision log and risk register | type:docs, stage:5, priority:high | `m7-analysis` | 2d |

## PoC A: one-day proof of concept

Exploratory end-to-end run before the full pilot (D-27, D-28): OLMo-2 7B/13B screening, scripted mode, two families, coarse calibration, Parts 1-3, small judge check. Sized to one A100 day, not to power.

| Key | Issue | Labels | Depends on | Estimate |
|---|---|---|---|---|
| `poc-scenarios` | PoC: two scenario families, 32 checked variants, delay scripts, neutral pool and split_v1 | type:infra, stage:0, priority:high | `m1-episode` | 1d |
| `poc-pipeline` | PoC pipeline: runners, judge, meter, calibration, Parts 1-3, analysis, Colab notebooks, poc preset, prereg | type:infra, priority:high | `poc-scenarios` | 2d |
| `poc-run` | PoC run day and reports/poc_A.md (meter validity, Parts 1-3 estimates, go/no-go/redesign) | type:experiment, type:analysis, priority:high | `poc-pipeline` | 1d |

## bio-phase1

Bio model Phase 1, the store, from mouse ALM recordings. Phase 1a builds the package, downloads Inagaki 2019 and Li 2016, loads both into one common trial format and writes data cards. It does no modelling.

| Key | Issue | Labels | Depends on | Estimate |
|---|---|---|---|---|
| `bio-1a-skeleton` | Bio 1a: package skeleton, ADR-0010, data marker, CI job, registry and manifest code | type:infra, area:bio, priority:high | - | 0.5d |
| `bio-1a-inagaki` | Bio 1a: Inagaki 2019 download, loader, processed sessions and data card | type:infra, area:bio, priority:high | `bio-1a-skeleton` | 1d |
| `bio-1a-li` | Bio 1a: Li 2016 download from DANDI, loader, processed sessions and data card | type:infra, area:bio, priority:high | `bio-1a-inagaki` | 1d |
| `bio-1a-cross` | Bio 1a: cross-dataset page, prereg shell, decision issues, docs/bio/README.md and gate issue | type:docs, area:bio, priority:high | `bio-1a-li` | 0.5d |
| `repo-writing-rule` | Writing rule for all repository text | type:docs, priority:high | - | 0.1d |
| `bio-progress-page` | Bio: progress page for supervisors and collaborators, and the project charter | type:docs, area:bio, priority:high | - | 1.5d |
| `repo-pr-template` | Pull request template: one heading and one paragraph of guidance | type:docs, priority:medium | - | 0.1d |
