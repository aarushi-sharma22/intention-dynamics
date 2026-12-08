# M5, the excess-variability ratio, the shared protocol

Aarushi's fourth reading, 2 December 2026, her rulings at all four readings written in, with the
full twins. Not yet tagged: the tag goes on the commit that merges it, and D-293 records it. No file named here has been read for it, beyond M3's trial counts and
lengths under the instrument check she allowed. It is fixed before M1 or M3 is read, and each of
them computes M5 on its own files when it is scored, through its own lock's path, on her "score"
for it.

## The two quantities

For a held state x read at times t, and a lag τ, the ratio is

    E = V(τ) / (2R + σ²τ)

V(τ) is the variance of x(t + τ) less x(t) over pairs of reads inside held stretches. R and σ come
from one rule for every dataset: the multi-lag line, V(kΔ) = 2R + σ²kΔ fitted by least squares over
the short lags k of 1 to 4 frames or bins, on the same stretches the ratio is read on. No behavioural
σ, no row from another dataset and no stand-in from another system enters.

E is read as departure from linear growth of variance. Below 1 is confinement, as a valley gives.
Above 1 is persistent drift, variance growing faster than the lag. E cannot see changes made of
sudden jumps at random times, since they grow variance linearly and the short-lag line absorbs them.
The paper compares species by the shape of E against the lag, not by its value at one lag.

The second registered quantity is the kurtosis of the change at the primary lag, per animal, with
its interval over resampled animals. Gaussian diffusion and Gaussian read noise give 3, and jumps
give more.

Together the two quantities test whether the compass's offset to the scene changes by slow drifts
or by jumps. Jumps leave E near 1 and lift the kurtosis. A persistent drift lifts E above 1
and lifts the kurtosis as well, to 5.6 in M1's twins and 8.4 in M3's against the jumps' 10.8
and 11.1, so the kurtosis tells changes from none and E tells drift from jumps. It does not test D-283's
proposal that the FC2 goal's changes are slow drifts, since no unread FC2 data exist, and a result
on the compass is reported as a result about the compass map.

The fly's held state is the compass's offset to the scene, not its phase, since in closed loop the
phase follows the fly's turning and the offset is the held map. M3's draft read the offset already,
which the second reading confirmed. M1's draft read the phase in darkness, and now reads the offset
in the 5 s of closed loop before each jump.

The mouse's held state is the trial's binned rates projected onto the late-delay coding direction,
with no per-trial decode, as in the post-go reading. The decoded path is reported beside it,
labelled as carrying the decoder's own confinement, 6.69 of D-205's fitted 6.85 per s.

## The estimator

- Pairs of reads, both inside one held stretch, none spanning a light, a jump, a scene change or a
  stretch's end. Ring states change on the circle, wrapped to ±180°.
- Per animal: V at every lag from its pairs, R and σ from its own multi-lag line, then E, and the
  kurtosis of the change from the same pairs.
- The dataset's value at each lag is the median over animals. E's 95% interval is the 2.5th and
  97.5th percentiles over 1,000 resamples of animals, stretches resampled within each by Poisson
  weights, the line refitted in every resample. The kurtosis's interval resamples animals.
- The primary lag is set by the twins before any data are read: the shortest lag of 5 frames or
  more at which the valley twin's E is at most 0.8 and the precision target is met, with at least
  50 pairs in every animal. Beside it, the E curve runs from 5 frames to the longest lag with at
  least 50 pairs in every animal, or to the twins' longest lag where that is shorter. The first
  reading's 1 s and 0.3 s were replaced at design stage, the twins being the reason, and the second
  reading's 5 s for M1 was wrong for this subset, whose pull is the scene's 0.935 per s.
- The code, `scripts/bio/measure_m5.py`, is committed before the tag, with its unit test on
  simulated states of known E and kurtosis, `tests/bio/test_measure_m5.py`.

## The datasets

| dataset, protocol | animals | held stretches | primary lag | E curve |
|---|---|---|---|---|
| Kim 2017 visual shifting, M1 | 10 flies | the 5 s of closed loop before each of 64 jumps | 1.26 s, 10 volumes | 0.63 to 4.28 s |
| Kim 2019 OFFSET10 Janelia natural scenes, M3's primary | 10 flies | the eight showings of a scene, from each one's 2nd s | 1.84 s, 18 volumes | 0.51 to 8.16 s |
| Kim 2019 OFFSET10 scenes that are not reliable, M3's second | 10 flies | the same | 1.84 s, 18 volumes | 0.51 to 8.16 s |
| 000363 score half, M6 | 28 mice, 173 sessions | the delay of the 38,035 undisturbed trials, outcomes not read | none, reported descriptively | 0.25 to 1.15 s |

