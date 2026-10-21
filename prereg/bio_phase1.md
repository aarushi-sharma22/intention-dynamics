# Bio model Phase 1, the store: preregistration shell

**Status.** Shell, not frozen. A decision below is fixed only where this file says so and
names the entry in `docs/decisions.md`. Fitting starts only after three things are true.
- Every decision in section 1 is fixed.
- The held-out lock in section 5 is in place.
- This file is frozen at a tag (`prereg-bio1-v1`).

After freezing, any change needs a new tagged version and a logged reason in
`docs/decisions.md`.

Phase 1a, which built this shell, does no modelling. It computes no choice direction, no
projection, no fit and no bin width. It analyses silenced trials only by counting them
and recording their timing and labels.

## 1. Decisions that must be fixed before fitting

| # | Decision | Status | Issue |
|---|---|---|---|
| 1 | Time bin width for converting spikes to rates | not yet fixed | #70 |
| 2 | The fraction of undisturbed trials used to build the choice direction, and the fraction projected onto it | not yet fixed | #71 |
| 3 | The late-delay window that counts as "the plan is held" | not yet fixed | #72 |
| 4 | The score for comparing predicted and observed switching on held-out silenced trials, and the rule for "beats both rivals" | not yet fixed | #73 |
| 5 | The minimum number of units recording a trial, `units_recording`, for the trial to be used. It is applied per trial (D-72) | not yet fixed | #74 |
| 6 | Which moment counts as "light off" for reading the store's position: the end of full power or the end of the ramp-down | not yet fixed | #75 |
| 7 | Whether our own fits include the 0.1 mW trials that the authors' random-delay example code drops (T-I05) | not yet fixed | #76 |
| 8 | The width of the window after light-off over which the store's position is read, chosen on the toy data to be as narrow as the measured timing accuracy allows | not yet fixed | #77 |
| 9 | The thresholds of rule C6, which derives Li's silencing timing from the laser trace: the share of the trial's peak at which light counts as on, the share at which it counts as at full power, and the floor below which a trial holds no light. Since D-81 a fourth: the time below the 10% line that a rise needs. Working defaults, used to build the Li card: 10%, 90%, 0.1 mW (D-66) and 2 ms (D-81, T-L25). The toy mouse tests all four on synthetic traces with noise at the real level | not yet fixed | #88 |
| 10 | Which cell types enter the store's variable in our own fits (D-69) | not yet fixed | #89 |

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
