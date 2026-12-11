# Bio fly prediction on Kim 2017's 11 unseen flies

## Status

The protocol's final text, written under D-333 with D-347 and D-351, her first reading at ab0b1aa
(D-356 to D-361), her rulings on the interim twins (D-362 to D-366), her ruling of late 8 December
(D-367), by which no further reading of hers was waited for overnight and every remaining choice was
made by the rules those rows fix, and her morning reading of 9 December (D-368), which added the
decay time's source, the decay mismatch nulls, the miss template's line on the row's k and the
record of the own-k version's 79.0%, and her rulings on the decay mismatch report (D-369), of which
item one, the rehearsal flies by their decay time, is done, and item two's code, wedge read and
share sweep are done, the share 0.7 accepted and the order among eligible designs fixed (D-370), its
40 arms run and the design chosen by D-369's rule with D-370's order, the admission rule at the
chosen wait with the row's k against free drift registered (the choice section). The code and its
tests are committed, the twins and the nulls are run at both waits, the rehearsal is run at both
waits and the dark holding is run, the decay mismatch nulls are run and fail at the chosen wait (the
twin table and note 7), and none of the 11 flies' signals has been opened. Their trial counts and
session layout were seen when they were admitted (D-320). The protocol is tagged
`prereg-bio-fly-prediction-v1` on her word to merge #249, and the flies are opened only on her
"score".

The code: `scripts/bio/fly_prediction.py` (the read, the fit, the quantity, the models, the scores,
the test and the freeze guard), `fly_prediction_run.py` (the two stages on the 11 flies),
`fly_prediction_twins.py`, `fly_prediction_decay.py`, `fly_prediction_rehearsal.py`,
`fly_prediction_dark_holding.py` and `tests/bio/test_fly_prediction.py`. The twins, the rehearsal
and the dark holding were run at a2cd330 with a clean tree. The commit after it, 07f5b64, set the
run stage's window to the wait D-362 chose and changed nothing the twins ran. The decay mismatch
arms were run at 36531b8 with a clean tree, which added those two arms to the twins and changed
nothing else they run.

## The checks D-333 asks for before a draft

Both were accepted at her first reading (D-356).

### The engine parts the prediction uses

The prediction uses the compass ring of the engine's fly slot (`src/intention/bio/engine/fly.py`,
fly v1.1), in open loop with no scene, as the Kim 2017 presets run it. The parts it uses:

- The compass landscape, `fly.compass.landscape`, a basin at the place c, the pull `-k d` for a
  distance d from c below w and none beyond, with k 0.1559 per s and w 150 degrees, grade B. The
  row was fitted on D-273's figure 5, the decay of the mean share at the lit site after the light.
  Fly row 1, which reproduces that decay, is an exploratory reading and was never a registered
  test, so it is not a miss.
- The compass's sigma, `fly.compass.sigma.*`, grade B, here read per fly.
- The read, `fly.read.*`, the read error R and the unreadable share, grade B, here read per fly.

The parts it does not use are the compass light rows, the goal ring, whose fly row 4 missed, the
gate, the comparator K, grade E, and the scene's pull. The light rows are not needed because the
quantity starts after the light and is read from where the light left the bump. The turning gain
`fly.compass.turning`, grade E, acts only through the heading, which is still in open loop with no
course, and the protocol removes the fly's turning from the read instead of modelling it.

### What Kim 2017 reports for these two conditions

From the paper's text and supplement only (Kim et al. 2017, Science, the PDF's text extracted
locally):

- The dose-response (fig. S2B): 19 levels of laser power evenly divided from 0 to 83 mW "were used
  to stimulate the most superficial part of the EB. Each power level was repeated three times."
  Per-fly curves of fluorescence against power, normalised by natural F. "Data points were excluded
  from the analysis if the fly was flying, or if the stimulation overlapped with an existing
  activity bump." The methods add that it used "the same stimulation protocol as described in
  'Activation of one position'", in which "a visual bar was presented to engage the fly in
  closed-loop control" before the light and "removed at the onset of the optogenetic stimulation".
- Two sites at once (fig. S2G): "Fixed laser power (18.4 mW) was used for one position, and 18
  different laser powers (evenly divided from 0 to 83 mW, 3 repetitions for each) were used for the
  other", the light on for 100 frames (1.842 s). "The mean F profiles were normalized by the maximum
  F for each fly and combined to produce fig. S2G." The text: "We could always suppress the
  reference bump by increasing laser power at the second location above a certain threshold,
  consistent with mutual suppression."
- After the light, in general: the bump "either stayed in the induced location for several seconds
  (fig. S2F) or slowly drifted away". Fig. S2F plots fluorescence over time, not position, and the
  drift analysis of Fig. 3 uses the single-spot experiments of Fig. 2C, which are D-273's read bump
  shifting sessions, not these flies.
- In darkness: "the bump's movement was, on average, uncorrelated to the animal's turning movements
  in darkness" and the heading representation "is largely uncoupled from updating by self-motion
  cues during tethered flight". "Although the location of the activity bump eventually drifted in
  some flies". Fig. S2E, in closed loop with a bar, reports that the flies turned when the bump was
  shifted.

So the paper reports, for these flies, fluorescence during the light against power and the
competition of two lit sites. It reports no position of the bump after the light, and no per-fly
number from darkness. The quantity below cannot be worked out from the paper.

## What the dark trial measures (D-357)

In the engine the basin's place c is the compass's place at the trial's start, the anchor, and
again at each compass light's onset, and it moves only with the turning, at the turning gain
(`run_fly`: the anchor starts at the compass's start and is reset at each compass light's onset).
In a dark trial with no light, in open loop with no course, nothing moves c, so the basin holds the
bump near the place it started from. An engine run of 90 s on the two-site power rows with no light
gives the bump's spread about its start place as 21.7 degrees at 10 s and 21.3 degrees at 90 s,
the basin's own sigma over the root of 2k, 21.8 degrees, where free drift would reach 115 degrees.
So the engine has a basin without a light, and the work did not stop. Nothing in the engine fixes
c by anatomy, by a scene or by a memory: it is the bump's place when the trial began, carried
along by the fly's turning, a convention of the engine.

A k fitted to the dark trial's changes is then the engine's own k. In the engine, a bump that starts
at its place and moves by the basin's equation gives its changes over tau s, from a time t0 after
the start, the mean square `(1-exp(-k tau))^2 sigma^2 (1-exp(-2k t0))/(2k) + sigma^2 (1-exp(-2k
tau))/(2k)`, and 2R more on the read. The fit uses that form, averaged over the pairs' start
times, so the first seconds after the trial's start, when the bump has not yet spread, are read as
the engine reads them. A test checks that the form becomes the stationary one far from the start.

Two things the engine fixes by convention and the fly need not share. The place at the trial's
start is set by the engine, not by anatomy, so the fit takes the bump's first place in the dark
trial as c. And the engine holds that place for all 90 s, while the paper says the bump
"eventually drifted in some flies". A fly whose dark bump drifts gives k near 0, and the engine
with that fly's numbers then predicts no return after its pushes, so such a fly counts against the
claim, as it should. The dark holding section below reads this on flies already read.

## The flies and what was seen of them

The 11 flies are the prediction list's Kim 2017 rows (`prereg/bio_split_prediction.tsv`, its
SHA-256 logged in D-328): 20160613a, 20160613b, 20160614a to 20160614f, 20160615a, 20160615b and
20160615d, in 19 sessions of `04._powerbox_bump_shifting.zip`.

| fly | dose-response session | two sites session, light frames |
|---|---|---|
| 20160613a | 20160613a3 | 20160613a2, 101 to 200 |
| 20160613b | 20160613b4 | 20160613b3, 101 to 200 |
| 20160614a | 20160614a3 | 20160614a2, 201 to 300 |
| 20160614b | 20160614b3 | 20160614b2, 201 to 300 |
| 20160614c | 20160614c2 | 20160614c, 101 to 200 |
| 20160614d | 20160614d3 | 20160614d2, 201 to 300 |
| 20160614e | 20160614e3 | 20160614e2, 201 to 300 |
| 20160614f | none | 20160614f2, 201 to 300 |
| 20160615a | none | 20160615a2, 101 to 200 |
| 20160615b | 20160615b3 | 20160615b2, 201 to 300 |
| 20160615d | 20160615d2 | none |

Every dose-response session lights frames 101 to 200. Each session holds 61 trials: 60 lit trials
of 9 s and 71 volumes, and one trial of 90 s and 708 volumes with no light. A volume is 7 frames of
0.018 s, 0.126 s. A light on frames 101 to 200 runs from 1.8 s to 3.6 s of the trial, and one on
frames 201 to 300 from 3.6 s to 5.4 s. Every session's pattern is named "brt zro bar_01_88", has 16
ROIs a trial and the behaviour channels Freq, LWB, L_R, Puff, RWB, Xpos, Ypos, pattern_ind and time.

What was seen, as the list's note states it: "trials per session, trials by kind and by light
setting, ROIs per trial and frames per session, with the light's frame window and the frame
interval, seen before admission (D-320). No signal used by any earlier result, checked before
hashing." These flies' trial counts were seen, and the result will say so.

