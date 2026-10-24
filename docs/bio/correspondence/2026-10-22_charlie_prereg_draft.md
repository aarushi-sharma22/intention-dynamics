# For Charlie: the Phase 1 preregistration, its toy, and its result on Inagaki

Prepared on 22 October 2026 and updated the same day after the held-out scoring. Not yet
sent. Aarushi decides when it goes (D-127).

## The message

Dear Charlie,

I froze the preregistration for the mouse half of the project at the tag prereg-bio1-v1,
amended it twice before scoring, once to close the questions the tag left open and once to
add a check on reading blur, and have now scored it once on the held-out half of Inagaki et
al.'s silencing data. The store failed. Its gain in held-out likelihood over a single well
was smaller than the penalty its per-session splines paid, and the tables are below. Under
the preregistration a failure reopens nothing in it, so any change goes into a new
preregistration for the next dataset. Before I write that, I would value your eye on three
statistical choices, the nested penalty first, since it decided the result.

The primary test is a held-out path log-likelihood. For each held-out silenced trial, it
scores how well each model predicts the next decoded position from the current one, pooled
over sessions. The store, a fitted landscape, is compared with two rivals: a single well,
and a well whose centre the cue sets.

Aarushi

## The scored result

Scored on 503 held-out silenced trials in 19 Inagaki sessions, 5,533 transitions, with
intervals from 1,000 bootstrap resamples of sessions (`reports/bio/inagaki_fit/results_note.md`,
D-131). The store passes only when its margin over the best rival has an interval wholly
above zero.

| comparison | pooled margin | 95% interval | note |
|---|---|---|---|
| store over single_well | -107.6 | -161.3 to -61.9 | likelihood ratio 41.4 less penalty 149.0 |
| store over cue_driven | 11.8 | -45.8 to 66.5 | no penalty |

By condition, the path log-likelihoods summed over the scored sessions. The penalty belongs
to each session's spline and is not split by condition.

| condition | scored trials | transitions | store | single_well | cue_driven | store less single_well | store less cue_driven | against the minimum on its own |
|---|---|---|---|---|---|---|---|---|
| alm_both 0.2 mW | 172 | 1,892 | -3,262.2 | -3,274.8 | -3,260.5 | 12.6 | -1.8 | below the minimum |
| alm_both 0.3 mW | 331 | 3,641 | -6,441.7 | -6,470.5 | -6,455.2 | 28.8 | 13.6 | at or above it |

## The three questions

1. The nested penalty. The store's spline contains the single well's linear drift, so on
   single-well data the two coincide. We score that comparison as a likelihood ratio less
   the spline's effective degrees of freedom summed over sessions (D-116). On Inagaki each
   session fitted its own spline, and the splines paid 149.0 between them against a raw
   gain of 41.4. For the next dataset we are weighing one landscape shared across sessions,
   in the rescaled units where each session's training trials end at -1 and +1, which would
   pay its penalty once. Is a shared landscape in rescaled units the right penalised
   comparison, and is summed effective degrees of freedom the right penalty for a held-out
   likelihood, or would you use another? On the toy the store's ratio over the single well
   on single-well data was -0.5, -4.3 and 10.3 at 20, 40 and 100 cells against penalties of
   19.9, 25.1 and 27.0, and with true positions -2.2, -2.4 and -2.0, the expected nested
   result (T-T14). Added on 24 October, as computed (D-152, D-156): on the v2 toy, where the
   store, single_well and cue_driven are splines on the same knots held to their shape
   classes, the store's effective degrees of freedom less cue_driven's came out from -3 to -9,
   since cue_driven's two falling splines, one per cue side, hold more distinct coefficients
   than the store's one spline, so that comparison is not nested (T-T31).

2. The rule for passing. The store passes when its pooled margin over the best rival has a
   95% percentile interval, from 1,000 bootstrap resamples of sessions, wholly above zero,
   with no further threshold (D-113, D-117, D-131). Is resampling whole sessions, with no
   threshold beyond the interval, the right rule for a margin summed over sessions of
   unequal size? On Inagaki the sessions held 8 to 50 scored trials. On the toy's two_wells
   landscape the store's margin was 15.7, 0.8 to 34.7, over 4 sessions at 40 cells, and
   46.4, 29.1 to 67.6, over 5 sessions at 100 cells (T-T14).

3. The minimum pooled count. The test runs only when at least 250 scored silenced trials
   are pooled (D-118), above the roughly 200 at which the fitted store cleared zero at 40
   cells on the toy (T-T14, Amendment 1). Is a minimum taken from the toy defensible, and is
   250 enough? On Inagaki the pooled score held 503, while the 0.2 mW condition alone held
   172, below it.

## The files

In aarushi-sharma22/intention-dynamics on main, after the scoring:

- `prereg/bio_phase1.md`, the preregistration as Amendments 1 and 2 amend it, frozen at the
  tag prereg-bio1-v1.
- `reports/bio/inagaki_fit/results_note.md`, the held-out result, scored at the tag
  bio1-inagaki-scored.
- `reports/bio/inagaki_fit/fit_note.md`, the fit before scoring, and
  `reports/bio/inagaki_fit/blur_check.md`, Amendment 2's check.
- `reports/toy/toy_mouse_report.md`, the toy report.
- `reports/toy/figures/error_budget_small.png`, the error budget of the switching prediction.
- `reports/toy/figures/noise_lags_small.png`, the lag-variance curves of the noise estimate.
- `reports/toy/figures/calibration_matched_small.png`, the calibration of the switching
  prediction.
- `reports/toy/figures/drift_held_out_small.png`, the fitted drift against the true drift.
