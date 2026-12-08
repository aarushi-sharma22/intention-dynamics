# Bio fly prediction on Kim 2017's 11 unseen flies, draft

## Status

Draft for Aarushi's first reading, written under D-333 with D-347 and D-351, in the order D-354
set. None of the 11 flies' signals has been opened. Their trial counts and session layout were
seen when they were admitted (D-320), and this draft states what was seen. No twin has been run
under this protocol: the twin check, the null and the leak twin run after the first reading and
before the tag. The protocol goes for two readings, is tagged only on her approval, and the flies
are opened only on her "score".

## The checks D-333 asks for before a draft

### The engine parts the prediction uses

The prediction uses the compass ring of the engine's fly slot (`src/intention/bio/engine/fly.py`,
fly v1.1), in open loop with no scene, as the Kim 2017 presets run it. The parts it uses:

- The compass landscape, `fly.compass.landscape`, a basin at the place c, the pull `-k d` for a
  distance d from c below w and none beyond, with k 0.1559 per s and w 150 degrees, grade B. The
  engine sets c to the compass's place at each compass light's onset, the pre-push place. The row
  was fitted on D-273's figure 5, the decay of the mean share at the lit site after the light. Fly
  row 1, which reproduces that decay, is an exploratory reading and was never a registered test, so
  it is not a miss.
- The compass's sigma, `fly.compass.sigma.*`, grade B, here read per fly.
- The read, `fly.read.*`, the read error R and the unreadable share, grade B, here read per fly.

The parts it does not use are the compass light rows, the goal ring, whose fly row 4 missed, the
gate, the comparator K, grade E, and the scene's pull. The light rows are not needed because the
quantity starts at light off and is read from where the light left the bump, so the missing light
rows for these two protocols do not enter.
The turning gain `fly.compass.turning`, grade E, acts only through the heading, which is still in
open loop with no course, and the protocol removes the fly's turning from the read instead of
modelling it (below). No part the prediction uses missed before, so the work did not stop here.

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
  cues during tethered flight". Fig. S2E, in closed loop with a bar, reports that the flies turned
  when the bump was shifted.

So the paper reports, for these flies, fluorescence during the light against power and the
competition of two lit sites. It reports no position of the bump after the light, and no per-fly
number from darkness. The quantity below, each fly's movement after the light predicted from its
own dark trial, cannot be worked out from the paper, so the work did not stop here either.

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

## The claim

The engine predicts each fly's movement after a push from that fly's undisturbed behaviour. Each
fly's numbers, sigma, R and the basin's k, are read from its dark trials alone. The same basin that
holds the bump in darkness pulls it back toward its pre-push place after the light, at the rate the
dark trials give. The claim is tested against free drift with no holding, which must be beaten, and
set beside the engine as it stands, with its rows' numbers for every fly.

## The read, and how the fly's turning is kept out (D-347)

The read is the bump's phase from the 16 ROIs by D-273's reader for the powerbox sessions
(`scripts/bio/scout_kim2017_step4.py`), its population vector, with a volume readable when the
bump's amplitude is above that reader's floor. It is not an offset to a scene.

M5 v2 found that the bump follows a visible scene at a gain below 1 (D-342), so an offset to the
scene carries the fly's turning. Three things keep turning out of this read.

1. No visible scene in any stretch the prediction uses. The dark trial is meant to have none, and
   in the lit trials the methods remove the bar at the light's onset, so from the light's onset to
   the trial's end the fly would be in darkness. Both are checked (below). The pre-light place c may
   be read with the bar shown, and it enters only as the place the bump started from.
2. Self-motion. The paper finds the bump uncoupled from turning in tethered flight, but the
   protocol does not rely on that. In the visual-environment protocol the methods put the dark
   pattern under closed loop, the wing beat difference moving its position Xpos. If the powerbox
   sessions do the same (checked below), Xpos is the fly's heading in degrees by M5 v2's reader's
   `bar_deg`. Per fly, the turning gain g is the least-squares slope of the bump's change on the
   heading's change over 4-volume steps in its dark trials, both read on the same volumes. Every
   read the prediction uses is then the bump's phase less g times the heading's change since the
   light's onset in a lit trial, or since the trial's start in a dark trial. The raw phase is
   reported beside.
3. The leak twin, a null under D-298 and D-300 (below), plants a bump that follows the heading,
   with and without the fly steering the bump back, and the protocol is tagged only when the
   corrected read passes it.

Two instrument checks on the fit stage, each stopping the work with a report before any lit trial
is opened when it fails in any session. In each dark trial the panel's y position, which D-273's
reader takes as the stimulus, shows no bar. In each dark trial the change of Xpos over a volume
correlates with L_R's mean over that volume at 0.5 or more, the closed loop. When the lit trials
are opened, a lit trial whose panel shows the bar after the light's onset is left out and counted.

## The fit stage

On "score", the fit code selects the dark trial of each listed session by its duration and volume
count, fields already counted, and computes nothing on the lit trials (D-326, a test fails if it
does). A session file holds every trial's ROI series in one array, so loading it reads the lit
trials' frames into memory with the dark trial's. The code slices the dark trial's frames by its
record's frame indices before any computation, and the record says so, as D-331 had it said for
Inagaki's and Li's files. Per fly, pooled over its one or two dark
trials, on the corrected read:

