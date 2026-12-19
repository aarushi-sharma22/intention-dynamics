# The wait-period dynamics law (D-399): a hypothesis

Status: a hypothesis, written on 12 December 2026 under D-399 item a, before any fit and before
the planted dynamics of item b are run. Nothing in it is registered and nothing in it is tested
yet. The work under it is exploratory and reads data already read: no held-out trial, no reserve
fly and no locked outcome is opened. No prediction on held-out data and no language-model curve
comes from it at this stage. It replaces D-394 item 3.

## The law

1. A system that holds a goal across a wait has a state whose dynamics during the wait contain a
   stable point for each alternative.
2. The goal is the stable point the state sits in.
3. Basin width sets how far a push can go before the goal switches.
4. Slope at the stable point sets the return rate.
5. The stable point the state sits in at the end of the wait determines the behaviour.
6. A state carrying the goal with no stable point does not drive behaviour.

## The terms, as they will be measured

The state is one number a time step, the population's activity projected onto one axis. In the
mouse it is the projection onto each dataset's fitted choice axis. In the fly it is the bump's
phase less the goal heading defined from the fly's behaviour, for FC2 and for EPG.

The drift at a position is the mean change in the state from one time step to the next, over the
steps of the wait whose state falls in that position's bin. The drift curve is the drift against
position. This is the field's way of fitting the dynamics, as Inagaki and colleagues did in 2019:
project onto the axis, take the drift per step against position, binned, and fit on one half of
the trials and test on the other. A drift curve fitted from one noisy readout is biased toward a
false stable point at the mean, because the readout's noise at one step enters both the position
and the step from it, and this applies to any published curve fitted that way (D-415).

A stable point is a position where the drift curve crosses zero from above to below, so the state
returns to it from either side. An unstable point is a crossing from below to above. A basin's
width is the distance from its stable point to the nearest unstable point, or to the edge of the
range the state visits where there is none. The slope is the drift curve's slope at the stable
point, per time step. Its negative is the return rate, the share of a displacement undone in one
step.

Every distance is divided by the gap between the two stable points, so the numbers carry no units
and can be set beside each other across datasets and species. Where a fit finds fewer than two
stable points, distances are divided by the gap between the two alternatives' mean positions at
the end of the wait, and the report says so.

A push moves the state along the axis at one moment of the wait. A removal silences a share of the
units for a period of the wait, the removal fraction, as light silencing does. A switch is a trial
whose state ends the wait at the other stable point from the one it sat in before the push.

## What the law expects on read data, before any fit

These are expectations written down before the fits, so the fits can be read against them. They
are not registered predictions and decide nothing.

1. Where behaviour depends on the state at the end of the wait, the fitted drift curve during the
   late wait has two stable points, one for each alternative, in the mouse's choice axis. Inagaki
   and colleagues report a shape of this kind in ALM in the fixed-delay task, and item d of D-399
   checks the fit here against their published curve.
2. In the fly, where the goal is one heading among many, a population that carries the goal sits
   at a stable point at the goal, and a population that follows the heading shows a flat floor,
   drift near zero wherever it sits. Which of FC2 and EPG shows which is read from the fits.
3. The datasets differ in how far a push or a removal moves behaviour. The law says these
   differences go with basin width and slope. With read data only, this is set out as numbers
   beside each other and not tested.

## The conditions, open numbers that item b derives

Before the fits on read data mean anything, the planted dynamics of item b say when a fit can be
trusted. One-dimensional dynamics of known shape are simulated, with noise and a readout of units
matched to each species' unit and trial counts, and fitted the same way. The three shapes are two
stable points, one stable point, and a flat floor that follows the input. Each setting runs 1,000
twins. The conditions were open until item b ran. Item b ran on 14 December, and the values below
are taken from `reports/bio/dynamics/numbers.md`, which holds every setting with its interval.

