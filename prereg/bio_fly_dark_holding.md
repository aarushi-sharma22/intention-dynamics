# The dark holding prediction on Kim 2017's 11 unseen flies

## Status

Written 11 December 2026 under D-371 with the 11 flies unopened, through D-372's phases: the
threat audit (phase 1), the batch (phase 2, records in `reports/bio/fly_dark_holding/phase2/`),
and the one round of fixes with its rerun (phase 3, records in `reports/bio/fly_dark_holding/`).
Verdict after the one round: FAIL. The positive control does not hit under the final design, the
shuffled positive-control flies hit in a quarter of shuffles, and the k tested is not excluded as a
colour artefact (T26, T28, T36, the verdict section). Under D-372 the prediction is reported as not
testable on these flies, with the threat table as the finding, and the work stops here. None of the
11 flies was opened. The test's code is `scripts/bio/fly_dark_holding.py`, its twins, controls and
run stage beside it. The reader code is the fly prediction protocol's
(`scripts/bio/fly_prediction.py`), which read the 21 power flies and the 10 visual-environment
flies and has not touched the 11. Where this text fixes a number, the number is named and the
reason given. Every change the batch called for is written in the section on the one round of
fixes, beside the threat it answers.

## The claim (D-371)

On the dark trials of the 11 unseen Kim 2017 flies, the engine holding the bump at the k read on Kim
2017's 10 visual-environment flies (D-365), with each fly's own read noise and drift noise from its
short lags, predicts the bump's changes over 10 to 30 s better than free drift with its own read
noise and drift noise from the same short lags and no holding. Free drift is the engine with k of 0.
Each model's noise is fitted under its own form on the same lags (phase 3, T32). The lit trials are
not read and stay unopened as a reserve. One prediction, one test, hit or miss. The lags were 2 to
10 s in the draft and moved in phase 3 (T33, T32, T10, below). What the test reads is whether the
changes are bounded as the engine at this k predicts. It does not read that the bound is a fixed
place: a bump held at the same rate to a centre that itself wanders satisfies the claim as worded
(T10), so a hit is read as holding at about the engine's rate and not as an anchor.

The engine's k is 0.229 per s, the median over the 10 visual-environment flies' fitted k
(`reports/bio/fly_prediction/dark_holding.json.gz`, D-365), their quartiles 0.170 and 0.369, 8 of
10 intervals above 0. That k is a derived number from flies already read and is labelled so. The
11 flies' k is not fitted for the test. It is fitted and reported beside, exploratory, after the
test.

## The flies and what was seen of them

The 11 flies are the prediction list's Kim 2017 rows (`prereg/bio_split_prediction.tsv`, its
SHA-256 logged in D-328): 20160613a, 20160613b, 20160614a to 20160614f, 20160615a, 20160615b and
20160615d, in 19 sessions of `04._powerbox_bump_shifting.zip`. Each session holds 61 trials, 60
lit trials of 9 s and one trial of 90 s and 708 volumes with no light, in closed loop on a dark
pattern. A volume is 7 frames of 0.018 s, 0.126 s. Flies with two sessions have two dark trials.

What was seen of them before today, as the list's note states it: trials per session, trials by
kind and by light setting, ROIs per trial and frames per session, the light's frame window and the
frame interval, seen before admission (D-320), and no signal used by any earlier result. The fly
prediction protocol on #249 added nothing to this. None of the 11 flies' signals has been opened,
and the dark trials' volumes are opened only on her "score".

## The read

Each dark trial is read as the fly prediction protocol reads it, with the two changes of phase 3
(T5 and T2). The 16 ROIs' even-line or odd-line series, whichever the light does not use, one
value a volume, the volume's closing frame of the deposit's running maximum, on raw F with no dF
over F (`fly_prediction.volumes_of`, the read as the code does it, T24). The phase is the authors'
population vector over the 16 wedges at the code's angles (`scout_kim2017_step4.pva`). A volume is
unreadable when its normalised vector length is under the amplitude floor, set per trial by D-273's
rule on the trial's own permuted amplitudes, or when its raw vector length (each volume less its
median over the wedges, summed at the code's angles) is under 0.3 of the trial's 90th percentile of
raw vector length (`fly_dark_holding.phase_of`, RAW_FLOOR_SHARE and RAW_FLOOR_PCT). The second
floor is phase 3's answer to T5: a dim volume whose concentration comes from a static pattern
across the wedges passes the first floor and is pinned at the pattern's angle, and the second drops
it. Taking each wedge less its 10th percentile over the trial was tried first and withdrawn, see
the fixes. The flying volumes are D-273's screen on the wing channels, a volume at rest when its
mean LWB is under 2 and its mean Freq under 1. A resting volume is unreadable for the fit, and a
change enters the test only when both its ends are flying and at least half of the volumes between
them are (the flight rule, FLIGHT_RULE, T2). The heading is the panel's x position, unwrapped, and
the closed loop is checked on each dark trial by the correlation of the heading's change with L_R
at 0.5 or more in size. A dark trial that shows the bar is left out and counted.

The fly's turning is taken out as the fly prediction protocol takes it out (D-342, D-347): g, the
slope of the bump's change on the lagged heading's change over 4-volume steps, fitted per fly on
its dark trials, and the corrected read is the phase less g times the lagged heading's change since
the trial's start. On the 10 visual-environment flies g was within 0.03 of 0 in every fly.

## The fit on short lags, frozen

Per fly, pooled over its dark trials, on the corrected read with the resting volumes unreadable:
the mean square wrapped change at lags 1.0 to 3.0 s in steps of 0.25 s (FIT_LAGS_S, each trial's
lag in volumes rounded from its own volume time), over every pair of readable volumes. Each model
fits its own sigma and R to these nine numbers under its own form. Free drift's is a line in the
lag in seconds: sigma, the drift noise in degrees a root second, is the root of the slope, and R,
the read error in square degrees, is the intercept over 2, floored at 0
(`fly_dark_holding.line_fit`,
the keys sigma and R). The engine's is its own variance form at k 0.229: the mean square at each lag
regressed on the engine's variance per unit sigma squared, averaged over that lag's pairs with their
own start times, the intercept 2R (`fly_dark_holding.engine_form_fit`, the keys sigma_engine and
R_engine). The draft fitted one line on lags 1 to 8 volumes, 0.126 to 1.0 s, the engine's sigma and
R rows' rule, and gave both models the same sigma and R. The move to 1 to 3 s is phase 3's answer
to T4, T18 and T28: a read error whose correlation time is under a second then sits in R and not in
sigma, and free drift's prediction at the test lags is an extrapolation of 3- to 30-fold in the lag
rather than 10- to 240-fold. Each model's own form is the answer to T32: a line over 1 to 3 s reads
about 0.64 of sigma when the engine is true and made the engine under-predict its own flies, which
the dev check and the positive control showed (the fixes, item 4). Every fitted number, g, both
sigmas and both Rs, the unreadable share, the flying share and the volume count, is written to
`reports/bio/fly_dark_holding/fit.json.gz` with the commit, and the file's SHA-256 is logged in a
D-row before the test is run. The test reads the frozen file and nothing else from the fit.

