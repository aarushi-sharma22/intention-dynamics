# The mouse: a store, two channels, and what the data can say

Draft of the paper's mouse section, from the parameter table (`docs/bio/engine_parameters.md`),
the prediction table (`docs/bio/engine_predictions.md`) and the claims table (section 11 of
`docs/bio/phase1_v3_design.md`). Every number names its record. Registered results are called
registered, exploratory readings exploratory, and findings on the toy are findings about the model
on the toy, not about mice. The engine as it stands is tagged engine-mouse-v1 (D-216).

## The equation and its parts

The engine carries a planned lick through the delay as one position z on a plan axis:

dz = f(z) dt + d(t, z) dt + G(t) s (p - k (z - r)) dt + sigma dW.

f is the store, the landscape that holds the plan. In mouse v1 it is the shared store fitted to
the fit half of Chen 2021's 58 standard-task sessions with a sigma, a cubic spline on the decode's
rescaled axis (`reports/bio/chen_fit/runs/chen_fit.json.gz` at 650ea8e). It has stable points at
-1.509 and +1.491, an unstable point, the ridge r, at -0.257, and a third stable point at +3.506
beyond a second hill at +2.897. The rise of the potential from each plan well to the ridge is
0.325 on the left and 0.600 on the right (`reports/bio/chen_fit/exploratory_lifetime.md`). The
landscape is static through the delay. The ball reflects at the fitted range, -5.18 to +4.04.

sigma is each session's read sigma, the multi-lag noise of its undisturbed drift trials, taken as
the model's sigma on every dataset (D-184). Its median over sessions is 1.04 on Chen, 1.66 on
Inagaki 2019, 0.80 on Finkelstein 2021 and 1.29 on the model-based set of 000363. The side is read
at the ridge at the go cue, or at the go cue plus the median first-lick latency where a dataset
gives it, 0.284 s on Finkelstein (D-174). Mouse v1 starts each run at its instructed side's stable
point at the delay's start and holds it there through the sample, as D-183 held the Finkelstein
twins on Chen's store, so production is a measured row of its own and not a simulated epoch.

d is a direct perturbation and the last term an input perturbation, the two channels of the next
section. Every part carries a grade: A for a measurement on held-out trials under a registered
rule, B for an exploratory measurement on unlocked data, C for published behaviour quoted, D for a
value located on the toy and E for the literature alone. The store's shape, the noise, the
lifetime, production, readout and the input channel's push and pull are B. The gate's schedule is
D. The depth schedule and the compensation between hemispheres are E. Grade A holds only the
registered held-out results of the next sections.

## Two perturbation channels and the claim that follows

The engine names two kinds of shove on the ball and keeps them apart in every table and figure
(D-217).

A direct perturbation moves the state without passing through the gate. Silencing pins it. On
Inagaki's bilateral light at 0.3 mW it is a pull toward zero, dz = -g r(t) z dt under the light's
profile, with g 1.997 per second (1.433 to 2.824) from stable-point starts and 0.414 (0.172 to
0.678) from posterior starts (`reports/bio/crosslab/exploratory_prediction_v2.md`). On 000363's
early light it is a constant force per site, -0.52, -1.61 and -2.51 at left, right and both ALM,
located on the toy twins to match the fit half's displacement 100 ms after light off, which is
measured at -0.078, -0.376 and -0.711 on right-instructed trials (D-206).

An input perturbation is a second instruction entering through the channel the cue came through,
so whether it moves the ball depends on the gate's gain G(t) at that moment. Finkelstein's
distractors pin it. Their decoded displacement 100 ms after the pulse moves both sides toward the
middle, lick-left trials by +0.13 to +0.29 and lick-right trials by -0.20 to -0.80 over 4,168
fit-half trials (`reports/bio/d215/prediction.md`), which no signed push gives. The input channel
therefore has two parameters, a signed push p and a pull k toward the ridge, both scaled by the
gain and by a Mini pulse's share s (D-218). Fitted jointly to those displacements under D-206's
rule from the instructed stable points, p is -0.441 per second (-0.717 to -0.184) and k is 1.357
(1.107 to 1.616), and every cell takes its measured sign (D-220,
`reports/bio/engine/input_form_stable.md`). The same fit from each trial's posterior starts left
every lick-left cell with the wrong sign, because at the onset both instructed sides' posteriors
sit left of the ridge (D-219).