The authors' code for these two protocols, read as documents only
(`codes/da_MutualInhibition_optogenetics07_CMPT2W_2w.m`, `_cal.m` and `da_MIO07_2w.m`, `da_MIO07.m`
in the deposit's code zip), gives the files' layout: each trial carries its own ROIs and behaviour,
the light's frames in `TP_info.powerBoxStartFrame` and `powerBoxEndFrame`, and two light entries in
`TP_info.powerBox`, the reference and the varied site, each with its power. The authors analyse
trials 5 on, and their dose-response code drops a trial when LWB goes above 2 anywhere in it, their
flight screen. This protocol uses every lit trial. The fit stage's readers were run on a control
session of the same zip and file family that D-273 had read (20160716f): every field the stage
needs is there, and the light window, the powers, the two checks and the floor come out.

## The claim

The engine predicts each fly's movement after a push from the basin that holds its bump in
darkness. Each fly's sigma and R are read from its dark trial alone, and so is its own k. The same
basin that holds the bump in darkness pulls it back toward its pre-push place after the light. The
claim is tested against free drift with no holding, which must be beaten.

The registered engine, by D-363's order, is the second choice: the engine with the landscape row's
k, 0.1559 per s, and each fly's own sigma and R, against free drift. Under the design finally
chosen, the admission rule at the chosen wait (D-369, D-370, the choice section), the first choice,
the engine with each fly's own k, reaches 74.5% at full strength at log spread 0 (71.7 to 77.1),
75.5% and 69.5% at spreads 0.25 and 0.5, under the 80% bar at every spread, and the row's k reaches
100.0%, 99.9% and 97.7%. Before the rule, at the chosen wait alone, the own-k version reached 79.0%
(76.4 to 81.4), 77.3% and 76.6%, and the row's 100.0%, 100.0% and 99.5%, and at the longer wait
76.6%, 74.5% and 69.9% against 99.9%, 99.9% and 94.6%. So the claim tested is that the basin the
landscape row fitted on other flies, with this fly's own noise, predicts this fly's return from a
push better than no holding does. Each fly's own dark k is read and reported beside, with the own-k
engine's score against free drift and the two engines' summed scores against each other, described
only and not a condition (D-364).

The first choice, the own-k version, missed the 80% bar by one point at spread 0, 79.0%, with an
interval of 76.4 to 81.4 that spans 80%. D-363's order, fixed in advance of the twins, chooses by
the point estimate and names the row's k when the first choice does not reach 80%, and it was
applied as written (D-368). Under the design finally chosen the own-k version reaches 74.5%, so
the order gives the same registered version. It is noted for her below.

This protocol is the one use of these 11 flies, and it stands as the next engine's fly test
(D-360). Under D-348 the next engine adds nothing to the compass, so the compass tested here is the
next engine's.

## The read, and how the fly's turning is kept out (D-347)

The read is the bump's phase from the 16 ROIs by D-273's population vector
(`scripts/bio/scout_kim2017_step4.py`), with a volume readable when the vector's amplitude is at or
above the floor, D-273's floor rule taken on the dark trial's volumes alone, where D-273 took it on
the whole session. It is not an offset to a scene.

M5 v2 found that the bump follows a visible scene at a gain below 1 (D-342), so an offset to the
scene carries the fly's turning. Three things keep turning out of this read.

1. No visible scene in any stretch the prediction uses. The dark trial is meant to have none, and
   in the lit trials the methods remove the bar at the light's onset. Both are checked (below). The
   pre-light place c may be read with the bar shown, and it enters only as the place the bump
   started from.
2. Self-motion. The paper finds the bump uncoupled from turning in tethered flight, but the
   protocol does not rely on that. Xpos, the dark pattern's position, is moved by the wing beat
   difference in closed loop (checked below), so Xpos is the fly's heading in degrees by M5 v2's
   reader's `bar_deg`, unwrapped. The heading the bump could follow is taken in M5 v2's form, the
   heading averaged over 0.5 s and taken 0.5 s before (D-342, `fly_prediction.lagged`). Per fly,
   the turning gain g is the least-squares slope of the bump's change on that lagged heading's
   change over 4-volume steps in its dark trials. Every read the prediction uses is the bump's
   phase less g times the lagged heading's change since the trial's start. The raw phase is
   reported beside.
3. The leak twin, a null under D-298 and D-300 (below), plants a bump that follows the heading in
   that form, with and without the fly steering the bump back, and the protocol is tagged only
   when the corrected read passes it.

The form in item 2 was changed once, before the tag and on twins alone. The first draft subtracted
g times the heading itself, with g fitted on the heading itself, and the leak twin's steering form
then failed as a null at both waits: the fitted g came out low against the lagged leak, and what
was left of the leak followed the fly's steering back toward c and read as a return. With the
lagged form the fitted g reads back the planted g (a test plants it), and the steering form passes
(the twin table below). On the flies already read the dark gain is near 0 in either form, a median
of -0.014 in the rehearsal and 0.006 in size in the dark holding, so on real flies the correction
is small, and the form matters only to the null.

Two instrument checks on the fit stage, each stopping the work with a report before any lit trial
is opened when it fails in any session. In each dark trial no volume shows the bar, the bar being
shown when the panel's y position is above 1.5, D-273's rule. In each dark trial the change of the
heading over a volume correlates with L_R's mean over that volume at 0.5 or more in size, the closed
loop. When the lit trials are opened, a lit trial that shows the bar after the light's onset is
left out and counted.

## The fit stage

On "score", the fit code selects the dark trial of each listed session by its duration and its
light flag, fields counted at admission, and computes nothing on the lit trials (D-326, a test
fails if it does). A session file holds every trial, so loading it reads the lit trials into memory
with the dark trial, and the record says so, as D-331 had it said for Inagaki's and Li's files. Per
fly, pooled over its one or two dark trials, on the corrected read:

- sigma and R by the multi-lag line on lags 1 to 8 volumes over every pair of readable volumes,
  the rule of the engine's sigma rows, R the line's intercept over 2. D-273 read the power
  protocols' sigma and R on the stretches after each light, which are push stretches here, so this
  protocol reads them on the dark trial,
- the unreadable share,
- k, by least squares of the mean square change at lags 1 to 80 volumes (to 10 s) against the
  engine's form above, sigma and R held at the line's values, k bounded to 0 to 2 per s,
- g, as above, and the flying shares by D-273's screen and the authors'.

Every number is written to `reports/bio/fly_prediction/fit.json.gz` with the commit, the tree's
state, the checks and each session file's SHA-256. The record's SHA-256 is written to
`reports/bio/fly_prediction/freeze.txt`, which is committed and logged in a D-row before any lit
trial is read, and the scoring code refuses to read a lit trial unless the record matches a
committed freeze file.

## The quantity and the predictions

The lit trials are opened only after the freeze. A trial's light runs from the time of its
`powerBoxStartFrame` to that of its `powerBoxEndFrame`. In each lit trial, on the corrected read:

- c, the circular mean of the readable volumes in the last 1 s before the light,
- L, the landing, the circular mean of the readable volumes from 2.14 s to 2.64 s after
  the light's end,
- the push, d0 = L less c, wrapped,
- P, the circular mean of the readable volumes from 2.85 s to 3.55 s after the light's
  end,
- y, the movement toward c, the change from L to P, wrapped, signed positive toward c.

The landing is read after the light (D-356). The decay time the protocol assumes, 1.02 s, is the
decay of the light's fluorescence at the lit site as `scripts/bio/fly_prediction_decay.py`
measured it on D-273's 21 read power flies, read again under D-356 and D-358, record
`reports/bio/fly_prediction/decay.json.gz` at 5103846, labelled exploratory. Per light, the lit ROI
is the one with the largest mean on the stimulation lines during the light, as the authors' code
picks its lit ROIs, and its image-line fluorescence, raw counts as D-273 reads them, is taken from
the light's last volume to 3 s after its end. Per fly those curves are averaged at each volume and
fitted by least squares as a plateau plus an exponential, b + a exp(-t/tau), t from the light's
end, tau bounded to 0.02 s to 5 s. The protocol's 1.02 s is the median of the 21 flies' tau, which
run from 0.67 s to 1.88 s, 3 of them above 1.5 s. The curve holds the indicator's own decay and any
movement of the bump off the site, so it is not the indicator's decay alone, and it is measured on
other flies than the 11, whose own decay is not read before the freeze. How much the test leans on
this number is checked in the decay mismatch arms of the twin table (D-368).

The wait (D-362). The first design waited three decay times, 25 whole volumes, 3.15 s, after which
5% of the light's excess is left, with the later read from 4.35 s to 5.35 s after the light's end,
where a 9 s trial ends for a light on frames 101 to 200. A light on frames 201 to 300 leaves 3.55
s after its end, too little for that wait and read, so those trials had no later read, which took
out the two-sites sessions of 20160614a, 20160614b, 20160614d, 20160614e, 20160614f and 20160615b
and all of 20160614f's lit trials, 10 flies scored at most. D-362 ruled that the shorter wait, two
decay times, is taken only when its failed-push twin and every other null pass under D-298 and
D-300. Every null run for that choice passes (the twin table below), so the protocol reads the
landing from 2.14 s to 2.64
s after the light's end, two decay times being 17 whole volumes, 2.142 s, after which 12% of the
light's excess is left, and the later read from 2.85 s to 3.55 s after the end, which a light on
frames 201 to 300 leaves room for, its trial's last volume ending 8.946 s in. Every session is
scored. The failed-push null at this wait, the light's fluorescence alone with no movement of the
bump, gives 3.2% and 2.6% false alarms at its two sizes with the own-k engine and 0.0% and 0.3%
with the row's, all conservative, so the 12% left of the light does not read as a return when the
decay is the 1.02 s measured. The longer wait's twins are reported beside at every arm.

The decay mismatch (D-368). The failed-push null above plants the light's decay at the 1.02 s the
protocol assumes. Run again at the chosen wait with the true decay 1.5 times longer, 1.53 s, and 2
times longer, 2.04 s, it fails under D-298 for both test versions: 26.0% and 22.4% false alarms at
1.53 s, the own-k engine and the row's, and 51.7% and 91.9% at 2.04 s. The light's fluorescence
left at the landing is then 25% and 35% of its lit value, and its decay over T reads as a return
of 0.095 and 0.14 of the push against the row's 0.118. So the shorter wait's passing nulls hold
when each fly's decay is near the measured 1.02 s and not when it is 1.5 times longer, a value 3 of
the 21 measured flies exceed. The longer wait was not run against the mismatch. The choice of wait
stands as D-362's rule made it on the nulls run before it, and is not changed here without her
word. What follows from this for the wait, the quantity or the fit stage is set out in the notes
for her at the end.

A trial is admitted when |d0| is 30 to 150 degrees, the basin's width, each of the three windows has
a readable volume, and, under D-369's rule at the share D-370 accepted, the fluorescence at the
pre-push place in the landing window has fallen below 0.7 of its pre-light level (the admission rule
and the choice sections below). Every light setting is used, both protocols pooled. The time from
the landing's window to the read's is T = 0.81 s. Each model predicts y as Gaussian with mean `mu`
and variance `v`, with `e = exp(-kT)`:

- the engine with the fly's own k, sigma and R: `mu = |d0| (1-e)` and
  `v = sigma^2 (1-e^2)/(2k) + e^2 R/n_L + R/n_P + (1-e)^2 R/n_c`, n_c, n_L and n_P the readable
  volumes in the three windows,
- the engine with the landscape row's k, 0.1559 per s, and the fly's own sigma and R (D-359): the
  same form,
- free drift with no holding, the same fly's sigma and R: `mu = 0` and
  `v = sigma^2 T + R/n_L + R/n_P`.

A test checks that the engine's own runs, a light on the two-site power rows and the protocol's
windows, give back the mean return `1-exp(-kT)` the first model predicts.

The number reported for each fly beside its score is the mean of y over |d0|, the share of the push
given back over T, against each engine's `1-e`.

## Flight (D-359)

The landscape row was fitted with no flight screen: `scripts/bio/engine_fly_rows.py` selects D-273's
lights by their landing class alone, and D-273 counted the wing channels' flight screen without
selecting on it. So the registered result uses every trial whatever the fly's flight. Beside it,
the same scores and test on the trials in which the fly flies from 1 s before the light to the end
of the later read by D-273's screen (a volume is not flying when LWB is below 2 and Freq below 1).
The flying shares by D-273's screen and by the authors' (flying when LWB is above 2) are reported
per fly.

## The scoring rule, the one test and the bar for a hit (D-363, D-364)

Per fly, each model's score is the mean over admitted trials of the log of its Gaussian density at
the observed y. A fly with fewer than 10 admitted trials is left out and named.

The one test: per fly, D is the registered engine's score less free drift's. The statistic is the
mean of D over flies, and its p value is the share of every sign flip of the flies' D at or above
it, one-sided. A hit is p at or below 0.05 (D-364). D-363 fixes which engine is the registered
one, in this order: the engine with each fly's own k when its power reaches 80% at full strength
under the wait D-362 chooses, else the engine with the landscape row's k and each fly's own sigma
and R when that version reaches 80%, else no fly prediction is registered as a test (D-319). The
twin table below gives both versions at both waits, and the claim section says which was chosen.
The own-k version reached 79.0% at the chosen wait, one point under the bar, with an interval of
76.4 to 81.4 that spans it, and the order was applied as written, so the row's k is the registered
engine (D-368). Under the design finally chosen, the admission rule at the chosen wait, the own-k
version reaches 74.5% (71.7 to 77.1) and the row's k 100.0%, so the registered engine stands (the
choice section).

