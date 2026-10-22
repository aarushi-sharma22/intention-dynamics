# For Charlie: the Phase 1 preregistration and the toy behind it

Prepared on 22 October 2026 and not yet sent. Aarushi decides when it goes (D-127).

## The message

Dear Charlie,

I have frozen the preregistration for the mouse half of the project at the tag
prereg-bio1-v1. Before we fit any real data that counts, I would value your eye on three
statistical choices. Each was settled on a simulated mouse whose answer we know, and the
tables it rests on are in the toy report. If you would change any of them, I will amend
the preregistration in a dated section at its end, before the held-out trials are scored.
Nothing has been scored yet.

The primary test is a held-out path log-likelihood. For each held-out silenced trial, it
scores how well each model predicts the next decoded position from the current one, pooled
over sessions. The store, a fitted landscape, is compared with two rivals: a single well,
and a well whose centre the cue sets.

Aarushi

## The three questions

1. The rule for passing. The store passes when its pooled margin over the best rival has a
   95% percentile interval, from 1,000 bootstrap resamples of sessions, that excludes zero,
   with no further threshold (D-113, D-117). Is resampling whole sessions, with no
   threshold beyond the interval, the right rule for a margin summed over sessions of
   unequal size? The toy evidence is the report's table of the primary test, T-T14, at the
   top of the report. On the toy's two_wells landscape the store's margin was 15.7, 0.8 to
   34.7, over 4 sessions at 40 cells, and 46.4, 29.1 to 67.6, over 5 sessions at 100 cells.

2. The minimum pooled count. The test runs only when at least 250 scored silenced trials
   are pooled (D-118), the smallest set at which the fitted store cleared zero at 100 cells
   on the toy. Is a minimum taken from the toy defensible, and is 250 enough? The evidence
   is the same table, whose Sessions and Transitions columns give the sizes, and the
   report's ceiling by trials per session, which shows that per-session switching cannot
   separate the models at the real sessions' sizes.

3. The nested penalty. The store's spline contains the single well's linear drift, so on
   single-well data the two coincide. We score that comparison as a likelihood ratio and
   count the store as not beating the single well while the ratio stays within the spline's
   effective degrees of freedom summed over sessions (D-116). Is that penalty right for a
   held-out likelihood, or would you use another? The evidence is the last column of the
   same table: the store's ratio over the single well was -0.5, -4.3 and 10.3 at 20, 40 and
   100 cells against penalties of 19.9, 25.1 and 27.0. With true positions it was -2.2,
   -2.4 and -2.0, which we record as the expected nested result.

## The files

All at the tag prereg-bio1-v1 in aarushi-sharma22/intention-dynamics:

- `prereg/bio_phase1.md`, the preregistration.
- `reports/toy/toy_mouse_report.md`, the toy report.
- `reports/toy/figures/error_budget_small.png`, the error budget of the switching prediction.
- `reports/toy/figures/noise_lags_small.png`, the lag-variance curves of the noise estimate.
- `reports/toy/figures/calibration_matched_small.png`, the calibration of the switching
  prediction.
- `reports/toy/figures/drift_held_out_small.png`, the fitted drift against the true drift.
