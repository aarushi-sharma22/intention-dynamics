# The ring instrument for the fly: design

A design, written on 25 November 2026 after the Mussells Pires scout (D-266) on Aarushi's brief
of the same day, read by her the same day with her rulings written in (D-268, section 5).

Status, 26 November 2026 (D-269, D-270, D-271). The toy did not pass its calibration. The
CsChrimson twins could not be tuned, and the unlit FC2 twins missed their floor-share check, so no
grid ran. After that miss, D-271 amended the toy a last time: the unlit FC2 twins carry the data's
own readability mask, the floor share is no longer a check, and the two remaining checks run once.
A pass runs claims 2 and 3, and a miss closes the fly as exploratory, grade B. The checks passed and
the grids ran on 26 November 2026: claim 2 is powered at the score half's size, and claim 3 is not
powered at any size tested, its selection control passing more often as the flies grow, so it is
not testable on these stretches (section 3, the outcome of D-271). Claim 1 is closed as not registrable on this dataset at this quality, and claim 3
is split under D-199, its plateau time constant on unlit stretches its own claim and the settling
time after the light an exploratory reading (section 2). The outcome is in section 3. No store is
fitted and nothing is registered. The fly slot stays empty until a lock. Every measured number cited
comes from the scout's record, `reports/bio/mussellspires2024_scout/step4.json` and
`checks_outside_spec.json`, through `docs/bio/scouting_mussellspires2024.md`. The one timing in
section 4 was measured on synthetic arrays, not on the data.

The instrument is the mouse's with its line closed into a circle. It registers three claims, each
one claim with one test under D-199, each with its rival named, and none is registered until a toy
built at the dataset's measured properties shows that its test separates the claim from the rival
at the dataset's size.

## 0. What the scout measured, the design's inputs

| property | value | where |
|---|---|---|
| ROIs | 16 fan-shaped body columns for FC2, 16 ellipsoid body wedges for EPG, each pooling many neurons | note, section 3 |
| frame | 0.199 s without light (5.03 Hz), 0.297 s under the stimulation protocol (3.36 Hz) | section 3 |
| reading error, FC2 without light | the square root of R 7.0° (6.4 to 7.9), sigma 11.5° per square root of a second (9.4 to 15.1) | 4a |
| reading error, EPG | 12.1° on the authors' Fourier phase, EPG's primary read by Aarushi's ruling after D-266, and 11.2° on the population vector beside it (D-267) | 4a, 4d |
| frames under the amplitude floor | 34% of each unlit FC2 recording (17 to 64%), 25% of its stable frames, and 87% of the frames between lights in the CsChrimson flies | 4a |
| stable stretches | 54 in 10 of the 15 unlit FC2 flies, median 111 s, from 37 to 813 s | section 3 |
| the drift curve, FC2 | the variance of the change grows from 123 deg² at one frame to about 550 by 7 to 9 s and stays there to 39 s, where 5 flies remain, against the heading's 1,600 | 4b |
| lights | 300 in 16 CsChrimson flies and 170 in 10 control flies, 104 and 75 landings readable, so about 50 readable landings in a score half of 8 CsChrimson flies | 4c |
| the light's effect | a landing share of 0.69 (0.54 to 0.82) toward the site against -0.03 in the controls, a return to the old goal after 94% of classed lights against 33% at the antipode, a median settling time of 2.1 to 3.0 s, on 13% of readable frames between lights | 4c |
| bar jumps | 270 in the 15 FC2 flies and 160 in the 9 EPG flies, 223 and 146 readable, the phase moving beyond the read bound on 75% and 91% against 56% and 58% at sham onsets | 4d |

Three limits carry into every claim. The FC2 and EPG bumps are in different flies, the lights and
the bar jumps are in different flies, and between the lights the FC2 bump is mostly unreadable.

## 1. The ring instrument

### The state

