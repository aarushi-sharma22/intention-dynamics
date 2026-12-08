# M5 v2, an addendum to M5's record: the readers, their checks and the scope

Written on 8 December 2026 under D-338, after v1's tag `prereg-bio-measure-m5-v1` and before any
file on M5's declared list was opened. No declared file has been opened for it, and the readers
were checked only on twins and on flies already read. The v1 record, `prereg/bio_measure_m5.md`,
and its tag stay as they are. Where this addendum and v1 differ, the addendum governs, and the rest
of v1 stands. It goes for two readings and is tagged `prereg-bio-measure-m5-v2` only on Aarushi's
approval.

## Scope (D-339)

M5 decides only the compass map's part, the fly's offset to the scene, as v1 states. D-332 and D-337
do not apply to the FC2 goal. No unread data can decide the goal's resting place, so the next engine
carries neither drift nor jumps for the goal (D-334). D-283 stays a proposal, and the goal miss
stays a miss. D-337's rule applies to the compass offset.

## A deviation from v1: the mouse part is removed (D-340)

v1's 000363 row, its descriptive mouse reading, its mouse twins as an input to any reading and its
decoder check are removed. The reason: M5's own twins show that nothing can be detected within the
1.2 s delay, confinement, drift or jumps, and opening 173 sessions for a reading that can show none
of them would spend unread data. Under D-337 the mouse carries neither part, confirmed. The 173
sessions of 000363's score half stay unopened and outside the split, and their use waits for
Aarushi's ruling in D-313's step 5. M5's datasets are now M1 and M3's two conditions.

## The readers

`scripts/bio/m5_readers.py`, committed at 5157281, is built from the scouts' own functions and from
v1's text. Each reader returns a fly's stretches, the offset once a volume with unreadable volumes
kept in place as missing, and the volume's length. Each stops before it computes anything when a
field it names is missing or a count differs from the authors' code and v1, and a stop is reported
for Aarushi's ruling with no change to the reader.

M1, Kim 2017 visual shifting. Each session's `_compact.mat`, as the authors'
`da_BUMP05_preprocess_20160522.m` writes it: the 16 ROIs' raw F, the session's frames per volume, and
80 shift and jump trials, 64 of them jumps, each with its behaviour samples, the bar's position and
its imaging frames and their times.

- Volumes, phase, amplitude and the floor are D-273's, as the scout read the visual-environment
  sessions of the same deposit: one frame a volume, the frame that closes it, D-266's normalised
  vector on raw F, and the floor at the 95th percentile of the vector's length with each volume's
  ROIs shuffled, over the session's volumes. A volume below the floor is unreadable.
- The bar is the authors' `Bar_pos_estimate`, wrapped to 44 positions either side, at the code's 88
  positions to 360 degrees, its circular mean over the behaviour samples that the volume's frames
  span. The pattern's 88 lit columns span 330 degrees of the arena, and the code maps them to 360,
  so the bar's angle is in the code's units. The bump's gain on the bar below is read in the same
  units.
- The offset is the bump's angle less the bar's, the bump's angle being the vector's angle with its
  sign flipped, as Kim 2019's authors flip theirs. The sign is read from the read flies below.
- A stretch is the volumes lying wholly inside a jump trial that end before the jump's first frame,
  the frame the authors' code takes as the jump, and start no more than 5 s before it. That gives 38
  or 39 whole volumes of 0.126 s, where v1's twins took 40 frames. The primary lag of 10 volumes and
  the E curve to 34 volumes lie inside it. v1's twins at 38 and 39 volumes are below (D-344).

M3, Kim 2019 OFFSET10, both conditions. Each session's `_for_R.mat`, read by the scout's `load` and
`volumes` with no change: six planes a volume, the floor and the offset as the scout reads them, the
phase in the authors' sign less the scene's angle. A session has 18 trials, and the reader keeps the
eight whose description is neither dark nor the single bar. It stops unless there are 18 trials,
eight showings and one single bar. A stretch is one showing's volumes whose six frames all lie
between its 2nd s and its end. The twin below showed that a volume whose mean time falls inside a
showing can hold frames of the dark after it, so a volume is kept only when all its frames are
inside.

## The readers on twins

`tests/bio/test_m5_readers.py`, six tests, all passing at 5157281. Each builds a session laid out as
the authors' files are, with a bump on the 16 ROIs at a planted offset plus the scene's angle, and
the bar or scene moving.

- Kim 2017: the reader gives back the planted offset at every volume it keeps, to within 1 degree,
  in each of the 64 stretches, with the stretch's volumes those an independent count of the 5 s
  before each jump gives. The planted offset steps by 100 degrees at every jump, so a volume read
  after a jump would show.