| condition | as a function of | value |
|---|---|---|
| how often the fitted curve finds the right number of stable points, for each shape | trial count, unit count, push size, removal fraction | Mouse, two stable points, fit half: 3.7% at 10 units, 6.3% at 20, 21.3% at 40, 45.9% at the base of 60, 71.3% at 80 and 99.2% at 160. Trials move it less, 35.8% at 50 and 58.9% at 800. With neither push nor removal it is 80.6% (78.0% to 83.0%), and larger pushes and removals lower it, to 51.5% at a push of 0.5 and 51.7% at a removal of 0.99. One stable point: 94.3% to 100% at every setting. The flat floor: 0 of 1,000 at every setting but 50 trials (2.9%), read as one or two stable points in the rest. Fly at 16 stretches or more: two 75.2% to 89.0%, one 98.4% to 99.9%, flat 6.4% to 8.0%. |
| the error in basin width, in units of the gap between the stable points | the same | Mouse, two stable points: zero at every setting, by arithmetic and not by accuracy, since with one ridge between two stable points the mean width over the gap is 0.5 whatever the fit. Fly: median error -0.015 to 0 for two and -0.137 to -0.016 for one, the 95% range ending at 0. |
| the error in slope at the stable point | the same | Mouse: median error -4.8 to -17.7 per second against truths of -2 and -1, so the fitted slope is several times too steep at every setting. Fly: median error -1.9 to -2.4 per second at 8 stretches or more, against a truth of -0.5. |
| the smallest push whose switch can be told from noise | trial count, unit count, removal fraction | False alarm 0 of 1,000 at every trial count. Smallest push found in 80%: two stable points 0.5 at 50, 100 and 200 trials and 0.3 at 400 and 800, one stable point 0.5, 0.3, 0.15, 0.15 and 0.1, the flat floor 0.5, 0.3, 0.2, 0.15 and 0.15. It is read from the state alone, so unit count does not enter. Fly: no push up to 0.5 reaches 80% at 16 stretches (two stable points 35.1% at 0.5). |
| the trial and unit counts at which each of the above meets the twin bars, 80% power and 5% false alarm | the shape | The count of stable points: no tested count meets the false alarm bar, since the flat floor is read with a stable point in at least 97.1% of mouse twins and 82.7% of fly twins at every setting of 8 stretches or more. Two against one alone: 160 units at 200 trials gives 99.2% power with one-well twins read as two in 5.7% (4.3% to 7.3%). The slope and the width: no setting. The push: the smallest pushes above, with a false alarm of 0. |
| the unit and trial counts of each species' read data, which the readout is matched to | the dataset | Medians (ranges) over the sessions read. Inagaki 48 units (40 to 87), 94 undisturbed trials (31 to 289). 000363's fit halves 71 units (40 to 196), 156 undisturbed trials (31 to 364). Chen 145 units (52 to 293), 242 undisturbed trials (67 to 474). Fly 16 columns, 138 to 4,689 usable frames in each recording that has any. |

## How item b derives them, written before it runs

The code is `src/intention/bio/dynamics.py` and `scripts/bio/dynamics_planted.py`.

The mouse twin is one session built from the toy mouse of Phase 1b: its landscapes give the
three shapes (two wells with stable points at -1 and +1 and a ridge at 0, slope -2 per second at
each, one well at 0 with slope -1 per second, and a line flat over the middle), its trial gives a
1 s cue toward the trial's side and a 2 s wait, the noise is 0.3 per root second, and its spiking
units, with the tuning shapes and firing rates of Inagaki's data card, give the readout. A quarter
of each side's trials is pushed at the wait's middle and another quarter has a removal over a
light period at the wait's start, 0.6 s full and a 0.4 s ramp. The fit is Route A, the field's
way: the axis from a training half of undisturbed trials, the projection at 50 ms rescaled so the
wait's end sits at -1 and +1, and the drift per step against position, binned, with a cubic
spline, over the wait from 0.2 s after the cue, the pushed and removed trials adding their pairs
from the end of their disturbance. The other trials are split at random by side into a fit half
and a test half, and the curve is fitted on each.

Each condition is varied one at a time around a base of 200 trials, 60 units, a push of 0.5 of the
gap and a removal of 0.5: trials 50, 100, 200, 400 and 800, units 10, 20, 40, 80 and 160, push 0,
0.1, 0.2, 0.3, 0.5 and 0.75 with no removal, and removal 0, 0.25, 0.5, 0.75 and 0.99 with no push.
The point with neither push nor removal is the case of Chen and 000363 here, which add no
disturbed trials. The push's switch, the wait ending on the other side from the state just before
the push, is told from noise when it is more common in the pushed trials than in the undisturbed
trials by a one-sided Fisher test at 5%. It depends on the state alone, so it is also run on a
cross of push 0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.5 and 0.75 by trials 50 to 800, with no readout.

