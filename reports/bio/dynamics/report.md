# The wait-period dynamics law, items b to e (D-399)

Exploratory, on read data only. No held-out trial, reserve fly or locked outcome was opened. The
law and how each term is measured are in `prereg/bio_dynamics_law.md`. Every number below, with
its interval, is in `numbers.md` beside this file, written by `scripts/bio/dynamics_render.py`.

## What ran

The planted twins of item b ran from 13:06:05 to 14:39:27 on 14 December, 207 settings of 1,000
twins each, in 93 minutes on three processes. The fits on read data of item c followed: the mouse
in 55 s and the fly in 3 s. The machine was on mains throughout. The per-twin records,
`planted_twins.json.gz` at 10 MB, are too large for git and are kept in the main checkout's
`data/dynamics_run`.

Run notes (D-410). The load average was 8.40, 8.35 and 7.31 at the planted stage's start, 10.60,
12.27 and 14.35 at its end, and 10.47, 11.89 and 14.05 at the end of the fly fit. At every note
the NCDS essay table fits (`essay_table_fits.py`, begun 12:44:38) were running, six workers each
near a full core, with idle shells of the aleatoric luck project beside them. Nothing of theirs was
touched.

## Item b, when a fit can be trusted

The mouse twins are fitted Route A, the field's way, at counts around those of the read data.

1. A flat floor is read as having stable points. Of the mouse twins with no stable point at all,
   the fit half found none in 0 of 1,000 at every setting except 50 trials, where it found none in
   29. The rest were read as one or two stable points. The fly twins are similar: at 8 stretches
   or more, a flat floor was read with a stable point in at least 82.7% of twins.
2. Two stable points are found mostly when there are many units. At 200 trials with a push and a
   removal, the fit half found two in 3.7% of twins at 10 units, 45.9% at 60 and 99.2% at 160.
   Trial count moved it less, from 35.8% at 50 trials to 58.9% at 800. With neither push nor
   removal, at 60 units, it found two in 80.6% (78.0% to 83.0%).
3. One stable point is found in 94% to 100% of one-well twins. Since flat twins are also read as
   one stable point, finding one is not evidence of a well.
4. The slope at the stable point is several times too steep. The median error was -4.8 to -17.7
   per second against true slopes of -2 and -1, and -1.9 to -2.4 per second in the fly against
   -0.5.
5. The basin width carries no information in the two-well mouse shape. With one ridge between two
   stable points, the mean width over the gap is 0.5 whatever the fit, so its error is zero by
   arithmetic, not by accuracy. In the fly the width is close to its truth and never above it.
6. A push is told from noise well. The false alarm was 0 of 1,000 at every trial count. The
   smallest push found in 80% of twins was 0.3 to 0.5 of the gap for two stable points, and 0.1 to
   0.5 for one stable point or the flat floor, falling as trials rise. In the fly, no push up to
   0.5 of the gap reached 80% at 16 stretches.

So against the twin bars, the count of stable points meets no false alarm bar at any tested
count, because a flat floor is read as stable points. Two stable points against one alone meets
80% power at 160 units, with one-well twins read as two in 5.7% (4.3% to 7.3%). The slope and the
width meet no bar. The push meets both bars at the smallest pushes above.

My reading, not tested: points 1 and 4 have one cause. Readout noise in the position at one bin
enters both the position and the step from it, which tilts the fitted drift downward through the
middle of the range. That makes a spurious stable point and a steeper slope. The fall in the
slope's error from 10 to 160 units in the one-well shape (-16.6 to -4.8) fits this.

Correction, 14 December, after D-415. The reading above is wrong for point 1. Fitted on the
true state, with no readout at all, the flat floor is called flat in 1 of 200 twins at the base
and 0 of 200 with neither push nor removal. The planted floor is flat only over -0.8 to 0.8 and
has gentle walls beyond, the state sits against them through the wait, and so the true drift
runs from positive to negative across the range and any close fit crosses zero in the flat
middle, with a slope near -0.27 per second. Readout noise adds to this but is not its only
cause. The slope's error in point 4 is the readout's: on the true state the fitted slope is -1.2
to -1.6 per second for two wells against -2, and -0.95 for one well against -1.

## Item c, the fits on read data