- sigma and R by the multi-lag line on lags 1 to 8 volumes, D-273's rule and the rule of the
  engine's sigma rows, R the line's intercept over 2. D-273 read the power protocols' sigma and R
  on the stretches after each light, which are push stretches here, so this protocol reads them on
  the dark trial instead, by the same line,
- the unreadable share,
- k, the least-squares fit of `V(tau) = sigma^2 (1-exp(-k tau))/k + 2R` to the increments'
  variance at lags 1 to 80 volumes (to 10 s), sigma and R held at the line's values, k bounded to
  0 to 2 per s,
- g, as above, and the flying share, the share of volumes that pass D-273's flight screen (a
  volume is not flying when LWB is below 2 and Freq below 1).

Every number is written to `reports/bio/fly_prediction/fit.json.gz` with the commit, the tree's
state and each session file's SHA-256. The record's SHA-256 is committed and logged in a D-row
before any lit trial is read, and the scoring code refuses to read a lit trial unless that hash is
in a committed file.

## The quantity and the predictions

The lit trials are opened only after the freeze. A trial's light windows are taken from its own
record's window fields, `stm_1st_tw_idx` and `stm_2nd_tw_idx`, as D-273's reader takes them. In
each lit trial, on the corrected read:

- c, the circular mean of the readable volumes in the last 1 s before the first window's onset,
- L, the landing, the circular mean of the readable volumes in the last window's last 0.5 s,
- the push, d0 = L less c, wrapped,
- P, the circular mean of the readable volumes from 2.5 s to 3.5 s after the last window's end,
- y, the movement toward c, the change from L to P, wrapped, signed positive toward c.

A trial is admitted when the push's size is 30 to 150 degrees, the basin's width, and each of the
three windows has a readable volume. Every light setting is used, both protocols pooled. The time
from the landing's window to the read's is T = 3.25 s. Each model predicts y as Gaussian with mean
`mu` and variance `v`:

- the engine with the fly's own numbers: `mu = |d0| (1-exp(-kT))`,
  `v = sigma^2 (1-exp(-2kT))/(2k) + R/n_L + R/n_P`, n_L and n_P the readable volumes in the
  landing's and the read's windows,
- free drift with no holding, the same fly's sigma and R: `mu = 0`, `v = sigma^2 T + R/n_L + R/n_P`,
- the engine as it stands: k 0.1559 per s and w 150 degrees from its row, sigma 12.15 degrees a
  root second borrowed from `fly.compass.sigma.kim2017_two_site_power`, the nearest powerbox
  protocol's row, and the fly's own R, since R belongs to the instrument and not to the engine.

The number reported for each fly beside its score is the mean of y over |d0|, the share of the
push given back by 3.25 s, against the engine's `1-exp(-kT)`.

## The scoring rule and the bar for a hit

Per fly, each model's score is the mean over admitted trials of the log of its Gaussian density at
the observed y. A fly with fewer than 10 admitted trials is left out and named.

The one test: per fly, D is the engine's score less free drift's. The statistic is the mean of D
over flies, and its p value is the share of the 2,048 sign flips of the 11 flies' D at or above
it, one-sided (fewer flies, fewer flips, every flip used).

A hit needs both:

1. the test at p of 0.05 or less, the engine beating free drift, and
2. the engine's scores summed over flies above the engine as it stands, a condition, not a second
   test, since the claim is that each fly's own dark trials predict its push.

A result with the first and not the second is reported as the engine's holding beating free drift
while the flies' own numbers add nothing over the rows, which is a miss of the claim. The smallest
number of scored flies at which a result is read is fixed at the second reading from the twin
check, and a smaller number is reported as not testable.

## The twin check, the null and the leak twin

Run after the first reading and before the tag, with the final code, 1,000 datasets each, seed
20261210, each run's record under `reports/bio/fly_prediction/`. A dataset is 11 twin flies in the
seen layout above: their sessions, 60 lit trials of 71 volumes with their light frames, one dark
trial of 708 volumes a session, 0.126 s a volume. Each twin fly takes the sigma and R of one of
D-273's 13 two-site and three-site power flies (`reports/bio/kim2017_scout/step4_flies.json`), as
D-319's twins did, and its dataset's unreadable share. Half of each session's lit trials are given a
push of 30 to 150 degrees, drawn evenly with a random sign, and the rest a push below 30 degrees.

- Full strength: each fly's k drawn log-normal, median 0.1559 per s, the row, and log spread 0.5,
  the same k in its dark trials and after its pushes.
- Half strength: each fly's k halved, in its dark trials and after its pushes.
- The null: k of 0 everywhere, free drift. Its false alarm is judged under D-298, with D-300's
  recalibration at 1,000 draws when its interval's upper end is 9% to 11%.
