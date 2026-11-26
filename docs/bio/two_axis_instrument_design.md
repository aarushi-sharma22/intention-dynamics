# The two-axis instrument: design

A design, written before any code (D-229), with its acceptance tests fixed before any code too
(D-230, section 7). Nothing here has been run. It answers the open problem
of D-228: read through the one-line instrument, Chen's store has a lifetime of 5.8 s where the
mice's errors imply about 36 s, and the proposal that variance in the population's activity
level, projected onto the choice axis, inflates the read noise and flattens the read landscape.
Every number cited names its record.

Status, 31 October (D-241). The toy stopped at stage 1. Its twins match Chen's a in its own
statistics but load it onto the one-line read about three times more than Chen's data do, and no
setting of the cells' gain brings that down (D-240), so stages 2 to 4 did not run. With the reads of
D-237 and D-238 on Chen's undisturbed trials, D-228's proposal is not supported, and the lifetime
misfit stays open.

Revised, 2 November (D-242). The flattening test asked the proposal's other half, whether the
one-line instrument reads the landscape flatter than it is. On the existing v2 twins, the same fit
on the decoded positions and on the ball's own, put in the decode's units, says it does not
(`reports/toy/toy_flattening_d242.md`). The decoded wells come out deeper, the right well three to
seven times the ball's on two_wells, slope_barrier and cue_driven, and the decode finds two wells
where single_well and line hold one or none. The read sigma sits at or a little below the ball's,
the median ratio 0.86 to 0.94 over the truths, and at the same sigma the lifetime of the decoded
fit does not differ from the true fit's within the intervals. So neither half of D-228's proposal
holds on the evidence so far: activity does not inflate the read noise (D-237 to D-241), and the
decode does not flatten the read landscape (D-242). The two-axis instrument has no misfit left to
correct on these grounds and stays on hold. Two limits: D-242 used the realistic v2 toy's own
landscapes and the shared fit on binned pairs, not Chen's store through the grid filter, which
models the measurement and so should bend it less, and the twins' sigmas are Chen's, not those of
the lifetime Inagaki's slope implies. What it adds for any instrument read through a decode: wells
can be made by the decode, so a store's wells are believed only when the controls without them
fail to show them (section 5).

Revised, 3 November (D-257). Three failures of the one-line instrument, set side by side in
section 0, make the instrument's case, and its first requirement becomes a time-resolved plan
axis, with the second axis, activity, after it. No code until Aarushi has read this. A fourth
failure joined them the same day, the coordinate's level, when D-258's reset points read as raw
positions landed on the wrong side of the engine's hill (D-258, D-260).

## 0. The instrument's case: four failures side by side

Each of the four reads the plan on one axis, the choice direction built from the training trials
over the delay's last 600 ms with its last 100 ms set to plus and minus one, and each fails where
the plan is read away from where and when that axis was built.

| | what was asked | what the one-line axis gave | what it shows about the axis | record |
|---|---|---|---|---|
| crossings | is a confident crossing of the hill a switch | Chen's trials whose filtered posterior at the go cue puts 0.8 or more beyond the hill lick wrong on 63.9% (60.2 to 67.4) of them, against 95.9% (94.7 to 97.0) on twins through the same decode and filter, and 24% of Chen's trials fall there against 17% of the twins' | the basin boundary is not a point on this axis: it carries variability the plan does not, or reads its confidence too high, and the test does not separate the two | D-251 |
| production | when does the cue place the plan | the gap between the sides rises late, on Chen 0.11 of its go-cue value halfway through the sample and 0.37 at the delay's start, and a pull from the cue's onset cannot be fitted to it, both sides sitting at a common offset near -0.4 before the cue | the plan's arrival on a late-delay axis mixes the plan forming with the plan turning onto the axis, and the axis read before the plan exists gives an offset and not a plan | D-213, D-256 |
| level | what a position means early in the trial | before the cue both sides sit at a common offset, -0.44 and -0.40 on Chen, -0.40 and -0.31 on Inagaki and -0.85 and -0.98 on Finkelstein, and at the end of 000363's early light its undisturbed sides sit at -0.435 and -1.168, so the per-side production fit and the reset points read as raw positions both landed on the wrong side of the engine's hill, and read again as shares of the undisturbed gap the reset points come out wide, the gap being small there | the axis's level drifts through the trial, sitting below zero early in it on every dataset, so a raw position read early is not a place between the engine's wells, and the gap that would scale it has not opened | D-256, D-258, D-260 |
| starts | where is the plan when a perturbation meets it | read at the light's or the pulse's onset, the posterior puts the plan beyond the hill on about 40% of trials, 39.5% at Inagaki's light onset, and Finkelstein's plain errors end on the lick's side 57.2% of the time against 84.5% for correct trials, so the gates that started from the posterior failed at the read sigma and at the behavioural sigma alike | early in the delay the axis reads the plan weakly, so starts taken from it put the plan near the middle | D-169, D-196, D-215, D-253 |