The fly twin is a set of stretches of 100 frames at 5 Hz, the phase less the goal moving on the
circle under two stable points (0 and 180 degrees), one (0) or a flat floor, a pull of 0.5 per
second, noise of 20 degrees per root second, a push at each stretch's middle on a quarter of
them, and 16 columns with a bump and noise of half its height, read by the population vector. The
drift against phase is fitted in 18 bins over the circle with a periodic cubic spline, on
alternate stretches as fit half and test half. Stretch counts 4, 8, 16, 32 and 64 at a push of
0.3, and pushes 0, 0.1, 0.2, 0.3 and 0.5 at 16 stretches. The fly's unit count is its 16 columns.

Every setting runs 1,000 twins. A twin finds the right number of stable points when its fit half
does, and both halves agree when its test half does too. The errors in basin width and slope are
taken over the twins whose fit half finds the right number, as the median and the 95% range. The
smallest push told from noise is the smallest push size whose share of twins telling it reaches
80%, with the share at push 0 as the false alarm.

## The refit (D-415), written before it runs

Item b's fit takes the position and the step from one readout, so the readout's noise at one step
enters both. D-415 refits the same twins two ways, from D-399's seeds, so the states, readouts,
training halves and fit and test halves are D-399's. The code is `src/intention/bio/dynamics_eiv.py`
and `scripts/bio/dynamics_planted_eiv.py`.

The split-half fit is registered. In each of 20 draws the units are split at random into two
halves, each half is projected on its own coding direction from the training trials and rescaled
so the wait's end sits at -1 and +1, and the position comes from one half and the step from the
other. The binned drift and noise are averaged over the draws on common bins, keeping the bins
that at least half the draws fill, and one spline is fitted through the averages. In the fly the
16 columns are split the same way, and each half's phase is read by the least-squares fit of a
constant and a cosine at its columns' angles, which is the population vector on all 16 and stays
unbiased on a half. Claude chose that reading of the phase and the half-the-draws rule.

Beside it, reported and not registered, the fit two steps back. The step is the whole readout's,
and the position enters as its prediction from the position two steps earlier: the earlier
position plus the binned mean change over the two steps at it. Pairs count only where the earlier
position also falls in the fitted span.

Basin width is each stable point's own distance to the nearest ridge, or else to the nearer edge
of the fitted range, over the gap between the two stable points, reported per basin in order of
position. The averaged width of item b is removed.

The bars are read on the split-half fit at each species' base setting, as the point share over
the setting's 1,000 twins. A flat floor is called flat when the fit half finds no stable point, in
at least 95%. Two wells are found as two in at least 80%, at the mouse's 60 units and 200 trials,
which is item b's base with a push and a removal, and at the fly's base of 16 stretches. The slope
error is inside a factor of two when, at each basin of the two-well and one-well shapes, the median
ratio of fitted to true slope over the twins with the right count lies between 0.5 and 2. These
readings of where and how each bar is read are Claude's. If every bar passes in both species, the
read-data fits and item d run again, with the fly's goal taken from the bout before each fitted
stretch and never from the stretch itself, recordings with no such bout excluded and counted. If
any bar fails, the work stops and is reported, and the dynamics route is closed in this paper.

Two checks were made before the run and are reported with it. Fitted on the true state with no
readout, the mouse's flat floor is called flat in 1 of 200 twins at the base and 0 of 200 with
neither push nor removal, because the planted floor has gentle walls beyond 0.8 that the state
sits against, and the fly's in 117 of 200 at 16 stretches and 140 of 200 at 64, from its own
process noise, so the flat bar cannot be met by construction under the current count. A preview
of the split-half fit on 40 mouse twins at the base found two wells as two in 3, and on 100 fly
twins at 16 and 64 stretches in none, since halving the readout doubles the noise in both the
position, which flattens the curve, and the step, which buries the drift.

