# The dark holding prediction on Kim 2017's 11 unseen flies

## Status

Draft for the threat audit (D-372, phase 1), written 11 December 2026 under D-371 with the 11
flies unopened. The test's code is not yet written. The reader code it will use is the fly
prediction protocol's (`scripts/bio/fly_prediction.py`), which read the 21 power flies and the 10
visual-environment flies and has not touched the 11. Where this draft fixes a number, the number
is named and the reason given. Where the threat audit or the batch changes the design, the change
is written beside the threat it answers, in one round (D-372, phase 3).

## The claim (D-371)

On the dark trials of the 11 unseen Kim 2017 flies, the engine holding the bump at the k read on
Kim 2017's 10 visual-environment flies (D-365), with each fly's own read noise and drift noise
from its short lags, predicts the bump's changes over 2 to 10 s better than free drift with the
same noise and no holding. Free drift is the engine with k of 0. The lit trials are not read and
stay unopened as a reserve. One prediction, one test, hit or miss.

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

Each dark trial is read as the fly prediction protocol reads it. The 16 ROIs' even-line or odd-line
series, whichever the light does not use, averaged over the frames of each volume
(`fly_prediction.volumes_of`). The phase is the authors' population vector over the 16 wedges at
the code's angles, each volume less its minimum over the wedges and over its sum
(`scout_kim2017_step4.pva`), on the per-trial dF over F. A volume whose vector length is under the
amplitude floor is unreadable, the floor set per session by D-273's rule on the dark trial's own
amplitudes (`fly_prediction.dark_floor`). The heading is the panel's x position, unwrapped, and the
closed loop is checked on each dark trial by the correlation of the heading's change with L_R at
0.5 or more in size. A dark trial that shows the bar is left out and counted.

The fly's turning is taken out as the fly prediction protocol takes it out (D-342, D-347): g, the
slope of the bump's change on the lagged heading's change over 4-volume steps, fitted per fly on
its dark trials, and the corrected read is the phase less g times the lagged heading's change since
the trial's start. On the 10 visual-environment flies g was within 0.03 of 0 in every fly.

## The fit on short lags, frozen

Per fly, pooled over its dark trials, on the corrected read: the mean square wrapped change at lags
1 to 8 volumes, 0.126 to 1.0 s, over every pair of readable volumes, fitted by a line in the lag.
sigma, the drift noise in degrees a root second, is the root of the slope over the volume's
duration. R, the read error in square degrees, is the intercept over 2, floored at 0
(`fly_prediction.line_fit`). These are the engine's sigma and R rows' rule. Every fitted number, g,
sigma, R, the unreadable share and the volume count, is written to
`reports/bio/fly_dark_holding/fit.json.gz` with the commit, and the file's SHA-256 is logged in a
D-row before the test is run. The test reads the frozen file and nothing else from the fit.

## The test

For each fly, each dark trial, and each test lag L of 16, 40 and 79 volumes (2.0, 5.0 and 10.0 s),
the trial is cut into blocks of L volumes from its first volume. A block gives one change, the
wrapped difference of the corrected read at the block's end and its start, when both are readable.
Blocks do not overlap within a lag. A change at one lag shares its stretch with changes at the other
lags, which is stated and does not enter the test, since the test uses one number a fly.

Each model gives a change its wrapped normal density with mean 0 and its variance. For a block
starting t0 s after the trial's start and lasting tau s, the engine's variance is

    (1 - exp(-k tau))^2 sigma^2 (1 - exp(-2k t0)) / (2k) + sigma^2 (1 - exp(-2k tau)) / (2k) + 2R

the fly prediction protocol's form for a bump that started at its place at the trial's start
(`fly_prediction.engine_var`, here per block and not averaged). Free drift's variance is sigma^2 tau
plus 2R, the same form at k of 0. The wrapped normal sums the normal density over the change plus
360 m degrees for m from -5 to 5. A fly's score under a model is the mean log density over its
blocks at the three lags. D is the engine's score less free drift's.

A fly is scored when its sigma is finite and above 0 and it has 20 or more blocks. The test is the
exact sign-flip test on the mean of D over the scored flies, one-sided for a positive mean: p is the
share of the 2^n sign patterns whose mean is at least the observed. The prediction hits when p is
0.05 or less. With fewer than 6 scored flies the test is not run and the result says so. That is
the one test. Each fly's D, score, blocks and fitted numbers are in the per-fly table.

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