Reported beside the test, described only and not a condition (D-364): the other engine's score
against free drift by the same statistic, and the two engines against each other, the sum over
flies of each's score, with the per-fly k read from darkness against the row's 0.1559.

## The twin check, the nulls, the leak twin and the sensitivity (D-359, D-362, D-364)

Run under the protocol's own code at a2cd330, the two decay mismatch arms at 36531b8, 1,000
datasets an arm, seed 20261210, each arm's
record `reports/bio/fly_prediction/twin_{arm}.json.gz`. A dataset is 11 twin flies in the seen
layout above. Each twin fly takes the sigma, R and unreadable share of one of D-273's 13 read power
flies with their own sigma (`reports/bio/kim2017_scout/step4_flies.json`), drawn without
replacement.

The bump moves by the engine's equation, exactly over each volume: the basin at c with rate k, c
the bump's place at the trial's start and at the light's onset, and during a light that pushes, a
pull toward the lit site at 2 per s. Half of each session's lit trials have the site 30 to 150
degrees from the bump at the light's onset, with a random sign, and half below 30 degrees. So
every arm holds trials near the 30 degree boundary, read with error at the landing, and the
regression to the mean that admitting on the landing brings sits inside every null (D-359).

The read is a population vector, the angle of `exp(i bump) + a(t) exp(i site) + noise`, the noise's
two parts Gaussian with the root of R in radians. a(t) is the light's fluorescence at the lit site:
2 during the light, labelled, and `2 exp(-t/1.02)` after its end. A volume is unreadable at random
at the fly's share.

The arms, each run at the longer wait and at the shorter (D-362):

- full and half: each fly's k drawn as the row's 0.1559 per s, or half of it, times `exp(s z)`, z
  standard normal, s the log spread 0, 0.25 or 0.5 (D-359), the same k in the dark and after the
  push. Half strength is sensitivity, not a bar (D-364),
- the sensitivity: k of 0.75 and 1.5 times the row's at log spread 0.25, for the miss template,
- the null: k of 0, pushes that move the bump, free drift,
- the failed push (D-356): k of 0, no pull, the light's fluorescence alone, its size 2 and 1,
- the leak (D-347, D-351): the null with the read bump following the heading, the held path plus g
  times the heading averaged over 0.5 s and taken 0.5 s before, M5 v2's form, at g of 0.51 (M5
  v2's Kim 2017 median), 1.0 (`fly.compass.turning`) and -0.014 (the rehearsal's dark gain,
  D-359). The heading paths are M5 v2's bank of Kim 2017's read visual-environment flies, their
  volumes taken as 0.126 s. The steering form adds, from the light's end, turning of K sin(c less
  the bump) with K 1 radian a second (`fly.comparator`), which moves the bump through g toward c,
- the decay mismatch (D-368): the failed push at size 2, at the chosen wait only, with the true
  decay time 1.53 s and 2.04 s, 1.5 and 2 times the 1.02 s the protocol assumes, the read, the
  windows and the scoring unchanged. Run after the wait was chosen, on her ruling of 9 December.

Each dataset records both versions of the test, the engine with each fly's own k and with the
row's k, each against free drift, and the comparison of the two engines. A null fails when the
upper end of its false alarm interval is above 10%, is conservative when the interval lies wholly
below 5%, and passes otherwise (D-298, D-300).

