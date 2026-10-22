# Bio model Phase 1, the store: preregistration shell

**Status.** Draft for Charlie's review, not frozen (D-115, 21 October 2026). A decision
below is fixed only where this file says so and names the entry in `docs/decisions.md`.
The draft values in section 1 are the current working values, each with its source, and
the file is not frozen. The primary outcome is the pooled held-out path log-likelihood of
section 7, and switching is a secondary outcome. On the toy, the rival criterion of section
7 passes at 40 and 100 cells and not at 20 (D-120, T-T14). Fitting starts only after three
things are true.
- Every decision in section 1 is fixed.
- The held-out lock in section 5 is in place.
- This file is frozen at a tag (`prereg-bio1-v1`).

After freezing, any change needs a new tagged version and a logged reason in
`docs/decisions.md`.

Phase 1a, which built this shell, does no modelling. It computes no choice direction, no
projection, no fit and no bin width. It analyses silenced trials only by counting them
and recording their timing and labels.

## 1. Decisions that must be fixed before fitting

Each draft value is the one the toy mouse and the pipeline use now (D-115). Where no
current value exists the row says so. No table compares the candidate values of decisions
1, 2, 3, 5, 8 or 10 against the truth, because the toy's full grid was stopped before it
reported (D-109, D-113). The candidates are run as sensitivity analyses after the primary
outcome (section 10), and the toy's evidence at the draft values is the Recovery section of
`reports/toy/toy_mouse_report.md`, its error budget under the current instrument, and its
path test (T-T14).