The flat floor's null (D-417 item 5), a fix to the null made on 14 December before any read-data fit
under D-415. The mouse's flat floor is simulated without walls, no drift anywhere and no reflecting
bound, with the same random draws, wherever D-415's twins use it. Stable points are counted only
inside the central region between the two alternatives, the outer tenth of their range excluded on
each side, so between -0.8 and +0.8, and bar 1 then applies as written. Claude's reading, pending
her word: the central count makes the flat call only, since the two wells' stable points sit at -1
and +1, outside the region, and counted there two wells could never be found as two. The two-well
and slope bars count over the whole fitted range as before, and the read-data fits report both
counts. The fly's ring has no walls and no two sides, so item 5 leaves the fly's twins and its flat
call as they were, and whether the bars apply to the fly is open with her. The code is `open_floor`
in `intention.bio.dynamics.simulate`, with D-399's walled floor still the default, and
`stable_central` in `intention.bio.dynamics_eiv.curve`.

A third check, made after D-417 item 5 and before the run. Fitted on the true state with no readout,
the open flat floor has no stable point inside the central region in 130 of 200 twins at the base
and 104 of 200 with neither push nor removal, against the bar's 95%. A curve fitted to zero drift
from a finite sample crosses zero at random, and the count takes any downward crossing as a stable
point, with no test that the drift differs from zero, so bar 1 is still out of reach by
construction.

The bars and the call under D-418, ruled on 14 December before the run and before any read-data fit
under D-415. The mouse's bars decide whether the dynamics route continues (item 1). The fly is read
against the same bars and, where they fail at its base, reported as not readable at its data size.
Its planted grid is extended at the base push by doubling the stretches from 128 until the flat
floor is called flat in 95% and two wells are found as two in 80%, and that count is reported as a
condition of the fly's reading. The extension stops at 4,096 stretches, about an hour and a half, a
cap that is Claude's under the four-hour rule. If neither count passes by then, the report says so
with an estimate of the count needed. In the mouse every call counts stable points between -1.2 and
+1.2, in place of D-417's -0.8 to +0.8 (item 2). A stable point is called only where the drift in
the filled bin just below the crossing is above zero and in the filled bin just above it is below
zero, each with its 95% t interval over trials excluding zero, a trial's drift in a bin being its
mean step there averaged over the split draws (item 3). In the fly the bins wrap around the ring and
the interval is over stretches. This is a fix to the call, made before any read-data fit under
D-415. Claude reads it as applying to every count, the flat, one-well and two-well calls and the
read-data fits alike, since it defines what a stable point is. Every crossing of the curve is still
recorded beside the called points. The code is `called` and `signs` in `intention.bio.dynamics_eiv`
and the `fly-grid` command of `scripts/bio/dynamics_planted_eiv.py`.

Under D-419, ruled the same day before the run, the cap of 4,096 stretches stands. Where the fly is
below the bars at the cap, its condition is reported as above 4,096, with the projection of the
count needed and, beside it, the deposit's own count of jumps and flies. The call of D-418 item 3
applies to every count and to the read-data fits, as written above.

The read-data refit, written on 14 December before the planted run and before any read-data fit
under D-415, is `scripts/bio/dynamics_fit_eiv.py`, and it refuses to run unless the planted run's
record says the mouse's bars passed. It fits D-399 item c's sessions, recordings, trials and
halves again, both ways, with the call of D-418 item 3. Three choices in it are Claude's. In the
mouse the readout is the projection on the coding direction that the twins use, in place of the
tuned decode D-399 read with, so that read data are fitted as the bars were judged. In the fly
the goal is the bar's circular mean over the walking samples of the bout just before the
stretch's own bout, stretches are cut where the bout changes, and a stretch is excluded and
counted when its bout has no bout before it or that bout has no goal. Frames where any column is
missing are left out. The record counts the excluded stretches and the recordings left with none.

## Parametric dynamics (D-421), written before any fit