The claim that follows: inputs act on a held goal only through the gate, direct shoves act
regardless, and both are resisted by the same margin and lifetime. A competing internal goal is an
input toward the other well through the same channel, not a second ball. The claim is the
engine's. No test has yet set the two channels against one margin and lifetime on real data.

## The instrument and its controls

Positions are never observed. They are read through a decoder fitted to each session's undisturbed
trials: tuning curves on a 401-point grid, a coding direction trained on half of each side's
correct trials, and a rescaling that puts the training trials' last 100 ms at +1 and -1. A grid
forward filter turns the bins' likelihoods into a posterior over position, and a session's reading
error R and sigma come from the variance of the decoded position's change against lag (D-123,
D-125, D-144). Each held-out set is locked by a hashed list before anything is fitted: Inagaki's
by v1's section 5, Chen's by D-157, Finkelstein's by D-188 and 000363's by D-204.

The controls are of three kinds. Rival landscapes, single_well, cue_driven and line, the flat
continuum, are fitted beside the store on every dataset (D-199). Toy twins built at each dataset's
measured blur, noise, units and trials show whether a test has power before it is registered
(D-199). A light-off gate checks an engine's undisturbed error rate before its perturbed prediction
is read (D-169, D-200).

The instrument has a measured weakness. Its coordinate holds the plan weakly on error trials:
57.2% of Finkelstein's plain incorrect trials end on the side of the lick made, against 84.5% of
its correct ones, and on Chen 59.1% against 81.0% (D-196). The decomposition in the Finkelstein
draft's Known limits proposes that the rest are non-switch errors, licks that do not follow the
position. A logistic readout with a lapse rate at
each end gives about 12% of licks far from the ridge on either side not following the position,
on Chen and on Inagaki (`reports/bio/engine/readout.md`).

## The two registered tests, their clauses and their faults

v1 scored the store on Inagaki 2019's held-out silenced trials under prereg-bio1-v1. On 503 trials
in 19 sessions its margin over single_well was -107.6 (-161.3 to -61.9) and over cue_driven 11.8
(-45.8 to 66.5), and it failed (D-131, `reports/bio/inagaki_fit/results_note.md`). Beside it the
ratio of single_well's fitted pull to the pull reading blur alone gives had a median of 1.01, so
the result was about the instrument at that reading quality and not about the landscape. D-199
named this fault on 29 October: the instrument was blind at Inagaki's blur.

v2 scored the store on Chen 2021's held-out silenced trials under prereg-bio1-v2, tagged on 24
October. It failed both parts of one rule (D-165). Its margin over cue_driven, 5.4 (-115.2 to
117.9), was not clear of zero, and its fit held three stable points where the rule asked for
exactly two (D-163). Two of its outcomes, registered before scoring, came out as they were
written: the margin over single_well, 155.9 (47.2 to 264.3), clear of zero, and the reversed-task
secondary, where the well indexed by the instructed lick beat the well indexed by the pole by 957.9
(687.6 to 1,316.7) over 54 sessions, so the well follows the plan. The two failed clauses are
recorded as design faults, dated 30 October (D-211). The standard task does not separate the store
from cue_driven, so that clause tested what the data could not show. The count of exactly two
stable points was kept after a third had appeared on the fit half, so that clause failed on a part
of the landscape beyond the plan's wells (D-163, D-199).

v3 split the store's four claims into separate tests on data no test had scored (D-199). On
000363's early light, the only condition where the pooled mixture separated the store from its
rivals on the toy failed its one replication, +13.7 (-1.1 to +35.3), and v3 there closed as not
registrable (D-210, D-211).