The thread through them is the one the lifetime's tests left: what the one-line axis reads as noise
is partly variability on the axis that the plan does not carry, so the read sigma is not the sigma
that crosses, and behaviour asks for 0.453 of it (D-247, D-251 to D-253). Chen's early and late
decoders correlate at 0.84 (D-225), so the code turns through the trial, and one axis built late
serves the late delay and little else.

So the requirements, in order:

1. A time-resolved plan axis. The choice direction read at each time from the trials around that
   time, so that the plan is read on the axis of its own moment through the sample and the delay,
   and its position at the cue's onset, at a perturbation's onset and at the go cue are each read
   on an axis built for that time. It is accepted only if the three failures above are run again
   through it and each moves toward its twins' yardstick: the crossing test's top bin toward the
   twins' share, the gap's rise toward a form the cue's pull can be fitted to, the posterior at a
   perturbation's onset toward the instructed side on trials the mouse got right, and the
   undisturbed sides' level held steady through the trial, so that a position read at any time is
   a place between the wells. The twins for
   that test need a code that turns through the trial, which v2's twins do not have.
2. The second axis, activity, as sections 1 to 7 set it out, on top of the time-resolved plan axis.

## 1. The state

Each hemisphere's state is two numbers, built from that hemisphere's own units.

- Activity level, a. Each unit's rate is z-scored against its own undisturbed trials, and a is
  their mean across the hemisphere's units in each bin, every unit weighted alike. It carries what
  moves all units together: arousal, the ramp the whole population shares, and silencing.
- Choice, c. The choice mode as the reproductions built it, the lick-right less lick-left mean
  rate over the delay's last part, then made orthogonal to a's direction in the hemisphere's
  space of units, so that a change in a alone moves c by nothing.

The plan is read on c. a is read beside it and is never folded into c. A dataset with one probe of
unknown hemisphere, Inagaki's, has one plane. Chen has two, one per hemisphere, read together. In
000363 each probe's ALM units give their own plane.

The read in the plane keeps the rules the reproductions kept: positions in each bin from linear
projections, the per-trial decode and filter run on c alone once a is known, and no held-out
outcome until a registered test scores it.

The plane is the decomposition Inagaki 2019 and Finkelstein 2021 used, a choice mode and a
non-selective second mode, made per trial. Inagaki's methods build the coding direction and then,
from "the first three eigenvectors" of an SVD of "a n × trial-number matrix" at each time point
"averaged over the last 600 ms of the delay epoch", a first vector whose projection "resulted in
non-selective ramping activity", called "a ramping mode (RM)", with all of them "rotated using the
Gram-Schmidt process to be orthogonal to CD and to each other". Finkelstein's build a Choice mode
and "a non-selective Ramping mode" from "the difference in trial-averaged spike rate (but pooling
together both lick-left and lick-right trials)" "during the last 0.5 s of the Delay epoch versus
the 0.5 s that preceded the sample epoch", and "The modes were orthogonalized to each other using
a Gram-Schmidt process" "in the following order: Choice, Ramping, Stimulus mode." Both papers read
the two modes on trial averages, Finkelstein's one use per trial being "the ramping-mode
projection averaged in a 0.4 s time window ending before the onset of the distractor", and here c
and a are read on every trial through the filter. Two differences are named, as the reproductions
name theirs. a weights every unit alike, where Inagaki's second mode weights each neuron by the
leading direction of trial-to-trial variance and Finkelstein's by its own change from before the
sample to the delay's end, so a and their modes part where units move in opposite directions. And
the order is reversed. Both papers keep the choice mode as built and make the second mode
orthogonal to it, which leaves in the choice projection whatever part of the activity level lies
along it, and that part is what D-228's proposal is about, so here c is made orthogonal to a. The
reversal is deliberate and is D-228's hypothesis put to work: made orthogonal to activity, choice
no longer carries the population's loudness into the plan's reading. Being a hypothesis, it is
tested and not assumed (D-232). The toy runs both orders on the same twins, theirs with the
second mode made orthogonal to the choice mode and ours with c made orthogonal to a, and the
acceptance table of section 7 decides which order the instrument uses. The reproductions keep
the authors' order, since they are reproductions. The quotes are from the bioRxiv texts as
fetched: Inagaki, 10.1101/203448 version 2, Methods "Coding
direction analysis", and Finkelstein, 10.1101/2019.12.14.876425 version 1, Methods "Population
dynamics in neural activity space" and "Single-trial analyses of the Ramping mode".