One number per frame, θ, the goal bump's position on the ring in the fly's own column frame,
in degrees from -180 to 180 with the two ends one point. The column frame is shared across flies
to about half a column (D-266, the light sites), so a place in it means the same columns in every
fly.

### The dynamics

The mouse's state moves by a drift and a noise, dx = f(x) dt + σ dW, on a line between two edges.
On the ring the same equation runs with θ wrapped:

dθ = f(θ) dt + u(t) dt + σ dW,

where f is the store's drift, u an input the experiment makes, the light or the heading channel,
and σ the noise per square root of a second. A drift that is the slope of a landscape has no net
turn around the ring, so f is held to a mean of zero over the circle, and a net rotation, if a
claim needs it, enters as its own term.

### The periodic spline

The mouse's drift is a cubic B-spline with its coefficients on equally spaced knots over the
range the plan visits, held flat beyond the edges (`filtered.spline_model`), fitted by maximising
the pooled filter likelihood (`filtered.fit_store`). On the ring the spline becomes periodic: K
cubic basis functions on K knots evenly spaced around the circle, each wrapping past 180° into
-180°, so that the drift and its first two derivatives join where the ends meet. There is no range
to set and no edge to hold. The number of knots is chosen on the toy, not here: K of 8 and 16 both
run, and the one that recovers a valley of the measured width becomes the primary before the tag
(section 3, by Aarushi's ruling). A flat ring is f equal to zero, a single valley is one dip, and
preferred places are several, all one family on the same knots.

The spline can sit in two frames, and the claims need both:

- the column frame, the ring's own, where a dip is a place the network prefers whatever the fly
  wants. This is the frame of the uniformity reading, and of claim 3's undisturbed drift.
- the goal frame, θ less the fly's goal of the moment, the circular mean of its phase over the
  stretch, or over the 20 s before a light. A dip at zero here is a valley that travels with the
  chosen goal, a memory that holds whatever goal was chosen. This is the frame of claims 1 and 3.

### The filter

The same grid forward filter as the mouse's production readout (`posterior_paths`), on a circular
grid. The transition (`tuned.transition`) is a Gaussian step of mean f(θ) dt and standard
deviation σ √dt integrated over each grid cell, with the mass beyond the mouse's edges going to the
end points. On the ring there are no ends: the step is wrapped, its images at plus and minus 360°
summed, and every row still sums to one. The grid is 180 points, 2° each, about a quarter of the
reading error, by Aarushi's ruling. The prior is flat at a stretch's first readable frame.

### The read and the readability mask

The mouse's per-bin likelihood comes from the tuned decode of the population. Here, per frame, it
comes from the bump's phase read by the population vector, as a von Mises likelihood over the grid
whose spread is the reading error R of the fly's multi-lag line, read per quartile of amplitude so
that a low bump reads wider. The column-profile likelihood, the 16 columns' dF/F against a bump
template at each grid point, is the closer analogue of the mouse's decode and is kept as the
sensitivity read.

The amplitude floor becomes a per-frame readability mask. A frame under its recording's floor, or
under a light, carries a flat likelihood: the filter steps through it on the dynamics alone and
reads nothing, so the 34% of unlit frames and the 87% between lights are carried as missing reads,
never as reads with a large error and never dropped from the clock. Each recording's masked share is
reported with every result.

For EPG the read is the authors' Fourier phase over the bridge, with the population vector beside
it, by Aarushi's ruling after D-266.

### What transfers from the mouse unchanged, and what does not

Unchanged: the multi-lag line for R and sigma, lags of 1 to 8 frames (D-110, D-125), with a fly
whose slope is not positive having no sigma (D-123), the grid filter and its forward pass, fitting
the spline by the pooled filter likelihood, D-260's share read on the arc between two places and
D-210's band of 0.25 to 0.75, the resampling over the unit held out, D-199's one claim one test and
two ways of testing, and the lock's split and hash.

Changed: there are no instructed ends, so the scale is the ring's own degrees, not a trained axis
from minus one to plus one. The hill between two wells, which the mouse's claims turn on, becomes
whatever the periodic spline finds. The read error is about ten times finer for the ring's range
than the plan's, 0.039 of the half ring against 0.37 of the gap, and the frame about four times
longer. And the comparator, PFL3, is a later question on the electrophysiology left unextracted.

## 2. The three claims

Each is one claim with one test (D-199). Each is tested two ways where it can be, model-based
through the filter's path likelihood and pooled with no per-frame model, both registered. Each
pass rule's numbers are set on the toy and then on the fit half, before registration, and each
claim is registered only if the toy shows its test separates it from its rival at the score half's
size (D-199's fourth change).

Claims 1 and 2 set the FC2 phase against the fly's heading, by Aarushi's ruling. The scout's rule
against a joint test was the scout's, and a registered test is where neural position meets
behaviour, as the mouse tests did on held-out trials. The heading enters only on the score half
when scoring, and on the fit half only inside the declared pilot phase under D-199, each use
recorded.

### Claim 1. A valley at the chosen goal, against a heading reset

Closed by Aarushi's ruling (D-270): not registrable on this dataset at this quality. Between the
lights 87% of the CsChrimson flies' frames fall under the amplitude floor (D-266, 4a), and the
CsChrimson twins cannot read below about 18° at any noise scale, against the 15.5° they were to be
tuned to, because a bump that weak is often fitted upside down (D-269). The claim and its test stay
below as written, for a dataset whose bump between the lights can be read.

The claim: the goal store holds the chosen goal in a valley. After a light writes a new place, the
phase falls back to the old goal because the store pulls it there.

The rival: a reset by the ongoing heading. The store holds nothing of the old goal. The fly keeps
steering on it, and once the light ends the heading channel writes the heading back into the goal,
so the phase returns because the heading does.

Both explain the scout's 94% return, and neural positions alone cannot tell them apart (D-266,
the verdict). They part on the lights after which the heading has left the old goal. The paper
reports that the flies under the light stabilise headings 166° apart at the two sites, so on many
lights the heading follows the written place. Where it has, the valley returns the phase to the old
goal ahead of the heading, against its pull, and the reset takes the phase to wherever the heading
is.

The heading is put into the column frame by the phase-to-bar offset, by Aarushi's ruling a
calibration between the column frame and the world. It is computed per recording, by the authors'
rule, from the unlit frames outside the gap under test, leaving that gap out, so the offset never
sees the frames it is applied to.

- Model-based: two models through the ring filter on the CsChrimson flies' gaps after the lights,
  the store's goal-frame valley, f a periodic spline in the goal frame centred on the pre-light
  goal, against the reset, u pulling θ toward the heading at a fitted rate with f zero. The path
  log-likelihood of the first less the second, less the spline's effective degrees of freedom, over
  the score half's lights.
- Pooled: on the lights whose heading at the light's end lies at least 45° from the pre-light goal
  in the column frame, the share whose phase comes within the bound of the pre-light goal before
  the heading does, against the same share when the roles are swapped. The valley predicts a share
  well above the swapped one, and the reset predicts them equal.
- The controls: the control flies, whose phase the light does not move, and a flat ring, which
  holds the written place, must both fail.
- The limit: the return is read on 13% of readable frames between lights. The toy says whether 50
  readable landings, and the lights among them whose heading has moved, are enough.

### Claim 2. The gate, against the heading channel

The claim: the goal is written through a gate, and outside a writing the heading channel does not
reach it. A bar jump moves the heading estimate by 90° and should move the goal by nothing beyond
its own drift.

The rival: the heading channel leaks into the goal, which then follows the heading by a gain g, so
a jump of 90° moves the goal by about g times 90° in the jump's direction.

The scout read the FC2 phase moving on 75% of readable jumps against 56% at sham onsets, a median
per fly of 11° in the jump's direction. That is a leak of about 12% of the jump, or drift the read
bound left out. By Aarushi's ruling the bound of any registered rule here carries the drift over
the 2 s between the windows.

- Model-based: the ring filter on the FC2 flies' frames around each jump with u equal to g times
  the jump's heading change over its 2 s, g fitted, against g held at zero, the store's f in the
  column frame as fitted on the undisturbed frames. The claim passes if g's interval over resampled
  flies lies inside a band around zero fixed on the toy.
- Pooled: the signed movement flipped to the jump's sign, at the jumps less at sham onsets 30 s
  earlier, per fly, with a bound carrying the read error and the drift over 2 s at the fly's sigma.
  The gate predicts an excess that holds zero, the leak an excess of g times 90°.
- The heading's side: the EPG flies show the compass does move, read on the authors' Fourier phase.
  Since the jump is 90° by construction and the bar is static for its 2 s, the heading change is
  known without the EPG, so the two populations' being different flies does not block the test.
- The control: a toy with g of zero must pass, and one with the leak at the scout's size must fail.

### Claim 3. The lifetime on unlit stretches: the plateau time constant

Split under D-199 by Aarushi's ruling (D-270). The claim as first written read one time constant two
ways, the plateau of the unlit drift and the settling after the light, and required them to agree.
That joined two tests in one rule, and the settling half rests on the CsChrimson flies, whose bump
between lights cannot be read (claim 1). The plateau becomes its own claim.

The claim: on the unlit stable stretches the goal is held in a valley. A phase held in a valley of
relaxation time τ and noise σ wanders to a bounded spread, and the variance of its change flattens
at about σ²τ, with the lag at which it flattens set by τ. The scout's plateau near 550 deg² at a
sigma of 11.5° per square root of a second gives τ near 4 s. The lifetime is then the valley's
first-passage time over its rim, as the mouse's lifetime is over the hill (`predict.lifetime`),
with the rim read from the fitted spline.

The rivals: a flat ring, on which the variance grows with the lag without bound, and the stretches'
own selection, since the stretches are where the fly walked straight, so a flat ring sampled only
there may flatten too.

- Model-based: the goal-frame periodic spline fitted on the unlit FC2 flies' stable stretches
  against the flat ring, the path log-likelihood less the spline's degrees of freedom, and τ read
  from the fitted valley's curvature at its bottom.
- Pooled: τ fitted to the 4b curve of the unlit flies over the lags read, those that at least 5
  flies reach, up to 39 s since only 2 reach 60 s. The claim passes when τ is fitted and its 95%
  interval over resampled flies lies wholly below 39 s.
- The control for selection: a flat ring in the toy, sampled through stretches chosen by the
  authors' rule on a simulated heading, must fail. If it passes, the plateau is the selection's and
  the claim is not testable on these stretches.

The settling time after the light, 2.1 to 3.0 s in the CsChrimson flies (D-266, 4c), stays an
exploratory reading of D-266 and is not a claim. Its rival is named and unseparated: a return toward
the old goal after the light reads as the store's pull, a wall at the old goal, or as the ongoing
heading writing the goal back, a reset, and claim 1, which was to tell them apart, is closed.

## 3. The toy that powers each test

Twins of the deposit's own recordings, as the mouse twins were twins of its sessions (D-205). Each
toy recording keeps a real recording's skeleton: its frame clock, its stable stretches by the
authors' rule, its lights or its jumps, and its bump's amplitude course frame by frame, read from
the data. The truth under test replaces only the goal's path, and the heading's where a claim needs
it, and the columns are drawn around that path with the recording's own column noise. The toy then
reads its columns by the same population vector, recomputes its own permutation floor and runs the
same rules as the scout. So the toy's unreadable frames, 34% unlit and 87% between lights, follow
the data's own pattern in time and are not a share drawn at random.

### Calibration, before any power

From each unlit FC2 recording and each stimulation recording, on its readable frames: the bump's
shape, the phase-aligned mean dF/F0 across the 16 columns fitted by a von Mises profile, one width a
fly, each frame's amplitude, the profile's height fitted to that frame, each column's baseline, and
the residual noise of each column. The calibration reads the deposit's columns for their noise and
shape only and tests nothing.

The first calibration, on 25 November 2026, missed: the twins read to a square root of R of 8.5°
against 7.0° and their floor removed 71% of the CsChrimson frames between lights against 87%,
while the unlit floor matched at 34%. The toy stopped, as this section then required. Aarushi
accepted two fixes on 26 November 2026 (D-269), and the calibration now runs as follows, its
tolerances written here before the run. If it misses again the toy stops for good and is reported,
with no third round.

The fixes:

- One noise scale per set, multiplying every column's residual noise in that set, tuned by
  bisection so that the twins' median square root of R over the set's flies equals the measured
  median, as the mouse twins' R knob did: 7.03° for the unlit FC2 flies, 15.48° for the control
  flies, and for the CsChrimson flies the control flies' 15.48°, since only one CsChrimson fly has
  its own R and the scout gave the other 15 the controls' median (D-266, 4a). The twins' R is read
  as the scout's was, the multi-lag line over lags of 1 to 8 frames on the stable readable frames,
  in the stimulation set outside the lights and the 30 s after them, the median over 3 runs of the
  twins at each step. Once tuned, the square root of R is matched by construction and is no longer
  a check.
- Each frame's height fitted at a time-smoothed phase, the five-frame centred circular mean of the
  read phase with each frame weighted by its amplitude, so that a frame with no bump does not
  borrow a height from the maximum of its own noise.

The checks, on the tuned twins, each the median over 5 runs of the twins on the calibration's path,
a valley at τ of 4 s:

| check | the data's | tolerance |
|---|---|---|
| floor share, unlit FC2, the median over recordings of the frames under the floor | 34.1% | within 5 points |
| floor share, CsChrimson frames between lights, the median over recordings | 86.6% | within 5 points |
| spread of the square root of R across flies, unlit FC2, the interquartile range over the 10 flies with stable frames | 1.14° | from half to twice the data's, 0.57° to 2.28° |
| spread of the square root of R across flies, control, the interquartile range over its 7 flies | 5.21° | from half to twice the data's, 2.61° to 10.42° |
| amplitude per fly, each fly's median amplitude on its stable frames, as figure 1b of D-266 plots it, in the unlit FC2, control and CsChrimson flies with stable frames, 10, 8 and 14 flies | per fly, from 0.15 to 0.50 | within 0.05 of the data's for at least 80% of the flies in each of the three sets |

The CsChrimson flies' spread of R is not checked, one fly having its own. The toy is accepted only
when every check passes.

### The outcome

The second calibration ran on 26 November 2026 as D-269 set it. The noise scale tuned for the unlit
FC2 twins, 0.72, reading 7.03°, and for the control twins, 1.76, reading 15.76°. For the CsChrimson
twins no scale from 0.05 to 2.0 reaches 15.48°: they read 19.6° at the smallest and 18.0° at the
largest. Fitted at the time-smoothed phase, a CsChrimson frame's bump height comes out negative on a
median 10% of the frames the read error is measured on, against 0.4% unlit and 1.8% in the controls,
and a negative height draws the bump upside down, its phase 180° away, which sets a floor of about
18° under the read error whatever the noise. Under D-269 that stopped the CsChrimson twins for good.

By Aarushi's ruling (D-270) the unlit FC2 twins' checks were finished at their tuned scale, against
the tolerances written before the run, each the median over 5 runs of the twins:

| check | twins | data | tolerance | result |
|---|---|---|---|---|
| floor share, unlit FC2 | 27.3% | 34.1% | within 5 points | missed, by 1.8 points beyond the tolerance |
| spread of the square root of R across flies | 1.26° | 1.14° | 0.57° to 2.28° | passed |
| amplitude per fly on stable frames | 10 of 10 flies within 0.05 | figure 1b | at least 80% | passed |

The lower noise scale lets the twins' bump clear its own permutation floor more often than the
data's does. One check missing, the toy stops, and neither claim 2's nor claim 3's grid ran. The
records are in `reports/bio/fly_ring_toy/`: `calibration_first.json`, regenerated by its own seeded
code, which the second record had overwritten, and matching the numbers reported on 25 November to
every digit, `calibration_second.json` and `fc2_checks.json`. Each of the three was run again from
the committed code and came out identical.

### The last amendment, D-271

Made after D-270's miss and recorded as such: the floor-share check the unlit FC2 twins missed is
removed. The reason is that the twins' own permutation floor depends on their noise, which the
tuned scale sets, so the floor share was never independent of the tuning. From D-271 the twins carry
each real recording's readability mask from the data, frame by frame: a frame under the data's
floor or under a light is unreadable in the twin too, and the twin's own floor is not computed. The
noise scale stays at the tuned 0.72 for the unlit FC2 set. The square root of R, no longer matched by
construction once the mask changes, is reported beside and is not a check.

The two remaining checks run once, with the paths and seeds of D-270's checks so that only the mask
differs, against the tolerances D-269 committed:

| check | the data's | tolerance |
|---|---|---|
| spread of the square root of R across flies, unlit FC2, the interquartile range over the 10 flies with stable frames | 1.14° | 0.57° to 2.28° |
| amplitude per fly, each fly's median amplitude on its stable frames, unlit FC2 | figure 1b of D-266 | within 0.05 of the data's for at least 80% of the 10 flies |

A pass runs claim 2's and claim 3's pooled grids on the unlit FC2 twins, the compute estimate
first. A miss closes the fly as exploratory, grade B, measured on unlocked data, with no further
change. This is the last amendment to the toy.

### The outcome of D-271

The checks ran once on 26 November 2026, at the noise scale of 0.72 with the data's readability
mask, against D-269's tolerances: the spread of the square root of R across flies 1.08° against the
data's 1.14°, inside 0.57° to 2.28°, and each fly's amplitude within 0.05 of the data's in 10 of 10
flies. Both passed. The square root of R, reported beside and not a check, came to a median of 6.57°
per fly against the data's 7.03°. The record is `reports/bio/fly_ring_toy/fc2_mask_checks.json`.

The compute estimate, from one timed dataset of each kind, was 0.4 s a dataset for claim 2, 2.2 s
for claim 3's valley and flat ring and 3.9 s for its selection control, about 25 minutes as one
process and 10 at 3 at once. The grid ran 1,000 datasets in 8 minutes 45 seconds at the score
half's size, 8 of the 15 unlit FC2 flies (`pooled_datasets.json`, `pooled_summary.json`).

Claim 2, the gate. The band b, the narrowest in which the gate passes on 80% of its datasets, came
to 6.7°. With it the pass rates were:

| truth | g of 0, the gate | 0.05 | 0.1, nearest the scout | 0.2 | 0.3 |
|---|---|---|---|---|---|
| pass rate | 80% | 25% | 1% | 0% | 0% |
| median excess movement at the jumps over the sham onsets | -0.1° | 4.0° | 9.3° | 18.0° | 26.7° |

The gate passes on 80% and the leak nearest the scout's on 1%, under the 5% allowed, so claim 2 is
powered at the score half's size, with its band at 6.7°.

Claim 3, the plateau time constant on unlit stretches. At the score half's size it passed on 67% of
datasets under the valley at τ of 4 s, short of 80%, and on 12% under the flat ring and 45% under the
selection control, against 5% allowed. By the power rule its sizes were read at twice and four times
the flies, the claim and both rivals, an estimated 28 minutes at 3 at once, which ran in 14
(`pooled_sizes_claim3_datasets.json`, `pooled_sizes_claim3_summary.json`):

| truth | 8 flies | 15 flies | 30 flies | allowed |
|---|---|---|---|---|
| valley, τ of 4 s | 67% | 98% | 100% | at least 80% |
| flat ring | 12% | 17% | 25% | at most 5% |
| selection control | 45% | 64% | 84% | at most 5% |

More flies power the valley and make both rivals pass more often, the selection control most of
all. A flat ring sampled through the stretches the authors' rule picks shows the plateau the claim
reads in 84% of datasets at four times the flies. No size powers the claim. By the selection control's
clause the plateau is the stretches' selection, and claim 3 is not testable on these stretches. The
fitted τ also came out near 2.5 s for a true 4 s at every size. Each grid's datasets were spot-checked
after formatting the code, three of them recomputed identically, and both summaries reproduced.

### The truths

The background in every truth: between stretches and away from any valley the goal drifts as a
flat ring at the measured sigma, 11.5° per square root of a second, and each toy recording has its
own offset between the column frame and the world, drawn uniformly.

- Claim 1, on the stimulation twins, 16 CsChrimson and 10 control flies. Under a light the phase is
  held at the site. The heading steers toward the goal with a spread of about 28° around it and a
  time constant of about 1 s, which gives the measured heading curve's plateau near 1,600 deg² by
  3 s (D-266, 4b), and under a light turns a fraction f of the way to the site's direction, f of
  0.5, 0.8 and 1.0. After the light the valley returns the phase to the pre-light goal at τ of 2, 4
  and 8 s, the heading following the phase, and the reset pulls the phase toward the heading at the
  rate that gives the same return time when the heading has not moved. The control is a flat ring,
  which holds the site. 13 cells: the valley at each τ and f, the reset at τ of 4 s and each f, and
  the flat ring.
- Claim 2, on the unlit FC2 twins, 15 flies and 270 jumps, with a valley at τ of 4 s as the
  background. During each jump's 2 s the heading input moves the phase by g times the jump, g of 0,
  0.05, 0.1, 0.2 and 0.3, the gate being g of 0. 5 cells.
- Claim 3, on the unlit twins alone since D-270: the valley at τ of 2, 4 and 8 s. Its rivals are
  the flat ring and the selection control, a flat ring whose heading steers on it as
  above, its path built from the recording's own forward and side velocity with that heading, and
  its stretches chosen by the authors' rule on that path. 5 cells.

### The pooled rules, as the toy runs them

- Claim 1. On the CsChrimson lights whose heading at the light's end lies at least 45° from the
  pre-light goal in the column frame, the first frame of the gap at which the phase's five-frame
  circular mean comes within 1.96 times the square root of R of the pre-light goal, and the first
  at which the heading comes within the same bound of the pre-light heading. The statistic is the
  share of those lights on which the phase comes first less the share on which the heading does,
  pooled per fly as D-260 pools. The claim passes when its 95% interval over resampled flies lies
  above zero.
- Claim 2. Per jump the phase's movement from 1 s before the onset to 1 to 2 s after, flipped to
  the jump's sign, and the same at a sham onset 30 s earlier. The statistic is the mean flipped
  movement at the jumps less that at the sham onsets, pooled over flies, its interval over
  resampled flies, and each fly's bound carries the read error and the drift over the 2 s between
  the windows' centres at its sigma (Aarushi's ruling after D-266). The gate passes when the
  interval lies inside plus and minus b, b set on the toy as the narrowest band in which the gate
  passes on 80% of datasets at the score half's size, and reported with the result.