The mouse. The fit half found one stable point in every Inagaki session read (21 sessions, 7
animals), in 61 of 75 fitted sessions of 000363's fit halves (24 animals), and in 122 of 135 Chen
sessions (39 animals). It found two in none of Inagaki's, 14 of 000363's and 11 of Chen's, and
three in 2 of Chen's. Over animals, the share of sessions with two stable points was 0.20 (0.08 to
0.32) in 000363 and 0.07 (0.03 to 0.11) in Chen. The test half found the fit half's count in 19
of 21, 57 of 74 and 116 of 135 sessions. The slope at the stable point, over animals, was -9.94
(-13.06 to -6.81) per second in Inagaki, -13.12 (-15.66 to -10.59) in 000363 and -9.90 (-10.74 to
-9.06) in Chen. The fit half less the test half had a median near 0 in all three. 33 Inagaki and
88 000363 sessions were not read, having fewer than 20 undisturbed trials in the rows the earlier
fits read.

Against the conditions. At Inagaki's counts, 48 units and 94 undisturbed trials at the median, a
two-well twin is found as two in 21% of twins at 40 units and 46% at 60, at 200 trials with a push
and a removal, so one stable point in every session does not tell two wells from one or from a flat
floor. Chen's counts, 145 units and 242 undisturbed trials, are nearer the settings where two wells
are found as two in most twins (71.3% at 80 units and 99.2% at 160 with a push and a removal, 80.6%
at 60 units with neither), and Chen's fit halves show two in 11 of 135 sessions. As numbers side by
side and not as a test, Chen's curves look less like the planted two-well shape than like one well
or a flat floor, which the fit cannot tell apart. The read slopes, about -10 per second, sit inside
the planted twins' biased range and cannot be read as a return rate.

The fly. Of 16 EPG recordings in 9 flies, 13 had usable frames. The fit half gave a curve in 10
and found one stable point in 8 and none in 2, and the test half agreed in all 10. Of 27 FC2
recordings in 15 flies, 15 had usable frames, the fit half gave a curve in 8 and found one stable
point in all 8, and the test half agreed in 4 of 6. The 16 recordings with no usable frame have
none of the authors' goal-directed bouts, so they have no behaviourally defined goal. The stable
points sat at 3 degrees from the goal at the median in EPG (-6 to 17) and 1 degree in FC2 (-28 to
14). The slope over flies was -0.92 (-1.30 to -0.55) per second in EPG, 5 flies, and -0.33 (-0.48
to -0.18) in FC2, 7 flies.

Against the conditions, the fly twins read a flat floor as one stable point in about half of
twins and as two in about a third, so one stable point is not evidence of a pull. My reading, not
tested: the goal is the bout's mean bar position, so the phase less the goal is centred near 0 by
construction, and a spurious stable point would sit near 0 too. The read slopes are shallower
than the planted fly twins' fitted slopes, about -2.7 per second, so the fly twin's noise does not
match the read data, and its conditions do not carry over as numbers.

## Item d, Inagaki against the paper

The paper reports two discrete end states for the state along the choice axis late in the delay,
one for each lick direction, to which the state returns after a photoinhibition. The fit here found
one stable point in all 21 fit halves and two in 2 of 21 test halves. In words, the fit does not
reproduce the paper's shape. At Inagaki's unit counts the planted twins say it could not be
expected to: a two-well twin is found as two in a fifth to under a half of twins, and a flat floor
is read as stable points too. So this fit neither supports nor contradicts the paper. The paper's
evidence is mainly where the state goes after a photoinhibition, which is closer to the switch
reading that the twins show to be reliable than to a drift curve fitted on undisturbed trials.

## Item e, in plain words

On read data, the fitted drift curve cannot say how many stable points the wait has, because a
flat floor gives stable points as often as a real well does. Its slope is several times too steep,
and its basin width is fixed by arithmetic in the two-well case. What the field's fit can say
reliably is whether a push switches the outcome, and the read data here have no pushes. The only
disturbance read is Inagaki's photoinhibition, a removal. None of the law's six items can be read
from these fits at these counts, since each rests on the stable points, their widths or their
slopes. D-399 stops here as ruled.

Time used. The code was written and committed on Saturday 12 December (1cda34b). The runs and this
report were made on Monday 14 December. That is inside the three working days. The runs took about
95 minutes of machine time.