A dated change, 31 October (D-237). Before the toy runs, the one-line axis's loading on a was read
on Chen's undisturbed trials with a defined four ways: the equal-weight mean above, Finkelstein's
Ramping mode, and Inagaki's ramping mode read uncentred and centred within side, the authors' three
made orthogonal to the choice mode (`reports/bio/chen_fit/exploratory_activity_axis.md`,
`reports/bio/chen_fit/exploratory_activity_modes.md`). None accounts for more than about 6% of the
one-line steps' variance at the median, and taken off each session's read variance in full the
largest moves the pooled read sigma from 1.513 to 1.401, where the mice's lifetime needs about
0.78. As a bound, the one-line steps were then regressed on every direction off each hemisphere's
choice mode, the leading components of its trial-to-trial variance, fitted on half the trials and
applied to the other (D-238, `reports/bio/chen_fit/exploratory_nonchoice_bound.md`). That takes the
pooled read sigma at most to 1.110 and the median to 0.902, and since those directions can hold plan
the choice mode misses, no activity-like axis could take it further. Which a the toy carries, if it
is built, waits for Aarushi's ruling.

## 2. What each perturbation looks like in the plane

From the three reproductions and the earlier records. They read the choice axis alone, so a's
values here are expectations to be measured first, and say so.

| dataset and perturbation | measured on the choice axis | expected in the plane |
|---|---|---|
| Chen, unilateral light on a hemisphere | that hemisphere keeps none of its selectivity during the light, +0.01 and +0.02 of control, and its state collapses to one place whatever the instruction, -0.01 and +0.01 of the separation on left ALM and +0.60 and +0.57 on right ALM. The other hemisphere keeps 0.46 and 0.57 of its selectivity, and both recover to 0.85 to 0.91 by the go cue (D-225) | the silenced hemisphere's a falls toward its floor, the light silencing about 90% of spikes (the paper's Photoinhibition), and its c falls to no information, the same c on both hemispheres. The two reset points of D-225 are then where low activity lands on each hemisphere's unorthogonalised axis |
| Chen, bilateral light | both hemispheres keep none during the light and 0.46 and 0.44 at the go cue (D-225) | both planes' a falls together, and with no intact hemisphere to restore it c comes back only partway |
| Inagaki, bilateral light at 0.2 and 0.3 mW | right-instructed trajectories fall from +0.48 to +0.22 and +0.13 at the end of full power, left-instructed stay near +0.09, and at light off left-instructed trials sit +0.41 and +0.49 of the separation toward the other side, recovery 471 ± 54 ms (D-222) | a falls under the light and c collapses toward one point, as on Chen. The share of left-instructed trials displaced at light off is the push the engine has to reproduce |
| Finkelstein, a vS1 distractor | in left ALM lick-left trials stay at +0.03 and +0.02 of the separation at the early and late pulses' end, and lick-right trials are pulled to +0.49 and +0.58, the early distractor's impact larger by the go cue on matched windows (D-227, `reports/bio/finkelstein_d227_window_check.md`) | not yet known whether the distractor moves a. The plane will say whether the input pulls c toward a reset point at unchanged a, or raises a and moves c through the same projection |
| 000363, early light by site | at 100 ms after light off, right-instructed trials moved -0.078, -0.376 and -0.711 at left, right and both ALM, and the toy-located forces that match them overshoot when the engine runs them, by 1.5 to 2.6 times (D-206, `reports/engine/presets.md`) | the overshoot has two candidate causes: the toy's own decode shrinking the displacement the forces were fitted to, or, under D-228's proposal, a's recovery riding on the one-line reading. The plane separates them, the displacement read on c alone with a's change taken off it |