## The lifetime and the cross-lab slope

Between its two plan wells the store's escape time, each session's median at its own sigma averaged
over 57 sessions, is 27.7 s (19.5 to 36.0), with the session flagged for its noise ratio left out
(`reports/bio/chen_fit/exploratory_lifetime.md`). From it the share of Chen's undisturbed trials
that should switch by the go cue is 14.82% (10.95 to 19.41), against the mice's 17.79% (15.97 to
19.73), a hit pooled over sessions and not per session, where the rank correlation with the
observed share is 0.39 (`reports/bio/chen_fit/exploratory_undisturbed_error.md`).

Carried to a dataset it was not built from, the store predicts how fast errors rise with delay on
Inagaki's 34 random-delay sessions. The mice's error rate rises 1.83 points per second within
session (0.88 to 2.75) and 2.72 pooled over sessions (1.69 to 3.61)
(`reports/bio/exploratory_delay_errors.md`). The engine, run at each Chen session's sigma in turn
and read at the ridge at each delay, predicts 5.46 within session (4.56 to 6.30), a miss with the
prediction above (D-221, `reports/bio/engine/row1_reconcile.md`). The figure first recorded as a
hit, 2.38 (1.85 to 3.31), came from the mean lifetime, which is the wrong summary for a pooled
error rate: averaging the sessions' switched shares weights the fast sessions, whose lifetimes have
a harmonic mean of 6.5 s against the arithmetic 27.7 s. From each session's lifetime pooled the
same way the slope is 6.90 (5.39 to 8.61), and the engine sits below it because a ball that crossed
the ridge can come back before the go cue. The level is offset as well, 16.8% at 0.3 s against 3.8%
from the engine, since the store predicts switches alone.

## Production and readout as measured

Production is the cue placing the ball. Read through the filter on undisturbed trials under Chen's
store, the two instructed sides' mean positions separate by half their gap at the go cue 0.56 s
into the delay on Chen (0.47 to 0.66) and 0.22 s on Inagaki (-0.17 to 0.70), and by 90% at 1.30 s
(1.15 to 1.42) and 1.08 s (0.38 to 1.69) (D-213, `reports/bio/engine/production.md`). The
coordinate's direction is set at the delay's end, so the curve reads when activity reaches that
direction, not when a plan first forms. Beside it, Finkelstein's late-binding numbers on one
session's lick-left trials: a strong distractor before the sample ends 97% of them in a right lick,
one early in the delay 64% and one late in it 40%, against 37% with none
(`docs/bio/scouting_finkelstein2021.md`), and the paper reports that "strong early-delay
distractors often resulted in a right lick" while "late-delay distractors did not affect
behavior". Production reads as a curve with an input channel acting on it.

Readout is the comparator from position to lick. The share of right licks against the posterior
mean at the go cue fits a logistic with slope 1.05 per unit of the coordinate on Chen (0.81 to
1.33) and 1.01 on Inagaki (0.71 to 1.38), midpoints within 0.05 of zero (D-214,
`reports/bio/engine/readout.md`). The slope folds the posterior's own reading error into the
comparator's precision and understates it. With a lapse rate at each end it rises to 2.48 on Chen
(2.05 to 2.92) and 2.11 on Inagaki (1.43 to 3.09).

## The gate on the toy

On Finkelstein toy twins built on Chen's store, only a push whose gain falls through the delay
reproduces S5's fall from the early to the late distractor. At a gain falling to a tenth of its
start, at the instruction cue's strength, the flip share falls 22.8 points, 66.5% to 43.7%, against
S5's 24 points, and no deepening of the store gives any fall (D-185,
`reports/toy/toy_finkelstein_store_sweep.md`). Through the path test the gate form beats a gain
that holds by a penalised margin of 342.7 (117.8 to 659.0) on 32 twins (D-186, D-187). This is a
finding about the model on the toy. The gain was located there to give S5's fall, and S5 is one
fit-half session.