- Claim 3, as D-270 split it. From the unlit curve of 4b, τ fitted to the median variance of the
  change over the lags read, V(L) = 2R + c (1 - exp(-L / τ)), with its interval over resampled
  flies. The claim passes when τ is fitted and its interval lies wholly below the longest lag read,
  39 s. The decay after the light, D(t) = D∞ + (D0 - D∞) exp(-t / τ), which the first version of
  this rule set beside it, is no longer part of the claim.

### The power rule

By Aarushi's ruling: a test is registered when, at the dataset's measured size, the score half's
flies, it passes on at least 80% of toy datasets under the claim's truth and on at most 5% under
its rival, at the setting nearest the scout's measured value. A claim the toy cannot power at that
size, for claims 1 and 3 the score half's 50 readable landings, is reported as not registrable at
this size, with the size that would power it, read from the same toy at twice and four times the
flies, and the rule is not loosened.

### The knots

By Aarushi's ruling the knots are chosen on the toy. The model-based fits run at K of 8 and of 16,
and the primary is the one that recovers a valley of the measured width, about 23° at the plateau,
from the toy's paths, chosen before the tag and recorded in the pilot phase. A spacing that cannot
hold a valley of that width is a blind instrument and not a sensitivity reading. The 45° spacing of
K of 8 is about twice the valley's width, so the toy may well find it blind, and if neither K holds
the valley the toy says so before anything is fitted to the data.