## 3. The gate in the plane

The gate is the input's reach into c as a function of where the state sits: how far c moves per
unit of input, given the state's c and a just before the input. It is read without a model first:
the input trials binned by their pre-input c, distance from the ridge, and a, and the mean change
in c over the pulse in each bin, against plain trials from the same bins. Chen's paper reports the
gate's sign on control trials, the other hemisphere's influence weaker when choice encoding is
strong (its Figure 5E), and on the toy a gain that falls through the delay reproduces S5's fall,
grade D (D-185). In the plane both readings become one claim: the reach falls as |c - ridge|
grows, and the fall through the delay is that growth, since c ramps away from the ridge as the
delay goes on. The claim predicts that at a fixed pre-input c the reach does not depend on the
time of the input, and that is the test of it.

## 4. Noise and depth on the choice axis

With a as its own coordinate, the noise of the plan is read on c alone: the multi-lag line through
the variance of c's change against lag, on undisturbed drift trials, after c's change has been
regressed on a's change in the same bins. Under D-228's proposal this sigma is smaller than the
read sigma of 1.04 at the median and 1.513 pooled (D-226), and a smaller sigma lengthens the
lifetime: at the store as fitted, 1.07 gives 11.3 s and 1.513 gives 5.8 s
(`reports/bio/engine/depth_d226.md`). The landscape is fitted on c through the filter, its emissions
computed with a held at its observed value in each bin, so that a's swings no longer blur c. On the
v2 twins the one-line decode does not blur the landscape flat but reads its wells deeper (D-242),
so this step answers no misfit found so far. Depth
is then read on c, the rise of the potential from each well to the ridge, against 0.325 and 0.600
on the one-line fit (`reports/bio/chen_fit/exploratory_lifetime.md`). The rising hazard of D-226 is
kept as a check: the two-axis store must give it too.

## 5. The toy that validates it, before anything is fitted

Twins that carry both axes, one per session at each dataset's measured units, trials, reading
error and noise, as the v2 and v3 twins are built.

- The truth. c follows the store's equation, Chen's fitted store, with its own sigma. a follows its
  own process, a slow fluctuation around baseline from trial to trial and within it, with a
  variance set from the real undisturbed trials' a. Silencing drives a to its floor and c to no
  information over the light, an input moves c through the gate, and each cell's rate depends on
  both, a tuning on c and a gain on a.
- The controls. single_well, cue_driven and line in place of the store, as v3's toy carries them
  (D-199, D-209), each with the same a. They carry the most weight here: on the v2 twins the
  one-line decode finds two wells under single_well and line (D-242), so wells read on the store's
  twins count only where the controls' twins fail to show them.
- Both orders. Every step below runs on the same twins twice, once with the authors' order and
  once with ours (section 1, D-232).
- What it must show, in order. First, that the one-line instrument on these twins reproduces the
  misfits seen on the mice: a read sigma above the true sigma of c, a lifetime too short, and
  reset points that differ by hemisphere. Second, that the two-axis instrument recovers the true
  sigma of c, the lifetime and the depth within their intervals, and puts both hemispheres' reset
  points at no information. Third, that the controls fail where they should, single_well and line
  holding no two wells and cue_driven failing the reversed-task indexing. Fourth, that it does
  this at each dataset's size. Only then is it run on real data, and nothing is registered until
  it has.

## 6. The predictions it must get right that the one-line instrument got wrong

Each line names what the one-line instrument gave and what the data say. The two-axis instrument
passes a line only when its engine, fitted with the plane's noise and landscape, lands inside the
observed interval. Section 7 fixes each line's pass interval, and where a line here is looser,
section 7 governs.