- Kim 2017, the read flies' layout: the same on the last 5 s of each trial of a visual-environment
  session, the bar taken from its x position alone.
- Kim 2019: the reader gives back the planted offset within 2 degrees in each of the eight showings,
  with no volume of a dark or of the single bar, where the planted offset is moved by 120 degrees.
- Each reader stops on a missing field, a jump trial with no jump frame, 79 trials, seven showings or
  17 trials.
- The held offset and Rayleigh's test, which the rule first proposed for Kim 2017 used (D-345), on
  planted stretches held at one offset and on stretches each at a random one.

## The readers on read flies

`scripts/bio/m5_reader_checks.py`, run at ad9cfee on a clean tree in 15 s, its record
`reports/bio/m5_v2/reader_checks.json.gz`. It opens Kim 2017's ten visual-environment flies, read in
D-273 step 4, and Kim 2019's OFFSET12 and OFFSET04 flies, ten each, read in D-274.

- Kim 2017: through the readers' volumes, each fly's read noise in the dark trials, the variance of
  the phase's change at lags 1 to 8, equals the scout's recorded values with a largest difference of
  0.0, and the floor and the volume counts are equal, in all ten flies.
- Kim 2019: D-274's 1 degree check on the deposit the authors saved as `OFFSET10_data.mat`. Their
  script saves each of its four groups under that one name, so the file holds the last group,
  OFFSET12's flies, and OFFSET10's own flies have no deposited offsets. By the scout's code, 255
  per-trial offsets were compared, none was more than 1 degree from its deposited value, and the
  largest difference was 2.0e-10 degrees.
- The sign: in the bar trials of the Kim 2017 flies, the change of the bump's angle, sign flipped,
  over 16 volumes against the change of the bar's angle, the bar averaged over 0.5 s and taken 0.5 s
  before, on pairs where the bar moved 15 to 150 degrees. The orthogonal fit's slope is positive in 9
  of 10 flies, -0.12 in 20160802c.

## The instrument checks and their pass rules

Kim 2017, v1's check that "in lit stretches the bump follows the bar at the session's own offset",
had no pass rule. The rule first proposed here, on the resultant of the stretches' mean offsets, was
not accepted (D-345). That resultant depends on how far the offset shifts across the jumps, which is
M1's quantity, and its threshold passed the basis with no margin. Proposed in its place, a rule that
reads following inside the stretches only, `scripts/bio/m5_follow_rule.py`, run at a6ab184 on a
clean tree in 55 s, its record `reports/bio/m5_v2/follow_rule.json.gz`.

- The statistic. In each stretch the bump's angle, the reader's phase with its sign flipped, and the
  bar averaged over 0.5 s and taken 0.5 s before, as the gain check takes it, are each differenced at
  M1's primary lag, 10 volumes. A fly's pairs are pooled over its stretches, a pair dropped when a
  volume is unreadable or the bar moved 150 degrees or more, and the fly's statistic is the
  correlation of the two changes. The dataset's statistic is the median over its flies.
- The threshold, 0.051, is the 95th percentile of the dataset's statistic under a twin whose bump
  does not follow, over 1,000 datasets at the subset's counts: 10 flies, 64 stretches of 38 or 39
  volumes, 0.60 of volumes unreadable, the bump v1's free held path with its read error, and the
  bar's paths those of the read flies. The check passes when the dataset's statistic exceeds it.
- On 1,000 fresh datasets of the same twin the check passes in 3.3% (2.4 to 4.6), conservative under
  D-298. On twins whose bump follows at each read fly's gain it passes in 100% (99.6 to 100) at the
  orthogonal gains, the statistic's median 0.73 and 5th percentile 0.69, and in 100% (99.6 to 100) at
  the least-squares gains, median 0.58 and 5th percentile 0.53.
- The basis, the read flies' bar trials, the last 5 s of each, 10 stretches a fly. The median is
  0.50, where the same twin at the basis's counts sets the threshold at 0.099, and none of its 1,000
  datasets reached 0.50. Per fly, 20160731d to 20160802e in date order, 0.85, 0.64, 0.84, 0.10,
  0.82, 0.36, -0.42, -0.19, -0.41 on 28 pairs, and 0.82. A single fly's value spreads widely at 10 short
  stretches, and the median over flies carries the reading.

