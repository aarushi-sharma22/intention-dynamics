# Bio model Phase 1 v2, the store on Chen 2021: preregistration draft

## Status

Draft, not frozen. This is a new preregistration with its own held-out lock, hash and tag. It is
not an amendment of `prereg/bio_phase1.md`, called v1 below, which stays frozen at the tag
`prereg-bio1-v1` with its two amendments.

Before the tag, every decision of section 1 is fixed at the value given there, the lock is built
and tested, which #158 did (D-157), the list file's hash is recorded in section 5, which it is,
and Aarushi approves the draft after its read-through
(`docs/bio/2026-10-24_prereg_v2_review.md`). From the tag onward this file changes only by dated
amendment sections at its end, each naming what changed and why and confirming that the held-out
scoring function has not been called on Chen.

v1 was scored once, on Inagaki 2019, and the store failed (D-131,
`reports/bio/inagaki_fit/results_note.md`). Over 503 held-out silenced trials in 19 sessions its
margin over single_well was -107.6, 95% interval -161.3 to -61.9, a likelihood ratio of 41.4 less
a penalty of 149.0 paid by nineteen per-session splines, and over cue_driven 11.8, -45.8 to 66.5.
Under v1 a failure reopens nothing in it, and later work takes a new preregistration (D-129). This
is that preregistration, the second test of the store, on Chen 2021.

The model is v1's. One equation, dz = f(z) dt + sigma dW, carries the planned lick through the
delay as a position z. The store is a landscape whose drift f holds two wells with a ridge
between them, and it is compared with the same two rivals, single_well and cue_driven. Margin and
lifetime are the law's quantities. What is new is the instrument, which the v2 toy validated, and
the dataset, Chen's standard-task sessions. The instrument changed for the reasons the v2 toy
report gives (`reports/toy/toy_v2_report.md`, section The instrument, as it changed). A
landscape shared across sessions and fitted on decoded pairs beat single_well on single_well's own
data, while on the same twins' true positions it did not (T-T22). A grid forward filter that
models each bin's measurement replaced the subtraction of reading error (D-144). Comparing the
number and kind of stable points by shape class (D-148), under a pass rule with two counts (D-152,
D-153, D-155), made every control hold on the first and the monotone toy, and on the realistic
toy from 30 twins up.