At the push Finkelstein's own fit half gave the gate form, 0.0341 times the cue, the same truth
falls 0.6 points and the gate form's margin is -0.7 (-4.2 to +1.9), so the gate test is
underpowered on this dataset through this instrument and its preregistration was not tagged
(D-190, D-196). The gate stays grade D. What would measure it is in the last section but one.

## Depth, static by the curve's shape

A store that deepens through the hold makes switching slow, a hazard that falls with delay. On
Inagaki's 34 random-delay sessions, each with its own share of errors no switch makes, a Weibull
hazard fits k = 2.46 (1.25 to 33.9) and beats a constant hazard by a likelihood ratio of 6.92 (p =
0.009), and k falls below 1 in 1.1% of resamples of sessions, so the hazard rises through the hold
where deepening would make it fall, as a static store's does while a ball leaves its well
(`reports/bio/engine/depth_d226.md`). A mixture of trials with different hazards would pull the
pooled hazard down, not up, so it does not explain the rise. On Chen the spread of the filtered
positions grows through the delay, +0.737 per second on lick-left trials and +0.700 on lick-right,
where a deepening store would pull it in (D-197). What the static store does not fit is the level.
At the pooled read sigma, 1.513, the shared store's lifetime is 5.8 s (4.6 to 7.8) and predicts a
rise of 9.41 points per second (7.49 to 11.34) against the mice's 1.83, and the slope the mice show
needs a lifetime near 36 s by the same formula. So the read sigma overstates the noise that moves
the plan, or the store's barrier is higher than the fit gives, and behaviour supports neither the
shared fit's lifetime nor the sessions' lifetimes pooled (D-223, D-226). On the toy, deepening
Chen's store tenfold over the delay leaves the distractor flips where they were and the path test
cannot see it, depth over neither +1.1 (-35.4 to +34.6), because the store's pull is weak where the
plan sits (D-185, D-186). The engine holds depth static, now grade B.

## The identifiability rule

Two wells are distinguishable from persistent starting points only through a push whose
displacement is intermediate, one that leaves the trials near the ridge, so that a store splits
them between its wells while a flat landscape keeps them together at one displaced place (D-210).
A push too weak leaves both landscapes' trials on their own side, and one too strong carries both
across. A dataset without an intermediate condition cannot test the claim of more than one resting
state through any instrument. Read the same way on each fit half, as a share of the gap between
the two sides' undisturbed means 100 ms after light off, with 0.25 to 0.75 counted as
intermediate (`reports/bio/intermediate_conditions.md`):

| dataset | intermediate conditions | share of the gap |
|---|---|---|
| 000363 | right ALM, right-instructed | +0.37 |
| Chen 2021 | both ALM at 13.7 mW, left-instructed and right-instructed, left ALM at 4.4 mW right-instructed, right ALM at 4.4 mW left-instructed | +0.30, +0.55, +0.35, +0.25 |
| Inagaki 2019 | both ALM at 0.2 mW and at 0.3 mW, left-instructed | +0.35, +0.69 |

Chen's and Inagaki's conditions were read after their data were scored, so they are for the
record only.

## The open problem: the lifetime's level

Recorded as the open problem the next instrument must resolve (D-228). Read through the one-line
instrument, Chen's shared store at the pooled read sigma, 1.513, has a lifetime of 5.8 s (4.6 to
7.8), while the slope of the mice's errors against delay, 1.83 points per second within session,
implies about 36 s, and the hazard of switching rises through the hold (D-226). The proposal, not a
finding: variance in the population's overall activity level, projected onto the choice axis,
inflates the read noise and flattens the read landscape, so that the store looks shallower and
noisier than the plan is. A second axis for activity level, per hemisphere, would take that variance
off the choice axis (`docs/bio/two_axis_instrument_design.md`).

