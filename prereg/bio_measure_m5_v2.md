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
  the E curve to 34 volumes lie inside it.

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
- The held-offset check below, on planted stretches held at one offset and on stretches each at a
  random one.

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
had no pass rule. Proposed: for each fly, each stretch's circular mean offset over its readable
volumes, kept when it has at least 10, and the resultant length of those means, the session's own
offset being their mean direction. A fly follows the bar at its own offset when it has at least 32
such stretches, half its jumps, and their resultant is at least 0.5. The check passes when at least
8 of the 10 flies follow. M5's quantities use each stretch's changes, and this check uses only the
stretches' mean places, so it reads nothing M5 scores. In visual shifting the jumps lie between the
stretches, so a bump that kept its place through a jump would move its offset by the jump, 60 to 150
degrees, and a fly whose bump did not follow would scatter its means.

Its basis, from the read flies' last 5 s of each trial, a fly counted with at least 5 stretches, half
its 10 trials. Rayleigh's p is given beside.

| fly | bar trials, stretches, resultant, p | dark trials, stretches, resultant |
|---|---|---|
| 20160731d | 9, 0.975, below 0.0001 | 8, 0.461 |
| 20160731e | 9, 0.934, below 0.0001 | 9, 0.325 |
| 20160801a | 10, 0.707, 0.004 | 10, 0.135 |
| 20160801b | 10, 0.598, 0.024 | 10, 0.488 |
| 20160801c | 9, 0.917, 0.0001 | 4, not counted |
| 20160802a | 7, 0.287, 0.58 | 8, 0.268 |
| 20160802b | 7, 0.638, 0.052 | 8, 0.553 |
| 20160802c | 10, 0.697, 0.005 | 10, 0.527 |
| 20160802d | 1, not counted, 89% of volumes unreadable | 10, 0.439 |
| 20160802e | 7, 0.696, 0.027 | 9, 0.205 |

Lit, 8 of the 10 flies reach 0.5, and the rule passes. In darkness, where no scene anchors the bump,
2 do, and it fails. The margin is narrow: the lit flies pass at exactly 8. The basis has 7 to 10
stretches a fly, where visual shifting has 64, so a fly's resultant there is read with less spread.
In the complex scene, 9 of the 10 flies reach it.

Kim 2019, v1's check that the authors' deposited per-trial offsets are reproduced, keeps the scout's
rule of 1 degree. It runs on the deposits that exist, `OFFSET04_data.mat` and `OFFSET07_data.mat`
(D-274) and `OFFSET10_data.mat`, OFFSET12's flies, above. All three passed, and the check is run
again when M5 is scored. This reproduction check does not cover the OFFSET10 files themselves,
which have no deposited offsets, and only the reader's stops check them (D-346). v1's check of Kim
2019's trial structure stands as the reader's stop.

000363's check went with the mouse part, so Kim 2017's was the only check that needed a rule.

A failed check stops M5 on that dataset, as in v1.

## Two findings from the checks, for Aarushi's ruling at the first reading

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

Three ways on, for her ruling:

1. A leak twin before scoring, recommended. In each of v1's four regimes, the held offset plus the
   share of the scene's motion the bump does not follow, with the scene's paths and the bump's gain
   and lag taken from the read flies above, read at each subset's size. It is judged as D-341
   judges the clock-only twin, as a null under D-298 and D-300: the leak alone must not fire the
   jump reading or move E's interval off 1 in more than 5% of draws. If it does, M5 reports that
   dataset as not able to tell turning from map change at this size, with no score.
2. The offset measured against the bump's own fitted gain and lag, fly by fly. This changes M5's
   quantity, fits on the declared files and needs new twins.
3. Scoring as v1 has it, with the leak reported beside every reading.

The second is about D-337's reading by animal. D-337 applies the rule to each animal separately and
adds no new threshold. v1's thresholds, 3.11, 3.05 and 3.06 for the kurtosis and the drift twins'
detection rate, were calibrated on the twins' dataset medians over 10 animals, and v1's E interval
resamples animals. A single animal's kurtosis under free diffusion spreads more widely than the
median of ten, so v1's thresholds read per animal would call jumps more often than 5% of the time.
The twins' records keep dataset values only. Proposed: v1's twins run again with each animal's E,
its interval from its own stretches resampled by Poisson weights as v1 resamples them, and its
kurtosis recorded, and each animal read against the 95th percentile of a single free twin animal,
the same twins at the animal level. This waits on her word.

## Scoring

As v1, on M1 and M3's two conditions, with the readers above and the decision rule of D-337 for the
compass offset. The scoring script opens only the files of the rows marked M5's declared in
`prereg/bio_split_outside.tsv`, selected by that list before any file is read (D-326). It is written
after the first reading, once the two findings are ruled, and committed before the tag. M5 is scored
only on Aarushi's "score".