| wait | arm | own k against free drift | row's k against free drift | own k above row's k | as a null, own and row | flies scored and admitted a fly, medians |
|---|---|---|---|---|---|---|
| 3 decay times | full_s00 | 76.6% (73.9 to 79.1) | 99.9% (99.4 to 100.0) | 0.5% |  | 10, 25 |
| 3 decay times | full_s25 | 74.5% (71.7 to 77.1) | 99.9% (99.4 to 100.0) | 2.1% |  | 10, 24 |
| 3 decay times | full_s50 | 69.9% (67.0 to 72.7) | 94.6% (93.0 to 95.8) | 12.5% |  | 9, 23 |
| 3 decay times | k150_s25 | 91.6% (89.7 to 93.2) | 100.0% (99.6 to 100.0) | 19.9% |  | 9, 20 |
| 3 decay times | k075_s25 | 52.6% (49.5 to 55.7) | 91.7% (89.8 to 93.3) | 3.3% |  | 10, 27 |
| 3 decay times | half_s00 | 23.8% (21.3 to 26.5) | 21.0% (18.6 to 23.6) | 27.4% |  | 10, 29 |
| 3 decay times | half_s25 | 23.2% (20.7 to 25.9) | 19.8% (17.4 to 22.4) | 30.0% |  | 10, 29 |
| 3 decay times | half_s50 | 29.0% (26.3 to 31.9) | 14.7% (12.6 to 17.0) | 43.6% |  | 10, 28 |
| 3 decay times | null | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 94.8% | conservative, conservative | 10, 31 |
| 3 decay times | failed_a2 | 0.6% (0.3 to 1.3) | 0.0% (0.0 to 0.4) | 98.4% | conservative, conservative | 8, 16 |
| 3 decay times | failed_a1 | 0.6% (0.3 to 1.3) | 0.0% (0.0 to 0.4) | 99.1% | conservative, conservative | 8, 16 |
| 3 decay times | leak_g051 | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 96.2% | conservative, conservative | 10, 31 |
| 3 decay times | leak_g100 | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 96.3% | conservative, conservative | 10, 31 |
| 3 decay times | leak_greh | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 96.3% | conservative, conservative | 10, 31 |
| 3 decay times | leak_g051_steer | 0.2% (0.1 to 0.7) | 0.0% (0.0 to 0.4) | 94.3% | conservative, conservative | 10, 31 |
| 3 decay times | leak_g100_steer | 0.1% (0.0 to 0.6) | 0.0% (0.0 to 0.4) | 95.0% | conservative, conservative | 10, 31 |
| 3 decay times | leak_greh_steer | 0.2% (0.1 to 0.7) | 0.0% (0.0 to 0.4) | 96.1% | conservative, conservative | 10, 31 |
| 2 decay times | full_s00 | 79.0% (76.4 to 81.4) | 100.0% (99.6 to 100.0) | 0.3% |  | 11, 39 |
| 2 decay times | full_s25 | 77.3% (74.6 to 79.8) | 100.0% (99.6 to 100.0) | 1.9% |  | 11, 38 |
| 2 decay times | full_s50 | 76.6% (73.9 to 79.1) | 99.5% (98.8 to 99.8) | 15.0% |  | 11, 37 |
| 2 decay times | k150_s25 | 92.5% (90.7 to 94.0) | 100.0% (99.6 to 100.0) | 28.7% |  | 11, 34 |
| 2 decay times | k075_s25 | 60.6% (57.5 to 63.6) | 98.4% (97.4 to 99.0) | 1.4% |  | 11, 41 |
| 2 decay times | half_s00 | 30.1% (27.3 to 33.0) | 45.3% (42.2 to 48.4) | 17.7% |  | 11, 43 |
| 2 decay times | half_s25 | 31.9% (29.1 to 34.9) | 38.9% (35.9 to 42.0) | 19.9% |  | 11, 42 |
| 2 decay times | half_s50 | 31.8% (29.0 to 34.8) | 29.4% (26.7 to 32.3) | 29.0% |  | 11, 43 |
| 2 decay times | null | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 94.1% | conservative, conservative | 11, 44 |
| 2 decay times | failed_a2 | 3.2% (2.3 to 4.5) | 0.0% (0.0 to 0.4) | 85.9% | conservative, conservative | 9, 19 |
| 2 decay times | failed_a1 | 2.6% (1.8 to 3.8) | 0.3% (0.1 to 0.9) | 89.3% | conservative, conservative | 9, 20 |
| 2 decay times | leak_g051 | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 97.2% | conservative, conservative | 11, 45 |
| 2 decay times | leak_g100 | 0.1% (0.0 to 0.6) | 0.0% (0.0 to 0.4) | 96.3% | conservative, conservative | 11, 45 |
| 2 decay times | leak_greh | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 96.2% | conservative, conservative | 11, 45 |
| 2 decay times | leak_g051_steer | 1.3% (0.8 to 2.2) | 0.0% (0.0 to 0.4) | 95.5% | conservative, conservative | 11, 45 |
| 2 decay times | leak_g100_steer | 2.3% (1.5 to 3.4) | 0.0% (0.0 to 0.4) | 93.6% | conservative, conservative | 11, 46 |
| 2 decay times | leak_greh_steer | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 96.7% | conservative, conservative | 11, 44 |
| 2 decay times | failed_a2_tau150 | 26.0% (23.4 to 28.8) | 22.4% (19.9 to 25.1) | 16.0% | fails, fails | 10, 20 |
| 2 decay times | failed_a2_tau200 | 51.7% (48.6 to 54.8) | 91.9% (90.0 to 93.4) | 0.8% | fails, fails | 10, 23 |

Reading the table. The test's power at full strength, the row's k with the fly's own sigma and R
against free drift, is 100.0%, 100.0% and 99.5% at the chosen wait over the three spreads, and the
own-k version's is 79.0%, 77.3% and 76.6%, which fixed D-363's choice. The sensitivity (D-364)
before the admission rule, kept as history, the numbers under the rule being in the choice section:
at the chosen wait the row's version finds a k of 0.75 times the row's, a return of 0.09 of the push
over T, in 98.4% of datasets, and half the row's k, a return of 0.06, in 45.3%, 38.9% and 29.4% over
the spreads, so returns below about 0.07 of the push are missed more often than found. At 1.5 times
the row's k, which is near the dark k the visual-environment flies gave (below), both versions pass,
100.0% and 92.5%.

Every null run before the wait was chosen passes at both waits, all conservative: free drift 0.0%,
the failed push 3.2% and 2.6%
at the chosen wait (0.6% at the longer), the leak at g 0.51, 1.0 and the rehearsal's -0.014 from
0.0% to 0.1%, and the steering leak 1.3%, 2.3% and 0.0% at the chosen wait (0.2%, 0.1% and 0.2% at
the longer). The row's version gives 0.0% to 0.3% on every null. Before the correction's form was
changed, the steering leak failed at both waits (own k 18.4% and 34.8% at g 0.51, the row's k
34.6% and 84.7%, the latter being a read bump carried to c by the fly's steering while nothing held
it), and those records were replaced by the runs at a2cd330 above. The null twin's regression to
the mean is inside every null, as D-359 asked.

The decay mismatch arms, run after the choice on her ruling of 9 December (D-368) at 36531b8 with
a clean tree, fail. With the true decay 1.5 times the protocol's, the failed push gives 26.0%
false alarms with the own-k engine and 22.4% with the row's, and with it 2 times the protocol's,
51.7% and 91.9%, every interval's upper end above 10%. The fitted dark k in these arms is 0, as in
the failed push at 1.02 s, so the own-k engine's false alarms come from the read and not from the
fit, and the row's engine, which predicts a return of 0.118 whatever the fit says, is the more
exposed. The measured return in these arms, 0.095 and 0.14 of the push, brackets the row's 0.118.
These are the only nulls in the table that fail, and they fail at the wait the protocol chose.

The own-k engine beats the row's k in summed scores in 0.3% to 1.9% of full-strength datasets at
log spreads 0 and 0.25, and 15.0% at 0.5, because a k fitted on 90 s of darkness is noisier than
the row's k when the row's k is right. That comparison is reported beside the test and is not a
condition (D-364). In the failed-push and leak nulls the fitted k is near 0 and the comparison
favours the own-k engine, as it should when nothing holds.

The twins' scored flies are a median of 11 at the chosen wait with 37 to 45 admitted trials a fly,
and 9 to 10 with 23 to 31 at the longer. The fitted k over the full-strength twins is a median of
0.136 (5% to 95%: 0 to 0.37) against the planted 0.156.

## The admission rule on the light's fall at the pre-push place (D-369, item two)

Her ruling after the decay mismatch asks for a new admission rule at each wait, its share proposed
from twins, every null and the power at full strength run on it, and what it could bias stated. This
section holds the rule, the twin read it needs, the sweep that proposes the share and the biases.
The 1,000-dataset runs of every arm on it, and of the longer wait against the mismatch, are in the
choice section below. The share, proposed here from the sweep, was accepted by D-370 before those
arms ran, and the design is chosen by D-369's rule with D-370's order, not here.

The rule. A trial is admitted only when the fluorescence at the pre-push place in the landing
window has fallen below a set share of its pre-light level. The pre-push place is c, the wedge of
the 16 whose centre is nearest c. Its fluorescence is that wedge's raw value less the volume's
minimum over the 16, as the authors' phase takes the wedges. The pre-light level is its mean over
the second before the light, the landing level its mean over the landing window, and the fall is
the second over the first (`fly_prediction.wedge_fall`). The trial is admitted when the fall is
below the share, with the other conditions unchanged (`trial_quantity` with `img` and
`fall_share`). The rule reads the trial's own wedges and fits nothing, so it needs no fit on lit
trials before the freeze, which D-369's rule for choosing prefers. The idea: a push that moved the
bump empties the pre-push place, a failed push leaves it full, and the light's fluorescence at the
site, whatever its decay, does not fill the pre-push place 30 degrees or more away.

