# The mouse: a store, two channels, and what the data can say

Draft of the paper's mouse section, from the parameter table (`docs/bio/engine_parameters.md`),
the prediction table (`docs/bio/engine_predictions.md`) and the claims table (section 11 of
`docs/bio/phase1_v3_design.md`). Every number names its record. Registered results are called
registered, exploratory readings exploratory, and findings on the toy are findings about the model
on the toy, not about mice. The engine was first tagged engine-mouse-v1 (D-216) and on main
engine-mouse-v1-main (D-255). This draft describes it as D-259 left it, after its closing test on
000363's late light (D-264).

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

sigma is the behavioural sigma: each session's read sigma, the multi-lag noise of its undisturbed
drift trials (D-184), times one factor, 0.453 (0.341 to 0.614), the factor at which the ball's
error curve against delay fits Inagaki's (D-247, D-253). The read sigma's median over sessions is
1.04 on Chen, 1.66 on Inagaki 2019, 0.80 on Finkelstein 2021, 1.29 on the model-based set of
000363's early light and 1.65 on its late light. The side is read at the ridge at the go cue, or at
the go cue plus the median first-lick latency where a dataset gives it, 0.284 s on Finkelstein
(D-174), and the comparator's measured lapses send a share of licks to the other side whatever the
plan holds, 0.122 and 0.127 on Chen and 0.124 and 0.109 on Inagaki, Chen's borrowed for Finkelstein
and for 000363's late light (D-214, D-253). Mouse v1 starts each run at its instructed side's stable
point at the delay's start and holds it there through the sample, as D-183 held the Finkelstein
twins on Chen's store, so production is a measured row of its own and not a simulated epoch.

d is a direct perturbation and the last term an input perturbation, the two channels of the next
section. Every part carries a grade: A for a measurement on held-out trials under a registered
rule, B for an exploratory measurement on unlocked data, C for published behaviour quoted, D for a
value located on the toy and E for the literature alone. The store's shape, the read noise, the
lifetime, production, readout and the lapses, the direct channel's rates, the input channel's push
and pull and the depth held static through the delay are B. The behavioural factor is C. The gate's
schedule is D. The depth built across trials and the compensation between hemispheres are E. Grade
A holds only the registered held-out results of the next sections.

## Two perturbation channels and the claim that follows

The engine names two kinds of shove on the ball and keeps them apart in every table and figure
(D-217).

A direct perturbation moves the state without passing through the gate. Silencing pins it. In
mouse v1 it takes one form on every dataset, a pull toward the middle of the coordinate under the
light's profile, dz = -g r(t) z dt (D-253, D-259). Its rate g is fitted for each condition as the
cross-lab spec fitted Inagaki's: each fit-half silenced trial's decoded bins under the light, read
through the grid filter from its instructed side's stable point with Chen's store as the drift and
the session's read sigma (D-169, D-261). Inagaki's bilateral light gives 1.997 per second (1.433 to
2.824) at 0.3 mW and 2.381 (1.661 to 3.458) at 0.2 mW. Chen's gives 0.625 (0.532 to 0.777) on both
sides at 13.7 mW, and 1.592 (1.407 to 1.818) and 1.176 (0.888 to 1.447) at left and right ALM at
4.4 mW. 000363's early light gives 0.130, 0.561 and 0.000 at both, left and right ALM, and its late
light 0.000, 0.000 and 0.187 (`reports/bio/engine/pull_g_d261.md`,
`reports/bio/engine/map_late_d259.md`). g is a phenomenological rate of the decoded collapse, read
where the decode reads the silenced population and not the plan (D-259). A pull toward a measured
reset point, adopted on two datasets (D-224, D-258), missed every development row it ran on, read
as raw positions or as shares of the undisturbed gap (D-260), and stays in the record as a
secondary. The constant force per site that D-206 located on the toy for 000363's early light is
retired.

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
observed share is 0.39 (`reports/bio/chen_fit/exploratory_undisturbed_error.md`). The engine at the
behavioural sigma with the lapses gives 15.20% (14.04 to 16.60), and that hit is lost (D-253).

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
from the engine, since the store predicts switches alone. From D-253 on this curve is a
calibration and not a prediction, since the behavioural sigma is set from it.

