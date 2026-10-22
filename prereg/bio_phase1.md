# Bio model Phase 1, the store: preregistration shell

**Status.** Frozen at the tag `prereg-bio1-v1` once this version is merged (D-127). The
tag's commit, the list file's hash and the time are recorded in `docs/decisions.md`. The
decisions of section 1 are fixed at the values given there (D-115, D-120, D-127), and the
held-out lock of section 5 is in place. From the tag onward this file changes only by a
dated amendment section at its end, which names what changed and why and confirms that the
held-out scoring function has not been called on real data. Amendment 1, of 22 October 2026,
closes the questions the tag left open and makes the fit's choices rules (D-129), and
Amendment 2, of the same day, adds the blur check before scoring (D-130). Beyond them, the
three questions put to Charlie, the bootstrap rule, the minimum pooled count and the nested
penalty, are the only further amendments expected. The primary outcome is the pooled held-out path log-likelihood of
section 7, and switching is a secondary outcome. On the toy, the rival criterion of section
7 passes at 40 and 100 cells and fails at 20 (D-121, T-T14). The held-out scoring function
is not called on real data until Aarushi writes "score" in chat (D-127).

Phase 1a, which built this shell, does no modelling. It computes no choice direction, no
projection, no fit and no bin width. It analyses silenced trials only by counting them
and recording their timing and labels.

## 1. Decisions that must be fixed before fitting

Each value is the one the toy mouse and the pipeline used when this version was written
(D-115), and decisions 7 and 10 were ruled on 22 October (D-127). No table compares the candidate values of decisions
1, 2, 3, 5, 8 or 10 against the truth, because the toy's full grid was stopped before it
reported (D-109, D-113). The candidates are run as sensitivity analyses after the primary
outcome (section 10), and the toy's evidence at the draft values is the Recovery section of
`reports/toy/toy_mouse_report.md`, its error budget under the current instrument, and its
path test (T-T14).