Tested before and in the two-axis toy, the proposal is not supported (D-237 to D-241). On Chen's
undisturbed trials no activity axis of four carries more than about 6% of the one-line steps'
variance, and every direction off the choice mode together takes the pooled read sigma at most from
1.513 to 1.110, where the lifetime the mice imply needs about 0.68. Twins whose a matches Chen's in
its own statistics load it onto the one-line read about three times harder than Chen's data do, and
no setting of the cells' gain brings that down, so the toy stopped at its first stage. The lifetime's
level stays open.

## The prediction table

Every prediction the engine has made on data it was not built from (`docs/bio/engine_predictions.md`):

| predicted | result | read as |
|---|---|---|
| the rise of the undisturbed error rate with delay on Inagaki, from the engine at Chen's sessions' sigmas | 5.46 points per second (4.56 to 6.30) against 1.83 within session (0.88 to 2.75) | a miss with the prediction above, exploratory (D-221) |
| the wrong-side share under bilateral silencing at 0.3 mW on Inagaki, from Chen's store and a push fitted on Inagaki's positions | from posterior starts the light-off gate failed, 44.46% against 13.82%. From stable-point starts 34.46% (28.44 to 40.60) against 20.62% | not a prediction, and a miss with the target below, exploratory |
| S5's early-over-late fall, from Chen's store and a falling gain | 22.8 points against 24 | reproduced on the toy, not a held-out prediction |
| Chen's undisturbed error rate, from the lifetime | 14.82% against 17.79% | a hit pooled, not per session, exploratory |
| Finkelstein's early-delay and late-delay flip shares on the score half, from Chen's store, each session's sigma, the falling gain and the fit half's push | the light-off gate failed, 33.4% (27.8 to 39.2) and 28.2% (23.2 to 33.5) against the mice's 15.7% | registered (D-215), not a prediction |

The registered row closed as not a prediction, with the gate's result and the coordinate's reason
(D-218). The engine with no pulse ended about twice the mice's share of plain lick-left runs on the
wrong side, through starts read by a coordinate that holds the plan weakly on Finkelstein. On toy
twins at the same size and push the same gate held, so the failure sits in the real starts. Had
the gate held, the width that rules out a gain that holds was 1.4 points at the early onset and
1.2 at the late, against intervals about 10 points wide, so no observed share could have counted
as a hit (D-201, `reports/toy/toy_finkelstein_d215_width.md`). These rows say where this engine
can and cannot predict.

Mouse v1 run on the experiments it was built from does not yet reproduce most of them
(`reports/engine/presets.md`). At Inagaki's 0.3 mW it gives 39.1% on the wrong side against
20.62%, and 24.1% with the light off against 13.82%. On Finkelstein's lick-left trials it gives
19.5% right licks after an early distractor and 18.1% after a late one, against S5's 64% and 40%.
Four presets are refused for parameters without a row: Chen's two lights, Inagaki at 0.2 mW and the
distractor before the sample.

## The experiment the engine asks for

One experiment would measure what the engine now takes from the toy or the literature, in the
same animals. Graded silencing at several powers, so that some condition leaves the trials near
the ridge and the identifiability rule can be met. The light switched off with half a second of
the delay remaining, so that recovery and flips separate before the go cue. Graded input
perturbations at several timings, so that the gate's gain schedule is measured and not located,
and the two channels are set against one margin and lifetime. Delays of several seconds, so that
the lifetime and any deepening move the error rate by more than its noise. Recording at
Neuropixels resolution, so that the coordinate holds the plan on error trials and the starts the
predictions draw are the animals' own.

## What the fly and monkey slots will be asked first

The engine has empty slots for the fly and the monkey, and it refuses to run them until their rows
exist. Each will be asked the same three questions first. What shape the landscape is, how many
resting states it has along the plan axis and where. Whether the same equation holds, one position
carried through the delay by a landscape, noise and two kinds of shove. And whether both channels
exist, a direct perturbation acting regardless and an input acting only through a gate, fitted from
the start with the input's two parameters, a signed push and a pull toward the ridge (D-218).