## The test

For each fly, each dark trial, and each test lag of 10, 20 and 30 s (TEST_LAGS_S, in volumes
rounded from the trial's own volume time, 79, 159 and 238 at 0.126 s), every pair of volumes the
lag apart gives one change, the wrapped difference of the corrected read at its two ends, when
both ends are readable and flying and at least half the volumes between them are flying (PAIRS
"all" with the flight rule). The draft cut non-overlapping blocks at 2, 5 and 10 s, and in phase 2
the test then ran in 8% of datasets at the power flies' instrument (T31). The 2 s lag lies inside
the fit's range and is dropped (T33). At k 0.229 the engine's variance has saturated by 10 s, so
10, 20 and 30 s are the lags where a bounded and a growing spread differ most, and the longest
spread a 90 s trial reads three times over enters the score (T10). The 5 s lag is dropped too: the
line on 1 to 3 s under-reads sigma when the engine is true (T32), and at 5 s that under-reading
favours free drift even then, so the lag cost power without adding a check (the dev check at 100
datasets, derived: power at k 0.229 was 70% at lags 5, 10 and 20 s and 92% at 10, 20 and 30 s at
the power flies' instrument, with every false-hit null at 0% under both). Pairs at one lag overlap,
and share their stretch with the other lags, which does not enter the test, since the test uses
one number a fly.

Each model gives a change its wrapped normal density with mean 0 and its variance. For a block
starting t0 s after the trial's start and lasting tau s, the engine's variance is

    (1-exp(-k tau))^2 sigma^2 (1-exp(-2k t0)) / (2k) + sigma^2 (1-exp(-2k tau)) / (2k) + 2R

the fly prediction protocol's form for a bump that started at its place at the trial's start
(`fly_prediction.engine_var`, here per block and not averaged). Free drift's variance is sigma^2 tau
plus 2R, the same form at k of 0. The wrapped normal sums the normal density over the change plus
360 m degrees for m from -5 to 5. A fly's score under a model is the mean log density over its
pairs at the three lags. D is the engine's score less free drift's.

A lag longer than every one of a fly's trials is not read and is listed so, which is how the
positive control's 15 s trials are scored at 10 s alone (T26). A fly is scored when both models'
sigma are finite and above 0 and it has 20 or more pairs at each lag read. The test is the exact
sign-flip test on the mean of D over the scored flies, one-sided
for a positive mean: p is the share of the 2^n sign patterns whose mean is at least the observed,
every pattern up to 16 flies and 200,000 sampled patterns above that (the Kim 2019 control has 54
flies). The prediction hits when p is 0.05 or less. With fewer than 6 scored flies the test is not
run and the result says so. That is the one test. Each fly's D, score, pairs at each lag and
fitted numbers are in the per-fly table.

Reported beside, not conditions: each fly's own k by the fly prediction protocol's fit on lags 1
to 80 (`fly_prediction.k_fit`), its root mean square change at each lag against both models', and
the test rerun with each fly's own k in place of 0.229, labelled exploratory.

## What the engine claims and where its anchor is (D-357)

In the engine the basin's place is the compass's place at the trial's start, the anchor, carried
along by the fly's turning at the turning gain, and nothing else moves it in darkness. The engine
run 90 s with no light holds the bump's spread about its start place at the basin's own width,
sigma over the root of 2k, where free drift's spread grows without bound. The claim tested is that
this holding, at the k the 10 visual-environment flies gave, is in the 11 flies' dark trials. The
anchor is a convention of the engine, not an anatomy, and the test reads the bump's changes from
each block's start, which under the engine's form depend on the time since the trial's start only
through the first term above.

## What Kim 2017 reports on the dark trials, from documents only

The paper's text, read in the scout (`docs/bio/scouting_kim2017.md`,
`docs/bio/scouting_fly_kim2017.md`), says the bump persists in darkness and "eventually drifted in
some flies". The paper reports no rate of return toward a place, no variance of the bump's change
against the lag in darkness, and no k. The qualitative fact that a bump persists in darkness is
known from Seelig and Jayaraman
2015 and from this paper. The quantity tested here, that the changes over 2 to 10 s are bounded as
the engine's basin bounds them at 0.229 per s against growing as free drift grows them, is not in
the paper. The threat audit checks this claim against the methods text.

## The k from D-365 and how it was read

The 10 visual-environment flies' dark trials, 10 trials of 15 s a fly, were read by the same reader
and corrected by the same g, and k was fitted per fly by least squares of the mean square change
at lags 1 to 80 volumes against the engine's form with sigma and R held at the line's values
(`scripts/bio/fly_prediction_dark_holding.py`). No part of that fit was adjusted on seeing its
result, and the test's lags, blocks and score were not fixed then. The k is in-sample for those 10
flies, which is why the positive control on them is labelled in-sample for k. The 11 flies were
not opened for it.

## The threat table (D-372, phase 1)

Three reviewers with fresh context read the draft at bd99e83, the reader code, the scout notes
standing in for the paper's methods, which the scout could not fetch, and the data inventory, each
told to break the design in one area. Their reports are kept as received in
`reports/bio/fly_dark_holding/threat_audit/`. Their lists are merged here with the seed list. No
seed threat is dropped: where one cannot apply, the row says why. Each row names its check: a
planted twin by its arm name in `fly_dark_holding_twins.py`, a control on flies already read, or
an argument from documents with the source named. The result and status columns are filled from
the batch (phase 2) and, after the one round of fixes, from the rerun (phase 3).

| id | threat | kind | check | result | status |
|---|---|---|---|---|---|
| T1 | The 90 s trial may show a closed-loop bar. Its pattern `brt zro bar_01_88` is also the zip-12 behaviour sessions' pattern, which the paper's figure S2E shows with a bar, and the no-bar check (Ypos above 1.5) was derived on `brt one bar`. A bar tethers the bump and confines the heading, a basin with no attractor. | false hit | twins null_bar (pull 1.0 toward the bar's place, fixating heading with saccades) and null_bar_dim (pull 0.3, g 0.5). Document check: `result.Pats` and Ypos of a zip-12 behaviour session, on no protected list, which the session's tooling refused to open without her word. | Phase 2: null_bar 0.0% (0.0 to 0.4) conservative, ran in 87 of 1000, when run 0.0% (0.0 to 4.2) of 87. null_bar_dim 0.0% (0.0 to 0.4) conservative, ran in 82 of 1000, when run 0.0% (0.0 to 4.5) of 82. Phase 3: null_bar 0.0% (0.0 to 0.4) conservative, ran in 999 of 1000, when run 0.0% (0.0 to 0.4) of 999. null_bar_dim 0.0% (0.0 to 0.4) conservative, ran in 999 of 1000, when run 0.0% (0.0 to 0.4) of 999. Phase 3: null_bar and null_bar_dim conservative at 0.0%. The document check on result.Pats was not run, it waits on her word. | open |
| T2 | The fly rests for part or all of the trial. A resting fly's bump sits still for no attractor reason, and the draft has no flight rule, while the authors' dose-response analysis kept non-flying points. | false hit | twins null_rest_all (sigma 2 throughout), null_rest_bouts (flight 20 s, rest 10 s), null_rest_long (30 s and 40 s), null_rest_first10, null_rest_wedge (rest halves the height). Control: the positive-control flies' flying shares by both screens, reported. | Phase 2: null_rest_all 0.2% (0.1 to 0.7) conservative, ran in 13 of 1000, when run 15.4% (4.3 to 42.2) of 13. null_rest_bouts 0.0% (0.0 to 0.4) conservative, ran in 79 of 1000, when run 0.0% (0.0 to 4.6) of 79. null_rest_first10 0.1% (0.0 to 0.6) conservative, ran in 71 of 1000, when run 1.4% (0.2 to 7.6) of 71. null_rest_long 0.2% (0.1 to 0.7) conservative, ran in 66 of 1000, when run 3.0% (0.8 to 10.4) of 66. null_rest_wedge 0.0% (0.0 to 0.4) conservative, ran in 3 of 1000, when run 0.0% (0.0 to 56.1) of 3. Phase 3: null_rest_all 0.0% (0.0 to 0.4) conservative, ran in 0 of 1000, when run never ran. null_rest_bouts 0.0% (0.0 to 0.4) conservative, ran in 580 of 1000, when run 0.0% (0.0 to 0.7) of 580. null_rest_first10 0.0% (0.0 to 0.4) conservative, ran in 996 of 1000, when run 0.0% (0.0 to 0.4) of 996. null_rest_long 0.0% (0.0 to 0.4) conservative, ran in 82 of 1000, when run 0.0% (0.0 to 4.5) of 82. null_rest_wedge 0.1% (0.0 to 0.6) conservative, ran in 177 of 1000, when run 0.6% (0.1 to 3.1) of 177. Phase 3: the positive control's flying shares by D-273's screen 0.83 to 1.00, median 0.97. | passes |
| T3 | The fly's turning reaches the bump through a confined heading, or the coupling's lag differs from M5 v2's form so the fitted g is low and a bounded residual remains. | false hit | twins null_turning_fix (g 1.0, fixating heading), null_turning_lag (g 0.3 at a one-volume lag with no averaging), null_turning_rotate (g 1.0, steady rotation with saccades). | Phase 2: null_turning_fix 0.0% (0.0 to 0.4) conservative, ran in 76 of 1000, when run 0.0% (0.0 to 4.8) of 76. null_turning_lag 0.0% (0.0 to 0.4) conservative, ran in 86 of 1000, when run 0.0% (0.0 to 4.3) of 86. null_turning_rotate 0.0% (0.0 to 0.4) conservative, ran in 86 of 1000, when run 0.0% (0.0 to 4.3) of 86. Phase 3: null_turning_fix 0.0% (0.0 to 0.4) conservative, ran in 999 of 1000, when run 0.0% (0.0 to 0.4) of 999. null_turning_lag 0.0% (0.0 to 0.4) conservative. null_turning_rotate 0.0% (0.0 to 0.4) conservative. | passes |
| T4 | The read error is not white: a mean-reverting component with a correlation time of 0.1 to 2 s rises over lags 1 to 8 and is booked as sigma, so free drift over-predicts the long lags and the engine lands nearer. The seed's indicator smoothing is the other half (T15). | false hit | twins null_colour_t02, null_colour_t05, null_colour_t10 (OU read error, variance 100 or 400, time 0.25, 0.5 or 1.0 s), null_excursions (brief 60 degree excursions at 0.2 a second). Control: the mean square at lags 1 to 24 against the line on the positive-control flies (`lag_curve_positive` in controls.json.gz). Phase 3: the fit on lags 1 to 3 s, each model under its own form, and twins power_k229_colour, power_k229_colour_ve. | Phase 2: null_colour_t02 1.0% (0.5 to 1.8) conservative, ran in 86 of 1000, when run 11.6% (6.4 to 20.1) of 86. null_colour_t05 1.1% (0.6 to 2.0) conservative, ran in 81 of 1000, when run 13.6% (7.8 to 22.7) of 81. null_colour_t10 3.7% (2.7 to 5.1) passes, ran in 82 of 1000, when run 45.1% (34.8 to 55.9) of 82. null_excursions 6.9% (5.5 to 8.6) passes, ran in 78 of 1000, when run 88.5% (79.5 to 93.8) of 78. Phase 3: null_colour_t02 0.0% (0.0 to 0.4) conservative, ran in 999 of 1000, when run 0.0% (0.0 to 0.4) of 999. null_colour_t05 0.0% (0.0 to 0.4) conservative, ran in 995 of 1000, when run 0.0% (0.0 to 0.4) of 995. null_colour_t10 0.8% (0.4 to 1.6) conservative, ran in 995 of 1000, when run 0.8% (0.4 to 1.6) of 995. null_excursions 0.1% (0.0 to 0.6) conservative, ran in 971 of 1000, when run 0.1% (0.0 to 0.6) of 971. power_k229_colour 98.0% (96.9 to 98.7), ran in 996 of 1000, when run 98.4% (97.4 to 99.0) of 996. power_k229_colour_ve 99.9% (99.4 to 100.0). Phase 3: the lag curve on the positive control's flies rises to 1 s, flattens over 1 to 3 s and grows again by 10 s (controls.json.gz, lag_curve_positive). | passes |
| T5 | A static uneven baseline or gain pattern across the 16 wedges on raw F pulls the read phase toward a fixed angle and pins it when the bump is dim, and the amplitude floor passes the pinned volumes because it tests concentration, not motion. | false hit | twins null_baseline (a first-harmonic baseline of 0.3 of the peak plus one wedge at 0.5), null_gains (gains spread 0.3), with the floor applied by D-273's rule to the twin's image. Phase 3: the raw floor, and twin null_baseline_half at half the planted size. | Phase 2: null_baseline 14.6% (12.5 to 16.9) fails, ran in 184 of 1000, when run 79.3% (72.9 to 84.6) of 184. null_gains 0.0% (0.0 to 0.4) conservative, ran in 6 of 1000, when run 0.0% (0.0 to 39.0) of 6. Phase 3: null_baseline 5.8% (4.5 to 7.4) passes, ran in 909 of 1000, when run 6.4% (5.0 to 8.2) of 909. null_baseline_half 0.7% (0.3 to 1.4) conservative, ran in 897 of 1000, when run 0.8% (0.4 to 1.6) of 897. null_gains 0.2% (0.1 to 0.7) conservative, ran in 841 of 1000, when run 0.2% (0.1 to 0.9) of 841. | passes |
| T6 | Unreadability depends on the state: volumes far from the start place, or moving fast, fall under the floor, so the scored blocks come from the sitting state. | false hit | twins null_floor_state (faint beyond 60 degrees from the start) and null_speed_faint (faint above 60 degrees a second). | Phase 2: null_floor_state 0.0% (0.0 to 0.4) conservative, ran in 0 of 1000, when run never ran. null_speed_faint 0.0% (0.0 to 0.4) conservative, ran in 7 of 1000, when run 0.0% (0.0 to 35.4) of 7. Phase 3: null_floor_state 4.6% (3.5 to 6.1) passes, ran in 218 of 1000, when run 21.1% (16.2 to 27.0) of 218. null_speed_faint 0.4% (0.2 to 1.0) conservative, ran in 828 of 1000, when run 0.5% (0.2 to 1.2) of 828. | passes |
| T7 | Bleaching and a read error that rises along the 90 s mimic the engine's time-since-start term. | false hit | twin null_bleach (height falling with time 300 s, noise rising threefold). | Phase 2: null_bleach 0.0% (0.0 to 0.4) conservative, ran in 0 of 1000, when run never ran. Phase 3: null_bleach 0.4% (0.2 to 1.0) conservative, ran in 466 of 1000, when run 0.9% (0.3 to 2.2) of 466. | passes |
| T8 | Light-evoked fluorescence left by the preceding lit trial pins the read near the lit wedge in the first seconds and sets a biased start place, where the engine predicts the smallest changes. | false hit | twins null_afterglow_t10 and null_afterglow_t20 (a static peak of height 2 decaying with 1.02 or 2.04 s). Exposure: the dark trial's index and the preceding trial's light, from non-neural fields, reported on "score". | Phase 2: null_afterglow_t10 0.0% (0.0 to 0.4) conservative, ran in 11 of 1000, when run 0.0% (0.0 to 25.9) of 11. null_afterglow_t20 0.0% (0.0 to 0.4) conservative, ran in 29 of 1000, when run 0.0% (0.0 to 11.7) of 29. Phase 3: null_afterglow_t10 0.4% (0.2 to 1.0) conservative, ran in 923 of 1000, when run 0.4% (0.2 to 1.1) of 923. null_afterglow_t20 0.0% (0.0 to 0.4) conservative, ran in 964 of 1000, when run 0.0% (0.0 to 0.4) of 964. | passes |
| T9 | A block counts when its two ends are readable, so a block spanning an unreadable rest counts, and a bump that re-forms where it was reads as holding. | false hit | twins null_gap_runs (three 5 s gaps, the bump continuing) and null_refrom (re-forming at a random place, the false-miss direction). | Phase 2: null_gap_runs 0.0% (0.0 to 0.4) conservative, ran in 16 of 1000, when run 0.0% (0.0 to 19.4) of 16. null_refrom 0.0% (0.0 to 0.4) conservative, ran in 5 of 1000, when run 0.0% (0.0 to 43.4) of 5. Phase 3: null_gap_runs 0.0% (0.0 to 0.4) conservative, ran in 981 of 1000, when run 0.0% (0.0 to 0.4) of 981. null_refrom 0.0% (0.0 to 0.4) conservative, ran in 900 of 1000, when run 0.0% (0.0 to 0.4) of 900. | passes |
| T10 | A hit does not establish holding toward a fixed place: an OU process around a wandering centre, or a fast jitter on a slow diffusion, bounds the 2 to 10 s changes without an anchor, and the anchor's place enters the score only through a term below 1% after 10 s. | claim | twins null_centre_walk3, null_centre_walk6 (the centre a random walk at 3 or 6 degrees a root second) and null_two_timescale (fast OU of variance 100 at rate 2 plus free drift at sigma 7.5). Document: the claim is restated as what the score reads, and the spread from the start at 10, 30, 60 and 90 s is reported beside. | Phase 2: null_centre_walk3 3.1% (2.2 to 4.4) conservative, ran in 97 of 1000, when run 32.0% (23.5 to 41.8) of 97. null_centre_walk6 1.4% (0.8 to 2.3) conservative, ran in 84 of 1000, when run 16.7% (10.2 to 26.1) of 84. null_two_timescale 6.2% (4.9 to 7.9) passes, ran in 93 of 1000, when run 66.7% (56.6 to 75.4) of 93. Phase 3: null_centre_walk3 79.3% (76.7 to 81.7) fails, ran in 996 of 1000, when run 79.6% (77.0 to 82.0) of 996. null_centre_walk6 6.0% (4.7 to 7.6) passes, ran in 993 of 1000, when run 6.0% (4.7 to 7.7) of 993. null_two_timescale 0.0% (0.0 to 0.4) conservative, ran in 992 of 1000, when run 0.0% (0.0 to 0.4) of 992. Phase 3: judged as a null the 3 degree centre walk fails and the 6 degree one passes. Read as a claim row, both hold the bump at k 0.229 to a wandering centre and satisfy D-371's claim as worded (the fixes, item 6), a judgement flagged for her. | fails as planted |
| T11 | The twins were specified at the wrong instrument. The 11 flies are imaged like D-273's power flies (R 20 to 318 square degrees, unreadable 0.30 to 0.89), not like the 10 visual-environment flies (R 0 to 7). Every mechanism above scales with R and the null's margin shrinks threefold. | false hit, all rows | every arm draws its flies from the 21 power flies (`step4_flies.json`). The arms ending `_ve` draw from the visual-environment flies beside. Twin power_bigR holds R at 300. | Phase 2: power_bigR 0.8% (0.4 to 1.6), ran in 57 of 1000, when run 14.0% (7.3 to 25.3) of 57. Phase 3: power_bigR 94.6% (93.0 to 95.8), ran in 987 of 1000, when run 95.8% (94.4 to 96.9) of 987. Phase 3: power at the power flies' instrument 98.3% (97.3 to 98.9) and at the visual-environment one 99.9% (99.4 to 100.0), power_bigR 94.6% (93.0 to 95.8). | passes |
| T12 | Heavy-tailed changes (re-formations, read flips near the floor) swing a fly's D. | false miss as planted, no false hit | twin null_heavy (Student t steps, 3 degrees of freedom), power_jumps (uniform jumps at 0.03 a second under the engine). | Phase 2: null_heavy 0.0% (0.0 to 0.4) conservative, ran in 95 of 1000, when run 0.0% (0.0 to 3.9) of 95. power_jumps 0.2% (0.1 to 0.7), ran in 92 of 1000, when run 2.2% (0.6 to 7.6) of 92. Phase 3: null_heavy 0.0% (0.0 to 0.4) conservative, ran in 997 of 1000, when run 0.0% (0.0 to 0.4) of 997. power_jumps 0.0% (0.0 to 0.4), ran in 998 of 1000, when run 0.0% (0.0 to 0.4) of 998. Phase 3: power_jumps 0.0% (0.0 to 0.4), a false miss as planted, null_heavy conservative. | false miss as planted |
| T13 | A fly drifts steadily in one direction, as many Kim 2019 flies did. | false miss | twins null_drift (5 to 20 degrees a second) and power_drift3 (3 of 11 flies drifting under the engine). | Phase 2: null_drift 0.0% (0.0 to 0.4) conservative, ran in 72 of 1000, when run 0.0% (0.0 to 5.1) of 72. power_drift3 1.7% (1.1 to 2.7), ran in 74 of 1000, when run 23.0% (14.9 to 33.7) of 74. Phase 3: null_drift 0.0% (0.0 to 0.4) conservative, ran in 999 of 1000, when run 0.0% (0.0 to 0.4) of 999. power_drift3 97.4% (96.2 to 98.2), ran in 997 of 1000, when run 97.7% (96.6 to 98.5) of 997. Phase 3: power_drift3 97.4% (96.2 to 98.2). | passes |
| T14 | The ring is a circle, so wrapped changes have bounded variance at long lags. The reviewers argue it cannot apply as a false hit: the score is the wrapped normal, free drift's own density on the circle, and the rms change at 10 s is under 60 degrees at these sigma. | cannot apply, planted anyway | twin null_wrap (sigma four times the fly's). | Phase 2: null_wrap 0.0% (0.0 to 0.4) conservative, ran in 84 of 1000, when run 0.0% (0.0 to 4.4) of 84. Phase 3: null_wrap 0.0% (0.0 to 0.4) conservative, ran in 998 of 1000, when run 0.0% (0.0 to 0.4) of 998. | passes |
| T15 | The indicator smooths the signal in time. The reviewers show this bends the short-lag line convex, floors R at 0 and makes both models under-predict, the engine more: a false miss, not a hit. Five of ten visual-environment flies have R at 0.0, the fingerprint. | false miss | twins null_smooth and power_smooth (an exponential kernel of 1.0 s on the path). | Phase 2: null_smooth 0.0% (0.0 to 0.4) conservative, ran in 73 of 1000, when run 0.0% (0.0 to 5.0) of 73. power_smooth 0.0% (0.0 to 0.4), ran in 76 of 1000, when run 0.0% (0.0 to 4.8) of 76. Phase 3: null_smooth 0.0% (0.0 to 0.4) conservative. power_smooth 91.8% (89.9 to 93.3), ran in 999 of 1000, when run 91.9% (90.0 to 93.4) of 999. Phase 3: power_smooth 91.8% (89.9 to 93.3). | passes |
| T16 | Increments at overlapping lags are counted as independent. Cannot apply to p: the test uses one number a fly and permutes flies. It raises the variance of a fly's D. | cannot apply | argument, and the null arm's false alarm rate. | Phase 2: null 0.0% (0.0 to 0.4) conservative, ran in 80 of 1000, when run 0.0% (0.0 to 4.6) of 80. Phase 3: null 0.0% (0.0 to 0.4) conservative. Phase 3: the null arm at 0.0% of 1,000. | passes |
| T17 | The sign-flip test's null is not symmetric under heavy tails or a steady drift. The reviewers show both skew D negative, so the one-sided test is conservative, never anti-conservative. | cannot apply as a false hit | argument, and null_heavy, null_drift. | Phase 2: null_drift 0.0% (0.0 to 0.4) conservative, ran in 72 of 1000, when run 0.0% (0.0 to 5.1) of 72. null_heavy 0.0% (0.0 to 0.4) conservative, ran in 95 of 1000, when run 0.0% (0.0 to 3.9) of 95. Phase 3: null_drift 0.0% (0.0 to 0.4) conservative, ran in 999 of 1000, when run 0.0% (0.0 to 0.4) of 999. null_heavy 0.0% (0.0 to 0.4) conservative, ran in 997 of 1000, when run 0.0% (0.0 to 0.4) of 997. Phase 3: null_heavy and null_drift at 0.0% of 1,000. | passes |
| T18 | Free drift with the short-lag sigma is a weak rival, a 10- to 80-fold extrapolation of a line through 0.126 to 1 s. Any sublinearity between 1 and 10 s, from any cause, is a win for the engine. | claim | null_two_timescale, and the ratio of the free-drift sigma fitted on lags 2 to 10 s to the short-lag sigma, reported beside per fly. | Phase 2: null_two_timescale 6.2% (4.9 to 7.9) passes, ran in 93 of 1000, when run 66.7% (56.6 to 75.4) of 93. Phase 3: null_two_timescale 0.0% (0.0 to 0.4) conservative, ran in 992 of 1000, when run 0.0% (0.0 to 0.4) of 992. Phase 3: null_two_timescale 0.0%. On the positive control's flies both models' sigma and R are in the rehearsal's fit.json.gz. | passes as planted |
| T19 | Seven flies pool a dose-response dark trial with a two-sites dark trial, two behavioural regimes, in one fit. | false hit or miss | null_rest_bouts in part. D per dark trial reported beside the per-fly D on "score". | Phase 2: null_rest_bouts 0.0% (0.0 to 0.4) conservative, ran in 79 of 1000, when run 0.0% (0.0 to 4.6) of 79. Phase 3: null_rest_bouts 0.0% (0.0 to 0.4) conservative, ran in 580 of 1000, when run 0.0% (0.0 to 0.7) of 580. Phase 3: not run. D per dark trial is reported beside the per-fly D on "score". | at score |
| T20 | Air puffs, which restart a stopped fly and can jump the bump, are not read. | exposure | puffs per dark trial with their times, reported on "score" from the Puff channel. | Phase 3: not run, reported on "score". | at score |
| T21 | The dark trial's place in the session is unknown. | exposure | the dark trial's index and the preceding trial's light, from non-neural fields, reported on "score". | Phase 3: not run, reported on "score". | at score |
| T22 | The two instrument checks test the loop and the y index, not darkness. | exposure | T1's document check. | Phase 3: as T1. | open |
| T23 | Session 20160614c has 6 frames a volume, 0.108 s, 826 volumes in its long trial. The draft fixed 0.126 s and lags in volumes. | correctness | the code takes each trial's own dt and cuts blocks by seconds. The twins' layout carries one such trial. | Phase 3: each trial's dt and the lags by seconds are in the code, the odd trial in the layout. | done |
| T24 | The text misdescribed the read: the code takes each volume's closing frame of the deposit's running maximum, on raw F, with no per-wedge normalisation. | exposure | the final text states the read as the code does it. | Phase 3: the read's section states the read as the code does it. | done |
| T25 | `volumes_of` refuses a trial whose odd and even line flags agree, and the draft has no fallback. | exposure | the fallback, the even lines, written before any fly is opened. | Phase 3: no fallback written, the stage still refuses such a trial. | open |
| T26 | The positive control is weak and in-sample: 15 s trials cut from the start, every 10 s block at the engine's easiest prediction, k fitted on these flies, the lags those of the exploratory report. | control | labelled in-sample for k. Its result is a consistency check, not a defence against T1 to T5. Phase 3: scored at the 10 s lag by the lag rule. Twins at its shape: power_k229_ve_short, power_k229_colour_ve_short, null_ve_short, null_colour_t05_ve_short, null_two_timescale_ve_short. | Phase 3: null_colour_t05_ve_short 0.0% (0.0 to 0.4) conservative. null_two_timescale_ve_short 0.0% (0.0 to 0.4) conservative. null_ve_short 0.0% (0.0 to 0.4) conservative. power_k229_colour_ve_short 94.9% (93.4 to 96.1). power_k229_ve_short 95.4% (93.9 to 96.5). Phase 3: the positive control does not hit: 10 of 10 flies scored at the 10 s lag, mean D -0.068, p 0.879. Twins at its shape hit at 95% (power_k229_ve_short, power_k229_colour_ve_short) and their nulls at 0.0%. | fails |
| T27 | The negative control is selected by the same reader's k and may be quiet by absence (unreadable 0.11 to 0.88). | control | the test on every fitted Kim 2019 fly beside the not-held set. | Phase 3: not held set 48 of 49 scored, mean D -0.317, p 1.00, no hit. Every fitted fly 52 of 54, mean D -0.301, p 1.00, no hit. Flying not read there, every volume counted as flying. | passes |
| T28 | The shuffle control keeps every change's size, so a resting or tethered dataset stays bounded after shuffling, and it destroys colour, so it cannot detect T4. | control | a second shuffle in runs of 8 volumes, which keeps colour below 1 s and removes holding beyond. | Phase 3: the positive control's flies shuffled in time hit in 24.5% (19.1 to 30.9) of 200 shuffles, fails. In runs of 8 volumes 12.5% (8.6 to 17.8), fails. The twins at the control's shape with no holding hit in 0.0% of 1,000. | fails |
| T29 | k differs widely between flies (0.04 to 0.54 on the visual-environment flies). | false miss | twin power_spread (each twin fly's k drawn from the 10 fitted values). | Phase 2: power_spread 3.5% (2.5 to 4.8), ran in 86 of 1000, when run 40.7% (30.9 to 51.3) of 86. Phase 3: power_spread 67.5% (64.5 to 70.3), ran in 997 of 1000, when run 67.7% (64.7 to 70.5) of 997. Phase 3: power_spread 67.5% (64.5 to 70.3), under the 80% bar. | false miss, under the bar |
| T30 | The fixed k makes the test one of k above about 0.13, so power at half the D-365 k is near the false alarm rate. | false miss, claim | twins power_k050, power_k100, power_k115, power_k150, power_k200, power_k500, for the size of holding the test would miss. | Phase 2: power_k050 0.0% (0.0 to 0.4), ran in 93 of 1000, when run 0.0% (0.0 to 4.0) of 93. power_k100 0.4% (0.2 to 1.0), ran in 74 of 1000, when run 5.4% (2.1 to 13.1) of 74. power_k115 0.8% (0.4 to 1.6), ran in 78 of 1000, when run 10.3% (5.3 to 19.0) of 78. power_k150 0.8% (0.4 to 1.6), ran in 82 of 1000, when run 9.8% (5.0 to 18.1) of 82. power_k200 2.1% (1.4 to 3.2), ran in 87 of 1000, when run 24.1% (16.4 to 34.1) of 87. power_k500 6.0% (4.7 to 7.6), ran in 76 of 1000, when run 78.9% (68.5 to 86.6) of 76. Phase 3: power_k050 0.4% (0.2 to 1.0), ran in 998 of 1000, when run 0.4% (0.2 to 1.0) of 998. power_k100 21.3% (18.9 to 23.9), ran in 999 of 1000, when run 21.3% (18.9 to 24.0) of 999. power_k115 38.5% (35.5 to 41.6), ran in 998 of 1000, when run 38.6% (35.6 to 41.6) of 998. power_k150 73.7% (70.9 to 76.3), ran in 996 of 1000, when run 74.0% (71.2 to 76.6) of 996. power_k200 93.7% (92.0 to 95.0), ran in 995 of 1000, when run 94.2% (92.5 to 95.5) of 995. power_k500 98.9% (98.0 to 99.4), ran in 990 of 1000, when run 99.9% (99.4 to 100.0) of 990. Phase 3: power at k 0.05, 0.10, 0.115, 0.15, 0.20, 0.50: 0.4%, 21.3%, 38.5%, 73.7%, 93.7%, 98.9%. The test is one of k above about 0.17 at 80%. | stated |
| T31 | 90 s is too short for a k this small in a fly with large read error, and with 70% unreadable few blocks have both ends readable, so flies go unscored and the test may not run. | false miss | every arm reports flies scored and blocks a fly. power_bigR at R 300. Phase 3: every pair at the lag, and power_k229_wedge_ve. | Phase 2: power_bigR 0.8% (0.4 to 1.6), ran in 57 of 1000, when run 14.0% (7.3 to 25.3) of 57. Phase 3: power_bigR 94.6% (93.0 to 95.8), ran in 987 of 1000, when run 95.8% (94.4 to 96.9) of 987. power_k229_wedge_ve 98.3% (97.3 to 98.9). Phase 3: the test ran in 996 of 1,000 datasets at the power instrument with a median of 9 flies scored. Under the wedge read power_k229_wedge 75.2% (72.4 to 77.8), ran in 806 of 1,000. | passes, wedge read under the bar |
| T32 | The line's sigma and R are biased against the engine when the engine is true (a concave short-lag curve), a handicap. | false miss | the fitted sigma and R medians in the power arms against the planted values. Phase 3: each model's own fit, the engine's sigma and R medians (sigma_engine) in the power arms. | Phase 3: the engine's own-form sigma median in power_k229 12.7 against the line's 10.1, the planted median 12.2. In power_k229_ve 13.0 against 10.3, planted median 13.2. | handicap measured |
| T33 | The 2 s blocks dominate the per-fly mean where the models differ least. | false miss | the power arms. A change of scoring, if the batch calls for it, in phase 3. | Phase 3: the lags are 10, 20 and 30 s. | done |
| T34 | The anchor's place is untested, and the engine tested is the basin form with k 0.229, not the engine's row at 0.1559. | claim | document: stated in the claim. The test at 0.1559 reported beside. | Phase 3: stated in the claim. The test at 0.1559 is reported beside on "score". | stated |
| T35 | Kim 2017 may already report dark holding in a form that gives the answer away. | claim | argument from documents: the scout holds the abstract's "held in darkness" and "eventually drifted in some flies", no rate, variance or k. The direction is known from Seelig and Jayaraman 2015 and D-365, and what is at risk is whether k is above about 0.13. | Phase 3: argument stands. | stated |
| T36 | The k from D-365 was carried in place of the engine's 0.1559 after D-365 showed it higher, and it was read by this test's reader, so a reader artefact that inflated it also sets the k tested. | claim | labelled as chosen among 0.156 and 0.229 after the exploratory result. The colour twin's k_fit on 10 twin flies of 10 by 15 s trials reports the k a colour artefact alone produces. | Phase 3: D-365's rule on 200 twin flies of the positive control's shape with no holding and a coloured read error reads k median 0.111 (5th to 95th 0.001 to 0.357), and on 200 holding at 0.229 with a white read error 0.170 (0.056 to 0.333). A colour artefact alone produces a k of D-365's order, so the k tested is not excluded as an artefact. | fails |

## The checks, one batch (D-372, phase 2)

Every check runs together at 1,000 datasets an arm where an arm is a twin, one time estimate for
the whole batch sent first. A twin dataset is 11 flies, each with sigma, R and unreadable share
drawn from the 10 visual-environment flies' fitted values, one or two dark trials of 708 volumes
as the 11 flies have them, the bump by the engine's equation on the circle at the arm's k, the
read by the arm's instrument, then the protocol's fit and test exactly as on the flies.

- A planted twin for every false-hit threat, each judged as a null under D-298 and D-300: fails
  when the upper end of its hit-rate interval is above 10%, conservative when the interval lies
  below 5%, recalibrated at 1,000 draws when the upper end is between 9% and 11% (D-300).
- Power at the D-365 k and at half of it, 11 flies, each fly's sigma and R from its short lags,
  the bar 80%.
- The positive control: Kim 2017's 10 visual-environment flies, with the final code. The test
  should hit. In-sample for k.
- The negative control: Kim 2019's flies that D-365 found not held. The test should not hit.
- The second negative control: the positive-control flies with each fly's changes shuffled in time
  within its trial, which keeps their sizes and removes any holding. The test should not hit.
- The dress rehearsal: the whole scoring path end to end on the positive-control flies' files, so
  that every field and every stop is exercised on real files of the same family.

## The one round of fixes (D-372, phase 3)

The batch at 4c047b3 (its records in `reports/bio/fly_dark_holding/phase2/`, its results in the
threat table's phase 2 entries) called for these changes. They were made at once, on twins and
read flies only, and the whole batch was rerun once on the changed design. Each is a switch at the
top of `fly_dark_holding.py` whose phase 2 value is written beside it, so either design can be
rerun.

1. T31 and T33, feasibility and the lags. At the power flies' instrument (unreadable share 0.70, R
   about 100) the draft's non-overlapping blocks left a median of 3 flies scored and the test ran
   in 8% of datasets, so power at k 0.229 was 2.3%. Every pair at the lag now counts (PAIRS "all")
   and a fly is scored at 20 pairs at each lag. The lags move to 10, 20 and 30 s (TEST_LAGS_S), the
   reasons in the test's section.
2. T2, the flight rule. Resting volumes are unreadable for the fit, and a change enters the test
   only when both ends and half its interior are flying (FLIGHT_RULE, FLIGHT_INTERIOR 0.5), the
   flying volumes by D-273's screen on the wing channels. The twins carry each trial's rest state.
   The Kim 2019 negative control has no wing channel of that form read, so every volume counts as
   flying there, stated in its record.
3. T4, T18 and T28, the read error's colour. The baseline twin aside, the phase 2 failures were a
   read error correlated below a second (null_colour_t05_ve 28.7%, the 8-volume block shuffle
   19.5%, and when the test ran, null_excursions 88.5%, null_two_timescale 66.7%, null_colour_t10
   45.1%). The fit moves to lags 1 to 3 s (FIT_LAGS_S), so that colour sits in R. Twins holding at
   k 0.229 with that colour (power_k229_colour and its _ve form) are added so power is measured on
   a read error like the flies' own.
4. T32, each model's own fit. With one line on 1 to 3 s for both models, sigma under the engine is
   read at about 0.64 of its value, and in the dev check the engine then under-predicted its own
   flies' spread: power at k 0.229 was 70% at lags 5, 10 and 20 s and 92% at 10, 20 and 30 s, and
   the positive control did not hit (mean D -0.20, p 0.95, derived, 10 flies). Each model now fits
   its own sigma and R on the same nine lags under its own form (`engine_form_fit` for the
   engine). In the dev check at 100 datasets this gave power 99% at the power instrument and 100%
   at the visual-environment one, with every mechanism null at 0%.
5. T5, the static pattern. null_baseline failed at both instruments (14.6% and 54.6%). Taking
   each wedge less its 10th percentile over the trial was tried first: the baseline twins passed,
   and on the positive control's flies the unreadable share rose to 0.30 to 0.52 from 0.01 to
   0.24, sigma doubled and R rose into the hundreds, because a held bump sits at its home wedges
   for most of a trial and the percentile takes the bump itself. It is withdrawn (STATIC_REMOVED
   False, kept as a switch). In its place a second floor on the raw vector length drops the dim
   volumes a static pattern pins (RAW_FLOOR_SHARE 0.3 of the trial's 90th percentile). The size of
   the static pattern on the read flies cannot be bounded below the planted size from their own
   trials, since the same percentile includes the bump, so the twin stays at the planted size and
   a twin at half that size (null_baseline_half) is added. In the dev check the planted size gave
   8% (4 to 15) with the second floor and 4% (2 to 10) without it at lags 10, 20 and 30 s.
6. T10, what a hit means. The centre-walk twins (null_centre_walk3 32.0% and null_centre_walk6
   16.7% when the test ran) hold the bump at k 0.229 to a wandering centre. The engine at that k
   predicts their changes better than free drift, so they satisfy D-371's claim as worded and are
   not false hits against it. The claim's section now states what the test reads and what it does
   not, the hit template carries it, and the 20 and 30 s lags are added. Their rows stay in the
   table with their numbers. This reading of T10 is a judgement made here and is flagged for her.
7. T36, the k a colour artefact alone produces. The table named this check in phase 1 and no code
   ran it in phase 2. The controls now fit k by D-365's rule on 200 twin flies of the positive
   control's shape with no holding and a coloured read error, beside 200 holding at 0.229 with a
   white one.
8. T26, the positive control. It is read by this protocol's read, both floors and the flight rule
   from the trials' wing channels, where phase 2 read it as D-365 did. Its dark trials are 15 s,
   so of the three lags only 10 s is read on it, by the lag rule in the test's section. Twins at
   its shape, 10 flies with 10 trials of 15 s at the visual-environment instrument, are added
   (the arms ending _short) so its power under this design is measured beside it.
9. T31, feasibility at the harsh read. A wedge-read power arm at the visual-environment
   instrument (power_k229_wedge_ve) is added beside power_k229_wedge.

Unchanged: k 0.229, the wrapped normal score, the sign-flip test and its 0.05, the 6-fly floor,
D-273's floor rule, the turning correction. No change was made for a threat the batch did not
raise. The dev checks named above ran at 100 datasets an arm on the twins only, to set the
switches before the one rerun. Their numbers are derived and the rerun's numbers replace them.

## The verdict rule (D-372, phase 3)

One round of fixes on twins and read flies only, each written beside the threat it answers, then
the whole batch rerun once. The design is final only when every false-hit null passes, power at
the D-365 k reaches 80%, the positive control hits, and both negative controls stay quiet. A
threat that can be neither planted nor excluded counts as a fail. A fail after the one round stops
the work, and the prediction is reported as not testable on these flies with the threat table as
the finding.

### The verdict, 11 December 2026, after the one round

The rerun at 6ff371f, 61 arms at 1,000 datasets, the controls and the rehearsal, gives:

- Every false-hit null of a mechanism passes: 36 of the 40 null arms are conservative,
  null_baseline 5.8% (4.5 to 7.4), null_floor_state 4.6% (3.5 to 6.1) and
  null_centre_walk6 6.0% (4.7 to 7.6) pass. null_centre_walk3 79.3% (76.7 to 81.7)
  fails as a null and is read as a claim row (T10).
- Power at the D-365 k reaches the bar: power_k229 98.3% (97.3 to 98.9) at the power flies'
  instrument, 99.9% (99.4 to 100.0) at the visual-environment one, 98.0% (96.9 to 98.7)
  with a coloured read error. Under the wedge read at the power instrument
  75.2% (72.4 to 77.8), under the bar. At half the k 38.5% (35.5 to 41.6), as T30 said.
- The positive control does not hit: 10 of 10 visual-environment flies scored at
  the 10 s lag, mean D -0.068, p 0.879. Twins at its shape with the same flies'
  sigma, R and unreadable share hit in 95.4% and
  94.9% of datasets, so the miss is the flies', not the
  design's power at that shape.
- The negative control on Kim 2019's flies stays quiet (48 of 49 scored, mean D -0.32, p 1.0). The
  second negative control does not: the positive control's flies shuffled in time hit in 24.5% (19.1
  to 30.9) of 200 shuffles, and in runs of 8 volumes 12.5% (8.6 to 17.8), both fail under D-298,
  where the twins at the same shape with no holding hit in 0.0% of 1,000.
- T36: D-365's rule reads k 0.111 (0.001 to 0.357) from a coloured read error with
  no holding, and 0.170 (0.056 to 0.333) from holding at 0.229 with a white one,
  so the k tested is not excluded as an artefact.

Three of the five conditions fail (the positive control, the second negative control, and T36 as a
threat neither planted away nor excluded). Under D-372 the prediction is not testable on these
flies by this design, the threat table above is the finding, and no second round is run today.
What the positive control's flies show, in the lag curve beside the controls: the mean square
change rises to 1 s, flattens over 1 to 3 s and grows again by 10 s. The plateau is what D-365's
fit over lags 0.1 to 10 s read as holding at k 0.229 per s. Booked as read error, as this design
books it, the bump's spread at 10 s on those flies is not predicted better by holding at that k
than by free drift. The 11 flies stay unopened.

## Report templates, written before scoring

A hit. On the dark trials of the 11 unseen flies, the engine holding the bump at k 0.229 per s
with each fly's own sigma and R beat free drift, mean D X, p Y, N of 11 flies scored. The per-fly
table gives each fly's D. The twins under this design hit at the planted k 0.229 in X% of datasets
and at half of it in Y%, and every planted false hit stayed under its bar, so a hit is read as
holding of at least about the size the twins find. It is read as the bump's changes over 10 to
30 s being bounded at about the engine's rate, not as a fixed anchor (T10). The flies' own k,
exploratory, has median X.

A miss. On the dark trials of the 11 unseen flies, the engine holding the bump at k 0.229 per s
did not beat free drift, mean D X, p Y, N of 11 flies scored. The twins under this design found
the planted k 0.229 in X% of datasets and half of it in Y%, so a holding below about Z per s would
have been missed more often than found. The flies' own k, exploratory, has median X, and the root
mean square change at 10 s was X degrees against the engine's Y and free drift's Z. The miss is
reported as a miss and is not reworked.

## Where this departs from the #249 draft

Each departure from the fly prediction protocol as #249 left it at 2b587c1, with its reason.

1. The claim. The push-return test is withdrawn as a test and kept as a record with the finding
   from the 21 read flies (D-371): the return measured on the read flies at the chosen wait was
   about a third of the landscape row's, and the row's k was fitted on a stretch carrying the
   light's own fluorescence. The one prediction is dark holding at D-365's k.
2. The data. The dark trials only, one or two a fly. The lit trials stay unopened as a reserve
   (D-371). #249 read the lit trials' pushes and their landing windows.
3. The read. The same reader code, with two floors in place of one (the raw vector length floor,
   T5) and the flight rule (T2), neither of which #249 had. The text states the read as the code
   does it, raw F at each volume's closing frame, where #249's text said dF over F (T24).
4. The fit. #249 fitted one line on lags 1 to 8 volumes for sigma and R, the engine's rows' rule,
   and fitted each fly's k. Here no k is fitted for the test, the lags are 1 to 3 s, and each
   model fits its own sigma and R under its own form (T4, T18, T28, T32). The fit is frozen and
   hashed before the test as in #249.
5. The test. #249 scored each admitted push's return against the row's k. Here the score is the
   wrapped normal log density of every change over 10, 20 and 30 s under each model, one number
   a fly, the exact sign-flip test over flies, as in #249's test over flies.
6. The twins. #249's twins planted the light's decay and the steering leak. Here 61 arms plant
   every threat in the table at the power flies' instrument and at the visual-environment one,
   with the wedge read for the threats that live in the image.
7. The controls. #249 had the rehearsal on the 21 read flies. Here D-372 adds the positive
   control on the visual-environment flies, two negative controls on Kim 2019's flies and on the
   positive control's flies shuffled in time, the T36 check, and the rehearsal on real files of
   the control's family.
8. The audit. The threat table from three fresh reviewers, which #249 did not have (D-372 phase 1,
   D-373 for every later protocol).

## Order from here

1. Phase 1, the threat audit, then the threat table here.
2. Phase 2, the batch, one time estimate first.
3. Phase 3, one round of fixes, the rerun, the verdict.
4. Phase 4, the final text and one report, then stop.
5. Her "Approved, #N", the merge and the tag. Her "score": the fit, frozen and hashed, the test,
   the result as a hit or a miss with the per-fly table. Her "figures seen".