| # | Decision | Status | Issue |
|---|---|---|---|
| 1 | Time bin width for converting spikes to rates | not yet fixed. Draft value: 50 ms. Source: 50 ms is the working value because the multi-lag slope was undefined at 20 ms in 1 of 5 sessions at 100 cells on the toy (D-114's pooled test, commit 7f4b3bd). The value is `Settings.bin_s` in `src/intention/bio/toy/routes/projection.py` (D-89). | #70 |
| 2 | The fraction of undisturbed trials used to build the choice direction, and the fraction projected onto it | not yet fixed. Draft value: 50% build the direction, and every trial is projected. Source: `Settings.train_fraction`, D-89 | #71 |
| 3 | The late-delay window that counts as "the plan is held" | not yet fixed. Draft value: the last 600 ms of the delay. Source: `Settings.window_s`, D-89 | #72 |
| 4 | The score for comparing the models on held-out silenced trials, and the rule for "beats both rivals" | not yet fixed. Draft value: the pooled held-out path log-likelihood of section 7. The store passes when its pooled margin's 95% bootstrap interval over sessions excludes zero, with no further threshold (D-117), and the pooling rule is in section 9. Source: D-115, D-113, D-117 | #73 |
| 5 | The minimum number of units recording a trial, `units_recording`, for the trial to be used. It is applied per trial (D-72) | not yet fixed. Draft value: 40 units recording per trial. Source: T-T14, where on two_wells data the path test separated the store from both rivals at 40 and 100 cells and not at 20. Li's median is below it: over Li's 58 analysable sessions the median of each session's median `units_recording` is 15.5, and none reaches 40 (`reports/data_cards/li2016.md`, section The sessions table). So Li carries the secondary outcomes and Chen the per-session primary (D-116, section 11). Over Inagaki's 54 sessions that median is 37.5, 23 sessions reach 40 (`reports/data_cards/inagaki2019.md`, section The sessions table), and 1,568 of its 3,922 silenced analysis-set trials, in 21 sessions, have 40 or more units recording, so about 784 silenced trials would be scored at 40 or more units (`reports/data_cards/inagaki2019.md`, section Silenced trials by units recording, added in #124). | #74 |
| 6 | Which moment counts as "light off" for reading the store's position: the end of full power or the end of the ramp-down | not yet fixed. Draft value: the end of the ramp-down. Source: D-114's settings and the path test of D-115. In the toy's error budget, fitting the light timing costs 13.7 to 14.2 with light off read at the end of the ramp and -3.6 to -2.9, a slight gain, at the end of full power (T-T11, toy report section Headline). | #75 |
| 7 | Whether our own fits include the 0.1 mW trials that the authors' random-delay example code drops (T-I05) | not yet fixed. Draft value: no current value exists. Source: Not the toy's to settle (toy report, section Decision recommendations) | #76 |
| 8 | The width of the window after light-off over which the store's position is read, chosen on the toy data to be as narrow as the measured timing accuracy allows | not yet fixed. Draft value: 50 ms, read from bins up to the end of the window only (D-108). Source: `Plan.read_s` in `src/intention/bio/toy/pipeline.py`, D-89, D-108 | #77 |
| 9 | The thresholds of rule C6, which derives Li's silencing timing from the laser trace: the share of the trial's peak at which light counts as on, the share at which it counts as at full power, and the floor below which a trial holds no light. Since D-81 a fourth: the time below the 10% line that a rise needs | not yet fixed. Draft value: 10%, 90%, 0.1 mW and 2 ms. Source: `Thresholds` in `src/intention/bio/laser_rule.py`, D-66, D-81, T-L25. Toy evidence: the Laser threshold sweep section of the toy report, on synthetic traces with noise at the real level. | #88 |
| 10 | Which cell types enter the store's variable in our own fits (D-69) | not yet fixed. Draft value: no current value exists. Source: The reproduction step's selection for Li is in section 2. The toy's mixed cell variant has not been run. | #89 |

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
- Power levels are never pooled.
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

## 5. Held-out lock

Not yet fixed and not implemented (D-126). This section specifies the lock so that it can be
built from the text alone.

The list file is `prereg/bio_phase1_heldout.tsv`. It is UTF-8 text, tab-separated, with one
header row, `dataset`, `session_id` and `trial_id`, then one row per trial, sorted by
dataset, then by session id, then by trial id as an integer, and it ends with a newline. It
holds every silenced trial in the analysis set of both datasets after the exclusions of
section 4. For Inagaki 2019 that is every trial whose `perturbed` field is true and which
rules E1 to E4 leave. For Li 2016 it is every trial whose `perturbed` field is true, in a
session that rule S1 leaves, and which rules E5 to E8 leave. The list does not depend on
decisions 5 and 7, so a trial that either decision later sets aside stays listed and
locked. The script that writes the list reads a trial's outcome only to apply rule E1, whose
test is that the outcome is unknown.

Each identifier is as the processed session stores it. `dataset` is the registry's name,
`inagaki2019` or `li2016`. `session_id` is the session's id in its sidecar: for Inagaki the
units file's name without `_units`, such as `HI124_020617`, and for Li the data-structure
file's name without `data_structure_`, such as `ANM255200_20140910`. `trial_id` is the
trials table's `trial_id`: for Inagaki the authors' 1-based trial number, the order of
trials in the units file, as in `Trial_idx_of_spike`, and for Li the authors' id from
`trialIds` in the CRCNS data-structure file.

The SHA-256 of the list file as written is recorded in this section before the file is
frozen at the tag, and the lock checks it on every read.

- List file: not yet written.
- SHA-256: not yet recorded.

The lock is enforced in `intention.bio.data.format.read_session`, the one function every
analysis uses to read a processed session. On every read it checks the list file's SHA-256
against this section and refuses to return any session if they differ. For every listed
trial it replaces the outcome fields, `outcome` and `lick_side_actual`, with the value
`locked` in the trials table it returns, and no argument turns this off. Every other field,
the units and the spikes stay as they are, so a listed trial's recorded activity can be
decoded. The outcome fields of listed trials are returned by one function only,
`intention.bio.data.lock.listed_outcomes(dataset, session_id)`, which raises `LockError`
unless its immediate caller is the exempt function, and which returns the score half's
outcome fields and never the fit half's.

The single exempt function is `intention.bio.score.heldout.score_held_out`. It computes the
outcomes that need a trial's observed outcome, the switching outcome of section 7 in four
classes, on the score half only, after the primary score has been computed and written.

Two tests prove the lock, in `tests/bio/test_heldout_lock.py`, on a fixture session and a
fixture list file. `test_listed_outcomes_are_refused` reads the fixture with `read_session`
and finds `locked` in both outcome fields of every listed trial and the true values in every
other trial, and calling `listed_outcomes` from the test raises `LockError`.
`test_the_scoring_function_receives_the_score_half` runs `score_held_out` on the fixture and
finds that it received the true outcome fields of every score-half trial and of no fit-half
trial. A third, `test_a_changed_list_is_refused`, alters one row of the fixture list and
finds that `read_session` refuses the session.

The listed trials of each session are split into a fit half and a score half by a seeded
rule. Within a session, the listed trials of each instructed side and each condition, the
power label for Inagaki and the silencing code for Li, are taken in ascending trial id and
put in a random order by NumPy's `default_rng`, seeded with the first 8 bytes, read as a
big-endian integer, of the SHA-256 of the text `dataset/session_id`. The first half of that
order, rounded down, is the fit half and the rest the score half, so the fit half takes the
smaller part of an odd count (D-91). The split is a function of the list file alone, so its
SHA-256 covers the split as well. The fit half enters only through its recovery phases, the
recorded activity from light off to the go cue, the measured light off for Li and the
inferred one for Inagaki (D-38), and its outcome fields are never returned to anything. The
score half is scored by the primary outcome from its recorded activity, and its outcome
fields reach only the exempt function.

Pre-lock reproduction (D-105, #120): Phase 1b Stage 2 reproduces Inagaki et al.'s endpoint
split and recovery time on their own data before the lock exists. It projects silenced trials
as the authors did and reads outcome codes only to copy the authors' selection (section 2). It
fits no landscape and predicts no outcome, and it is not rerun after the lock.

## 6. Related plans

`docs/bio/phase1b_plan.md` holds the Phase 1b plan (D-48, D-51, D-52). It records how the
silencing window will be measured from the recorded activity, which bears on decisions 6
and 8. It also records two proposals awaiting Charlie's review: two routes to the store's
variable, and scoring against four outcome classes, which bears on decision 4.

## 7. Outcomes

### Primary: the pooled held-out path log-likelihood (D-115)

For each held-out silenced trial and each bin in the decision-3 window from the trial's
measured light off, the score is the log density of the next decoded position given the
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
effective degrees of freedom summed over sessions (`projection.spline_edf`). The toy's
margin of 2.0 to 2.4 with true positions is the expected nested result. The rival criterion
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

The primary result is reported as found. The secondary outcomes are read as planned, and
no setting in section 1 changes. A failure on Inagaki does not reopen any decision before
Chen has been scored. A failure on both is the paper's finding about the bio test and is
reported in full (D-126).

### Pooling of power levels

Power levels are never pooled for switching (section 3). Whether the path score, which
reads only bins after light off, pools a session's power levels is open.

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
  `reports/bio/stage2_inagaki_reproduction.md`, section Recovery time).

## 8. Estimator

A-plus (D-90): the drift is fitted by binned pairs and a cubic smoothing spline on the
undisturbed trials outside the training split and on the fit half's recovery phases from
the measured light off, within the decision-3 window (`intention.bio.toy.routes.projection`).

- Position: the tuned decode (D-107, D-108). Per cell, the tuning curve is the mean binned
  rate against Route A's projected position on the training trials, smoothed by a Gaussian
  kernel of standard deviation 0.1 in projection units and floored at 0.1 Hz, and each
  bin's position is the maximum-likelihood value on a grid of 401 positions
  (`intention.bio.toy.routes.tuned`). The read at light off comes from the forward filter
  over those likelihoods, which steps with A-plus's fitted drift and noise. The dynamics are
  fitted on the unsmoothed decode (D-108).
- Noise and reading error: for lags of 1 to 8 bins, the variance of the position change on
  the fitting bins of the unsmoothed tuned decode, and a line through variance against lag,
  whose slope is sigma^2 dt and whose intercept is 2R (D-110, D-113, D-125,
  `projection.multi_lag_noise`). The filtered read's sigma cannot serve, because the filter
  steps with sigma and the measurement would be partly circular (D-108). Each session is
  reported with its intercept-to-slope ratio, and a session above a threshold fixed on the
  toy is flagged noise-unreliable. The proposed threshold is 200 bins (T-T12, toy report
  section The noise estimate), not yet fixed. A flagged session stays in the pooled score,
  and the score is also reported without the flagged sessions as a sensitivity analysis
  (D-119). A session whose multi-lag slope is negative has no sigma and is excluded from the
  pooled score, with its count reported (D-123). On the toy this happened in 4 of the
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

The score is summed over sessions. The store's margin over the best rival is the
difference of the pooled sums, and its interval is the 95% percentile interval from 1,000
bootstrap resamples of sessions (D-113). The store passes when that interval excludes zero,
with no further threshold (D-117). The pooling rule is part of decision 4.

The minimum pooled count comes from the ceiling. Under switching, the ceiling's margin
included zero at every session size and pooled over all nine toy sessions, 528 scored
silenced trials (toy report, section The ceiling by trials per session), so switching
cannot carry the primary test. Under the path log-likelihood at 400 trials per session,
the ceiling excluded zero from 2 sessions, about 100 scored silenced trials and 1,100
transitions, and the store with every step fitted excluded zero from 4 sessions at 40 cells,
2,200 transitions, and 5 sessions at 100 cells, 2,750 transitions (T-T14). The minimum is
250 scored silenced trials pooled, the smallest set at which the fitted store cleared zero
at 100 cells (D-118, T-T14). The real sessions are of the toy's
middle size: Inagaki's 54 sessions hold a median of 421.5 trials, 80 of them perturbed, and
Li's 58 analysable sessions a median of 315 trials, 112 perturbed
(`reports/data_cards/inagaki2019.md` and
`reports/data_cards/li2016.md`, sections The sessions table, and `docs/bio/phase1b_plan.md`,
section Decision 4).

## 10. Sensitivity analyses

Every sweep runs after the primary outcome and is reported as a sensitivity analysis. None
is used to choose a value. The candidates are those of D-104 and D-107: decision 1 at 20
and 100 ms against 50 ms, decision 2 at 20% against 50%, decision 3 at 400 ms against 600
ms, decision 8 at 100 ms against 50 ms, and decision 6's two readings crossed with each
(`scripts/bio/run_toy_grid.py`, `COMBOS`). Decision 9's thresholds are swept over the grid
of `configs/bio/toy_mouse.yaml`, laser section.

## 11. Per-session tests

On the toy, per-session switching cannot separate the store from its rivals at the sizes
of Inagaki's and Li's sessions (D-113). Any per-session test is reserved for Chen 2021
(D-74), the second held-out set, whose per-session trial and unit counts are not yet
known (`docs/bio/scouting_chen2021.md`).