## The threat table

Filled by the threat audit (D-372, phase 1) from three reviewers' lists and the seed list. Each
row: the threat, its kind (false hit, false miss, claim and exposure), the check (a planted twin, a
control on flies already read, or an argument from documents with the source named), the result
with its interval, and the status. No seed threat is dropped without the reason it cannot apply.

Seed threats, false hits:

- The ring is a circle, so wrapped changes have bounded variance at long lags.
- The read error is not white. The indicator smooths the signal in time, so the short-lag line
  can misread sigma and R.
- A static uneven baseline across the 16 wedges pulls the read phase toward a fixed angle, which
  looks like an anchor, most when the bump is dim.
- Unequal wedge gains or the 16 discrete wedges make the read phase stick at wedge centres.
- Volumes below the amplitude floor are dropped, and the dropping depends on the state.
- Bleaching or slow motion of the imaging plane over the 90 s.
- The fly's turning in darkness reaches the bump, and the fly's own heading is itself confined.
- The fly is not flying for part of the trial, and a resting fly's bump sits still for a different
  reason.
- The bump fades and re-forms.
- Increments at overlapping lags are counted as independent.
- The sign-flip test's null is not symmetric when the changes have heavy tails or a steady drift.
- Free drift is a weak rival. The engine may beat it while a plain alternative, such as free drift
  seen through a smoothing indicator, explains the data as well.

Seed threats, false misses:

- k differs widely between flies.
- A fly drifts steadily in one direction, as many Kim 2019 flies did.
- 90 s is too short for a k this small in a fly with large read error.

Seed threats, claim and exposure:

- What fixes the anchor in the engine during a dark trial, and whether the test reads that or
  something else.
- Whether Kim 2017 already reports dark holding in a form that gives the answer away.
- Whether the k from D-365, read exploratorily, was tuned in any way on the reader this test uses.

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

## The verdict rule (D-372, phase 3)

One round of fixes on twins and read flies only, each written beside the threat it answers, then
the whole batch rerun once. The design is final only when every false-hit null passes, power at
the D-365 k reaches 80%, the positive control hits, and both negative controls stay quiet. A
threat that can be neither planted nor excluded counts as a fail. A fail after the one round stops
the work, and the prediction is reported as not testable on these flies with the threat table as
the finding.

## Report templates, written before scoring

A hit. On the dark trials of the 11 unseen flies, the engine holding the bump at k 0.229 per s
with each fly's own sigma and R beat free drift, mean D X, p Y, N of 11 flies scored. The per-fly
table gives each fly's D. The twins under this design hit at the planted k 0.229 in X% of datasets
and at half of it in Y%, and every planted false hit stayed under its bar, so a hit is read as
holding of at least about the size the twins find. The flies' own k, exploratory, has median X.

A miss. On the dark trials of the 11 unseen flies, the engine holding the bump at k 0.229 per s
did not beat free drift, mean D X, p Y, N of 11 flies scored. The twins under this design found
the planted k 0.229 in X% of datasets and half of it in Y%, so a holding below about Z per s would
have been missed more often than found. The flies' own k, exploratory, has median X, and the root
mean square change at 10 s was X degrees against the engine's Y and free drift's Z. The miss is
reported as a miss and is not reworked.

## Where this departs from the #249 draft

To be filled in phase 4: each departure with its reason. The first is the claim itself, the
push-return test withdrawn as a test and kept as a record with the finding from the 21 read flies
(D-371), because the return measured on the read flies at the chosen wait was about a third of the
landscape row's and the row's k was fitted on a stretch carrying the light's own fluorescence.

## Order from here

1. Phase 1, the threat audit, then the threat table here.
2. Phase 2, the batch, one time estimate first.
3. Phase 3, one round of fixes, the rerun, the verdict.
4. Phase 4, the final text and one report, then stop.
5. Her "Approved, #N", the merge and the tag. Her "score": the fit, frozen and hashed, the test,
   the result as a hit or a miss with the per-fly table. Her "figures seen".
