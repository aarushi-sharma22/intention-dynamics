# The dark holding prediction on Kim 2017's 11 unseen flies: not testable by this design

Written 11 December 2026 for Aarushi, under D-371 to D-373. Everything here was run and measured
today on flies already read and on twins. None of the 11 unseen flies was opened. The protocol is
`prereg/bio_fly_dark_holding.md` on the branch `feat/bio-fly-dark-holding`, the records are in
`reports/bio/fly_dark_holding/` (phase 3) and `reports/bio/fly_dark_holding/phase2/` (phase 2).

## The verdict in one paragraph

The design was audited by three fresh reviewers (36 threats), run against every planted threat
at 1,000 datasets an arm, fixed once, and rerun. After the one round the mechanism nulls all pass
and power at k 0.229 is 98%, but the positive control does not hit, the shuffled positive-control
flies hit in a quarter of shuffles, and the k tested cannot be told from a colour artefact. Under
D-372 that is a fail: the prediction is reported as not testable on these flies by this design,
the threat table is the finding, and the work stops. The 11 flies and their lit trials stay
unopened.

## What was found

1. The draft's test could not run on flies like the 11. At the read power flies' instrument
   (unreadable share 0.70, read error about 100 square degrees) the draft's non-overlapping blocks
   left a median of 3 flies scored and the test ran in 8% of datasets. Power at k 0.229 was 2.3%.
2. The draft's fit booked the read error's colour as drift. A read error correlated below a second
   raised the short-lag slope, so free drift over-predicted the long lags and the engine won
   falsely: 28.7% false hits from colour at the visual-environment instrument, 19.5% from the
   8-volume block shuffle, and when the test ran, 89% from brief excursions and 67% from a
   two-timescale drift.
3. A static pattern across the wedges pinned the read when the bump was dim: 14.6% and 54.6%
   false hits at the two instruments.
4. The one round fixed these on twins: every pair at lags 10, 20 and 30 s, the flight rule, the
   fit on lags 1 to 3 s with each model fitting its own sigma and R under its own form, a second
   floor on the raw vector length. After it, 36 of 40 null arms are conservative and the rest pass,
   power at k 0.229 is 98.3% at the power instrument and 99.9% at the visual-environment one, 98.0%
   with a coloured read error, 75.2% under the harshest wedge read.
5. The positive control, Kim 2017's 10 visual-environment flies whose median k gave the 0.229,
   does not hit under the fixed design: 10 of 10 scored at the 10 s lag, mean D -0.068, p 0.88.
   Twins at exactly their shape, with their own sigma, read error and unreadable share, hit in 95%.
   Their lag curve shows why: the mean square change rises to 1 s, flattens over 1 to 3 s, and
   grows again by 10 s. The plateau is what D-365's fit read as holding at k 0.229. With that
   plateau booked as read error, the spread at 10 s is not predicted better by holding than by
   free drift.
6. The same flies with their changes shuffled in time hit in 24.5% of 200 shuffles (12.5% in runs
   of 8 volumes), where twins at their shape with no holding hit in 0.0%. The null is not
   calibrated on these flies' own step distribution.
7. D-365's k rule reads a k of 0.11 (0.00 to 0.36) from twin flies with no holding and a coloured
   read error, and 0.17 (0.06 to 0.33) from flies holding at 0.229 with a white one. The k tested
   is of the order a colour artefact alone produces.

## What this means for the engine's dark holding row

The engine's claim that the bump is held in the dark at the basin's rate rests, for Kim 2017's
flies, on D-365's reading of 10 visual-environment flies. That reading does not survive a design
that separates sub-second read colour from drift. The prediction on the 11 unseen flies is not
run, so nothing is scored, and the 11 flies remain a clean hold-out for a design that passes its
controls. Two readings are open for her: whether the bump's bounded 1 to 3 s spread with renewed
growth by 10 s is itself an engine prediction worth registering, and whether D-365's k row should
be reworded as a short-lag plateau rather than a holding rate.

## Tables

The threat table with every result and status is in the protocol. The arms and controls tables
derived from the records are in `reports/bio/fly_dark_holding/tables.md` (phase 3) and
`reports/bio/fly_dark_holding/phase2/tables.md` (phase 2).

## Open items that need her word

- T1 and T22: whether the 90 s dark trial shows a bar. The check reads `result.Pats` and `Ypos`
  of one zip-12 behaviour session, which the session's tooling refused to open without her word.
- T10: the centre-walk twins were read as a claim row, not as false-hit nulls, because a bump held
  at the engine's rate to a wandering centre satisfies D-371's claim as worded. Her call.
- T25: the fallback for a trial whose odd and even line flags agree is not written.
- The PR carries the branch for her reading. No merge, no tag, no "score".