What the rule reveals. Of M5's quantities: the offset's change at the primary lag is the bump's
change less the scene's, so its variance, E's numerator at that lag, is the bump's variance plus the
scene's less twice their covariance. The rule's correlation is close to that covariance scaled by
the two spreads, taken against the scene 0.5 s before rather than the volume's own, at one lag. It
gives neither the numerator's size, which needs both variances, nor the line over lags 1 to 4 that E
is divided by, nor any fourth moment, so it gives neither E nor the kurtosis. It does tell how much
of the scene's motion the bump takes up, which is the size of D-342's leak on these flies. Of M1's
quantity: no pair crosses a jump and no stretch's level is set beside another's, so the shift across
the jumps does not enter it. A fly that follows closely may also shift differently at its jumps, and
the rule cannot exclude that link through the fly.

The rule is accepted for the record (D-352). M5 is not scored (D-348), and whether the rule serves
as M1's instrument check is decided in M1's protocol.

Kim 2019, v1's check that the authors' deposited per-trial offsets are reproduced, keeps the scout's
rule of 1 degree. It runs on the deposits that exist, `OFFSET04_data.mat` and `OFFSET07_data.mat`
(D-274) and `OFFSET10_data.mat`, OFFSET12's flies, above. All three passed, and the check is run
again when M5 is scored. This reproduction check does not cover the OFFSET10 files themselves,
which have no deposited offsets, and only the reader's stops check them (D-346). v1's check of Kim
2019's trial structure stands as the reader's stop.

000363's check went with the mouse part, so Kim 2017's was the only check that needed a rule.

A failed check stops M5 on that dataset, as in v1.

## Two findings from the checks, and her rulings at the first reading

The first is about what the offset carries. In the read flies, the bump follows the scene's moves
with a gain below 1, read in the code's units on the 0.5 s averaged scene taken 0.5 s before the
bump. The correlation is higher with that 0.5 s delay than with none in 7 of the 10 Kim 2017 flies
and in all 10 Kim 2019 flies, so the bump lags the scene.

| | orthogonal gain, median, range | least squares, median |
|---|---|---|
| Kim 2017 bar trials, 10 flies | 0.51, -0.12 to 0.86 | 0.38 |
| Kim 2019 OFFSET04 natural scenes, 10 flies | 0.80, 0.47 to 2.16 | 0.59 |

Kim 2019's 2.16, in 20181211c, comes with a correlation of 0.11, so its fit carries little. With a
gain below 1, a share of each scene move, about 1 less the gain, enters the offset. In closed loop
the scene moves when the fly turns, so the offset carries some of the fly's turning. In the same
stretches, at M5's primary lag, the scene's own change and the offset's change are these:

| at the primary lag | scene's change, variance in square degrees, median and range | offset's change, variance, median and range | offset's change, kurtosis, median and range |
|---|---|---|---|
| Kim 2017 bar trials, 1.26 s | 551, 278 to 1551 | 712, 276 to 2291 | 3.85, 2.5 to 7.2 |
| Kim 2019 OFFSET04 scenes, 1.84 s | 887, 417 to 1584 | 589, 268 to 1844 | 4.3, 2.8 to 10.3 |

These are descriptions of read flies under other protocols, and none enters a rule. M1's twins
assume a change of about 188 square degrees at 1.26 s and M3's about 221 at 1.84 s, derived as 2R
plus sigma squared times the lag from their recorded R and sigma. At the medians the read offsets
change 3.8 and 2.7 times as much. Their kurtosis lies above v1's jump-like threshold, 3.11 for M1
and 3.05 for M3, in 7 of the 10 Kim 2017 flies and 9 of the 10 Kim 2019 flies. A fixating fly
keeps the bar near the front, so the turning it lets into the offset can read as confinement, its
fast turns as jumps and its sustained turns as drift. As v1 reads the offset, no part of M5 tells
the fly's turning from the map's change.

Three ways on were put to her:

1. A leak twin before scoring, recommended. In each of v1's four regimes, the held offset plus the
   share of the scene's motion the bump does not follow, with the scene's paths and the bump's gain
   and lag taken from the read flies above, read at each subset's size. It is judged as D-341
   judges the clock-only twin, as a null under D-298 and D-300: the leak alone must not fire the
   jump reading or move E's interval off 1 in more than 5% of draws. If it does, M5 reports that
   dataset as not able to tell turning from map change at this size, with no score.
2. The offset measured against the bump's own fitted gain and lag, fly by fly. This changes M5's
   quantity, fits on the declared files and needs new twins.
3. Scoring as v1 has it, with the leak reported beside every reading.

She ruled option 1 (D-342): the leak twin before anything else, its null the free regime with the
leak added, judged under D-298 and D-300, and for the valley, drift and jump regimes whether each is
still detected with the leak present. When the leak alone fires a reading, M5 is not scored on that
dataset, the finding is recorded and the flies stay unopened. Option 2 is not started without her
word. The leak twin is below.