| # | Decision | Status | Issue |
|---|---|---|---|
| 1 | Time bin width for converting spikes to rates | Fixed. Value: 50 ms. Source: 50 ms is the working value because the multi-lag slope was undefined at 20 ms in 1 of 5 sessions at 100 cells on the toy (D-114's pooled test, toy report section D-114's pooled test at 20 ms, T-T17). The value is `Settings.bin_s` in `src/intention/bio/toy/routes/projection.py` (D-89). | #70 |
| 2 | The fraction of undisturbed trials used to build the choice direction, and the fraction projected onto it | Fixed. Value: 50% build the direction, and every trial is projected. Source: `Settings.train_fraction`, D-89 | #71 |
| 3 | The late-delay window that counts as "the plan is held" | Fixed. Value: the last 600 ms of the delay. Source: `Settings.window_s`, D-89 | #72 |
| 4 | The score for comparing the models on held-out silenced trials, and the rule for "beats both rivals" | Fixed. Value: the pooled held-out path log-likelihood of section 7. The store passes when its pooled margin's 95% bootstrap interval over sessions excludes zero, with no further threshold (D-117), and the pooling rule is in section 9. Source: D-115, D-113, D-117 | #73 |
| 5 | The minimum number of units recording a trial, `units_recording`, for the trial to be used. It is applied per trial (D-72) | Fixed. Value: 40 units recording per trial. Source: T-T14, where on two_wells data the path test separated the store from both rivals at 40 and 100 cells and not at 20. Li's median is below it: over Li's 58 analysable sessions the median of each session's median `units_recording`, computed from the sessions table of `reports/data_cards/li2016.md`, is 15.5, and none reaches 40 (its section Units recording a trial, over the analysable set). So no position-based outcome runs on Li (section 9), and Chen is the second dataset for the position-based outcomes (section 11). Over Inagaki's 54 sessions that median, computed the same way, is 37.5, and 23 sessions reach 40 (`reports/data_cards/inagaki2019.md`, the sizes table below its sessions table), and 1,568 of its silenced analysis-set trials, in 21 sessions, have 40 or more units recording, so about 784 silenced trials would be scored at 40 or more units (`reports/data_cards/inagaki2019.md`, section Silenced trials by units recording, added in #124). | #74 |
| 6 | Which moment counts as "light off" for reading the store's position: the end of full power or the end of the ramp-down | Fixed. Value: the end of the ramp-down. Source: D-114's settings and the path test of D-115. In the toy's error budget, fitting the light timing costs 13.7 to 14.2 with light off read at the end of the ramp and -3.6 to -2.9, a slight gain, at the end of full power (T-T11, toy report section Error budget of the switching prediction, the rows 5, light timing). | #75 |
| 7 | Whether our own fits include the 0.1 mW trials that the authors' random-delay example code drops (T-I05) | Fixed. Value: the 0.1 mW trials are their own condition under section 3 and are never pooled with full-power trials. They are reported as a sensitivity set in section 10 and do not enter the primary outcome. Reason: section 3 never pools power levels, and the authors' random-delay example code drops these trials (T-I05), so the primary outcome rests on the powers both we and the authors analyse (D-127). | #76 |
| 8 | The width of the window after light-off over which the store's position is read, chosen on the toy data to be as narrow as the measured timing accuracy allows | Fixed. Value: 50 ms, read from bins up to the end of the window only (D-108). Source: `Plan.read_s` in `src/intention/bio/toy/pipeline.py`, D-89, D-108 | #77 |
| 9 | The thresholds of rule C6, which derives Li's silencing timing from the laser trace: the share of the trial's peak at which light counts as on, the share at which it counts as at full power, and the floor below which a trial holds no light. Since D-81 a fourth: the time below the 10% line that a rise needs | Fixed. Value: 10%, 90%, 0.1 mW and 2 ms. Source: `Thresholds` in `src/intention/bio/laser_rule.py`, D-66, D-81, T-L25. Toy evidence: the Laser threshold sweep section of the toy report, on synthetic traces with noise at the real level. | #88 |
| 10 | Which cell types enter the store's variable in our own fits (D-69) | Fixed. Value: reproductions of the authors' figures use the authors' own unit selection, as section 2 says. The model fit uses all single units that pass the authors' isolation criteria, and section 10 adds a check on putative pyramidal units only, with the spike-width threshold taken from each paper. Reason: a reproduction must copy the authors (D-46, D-69), the fit keeps every well-isolated unit, and the pyramidal-only check shows whether the result rests on cell type (D-127). | #89 |

## 2. Fixed so far

- **The reproduction step copies the authors' selection exactly (D-46).** This holds
  whatever decision 7 settles. The authors' selection is the one their two example `.m`
  files make in the Inagaki archive:
  - trials within each unit's `Trial_range_to_analyze`
  - outcome codes 1 to 4
  - unperturbed trials where `stim_trial_vector` is 0, and perturbed trials where it is
    greater than 1
  - in the random-delay files, the panels by trial type use only trials where
    `delay_dur_id` is 6.

  The reproduction step uses the codes as the authors' code reads them, even where
  T-I05 shows the codes mean different powers in different files.
- **For Li 2016 the reproduction step copies the authors' unit selection (D-69).** Their
  coding direction uses units whose `cellType` includes pyramidal and not FS and whose
  spike trials run from trial 50 to the 50th trial from the end
  (`analyses_scripts/analysis_compile_all_data_bilateral_activityModes.m`, line 171,
  T-L19). This holds whatever decision 10 settles.

## 3. Silencing as a model input

Standing rule (D-47, amended by D-70):
- Silencing enters the model as an input whose strength is the measured peak power where
  a laser trace exists, and the power label where it does not. Li 2016 uses the measured
  peak (rule C6) and Inagaki 2019 the power label.
- Inagaki's labels and Li's measured peaks are not comparable in milliwatts, because the
  silencing methods and opsins differ. The model's push units are therefore relative to
  each system's own separation between options.
- Every power level is its own condition. For Inagaki a power level is the power label.
  For Li a condition is the silencing code, which fixes site and protocol (D-71). The
  measured peak stays per trial as the input's strength, and the Li card reports the
  spread of measured peaks within each code.
- Power levels are never pooled: no condition is averaged into another. Summing the path
  score over conditions, each under its own push, is not pooling (section 7).
- The per-power switching curve, predicted and observed, is a reported figure in its own
  right.
- The light's waveform is descriptive metadata only (D-78). Li's `light_rises_derived` and
  `modulation_hz_derived` and Inagaki's paper-stated `modulation_hz_inferred` (D-79) are
  neither a model input nor a criterion for selecting trials without a separate decision.

## 4. Exclusions from every analysis set

These trials stay in the processed files. Every analysis set excludes them by the rule
named, applied at analysis time, and reports the count it excluded.
`intention.bio.data.inagaki2019.analysis_exclusions` implements the rules. The counts
below are the ones it gives on the processed Inagaki sessions, as reported in
`reports/data_cards/inagaki2019.md`.

| Rule | Decision | Excludes | Trials | Sessions |
|---|---|---|---|---|
| E1 | D-39 | Trials whose raw labels are empty, so their outcome is `unknown` (T-I08) | 18 | 5 |
| E2 | D-40 | Trials whose stimulus label is exactly `_no_sound`, until the authors explain them (T-I10) | 160 | 5 |
| E3 | D-41 | Trials at 0.05 mW (token `005mW`) (T-I25) | 51 | 3 |
| E4 | D-50 | Sample-period stimulation, out of Phase 1 scope (T-I10) | 156 | 5 |

Rule E3 follows the authors. In their judgement the light was ineffective at that
power. Both example code files in the archive say: "don't analyze 0.05mW it was too weak
to have any behavioral effect".

For Li 2016, `intention.bio.data.li2016.analysis_exclusions` implements the trial rules
and `session_exclusions` the session rule. The counts are the ones they give on the
processed Li sessions, as reported in `reports/data_cards/li2016.md`.

| Rule | Decision | Excludes | Trials | Sessions |
|---|---|---|---|---|
| E5 | D-55 | Non-performing trials, `GoodTrials` 0 in the CRCNS file (T-L15, T-L21) | 5,505 | 91 |
| E6 | D-62 | Trials with a negative silencing code: abrupt laser offset, marked DO NOT ANALYZE by the authors (T-L13) | 331 | 3 |
| E7 | D-67 | Performing trials with a silencing code but no light measured in the trace, excluded from both the silenced and the undisturbed sets (T-L23) | 159 | 42 |
| E8 | D-80 | Silenced trials whose laser trace ends before the light does, so their light-off is not measured, excluded from the silenced set (T-L26) | 52 | 29 |

| Session rule | Decision | Excludes | Sessions | Trials in them |
|---|---|---|---|---|
| S1 | D-68 | Callosotomy sessions, out of Phase 1 scope, because Li's Phase 1 role is one-sided against two-sided silencing in an intact brain (T-L24) | 33 | 9,939 |

### The model fit's analysis set

The model fit applies these rules after the exclusions above and decisions 5 and 7, and
reports each rule's count per session (`intention.bio.fit.analysis_set`). Undisturbed trials
enter only when correct or incorrect, since the coding direction is built from correct
trials and the drift from both (D-89). Only trials at the silenced trials' 2 s delay enter,
matching the authors' 2 s panels (section 2, T-I17), so the other delays of the random-delay
sessions stay out of the fit. Silenced trials with an early lick have no inferred light off
(D-82) and leave the set. Their blank timing reveals the early-lick class and not the lick
side, which is the quantity the lock protects. The count they remove is reported per
session.

## 5. Held-out lock

The lock keeps the observed outcome of every silenced trial away from every analysis until
the held-out score is computed (D-127). It is built in `intention.bio.data.lock` and checked
by five tests.

The list file is `prereg/bio_phase1_heldout.tsv`. It is UTF-8 text with tab-separated
columns `dataset`, `session_id`, `trial_id` and `half`, one header row, then one row per
trial, sorted by dataset, by session id and by trial id as an integer, and it ends with a
newline. It holds every silenced trial of Inagaki 2019 and Li 2016: every trial whose
`perturbed` field is true, in every processed session of either dataset, with no exclusion
rule applied. Exclusions and decisions 5 and 7 are applied when an analysis set is built, so
the list and its hash never move when a decision moves. It holds 14,012 trials, 4,293 from
49 of Inagaki's 54 sessions and 9,719 from 90 of Li's 91, the other sessions having no
silenced trial, and 6,711 of them are in the fit half and 7,301 in the score half. `scripts/bio/build_heldout_list.py` writes it
through `lock.write_list`, which reads no outcome field.

Each identifier is as the processed session stores it. `dataset` is the registry's name,
`inagaki2019` or `li2016`. `session_id` is the session's id in its sidecar: for Inagaki the
units file's name without `_units`, such as `HI124_020617`, and for Li the data-structure
file's name without `data_structure_`, such as `ANM255200_20140910`. `trial_id` is the
trials table's `trial_id`: for Inagaki the authors' 1-based trial number, the order of
trials in the units file, as in `Trial_idx_of_spike`, and for Li the authors' id from
`trialIds` in the CRCNS data-structure file. Trial ids are unique within a session.

`half` is `fit` or `score`. Within each session the listed trials are grouped by instructed
side, the trials table's `lick_side_instructed`, in which `unknown` is a group of its own,
and by silencing condition, the trials table's `perturbation_label_raw`: for Li the
silencing code's description, which fixes site and protocol (D-71), and for Inagaki the
trial-type label, which names site, power and timing. One NumPy `default_rng` per session is
seeded with the first 8 bytes, read as a big-endian unsigned integer, of the SHA-256 of the
UTF-8 text `dataset/session_id`. The groups are taken in sorted order of side and then
condition, and each group's trials, in ascending trial id, are put in the order of that
generator's `permutation`. The first half of each group's order, rounded down, is `fit` and
the rest `score`, so the fit half takes the smaller part of an odd group (D-91). In each of
the 590 odd groups among the 1,139 the extra trial goes to the score half, which is why the
score half holds 7,301 trials and the fit half 6,711. The half is a column of the list, so
the file's hash covers the split.

The SHA-256 of the list file is recorded here, and the lock checks it on every read.

- List file: `prereg/bio_phase1_heldout.tsv`, 14,012 trials.
- SHA-256: `3a705a5ee0debb6a7af9b6a0ce606d97af60b0c69440d003493fa9298dd497e2` <!-- pragma: allowlist secret -->

The lock is enforced in `intention.bio.data.format.read_session`, the one function analyses
use to read a processed session. On every read it computes the list file's SHA-256 and
compares it with the line above, and it raises `LockError`, returning nothing, when the file
is missing or the two differ. For every listed trial it returns the outcome fields,
`outcome` and `lick_side_actual`, as `locked`, and no argument turns this off. Every other
field, the units and the spikes are returned as stored, so a listed trial's recorded
activity can be decoded.

One function returns real outcomes: `intention.bio.data.lock.listed_outcomes(dataset,
session_id)`, which reads the session's file and returns, for each score-half trial, its
trial id with its `outcome` and `lick_side_actual`, and never a fit-half trial's. It reads
the file through `intention.bio.data.format._read_unmasked`, which only `format` and `lock`
use. `listed_outcomes` is imported by `intention.bio.score.heldout` and by no other module.
The exempt function `intention.bio.score.heldout.score_held_out(dataset, session_id,
score)` calls it and passes the outcomes to `score`, the scoring step of the switching
outcome of section 7. It is not called on real data until Aarushi writes "score" in chat
(D-127).

The five tests are in `tests/bio/test_heldout_lock.py`, and CI's bio job runs them on every
push. The first three use a fixture session and a fixture list, which the test points the
lock at by setting `lock.LIST_FILE`, `lock.PREREG_FILE` and `lock.PROCESSED_ROOT`.

- `test_listed_outcomes_are_refused`: `read_session` returns `locked` in both outcome fields
  of every listed fixture trial and the stored values in every other trial.
- `test_the_scoring_function_receives_the_score_half`: `score_held_out` passes `score` the
  stored outcome fields of every score-half fixture trial and of no fit-half trial.
- `test_a_changed_list_is_refused`: after one row of the fixture list is changed,
  `read_session` raises `LockError`.
- `test_the_list_file_hash_matches_the_preregistration`: the SHA-256 of
  `prereg/bio_phase1_heldout.tsv`, recomputed, equals the hash recorded in this section.
- `test_only_the_scoring_module_imports_listed_outcomes`: the test reads every module under
  `src/intention` and fails if any module other than `intention.bio.score.heldout` imports
  `listed_outcomes`, or any module other than `format` and `lock` uses `_read_unmasked`.

The fit half enters only through its recovery phases, the recorded activity from light off
to the go cue, the measured light off for Li and the inferred one for Inagaki (D-38), and its
outcome fields are never returned. The score half is scored by the primary outcome from its
recorded activity, and its outcome fields reach only the exempt function.

Pre-lock reproduction (D-105, #120): Phase 1b Stage 2 reproduced Inagaki et al.'s endpoint
split and recovery time on their own data before the lock existed. It projected silenced
trials as the authors did and read outcome codes only to copy the authors' selection
(section 2). It fitted no landscape and predicted no outcome. After the lock, analyses read
listed trials' outcomes as `locked`, so the data cards and the Stage 2 reproduction are not
rebuilt from the processed files.

## 6. Related plans

`docs/bio/phase1b_plan.md` holds the Phase 1b plan (D-48, D-51, D-52). It records how the
silencing window will be measured from the recorded activity, which bears on decisions 6
and 8. It also records two proposals awaiting Charlie's review: two routes to the store's
variable, and scoring against four outcome classes, which bears on decision 4.

## 7. Outcomes

### Primary: the pooled held-out path log-likelihood (D-115)

For each held-out silenced trial and each bin in the decision-3 window from the trial's
light off, measured for Li and inferred for Inagaki (D-38), the score is the log density of the next decoded position given the
current one under a model's fitted drift and noise. The density is Gaussian, with mean the
current position plus the drift times the bin width, and variance sigma^2 dt + 2R, where
sigma is the multi-lag noise and R the reading error, half the multi-lag intercept
(section 8). The score is summed over bins and trials for each model and pooled over
sessions (section 9). The models are fitted on the fitting half, and the held-out trials
are the score half of each session's silenced trials, split by a seeded rule recorded per
session (D-91). The position read is causal: it uses only bins up to the one it reads
(D-108). The positions scored are those the dynamics are fitted on, the unsmoothed tuned
decode, because the forward filter steps with the store's own fitted drift and would shape
the paths it is scored on (T-T14).

The three models are the store, whose drift is A-plus's fitted spline (section 8), and the
two rivals. single_well has a drift -k z. cue_driven is a single well whose centre the cue
sets, drift -k (z - c side), with k and c fitted per session, and stands for the
fixed-representation view, in which the position goes where the cue sends it and nothing
holds it there once the cue is gone (D-120). All three share the noise and the reading
error (D-89, D-115). Every comparison is scored on every bin (D-120, T-T15).

The rival criterion (D-116, D-120). The store's spline contains a linear drift, so on
single_well data the store and single_well are nested and coincide, and the expected margin
between them is zero. That comparison is scored as a likelihood ratio, the store's pooled
path log-likelihood less single_well's, against a penalty equal to the store spline's
effective degrees of freedom summed over sessions (`projection.spline_edf`). With true
positions the store fell short of single_well on its own data by 2.0 to 2.4, the expected
nested result (T-T14, the table's last column). The rival criterion
passes when the store wins on two_wells data, single_well is not beaten by more than the
penalty on its own data, and cue_driven wins on its own data.

What the toy shows about this test (T-T14), at 400 trials per session, sigma 0.3 and 50 ms
bins, with every step fitted. On two_wells data the store beat the best rival by 15.7 at 40
cells, 95% interval 0.8 to 34.7 over 4 sessions, and by 46.4 at 100 cells, 29.1 to 67.6 over
5, and not at 20 cells. On single_well data the store's likelihood ratio over single_well was
-0.5, -4.3 and 10.3 at 20, 40 and 100 cells, within penalties of 19.9, 25.1 and 27.0. On
cue_driven data cue_driven beat the best other model by 84.2, 182.8 and 149.8, every
interval excluding zero. The criterion therefore passes at 40 and 100 cells and fails at
20 (D-121). The ceiling for this test is the true-positions column of T-T14, each model
fitted on the true positions, and not every step true, which is not a ceiling for a binned
likelihood (D-121). With true positions the store beat both rivals on two_wells data by
39.5 to 86.5, while on cue_driven data the store and cue_driven tied, because silenced
trials do not cross to the other side there and a side-blind spline copies the
cue-centred well.

A stated limit (D-122). A cue_driven win on the primary outcome can arise from the rival's
side variable correcting decoding error, as the toy showed: cue_driven tied the store with
true positions and won by 84 to 183 with decoded ones (T-T14). A cue_driven win on real
data is therefore read together with funnelling and the recovery endpoint, which do not
depend on the decoder's bias.

### If the store fails

The store fails when it does not pass the rule of section 9. The primary result is reported
as found. The secondary outcomes are read as planned, and no setting in section 1 changes. A
failure on any dataset does not reopen any decision in this file. Any change for later work
is a new preregistration with its own tag. A failure on both Inagaki and Chen is the paper's
finding about the bio test and is reported in full (D-126).

### Pooling of power levels

The primary path score sums over every scored trial in every full-power condition, with the
push term set per condition, by site and strength. No condition is averaged into another,
which is what section 3 forbids. The score of each condition is reported in a secondary
table, which gives each condition's scored count and marks any below 250 as below the
minimum on its own (section 9). The trials at 0.1 mW stay out of the primary outcome under
decision 7.

### Secondary

- Switching: the predicted class shares of each held-out silenced trial against its
  observed class, in four classes, rewind, pause, recover and switch (D-84, D-91), scored
  pooled across sessions (D-113) as the binary log-likelihood of switch against not switch
  with the four-class confusion beside it (D-91). The per-power switching curve of section
  3 is reported with it. On the toy, per-session switching cannot tell the store from the
  rivals even with every step true, at 200, 400 and 800 trials per session (toy report,
  section The ceiling by trials per session).
- Bimodality: the share of correct trials' normalised endpoints between 0.25 and 0.75, with
  each session's right median at 1 and left median at 0 (Stage 2, D-105,
  `reports/bio/stage2_inagaki_reproduction.md`, section The endpoint split, 0.207 on
  Inagaki's sessions).
- Funnelling (D-116): per session and per side, the across-trial variance of the decoded
  position in each bin over the delay, and the least-squares slope of that variance against
  time within the decision-3 window. The report gives the observed slope and each model's
  predicted sign. For a model with drift f and noise sigma, the variance of one side's
  positions changes at the rate 2 Cov(z, f(z)) + sigma^2, evaluated on the decoded positions
  at the window's first bin, so a store whose drift falls steeply enough where the trials sit
  predicts a negative slope, single_well a negative slope only while the variance exceeds
  sigma^2 / 2k, and cue_driven, a well about each side's centre, likewise a negative slope
  only while the variance exceeds sigma^2 / 2k. This variance-rate formula as the method is
  Claude's choice, recorded in D-120.
- The recovery endpoint: the recovery time from the end of full power to the first window
  whose silenced selectivity reaches 80% of the unperturbed trials', each power its own
  condition, with the s.e.m. from 1,000 bootstrap resamples of sessions (D-105,
  `reports/bio/stage2_inagaki_reproduction.md`, section Recovery time). The recovery endpoint
  is read on the tuned decode in 50 ms bins, on every fit-half silenced trial with a light
  off, as section 8 reads every other quantity. The stage 2 reproduction of the authors'
  recovery figure, which used their projection in 100 ms windows on correct and incorrect
  trials, is a reproduction under section 2 and is reported separately.

## 8. Estimator

A-plus (D-90): the drift is fitted by binned pairs and a cubic smoothing spline
(`intention.bio.toy.routes.projection`). The pairs come from the undisturbed trials outside
the training split, within the decision-3 window, and from the fit half's recovery phases.
A recovery phase runs from the first bin that starts at or after the trial's light off,
measured for Li and inferred for Inagaki (D-38), to the go cue, and is not cut to the
decision-3 window. Each session's drift pools the fit half's recovery phases at 0.2 and 0.3
mW, because the landscape does not depend on power and only the recovery's starting point
does. This is separate from how section 7 scores the conditions.

- Position: the tuned decode (D-107, D-108). Per cell, the tuning curve is the mean binned
  rate against Route A's projected position on the training trials, smoothed by a Gaussian
  kernel of standard deviation 0.1 in projection units and floored at 0.1 Hz, and each
  bin's position is the maximum-likelihood value on a grid of 401 positions
  (`intention.bio.toy.routes.tuned`). The read at light off comes from the forward filter
  over those likelihoods, which steps with A-plus's fitted drift and noise. The dynamics are
  fitted on the unsmoothed decode (D-108). A unit outside its recording span is missing on
  that trial, never silent: its tuning curve uses only the trials it records, a trial's
  likelihood uses only the units that record it, and in Route A's initial projection it
  takes its mean rate in that bin over the trials it records. Every unit in the files is
  taken as passing the authors' isolation criteria, and no further selection is made
  (decision 10).
- Noise and reading error: for lags of 1 to 8 bins, the variance of the position change on
  the fitting bins of the unsmoothed tuned decode, and a line through variance against lag,
  whose slope is sigma^2 dt and whose intercept is 2R (D-110, D-113, D-125,
  `projection.multi_lag_noise`). The filtered read's sigma cannot serve, because the filter
  steps with sigma and the measurement would be partly circular (D-108). Each session is
  reported with its intercept-to-slope ratio, and a session whose ratio exceeds 200 bins is
  flagged noise-unreliable, the threshold fixed on the toy (T-T12, toy report section The
  error budget under the current instrument, its ratio table). A flagged session stays in the
  pooled score, and the score is also reported without the flagged sessions as a sensitivity
  analysis (D-119). A session whose multi-lag slope is negative has no sigma and is excluded
  from the pooled score, with its count reported (D-123). On real data a session passes the
  noise gate when D-123 returns a sigma and its ratio is at most 200 bins. D-126's gate
  compared sigma with the truth, no such comparison exists on real data, and this gate is
  weaker. On the toy this happened in 4 of the
  two_wells and single_well session and cell-count pairs at 20 cells and 1 at 40 (T-T16).
- Toy evidence for the estimator: the noise check of D-110. The multi-lag sigma was within
  25% of the truth on the tuned decode in 5 of 9 sessions at 100 cells and 7 of 9 at 400,
  the gate of D-113, which stands (D-126), on the filtered read in 6 and 8 of 9, and on true
  positions in 9 of 9 (toy report, section The noise estimate). The flag above and the
  exclusion of D-123 are the treatment. The linear decode is reported under lines through
  lags 1 to 8 and 1 to 4, within 25% in 2 and 3 of 9 at 100 and 400 cells under the first
  and in 0 and 3 of 9 under the second, because its correlated error makes neither fit
  reliable, one reason it is not the estimator (D-125).
  The error budget under the current instrument is in the toy report, section of that
  name.

## 9. Pooling and the minimum pooled count

The score is summed over sessions and over the full-power conditions of section 7. The store's margin over the best rival is the
difference of the pooled sums, and its interval is the 95% percentile interval from 1,000
bootstrap resamples of sessions (D-113). The store passes when that interval excludes zero,
with no further threshold (D-117). The pooling rule is part of decision 4.

The minimum pooled count comes from the ceiling. Under switching, the ceiling's margin
included zero at every session size and pooled over all nine toy sessions, 528 scored
silenced trials (toy report, section The ceiling by trials per session), so switching
cannot carry the primary test. Under the path log-likelihood at 400 trials per session,
the ceiling excluded zero from 2 sessions, about 100 scored silenced trials and 1,100
transitions, and the store with every step fitted excluded zero from 4 sessions at 40 cells,
2,200 transitions, and 5 sessions at 100 cells, 2,750 transitions (T-T14, the toy report's
table of the primary test). The minimum is 250 scored silenced trials pooled (D-118). Its
reason is the 40-cell row of T-T14, since 40 is decision 5's value: there the fitted store
cleared zero from 4 sessions, about 200 scored silenced trials, and 250 sits above that. The
real sessions are of the toy's
middle size: Inagaki's 54 sessions hold a median of 421.5 trials, 80 of them perturbed, and
Li's 58 analysable sessions a median of 315 trials, 112 perturbed
(`reports/data_cards/inagaki2019.md` and
`reports/data_cards/li2016.md`, sections The sessions table, and `docs/bio/phase1b_plan.md`,
section Decision 4).

Decision 5 applies to Li. The toy's instrument failed at 20 cells (T-T14), and Li's sessions
sit below that, the median of each analysable session's median units recording being 15.5,
so no position-based outcome runs on Li under this preregistration. At 40 units recording Li
keeps 101 trials, all in one session (the Inagaki fit's stage 7 note, #129). This is a limit
of the recordings, not of the model. Li's role in Phase 1 is the reproductions, the
silencing-trace work and the cross-dataset checks already done. Chen is the second dataset
for the position-based outcomes.

## 10. Sensitivity analyses

Every sweep runs after the primary outcome and is reported as a sensitivity analysis. None
is used to choose a value. The candidates are those of D-104 and D-107: decision 1 at 20
and 100 ms against 50 ms, decision 2 at 20% against 50%, decision 3 at 400 ms against 600
ms, decision 8 at 100 ms against 50 ms, and decision 6's two readings crossed with each
(`scripts/bio/run_toy_grid.py`, `COMBOS`). Decision 9's thresholds are swept over the grid
of `configs/bio/toy_mouse.yaml`, laser section. The 0.1 mW trials are reported as a
sensitivity set of their own (decision 7), and the fit is repeated on putative pyramidal
units only, with the spike-width threshold taken from each paper (decision 10). The drift is
also fitted on the other delays of the random-delay sessions and compared with the 2 s
drift, recorded as a check on the depth input (section 4, the model fit's analysis set).
The toy is run at 40 cells under the real fit's instrument, the tuned decode with the
multi-lag noise, for the rate at which A-plus puts a ridge inside the data on two_wells and
on single_well, to set beside the real fits' count (#132). It runs after scoring, not before.
Before scoring, a check reads whether each session's fitted drift is dynamics or reading blur
(Amendment 2). For each session with a sigma, the slope a pure-blur process would give on the
fitting bins is k_blur = R / (Var(z) dt), where R is the reading error from the multi-lag
intercept, Var(z) the across-pair variance of the decoded start positions of the pairs the
session's drift is fitted on, and dt the bin width. It is set beside the fitted single_well k.
Each session's R, Var(z), k_blur, k and the ratio k / k_blur are reported, with the Pearson
correlation between k and k_blur across the sessions with a sigma. A ratio near 1 means the
fitted drift is what blur alone would produce, and a ratio well above 1 means the fitted drift
holds pull that blur does not account for. The same computation runs on the toy's small-grid
records at 40 cells, on two_wells and single_well, wherever R is recorded, so that the real
ratios have a comparison under a known landscape, and the toy is not rerun for it. The check
uses positions only, changes nothing in sections 1 to 9, and the primary outcome runs as
written whatever it shows.

## 11. Per-session tests

On the toy, per-session switching cannot separate the store from its rivals at the sizes
of Inagaki's and Li's sessions (D-113). Any per-session test is reserved for Chen 2021
(D-74), the second held-out set, whose per-session trial and unit counts are not yet
known (`docs/bio/scouting_chen2021.md`).

## Amendment 1, 22 October 2026

This amendment closes the questions the tag left open: the seven items of the review note of
22 October (`docs/bio/2026-10-22_prereg_review.md`, section Left for a ruling) and the eight
choices at the end of the Inagaki fit's first stage 7 note (#129). The plan the fit runs
under then holds no open question (D-128, D-129). The body above is changed to match, and
this section is the record. Line numbers are those of this file at the tag
`prereg-bio1-v1`. The list file `prereg/bio_phase1_heldout.tsv` does not change, so its hash
in section 5 does not change. The held-out scoring function has not been called on real
data.

1. Pooling of power levels, from review item 1.
   - Section 3, line 75. Old text: "Power levels are never pooled." New text: "Power levels are never pooled: no condition is averaged into another. Summing the path score over conditions, each under its own push, is not pooling (section 7)."
   - Section 7, lines 275 to 276. Old text: "Power levels are never pooled for switching (section 3). Whether the path score, which reads only bins after light off, pools a session's power levels is open." New text: "The primary path score sums over every scored trial in every full-power condition, with the push term set per condition, by site and strength. No condition is averaged into another, which is what section 3 forbids. The score of each condition is reported in a secondary table, which gives each condition's scored count and marks any below 250 as below the minimum on its own (section 9). The trials at 0.1 mW stay out of the primary outcome under decision 7."
   - Section 9, line 344. Old text: "The score is summed over sessions." New text: "The score is summed over sessions and over the full-power conditions of section 7."
   - Reason: a frozen file cannot hold an open question. A sum of log-likelihoods over conditions, each scored under its own push, averages no condition into another, which is what section 3 forbids.
2. The ratio threshold, from review item 2.
   - Section 8, lines 323 to 326. Old text: "Each session is reported with its intercept-to-slope ratio, and a session above a threshold fixed on the toy is flagged noise-unreliable. The proposed threshold is 200 bins (T-T12, toy report section The error budget under the current instrument, its ratio table), not yet fixed." New text: "Each session is reported with its intercept-to-slope ratio, and a session whose ratio exceeds 200 bins is flagged noise-unreliable, the threshold fixed on the toy (T-T12, toy report section The error budget under the current instrument, its ratio table)."
   - Reason: the threshold was proposed and left unfixed. Its evidence is the ratio table of the toy report's instrument section.
3. Reopening, from review item 3.
   - Section 7, lines 269 to 271, the sentence the review note cites at line 253 of the draft. Old text: "A failure on Inagaki does not reopen any decision before Chen has been scored. A failure on both is the paper's finding about the bio test and is reported in full (D-126)." New text: "A failure on any dataset does not reopen any decision in this file. Any change for later work is a new preregistration with its own tag. A failure on both Inagaki and Chen is the paper's finding about the bio test and is reported in full (D-126)."
   - Reason: the old sentence could be read as allowing decisions to reopen once Chen is scored. The datasets are named in the last sentence so that it stands without the one before.
4. Decision 1's evidence, from review item 4.
   - Section 1, decision 1, line 31. Old text: "(D-114's pooled test, commit 7f4b3bd)". New text: "(D-114's pooled test, toy report section D-114's pooled test at 20 ms, T-T17)".
   - The toy report gains the section D-114's pooled test at 20 ms, a table copied from the records committed at 7f4b3bd and c6db226 with nothing rerun, and the ledger gains T-T17.
   - Reason: decision 1 rested on a commit, and no report section or ledger entry held D-114's result.
5. The passages about the read before D-108, from review item 5.
   - The toy report, not this file. The paragraph at report line 48, the column of the position's cost before D-108 in the headline's table, lines 50 to 59, and the note on the pre-D-108 figure at line 979 move into a closing section headed Earlier versions of the read, with pointers to T-T13, D-108, D-109 and `reports/toy/runs/pre_d108/`. The two passages in this file, "Every comparison is scored on every bin" and the linear decode's second fit through lags 1 to 4, stay.
   - Reason: the report's passages answer a fault since fixed (T-T13) and stood in its headline, where a new reader meets them first.
6. The reason for 250, from review item 6.
   - Section 9, lines 356 to 358. Old text: "The minimum is 250 scored silenced trials pooled, the smallest set at which the fitted store cleared zero at 100 cells (D-118, T-T14)." New text: "The minimum is 250 scored silenced trials pooled (D-118). Its reason is the 40-cell row of T-T14, since 40 is decision 5's value: there the fitted store cleared zero from 4 sessions, about 200 scored silenced trials, and 250 sits above that."
   - Reason: the old reason cited 100 cells while decision 5 is 40 units recording. The value is unchanged.
7. Rounding in the split, from the ruling on the review.
   - Section 5, line 150, after "(D-91).". New text: "In each of the 590 odd groups among the 1,139 the extra trial goes to the score half, which is why the score half holds 7,301 trials and the fit half 6,711."
   - Reason: the halves' sizes were given without the arithmetic. The group counts come from the processed sessions' instructed sides and silencing labels, which the lock leaves as stored.
8. The delay, from the stage 7 note's first choice.
   - Section 4, after line 114, a new subsection. New text: "The model fit applies these rules after the exclusions above and decisions 5 and 7, and reports each rule's count per session (`intention.bio.fit.analysis_set`). Undisturbed trials enter only when correct or incorrect, since the coding direction is built from correct trials and the drift from both (D-89). Only trials at the silenced trials' 2 s delay enter, matching the authors' 2 s panels (section 2, T-I17), so the other delays of the random-delay sessions stay out of the fit. Silenced trials with an early lick have no inferred light off (D-82) and leave the set. Their blank timing reveals the early-lick class and not the lick side, which is the quantity the lock protects. The count they remove is reported per session."
   - Section 10, after line 374. New text: "The drift is also fitted on the other delays of the random-delay sessions and compared with the 2 s drift, recorded as a check on the depth input (section 4, the model fit's analysis set)."
   - Reason: every silenced trial with a light off sits at the 2 s delay, the delay the authors' random-delay code selects for its panels by trial type. The sentence on correct and incorrect trials restates D-89 so that the set is complete, and the sentences on early licks are item 13.
9. Units, from the stage 7 note's second choice.
   - Section 8, the position, after line 318. New text: "A unit outside its recording span is missing on that trial, never silent: its tuning curve uses only the trials it records, a trial's likelihood uses only the units that record it, and in Route A's initial projection it takes its mean rate in that bin over the trials it records. Every unit in the files is taken as passing the authors' isolation criteria, and no further selection is made (decision 10)."
   - Reason: a unit outside its span holds no spike because it was not recorded, not because it was silent (D-72). The files hold the single units the authors sorted and carry no isolation field (T-I14).
10. Recovery pairs, from the stage 7 note's third choice.
    - Section 8, lines 308 to 310. Old text: "A-plus (D-90): the drift is fitted by binned pairs and a cubic smoothing spline on the undisturbed trials outside the training split and on the fit half's recovery phases from the measured light off, within the decision-3 window (`intention.bio.toy.routes.projection`)." New text: "A-plus (D-90): the drift is fitted by binned pairs and a cubic smoothing spline (`intention.bio.toy.routes.projection`). The pairs come from the undisturbed trials outside the training split, within the decision-3 window, and from the fit half's recovery phases. A recovery phase runs from the first bin that starts at or after the trial's light off, measured for Li and inferred for Inagaki (D-38), to the go cue, and is not cut to the decision-3 window. Each session's drift pools the fit half's recovery phases at 0.2 and 0.3 mW, because the landscape does not depend on power and only the recovery's starting point does. This is separate from how section 7 scores the conditions."
    - Reason: the old sentence could be read as cutting the recovery phases to the decision-3 window, while `projection.fit_on_positions`, which the toy's path test ran, takes them to the go cue. The multi-lag noise keeps to the window, as `projection.fitting_bins` does. The last two sentences are item 12.
11. The sigma gate on real data, from the stage 7 note's fourth choice.
    - Section 8, the noise, after line 329. New text: "On real data a session passes the noise gate when D-123 returns a sigma and its ratio is at most 200 bins. D-126's gate compared sigma with the truth, no such comparison exists on real data, and this gate is weaker."
    - Reason: the gate of D-126 cannot be applied without the truth. D-123 gives no bootstrap interval for the slope, so none is required.
12. Powers in the drift fit, from the stage 7 note's fifth choice.
    - Section 8, the last two sentences of item 10's new text, and section 7, the clause of item 1's new text on each condition's scored count.
    - Reason: the drift belongs to the landscape, which does not depend on power. This is separate from item 1. Scored alone, Inagaki's 0.2 mW condition holds 192 trials, below 250.
13. Early licks, from the stage 7 note's seventh choice.
    - Section 4, the three sentences on early licks in item 8's new subsection.
    - Reason: D-82 leaves an early-lick trial's inferred timing blank, so it has no light off. The blank reveals the early-lick class, and the lock protects the lick side, which the blank does not reveal.
14. Li, from the stage 7 note and Aarushi's ruling on decision 5.
    - Section 1, decision 5, line 35. Old text: "So Li carries the secondary outcomes and Chen the per-session primary (D-116, section 11)." New text: "So no position-based outcome runs on Li (section 9), and Chen is the second dataset for the position-based outcomes (section 11)."
    - Section 9, after line 363, a new paragraph. New text: "Decision 5 applies to Li. The toy's instrument failed at 20 cells (T-T14), and Li's sessions sit below that, the median of each analysable session's median units recording being 15.5, so no position-based outcome runs on Li under this preregistration. At 40 units recording Li keeps 101 trials, all in one session (the Inagaki fit's stage 7 note, #129). This is a limit of the recordings, not of the model. Li's role in Phase 1 is the reproductions, the silencing-trace work and the cross-dataset checks already done. Chen is the second dataset for the position-based outcomes."
    - The toy report's known limits gain the same statement.
    - Reason: at decision 5's 40 units recording Li keeps 101 trials in one of its 58 analysable sessions, and its recordings sit below the cell count at which the toy's instrument failed.
15. The status block, which names this amendment.
    - Lines 8 to 10. Old text: "The three questions put to Charlie, the bootstrap rule, the minimum pooled count and the nested penalty, are the only amendments expected." New text: "Amendment 1, of 22 October 2026, closes the questions the tag left open and makes the fit's choices rules (D-129). Beyond it, the three questions put to Charlie, the bootstrap rule, the minimum pooled count and the nested penalty, are the only amendments expected."
    - Reason: a reader starts at the status block.
16. The recovery endpoint's instrument, from the stage 7 note's eighth choice.
    - Section 7, the recovery endpoint, after line 304. New text: "The recovery endpoint is read on the tuned decode in 50 ms bins, on every fit-half silenced trial with a light off, as section 8 reads every other quantity. The stage 2 reproduction of the authors' recovery figure, which used their projection in 100 ms windows on correct and incorrect trials, is a reproduction under section 2 and is reported separately."
    - Reason: an outcome read with a different instrument from the primary could not be compared with it, and the choice was the implementer's, which is what this amendment removes.
17. The toy's ridge rate under the real fit's instrument, from Aarushi's ruling on the stage 7 note's diagnostic.
    - Section 10, after line 374 and item 8's sentence. New text: "The toy is run at 40 cells under the real fit's instrument, the tuned decode with the multi-lag noise, for the rate at which A-plus puts a ridge inside the data on two_wells and on single_well, to set beside the real fits' count (#132). It runs after scoring, not before."
    - Reason: the stage 7 note sets the real fits' count of a ridge inside the data beside the toy's small grid at 40 cells, which read the linear decode with the one-bin noise, the only toy records that keep fitted ridges at 40 cells. No toy is run before scoring.

The stage 7 note's sixth choice, the sessions without a sigma, already follows D-123 and needs no rule here.

## Amendment 2, 22 October 2026

This amendment adds one sensitivity analysis to section 10, run before scoring, and names
itself in the status block (D-130). The body above is changed to match, and this section is
the record. Line numbers are those of this file as Amendment 1 left it, at 51ad3e5. The list
file `prereg/bio_phase1_heldout.tsv` does not change, so its hash in section 5 does not
change. The held-out scoring function has not been called on real data.

1. The blur check.
   - Section 10, after line 425. New text: "Before scoring, a check reads whether each session's fitted drift is dynamics or reading blur (Amendment 2). For each session with a sigma, the slope a pure-blur process would give on the fitting bins is k_blur = R / (Var(z) dt), where R is the reading error from the multi-lag intercept, Var(z) the across-pair variance of the decoded start positions of the pairs the session's drift is fitted on, and dt the bin width. It is set beside the fitted single_well k. Each session's R, Var(z), k_blur, k and the ratio k / k_blur are reported, with the Pearson correlation between k and k_blur across the sessions with a sigma. A ratio near 1 means the fitted drift is what blur alone would produce, and a ratio well above 1 means the fitted drift holds pull that blur does not account for. The same computation runs on the toy's small-grid records at 40 cells, on two_wells and single_well, wherever R is recorded, so that the real ratios have a comparison under a known landscape, and the toy is not rerun for it. The check uses positions only, changes nothing in sections 1 to 9, and the primary outcome runs as written whatever it shows."
   - Reason: the drift figures of #129 show the signature of reading blur in most sessions, and the toy showed the instrument failing where blur is as wide as the well separation. This check reads whether the fitted drift is dynamics or blur. It is registered before scoring so it cannot be read as a response to the primary result.
2. The status block, which names this amendment.
   - Lines 8 to 11. Old text: "Amendment 1, of 22 October 2026, closes the questions the tag left open and makes the fit's choices rules (D-129). Beyond it, the three questions put to Charlie, the bootstrap rule, the minimum pooled count and the nested penalty, are the only amendments expected." New text: "Amendment 1, of 22 October 2026, closes the questions the tag left open and makes the fit's choices rules (D-129), and Amendment 2, of the same day, adds the blur check before scoring (D-130). Beyond them, the three questions put to Charlie, the bootstrap rule, the minimum pooled count and the nested penalty, are the only further amendments expected."
   - Reason: the status block named Amendment 1 alone and called Charlie's three questions the only amendments expected after it, which Amendment 2 makes untrue.