1. The lifetime's level. The one-line store at the pooled read sigma gives 5.8 s (4.6 to 7.8) and a
   rise of 9.41 points per second in Inagaki's errors against delay, and in the engine 5.46 (4.56
   to 6.30) (D-221, D-226). The mice give 1.83 (0.88 to 2.75) within session, about 36 s. The
   two-axis engine must give a slope inside 0.88 to 2.75.
2. The hazard's shape. The mice's hazard rises through the hold, Weibull k 2.46 (1.25 to 33.9)
   (D-226). The two-axis engine's must rise too.
3. Chen's undisturbed error rate. The lifetime gave 14.82% (10.95 to 19.41) against the mice's
   17.79% (15.97 to 19.73), a hit pooled and not per session, with a rank correlation of 0.39
   (#183). With the plane's sigma per session the rank correlation must rise, since each session's
   read sigma then stops carrying its activity variance.
4. Inagaki's bilateral push. The one-line engine gives 39.1% on the wrong side at 0.3 mW and 24.1%
   with the light off, against 20.62% (16.38 to 24.66) and 13.82% (`reports/engine/presets.md`).
   The two-axis engine must hold the light-off gate and land inside 16.38 to 24.66.
5. 000363's displacements. The toy-located forces overshoot the decoded displacement 100 ms after
   light off by 1.5 to 2.6 times (`reports/engine/presets.md`). The two-axis displacements on c, and
   the reset-point pull fitted to them, must reproduce -0.078, -0.376 and -0.711 on right-instructed
   trials within their intervals.
6. Finkelstein's light-off gate. The one-line engine ends 33.4% and 28.2% of plain lick-left runs
   on the right against the mice's 15.7% (D-215). The two-axis engine must hold 15.7% inside its
   interval before any distractor is predicted.
7. The reset points. Read on the one-line axis they are -0.01 and +0.01 on Chen's left ALM, +0.60
   and +0.57 on right ALM, and about +0.1 to +0.2 on Inagaki (D-222, D-225). On c, orthogonal to a,
   both hemispheres' silenced states must sit at the same place, no information. If they do not,
   the reset point is real, a property of the circuit and not of the axis, and it enters the
   engine as a measured parameter of the direct channel.
8. The gate. At a fixed pre-input c, the input's reach into c must not depend on when the input
   arrives (section 3). If it does, the gate is a schedule in time after all, and the falling gain
   of D-185 stays as it is.

## 7. Acceptance tests

The eight lines of section 6, each with the one-line instrument's result, the measured target and
its source, and the interval the two-axis instrument must land in, fixed now (D-230).

| line | the one-line instrument's result | measured target, and its source | pass interval, fixed now |
|---|---|---|---|
| 1, the lifetime's level | the error rate's rise with delay within session, 5.46 points per second (4.56 to 6.30), from the engine at each Chen session's sigma (D-221, `reports/bio/engine/row1_reconcile.md`), from a lifetime of 5.8 s (4.6 to 7.8) at the pooled read sigma of 1.513 (D-226) | 1.83 points per second (0.88 to 2.75), Inagaki 2019's 34 random-delay sessions, within session (D-198, `reports/bio/exploratory_delay_errors.md`) | the two-axis engine's slope, by D-221's computation, inside 0.88 to 2.75 |
| 2, the hazard's shape | not computed, D-226 fitted the mice's hazard alone | Weibull k 2.46 (1.25 to 33.9) over 250 session-and-delay cells in Inagaki's 34 random-delay sessions (D-226, `reports/bio/engine/depth_d226.md`) | k fitted as D-226 fits it, to the two-axis engine's error rates in the same 250 cells, inside 1.25 to 33.9 |
| 3, Chen's undisturbed error rate | 14.82% (10.95 to 19.41) pooled from the lifetime, with a rank correlation of 0.39 with the observed share over sessions (#183) | 17.79% (15.97 to 19.73) over 13,846 undisturbed trials in 58 sessions (`reports/bio/chen_fit/exploratory_undisturbed_error.md`) | the pooled share inside 15.97 to 19.73, and the Spearman correlation over the 58 sessions above 0.39 |
| 4, Inagaki's bilateral push | 39.1% on the wrong side at 0.3 mW and 24.1% with the light off (`reports/engine/presets.md`) | 20.62% (16.38 to 24.66) at 0.3 mW and 13.82% (10.12 to 17.53) unperturbed, the paper's Supplementary Table 2 over 18 sessions (`reports/bio/crosslab/exploratory_prediction_v2.md`) | the light-off share inside 10.12 to 17.53 first, as a gate, and only then the 0.3 mW share inside 16.38 to 24.66 |
| 5, 000363's displacements | -0.204, -0.664 and -1.078 on right-instructed trials 100 ms after light off at left, right and both ALM, 1.5 to 2.6 times the observed (`reports/engine/presets.md`) | -0.078 (-0.505 to +0.365), -0.376 (-0.898 to +0.132) and -0.711 (-1.682 to -0.064) over 23 sessions' fit halves, positions only (D-206, intervals in `reports/bio/two_axis_acceptance_targets.md`) | all three inside their intervals |
| 6, Finkelstein's light-off gate | 33.4% (27.8 to 39.2) and 28.2% (23.2 to 33.5) of plain lick-left runs ending on the right, from starts at the early and late onsets' times (D-215, `reports/bio/d215/prediction.md`) | 15.7% (12.1 to 19.6), 271 of 1,727 plain lick-left trials in 49 sessions (D-215, interval in `reports/bio/two_axis_acceptance_targets.md`) | both shares inside 12.1% to 19.6% |
| 7, the reset points | Chen's silenced hemisphere at -0.01 and +0.01 of the separation on left ALM and +0.60 and +0.57 on right ALM, right less left +0.58 averaged over the two instructed sides (D-225), and about +0.1 to +0.2 on Inagaki (D-222) | none yet on c. Chen's unilaterally silenced trials in the plane, positions averaged as D-225 averaged them, no outcome | the right less left difference of the silenced hemispheres' c over the light, as a share of the separation, with a 95% interval over resamples of sessions that holds 0 and ends below +0.58 |
| 8, the gate | a gain falling linearly through the delay to 0.1 of its start (`gate.ratio`, grade D, D-185), so at the late pulse's middle 0.51 of the early one's on Finkelstein's 2.0 s delay | none yet. Finkelstein's early and late Full distractor trials in the fit half, binned by pre-input c, against plain trials from the same bins (section 3) | the late to early ratio of the reach matched on pre-input c, with a 95% interval over resamples of sessions that holds 1 and excludes 0.51 |

The order is fixed. The two-axis toy comes first, on twins carrying both axes (section 5). It must
reproduce the one-line instrument's misfits on those twins, a read sigma above the true sigma of
c, a lifetime too short and reset points that differ by hemisphere, and then recover the true
values within their intervals, with the controls failing where they should. Only then is anything
fitted on real data, and then against this table. The toy's build waits for Aarushi's word after
she has read this design.

Every line passes when the two-axis engine's value, or for lines 7 and 8 the plane's measurement,
lands in the last column's interval. The intervals are fixed at the commit that adds this section
and move only by a new decision row made before any two-axis result is read. Every line's result
is reported, passing or not.

The lines do not all count the same way, as Aarushi ruled (D-232). On lines 1, 3, 4 and 6 the
one-line instrument's value falls outside the interval, and line 2 was not computed for it. The
two-axis instrument is accepted when it passes lines 1 to 4 and 6. Line 5 does not tell the two
instruments apart: the one-line engine's three displacements already sit inside the intervals,
which are wide at 23 sessions, so it stays as a check the two-axis engine must not fail, and the
overshoot it was written for is read only as a point comparison. Lines 7 and 8 are measurements
that set the engine's form rather than accept or reject the instrument. If line 7 fails, the
reset point is real and enters the engine as a measured parameter of the direct channel. If line
8 fails, the gate stays a schedule in time and D-185's falling gain stays as it is.

Both orders of section 1 are fitted and scored against the table, and D-234 sets which the
instrument uses. If neither order passes lines 1 to 4 and 6, the instrument is not accepted, the
table records which lines failed under each order, and nothing is fitted on real data until a
dated change to the design has been made and the toy rerun. If only one order passes, the
instrument uses it. If both pass, it uses the authors' order, since precedent wins a tie, and ours
is kept beside it as a sensitivity, for the reason D-228 gives, unless ours passes the same lines
with every interval narrower, the two-axis engine's own 95% interval on each line's value, and
then it uses ours and the design says why.