- The leak twin (D-347, D-351): the null with the bump following the heading, the read bump being
  the held path plus g times the heading averaged over 0.5 s and taken 0.5 s before, M5 v2's form
  (`scripts/bio/m5_leak_twin.py`), at g of 0.51, the Kim 2017 median M5 v2 read, and 1.0, the
  engine's turning convention. The heading paths are the closed-loop scene paths of Kim 2017's read
  visual-environment flies, M5 v2's bank. A second form adds steering back: after the light's end
  the twin fly turns at K sin(c less the bump), K 1.0 radian a second from `fly.comparator`, which
  moves the bump through g toward c. Each form is read through the protocol's corrected read, with
  g fitted on the twin's own dark trials, and judged under D-298 as a null. The raw read's false
  alarm is reported beside.

The bars: power for the hit, both parts, at least 80% at full and at half strength, and every null
passing D-298. The share of datasets meeting the condition alone is reported, and so is the result
with no spread in k, where the flies' own numbers cannot beat the rows. When a bar is not reached
the protocol is not loosened: it is reported as not testable at 11 flies and no fly prediction is
registered as a test (D-319's share rule). The run's time is estimated first if it exceeds 5
minutes.

## Rows 1 and 5, measured after the freeze

Registered as measurements on the same flies, with no pass rule and no hit or miss, taken only after
the prediction's freeze and from the same opened files. Each gets its precision target and twins at
the second reading.

- Row 1, resting places, on the two-sites sessions: each site's angle from its ROI index in the
  trial's record, `roi_ind_1st_stm` and `roi_ind_2nd_stm`, placed on the ring as D-273's reader
  places a light's site, and each trial's landing's distance from each site, in degrees. The
  quantity per fly is the share of landings within 30 degrees of either site, the median over
  flies with an interval from resampling flies.
- Row 5, the direct push, on the dose-response sessions: per fly, the fluorescence at the lit ROI
  during the light against the laser power, and the power at half the fly's largest response, in
  mW, the median over flies with an interval from resampling flies. It needs each trial's power from
  the files, as D-273's reader takes it from `powerBox_stm_pwr_2nd`. If the files do not give it,
  row 5 is reported as not measurable on these files, and no power is inferred from the trials'
  order.

## Report templates, written before scoring

A hit. On Kim 2017's 11 unseen flies, of which N were scored, the engine with each fly's sigma, R
and holding read from its dark trials predicted the bump's movement in the 3.25 s after a push
better than free drift, the mean per-fly log score gain X (sign-flip p Y over Z flips), and better
than the engine's rows, summed scores X against Y. The dark trials gave k a median of X per s (range
X to Y), a return of X of the push at 3.25 s, against X measured (interval X to Y over flies). The
fly's turning moved the bump with a median g of X in darkness, removed from the read, and the leak
twin passed as a null before the tag (X%, interval X to Y). These flies' trial counts were seen at
admission.

A miss. On the same flies, the engine with each fly's own numbers did not beat free drift (p X), or
beat free drift but not the engine's rows (summed scores X against Y). The return measured at 3.25 s
was X of the push (interval X to Y) against X predicted. The result stands as a miss, joins the
misses table, and the flies are not used again (D-334).

Both carry the per-fly table (scored trials, sigma, R, k, g, the flying share, each model's score,
the predicted and measured return) and two figures, the predicted against the measured return per
fly and the per-fly D against its sign-flip null, committed only after her "figures seen" (D-37).

## Order from here

1. Her first reading of this draft.
2. The fit, twin and scoring code with its tests, then the twin check, the null and the leak twin,
   reported with their records.
3. Her second reading, the tag `prereg-bio-fly-prediction-v1` on her approval, a D-row recording it.
4. On her "score": the fit stage, the freeze logged, then the lit trials, the score, then rows 1
   and 5.

## Open choices for the first reading

1. The quantity. Proposed: the movement toward the pre-push place at 3.25 s, scored by each model's
   log density. The alternative is D-319's provisional quantity, the share of lights after which the
   bump moved more than 30 degrees within 5 s. That quantity is predicted by free drift itself, so
   it cannot show the holding beating free drift, and its twin reached the bars only as free drift's
   own prediction.
2. The engine as it stands. Proposed: the landscape row with the two-site power sigma row borrowed
   and the fly's own R. The alternative is each fly's own sigma with the row's k, which tests k
   alone.
3. The hit's second part, the engine beating its rows, set as a condition and not a test, to keep
   one test. Its power depends on the spread of k across flies, which the twin plants at a log
   spread of 0.5 with no source. The twin reports it at no spread too.
4. Flight state. Proposed: no trial left out by flight, the flying share reported per fly. The
   paper's dose-response used non-flying trials only. The alternative is flying volumes only, by
   D-273's flight screen, in both the fit and the score.
5. D-334. It counts the 11 flies among the unseen data used once. Under D-348 the next engine adds
   nothing to the compass, so the compass this protocol tests is also the next engine's, and this
   protocol would be the flies' one use. Whether it stands as the next engine's fly test under
   D-334 is for her.
6. The leak twin's gains, 0.51 and 1.0, come from M5 v2's closed-loop read with a bar and from the
   engine's convention, not from darkness. A dark gain read from D-273's read flies would reread
   files an earlier step has read, so it is not proposed without her word.