D-421 replaces the binned drift curve with three parametric drift models, each fitted as a latent
state seen through a noisy readout and compared by held-out log likelihood. This section was
written on 14 December, after D-399's binned fits on the same read data had been seen and before
any parametric fit, on twins or on read data. D-415 closes the dynamics route if its bars fail.
Claude reads D-421, ruled before D-415's planted run, as a second route that runs whatever D-415's
bars show, with D-415's own verdict reported as registered. The code is
`src/intention/bio/dynamics_param.py`, `scripts/bio/dynamics_planted_param.py` and
`scripts/bio/dynamics_fit_param.py`.

D-423 of 14 December folded D-421 into itself and cancelled anything from it not yet started.
No run under items 1 to 4 had started, so none of the fits below runs under D-421. The section
and the code stay as written, as a record.

### The latent state and the readout

In the mouse the state z lies on the choice axis in the readout's units and moves in steps of one
50 ms bin, z(t + 1) = z(t) + f(z(t)) dt + sigma sqrt(dt) e(t), with e(t) a standard normal draw.
The readout is y(t) = z(t) + u(t), with u(t) normal with variance R and independent across bins.
The readout is the projection on the coding direction from the training trials, rescaled so the
wait's end sits at -1 and +1, without smoothing in twins and read data alike, since the model takes
the readout's noise as independent across bins. D-399 smoothed the read data by one bin and the
twins not at all, so the read data are read again here without it.

In the fly the state phi is the bump's phase less the goal, in degrees on the circle, and moves in
steps of one imaging frame by the same equation, wrapped. The readout is the phase as D-399 read
it, the population vector in FC2 and the authors' Fourier phase in EPG, moved into the goal's
frame, and its error about phi is a von Mises draw whose concentration is one over R, with R in
squared radians.

### The three drifts

Each drift has at most three parameters, and every model adds the readout noise R. Slopes are in
1/s.

| model | mouse drift f(z) | fly drift f(phi), degrees per second | parameters |
|---|---|---|---|
| flat | 0 | 0 | sigma |
| one well | -k (z - c) | -k (180/pi) sin(phi - c) | k, c, sigma |
| two wells | (k/2) z (1 - z^2/a^2) | -(k/2) (180/pi) sin(2 (phi - c)) | k, a or c, sigma |

The one well has its stable point at c with slope -k. The mouse's two wells have stable points at
-a and +a, a ridge at 0 and slope -k at each well. The fly's two wells sit at c and c + 180 with
ridges 90 degrees either side of c and slope -k at each. The parameters k, a, sigma and R are
positive. The planted fly shapes of D-399 are exactly the fly's one well and two wells. The planted
mouse shapes are the toy mouse's landscapes, which are not of this form, so the mouse twins also
test the models against a shape they do not contain.

### The likelihood and the fit

The likelihood is computed by the forward pass of a filter on a fixed grid of states. The mouse grid
runs from -3 to +3 in steps of 0.03, and the fly's has 120 points 3 degrees apart. The step from a
grid point is normal, wrapped in the fly, with its mean at the Euler step and its variance sigma^2
dt plus a quarter of the grid step squared, the same in every model, so that a narrow step stays
smooth on the grid. A sequence's likelihood is that of its readings after the first, given the
first, the state starting with weights in proportion to the first reading's likelihood. The grid,
the step's floor and the conditioning are the same in all three models.

A sequence is, in the mouse, one drift trial's bins from 0.2 s after the cue's end to the go cue, or
one disturbed trial's bins from the end of its disturbance, as D-399's pairs were taken. In the fly
it is one stretch: 100 frames in the twins, a pushed stretch from its push on, and in read data a
run of the moments item 3 below defines.

Each model's parameters are fitted on the fit half by maximum likelihood, by L-BFGS-B from fixed
starts, and the start with the highest likelihood is kept. The starts for sigma and R come from
the readings' one-step and two-step change variances, and the starts for k are 0.5 and 2. The
mouse's one well starts at c = 0, its two wells at a = 0.7 and 1.2, the fly's one well at the
readings' circular mean, and its two wells there and 90 degrees from it.

### The comparison rule