M3's showings come from the instrument check: each of its 20 files has 18 trials, a dark of 3.1 s,
then nine showings of 120 s with a dark of 5 s between, eight of the condition's scenes and a last
one of a single bar, the lengths identical across files. The single bar's showing is out. M3's
curve ends at 8.16 s, 80 volumes, the twins' longest lag, though every fly keeps 50 pairs far
beyond it. OFFSET08v3 is left out, its offset being M4's quantity. The K-locked behaviour subset is
out of the registered set (D-291).

## Precision targets

E: a 95% interval no wider than 0.4 at the primary lag, met in at least 80% of the free and valley
twins at the subset's size. On the drift twins the share in which E's interval excludes 1 is
reported as the detection rate for persistent drift at this size, 80.7% for M1 and 100% for M3 in
both conditions, and it is not a pass condition.

Kurtosis: an interval that excludes 3 in at least 80% of the jump twins, met in every jump twin of
all three subsets. Its reading is calibrated on the twins: a result is read as jump-like only when
the observed kurtosis exceeds the 95th percentile of the free twins at the subset's size, 3.11 for
M1, 3.05 for M3's Janelia scenes and 3.06 for its scenes that are not reliable. The raw interval
excludes 3 in 7 to 12% of the free twins, 11.7% for M1 and 8.8% and 7.1% for M3, against 5% for a
true 95% interval, and that false-alarm rate is stated beside each result. Jump and drift twins
both exceed the threshold in more than 95% of twins, so a kurtosis above it is read with E, which
tells the two apart.

A subset that misses either target is reported as not measurable at this size for that quantity,
with the size that would meet it, and no target is loosened.

## Twins, before registration

At each subset's size, its animals, stretches and reads a stretch, with R and σ at the values
recorded on the read datasets: 1,000 simulated datasets a regime for the fly
(`scripts/bio/m5_twins.py`) and 30 a condition for the mouse (`scripts/bio/m5_mouse_twins.py`).

- Free diffusion, where E must be near 1 and the kurtosis near 3.
- A valley at the measured restoring rate, where E must fall below 1. For the fly's offset in closed
  loop that rate is the scene's pull, 0.935 per s (`fly.compass.scene`, grade B), not the darkness
  basin's 0.156. For the mouse it is the net 0.28 per s left when the decoder's blur is taken from
  D-205's fitted stiffness.
- Persistent drift, where E must rise above 1: changes drawn from D-282's sizes at the goal's 4.39 a
  minute, borrowed and labelled so, each completed over a ramp of 1 to 3 s.
- Jumps, where the kurtosis must exceed 3: the same changes made at once.

The twins check only that the estimator sees each form when it is there, and the estimator borrows
nothing. The fly's twins at the primary lag, medians with the twins' 5th to 95th percentiles:

| at the primary lag | M1, 1.26 s | M3 Janelia, 1.84 s | M3 not reliable, 1.84 s |
|---|---|---|---|
| free, E | 1.00 (0.93 to 1.06), interval excludes 1 in 0.1% | 1.00 (0.95 to 1.06), interval excludes 1 in 0% | 1.00 (0.95 to 1.05), interval excludes 1 in 0% |
| valley, E | 0.77 (0.72 to 0.82), below 1 in 99.7%, width met in 100% | 0.79 (0.74 to 0.84), below 1 in 99.7%, width met in 100% | 0.79 (0.75 to 0.84), below 1 in 99.6%, width met in 100% |
| drift, E | 1.26 (1.14 to 1.39), above 1 in 80.7%, width met in 19.6% | 1.58 (1.50 to 1.66), above 1 in 100%, width met in 79.5% | 1.58 (1.50 to 1.67), above 1 in 100%, width met in 77.9% |
| jumps, E | 1.00 (0.85 to 1.20), excludes 1 in 0% | 0.99 (0.91 to 1.07), excludes 1 in 0% | 0.99 (0.92 to 1.08), excludes 1 in 0% |
| free, kurtosis | 2.92 (2.77 to 3.11), excludes 3 in 11.7% | 2.99 (2.93 to 3.05), excludes 3 in 8.8% | 2.99 (2.94 to 3.06), excludes 3 in 7.1% |
| jumps, kurtosis | 10.82 (7.32 to 14.34), excludes 3 in 100% | 11.09 (9.83 to 12.25), excludes 3 in 100% | 11.03 (9.86 to 12.15), excludes 3 in 100% |
| drift, kurtosis | 5.62 (4.32 to 7.65), excludes 3 in 100% | 8.37 (7.16 to 9.65), excludes 3 in 100% | 8.35 (7.14 to 9.59), excludes 3 in 100% |

