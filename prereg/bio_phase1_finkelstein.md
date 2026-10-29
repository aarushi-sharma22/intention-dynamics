# Bio model Phase 2, the gate on Finkelstein 2021: preregistration draft

## Status

Draft, not frozen. This is a new preregistration with its own held-out lock, hash and tag. It is
not an amendment of `prereg/bio_phase1.md`, v1, or of `prereg/bio_phase1_v2.md`, v2.

Before the tag, every decision of section 1 is fixed at the value given there, the lock of
section 5 is built and tested, its list file's hash is recorded in section 5, and Aarushi approves
the draft after its read-through (`docs/bio/2026-10-29_prereg_finkelstein_review.md`). From the
tag onward this file changes only by dated amendment sections at its end, each naming what
changed and why and confirming that the held-out scoring function has not been called on
Finkelstein.

The dataset is Finkelstein, Fontolan, Economo, Li, Romani and Svoboda 2021, DANDI 000060, used as
deposited. The deposit states no licence, and DANDI marks the draft version invalid for that
reason. The authors were emailed about the licence and about three disagreements between the
files and the paper, T-F02 to T-F04, and have not replied. The data are used under the paper's
data availability statement, "Data in NWB format are available for download at
https://dandiarchive.org/dandiset/000060/draft", and the licence question stays open and is stated
in any report that uses them (T-F01, D-171, the card's header).

The model is v1's equation with an input. One equation, dz = f(z) dt + g(t) u(t) dt + sigma dW,
carries the planned lick through the delay as a position z, where f is the landscape's drift, u(t)
the distractor's pulse, toward the lick-right well, and g(t) the gain with which the pulse reaches
the position. The test asks whether that gain falls through the delay, the gate, against a gain
that holds, neither. The paper reports that "strong early-delay distractors often resulted in a
right lick" and that "late-delay distractors did not affect behavior" (S3, as the scouting note's
table quotes it, `docs/bio/scouting_finkelstein2021.md`). In one session read before this draft,
S5, a right lick ends 64% of lick-left trials with an early-delay distractor and 40% with a
late-delay one (the scouting note's table of S5). A gain that falls is one way for the model to
give that fall, a landscape that deepens is another, and the toy found that only the first can be
told apart on this dataset (section 10).

The toy that validated the test is the Finkelstein toy twins on Chen's fitted store (D-183, D-184,
`reports/toy/toy_finkelstein_store_sweep.md`). On it only a push whose gain falls through the delay
reproduces S5's fall, 22.8 points from 66.5% to 43.7% at a gain falling to 1/10 at 1 times the
cue, and deepening the store never does, its flip share rising from early to late at every depth
ratio (that report's section The finding). The path test's pass conditions on it were amended
after their first result, and each amendment is in the ledger and in the Known limits below
(D-185, D-186, D-187).

Nothing has been fitted on Finkelstein. The held-out scoring function is not called on
Finkelstein until this file is approved and tagged and Aarushi writes "score" in chat.

Where this draft and the ledger disagree, the ledger is the plan until Aarushi rules, and the
read-through note lists each place.

## 1. Decisions that must be fixed before fitting

Each value is either v2's, carried where the Finkelstein toy did not change it, with v2's table,
or new, with the table that set it. "The toy reports" below are `reports/toy/toy_finkelstein_*.md`,
"the path report" is `reports/toy/toy_finkelstein_path_deepening.md`, "the card" is
`reports/data_cards/finkelstein2021.md` and "the nuisance table" is
`reports/bio/finkelstein_nuisance.md`.

| # | Decision | Value | Source |
|---|---|---|---|
| 1 | Time bin width | 50 ms. Carried from v2. | v2 section 1, decision 1 |
| 2 | Training share of the plain correct trials, which build the coding direction and the tuning curves | 50%, drawn equal by side with a seed from the session's id, and every trial projected. Carried from v2. | v2 section 1, decision 2 |
| 3 | The window for sigma and R | The last 600 ms of the delay. Carried from v2. | v2 section 1, decision 3 |
| 4 | The read | Causal. The forward filter of decision 13 is causal by construction. Carried from v2. | v2 section 1, decision 4 |
| 5 | The distractor's timing | Each distractor is a 0.4 s vS1 pulse starting 1.6 s, the early delay, or 0.8 s, the late delay, before the go cue, 0.4 s and 1.2 s after the delay's start on a 2 s delay. The forms place it there. Its timing is read from the pulses in `PhotostimEvents` (FK5), not from the trials table's `photostim_onset` (T-F06). | The card's section The distractors: median onsets 1.601 and 0.801 s before the go cue and median pulse length 0.400 s on time, D-173 |
| 6 | Units recording a trial | At least 40, applied per trial, as the card applies it. | D-176, decision 5 of v1 |
| 7 | The trials | Plain trials, types l and r, and distractor trials at the early and late delay onsets, Full and Mini, at the 2 s delay within 0.01 s, with a known instructed side and go cue. A trial whose delay an early lick restarted fails the delay and does not enter (T-F05). Presample and sample-epoch distractor trials are listed in the lock and not scored, since their pulse comes before the delay the filter reads. | `reading.finkelstein_rows`, the card's sections Blinding and The distractors, D-173 |
| 8 | The primary set | Finkelstein's ALM sessions whose plain trials' decode has a multi-lag sigma: 49 of the 72 ALM sessions, 21 having too few trials and 2 no positive slope. S5, sub-353936_ses-20170617, is among them and goes to the fit half by rule, so 48 sessions are scored. S2, sub-365942_ses-20170724, is a vS1 session and is not in the set. | The nuisance table's opening paragraph and its row for S5, the card's section Areas, the scouting note, D-123, D-172 |
| 9 | The coordinate | The tuned decode on a grid of 401 positions, rescaled so that the training trials' mean over the last 100 ms of the delay is +1 on right trials and -1 on left, its tuning curves and emissions as v2 builds them. Carried from v2. | v2 section 1, decision 9 |
| 10 | Sigma and R | Per session, from the line through the variance of the decoded position's change against lag, lags 1 to 8, on the plain drift trials' bins in the last 600 ms of the delay: sigma from its slope, R half its intercept. The read sigma is the model's sigma (D-184), held fixed in the filter. A session whose slope is not positive has no sigma and no fit. No quadratic term (D-182, D-183). | D-123, D-125, D-184, the nuisance table, `reports/bio/noise_curvature.md` |
| 11 | The halves | The distractor trials are split by the lock of section 5. The plain trials not used for training are split into a fit half and a score half within each side by the same seeded rule, and the training trials are in neither half. The fit half fits the forms and the score half scores them. | D-181, the path report's sections The gate truth and The scored trials |
| 12 | One landscape across sessions | One drift f for each form, a cubic B-spline with 10 coefficients on equally spaced knots, shared across sessions in the rescaled units of decision 9, with each session's own sigma. Its range runs from the 5th to the 95th percentile of the fit halves' most likely positions over the delay's bins, pooled over sessions, held at its edges outside. | D-181, the path report's sections The gate truth and The depth truth, section 10 |
| 13 | The path likelihood | The grid forward filter over the delay's 50 ms bins, the first bin conditioned on. Each step's transition is the Gaussian step of the equation with the form's drift, the push where the pulse acts and the session's sigma, integrated over each grid cell, the mass beyond the grid's ends going to its end points. Every form is scored on the same emissions. | D-144, D-179, `intention.bio.toy.v2.finkelstein_path` |
| 14 | The forms | neither: f static and g constant. gate: f static and g linear through the delay, from its start to its end, read at each pulse's middle. depth: f scaled linearly through the delay, its mean scale 1 and its end-to-start ratio at least 1, with g constant. both: the depth and the falling gain together. On a Mini trial the push is half a Full one's, an assumption (T-F03). | D-179, D-181, D-186 |
| 15 | The penalty | A form's effective degrees of freedom are its parameters: 11 for neither, 12 for gate and depth, 13 for both. The margin over neither is reported raw and less the difference. | D-181 |
| 16 | The rule for passing | Section 7: both parts, the gate form's penalised margin over neither clear of zero and its fitted gain at the delay's end below its gain at the start. | Aarushi's ruling on this draft, the path report's sections The pass conditions under D-187 and The size curve |
| 17 | The fits | L-BFGS-B, at most 4,000 evaluations each, convergence reported. neither starts from the spline nearest the line -2 z with no push, gate and depth start from neither's fit, and both from the better fitting of the two. | `finkelstein_path.fit`, the path report's tables of fits |

## 2. Fixed so far

- Finkelstein is blinded at load. Every trial whose type is not plain l or r, 30,733 of 42,522,
  reads `locked` in its `outcome` and `lick_side_actual` in the processed files, 28,810 of them
  with a distractor, and no lick event is read for any trial (FK2, D-171, the card's section
  Blinding).
- The one exception to reading no lick: each session's median first-lick latency after the go
  cue, from its responded plain trials' first licks, the lick block read and every other lick
  dropped at once (D-174, the nuisance table's column first lick).
- S2 and S5, whose distractor outcomes the scout read, go to the fit half by rule and are never
  scored (D-172).
- An early lick restarts the delay, so a blinded trial's delay can show the early lick's class,
  stored as ruled (T-F05). Decision 7's delay rule keeps those trials out.

## 3. The distractor as a model input

The distractor is a vS1 pulse, toward the lick-right well. Over the trials the forms read, the
pulses are (the card's section The distractors):

| distractor | trials | on time | go cue late | median onset before the go cue on time (s) | median pulse length (s) | powers (mW) |
|---|---|---|---|---|---|---|
| -1.6 s, Full | 4,190 | 4,095 | 94 | 1.601 | 0.400 | 2.25, 3 |
| -1.6 s, Mini | 4,197 | 4,087 | 110 | 1.601 | 0.400 | 0.4, 0.5, 0.67, 0.75, 1, 1.125 |
| -0.8 s, Full | 6,011 | 5,883 | 128 | 0.801 | 0.400 | 2.25, 3 |
| -0.8 s, Mini | 3,785 | 3,684 | 101 | 0.801 | 0.400 | 0.4, 0.5, 0.67, 0.75, 1, 1.125 |

These counts are over all 98 sessions. A trial whose go cue came late is one whose delay an early
lick restarted, and decision 7 keeps it out. One -1.6 s Full trial holds no pulse (T-F07).

In the model the pulse adds g(t) to the drift over its 0.4 s on a Full trial and half that on a
Mini one, toward the lick-right well. The light is on vS1, so ALM's recorded cells are not
suppressed. Each condition, onset by strength, is scored on its own trials, and the score is
summed over them, which is not pooling one into another.

## 4. Exclusions from every analysis set

These trials stay in the processed files. Every analysis set excludes them by the rule named,
applied at analysis time, and reports the count per session (`reading.finkelstein_rows`).

- Plain trials enter the decode only when correct or incorrect, since the coding direction is
  built from correct trials and the drift from both (D-89). A distractor trial's outcome is locked,
  so no outcome rule can apply to it, and it enters whatever its outcome.
- Every trial needs the 2 s delay within 0.01 s, 40 units recording (decision 6), and a known
  instructed side and go cue.

The card's sessions table gives each session's counts by trial type, and its section Trial timing
the 36 trials whose delay is shorter than 1.95 s, stored as measured (T-F07).

## 5. Held-out lock

The lock keeps the observed outcome of every distractor trial away from every analysis until the
held-out score is computed. It is built and tested before the tag.

The list file is `prereg/bio_phase1_finkelstein_heldout.tsv`. It is UTF-8 text with tab-separated
columns `dataset`, `session_id`, `trial_id` and `half`, one header row, then one row per trial,
sorted by session id and by trial id as an integer, and it ends with a newline. It holds every
distractor trial of every ALM session, every trial whose `perturbed` field is true in the 72
processed sessions whose units lie in ALM (FK10, the card's section Areas), with no exclusion rule
applied, so the list and its hash never move when a decision moves. The lick-right trials whose
sample pulse is the instruction at another power, and `r_NoAudCue`, are blinded but carry no
distractor, `perturbed` false, and are not listed (the card's table under Blinding). The script
that writes the list reads no outcome field, and Finkelstein's processed files hold none for a
listed trial.

`dataset` is `finkelstein2021`. `session_id` is the processed file's name without its extension,
such as `sub-353936_ses-20170617`, and `trial_id` the trials table's `trial_id`.

`half` is `fit` or `score`. Within each session the listed trials are grouped by instructed side,
`lick_side_instructed`, and by trial type, `perturbation_label_raw`, which names the onset and the
strength. One NumPy `default_rng` per session is seeded with the first 8 bytes, read as a
big-endian unsigned integer, of the SHA-256 of the UTF-8 text `finkelstein2021/session_id`. The
groups are taken in sorted order of side and then type, and each group's trials, in ascending
trial id, are put in the order of that generator's `permutation`. The first half of each group's
order, rounded down, is `fit` and the rest `score`. Every listed trial of S5 is `fit` by rule
(D-172). This is v2's seeded rule and rounding rule with the trial type in place of v2's site.

The SHA-256 of the list file, its count and its fit and score halves are recorded here when the
list is built, before anything is fitted on Finkelstein.

- List file: `prereg/bio_phase1_finkelstein_heldout.tsv`, its count recorded when built.
- SHA-256: recorded when built.

The lock is enforced as v2's is, in `intention.bio.data.format.read_session`, which checks the list
file's hash on every read of a Finkelstein session and returns `locked` for every listed trial's
outcome fields. One function returns real outcomes, `intention.bio.data.lock.listed_outcomes`,
which for Finkelstein reads each score-half trial's outcome and actual lick side from the session's
verified raw file, given the score half's trial ids only, and is imported by
`intention.bio.score.heldout` and by no other module. The exempt function
`intention.bio.score.heldout.score_held_out` passes them to the scoring step of section 7, and
only the secondary outcome reads them. It is not called on Finkelstein until Aarushi writes
"score" in chat. The tests are v2's, pointed at Finkelstein's list, its hash and a fixture session.

## 6. Reserved

## 7. Outcomes

### Primary: the pooled held-out path likelihood of the gate form over neither

For each scored trial of the primary set, the score half's distractor trials at the early and late
onsets and its plain trials, a trial's score under a form is the filter's log-likelihood of its
delay bins after the first given the first (decision 13), with the form's drift and gain fitted on
the fit half and the session's sigma. The score is summed over trials, conditions and sessions.

The margin is gate's pooled score less neither's, reported raw and less the difference in
parameters, 1 (decision 15). Its interval is the 95% percentile interval from 1,000 bootstrap
resamples of sessions, the fit held fixed (section 9).

The rule for passing. The gate passes only on both parts together.

- Its penalised margin over neither has an interval clear of zero, wholly above it.
- Its fitted gain at the delay's end is below its fitted gain at the delay's start.

Either part failing is a fail.

What the toy shows about this rule. On the gate truth's 32 twins, Chen's static store with the
push's gain falling to 1/10 at 1 times the cue, the gate form's penalised margin over neither is
342.7, 117.8 to 659.0, and its fitted gain falls from 4.146 at the delay's start to 0.161 at its
end (the path report's section The gate truth). On the depth truth's 35 twins, where nothing
detectable changes through the delay, the gate form's margin is 2.1, -9.2 to 14.0, and its fitted
gain rises, from 1.691 to 1.978, so the gate fails both parts there (the path report's section The
depth truth). The gate form passes at every size of the size curve, from 8 twins up (section 9).

### If the gate fails

The gate fails when it does not pass the rule above, on either part. The primary result is
reported as found, with both parts and the raw and penalised margins. The secondary outcome is
read as planned, and no setting in section 1 changes. A failure reopens no decision in this file.
Any change for later work is a new preregistration with its own tag.

### Secondary: the flip share by onset against the gate form's prediction

On the score half's lick-left distractor trials, by onset, early and late, the share that ends in
a right lick, counted as S5's table counts it, over the trials with a response and no early lick,
beside the share the gate form predicts from its fit-half parameters. It is descriptive, with no
pass rule, and is read inside the scoring step, since only that step receives a score-half trial's
outcome (section 5).

S5's one-session table is the fit-half reading, read before this draft from the stored outcomes
with no fitting: 35 of 55 early-delay trials and 25 of 63 late-delay trials end in a right lick,
64% and 40%, against 19 of 51 lick-left trials with no distractor, 37% (the scouting note's table
of S5). S5 is in the fit half by rule and is never scored (D-172).

## 8. Estimator

The steps run in this order on each session of the primary set, and then pooled. The toy ran the
same steps on its twins (`intention.bio.toy.v2.finkelstein_path`,
`scripts/bio/run_toy_finkelstein.py`).

1. The training split, half the plain correct trials, drawn equal by side with the session's seed
   (decision 2). The other plain correct and incorrect trials are the drift trials.
2. The tuning curves, on the training trials only (decision 9). The fit and score halves' trials
   are decoded with the instrument built from the plain trials and never help build it.
3. The emissions on the grid, each delay bin's Poisson log-likelihood at the 401 positions
   (decision 9).
4. The multi-lag sigma and R on the drift trials (decision 10). A session whose
   intercept-to-slope ratio exceeds 200 bins is flagged noise-unreliable, stays in the pooled
   score, and the score is also reported without the flagged sessions (v2 section 8, D-119).
5. The halves (decision 11) and the spline's range (decision 12).
6. The four forms fitted through the filter on the fit half (decisions 13, 14 and 17).
7. The scores on the score half and the bootstrap: 1,000 resamples of sessions, the fit held
   fixed, the 95% percentile interval of each margin.

The path report is the evidence for the estimator as a whole: its pass conditions under D-187 on
both truths and at each size of the curve.

## 9. Pooling and the minimum pooled count

The score is summed over sessions and conditions. The gate's margin over neither is the
difference of the pooled sums, and its interval the 95% percentile interval from 1,000 bootstrap
resamples of sessions.

The minimum is 8 sessions. It is the smallest size of the toy's size curve, at which the gate form
passes on the gate truth and the depth form is not clear of zero: a penalised margin of 65.6, 5.2
to 150.5, on 8 twins whose score halves hold 1,020 trials, 857 of them distractor trials, 368 at
the early onset and 489 at the late (the path report's sections The size curve, The pass
conditions under D-187 and The scored trials).

The expected margin at 32 twins, the gate truth's full set, is 342.7, 117.8 to 659.0, on 3,868
scored trials, 3,107 of them distractor trials (the same sections).

Finkelstein's primary set holds 48 scored sessions (decision 8), above the minimum. Its score
half's count is recorded with the list (section 5).

There is no per-session test.

## 10. Sensitivity analyses

Every analysis here runs after the primary outcome and is reported as a sensitivity analysis. None
is used to choose a value.

- The depth form and the both form, constrained to deepening (D-186), fitted and scored as the
  primary's forms are, each reported with its raw and penalised margin over neither and its fitted
  ratio, without a pass rule. Depth is not testable on this dataset. On the toy's depth truth,
  Chen's store deepening to 10 times its start over the delay, the depth form's penalised margin
  over neither is -0.9, -2.8 to 0.8, at its bound of ratio 1, and without the bound it fitted a
  ratio of 0.740 against the true 10, at 1.1, -35.4 to 34.6 (the path report's section The depth
  truth, `reports/toy/toy_finkelstein_path.md`'s section The depth truth). On the store,
  deepening leaves the distractor trials unchanged: at depth ratio 10 a right lick ends 53.1% of
  early and 61.0% of late distractor trials against 52.4% and 60.9% on the static store at a
  constant gain (`reports/toy/toy_finkelstein_store_sweep.md`, its table of flips).
- The spline's range rule. Decision 12 takes the 5th to 95th percentile, the Finkelstein
  instrument's rule, because a few sessions of high read sigma stretch v2's 1st to 99th far past
  the wells (D-181). v2's range is reported beside it once. On the toy's gate truth the two were
  -2.40 to 2.68 and -4.12 to 4.62 (the path report's section The gate truth).
- The primary without the noise-flagged sessions (section 8, step 4).

## Known limits

- The toy's pass conditions were amended after their first result. D-185's run failed both
  halves. D-186 then bound the depth and both forms to deepening, since the unbound depth form had
  taken part of the gate's effect by fitting a landscape that shallows, ratio 0.452, and moved the
  pass rule to the gate half alone, since no deepening was detectable. D-187 then read the depth
  form's condition as not clear of zero, since a form at its bound sits at minus its penalty. All
  three are in the ledger, with D-185's record kept (`reports/toy/toy_finkelstein_path.md`).
- The toy's decode reads sigma at 0.619 to 0.717 of the true sigma on Chen's store at m = 1, a
  known limit of the toy decode, reported in its tables (D-184, the store sweep's table). At m = 1
  the toy reads no sigma from 13 to 15 of its 49 twins, and 17 twins of the gate truth have no
  path session (the store sweep's report, the path report).
- The toy's landscape is Chen's fitted store, each trial held at its instructed side's stable point
  through the sample, since the toy's cue overshot the store's wells (D-183).
- A Mini pulse is taken as half a Full one. The files' Mini powers run from 0.4 to 1.125 mW against
  Full's 2.25 and 3 mW (T-F03, the card's section The distractors).
- The sample epoch is 0.7 s in the files and 1 s in the preprint, the presample onset 3.8 s before
  the go cue against 3.5 s, and the trials table's `photostim_onset` is not read (T-F02, T-F04,
  T-F06).
- No licence is stated on the deposit (T-F01, D-171).
- S5's table is one session's, read before this draft, and goes to the fit half by rule (D-172).

## Questions for the statistical review

1. The bootstrap rule. The draft resamples whole sessions 1,000 times and asks the 95% percentile
   interval of the gate's penalised margin over neither to be wholly above zero, together with a
   falling fitted gain. Is resampling sessions of unequal size, with the fit held fixed, the right
   interval? On the toy's 32 gate-truth twins it was 117.8 to 659.0 (the path report).
2. The minimum pooled count, 8 sessions, read from the toy's size curve at its smallest size. Is a
   minimum read from a toy's size curve, whose smallest point passes, defensible when no smaller
   size was run?
3. The penalty. Each form pays its parameter count, 1 more for gate than for neither. Is a count
   of parameters the right penalty for a held-out likelihood whose difference on the toy runs to
   hundreds?
4. The amendments after results. The toy's pass conditions moved twice after their first result
   (Known limits). Does the gate's pass rule, fixed here before anything is fitted on Finkelstein,
   stand apart from them?