The second was about D-337's reading by animal, where a per-animal reading of v1's thresholds was
proposed. Her correction (D-343): "each animal" in D-337 meant each species. With the mouse part
removed, the rule is read on each dataset by v1's own dataset-level readings, and no per-animal
thresholds are added. The compass part is carried when at least two of the three datasets' readings
demand it. Otherwise the engine carries neither, and any disagreement is reported. The proposal to
run the twins at the animal level is withdrawn.

## The leak twin (D-342)

`scripts/bio/m5_leak_twin.py`, run at 06abcaa on a clean tree, 1,000 datasets a configuration and
E's interval from 1,000 resamples, as at scoring. Its records are
`reports/bio/m5_v2/leak_twin_m1.json.gz`, `leak_twin_m3_janelia.json.gz` and
`leak_twin_m3_unreliable.json.gz`. To v1's held offset in each regime, with v1's read error and
unreadable share, it adds the share of the scene's motion that the bump does not follow. The read
offset is the held offset plus g times the scene averaged over 0.5 s and taken 0.5 s before, less
the scene over the volume. Each twin animal is one read fly with its own gain and its own scene
paths: Kim 2017's ten visual-environment flies for M1, their bar trials from the 2nd s, and
OFFSET04's ten flies for both of M3's conditions, their natural-scene trials before the first
training from the 2nd s, borrowed for the scenes that are not reliable. An M1 stretch is 38 or 39
volumes, at even odds, cut from a read trial. M3's stretches of 119 s are longer than OFFSET04's
read trials of 59 s, so each is joined from a fly's own scene changes, block by block. Each dataset
is read as v1 reads it at the primary lag: confinement when E's interval lies wholly below 1, drift
when it lies wholly above, and jumps when the median kurtosis over animals exceeds v1's threshold.

The leak is on the read flies' scale. With the leak, the free twin's offset changes by 739 square
degrees at M1's primary lag and by 666 and 664 at M3's, medians over datasets, where the read flies'
offsets change by 712 and 589 (above). Without it the twins change by 186 and 220.

The share of 1,000 datasets giving each reading, with its 95% Wilson interval, each fly at its
orthogonal gain:

| reading | M1, 1.26 s | M3 Janelia, 1.84 s | M3 not reliable, 1.84 s |
|---|---|---|---|
| free, no leak, any reading | 5.8% (4.5 to 7.4) | 5.9% (4.6 to 7.5) | 3.7% (2.7 to 5.1) |
| free with the leak, confinement | 100% (99.6 to 100) | 100% (99.6 to 100) | 100% (99.6 to 100) |
| free with the leak, drift | 0% (0 to 0.4) | 0% (0 to 0.4) | 0% (0 to 0.4) |
| free with the leak, jumps | 82.7% (80.2 to 84.9) | 99.8% (99.3 to 99.9) | 99.6% (99.0 to 99.8) |
| valley with the leak, confinement | 100% (99.6 to 100) | 100% (99.6 to 100) | 100% (99.6 to 100) |
| drift with the leak, drift | 0% (0 to 0.4) | 0% (0 to 0.4) | 0% (0 to 0.4) |
| jumps with the leak, jumps | 100% (99.6 to 100) | 100% (99.6 to 100) | 100% (99.6 to 100) |

The medians over datasets of E and of the kurtosis at the primary lag:

| regime | M1 | M3 Janelia | M3 not reliable |
|---|---|---|---|
| free, no leak | 1.00, 2.92 | 1.00, 2.99 | 1.00, 2.99 |
| free with the leak | 0.49, 3.28 | 0.40, 3.24 | 0.40, 3.25 |
| valley with the leak | 0.46, 3.34 | 0.36, 3.29 | 0.36, 3.30 |
| drift with the leak | 0.56, 3.69 | 0.56, 4.69 | 0.56, 4.68 |
| jumps with the leak | 0.57, 4.60 | 0.54, 5.85 | 0.54, 5.82 |

The null. With the leak added, the free regime reads as confinement in every dataset of all three,
and as jumps in 82.7% of M1's and 99.8% and 99.6% of M3's. Under D-298 the null fails on each, its
interval's upper end far above 10%, and D-300's recalibration does not arise, the runs being at
1,000 draws. The two sensitivities agree. At each fly's least-squares gain the free regime reads as
confinement in 100% and as jumps in 88.3%, 99.3% and 99.3%, and with every fly at the dataset's
median gain, as confinement in 100% and as jumps in 75.6%, 93.7% and 92.1%. The no-leak control at
this layout gives any reading in 5.8%, 5.9% and 3.7%, valid under D-298.