The twin read. The vector read above has no wedges, so the rule's arms read the ring at the wedge
level: each volume's 16 wedges are the bump's von Mises curve `exp(kappa (cos(angle less bump)
less 1))` of height 1, the light's of height a(t) at the site, and Gaussian wedge noise, and the
phase is the authors' population vector of those wedges (`scout_kim2017_step4.pva`), unreadable at
random at the fly's share as before. kappa is 1.779, the median over D-273's 21 read power flies
before their first light (`fly_prediction_bump_profile.py`, `bump_profile.json.gz`, range 1.32 to
2.55, a half width of 52 degrees), exploratory and on flies already read. The wedge noise is set
per fly so that a still bump's phase has the fly's read error R. The noise this gives, 0.11 of the
bump's height at an R of 26, sits in the read flies' own range, 0.08 to 0.17 with a median of
0.12, measured beside kappa. Run without the rule, the wedge read gives back the vector read's
numbers at 200 datasets: the failed push at twice the decay 58.0% and 92.0% at the chosen wait
against 51.7% and 91.9%, the power at full strength 77.0% and 100.0% against 79.0% and 100.0%. At
the longer wait the same arm gives 3.0% (1.4 to 6.4) and 0.5% (0.1 to 2.8), a pass, which the
1,000-dataset run is to confirm.

The sweep, 200-dataset trial runs, seed as the arm's, records
`twin_{arm}_share{share}_trial.json.gz` at b910835. The chosen wait:

| share | failed push at 2 times decay, own and row | power at full strength, own and row | admitted a fly, turned away by the rule | flies scored | free drift, own and row |
|---|---|---|---|---|---|
| 0.3 | 0.0%, 0.0% | 1.0%, 2.0% | 5, 34 | 2 | |
| 0.4 | 0.0%, 0.0% | 61.5%, 84.5% | 10, 29 | 6 | |
| 0.5 | 0.0%, 0.0% | 79.5%, 100.0% | 15, 23 | 9 | |
| 0.6 | 0.0%, 0.0% | 79.0%, 100.0% | 20, 18 | 10 | 0.0%, 0.0% |
| 0.7 | 0.0%, 0.0% | 78.0%, 100.0% | 25, 13 | 10 | 0.0%, 0.0% |
| 0.8 | 0.5%, 0.5% | 75.5%, 100.0% | 29, 9 | 11 | 0.0%, 0.0% |
| none, wedge read | 58.0%, 92.0% | 77.0%, 100.0% | 38.5, 0 | 11 | |

The longer wait: the failed push at 2 times decay 0.0% at every share from 0.3 to 0.8, the power at
full strength 0.0%, 0.0%, 44.5%, 98.0%, 100.0% for the row's k at 0.3 to 0.7 with 2 to 16 trials
admitted a fly and 0 to 9 flies scored, free drift 0.0% at 0.6 to 0.8. The bump has given back
about 40% of the push by that landing, so the pre-push place has filled again and the rule turns
away more there.

The proposal: a share of 0.7. It is the largest share at which the failed push at twice the decay
admits almost nothing, a median of 4 trials a fly and 1 fly scored at the chosen wait, with 0.0%
false alarms at both waits (0.0% as well for the failed push at the assumed decay, 7 trials a fly
admitted). At 0.8 the trials that slip through carry the mimicry whole, their measured return
0.114 against the row's 0.118, 3 flies scored, and the false alarm is no longer 0. A larger share
admits more real pushes, 25 a fly against 20 at 0.6, and selects less on noise, and the power at
full strength is the same from 0.5 to 0.8. A failed push's fall sits near 1 with a spread from the
wedge noise of about 0.1 over the landing window's four volumes, so 0.7 is about three spreads
below it. The share and this reasoning were fixed before any 1,000-dataset arm was run, and she
accepted the share on 9 December (D-370).

What the rule could bias. First, the admitted pushes are larger: the fall for a push of d degrees
is near `exp(kappa (cos d less 1))` plus the noise floor, about 0.8 at 30 degrees and 0.55 at 60,
so the rule turns away most pushes below about 45 degrees and the admitted band is in effect 45
to 150 degrees rather than 30 to 150. The engine predicts each trial from its own push, so the test
is not biased by this, and the return as a share of the push is the same quantity, but it is
measured on larger pushes and the admitted trials fall from 38 to 25 a fly. Second, regression to
the mean in the amplitude: selecting trials whose wedge at c is low in the landing window selects
volumes where that wedge's noise happened low, which also pushes the population vector away from
c, so the landing reads farther from c than the bump is, and at the later read the wedge's noise
has regressed, the vector reads nearer c, and a movement toward c appears that the bump did not
make. The wedge twin holds this, since one noise feeds both the fall and the phase, and the free
drift null under the rule gives 0.0% at shares 0.6 to 0.8 at both waits with a measured return of
-0.009, so at the read flies' noise the bias is below what 200 datasets detect. The 1,000-dataset
null and the leak arms are the check at the chosen share. Third, flies with a dim or wide bump
have a noisier fall and lose more trials, and the failed-push arms show the rule leaving 0 to 1
fly scored where nothing moved, which is the rule working. Fourth, if the light's fluorescence
spreads to the wedge at c, as the twin's light curve does for a site 30 to 45 degrees away, the
fall rises and the trial is turned away, which errs toward fewer admissions and not toward a
false return. The light's spread on the real ring is not known from the twins.

## The choice among designs (D-369, D-370)

The 40 arms of item two were run at 1,000 datasets each at 3c04b6d with a clean tree, 36 of them
on 9 December and the last 4 wedge baselines on 11 December, after the Mac slept through the
night of the 9th with two batches open. Each arm's record is `twin_{arm}.json.gz`. The table
gives both versions of the test and the comparison, the verdict as a null under D-298 and D-300,
and the medians of flies scored, trials admitted a fly and trials the rule alone turned away.

| wait | read | arm | own k against free drift | row's k against free drift | own k above row's k | as a null, own and row | flies, admitted, turned away |
|---|---|---|---|---|---|---|---|
| 3 decay times | vector read | failed_a2_tau150 | 0.3% (0.1 to 0.9) | 0.0% (0.0 to 0.4) | 99.4% | conservative, conservative | 8, 15, 0 |
| 3 decay times | vector read | failed_a2_tau200 | 2.8% (1.9 to 4.0) | 0.2% (0.1 to 0.7) | 86.9% | conservative, conservative | 8, 16, 0 |
| 3 decay times | wedge read | null | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 93.6% | conservative, conservative | 10, 31, 0 |
| 3 decay times | wedge read | failed_a2 | 0.6% (0.3 to 1.3) | 0.0% (0.0 to 0.4) | 98.7% | conservative, conservative | 8, 16, 0 |
| 3 decay times | wedge read | failed_a2_tau150 | 0.4% (0.2 to 1.0) | 0.0% (0.0 to 0.4) | 98.8% | conservative, conservative | 8, 15, 0 |
| 3 decay times | wedge read | failed_a2_tau200 | 3.6% (2.6 to 4.9) | 0.1% (0.0 to 0.6) | 87.5% | conservative, conservative | 8, 16, 0 |
| 3 decay times | wedge read | full_s00 | 73.6% (70.8 to 76.2) | 100.0% (99.6 to 100.0) | 0.5% |  | 10, 25, 0 |
| 2 decay times | wedge read | null | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 94.5% | conservative, conservative | 11, 45, 0 |
| 2 decay times | wedge read | failed_a2 | 2.2% (1.5 to 3.3) | 0.5% (0.2 to 1.2) | 85.5% | conservative, conservative | 9, 19, 0 |
| 2 decay times | wedge read | failed_a2_tau150 | 21.3% (18.9 to 23.9) | 20.3% (17.9 to 22.9) | 18.1% | fails, fails | 10, 20, 0 |
| 2 decay times | wedge read | failed_a2_tau200 | 54.2% (51.1 to 57.3) | 91.9% (90.0 to 93.4) | 0.4% | fails, fails | 10, 24, 0 |
| 2 decay times | wedge read | full_s00 | 77.9% (75.2 to 80.4) | 100.0% (99.6 to 100.0) | 0.1% |  | 11, 39, 0 |
| 3 decay times | wedge read, rule 0.7 | null | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 94.7% | conservative, conservative | 10, 24, 7 |
| 3 decay times | wedge read, rule 0.7 | failed_a2 | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 99.4% | conservative, conservative | 4, 7, 8 |
| 3 decay times | wedge read, rule 0.7 | failed_a1 | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 99.3% | conservative, conservative | 5, 8, 8 |
| 3 decay times | wedge read, rule 0.7 | failed_a2_tau150 | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 98.4% | conservative, conservative | 3, 6, 9 |
| 3 decay times | wedge read, rule 0.7 | failed_a2_tau200 | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 94.6% | conservative, conservative | 2, 4, 11 |
| 3 decay times | wedge read, rule 0.7 | leak_g051 | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 96.3% | conservative, conservative | 10, 23, 8 |
| 3 decay times | wedge read, rule 0.7 | leak_g100 | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 96.2% | conservative, conservative | 10, 21, 9 |
| 3 decay times | wedge read, rule 0.7 | leak_g051_steer | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 96.7% | conservative, conservative | 7, 12, 19 |
| 3 decay times | wedge read, rule 0.7 | leak_g100_steer | 0.2% (0.1 to 0.7) | 0.0% (0.0 to 0.4) | 96.4% | conservative, conservative | 9, 17, 14 |
| 3 decay times | wedge read, rule 0.7 | leak_greh | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 96.8% | conservative, conservative | 10, 24, 7 |
| 3 decay times | wedge read, rule 0.7 | leak_greh_steer | 0.1% (0.0 to 0.6) | 0.0% (0.0 to 0.4) | 96.1% | conservative, conservative | 10, 24, 7 |
| 3 decay times | wedge read, rule 0.7 | full_s00 | 72.9% (70.1 to 75.6) | 99.8% (99.3 to 99.9) | 0.7% |  | 9, 16, 9 |
| 3 decay times | wedge read, rule 0.7 | full_s25 | 66.1% (63.1 to 69.0) | 98.3% (97.3 to 98.9) | 2.8% |  | 8, 16, 8 |
| 3 decay times | wedge read, rule 0.7 | full_s50 | 55.2% (52.1 to 58.3) | 79.0% (76.4 to 81.4) | 11.9% |  | 8, 15, 8 |
| 2 decay times | wedge read, rule 0.7 | null | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 95.5% | conservative, conservative | 11, 32, 12 |
| 2 decay times | wedge read, rule 0.7 | failed_a2 | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 99.1% | conservative, conservative | 4, 7, 12 |
| 2 decay times | wedge read, rule 0.7 | failed_a1 | 0.1% (0.0 to 0.6) | 0.0% (0.0 to 0.4) | 98.4% | conservative, conservative | 5, 8, 11 |
| 2 decay times | wedge read, rule 0.7 | failed_a2_tau150 | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 89.4% | conservative, conservative | 2, 5, 15 |
| 2 decay times | wedge read, rule 0.7 | failed_a2_tau200 | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 62.7% | conservative, conservative | 1, 4, 20 |
| 2 decay times | wedge read, rule 0.7 | leak_g051 | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 97.0% | conservative, conservative | 11, 31, 14 |
| 2 decay times | wedge read, rule 0.7 | leak_g100 | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 96.7% | conservative, conservative | 11, 29, 16 |
| 2 decay times | wedge read, rule 0.7 | leak_g051_steer | 0.3% (0.1 to 0.9) | 0.0% (0.0 to 0.4) | 95.5% | conservative, conservative | 10, 20, 25 |
| 2 decay times | wedge read, rule 0.7 | leak_g100_steer | 0.7% (0.3 to 1.4) | 0.0% (0.0 to 0.4) | 94.9% | conservative, conservative | 10, 22, 23 |
| 2 decay times | wedge read, rule 0.7 | leak_greh | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 96.2% | conservative, conservative | 11, 31, 12 |
| 2 decay times | wedge read, rule 0.7 | leak_greh_steer | 0.0% (0.0 to 0.4) | 0.0% (0.0 to 0.4) | 97.0% | conservative, conservative | 11, 32, 12 |
| 2 decay times | wedge read, rule 0.7 | full_s00 | 74.5% (71.7 to 77.1) | 100.0% (99.6 to 100.0) | 0.3% |  | 10, 25, 14 |
| 2 decay times | wedge read, rule 0.7 | full_s25 | 75.5% (72.7 to 78.1) | 99.9% (99.4 to 100.0) | 2.5% |  | 10, 24, 14 |
| 2 decay times | wedge read, rule 0.7 | full_s50 | 69.5% (66.6 to 72.3) | 97.7% (96.6 to 98.5) | 13.8% |  | 10, 23, 14 |