## Production and readout as measured

Production is the cue placing the ball. Read through the filter on undisturbed trials under Chen's
store, the two instructed sides' mean positions separate by half their gap at the go cue 0.56 s
into the delay on Chen (0.47 to 0.66) and 0.22 s on Inagaki (-0.17 to 0.70), and by 90% at 1.30 s
(1.15 to 1.42) and 1.08 s (0.38 to 1.69) (D-213, `reports/bio/engine/production.md`). The
coordinate's direction is set at the delay's end, so the curve reads when activity reaches that
direction, not when a plan first forms. Letting the engine produce the plan itself, a pull from the
cue's onset toward the instructed well, could not be fitted to the gap's rise, and the attempt was
closed as stopped (D-256). Beside it, Finkelstein's late-binding numbers on one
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

After the go cue the delay's separation on its own coding direction falls to one half within 0.28 s
on Chen and 0.37 s on Inagaki on correct trials, the collapse after the lick reproduced on this axis
and read with the delay's direction in another epoch (D-287). On no-lick trials the delay held 0.07
of the correct trials' separation over 706 of Chen's trials, so no plan was held where no lick
followed.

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
its own statistics load it onto the one-line read about three times harder than Chen's data do,
and no setting of the cells' gain brings that down, so the toy stopped at its first stage. The
lifetime's level stays open.

## The prediction table

Every prediction the engine has made on data it was not built from, as each row now reads
(`docs/bio/engine_predictions.md`):

| row | predicted | result | read as |
|---|---|---|---|
| 1 | the rise of the undisturbed error rate with delay on Inagaki, from the engine at Chen's sessions' sigmas | 5.46 points per second (4.56 to 6.30) against 1.83 within session (0.88 to 2.75) | a miss with the prediction above, exploratory (D-221), and from D-253 on a calibration |
| 2 | the wrong-side share under bilateral silencing at 0.3 mW on Inagaki, from Chen's store and a push fitted on Inagaki's positions | at the behavioural sigma with the lapses, from posterior starts the light-off gate failed, 43.43% against 13.82%, and from stable-point starts 28.61% (22.25 to 37.04) against 20.62% | not a prediction, and a miss with the target below, exploratory (D-253) |
| 3 | S5's early-over-late fall, from Chen's store and a falling gain | 22.8 points against 24 | reproduced on the toy, not a held-out prediction |
| 4 | Chen's undisturbed error rate | 14.82% from the lifetime and 15.20% (14.04 to 16.60) from the engine at the behavioural sigma with the lapses, against 17.79% | a hit pooled from the lifetime, a miss from the engine, exploratory (D-253) |
| 5 | Finkelstein's early-delay and late-delay flip shares on the score half, from Chen's store, each session's sigma, the falling gain and the fit half's push | the light-off gate failed, 33.4% (27.8 to 39.2) and 28.2% (23.2 to 33.5) against the mice's 15.7%, and again at the behavioural sigma, 31.46% and 29.22% | registered (D-215), not a prediction |
| 6 | the wrong-lick share on 000363's late-light silenced trials, per site and instructed side, from the engine with each site's pull read on the late set's fit half | predicted 16.5% right-instructed and 19.4% to 20.0% left-instructed at every site, observed 21.2% to 29.6% | registered (D-259), 1 hit of 6 (D-264) |
| 7 | the plan coordinate after one-sided light on Li 2016's fit half, from the forward model rather than the engine, Chen's fitted k and s in the trial-average form (D-443, D-444) | no return to 80% of the no-light value that stays before the go cue, and a share of 0.62 (0.55 to 0.67) of it over the last 400 ms | closed as not testable at the fit half's sizes, no silenced trial opened (D-511) | registered before any trial was opened (D-506), its call amended after the twin check (D-507), code 4 alone deciding (D-509), closed under D-510 (D-511) |

Row 5 closed as not a prediction, with the gate's result and the coordinate's reason (D-218). The
engine with no pulse ended about twice the mice's share of plain lick-left runs on the wrong side,
through starts read by a coordinate that holds the plan weakly on Finkelstein. On toy twins at the
same size and push the same gate held, so the failure sits in the real starts. Had the gate held,
the width that rules out a gain that holds was 1.4 points at the early onset and 1.2 at the late,
against intervals about 10 points wide, so no observed share could have counted as a hit (D-201,
`reports/toy/toy_finkelstein_d215_width.md`). Row 6 is the closing test, set out below.

