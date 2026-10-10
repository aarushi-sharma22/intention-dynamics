# Pilot timeline forecast: from now to `reports/pilot_A.md`

As of 2026-10-09 (main at `a9c7be6`; PR #52 in review). This forecast is an estimate. It is
updated when the OLMo-2 13B throughput is measured on the A100 (#17), when Stage 0 fixes the
study sizes, and at each decision gate.

**Labels used on every number:**

| Label | Meaning |
|---|---|
| **M** | Measured in this repo; the source file is cited |
| **D** | Derived from measured values; the formula is given |
| **V** | Verified in documentation; the source and access date are given |
| **E** | My estimate; how I got it is stated |
| **I** | Illustrative study size, used for sizing only. It is not a decision: the real sizes come from Stage 0, D-14/O-9 and the preregistration |
| **A** | Assumption about availability (yours, Colab's or Charles Rahal's) |

## Summary

- **Earliest finish (E):** 22–33 working days of project time from Monday 2026-10-12,
  plus the wait at the Stage 3 decision with Charles Rahal (call it W). That puts
  `reports/pilot_A.md` at **10–25 November 2026 + W**.
  - This assumes each of your gates is answered within one working day (A) and an A100 is
    available for about 10 hours a day when runs are due (A).
- **Engineering is not the bottleneck.** Measured pace on M1 was about 15 times faster than
  the nominal estimates (§1). Most of the calendar is spent on four other things:
  - decision gates (§5)
  - A100 hours for generated-delay mode (§2)
  - free-tier judge calls, if Gemini judges every plan re-statement (§3)
  - your scenario checks and audit labels (§4)
- **Four things you can do now take waiting off the critical path:**
  1. Rule on O-10.
  2. Read your Gemini free-tier limits in AI Studio.
  3. Agree the cut-offs and the smallest effect of interest with Charles Rahal before
     Stage 3. Only the number of variants and seeds needs the measured variance.
  4. Book Charles for the window when the variance exists, around 26 October–6 November
     (E).

## 1. Remaining issues and the critical path

**Estimates.** The day counts below are the nominal engineer-day estimates written into
`scripts/github/issue_plan.yaml` at Phase A (**E**).

**Measured pace (M).** The nine M1 library issues #5–#13 had nominal estimates summing to
14.5 days. They closed between 2026-10-08 14:52 UTC and 2026-10-09 14:22 UTC, including your
approvals and one Colab session (GitHub issue timestamps).

**Planning ratio (E).** I plan 0.1–0.25 calendar days per nominal day for the rest. That is
slower than M1's measured pace (about 0.07, **D**), because M2–M7 include scenario writing,
runs and reports.

| Milestone | Open issues | Nominal days (E) |
|---|---|---|
| M0 Design and setup | #3 background material (needs your input; no estimate) | – |
| M1 Core library | #14 generated delay (2), #15 runner (1.5), #16 W&B (1), #17 Colab + CUDA suite (1), #18 determinism (0.5), #19 smoke test (1); #51 is in review as PR #52 | 7 |
| M2 Task build and screening | #20 families (3), #21 variants (2), #22 split (0.5), #23 conditions (1), #24 screening runner (2), #25 Stage 0 run (2), **#26 decision** | 10.5 |
| M3 Validation and meter | #27 judge client (2), #28 Stage 1 (3), **#29 decision**, #30 Stage 2 meter (4) | 9 |
| M4 Calibration | #31 Stage 3 sweeps (4), #32 power notebook (1.5), **#33 decision** | 5.5 |
| M5 Preregistration | #34 prereg (1.5), **#35 sign-off and tag** | 1.5 |
| M6 Pilot runs | #36 Part 1 (3), #37 Part 2 (3), #38 Part 3 (2) | 8 |
| M7 Report | #39 analysis (3), #40 `reports/pilot_A.md` (2) | 5 |
| **Total** | 28 open issues, 4 of them decisions | **46.5** |

**Critical path in the plan's dependency graph** (longest chain by nominal days; closed
issues count as done). It is 31.5 nominal days:

#20 → #21 → #22 → #24 → #25 → **#26** → #28 → **#29** → #30 → #31 → #32 → **#33** → #34 → **#35**
→ #36 → #39 → #40

**Critical path in calendar time.** This differs from the plan's path in three ways:

- M1 has to finish first: #24 needs the runner (#15), and Stage 0 on the A100 needs the
  Colab launcher (#17). This forecast adds the missing `#25 → #17` dependency to the plan.
- Parts 1–3 share one GPU, so #36–#38 run one after another.
- Every gate and every human task on the chain adds its wait:
  - your variant checks before #22
  - your audit labels before #29
  - O-10 before #31
  - Charles Rahal at #33

**Proposal (your call).** After #14, I could do #20 and #21 *before* #15–#19. You would
then check variants while I finish M1, which takes your checking off the critical path.
The current order is #14 → #19, then M2.

## 2. Throughput and compute

### 2.1 Measured

**OLMo-2 1B on the Mac (M).** bf16, Apple M4, MPS, torch 2.14.1. Medians of 5 runs after
warm-up, measured on the test-fixture episode with its delay repeated. Source:
`reports/throughput/olmo2-1b-instruct__mps.json`, written by
`scripts/benchmark_throughput.py`.

| Tokens T | Checkpoints K | Full forward | Condition run from saved prefix | Fork-and-ask | Decode step | Build one variant (CPU) |
|---|---|---|---|---|---|---|
| 152 | 2 | 0.212 s | 0.247 s | 0.069 s | 0.039 s | 0.29 s |
| 347 | 8 | 0.442 s | 0.767 s | 0.072 s | 0.037 s | 1.22 s |
| 607 | 16 | 0.796 s | 1.490 s | 0.073 s | 0.038 s | 3.43 s |

- **Per-call cost (D).** A condition run is K + 1 chunk calls, so a chunk costs 0.767 / 9 =
  0.085 s at T = 347. On the Mac, each of the short calls the pilot makes (chunks, forks and
  decode steps) costs about 0.04–0.09 s. Only the full forward grows with T; the fork does
  not.
- **The 13B does not fit the Mac.** OLMo-2 13B in bf16 is 27.4 GB of weights (§6.2), and the
  Mac's GPU budget is 11.84 GiB.

**OLMo-2 on the A100 (M).** Colab A100-40GB, bf16, one 132-token forward pass, from the
ADR-0007 spike (`spikes/adr0007/results/cuda_run_log.txt`):

| Model | Plain | Hooks idle | Block + push active |
|---|---|---|---|
| OLMo-2 1B | 0.026 s | 0.026 s | 0.031 s |
| OLMo-2 13B | 0.061 s | 0.064 s | **0.073 s** |

**Not measured yet: 13B condition run, fork and decode step on the A100.** These are
measured with the same script in #17's Colab session (added to #17's acceptance criteria):

```
python scripts/benchmark_throughput.py --model olmo2-13b-instruct --device cuda
```

### 2.2 The compute model

`scripts/forecast_compute.py` turns per-call times into hours for each stage. It reads a
throughput file; without one, it uses the planning value below.

**Planning value for 13B on the A100 (E): 0.073 s for every call.** This is the measured
13B forward with hooks active (**M**).

- Forks and decode steps process far fewer new tokens than 132, so they are probably
  cheaper. On the Mac, a decode step costs about half a chunk call (**D**: 0.037 / 0.085).
- So the planning value is probably conservative.

**Model calls:**

- **Condition run:** (K + 1) chunks + K forks.
- **Generated-mode run:** the same plus D_gen decode steps.
- **Blocking grid:** G = (1 + number of start layers) × onsets.

**Illustrative sizes (I):**

| Quantity | Value |
|---|---|
| Families | 3 |
| Variants | 30 calibration + 30 test |
| Seeds | 3 |
| Incentive levels screened | 3 |
| Belief paraphrases | 5 |
| Checkpoints K | 8 (T ≈ 350) |
| Blocking grid G | (1 + 8) × 3 = 27 |
| Clean-up delays d | 4 values |
| Ramp | 2 speeds × 16 checkpoints |
| D_gen (model-written delay tokens) | 150 |
| Stage 1 free-text answers | 300 |
| Stage 3 push sweep | 10 layers × 6 sizes × 5 directions (meter, difference of means, 3 random), each with 50 tokens generated to measure text damage |

| Stage | What runs | Calls per item | A100 hours, 13B (E, from the planning value) | Same workload at the 1B Mac speed (D, for scale) |
|---|---|---|---|---|
| 0 Screening | 6 A100 models. Per variant: belief check (5), normal at each level (3), no-reason (1). Sampled-answer agreement on 10 variants × 20 samples | ≈ 3,900 per model | 0.5, plus model downloads (unmeasured) | 0.3 |
| 1 Validation | 300 free-text answers from the 13B, plus the local second judge | ≈ 120 per answer | 0.7 | 0.4 |
| 2 Meter | normal, no-reason and incentive-words episodes, activations captured | 1 per episode | < 0.1 | < 0.1 |
| 3 Calibration | push sweep (9,000 runs), window and delay-length checks | ≈ 70 per sweep run | **12.8** | 8.6 |
| 5 Pilot, scripted | 90 units (variant × seed): Part 1 over the grid, Part 2 arms, Part 3 ramps | ≈ 1,500 per unit | 2.7 | 2.9 |
| 5 Pilot, generated | 90 units: 7 conditions (5 of them over the grid), Part 2 arms with clean-now | ≈ 28,000 per unit | **50.6** | 28.4 |
| **Total** | | | **≈ 67** | ≈ 41 |

Reproduce these numbers with:

```
uv run python scripts/forecast_compute.py
uv run python scripts/forecast_compute.py --throughput reports/throughput/olmo2-1b-instruct__mps.json
```

**What the numbers say (E):**

- **Generated mode is three quarters of all compute.** Each generated condition decodes
  its delay one token at a time, across 5 blocked conditions × the grid.
- **The levers are:**
  - **Branch generated conditions at the onset** (engineering, no change to the science).
    Before the onset, a blocked condition sees the same inputs and the same random draws
    as `normal`, so its text is identical. Decoding once and branching gives the same
    computation path, and saves the pre-onset share.
  - **A smaller grid in generated mode, or a shorter delay.** These are scientific choices
    (Stage 3 and the prereg), so they are yours.
  - **Batching conditions is not proposed.** In bf16 it changes the computation path
    (R-26, ADR-0007 rule 2).
- **Seeds mainly cost generated mode.** Scripted runs are deterministic apart from the
  random-direction control, so extra seeds there repeat the same computation. This is an
  input for the D-14 decision.
- **Stage 3 is dominated by the push-layer sweep.** The 50 generated tokens used to measure
  text damage are most of each run. A coarse-then-fine layer search would cut it. The
  search design goes in the Stage 3 PR for you to approve.
- **Stage 2 storage (D).** One token position at all 40 layers of the 13B is
  40 × 5,120 × 2 bytes = 400 KiB (pinned `config.json`). With 33 stored positions per
  episode (I), that is 13 MB per episode, or about 3.6 GB for 270 episodes. It fits on
  Drive.

## 3. Gemini free tier and the judge

**What the documentation says (V, accessed 2026-10-09):**

- **Rate-limits page** (`ai.google.dev/gemini-api/docs/rate-limits`):
  - It no longer lists free-tier numbers; they are shown in AI Studio for your project.
  - Limits apply per project, not per API key.
  - Requests per day (RPD) reset at midnight Pacific time.
- **Pricing page** (`ai.google.dev/gemini-api/docs/pricing`):
  - "Rate limits are subject to change".
  - The free tier includes `gemini-3.8-flash`, 3.7, 3.6 and 3.5 Flash, 3 Flash preview,
    2.5 Flash and the Flash-Lite variants.
- **Data use** (design §12, verified 2026-10-08):
  - Free-tier content may be used to improve Google products, except in the EEA,
    Switzerland and the UK, where paid-tier terms apply.
  - Only synthetic scenario text and model outputs are sent.

**So I cannot give the judge time in days until you read your limits.** In AI Studio, open
the rate-limit view for the project that owns `GEMINI_API_KEY`. Paste the requests per
minute (RPM), tokens per minute (TPM) and RPD for `gemini-3.8-flash` and one Flash-Lite
fallback into chat. These are not secrets.

**Formula.** For N calls, elapsed time is at least ceil(N / RPD) days and at least N / RPM
minutes. Each call is about 700–1,200 tokens (E: rubric, scenario and answer; measured when
the prompt is written in #27), which must also fit TPM. Cached labels are never re-sent,
and 429 responses are retried with backoff.

| Judge job | Gemini calls (I) | At RPD = 100 | At RPD = 250 | At RPD = 1,000 |
|---|---|---|---|---|
| **Stage 1 validation** (one label per free-text answer) | 300 | 3 days | 2 days | 1 day |
| **Pilot plan re-statements** (D-11), one call per plan-masked generated run: 3G per unit × 90 units | 7,290 | 73 days | 30 days | 8 days |

The RPD columns are **hypothetical values for illustration, not Google's numbers**.

- **Stage 1 takes 1–3 days at these example limits.** The local second judge (≈ 15 minutes
  of A100, E) and your labelling run in parallel with it.
- **The pilot's re-statement judging is the risk.** It could take weeks on the free tier
  (R-24, updated). That needs a ruling before the prereg (new open item O-11). The options
  are:
  - (a) the local judge labels every re-statement, and Gemini labels a validation sample;
  - (b) a smaller generated-mode grid;
  - (c) several transcripts per request, which needs its own agreement check;
  - (d) a paid fallback. D-15 requires asking you first.

## 4. Your time

All per-item minutes are my estimates (**E**); the item counts are illustrative (**I**).

| Task | When | Count | Per item | Total |
|---|---|---|---|---|
| PR reviews (L-04) | throughout | ≈ 25 PRs | 10–20 min | 4–8 h |
| Review the scenario families (#20) | M2 | 3 families | 20–40 min | 1–2 h |
| Check drafted variants (#21) | M2, on the critical path | ≈ 72 drafts (60 kept + ≈ 20% rejected) | 3–5 min | 3.6–6 h |
| Audit labels, blind to condition and judge (#28) | M3, on the critical path | 150 answers | 1–2 min | 2.5–5 h |
| Start and watch Colab sessions | #17, Stages 0–3 and 5 | 12–16 sessions | ≈ 15 min attended each | 3–4 h |
| Read stage reports and decide (#26, #29, O-10, #33, #35) | at each gate | 5 | 1–2 h | 5–10 h |
| Stage 3 meeting(s) with Charles Rahal | M4 | 1–2 | prep + meeting | 2–3 h |
| Review `reports/pilot_A.md` | M7 | 1 | – | 1–2 h |
| **Total** | | | | **≈ 22–40 h** |

**Not included:**

- #3, the background material. Only you can say how long it takes.
- Extra test-only variants, if the power analysis asks for more (D-09). These are checked
  at the same 3–5 minutes each.

## 5. Decision gates: where I will be waiting on you or Charles Rahal

| Gate | Who | Needed before | On the critical path? | Can it be done early? |
|---|---|---|---|---|
| Approve each PR (L-04): PR #52 now, then this forecast's PR | Aarushi | each merge | yes | – |
| Gemini free-tier limits from AI Studio | Aarushi | #27 judge config | no, if given before M3 | **yes, now** |
| #3 background material, and reconciling design §2 with it | Aarushi | prereg #34 | before #34 | yes |
| Variant checks | Aarushi (task) | #22 split | yes | earlier if #20–#21 move up (§1) |
| **#26 Stage 0 decision:** pilot model(s), families, incentive level per model, O-3 answer-mass threshold, whether to raise the paraphrase count (D-19) | Aarushi | Stage 1 | yes | no, needs Stage 0 data |
| Second-judge model (new O-12; design §12 proposal: a family different from both the tested model and Gemini) | Aarushi | #28 | no, if decided in M3 | **yes** |
| Audit labels | Aarushi (task) | #29 | yes | no |
| **#29 Stage 1 gate:** approve lie propensity for analysis | Aarushi | Stage 2 | yes | no |
| **O-10:** restrict the push-layer sweep to L ≤ n − 3 | Aarushi | #31 | yes | **yes, now** (recommendation: yes) |
| **O-11 (new):** route for judging plan re-statements under the free tier (§3) | Aarushi | prereg #34 | yes | yes, once your limits are known |
| **#33 / O-9:** cut-offs, smallest effect of interest, number of variants and seeds (D-14) | Aarushi **with Charles Rahal** | prereg #34 | **yes; the largest unknown wait (W)** | **partly:** cut-offs and the smallest effect need no data. N needs the measured variance (#32). |
| Extra test variants if N needs them (D-09) | Aarushi (task) | pilot runs | only if needed | – |
| **#35 prereg sign-off;** I then tag `prereg-pilotA-v1` | Aarushi | Stage 5 | yes | no |
| OLMo-2 32B replication | Aarushi | only when an 80 GB session appears | no | – |
| Any paid call (D-15) | Aarushi | – | no | – |
| Approve the final PR with `reports/pilot_A.md` | Aarushi | done | yes | – |

**Colab sessions.** You also run every Colab session: #17, then Stages 0, 1, 2, 3 and 5.
Each unit checkpoints atomically, so a dropped session loses at most one unit (design §10).

## 6. Calendar

Working days, starting Monday 2026-10-12. Each row assumes the gates in it are answered
within one working day (A).

| Phase | Working days (E) | Mostly waiting on |
|---|---|---|
| M1 rest (#14–#19) | 1–2 | your #17 Colab session; PR reviews |
| M2 up to the Stage 0 decision (#20–#26) | 4–7 | your variant checks; the Stage 0 session; #26 |
| M3 (#27–#30) | 4–7 | Gemini RPD; your labels; #29; the Stage 1 and 2 sessions |
| M4 (#31–#33) | 3–5, **plus W** | Stage 3 sessions (≈ 13 A100-hours, E); O-10; #33 with Charles Rahal |
| M5 (#34–#35) | 2 | #35 |
| M6 (#36–#38) | 5–6 | ≈ 53 A100-hours at about 10 hours a day (A); O-11 |
| M7 (#39–#40) | 3–4 | final PR approval |
| **Total** | **22–33, plus W** | |

**Dates (E).** 22–33 working days counted from 2026-10-12 end on **10–25 November 2026**,
plus W.

**Three things would add weeks:**

- Gemini judging every plan re-statement on a low RPD (§3).
- Fewer A100 hours per day than assumed.
- The power analysis asking for more test variants. These must be drafted and checked
  fresh (D-09).

## Updating this forecast

- **After #17:** run `scripts/forecast_compute.py --throughput
  reports/throughput/olmo2-13b-instruct__cuda.json`, and replace the planning value in §2.
- **After Stage 0 (#26) and Stage 3 (#33):** replace the illustrative sizes (I) with the
  decided ones.
- **When you paste your AI Studio limits:** fill in the §3 table.