The stages of the Chen fit that read no outcome ran before this draft was approved, under D-158,
at commit 650ea8e, from 16:58 to 17:16 BST on 24 October. Their record and stage note are in
`reports/bio/chen_fit/` (#163). The held-out scoring function is not called on Chen until this file
is approved and tagged and Aarushi writes "score" in chat.

Where this draft and the ledger disagree, the ledger as it stood at 650ea8e is the plan until
Aarushi rules, and the read-through note lists each place.

## 1. Decisions that must be fixed before fitting

Each value is either v1's, carried where the v2 toy did not change it, with v1's table, or new,
with the v2 toy report's table. "The toy report" below is `reports/toy/toy_v2_report.md`, and
"the card" is `reports/data_cards/chen2021.md`.

| # | Decision | Value | Source |
|---|---|---|---|
| 1 | Time bin width | 50 ms. Carried from v1. | v1 section 1, decision 1 (D-114, T-T17) |
| 2 | Training share of the undisturbed correct trials, which build the coding direction and the tuning curves | 50%, drawn equal by side with a seed from the session's id, and every trial projected. Carried from v1. | v1 section 1, decision 2 (D-89) |
| 3 | The window that counts as the plan held | The last 600 ms of the delay. Carried from v1. | v1 section 1, decision 3 (D-89) |
| 4 | The read | Causal: a position is read from bins up to its own only. The forward filter of decision 13 is causal by construction. Carried from v1. | v1 section 1, decision 8 (D-108) |
| 5 | The light's timing on each trial | Rule C6 on Chen's laser trace, with v1's thresholds: 10% of the peak for on, 90% for full power, a floor of 0.1 mW below which a trial holds no light, and 2 ms below the 10% line before a rise counts. Light off is the end of the ramp. Carried from v1. | v1 section 1, decisions 6 and 9 (D-66, D-81), loader rule CH6, the card's section Silencing by site and power |
| 6 | Units recording a trial | At least 40, applied per trial. Carried from v1. | v1 section 1, decision 5 (D-72, T-T14) |
| 7 | Which units enter | Every unit in the files, a unit outside its recording span counted as missing on that trial and never as silent. Carried from v1. | v1 section 1, decision 10, and v1's Amendment 1, item 9 |
| 8 | The primary set | Chen's standard-task sessions whose undisturbed decode has a multi-lag sigma: 58 of the 59 standard-task sessions. BAYLORGC12_2018_04_03 has no sigma. | The card's section Tasks (59 standard-task sessions), the toy report's section The twins (58 standard-task twins), D-123 |
| 9 | The coordinate | The tuned decode on a grid of 401 positions from the 0.5th to the 99.5th percentile of the training bins' projected positions, rescaled so that the training trials' mean over the last 100 ms of the delay is +1 on right trials and -1 on left. Each cell's tuning curve is its mean binned rate against Route A's projected position on the training trials, over the trials it records, smoothed by a Gaussian kernel of standard deviation 0.1 and floored at 0.1 Hz. Each bin's emission is the Poisson log-likelihood of its counts at each grid position over the units recording that trial. | v1 section 8, the position (D-107), D-144, the toy report's section The instrument, as it changed |
| 10 | Sigma and R | Per session, from the line through the variance of the decoded position's change against lag, lags 1 to 8, on the undisturbed drift trials' bins in the last 600 ms of the delay: sigma from its slope, R half its intercept. Sigma is held fixed in the filter. A session whose slope is not positive has no sigma and no fit. | D-123, D-125, the card's section The reading error R |
| 11 | The fitting trials | The fit half's recovery phases, from the first bin that starts at or after each trial's own light off to the go cue, and the undisturbed drift trials' bins in the last 600 ms of the delay, both at full weight. | D-133, D-145, the toy report's section What v2 can take from this |
| 12 | One landscape across sessions | One drift for each model, shared across the sessions in the rescaled units of decision 9, with each session's own sigma, fitted by maximising the pooled filter likelihood of the fitting trials. Its range runs from the first to the last kept bin centre of the shared fit on the decoded recovery pairs, whose 25 equal bins span the 1st to 99th percentile of the pairs' start positions, a bin with fewer than 20 pairs dropped. | D-132, D-144, D-145, the toy report's section Stage 4, the realistic toy at Chen's sizes, and `Settings.bins` and `Settings.min_pairs` in `intention.bio.toy.routes.projection` |
| 13 | The path likelihood | The grid forward filter: for each trial the log-likelihood of its later bins given its first, the transition from bin to bin the Gaussian step of the equation with the model's drift and the session's sigma, integrated over each grid cell, the mass beyond the grid's ends going to its end points. Every model is scored on the same emissions. | D-144, the toy report's section The instrument, as it changed |
| 14 | The three shape classes | Cubic B-splines with the same 10 coefficients on equally spaced knots over the range of decision 12, with the same smoothing, fitted the same way: the store free, single_well with coefficients that never rise, so one drift that only decreases, and cue_driven one such drift per cue side. single_well and cue_driven start from single_well's line -k z fitted through the filter, and the store from single_well's fit, which it holds as a special case. | D-148, the toy report's sections The instrument, as it changed, and Stage 4 |
| 15 | The penalty | A model's effective degrees of freedom are the store's 10 coefficients and, for a constrained fit, its distinct coefficient values, as for an isotonic fit. The margin over a rival is reported raw and less the store's edf over the rival's. Against cue_driven that difference is negative and is applied as computed. | D-148, D-152, D-156, T-T31 |
| 16 | The rule for passing | Section 7: both counts of D-152, the penalised margin's interval clear of zero against every rival and the store's fit holding two stable points with one unstable point between, inside the binned range, each stable point with binned data on both sides. | D-152, D-153, D-155, the toy report's section The instrument, as it changed, its table of the pass conditions |
| 17 | The push in the toy | Per site, from the behaviour the papers report on silenced trials: on bilateral trials a pull toward zero, on one-sided trials a force toward the lick on the silenced side. The strengths reproduce Li 2016's 51.4% and 70.3%, Chen 2021's fall from 83.9% to 77.3% and Inagaki 2019's 6.80-point fall at 0.3 mW. It sets the toy that validated the instrument and enters no fit or score on Chen (section 3). | D-141, T-L28, T-C17, T-I30, the toy report's section The push, from what the papers report |
| 18 | Weight of undisturbed pairs and an entry rule on R | None. With the spline fitted through the filter, w has no role and is dropped. The entry rule on R is replaced by the measurement model, so no session is left out for its R. | D-144, D-145, the toy report's section What v2 can take from this |
| 19 | The reversed-task secondary | Two versions of the cue_driven rival, D-148's one falling drift per cue side, fitted once on the primary set's fitting trials, where the two coincide. The lick-indexed version gives each trial the drift of its instructed lick's side. The cue-indexed version gives it the drift of the side its pole position names under the standard task's mapping, posterior for lick right and anterior for lick left. Chen's files store no pole position per trial, so a trial's pole position is read from its instructed lick through its session's task, `obj.task`, with the mapping the paper states for that task (T-C21): the standard task's in the reversed tactile stimulus task, so there the two versions coincide, and the reverse in the reversed contingency and fully reversed tasks. Both versions are scored on the reversed-task sessions' score half, under the lock, each session's instrument built as decisions 9 and 10 build it. The secondary reports, per task and pooled over the fully reversed and reversed contingency tasks, the margin of the lick-indexed version over the cue-indexed, with its 95% percentile interval over 1,000 bootstrap resamples of sessions. The reversed tactile stimulus task is identical to the standard task by construction, so it is left out of the pooled figure and keeps its row, marked identical by construction, margin zero. It is descriptive, with no pass rule, and says whether the well follows the plan or the stimulus. Each task's scored count is reported against the minimum of section 9 and marked when below it. | D-160, D-162, T-C21, the card's section Tasks |

## 2. Fixed so far

- The reproduction steps copy the authors' selection exactly, for Inagaki 2019 as v1's section 2
  states (D-46) and for Li 2016's unit selection (D-69). Both stand unchanged.
- Chen is blinded at load. A trial is silenced when its PhotostimulationType is not 0, NaN
  included, or its StimTrials row is set. Its outcome rows are dropped as the file is read, and
  its `outcome` and `lick_side_actual` are written `locked` into the processed files (loader rule
  CH2, Aarushi's ruling of 22 October on #136, the card's section Blinding). All 24,642 silenced
  trials read `locked`, and `tests/bio/test_chen_blinding.py` checks every file.
- The exclusion rules CE5 to CE8 apply to every analysis set, with the counts of section 4
  (D-137).
- Early-lick silenced trials are kept. v1's Amendment 1 put early-lick trials out, since on
  Inagaki an early lick left the inferred light off blank. Chen's files hold no lick time apart
  from the outcome rows: the card's data dictionary, built from all 135 files, lists no lick
  field, and the only lick information is trialTypeMat's LickEarly row, which CH2 drops for a
  silenced trial. So no early-lick silenced trial can be found without reading an outcome, and
  they stay in. This is a difference from v1's Amendment 1.

## 3. Silencing as a model input

Chen's light is measured on each trial's laser trace by rule C6 (loader rule CH6): its onset, its
time at full power and its ramp. Over the silenced trials the medians are, by site (the card's
section Silencing by site and power):

| site | code | trials | peak (mW) | onset from delay start (s) | full power (s) | ramp (s) |
|---|---|---|---|---|---|---|
| left ALM | 1 | 7,842 | 4.43 | 0.004 | 0.610 | 0.153 |
| right ALM | 2 | 8,496 | 4.43 | 0.004 | 0.610 | 0.153 |
| both ALM | 3 | 8,252 | 13.70 | -0.001 | 0.620 | 0.160 |

Each site is its own condition, at its own power, and no condition is averaged into another. The
52 trials coded NaN and others are excluded by CE6. Summing the path score over conditions, each
scored on its own trials, is not pooling (section 7).

In the model the light acts on the recorded cells and on the position. The cells on the silenced
side or sides are suppressed, and the position takes a force per site and direction set from the
papers' reports of the mice's silenced behaviour, a pull toward zero on bilateral trials and a
force toward the lick on the silenced side on one-sided trials (decision 17, D-141). The estimator
reads no bin under the light. It fits the recovery phases from light off and scores bins from
light off, so no push is fitted on Chen and none enters the score. The push's settings matter to
the toy that validated the instrument, where Li's and Chen's settings were both run (the toy
report's section Stage 4).

The light's waveform is descriptive metadata only (v1 section 3, D-78).

## 4. Exclusions from every analysis set

These trials stay in the processed files. Every analysis set excludes them by the rule named,
applied at analysis time, and reports the count. `intention.bio.data.chen2021.analysis_exclusions`
implements the rules, and the card's sessions table gives each rule's count per session in its
column "excluded CE5 / CE6 / CE7 / CE8, union".

| Rule | Decision | Excludes | Trials | Sessions with any |
|---|---|---|---|---|
| CE5 | D-137 | Non-performing trials, GoodTrials 0 (T-C10) | 8,080 | 135 |
| CE6 | D-137 | A PhotostimulationType the description lists only as NaN and others (T-C04) | 52 | 2 |
| CE7 | D-137 | Performing silenced trials with no light measured in the trace | 1 | 1 |
| CE8 | D-137 | Silenced trials whose trace ends before the light is off | 58 | 47 |

CE5 and CE6 overlap on 51 trials, all in BAYLORGC90_2019_11_21, so the four rules remove 8,137
trials together (the card's section Analysis exclusions ruled by Aarushi).

### The model fit's analysis set

The fit applies these steps after the rules above and reports each one's count per session
(`intention.bio.fit.chen`, `intention.bio.fit.reading.chen_rows`). Undisturbed trials enter only
when correct or incorrect, since the coding direction is built from correct trials and the drift
from both (D-89). Only trials at Chen's 1.7 s delay enter, as v1's Amendment 1 kept the silenced
trials' delay. A trial needs 40 units recording (decision 6), a known instructed side and go cue,
and, when silenced, a light off measured in the trace and a site of left, right or both ALM. A
unit outside its recording span is missing on that trial (decision 7).

Over all 135 sessions these steps remove from the undisturbed trials 3,459 not correct or
incorrect, none for the delay and 9 for decision 5 (the card's section The reading error R). On
the score half of the primary set they remove 472 by CE5 to CE8, 179 for the delay and 1 for
decision 5 (`scripts/bio/count_chen_scored.py`). The files give no reason for those 179 trials'
other delays, and the delay rule stands (T-C20, D-161). The fit half's counts per session are in the
Chen fit's stage note.

## 5. Held-out lock

The lock keeps the observed outcome of every silenced Chen trial away from every analysis until
the held-out score is computed. It was built in #158 and is recorded as D-157.

The list file is `prereg/bio_phase1_v2_heldout.tsv`. It is UTF-8 text with tab-separated columns
`dataset`, `session_id`, `trial_id` and `half`, one header row, then one row per trial, sorted by
session id and by trial id as an integer, and it ends with a newline. It holds every silenced
trial of every Chen session, every trial whose `perturbed` field is true, in all 135 processed
sessions with no exclusion rule applied, so the list and its hash never move when a decision
moves. It holds 24,642 trials, 12,028 in the fit half and 12,614 in the score half.
`scripts/bio/build_heldout_list.py --v2` writes it through `lock.write_v2_list`, which reads no
outcome field, and Chen's processed files hold none for a silenced trial.

`dataset` is `chen2021`. `session_id` is the data-structure file's name without
`data_structure_`, such as `BAYLORGC85_2019_08_02`, and `trial_id` the trials table's `trial_id`,
the authors' id from `trialIds`.

`half` is `fit` or `score`. Within each session the listed trials are grouped by instructed side,
the trials table's `lick_side_instructed`, in which `unknown` is a group of its own, and by site,
its `perturbation_site`, which maps one to one onto the silencing code. One NumPy `default_rng`
per session is seeded with the first 8 bytes, read as a big-endian unsigned integer, of the
SHA-256 of the UTF-8 text `chen2021/session_id`. The groups are taken in sorted order of side and
then site, and each group's trials, in ascending trial id, are put in the order of that
generator's `permutation`. The first half of each group's order, rounded down, is `fit` and the
rest `score`. In each of the 586 odd groups among the 1,056 the extra trial goes to the score
half, which is why the score half holds 12,614 trials and the fit half 12,028. This is v1's
seeded rule and rounding rule with the site in place of v1's silencing label.

The SHA-256 of the list file is recorded here and in D-157, and the lock checks it on every read.

- List file: `prereg/bio_phase1_v2_heldout.tsv`, 24,642 trials.
- SHA-256: `ceb806241c0e29020775118b1a7e55ae773e920bfeba263ee79092cfca0d10df` <!-- pragma: allowlist secret -->
- Committed in 0e15ceb at 16:27:27 BST on 24 October 2026, before anything was fitted on Chen.

The lock is enforced in `intention.bio.data.format.read_session`, the one function analyses use
to read a processed session. On every read of a Chen session it computes the v2 list file's
SHA-256 and compares it with the hash D-157 records, read by `lock.recorded_v2_sha256`, and it
raises `LockError`, returning nothing, when the file is missing or the two differ. For every
listed trial it returns `outcome` and `lick_side_actual` as `locked`.

One function returns real outcomes: `intention.bio.data.lock.listed_outcomes(dataset,
session_id)`, which returns each score-half trial's id with its `outcome` and `lick_side_actual`,
and never a fit-half trial's. Since Chen's processed files hold no silenced outcome, for Chen it
reads them from the session's verified raw file through `intention.bio.data.chen2021.
_unblinded_outcomes`, given the score half's trial ids only. `listed_outcomes` is imported by
`intention.bio.score.heldout` and by no other module, and `_unblinded_outcomes` is used by the lock
and by no other module. The exempt function `intention.bio.score.heldout.score_held_out(dataset,
session_id, score)` passes the outcomes to `score`, the scoring step of section 7. It is not called
on Chen until Aarushi writes "score" in chat.

The tests are in `tests/bio/test_heldout_lock.py` and `tests/bio/test_chen_blinding.py`, and CI's
bio job runs them on every push. The fixture tests point the lock at a fixture session counted as
a v2 dataset, a fixture list and a fixture decision log, with v1's list pointed at a missing file
so that a read which consulted it would fail.

- `test_v2_listed_outcomes_are_refused`: `read_session` returns `locked` in both outcome fields of
  every listed fixture trial and the stored values in every other trial.
- `test_v2_the_scoring_function_receives_the_score_half`: `score_held_out` passes `score` the
  outcome fields of every score-half fixture trial and of no fit-half trial.
- `test_v2_a_changed_list_is_refused`: after one row of the fixture list is changed,
  `read_session` raises `LockError`.
- `test_the_v2_list_file_hash_matches_d157`: the SHA-256 of `prereg/bio_phase1_v2_heldout.tsv`,
  recomputed, equals the hash D-157 records.
- `test_a_dataset_blinded_at_load_reads_the_score_half_from_its_raw_file`: for a dataset blinded
  at load, `listed_outcomes` sends the raw reader the session's source file and its score-half
  trial ids only.
- `test_the_score_half_reader_returns_only_the_trials_asked_for`: on synthetic rows, the raw
  reader returns the outcomes of the trials asked for and no other.
- `test_only_the_scoring_module_imports_listed_outcomes`: no module under `src/intention` other
  than the scoring module imports `listed_outcomes`, none other than the lock uses
  `_unblinded_outcomes`, and none outside the Chen loader uses its raw row reader.
- `test_the_v2_list_is_rebuilt_with_its_recorded_hash`, a slow data test: the list rebuilt from
  the processed files has D-157's hash.
- `test_the_fit_record_touched_no_score_half_trial`, in `tests/bio/test_chen_fit.py`: no trial
  the Chen fit's record says it read is in the score half, and every silenced trial it read is in
  the fit half.

The fit half enters only through its recovery phases, the recorded activity from the measured
light off to the go cue, and its outcome fields are never returned. The score half is scored by
the primary outcome from its recorded activity, and its outcome fields reach only the exempt
function.

## 6. Reserved

## 7. Outcomes

### Primary: the pooled held-out path likelihood

For each score-half silenced trial of the primary set, the scored bins are those of the last 600
ms of the delay that start at or after the trial's light off. On Chen the light is off about 0.93
s before the go cue, the medians of section 3 summed from the delay's start, so every bin of the
window is scored. A trial's score under a model is the filter's log-likelihood of its later bins
given its first (decision 13), on the emissions of decision 9, with the model's fitted shared
drift and the session's sigma. The score is summed over trials, over the three sites and over
sessions. The models are fitted on the fitting trials of decision 11 and scored on the score
half, split by the seeded rule of section 5.

The three models are D-148's shape classes (decision 14): the store, free, which can hold two
stable points with an unstable one between, single_well, a drift that only decreases and so holds
one stable point, and cue_driven, one such drift per cue side, standing for the view in which the
position goes where the cue sends it. All three share the emissions, the filter and each session's
sigma. The store holds single_well as a special case, so that comparison is nested. cue_driven,
with a drift per side, is not a special case of the store's one drift, so that comparison is not.

The margin over a rival is the store's pooled score less the rival's, reported raw and less the
store's effective degrees of freedom over the rival's (decision 15). Its interval is the 95%
percentile interval from 1,000 bootstrap resamples of sessions, the fit held fixed (section 9).

The rule for passing (D-152, D-153, D-155). The store passes only on both counts together.

- Its penalised margin's interval is clear of zero, wholly above it, against every rival, and not
  only against the rival with the smaller margin (D-153).
- Its fitted drift holds two stable points with one unstable point between them, all inside the
  range of decision 12, where the zeros are searched, and each stable point has binned data on
  both sides: a bin of the shared fit's 25 holding at least 20 pairs whose centre lies below it
  and one whose centre lies above it (D-155). The count is read as the toy applied it
  (`routes.filtered.two_wells`): exactly two stable points and exactly one unstable point, the
  unstable one between them. A fit with a third stable point fails this count, as the toy's line
  landscape did with three stable points and two unstable ones (the toy report's section What v2
  can take from this, T-T33, D-163).

Seen before the tag. The stages of the Chen fit that read no outcome ran before this file was
tagged (D-158), and their stage note shows the store's drift fitted on the fit half holding three
stable points, at -1.51, 1.49 and 3.51, and two unstable points, at -0.257 and 2.9, inside the
range of -5.18 to 4.04 (`reports/bio/chen_fit/fit_note.md`, #163, run at 650ea8e). This is
recorded here before the tag.

Either count failing is a fail. On the toy the first count alone was not enough: on the first
toy's single_well data under B the margin was clear of zero while the store's fit held one stable
point, which the second count catches (T-T31). Each store fit also reports how often its spline's
slope changes sign inside the range, for the report and not for the rule (D-152).

What the toy shows about this rule. On the first and the monotone toys the four pass conditions
hold: the store does not pass on single_well's or cue_driven's own data and passes on two_wells
under A (the toy report's section The instrument, as it changed, its table of the pass
conditions, T-T31). Read against every rival no verdict changes (T-T34). On the realistic toy at
Chen's 58 standard-task twins, the store passes on two_wells under A with a penalised margin of
347.8, 254.6 to 438.4, over cue_driven in the Li setting and 431.0, 314.5 to 549.0, in the Chen
setting, and on every control it does not pass (the toy report's section Stage 4, both settings'
tables, T-T33). The smallest size at which every control holds is 30 twins (section 9).

### If the store fails

The store fails when it does not pass the rule above, on either count. The primary result is
reported as found, with both counts and the raw and penalised margins. The secondary outcomes are
read as planned, and no setting in section 1 changes. A failure reopens no decision in this file.
Any change for later work is a new preregistration with its own tag. A failure on Chen, after v1's
on Inagaki, is the paper's finding about the bio test and is reported in full (D-126).

### Conditions

The primary score sums over every scored trial at every site. No site is averaged into another,
which section 3 forbids. A secondary table gives each site's score, its scored count and its
margins, and marks a site whose scored count is below the minimum of section 9 as below it on its
own.

### Secondary

Each secondary outcome is read after the primary and changes nothing in it.

- The reversed-task secondary of decision 19 (D-160): whether the well follows the plan or the
  stimulus, read as the margin of the lick-indexed cue_driven over the cue-indexed on the
  reversed-task sessions' score half, per task and pooled over the two tasks in which the two
  versions differ. Its scored counts, the score half's
  silenced trials left by the steps of section 4 in the sessions with a sigma
  (`scripts/bio/count_chen_scored.py`), against the minimum of 30 sessions and 2,074 scored trials:

  | task | sessions with a sigma | scored silenced trials | against the minimum |
  |---|---|---|---|
  | fully reversed | 40 | 3,875 | at or above it |
  | reversed contingency | 14 | 1,042 | below it |
  | reversed tactile stimulus | 21 | 1,447 | identical by construction, margin zero |
  | pooled, fully reversed and reversed contingency | 54 | 4,917 | at or above it |

  The fully reversed task's session without a sigma is BAYLORGC80_2019_07_11 (D-123). In the
  reversed tactile stimulus task the two versions coincide trial by trial (decision 19), so it
  stays out of the pooled figure (D-162).
- The recovery endpoint, as v1 read it: the recovery time from the end of full power to the first
  50 ms bin whose silenced selectivity reaches 80% of the undisturbed trials', each site its own
  condition, with the s.e.m. from 1,000 bootstrap resamples of sessions, read on the tuned decode
  on every fit-half silenced trial with a light off (v1 section 7, v1's Amendment 1, item 16,
  D-105, D-161).
- Endpoint bimodality, as v1 computed it: the share of the undisturbed correct trials' normalised
  endpoints between 0.25 and 0.75, each session's right median at 1 and left median at 0. Only
  undisturbed trials enter, whose outcomes are not locked (v1 section 7, D-105, D-161).

Neither the recovery endpoint nor bimodality reads a trial of the score half.
- Lifetime: the median first passage from each of the store's two stable points to the other,
  over 1,000 runs from each at 1 ms steps, capped at 60 s, under the fitted shared drift and each
  session's sigma, reported per session and as the median over sessions (v1 section 8, D-89). A
  monotone change of coordinate preserves first-passage times exactly (T-T30), so lifetime does
  not depend on the decoder's coordinate.
- The store's margin, the depth of its wells against its ridge in the rescaled coordinate,
  reported as descriptive. Margin in position units depends on the coordinate it is measured in,
  while lifetime does not, so the law's statement of margin needs a definition that survives a
  monotone change of coordinate (D-151, T-T26, T-T30).

## 8. Estimator

The steps run in this order on each session of the primary set, and then pooled
(`intention.bio.fit.chen`, `scripts/bio/run_chen_fit.py`). Each step names the table that supports
it.

1. The training split. Half the undisturbed correct trials, drawn equal by side with the session's
   seed, train the decode (decision 2). The other undisturbed correct and incorrect trials are the
   drift trials. The card's section The reading error R gives each session's training count, and
   the toy report's table in the section The twins compares the twins' training counts with
   Chen's median of 97.
2. The tuning curves, on the training trials only, over the trials each unit records (decision 9).
   The same instrument gives the card's R and the nuisance table's (`intention.bio.fit.reading`),
   and the fit returns their values.
3. The emissions on the grid: each bin's Poisson log-likelihood at the 401 positions, over the units
   recording that trial (decision 9). The fit half's silenced trials are decoded with the
   instrument built from the undisturbed trials and never help build it, and no score-half trial
   is binned before scoring.
4. The multi-lag sigma and R (decision 10). Each session is reported with its intercept-to-slope
   ratio, and a session whose ratio exceeds 200 bins is flagged noise-unreliable, stays in the
   pooled score, and the score is also reported without the flagged sessions (v1 section 8, D-119).
   The toy matched each twin's R to its Chen session's within 10% (the toy report's section The
   twins, its table of R by percentile).
5. The forward filter (decision 13). The toy report's section The instrument, as it changed, gives
   its history. Fitted on decoded pairs, the store beat single_well on single_well's own data (its
   first table, T-T22). Through the filter with drift formulas it still did (its second table,
   T-T25, T-T26). With the shape classes and the two-count rule the controls hold (its third
   table, T-T31).
6. The shared spline through the filter, for each shape class (decisions 12 and 14). single_well's
   k and cue_driven's k and c are first fitted through the filter from the shared fit on decoded
   pairs, and single_well's line starts the shapes. Each shape is fitted by L-BFGS-B, at most
   4,000 evaluations, its convergence reported. The toy report's section Stage 4 gives the fits at
   Chen's sizes.
7. The effective degrees of freedom (decision 15). On the first and monotone toys the store's edf
   less cue_driven's was -3 to -9 (T-T31). On the realistic toy it was -2 to -10, over the fits of
   stage 4 and the size curve, read from their records, `reports/toy/runs/
   toy_v2_realistic_stage4f.json.gz` and `toy_v2_realistic_sizecurve.json.gz`.
8. The bootstrap: 1,000 resamples of sessions, the fit held fixed, the 95% percentile interval of
   each margin (section 9).

The pass conditions of section 7 on all three toys are the evidence for the estimator as a
whole: the toy report's table of the pass conditions on the first and the monotone toy (T-T31,
T-T34), its Stage 4 tables on the realistic toy under D-152 as D-153 and D-155 complete it
(T-T33, T-T34, T-T36), and its size curve (T-T35).

## 9. Pooling and the minimum pooled count

The score is summed over sessions and over the sites of section 7. The store's margin over each
rival is the difference of the pooled sums, and its interval the 95% percentile interval from
1,000 bootstrap resamples of sessions (D-113). The store passes under the rule of section 7.

The minimum is 30 sessions and 2,074 scored silenced trials (D-154). It is the smallest size at
which the store passes on two_wells under A and fails on every control, single_well's own data
under A and under B and cue_driven's, in both settings (the toy report's section The size curve,
T-T35). Read on two_wells alone it would be 20 twins and 1,393 scored trials, but at 20 twins the
store also passes on single_well under B.

The expected margin at Chen's 58 standard-task twins, two_wells under A, is 347.8, 254.6 to 438.4,
over cue_driven, the best rival, on 3,826 scored trials in the Li setting, and 431.0, 314.5 to
549.0, in the Chen setting (the toy report's section What v2 can take from this).

Chen's primary set holds 58 sessions. Its score half holds 5,519 listed silenced trials, of which
4,867 are left by the steps of section 4: 1,587 at the left ALM, 1,675 at the right and 1,605 at
both (`scripts/bio/count_chen_scored.py`). That is above the minimum pooled. Each site on its own
is below it.

There is no per-session test. On the toy a single session does not carry the path test: v1's path
test needed 4 sessions at 40 cells to clear zero (T-T14), and v2's instrument needs 30 twins
before every control holds (T-T35). v1's section 11 has no counterpart here.

## 10. Sensitivity analyses

Every analysis here runs after the primary outcome and is reported as a sensitivity analysis. None
is used to choose a value.

- Per-session fits: each session's own shapes through the filter, scored on its own score half
  (D-132).
- A limit on the reversed-task secondary. Each session's coordinate is rescaled so that its
  training trials end at +1 on lick right and -1 on lick left (decision 9), so it is set by the
  instructed lick at the delay's end, and the margin of the lick-indexed version over the
  cue-indexed is read in a coordinate the instructed lick has already set (D-162).
- A per-hemisphere read: the instrument rebuilt from the left hemisphere's units alone and from the
  right's alone, and the primary outcome repeated on each.
- Other delays: Chen's undisturbed trials all sit at the 1.7 s delay (section 4), so there is no
  other delay set and this does not run.
- Route B's count of stable points, the two-instrument check (D-159, amending D-150). After
  scoring, Route B is fitted, for the landscape only, on the ten standard-task sessions of the
  primary set with the lowest R in the card's section The reading error R: BAYLORGC50_2018_12_07,
  BAYLORGC95_2019_12_19, BAYLORGC50_2018_12_13, BAYLORGC87_2019_09_13, BAYLORGC4_2018_03_21,
  BAYLORGC86_2019_08_01, BAYLORGC86_2019_07_31, BAYLORGC86_2019_07_25, BAYLORGC95_2019_12_16 and
  BAYLORGC86_2019_07_26. It runs under its v1 settings: a grid of 16, C held out of the fit, on the
  CPU, for 200 epochs with no stopping rule. 200 is the cap every v1 Route B fit ran under, and
  D-99's seed check ran to it with the stop hook off (D-92, D-93, D-96, D-99). D-98's stopping rule
  is not used (D-162). These decisions are recorded on the branch of #115, not yet in the
  decision log on main. A compute estimate is given before it starts. It reports its count of stable points beside the filter's on the same sessions. On the
  toy the two agreed on two wells only at 100 cells, and on single sessions of 10 to 15 cells they
  mostly disagreed (the toy report's section Route B, the second instrument, T-T32).
- v1's Amendment 2 blur check, run once for the record: per session R, Var(z), k_blur = R / (Var(z)
  dt), the fitted single_well k and the ratio k / k_blur, with the correlation across sessions
  (D-130).
- The Inagaki secondaries, read exactly as v1 registered them and as the v1 results note reports
  them, with no reinterpretation under v2. Inagaki is not rescored (D-135).
- An exploratory read of Inagaki under v2's instrument, after Chen is scored, in a section of its
  own and labelled exploratory, because v1 already used Inagaki's held-out trials (D-135).

## Known limits

- slope_barrier, one interior stable point with a ridge and a wall the drift pushes into, is a
  landscape the instrument cannot tell from two wells. The store's fit reads the wall bowl as a
  second well, and since reading error spreads the decoded positions past the wall, the bowl has
  binned data on both sides (the toy report's section What v2 can take from this, D-155, T-T36).
- The toy's selectivity does not rise through the delay, beside v1's toy having no ramp. No shape
  tried gives Inagaki's rise together with kept memory and a real multi-lag sigma (D-149, T-T29).
- The toy's cells are independent given the position, so it holds no correlated noise, as in v1,
  and every toy cell records every trial, while Chen's units record spans of trials.
- The recovery time the toy is read against is Inagaki's, since Chen's has not been measured
  (D-140, T-T19).
- The push settings rest on the behaviour the papers report on silenced trials, and the one-sided
  strength is the same for both hemispheres, since no paper states them apart (D-141).
- Early-lick silenced trials are kept, a difference from v1's Amendment 1 (section 2).
- Chen's files store no pole position per trial, so the reversed-task secondary reads each
  trial's pole position from its instructed lick through its session's task and the paper's
  mapping (T-C21). In the reversed tactile stimulus task, whose mapping is the standard task's,
  its two versions coincide.
- The decoder's coordinate is monotone but saturates at its edges. Fixed points survive a monotone
  change of coordinate exactly for the deterministic motion and, for the diffusion, up to Ito's
  term, largest where the coordinate bends (T-T26, T-T30).
- The store holds single_well as a special case but not cue_driven, so the comparison with
  cue_driven is not nested and its edf difference is negative (D-156).

## Questions for the statistical review

The same three subjects as v1's: the bootstrap rule, the minimum pooled count and the penalty. Each
is given with v2's current answer and its table.

1. The bootstrap rule. v2 resamples whole sessions 1,000 times and asks the 95% percentile interval
   of the penalised margin to be wholly above zero against every rival, together with the store's
   fit holding two stable points with one unstable between (D-113, D-117, D-152, D-153). Is
   resampling sessions of unequal size, with the fit held fixed, the right interval for a margin
   summed over them? On the realistic toy at 58 twins the interval over cue_driven was 254.6 to
   438.4 in the Li setting (the toy report's section Stage 4, setting Li).
2. The minimum pooled count. v2's is 30 sessions and 2,074 scored trials, the smallest size at
   which every control holds on the realistic toy (D-154, the toy report's section The size
   curve). Is a minimum read from the controls of a toy defensible?
3. The penalty. v2 penalises the margin by the store's effective degrees of freedom less the
   rival's, counting the store's 10 coefficients and each constrained fit's distinct coefficient
   values, as for an isotonic fit, and reports the raw margin beside it (D-148). The store's edf
   less cue_driven's came out from -3 to -9 on the first and monotone toys, since cue_driven's two
   falling splines, one per cue side, hold more distinct coefficients than the store's one spline,
   so that comparison is not nested (T-T31, D-156). Is the difference in distinct coefficients the
   right penalty for a held-out likelihood, and how should a negative one be treated?