The mouse is reported descriptively, for E and for the kurtosis. Its free twin's E falls to 0.86 at
1.15 s and its valley twin's to 0.82, so no lag within the 1.2 s delay meets the rule, and the
mouse cannot show confinement at this delay length. Switches made at once lower its E, to 0.67 at 2
per s, as two ends confine the plan, and drift leaves E where free diffusion has it at every rate
tried, so persistent drift through E is not detectable up to 2 per s. The projection's kurtosis is
4.4 to 5.0 under free diffusion and excludes 3 in every twin, from the Poisson counts and the cells'
tuning, and switches lower it, so jumps through the kurtosis are not detectable at any rate tried.
The twins' cells are the toy's, labelled so: Inagaki's card's rates (grade B) and the configured
tuning shapes (grade D, D-84), at each session's unit count. No session's own tuning is recorded,
and deriving it would read the fit half again. The 31 of the 173 sessions with no recorded unit
count are left out of the twins and counted here, leaving 142.

## Instrument checks, before the quantity is read

- Kim 2017: in lit stretches the bump follows the bar at the session's own offset, as the authors
  show. Kim 2019: the authors' deposited per-trial offsets are reproduced.
- Kim 2019's trial structure, read under the check Aarushi allowed before the twins were set:
  trial counts and lengths and the trials' descriptions only, as recorded above.
- 000363, for the decoded path beside the projection: the decoder reproduces D-205's read sigma of
  1.29 on the fit half, which was read.

A failed check stops M5 on that dataset.

## References, labelled as references

- Fly, the FC2 goal: the change's variance 123 deg² at one frame, about 550 by 7 to 9 s and flat to
  39 s (D-266, grade B), a curve that flattens as confinement does.
- Mouse: the behavioural σ, each session's read σ times 0.453 (D-247, D-253, grade C), a reference
  only and not an input.

Agreement with a reference is reported as replication across datasets, with no hit or miss.

## Scoring and the row

Each fly dataset's E at the primary lag with its curve, its drift detection rate, and its kurtosis
at the primary lag read against the calibrated threshold with the raw interval's false-alarm rate
beside it, is written as a grade A row by the rows script when its protocol is scored. The mouse's
E curve and kurtosis are written as descriptive, side by side, and carry no grade A row. The tag
`prereg-bio-measure-m5-v1` goes on the commit that merges this protocol, and D-293 records it.

## Disclosure, 8 December 2026 (D-326)

Added after the tag and before any scoring. D-264's scoring path decoded in memory the outcomes of
10,235 trials of M5's 000363 subset, the score half's undisturbed trials of the 46 sessions D-264
scored, out of the subset's 38,035. None was tallied or written, and no record holds them. M5's
declared subset stands (D-326). M5 itself reads no outcome of the subset, as its datasets table
states.

How this was established, with no data file opened. The code D-264 ran, at commit
e42b10747041ec3866e9f47d5b4d49f00772b18f, was read. `scripts/bio/d259_score.py` called
`heldout.score_held_out`, which called `lock.listed_outcomes`, which passed every score-half trial
id of a session to `map2024.unblinded_outcomes`, which decoded the instructed side, outcome and
early lick at those rows. The count then tallied only the prediction's own trials, 2,707. The rows
were then counted from committed records: the 46 sessions named in
`reports/bio/d259/runs/score.json.gz`, each one's score half in
`prereg/bio_phase1_v3_map_heldout.tsv`, and each trial's light site in
`reports/bio/map2024/lock_build.json.gz`. Those sessions hold 12,943 score-half rows, 10,235
undisturbed and 2,708 silenced, and all 46 are among M5's 173.

From D-326 on, scoring code selects rows by its declared list before it decodes any outcome field.
`lock.listed_outcomes` and `heldout.score_held_out` take the declared list, refuse a trial outside
the score half, and decode those rows alone. `tests/bio/test_heldout_lock.py` fails when a decoder
is asked for a row outside the declared list or a call passes no list.