Eligibility under D-369, a design being eligible only when every null passes, both mismatch arms
included, and the registered version reaches 80% at full strength:

- The chosen wait alone, the design the protocol held before: not eligible. The failed push at
  1.5 and 2 times the decay fails there (26.0% and 51.7% own k, 22.4% and 91.9% the row's, the
  twin table above).
- The admission rule at the chosen wait: eligible. Every null is conservative, the largest 0.7%
  (the steering leak at g 1.0, own k) and 0.0% for the row's k on all eleven. At full strength the
  row's k reaches 100.0%, 99.9% and 97.7% over the three spreads, and the own-k version 74.5%,
  75.5% and 69.5%, under the bar, so by D-363's order the registered version is the row's k with
  each fly's own sigma and R against free drift, and the own-k version is reported beside.
- The admission rule at the longer wait: eligible. Every null conservative, the largest 0.2%. The
  row's k reaches 99.8%, 98.3% and 79.0%, the own-k version 72.9%, 66.1% and 55.2%.
- The longer wait alone, the vector read: eligible. The two mismatch arms pass, 0.3% and 2.8% (1.9
  to 4.0) for own k, 0.0% and 0.2% for the row's, conservative, beside its earlier nulls which all
  passed, and the row's k reaches 99.9% at full strength (the twin table above).

The choice, by D-370's order among eligible designs: the admission rule at the chosen wait. The
protocol therefore reads the landing from 2.14 s to 2.64 s after the light's end and the later
read from 2.85 s to 3.55 s, as D-362 chose, and admits a trial only when its push is 30 to 150
degrees, each window has a readable volume, and the fluorescence at the pre-push place in the
landing window has fallen below 0.7 of its pre-light level. The registered test is the row's k
against free drift, power 100.0% at full strength and no spread, the own-k version beside at
74.5%. Under this design the twins score a median of 10 of the 11 flies with 25 admitted trials a
fly, against 11 and 39 without the rule, and the rule turns away a median of 14 trials a fly.