## 4. Compute estimates for the toy

Measured on this machine on synthetic arrays, not on the data: one pass of the ring filter's
likelihood over 28,350 frames, 54 stretches batched, takes 0.021 s on a 4° grid, 0.038 s on 2° and
0.076 s on 1°.

| stage | work | estimate |
|---|---|---|
| calibration | the deposit's bump shape, amplitude course and column noise, then about 50 twins on known paths | under 10 minutes |
| one pooled toy dataset | the twins, their population vector and floor, the pooled rule with 1,000 resamples of flies | about 3 s |
| pooled grid at the score half's size | 23 cells, 13 for claim 1, 5 for claim 2 and 5 for claim 3, 100 toy datasets each, about 2,300 datasets | about 2 hours as one process, about 40 minutes at 3 at once |
| pooled sizes for an unpowered claim | twice and four times the flies, the claim's truth and its rival at the setting nearest the scout's, 100 each | about 10 minutes a claim at 3 at once |
| one model-based fit | on the 2° grid | about 20 s unlit, about 70 s on the stimulation set |
| knot recovery | K of 8 and 16 on 25 toy datasets of the valley | about 20 minutes at 3 at once |
| model-based grid | the 23 cells at 25 datasets each, 2 to 3 fits a dataset | about 3.5 hours at 3 at once |