Each model, fitted on the fit half, gives every test-half sequence a log likelihood. A model beats
another when the 95% t interval over test-half sequences of the difference in their log
likelihoods lies above zero. The call is two wells when two wells beats both flat and one well,
one well when one well beats flat and two wells does not beat one well, flat when neither well
model beats flat, and undecided otherwise. The fitted stable points and slopes are recorded with
every call. Since stable points are parameters here, there is no central region, which D-418 item
2 set for the curve's crossings, and no D-418 item 3 call, which this rule replaces for the
parametric fit. Both readings are Claude's. In read data the call with the halves swapped, fitted on
the test half and compared on the fit half, is reported beside and is not registered.

### The planted twins (item 2)

The bars are D-418's: a flat floor called flat in at least 95% of twins, two wells called two in at
least 80%, and the median ratio of fitted to true slope, over twins of the two-well and one-well
shapes with the right call, between 0.5 and 2. The symmetric models give both basins one slope, so
the slope bar is read once per shape. The true slopes are D-399's, -2 and -1 in the mouse and -0.5
in the fly. The mouse's flat floor is D-417's open floor, the twins have D-399's base push and
removal, and the readouts, halves and seeds follow D-415's twins with a seed stream of their own.
The mouse twins have 60 units and 200, 400, 800, 1,600, 3,200 and 6,400 trials, and the fly twins
16, 32, and so on doubling up to the 4,096 stretches of D-419, at D-399's fly base otherwise. The
grid runs from the smallest count up. Each point has 200 twins of each shape, and at the first point
where a bar passes its shapes are extended to 1,000 twins by continuing the same seeds. The bar's
smallest count is the first point where the 1,000 twins still pass it, and the grid stops once every
bar has its count. The report gives, for each species and bar, that count, or that the bar does not
pass within the grid. Twins with a partial pool of sessions are not built, so item 4's pooled fit is
read against the trial grid by its total trial count. The grid and twin counts are Claude's and are
checked against the time estimate before the run.

### The fly's moments (item 3)

A moment counts when the bar is in closed loop, outside every jump's open loop, the bump is readable
and every column is present. Its goal is the bar's circular mean over the walking samples of the
last bout that ended before it, never of a bout that contains it. A moment with no such bout, or
whose bout has no goal, is left out and counted. Walking is not required. The sequences are the runs
of consecutive moments that share one goal, cut at every gap, alternating between the fit half and
the test half in order within each recording. Each state, EPG and FC2, is fitted over all its
recordings together at the median frame interval, and each recording alone is reported beside. The
report gives the number of moments, sequences, recordings and flies, and beside them the numbers
when walking is also required, as D-399 required it.

### The mouse's pooled fit (item 4)

Within each dataset, one drift is shared by all sessions, with k, a or c, and sigma in common, and
each session reads it through its own gain g and readout noise R, y(t) = g z(t) + u(t). Claude
reads D-421's per-session scale as this gain, the drift's shape and time course being the shared
part. The flat model shares sigma. The pooled fit alternates between each session's gain and noise
given the shared drift and the shared drift given every session's gain and noise, until the total
log likelihood rises by less than 0.01 per session or 20 rounds have passed. The comparison is the
rule above with the interval over sessions, each session's difference being the sum over its
test-half sequences. The per-session fits, each session alone under the rule above, are reported
beside it. The datasets and sessions are D-399 item c's, Inagaki's fixed-delay task, 000363's fit
halves and Chen 2021, and nothing held out is opened.

### What is reported

Each read-data fit is reported with its call, its fitted parameters and its own count of trials or
moments, beside the smallest count at which the twins pass each bar. A fit below that count is
reported as not readable at its size.

## What follows, under D-399

Item c fits the drift curve on read data: in the mouse, Inagaki's fixed-delay task, 000363's fit
halves and Chen 2021, each along its own fitted axis, and in the fly, FC2 and EPG bump phase
against the behaviourally defined goal in the read Mussells Pires recordings. Each dataset reports
its number of stable points during the wait, basin width and slope, fit half against test half,
with the interval over animals, and where it sits against the conditions above. Item d compares
the Inagaki fit with the shape the paper reports, in words. Item e reports in plain words and
stops. The work is timeboxed to three working days and the time used is reported.

## Source

Inagaki HK, Fontolan L, Romani S, Svoboda K. Discrete attractor dynamics underlies persistent
activity in the frontal cortex. Nature 566, 212 to 217 (2019). doi:10.1038/s41586-019-0919-7,
PubMed 30728503.
