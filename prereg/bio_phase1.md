# Bio model Phase 1, the store: preregistration shell

**Status.** Draft for Charlie's review, not frozen (D-115, 21 October 2026). A decision
below is fixed only where this file says so and names the entry in `docs/decisions.md`.
The draft values in section 1 are the current working values, each with its source, and
none is fixed until Charlie and Aarushi agree it. The primary outcome is the pooled held-out
path log-likelihood of section 7, and switching is a secondary outcome. Fitting starts only
after three things are true.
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
| 1 | Time bin width for converting spikes to rates | not yet fixed. Draft value: 50 ms. Source: `Settings.bin_s` in `src/intention/bio/toy/routes/projection.py`, D-89, and Aarushi's choice for the path test of 21 October. At 20 ms the multi-lag sigma had no positive slope in 1 of 5 sessions of D-114's test at 100 cells (commit 7f4b3bd). | #70 |
| 2 | The fraction of undisturbed trials used to build the choice direction, and the fraction projected onto it | not yet fixed. Draft value: 50% build the direction, and every trial is projected. Source: `Settings.train_fraction`, D-89 | #71 |
| 3 | The late-delay window that counts as "the plan is held" | not yet fixed. Draft value: the last 600 ms of the delay. Source: `Settings.window_s`, D-89 | #72 |
| 4 | The score for comparing the models on held-out silenced trials, and the rule for "beats both rivals" | not yet fixed. Draft value: the pooled held-out path log-likelihood of section 7, the store's margin over the best rival with a bootstrap interval over sessions (section 9). The threshold the margin must clear is left for Charlie.. Source: D-115, D-113 | #73 |
| 5 | The minimum number of units recording a trial, `units_recording`, for the trial to be used. It is applied per trial (D-72) | not yet fixed. Draft value: no current value exists. Source: The toy bears on it: on two_wells data the path test separated the store from both rivals at 40 and 100 cells and not at 20 (T-T14). It must be run at Li's unit counts as well as Inagaki's (D-73). | #74 |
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

A committed file will list the identifier of every silenced trial: dataset, session and
trial. Its SHA-256 will be recorded here before any fitting. The loaders will refuse to
return those trials to anything except the final comparison step.

- List file: not yet written.
- SHA-256: not yet recorded.
- The lock is not implemented in Phase 1a. This section is its placeholder.
- Pre-lock reproduction (D-105, #120): Phase 1b Stage 2 reproduces Inagaki et al.'s endpoint
  split and recovery time on their own data before the lock exists. It projects silenced trials
  as the authors did and reads outcome codes only to copy the authors' selection (section 2). It
  fits no landscape and predicts no outcome. The lock is still not implemented.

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
two rivals, single_well with a drift -k z and cue_driven with one constant drift per trial
side. All three share the noise and the reading error (D-89, D-115).

What the toy shows about this test (T-T14). On two_wells data at 400 trials per session and
sigma 0.3, the store beat the best rival by 15.7 at 40 cells, 95% interval 0.8 to 34.7 over
4 sessions, and by 46.4 at 100 cells, 29.1 to 67.6 over 5 sessions, and not at 20 cells.
With every step taken from the truth its margin was 72.1 at 100 cells, 16.6 to 126.8. On
single_well data, single_well did not beat the store at 100 cells, because the store's
spline can draw a linear drift, and even with true positions the two differed by 2.0 to
2.4 with every interval including zero. On cue_driven data, cue_driven lost to the store at
every cell count, likely because the toy's walls hold the late-delay positions where a
constant drift is wrong. The toy's test of the rival criterion therefore failed, and how
that bears on the real-data test is for Charlie.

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
- Funnelling: no definition exists in the repository. It is to be written before this file
  is frozen.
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
  the fitting bins, and a line through variance against lag, whose slope is sigma^2 dt and
  whose intercept is 2R (D-110, D-113, `projection.multi_lag_noise`). Each session is
  reported with its intercept-to-slope ratio, and a session above a threshold fixed on the
  toy is flagged noise-unreliable. The proposed threshold is 200 bins (T-T12, toy report
  section The noise estimate), not yet fixed, and whether a flagged session leaves the
  pooled score is open.
- Toy evidence for the estimator: the noise check of D-110, in which the multi-lag sigma
  was within 25% of the truth in 7 of 9 sessions at 400 cells and 5 of 9 at 100 cells on
  the tuned decode, and in 9 of 9 on true positions (toy report, section The noise
  estimate), and the error budget under the current instrument (toy report, section of
  that name).

## 9. Pooling and the minimum pooled count

The score is summed over sessions. The store's margin over the best rival is the
difference of the pooled sums, and its interval is the 95% percentile interval from 1,000
bootstrap resamples of sessions (D-113). The pooling rule is part of decision 4.

The minimum pooled count comes from the ceiling. Under switching, the ceiling's margin
included zero at every session size and pooled over all nine toy sessions, 528 scored
silenced trials (toy report, section The ceiling by trials per session), so switching
cannot carry the primary test. Under the path log-likelihood at 400 trials per session,
the ceiling excluded zero from 2 sessions, about 100 scored silenced trials and 1,100
transitions, and the store with every step fitted excluded zero from 4 sessions at 40 cells,
2,200 transitions, and 5 sessions at 100 cells, 2,750 transitions (T-T14). The proposed
minimum is 250 scored silenced trials pooled, the smallest set at which the fitted store
cleared zero at 100 cells, and it is not yet fixed. The real sessions are of the toy's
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