Row 7 comes from the forward model rather than the engine. It was registered with the time to 80% of
the no-light value as its reading, the measure Li 2016 report. Its twin check, run at the fit half's
sizes before any silenced trial was opened, found that this reading calls a return in 18.0% of sets
with no restoration planted, against a bar of 5%. The call was therefore moved to the share over the
last 400 ms, with a t interval over mice, the mouse being the unit of replication, an amendment made
after the twin check and before any data were read (D-507). Code 4 alone, one spot on the recorded
side, was to decide, at a power of about 55% in those twins (D-509), with codes 4 and 8 pooled and
code 8 alone described, since four spots on the recorded side leave Li's ROC at the delay's end at
0.64 against 0.80 in control (Extended Data Fig. 7e). The first read stopped on the undisturbed
trials, before any silenced trial was binned, because 6 of the 38 sessions gave a unit at or below
zero. Twins matched to the real undisturbed reads, with the scale set per mouse, then gave power of
about 5% at every realistic spread between mice, against a floor of 40% set before they ran (D-510).
The Li test closed as not testable at the fit half's sizes, with no silenced trial opened, and the
mouse's push return stays an untested prediction (D-511,
`docs/bio/2026-12-28_li2016_recovery_spec.md`). Li 2016 report a return in about 0.54 s on these
trials and give it to the other hemisphere, so the row was not blind, and a model with one state was
expected to miss it.

Mouse v1 run on the experiments it was built from does not yet reproduce most of them
(`reports/engine/presets.md`). At Inagaki's 0.3 mW it gives 33.3% on the wrong side against
20.62%, and 18.0% with the light off against 13.82%. On Finkelstein's lick-left trials it gives
14.8% right licks after an early distractor and 14.5% after a late one, against S5's 64% and 40%.
Chen's two-sided light gives 17.1% against 15.2% with the light off, where the mice's flip share
along the coding direction rises from 27% to 37%. One preset is refused for a parameter without a
row, the distractor before the sample.

## Limits: four places the one-line axis fails

Every number above is read through one axis, the choice direction built from the training trials
over the delay's last 600 ms with its last 100 ms set to plus and minus one. It fails in four
places, each where the plan is read away from where and when that axis was built
(`docs/bio/two_axis_instrument_design.md`, section 0).

Crossings. A confident crossing of the hill is not a switch on this axis. Chen's trials whose
filtered posterior at the go cue puts 0.8 or more beyond the hill lick wrong on 63.9% (60.2 to 67.4)
of them, against 95.9% (94.7 to 97.0) on twins through the same decode and filter, and 24% of
Chen's trials fall there against 17% of the twins' (D-251). The basin boundary is not a point on
this axis.

Production. The gap between the sides rises late, on Chen 0.11 of its go-cue value halfway through
the sample and 0.37 at the delay's start, and a pull from the cue's onset cannot be fitted to it,
both sides sitting at a common offset near -0.4 before the cue (D-213, D-256). The plan's arrival on
a late-delay axis mixes the plan forming with the plan turning onto the axis.

Level. Before the cue both sides sit at a common offset, -0.44 and -0.40 on Chen, -0.40 and -0.31
on Inagaki and -0.85 and -0.98 on Finkelstein, and at the end of 000363's early light its
undisturbed sides sit at -0.435 and -1.168 (D-256, D-258, D-260). The axis's level drifts through
the trial, so a raw position read early is not a place between the engine's wells.

Starts. Read at the light's or the pulse's onset, the posterior puts the plan beyond the hill on
about 40% of trials, and Finkelstein's plain errors end on the lick's side 57.2% of the time
against 84.5% for correct trials, so the gates that started from the posterior failed at the read
sigma and at the behavioural sigma alike (D-169, D-196, D-215, D-253). Early in the delay the axis
reads the plan weakly.