The wedge read without the rule, run as the baseline, gives back the vector read's numbers at 1,000
datasets: at the chosen wait the failed push at 1.5 and 2 times decay 21.3% and 54.2% (own k) and
20.3% and 91.9% (the row's) against 26.0%, 51.7%, 22.4% and 91.9%, and full strength 77.9% and
100.0% against 79.0% and 100.0%. At the longer wait the wedge read gives the failed push at 1.5 and
2 times decay 0.4% and 3.6% (own k) and 0.0% and 0.1% (the row's), beside the vector read's 0.3% and
2.8%, 0.0% and 0.2%, and full strength 73.6% and 100.0% against 76.6% and 99.9%.

The sensitivity under the chosen design (D-364), run after the choice so that the miss template
speaks of the design in force: the row's version finds a k of 0.75 times the row's, a return of 0.09
of the push over T, in 95.8% (94.4 to 96.9) of datasets, against 98.4% without the rule, and half
the row's k, a return of 0.06, in 26.0%, 23.9% and 20.5% over the three spreads, against 45.3%,
38.9% and 29.4% without it. The own-k version finds 0.75 of the row's k in 54.7% and half of it in
25.6%, 26.4% and 29.6%. At 1.5 times the row's k both versions pass, 100.0% and 90.4%, against
100.0% and 92.5% without the rule. The rule turns away the trials whose bump sat still, which under
a small k are many of the ones a weak return would have been read from, so a return below about 0.07
of the push over T is now missed more often than found. The miss template below carries these
numbers. The records are `twin_w2_fall_half_s00.json.gz`, `_s25`, `_s50`,
`twin_w2_fall_k075_s25.json.gz` and `twin_w2_fall_k150_s25.json.gz`.

What the rule costs and what it buys, as the arms show it. Costs: 14 of 39 trials a fly turned
away, one fly in eleven falling under 10 admitted trials, and the own-k version's power down from
79.0% to 74.5%. Buys: a failed push, at any decay time the twins planted, no longer reads as a
return, 0.0% at 1, 1.5 and 2 times the assumed decay against 3.2%, 26.0% and 51.7% without the
rule, and the free drift and leak nulls stay where they were.

## The rehearsal (D-358)

Run at a2cd330 with a clean tree, `scripts/bio/fly_prediction_rehearsal.py`, record
`reports/bio/fly_prediction/rehearsal.json.gz`, on D-273's 21 read two-site and three-site power
flies, exploratory and in-sample for the landscape row's k, under her word to read them again. None
of the 11 flies was opened.

No read powerbox fly has the 11 flies' layout, so the whole protocol could not be run on any of
them. The two-site and three-site power sessions are each one continuous recording of about an
hour with no dark trial, the first light 11 s to 37 s in, and their behaviour channels are kept only
inside each light's record, from about 1.5 s before its first window to about 3.6 s after its end.
Each light has two windows, of about 3.9 s and 3.2 s, and the next light starts 6.2 s or more after
a light's end. The bump shifting sessions are trials of 6.5 s with no dark trial, too short for the
protocol's wait and later read, and the control sessions have no push. So the rehearsal departs
from the protocol where these files force it:

- the dark trial's place is taken by the imaging before the first light, read from the recording's
  start, where sigma, R and k are fitted,
- g, the closed-loop check and the bar check are read on each record's 1.5 s before its light,
- the lit trials are read on the raw phase, g reported and not applied, since the heading is not
  kept at the later read,
- a light runs from its first window's onset to its second window's end.

The layout: 21 flies, 15 to 122 lights a fly, the stand-in for the dark trial 8 to 33 s long with
26% to 95% of its volumes unreadable. Both instrument checks pass on every fly: no bar in any
volume before a light, and the heading's change against L_R at r of -0.50 to -0.99. The flying
share by D-273's screen is 0.49 to 1.00 a fly (median 0.96), by the authors' 0.43 to 1.00.

The dark fit on 8 to 33 s: seven flies cannot be fitted (sigma undefined on their stand-in), and on
the other 14 k is 0 in eight, 0.01 to 0.16 in four, and 0.87 and 2.0 (the bound) in two, every
interval running from about 0 to 0.5 or more. The dark turning gain g, in the lagged form, is a
median of -0.014 (range -0.34 to 0.07). So the stand-in cannot test the dark fit, which is what the
11 flies' 90 s trial is for, and the dark holding section below takes that question to flies with
dark trials.

The lit trials, 1,449 in all, 462 admitted. The landing read during the light against after it, 900
trials with both: the push is a median of 60 degrees during the light and 42 degrees after it, a
median ratio of 0.87, and 66% of trials sit in 30 to 150 degrees during the light against 54% after.
So about a seventh of the read push during the light is the light's own fluorescence, as D-356 held.
The return of the admitted trials against time after the light's end, median share of the push given
back relative to the landing, with the trials that have a later window before the next light: 0.02
at 3.65 to 4.15 s (406 trials), 0.05 at 4.15 to 4.65, 0.11 at 4.65 to 5.15, 0.17 at 5.15 to 5.65
(410), 0.19 at 5.65 to 6.15, 0.23 at 6.15 to 6.65 (400), then 0.15 to 0.25 on the fewer trials left
before the next light (76 to 240). The first design's window, 4.35 to 5.35 s, lands on about 0.11,
against the landscape row's 0.20 there, and the chosen window, 2.85 to 3.55 s, has no comparable
point on these flies, since their landing is read 2.14 s after their light's end and this curve is
read relative to the first design's landing. Against laser power, the median return: two-site low
0.42 (35 trials), middle 0.01 (39), high 0.18 (99), three-site low 0.08 (96), middle -0.02 (69),
high 0.07 (124).

The test, read at the first design's window since these files' lights were timed for it, with each
fitted fly's own numbers: 12 flies scored, mean D -0.65, p 0.69. With the row's k, mean D -0.48, p
0.93. On flying trials only, 10 flies, p 0.88 and p 0.99. Neither version passes here, and the
rehearsal cannot say whether the protocol's dark fit would, since the stand-in has no dark trial.
What it did show: the code runs end to end on real files of this family, the checks and the landing
behave as the protocol says, and the return in the first design's window is about half the row's on
these flies, a size the twins at half strength cover.

### The rehearsal flies by their decay time (D-369)

On her ruling after the decay mismatch report, the rehearsal was run again at the chosen wait
(`rehearsal_chosen.json.gz`, d9e8801, the same flies, fits and checks, only the windows changed)
and joined per fly with the decay record and the run at the longer wait by
`scripts/bio/fly_prediction_rehearsal_by_decay.py`, record `rehearsal_by_decay.json.gz`.
Exploratory and in-sample for the row's k. The measured return is the mean over a fly's admitted
trials of the movement toward c over the push, taken from the trials for every fly with an
admitted trial, whether or not its dark fit held. D is the row's-k engine's score less free
drift's, for flies with 10 admitted trials and a dark fit. The flies are ordered by decay time.

| fly | protocol | decay s | k dark | admitted chosen, longer | return chosen | return longer | D row chosen | D row longer |
|---|---|---|---|---|---|---|---|---|
| 20160815d | two-site power | 0.67 |  | 1, 1 | 2.302 | 1.104 |  |  |
| 20160822e | two-site power | 0.72 | 0.000 | 11, 10 | 0.219 | 0.355 | 0.070 | -2.339 |
| 20160815c | two-site power | 0.80 |  | 15, 15 | 0.188 | 0.848 |  |  |
| 20160816b | two-site power | 0.85 |  | 1, 1 | 0.261 | -0.842 |  |  |
| 20160822d | two-site power | 0.88 |  | 55, 55 | 0.172 | 0.147 |  |  |
| 20160815b | two-site power | 0.90 |  | 9, 9 | 0.175 | 0.185 |  |  |
| 20160822c2 | two-site power | 0.93 | 0.000 | 8, 8 | 0.157 | 0.024 |  |  |
| 20160816c | two-site power | 0.94 | 2.000 | 11, 4 | 0.263 | 0.071 | -0.025 |  |
| 20160815a | two-site power | 0.96 | 0.000 | 42, 40 | 0.013 | -0.031 | -0.019 | -0.541 |
| 20160713b | three-site power | 0.96 | 0.086 | 8, 7 | 0.018 | 0.308 |  |  |
| 20160713d | three-site power | 1.02 | 0.163 | 56, 41 | 0.008 | 0.131 | -0.047 | -0.074 |
| 20160713a | three-site power | 1.05 | 0.000 | 29, 29 | 0.002 | 0.185 | -0.186 | 0.211 |
| 20160715c | three-site power | 1.06 | 0.000 | 38, 41 | 0.121 | -0.027 | 0.040 | -0.075 |
| 20160712c | three-site power | 1.13 | 0.000 | 29, 24 | -0.021 | 0.075 | -0.368 | -2.388 |
| 20160715b | three-site power | 1.15 | 0.865 | 37, 24 | 0.009 | -0.039 | -0.130 | -0.401 |
| 20160713c | three-site power | 1.18 | 0.008 | 17, 21 | -0.051 | -0.218 | -0.217 | -0.706 |
| 20160712b | three-site power | 1.27 | 0.089 | 46, 43 | 0.087 | 0.461 | 0.050 | 0.032 |
| 20160715a | three-site power | 1.35 | 0.000 | 36, 34 | 0.040 | -0.153 | 0.033 | -0.232 |
| 20160713e | three-site power | 1.64 | 0.000 | 22, 25 | -0.029 | 0.022 | -0.090 | -0.449 |
| 20160822a | two-site power | 1.66 | 0.103 | 28, 27 | 0.117 | 0.658 | -0.526 | 1.224 |
| 20160816a | two-site power | 1.88 |  | 5, 3 | 0.340 | 0.469 |  |  |

Across flies with 10 admitted trials or more, the protocol's scoring rule, the intervals from
2,000 resamples of flies:

| wait | flies | rank correlation, decay time against return | median return over flies | median over trials | the row's return over T | row's-k test against free drift |
|---|---|---|---|---|---|---|
| chosen, T 0.81 s | 15 | -0.55 (-0.85 to 0.08) | 0.040 (0.002 to 0.121) | 0.036 over 504 trials | 0.118 | 13 flies, mean D -0.11, p 0.98, no |
| longer, T 1.45 s | 14 | -0.27 (-0.86 to 0.40) | 0.103 (-0.031 to 0.296) | 0.112 over 462 trials | 0.202 | 12 flies, mean D -0.48, p 0.93, no |

The return against laser power, in the thirds D-273 set (two-site power at settings 6 and 8,
three-site power at 7.8 and 10), the median over admitted trials with the trial count:

| wait | two-site power, low, middle, high | three-site power, low, middle, high |
|---|---|---|
| chosen | 0.076 (38), 0.058 (60), 0.110 (88) | 0.067 (105), -0.028 (73), 0.010 (140) |
| longer | 0.420 (35), 0.012 (39), 0.178 (99) | 0.083 (96), -0.018 (69), 0.066 (124) |

Reading. At the chosen wait the measured return is about a third of the row's: 0.040 over flies
and 0.036 over trials against 0.118, the interval over flies reaching 0.121 at its top. At the
longer wait it is about half: 0.103 and 0.112 against 0.202. The row's-k engine does not beat
free drift on these flies at either wait. The rank correlation between a fly's decay time and its
return is negative at both waits, the flies with the slower decay giving the smaller return, with
intervals that reach past 0, so a slower decay reading as a larger return, the mismatch twins'
mechanism, is not what these flies show. The return does not rise with laser power in either
protocol. The 6 flies without a dark fit are in the return columns and not in D. These flies are
not the 11 and differ from them in layout (above), and the row's k was fitted on figure 5's share
decay, which these flies' lit trials fed, so the comparison is in-sample for the row and
exploratory. Under item four of D-369, the measured return in the chosen window is well below the
row's, and the row's remeasurement on the read flies is hers to rule on before the 11 are opened.

## Dark holding on flies already read (D-365)

Exploratory. `scripts/bio/fly_prediction_dark_holding.py`, run at a2cd330 with a clean tree,
record `reports/bio/fly_prediction/dark_holding.json.gz`. The read power flies have no dark trial.
Two sets of flies already read do: Kim 2017's 10 visual-environment flies, whose 10 dark trials of
15 s each D-273 read for its read noise, and Kim 2019's 54 CsChrimson-experiment flies, whose dark
trials of 10 s or more D-274 read for the same. Kim 2019's partial-mapping dark trials, about 3 s,
and Kim 2017's bump-shifting and control trials, 6.5 s, are too short. Nothing on the measure,
prediction, M5 or K lists was opened, and none of the 11 flies.

Each dark trial is read from its start, the engine's anchor, as the protocol reads the 11 flies'
dark trial, with the heading at each volume. Per fly, the protocol's own fit, g, sigma, R and k
pooled over its dark trials, and k's interval, the 2.5% and 97.5% points of k refitted on 200 draws
of the engine at the fly's fitted numbers on its own trials' lengths and readable volumes. Beside
it, the root mean square distance of the corrected read from its place in the trial's first 0.5 s,
at 2, 5, 10 and 14 s, against free drift's root of `sigma^2 t + 2R` and the fitted engine's.

Kim 2017, 10 flies, the same line and rig as the 11 flies, read a month after them: every fly is
fitted, k a median of 0.23 per s (quartiles 0.17 to 0.37, range 0.04 to 0.54), 8 of 10 intervals
above 0 and 8 of 10 holding the landscape row's 0.16. The read spreads from its start to a median
of 14 degrees at 2 s and 19 degrees at 14 s, against free drift's 19 and 50 and the fitted engine's
14 and 17. One fly in ten spreads past free drift at 14 s. The dark turning gain g is a median of
0.005 in size (range -0.031 to 0.010), and k on the raw read, g not applied, is a median of 0.23.
Their dark trials have a median unreadable share of 0.17 and a median R of 0.4 square degrees.

Kim 2019, 54 flies in six groups, 53 fitted: k a median of 0 (quartiles 0 to 0.03), 36 fitted at
exactly 0, 4 intervals above 0. The read spreads to a median of 36 degrees at 2 s and 77 degrees at
14 s, past free drift's 20 and 47 in 46 of 53 flies and 43 of 52. So in these flies the bump is not
held in darkness, and it moves further over seconds than its own volume-to-volume sigma gives, which
is directed movement, not a basin. Their dark trials are read worse, a median unreadable share of
0.53 and R of 26 square degrees, but the intervals' upper ends, 0.14 to 0.6, hold the row's k in 49
of 53 flies, so the reading could have found a k of the row's size and did not. The one group of Kim
2019 in the 11 flies' line, the experimental group ss96x3, has 6 of 8 at k 0.

So the bump is held in darkness in Kim 2017's flies at about the rate the landscape row gives, and
the holding is not a property of every compass preparation. The 11 flies are Kim 2017's. Their dark
k, a median of 0.23, is above the landscape row's 0.16 the registered test uses, and each of the 11
flies' own k is reported beside the test.

## Rows 1 and 5, measured after the freeze

Registered as measurements on the same flies, with no pass rule and no hit or miss, taken only after
the prediction's freeze and from the same opened files. Each gets its precision target and twins
after her ruling on their quantities.

- Row 1, resting places, on the two-sites sessions: each site's ROI as the authors' code finds it,
  the largest mean on the stimulation lines during the light, placed on the ring as D-273's reader
  places a light's site, and each trial's landing's distance from each site, in degrees, the landing
  read after the light as above. The quantity per fly is the share of landings within 30 degrees of
  either site, the median over flies with an interval from resampling flies.
- Row 5, the direct push, on the dose-response sessions: per fly, the fluorescence at the lit ROI
  during the light against the laser power of the varied entry, `TP_info.powerBox(2).powers` as the
  authors' code reads it, and the power at half the fly's largest response, in mW, the median over
  flies with an interval from resampling flies. If the files do not give each trial's power, row 5
  is reported as not measurable on these files, and no power is inferred from the trials' order.

## Report templates, written before scoring

A hit. On Kim 2017's 11 unseen flies, of which N were scored, the engine with the landscape row's
basin, k 0.1559 per s, and each fly's own sigma and R read from its dark trial, predicted the
bump's movement in the 0.81 s after the landing better than free drift, the mean per-fly log score
gain X (sign-flip p Y over Z flips). The return measured over 0.81 s was X of the push (interval X
to Y over flies) against the row's 0.12. Beside it, described only: each fly's own dark k, a
median of X per s (range X to Y), the engine with those k against free drift (mean gain X, p Y),
and the two engines' summed scores, X against Y. The fly's turning moved the bump with a median g
of X in darkness, removed from the read, and the failed-push null and the leak twin passed before
the tag. These flies' trial counts were seen at admission.

A miss. On the same flies, the engine with the landscape row's basin and each fly's own sigma and R
did not beat free drift (mean gain X, p Y). The return measured over 0.81 s was X of the push
(interval X to Y) against the row's 0.12. The twins give the size of return the test would have
missed: it found the row's return of 0.12 in 100% of datasets, a return of 0.09 (0.75 of the row's
k) in 96%, and a return of 0.06 (half the row's k) in 20% to 26%, so a return below about 0.07 of
the push over 0.81 s would have been missed more often than found (the sensitivity under the
admission rule, in the choice section). The row's k, 0.1559 per s, was fitted on D-273's
figure 5, the decay of the mean share at the lit site from the light's end, a stretch this protocol
leaves out of its read as carrying the light's own fluorescence. A miss is therefore also consistent
with the row's k reflecting that fluorescence's decay rather than a return of the bump, and in that
case fly row 1 of `docs/bio/engine_predictions.md`, which reproduces figure 5's decay, is flagged
and reported as such (D-368). Beside it, described only: each fly's own dark k and the own-k
engine's result. The result stands as a miss, joins the misses table, and the flies are not used
again (D-334, D-360).

Each carries the per-fly table (scored trials, sigma, R, k, g, the flying shares, each model's
score, the predicted and measured return), the flying-only result beside, and two figures, the
predicted against the measured return per fly and the per-fly D against its sign-flip null,
committed only after her "figures seen" (D-37).

## Order from here

1. Done on 11 December (the choice section): the 40 arms at 1,000 datasets, the choice by D-369's
   rule with D-370's order, the admission rule at the chosen wait, the run stage's admission with
   its test, and the sensitivity under the chosen design. The work stops here, as D-370 says.
2. Her ruling under item four of D-369 on measuring the row again on the read flies.
3. Her word on #249 under L-04, then the tag `prereg-bio-fly-prediction-v1` on the merge commit, a
   D-row recording it.
4. On her "score": the fit stage, the freeze logged, then the lit trials, the score, then rows 1
   and 5 with their twins. Under a miss, fly row 1 is flagged as the miss template says (D-368).

## Notes for her, made by rule and open to her reversal

These are the places where a rule of hers decided something close, or where a finding may change
her mind. Each stands as written unless she says otherwise.

1. The own-k version missed the 80% bar by one point at the chosen wait (79.0%, interval 76.4 to
   81.4, spanning 80%), and D-363's order, fixed in advance, was applied as written, so the row's
   k is registered (D-368). If she would rather test each fly's own k at that power, the code
   records both versions in the same run and the templates are written for either.
2. The chosen wait leaves 12% of the light's fluorescence at the landing, against 5% at the longer
   wait. The failed-push null passes, conservative, so the protocol takes it by D-362.
3. The correction's form was changed on twins after the steering leak failed. It is M5 v2's form,
   not a new one, and the dark gain on real flies is near 0 in either form.
4. The dark holding finding: Kim 2017's flies hold in darkness and Kim 2019's do not. It is
   exploratory and on flies already read, and it bears on the next engine's compass more than on
   this protocol.
5. The rehearsal could not test the dark fit, since no read powerbox fly has a dark trial. The fit
   stage's readers were run on a control session of the same file family instead.
6. The 11 flies are opened only on her "score", and #249 is merged only on her word, under L-04.
7. The decay mismatch nulls she asked for (D-368) fail at the chosen wait: 26% and 22% false
   alarms with the true decay 1.5 times the assumed 1.02 s, own k and the row's, and 52% and 92%
   at 2 times it. D-362's rule took the shorter wait on nulls that all passed, and these two were
   run after that choice. The choice is not changed here. Three ways are open to her, each a design
   change that waits on her word: the longer wait run against the same mismatch, which leaves 13%
   and 21% of the light at its landing against the shorter wait's 25% and 35%, so it may pass the
   1.5 times arm and is unlikely to pass the 2 times arm, or each fly's own decay read in the fit
   stage from the fluorescence at its lit ROI, which is the light's signal and not the bump's
   read, with the fly's wait set from it, or the light's residual carried into every model's
   prediction so that its decay is not scored as a return. Until one is ruled, the protocol's
   nulls hold for flies whose decay is near 1.02 s, which 3 of the 21 measured flies were not.
   She ruled on 9 December (D-369): the longer wait and a new admission rule on the light's fall
   at the pre-push place go to twins, with a fixed rule for choosing among designs, and the row's
   k is not changed by me.
8. The rehearsal flies by their decay time (D-369, item one): the measured return at the chosen
   wait is about a third of the row's, 0.04 against 0.118, and the row's-k engine does not beat
   free drift on them at either wait. In-sample for the row and exploratory. Her item four names
   this case, and the row's remeasurement on the read flies is hers to rule on.
9. The choice among designs (D-369, D-370): the admission rule at the chosen wait was first in
   her order and eligible, so it is the design, and the longer wait with the rule and the longer
   wait alone were eligible behind it. The own-k version reaches 74.5% under it, farther from the
   bar than the 79.0% without the rule, so the row's k stays registered by D-363. The sensitivity
   under the chosen design is in the choice section.