The order, by Aarushi's ruling: the calibration, then the pooled grid, which runs once this design
is committed, then the knots and the model-based grid only after the pooled result is reported and
with notice of the model-based grid's 3.5 hours.

## 5. Rulings and what stays open

Aarushi's rulings on this design, 25 November 2026 (D-268):

- Claims 1 and 2 set the FC2 phase against the heading in the registered tests. The scout's rule
  against a joint test was the scout's. A registered test is where neural position meets behaviour,
  as the mouse tests did on held-out trials. The heading enters only on the score half when
  scoring, and on the fit half only inside the declared pilot phase under D-199, each use recorded.
- The phase-to-bar offset in claim 1 is a calibration between the column frame and the world,
  computed per recording from the unlit frames outside the gap under test, leaving that gap out, so
  the offset never sees the frames it is applied to.
- The grid is 2°, and the knots are chosen on the toy by the recovery of a valley of the measured
  width, before the tag, recorded in the pilot phase.
- The power rule is 80% under the claim and at most 5% under its rival at the dataset's measured
  size. A claim the toy cannot power is reported as not registrable at this size, with the size
  that would power it, and is not loosened.

Aarushi's rulings of 26 November 2026 (D-269, D-270): the calibration's two fixes and its checks
with their tolerances written before the run, the CsChrimson twins stopped for good with no third
calibration, the unlit FC2 twins' checks finished and claim 2's grid to run on that set alone on a
pass, claim 3 split with its plateau time constant on unlit stretches its own claim and the settling
time after the light an exploratory reading of D-266, and claim 1 closed as not registrable on this
dataset at this quality.

Set by Claude for the toy and open to Aarushi's change: the toy as twins of the real recordings'
skeletons, the truths and their settings, and the pooled rules of section 3. Open now: what follows
for claims 2 and 3, whose twins did not pass their calibration.

Nothing here commits a rule to data. No lock is drawn until the toy has run.