The thread through them is the one the lifetime's tests left: what the one-line axis reads as noise
is partly variability on the axis that the plan does not carry, so the read sigma is not the sigma
that crosses, and behaviour asks for 0.453 of it (D-247, D-251 to D-253). Chen's early and late
decoders correlate at 0.84 (D-225), so the code turns through the trial, and one axis built late
serves the late delay and little else. The next instrument's first requirement is a plan axis
resolved in time, accepted only if these four move toward their twins' yardsticks when run again
through it. A fifth dataset, in calcium, gave the same result as the four in spikes. On Daie,
Svoboda and Druckmann 2021, small groups of ALM neurons photostimulated during the delay while
the population was imaged with GCaMP6s, an axis built from the delay's end put 0.574 of held-out
trials on their instructed side at the go cue, against the 0.651 the mice's behaviour allows, and
where the pushes landed the two sides' gap was a median 23% of the trained gap, so no push could
be placed relative to the ridge (D-265). An axis built from the delay's end does not separate the
plans early in the delay, and the time-resolved axis of D-257 is what a push test needs.

## The closing test: 000363's late light

The engine's last test as mouse v1 was registered before any of its data were read (D-259,
`docs/bio/2026-11-03_d259_map_late_prediction_spec.md`, approved after two readings). It predicted
the share of wrong licks on the score half's silenced trials of DANDI 000363's late light, 5.5 mW
from 0.7 s into the 1.2 s delay to the go cue, for each site and instructed side. Of 122
late-light sessions, 46 from 15 VGAT mice gave a sigma, with SC043, the mouse with no opsin, as the
registered control. The engine was the one described above, with each site's pull read on the late
set's fit half as the development rows read theirs. The reading was fixed before the score: the
control and a light-off gate first, then each cell a hit when its 95% interval over resampled
sessions holds the observed share and is narrower than both W, twice the gap to the reset-point
form, and W', twice the gap to no push, on twins of the scored sessions, and not a prediction when
its interval crosses the hill (D-259, D-262, D-263).

Before the score, the late set's pull read near zero: 0.000 (0.000 to 0.366) on both sides, 0.000
(0.000 to 0.396) on the left and 0.187 (0.000 to 1.070) on the right. The sessions' own reads
spread around medians of 0.5 to 0.9, with about a third at zero, and the sum was carried by the
sessions whose likelihood fell most with g. So the registered engine predicted the light to change
nothing. The light-off gate held, the engine's undisturbed share 18.6% (16.3 to 21.4) against the
mice's 18.0%, and the control held, SC043's own pull 0.000 spanning zero and its predicted 18.4%
holding its undisturbed 17.7%. On twins with their balls at the sessions' read sigmas, the same read
gave a pull of about 2 per second where the twins' truth was near zero, because the twins' silenced
cells, held at 10% of their rate, collapse the decode under the light where the mice's do not
(D-262). Only both ALM and left ALM on left-instructed trials had intervals narrower than both
widths.

Read once on the score half (D-264, `reports/bio/d259/score.md`):

| site, instructed side | predicted | observed | read |
|---|---|---|---|
| left ALM, right | 16.5% (14.9 to 18.5) | 26.5% | a miss |
| left ALM, left | 19.4% (17.0 to 22.7) | 22.3% | a hit |
| right ALM, right | 16.5% (15.0 to 18.5) | 21.2% | a miss |
| right ALM, left | 19.8% (17.2 to 23.6) | 23.8% | a miss |
| both ALM, right | 16.5% (14.9 to 18.4) | 29.6% | a miss |
| both ALM, left | 20.0% (17.3 to 23.2) | 25.7% | a miss |

One cell of six is a hit, at the upper edge of its interval, and five are misses, each with the
observed share above its interval. Under the light at the end of the delay the mice's wrong licks
sat 3 to 13 points above the engine's share with no push, which matched their undisturbed share at
the gate, most on right-instructed trials under both and left ALM, where the engine, its pull read
from decoded positions under the light, predicted no change. The decoded positions under the light
do not carry what the light does to the lick, and on this axis the held-out undisturbed sides sit
at +0.36 and -0.54 over the light's window rather than at the wells, a form of the level failure
above, here at the delay's end. What the engine would need to predict this result is a measure of
the light's effect that is not read through the silenced population on the one-line axis.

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
