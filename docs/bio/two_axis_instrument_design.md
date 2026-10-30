# The two-axis instrument: design

A design, written before any code (D-229). Nothing here has been run. It answers the open problem
of D-228: read through the one-line instrument, Chen's store has a lifetime of 5.8 s where the
mice's errors imply about 36 s, and the proposal that variance in the population's activity
level, projected onto the choice axis, inflates the read noise and flattens the read landscape.
Every number cited names its record.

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
computed with a held at its observed value in each bin, so that a's swings no longer blur c. Depth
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
  (D-199, D-209), each with the same a.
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
observed interval.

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