The regimes with the leak. The valley reads as confinement in every dataset, and so does the null,
so a valley is not detected apart from the leak. Drift is never read: E's interval lies above 1 in
none of the drift datasets, the leak holding E near 0.56, and every drift dataset reads as
confinement. Jumps read as jumps in every dataset, and the null does in 82.7% to 99.8%, so a jump is
not detected apart from the leak. The regimes still move the values, jumps raising the median
kurtosis to 4.60 on M1 and 5.85 on M3 against the null's 3.28 and 3.24, and drift raising E to 0.56
against 0.49 and 0.40, but no reading of v1 tells them from the leak. The likely reason is that the
scene in closed loop swings back as the fly holds the bar near the front, so the leak's change grows
less than in proportion to the lag, which lowers E, while the fly's quick turns give it heavy tails,
which raise the kurtosis.

The finding, recorded under D-342. The leak alone fires a reading on M1, on M3's Janelia scenes and
on M3's scenes that are not reliable, so M5 is not scored on any of the three datasets, and the
flies of M5's declared rows stay unopened. The leak's gains and scene paths are those of read flies
under other protocols than the declared ones, borrowed and labelled so.

## v1's twins at the readers' layout (D-344)

`scripts/bio/m5_twins_layout.py` runs v1's `m5_twins.run` unchanged, every value v1's but the
stretch's length, 38 and then 39 volumes in place of 40, the longest lag one less. Run at 3dcd79a on
a clean tree, 1,000 datasets a regime, its records `reports/bio/m5_v2/twins_layout_m1_38.json.gz`
and `twins_layout_m1_39.json.gz`, written gzipped as the other v2 records are (D-353). Every number
in them equals the first run's at a6ab184, whose plain records were not committed.

| M1 at the primary lag | v1, 40 volumes | 38 volumes | 39 volumes |
|---|---|---|---|
| primary lag | 1.26 s | 1.26 s | 1.26 s |
| E's width met, free and valley twins | 99.4%, 100% | 99.6%, 100% | 99.3%, 100% |
| valley, E's interval below 1 | 99.7% | 99.6% | 99.7% |
| drift, E's interval above 1, the detection rate | 80.7% | 76.6% | 78.1% |
| jumps, the kurtosis's interval excludes 3 | 100% | 100% | 100% |
| free, the kurtosis's 95th percentile | 3.109 | 3.118 | 3.122 |
| free, the raw kurtosis interval excludes 3 | 11.7% | 12.9% | 13.4% |
| least pairs in an animal, median | 279 | 259 | 269 |

The primary lag holds at 1.26 s, the valley twin's E curve matching v1's to within 0.004 at every
lag from 5 to 12 volumes. Both precision targets hold: E's width is met in at least 99.3% of the
free and valley twins against 80%, and the jump twins' interval excludes 3 in all. The kurtosis's
calibrated threshold would be 3.12 at either length, against v1's 3.11. At v1's 3.11, the leak
twin's no-leak control, at 38 or 39 volumes, reads as jumps in 5.7% (4.4 to 7.3), valid under
D-298, so v1's threshold stands and the shift is reported. Drift's detection rate falls to 76.6% and
78.1% from 80.7%, and it is reported, as v1 reports it, not a pass condition. M3's stretches are
1,165 or 1,166 volumes against v1's 1,166, so M3 is not rerun.

## Scoring: M5 is closed for the fly (D-348)

Her second reading, at 5b2bfa7, accepted the leak twin and closed M5 for the fly. M5 is not scored
on any dataset: not on Kim 2017 visual shifting, not on OFFSET10's Janelia scenes and not on its
scenes that are not reliable. Option 2 is not started, and no scoring script is written.

Under D-337 as D-343 reads it, no dataset's reading demands either part, so the next engine carries
neither drift nor jumps for the compass.

M5 is reported as registered and not scored. The reason is the leak: the share of the scene's motion
that the bump does not follow alone fires v1's readings at every dataset's size, so no reading of
M5 could tell the fly's turning from the map's change. The leak is recorded as a method finding in
the trap ledger, `docs/bio/traps.md`, as T-K01.

The rows declared for M5 in `prereg/bio_split_outside.tsv` are no longer M5's. M1 is measured on
Kim 2017 visual shifting and M3 on the two OFFSET10 groups, under their own protocols, and those
rows stay unopened until each protocol is scored (D-349). Each of M1's, M3's and M4's protocols
runs a leak twin as a null before it is tagged (D-351).
