# The mouse engine's parameters

One row per part and parameter of the mouse engine, mouse v1, with its value and interval, the
dataset it comes from, the record that holds it and a grade. The engine loads its parameters from
this table and refuses to run with a parameter that has no row (`src/intention/bio/engine`). The
two perturbation channels have separate sections and separate rows (D-217).

Positions are in the rescaled decode's coordinate, where the training trials' last 100 ms of the
delay sit at +1 on right trials and -1 on left. Drift and depth are in that coordinate per second
and squared per second. Intervals are 95% unless a row says otherwise.

| grade | meaning |
|---|---|
| A | measured on held-out trials under a registered rule |
| B | measured, exploratory, on unlocked data |
| C | set from published behaviour, quoted |
| D | located on the toy, not measured on real data |
| E | literature only |

## The claim the two channels carry (D-217)

Inputs act on a held goal only through the gate, direct shoves act regardless, and both are resisted
by the same margin and lifetime. A competing internal goal is an input toward the other well
through the same channel, not a second ball. The claim is the engine's. No test has yet set the two
channels against one margin and lifetime on real data, and the rows below say which parts of it
rest on what.

## The store

Chen 2021's shared store, the v2 fit on the fit half's positions of the 58 standard-task sessions
with a sigma, at 650ea8e (`reports/bio/chen_fit/runs/chen_fit.json.gz`). The fit has no interval on
its fixed points.

| part | parameter | value | dataset | record | grade |
|---|---|---|---|---|---|
| store | left stable point | -1.509 | Chen 2021 | `chen_fit.json.gz` at 650ea8e | B |
| store | the hill, the unstable point between the plan wells | -0.257 | Chen 2021 | the same | B |
| store | right stable point | +1.491 | Chen 2021 | the same | B |
| store | second hill and third stable point, kept as fitted (D-183) | +2.897 and +3.506 | Chen 2021 | the same | B |
| store | range, where the ball reflects | -5.18 to +4.04 | Chen 2021 | the same | B |
| store | depth, left well to the hill | 0.325 | Chen 2021 | `reports/bio/chen_fit/exploratory_lifetime.md` | B |
| store | depth, right well to the hill | 0.600 | Chen 2021 | the same | B |
| store | margin, v1's, left and right | 0.417 and 0.583 | Chen 2021 | the same | B |
| store | held-out margin over single_well | 155.9 (47.2 to 264.3) | Chen 2021 | `reports/bio/chen_fit/results_note.md`, D-165 | A |
| store | held-out margin over cue_driven | 5.4 (-115.2 to 117.9), not clear of zero | Chen 2021 | the same | A |
| store | count of stable points against the registered two | three, so the rule failed | Chen 2021 | the same, D-163 | A |

Depth is the rise of U, the negative integral of the drift, from a well to the hill. Margin depends
on the coordinate it is read in and lifetime does not (D-151, T-T30). The registered rule failed on
both parts (D-165), and the store's rows are the fitted shape that failed, carried because it is the
only landscape that has reproduced the mice's undisturbed errors at a read sigma (D-183).

## Noise and lifetime

| part | parameter | value | dataset | record | grade |
|---|---|---|---|---|---|
| noise | sigma, per session, median over sessions | 1.04 (quartiles 0.66 and 1.68), 0.125 to 3.91 over 58 | Chen 2021 | `chen_fit.json.gz` at 650ea8e | B |
| noise | sigma, the same | 1.66 (quartiles 0.82 and 2.37), 0.51 to 4.90 over 18 | Inagaki 2019 | `reports/bio/engine/runs/production_readout.json.gz` | B |
| noise | sigma, the same | 0.80 (quartiles 0.61 and 1.28) over 49 | Finkelstein 2021 | `reports/bio/finkelstein_fit/runs/finkelstein_fit.json.gz` | B |
| noise | sigma, the same | 1.29 (quartiles 1.07 and 1.51) over 23 | 000363, the model-based set | `reports/bio/runs/map2024_nuisance.json.gz`, D-205 | B |
| noise | sigma, the same | 1.65 (quartiles 1.00 and 2.78) over 48 | 000363 late light, the model-based set with SC043 | `reports/bio/runs/map2024_nuisance_late.json.gz`, D-259 | B |
| noise | the behavioural sigma, the sigma the engine runs at: each session's read sigma times the factor at which the ball's error curve fits Inagaki's | factor 0.453 (0.341 to 0.614), 0.685 at Chen's pooled read sigma of 1.513 | Inagaki 2019 behaviour on Chen 2021's store | `reports/toy/toy_lifetime_curve_d247.md` (D-247, D-253) | C |
| noise | the departure from a white ball on the fitted store: the long-lag sigma as a share of the short-lag sigma, colour and missed confinement not separated | 0.852 (0.779 to 0.914) on 58 sessions | Chen 2021 | `reports/bio/exploratory_noise_colour_d249.md` (D-248, D-249) | C |
| noise | the same | 0.769 (0.647 to 0.909) on 18 sessions | Inagaki 2019 | `reports/bio/exploratory_noise_colour_d249.md` (D-248, D-249) | C |
| lifetime | median escape time between the plan wells, mean over sessions | 27.7 s (19.5 to 36.0), 57 sessions | Chen 2021 | `exploratory_lifetime.md` (#177) | B |
| lifetime | the law's lifetime: the shared store's median escape time between the plan wells at the pooled read sigma times the factor at which the ball's error curve best fits Inagaki's | 36.1 s (18.9 to 95.5), factor 0.453 (0.341 to 0.614) on every session's read sigma, sigma 0.685, against 5.8 s (4.6 to 7.8) at the read sigma 1.513 | Inagaki 2019 behaviour on Chen 2021's store | `reports/toy/toy_lifetime_curve_d247.md` (D-247) | C |

The engine runs at the behavioural sigma, each session's read sigma times 0.453, and its store's
lifetime there is the law's lifetime, 36.1 s, both grade C since behaviour sets them (D-247, D-253).
The read sigma rows stay beside it as each dataset's single-population value on the choice axis,
which is not the noise that moves the plan: most of Chen's confident crossings on that axis are not
switches (D-251), and the hill each session's own fit carries does not set the lifetime at the
read sigma (D-252), so the difference lies in variability on the axis that the plan does not
carry. The read sigma was the model's sigma on every dataset until D-253 (D-184). With the session
flagged for its
ratio (D-119) the lifetime is 37.5 s (21.3 to 62.1), a lower bound since one session's median sits
at the 600 s cap. The harmonic mean of the 58 sessions' lifetimes is 6.5 s, and a pooled error rate
follows that and not the arithmetic mean (D-221). The lifetime misfit is the open problem the next instrument must resolve (D-228). D-228's proposal,
activity-level variance on the choice axis, is not supported (D-237 to D-241), and the misfit stays
open. Which lifetime behaviour supports, the shared fit's
or the sessions' own pooled, was asked by D-223 and answered by D-226: neither. At the pooled read
sigma, 1.513, the shared store's lifetime is 5.8 s (4.6 to 7.8) and predicts 9.41 points per
second against the mice's 1.83, which needs a lifetime near 36 s. That figure came through a
constant hazard. Run as the ball runs, across Inagaki's thirteen delays, the curve asks for the same
store, a factor of 0.453 on every session's read sigma and a first-passage lifetime of 36.1 s, the
law's lifetime in the table above, grade C since behaviour sets it (D-247). So the misfit is real in
level and not a slope read as a lifetime. The ball's k at that factor, 1.37 (1.23 to 1.48), is not
told apart from the mice's 2.46 (1.25 to 33.9), and its curve fits Inagaki's cells a little worse
than a constant hazard does. Over the whole delay the decoded positions wander faster than a white
ball on the fitted store at short lags and more slowly at long ones, the long-lag sigma 15% below
the short-lag sigma on Chen and 23% below on Inagaki, a departure from white noise but not the 55%
behaviour asks for, so it does not explain the misfit (D-249). The test cannot tell coloured noise
from confinement the short-lag fit missed, and the rows above record the departure as a nuisance
property of the data, grade C, with how the twins carry it deferred until they need it (D-250).

## Plan indexing

| part | parameter | value | dataset | record | grade |
|---|---|---|---|---|---|
| plan indexing | the well follows the instructed lick, not the pole: lick-indexed less cue-indexed held-out score, fully reversed and reversed contingency pooled | 957.9 (687.6 to 1,316.7) over 54 sessions | Chen 2021 | `results_note.md`, the reversed-task secondary, D-160, D-162 | A |

Registered before scoring as descriptive, with no pass rule, and scored on the score half (D-165).
It compares the two versions of the cue_driven rival, so it says the well follows the plan, not that
the store is the right landscape.

## Production (D-213)

The filter's posterior mean of the plan coordinate per instructed side, from the sample's start to
the go cue, on undisturbed trials, under Chen's store, each correct drift trial weighted so that
the trials stand for all undisturbed trials with a response (`reports/bio/engine/production.md`).
Times are from the delay's start.

| part | parameter | value | dataset | record | grade |
|---|---|---|---|---|---|
| production | the two sides' gap at the go cue | 1.52 | Chen 2021, 58 sessions | `reports/bio/engine/production.md` | B |
| production | time to half that gap | +0.56 s (+0.47 to +0.66) | Chen 2021 | the same | B |
| production | time to 90% of it | +1.30 s (+1.15 to +1.42), of a 1.7 s delay | Chen 2021 | the same | B |
| production | the two sides' gap at the go cue | 1.36 | Inagaki 2019, 18 sessions | the same | B |
| production | time to half that gap | +0.22 s (-0.17 to +0.70) | Inagaki 2019 | the same | B |
| production | time to 90% of it | +1.08 s (+0.38 to +1.69), of a 2.0 s delay | Inagaki 2019 | the same | B |
| production | posterior mass on the wrong side of the hill at the delay's start, left and right instructed | 41.7% and 41.4% | Chen 2021 | the same | B |
| production | the same 0.5 s into the delay | 37.1% and 34.4% | Chen 2021 | the same | B |
| production | the same at the delay's start | 41.4% and 37.1% | Inagaki 2019 | the same | B |
| production | the same 0.5 s into the delay | 39.2% and 32.1% | Inagaki 2019 | the same | B |
| production | the same at the light's onset, the delay's start, on the fit half's 0.3 mW trials | 39.54% | Inagaki 2019 | `exploratory_prediction_v2.md` | B |

The coordinate's direction is set at the delay's end, so the curve reads when activity reaches that
direction, and a plan held in another direction earlier would not show in it. Both sides start
near -0.39, the flat prior's mean over the grid, and the gap removes that common offset. The
wrong-side mass mixes the posterior's width with the ball's place, and it equals the share of plans
on the wrong side only as far as the posterior is calibrated.

## Readout and error composition (D-214)

On the same trials, the share of right licks against the posterior mean at the go cue, with a
two-parameter logistic, P(right) = 1 / (1 + exp(-k (z - m))), fitted by weighted maximum
likelihood (`reports/bio/engine/readout.md`). The weighted error share, 17.2% on Chen against the
mice's 17.8% (#183), checks the weights.

| part | parameter | value | dataset | record | grade |
|---|---|---|---|---|---|
| readout | slope k, the comparator's precision, per unit of the coordinate | 1.05 (0.81 to 1.33) | Chen 2021 | `reports/bio/engine/readout.md` | B |
| readout | midpoint m | +0.01 (-0.07 to +0.10) | Chen 2021 | the same | B |
| readout | slope k | 1.01 (0.71 to 1.38) | Inagaki 2019 | the same | B |
| readout | midpoint m | -0.05 (-0.21 to +0.09) | Inagaki 2019 | the same | B |
| readout, a sensitivity | slope with a lapse rate at each end, and the two lapse rates | 2.48 (2.05 to 2.92), with 0.122 (0.077 to 0.161) and 0.127 (0.081 to 0.171) | Chen 2021 | the same | B |
| readout, a sensitivity | the same | 2.11 (1.43 to 3.09), with 0.124 (0.052 to 0.193) and 0.109 (0.026 to 0.207) | Inagaki 2019 | the same | B |
| error composition | share of plain errors whose endpoint lies on the lick's side, against the share of correct trials | 57.2% against 84.5% | Finkelstein 2021 | D-194, D-196 | B |
| error composition | the same, exploratory | 59.1% against 81.0% | Chen 2021 | D-195, D-196 | B |

The slope folds the posterior's own reading error at the go cue into the comparator's precision,
which flattens it, so it understates that precision. With a lapse rate at each end the slope more than
doubles, and about 12% of licks far from the hill on either side do not follow the position, the
non-switch errors the decomposition proposes (D-196).

| part | parameter | value | dataset | record | grade |
|---|---|---|---|---|---|
| comparator | its form: the side the plan sits on at the go cue, read instantly | instant | Chen 2021, D-250's twins | `reports/toy/toy_comparator_control_d250.md` (D-250, D-254) | C |
| the plan after the outcome | the delay's separation of the two sides on its late-delay coding direction, trial-averaged per session, as a share of its separation in the delay's last 100 ms, read from the go cue with the delay's direction in another epoch (D-256, D-257) | falls to one half 0.28 s (0.21 to 0.34) after the go cue on correct trials and 0.22 s (0.16 to 0.27) on error trials, the collapse after the lick reproduced on this axis and not predicted. On no-lick trials the delay held 0.07 of the correct trials' separation over 706 trials in 50 sessions, so no plan was held where no lick followed. One session, BAYLORGC50_2018_12_07, held 0.64 over its 66 no-lick trials and 0.61 at 2 s after the go cue, listed and not interpreted | Chen 2021, 58 sessions | `reports/bio/mouse_post_go/post_go.json`, D-286, D-287, written by `scripts/bio/mouse_post_go.py` | B |
| the plan after the outcome | the same | falls to one half 0.37 s (0.09 to 0.56) after the go cue on correct trials and 0.47 s (0.06 to 0.60) on error trials, and 0.21 s (0.06 to 0.32) and 0.27 s (0.20 to 0.84) after the first lick, 0.23 s after the go cue, in the 12 sessions with trials recorded 2 s past it, the collapse reproduced on this axis. The error trials' separation rises above its delay value after the go cue, movement-related activity on the delay's axis. The no-lick trials, 38, are too few to read | Inagaki 2019, 18 sessions | `reports/bio/mouse_post_go/post_go.json`, D-286, D-287, written by `scripts/bio/mouse_post_go.py` | B |

The comparator stays instant (D-254). On Chen and Inagaki a leaky integral of the decoded plan, tau
0.35 s and 0.59 s, predicts the lick better than the position at the go cue, but on twins whose
comparator is instant by construction it wins by more, 0.1955 against Chen's 0.0740 per trial,
since one 50 ms bin at the go cue carries the decode's whole reading error (D-250). So the decode
alone produces the win, and nothing measured asks for an integrating comparator.

## Direct perturbation (D-217)

Form, D-253's, which D-259 registers (D-261): a pull toward the middle of the coordinate under the
light, dz = -g r(t) z dt, with r(t) the light's profile. g is the one free number, and the
magnitude is what g does over the light's profile. Each condition's g is fitted as the cross-lab
spec fitted Inagaki's for stable-point starts (D-169): each fit-half silenced trial's bins under the
light, from its instructed side's stable point, through the grid filter with Chen's store as the
drift and its session's read sigma, summed over trials and sessions, at grade B
(`reports/bio/engine/pull_g_d261.md`). Inagaki's 0.3 mW row gives back the cross-lab spec's 1.997.
g is a phenomenological rate of the decoded collapse, read where the decode reads the silenced
population (D-259). Since D-259 the engine runs this one direct form on every site. The two rows
D-259 added are 000363's late light, its profile and each site's pull with SC043's own, read on the
late set's fit half in its steps 3 to 5 (`reports/bio/engine/map_late_d259.md`), and the late set
enters the engine's keys as a dataset of its own, map2024_late, the engine of row 6 of the
prediction table.

The reset-point form, adopted on two datasets (D-224, D-229) and run on every site by D-258, is
kept in the record as D-259's secondary, reported beside the registered prediction and not
registered. Its reset point is the mean decoded position over the light's last 300 ms at full
power, both instructed sides together, read first as a raw position
(`reports/bio/engine/reset_points_d258.md`) and then as a share of the undisturbed gap placed
between the wells (D-260, `reports/bio/engine/reset_points_share_d258.md`), and its rate the pull
at which each side's mean closes on it over the light's first 200 ms. Its rows below stay out of
the keys the engine loads, and the engine runs the form only when its rows are given beside them.
Inagaki's silenced trajectories and Chen's silenced hemispheres collapse to one place whatever the
instruction, and recover by the go cue after unilateral or weak light (D-222, D-225). The constant
force per site on 000363 is retired to the record, its row marked so below.

Moves the state without passing through the gate. Each site has one power on Chen and in 000363, so
strength and site are confounded there. The share of the gap is the silenced trials' mean decoded
position 100 ms after light off, as a share of the distance from its own side's undisturbed mean
to the other side's, on the fit half, positions only (`reports/bio/intermediate_conditions.md`,
D-210). The median shift and flip share are along Route A's coding direction, normalised so that
the undisturbed medians sit at 0 and 1 (`reports/bio/chen_fit/v3_development.md`).

| part | parameter | value | dataset | record | grade |
|---|---|---|---|---|---|
| direct, both ALM, 13.7 mW | share of the gap, left and right instructed | +0.30 and +0.55 | Chen 2021 | `intermediate_conditions.md` | B |
| direct, both ALM, 13.7 mW | median shift, right and left instructed | -0.208 (-0.277 to -0.128) and +0.187 (+0.098 to +0.276) | Chen 2021 | `v3_development.md` | B |
| direct, both ALM, 13.7 mW | flip share, right and left instructed, undisturbed beside | 37.0% and 37.2%, against 27.3% and 28.3% | Chen 2021 | the same | B |
| direct, left ALM, 4.4 mW | share of the gap, left and right instructed | +0.22 and +0.35 | Chen 2021 | `intermediate_conditions.md` | B |
| direct, left ALM, 4.4 mW | median shift, right and left instructed | -0.056 (-0.126 to +0.014) and +0.066 (-0.008 to +0.118) | Chen 2021 | `v3_development.md` | B |
| direct, right ALM, 4.4 mW | share of the gap, left and right instructed | +0.25 and +0.10 | Chen 2021 | `intermediate_conditions.md` | B |
| direct, right ALM, 4.4 mW | median shift, right and left instructed | +0.036 (-0.018 to +0.091) and +0.012 (-0.041 to +0.079) | Chen 2021 | `v3_development.md` | B |
| direct, both ALM, 0.3 mW | push g, a pull toward zero per second at full power, posterior starts, retired by D-258 | 0.414 (0.172 to 0.678) | Inagaki 2019 | `reports/bio/crosslab/exploratory_prediction_v2.md`, D-169 | B |
| direct, both ALM, 0.3 mW | push g, stable point starts, retired by D-258 and restored by D-259 | 1.997 (1.433 to 2.824) | Inagaki 2019 | the same | B |
| direct, both ALM, 0.3 mW | share of the gap, left and right instructed | +0.69 and -0.37 | Inagaki 2019 | `intermediate_conditions.md` | B |
| direct, both ALM, 0.2 mW | share of the gap, left and right instructed | +0.35 and -0.23 | Inagaki 2019 | the same | B |
| direct, both ALM, 0.2 mW | push g, stable point starts | 2.381 (1.661 to 3.458) | Inagaki 2019 | `reports/bio/engine/pull_g_d261.md`, D-261 | B |
| direct, both ALM, 13.7 mW | push g, a pull toward the middle per second at full power, stable point starts | 0.625 (0.532 to 0.777) | Chen 2021 | the same | B |
| direct, left ALM, 4.4 mW | push g, the same | 1.592 (1.407 to 1.818) | Chen 2021 | the same | B |
| direct, right ALM, 4.4 mW | push g, the same | 1.176 (0.888 to 1.447) | Chen 2021 | the same | B |
| direct, both ALM, 5.5 mW | push g, the same | 0.130 (0.000 to 0.576) | 000363 early light | the same | B |
| direct, left ALM, 5.5 mW | push g, the same | 0.561 (0.154 to 0.923) | 000363 early light | the same | B |
| direct, right ALM, 5.5 mW | push g, the same | 0.000 (0.000 to 0.124) | 000363 early light | the same | B |
| direct, both ALM, 5.5 mW | push g, the same, over resamples of sessions | 0.000 (0.000 to 0.366) | 000363 late light | `reports/bio/engine/map_late_d259.md`, D-259 | B |
| direct, left ALM, 5.5 mW | push g, the same | 0.000 (0.000 to 0.396) | 000363 late light | the same | B |
| direct, right ALM, 5.5 mW | push g, the same | 0.187 (0.000 to 1.070) | 000363 late light | the same | B |
| direct, SC043's light with no opsin, 5.5 mW | push g, its own pull over all its light trials | 0.000 | 000363 late light | the same, `reports/bio/d259/prediction.md` | B |
| direct, both ALM, 5.5 mW | reset point and rate g per second, D-259's secondary | -0.400 (-2.523 to +1.526), g 4.36 (0.05 to 200.00) | 000363 late light | `map_late_d259.md`, D-259 | B |
| direct, left ALM, 5.5 mW | reset point and rate g per second, D-259's secondary | -0.640 (-2.441 to +0.863), g 9.82 (2.34 to 200.00) | 000363 late light | the same | B |
| direct, right ALM, 5.5 mW | reset point and rate g per second, D-259's secondary | -0.762 (-2.395 to +0.653), g 25.54 (5.84 to 200.00) | 000363 late light | the same | B |
| direct, 000363, 5.5 mW | displacement 100 ms after light off, right and left instructed: left ALM, right ALM, both | -0.078 and -0.031, -0.376 and -0.257, -0.711 and -0.054 | 000363 early light | `reports/bio/map2024/light_off_displacement.md`, D-206 | B |
| direct, 000363, 5.5 mW | constant force per site that reproduces that displacement on the toy twins, toward the left lick: left ALM, right ALM, both, retired by D-258 | -0.52, -1.61, -2.51 | 000363 early light | `reports/toy/runs/toy_v3_map_push.json.gz`, D-206 | D |
| direct, both ALM, 13.7 mW | reset point and rate g per second, right-instructed and left-instructed beside, D-259's secondary | -0.159 (-0.648 to +0.276), g 200.00 (5.84 to 200.00), sides -0.177 and -0.141 | Chen 2021 | `reset_points_d258.md`, D-258 | B |
| direct, left ALM, 4.4 mW | reset point and rate g per second, right-instructed and left-instructed beside, D-259's secondary | -0.375 (-0.717 to -0.030), g 3.62 (0.05 to 37.14), sides -0.355 and -0.396 | Chen 2021 | `reset_points_d258.md`, D-258 | B |
| direct, right ALM, 4.4 mW | reset point and rate g per second, right-instructed and left-instructed beside, D-259's secondary | -0.338 (-0.692 to -0.011), g 10.02 (1.75 to 200.00), sides -0.277 and -0.399 | Chen 2021 | `reset_points_d258.md`, D-258 | B |
| direct, both ALM, 0.2 mW | reset point and rate g per second, right-instructed and left-instructed beside, D-259's secondary | -0.515 (-1.221 to +0.129), g 200.00 (0.05 to 200.00), sides -0.529 and -0.501 | Inagaki 2019 | `reset_points_d258.md`, D-258 | B |
| direct, both ALM, 0.3 mW | reset point and rate g per second, right-instructed and left-instructed beside, D-259's secondary | -0.287 (-1.011 to +0.360), g 47.66 (15.19 to 200.00), sides -0.265 and -0.306 | Inagaki 2019 | `reset_points_d258.md`, D-258 | B |
| direct, both ALM, 5.5 mW | reset point and rate g per second, right-instructed and left-instructed beside, D-259's secondary | -0.122 (-0.766 to +0.541), g 200.00 (81.58 to 200.00), sides -0.071 and -0.165 | 000363 early light | `reset_points_d258.md`, D-258 | B |
| direct, left ALM, 5.5 mW | reset point and rate g per second, right-instructed and left-instructed beside, D-259's secondary | -0.708 (-1.516 to +0.066), g 200.00 (0.34 to 200.00), sides -0.685 and -0.727 | 000363 early light | `reset_points_d258.md`, D-258 | B |
| direct, right ALM, 5.5 mW | reset point and rate g per second, right-instructed and left-instructed beside, D-259's secondary | -0.878 (-1.341 to -0.534), g 200.00 (0.05 to 200.00), sides -0.695 and -1.054 | 000363 early light | `reset_points_d258.md`, D-258 | B |
| direct, cells | the light's suppression of the cells it reaches | 90% of firing, following the light's shape | none | D-143 | D |
| direct, reset point | where the silenced hemisphere's state sits during its own light, along its own choice decoder as a share of the choice separation, right-instructed and left-instructed: left ALM, right ALM | -0.01 and +0.01, +0.60 and +0.57 | Chen 2021 | `reports/bio/chen_reproduction_d225.md`, D-225 | B |
| direct, reset point | the same under bilateral silencing: left ALM, right ALM | -0.00 and +0.01, +0.57 and +0.57 | Chen 2021 | the same | B |
| direct, the other hemisphere | the unsilenced hemisphere during the light, right-instructed and left-instructed: left ALM with right ALM silenced, right ALM with left ALM silenced | +0.80 and +0.15, +0.68 and +0.13 | Chen 2021 | the same | B |

A negative share of the gap moves the mean away from the other side. The intervals on the push g
rows of `pull_g_d261.md` are over 1,000 resamples of trials, and each session's summed table is
kept there for D-259's resamples of sessions.

## Input perturbation and the gate (D-217)

Enters through the channel the cue came through, scaled by the gate's gain at that moment. Its form
has two parameters, a signed push and a pull toward the ridge, both scaled by the gain (D-218).
Form, adopted provisionally on one dataset (D-224, D-229): a pull toward a reset point, the form
D-224 adopted, scaled by the gate's gain. On Finkelstein's left ALM a distractor leaves lick-left trials in place
and pulls lick-right trials to about the middle of the choice separation (D-227), which D-220's push
and pull, toward the ridge, already fit.

| part | parameter | value | dataset | record | grade |
|---|---|---|---|---|---|
| gate | gain schedule: linear fall through the delay, end-to-start ratio | 1/10 | Finkelstein S5's fall, on Chen's store | `reports/toy/toy_finkelstein_store_sweep.md`, D-185 | D |
| gate | what that schedule gives at 1 times the cue, early and late flip shares | 66.5% and 43.7%, a fall of 22.8 points | toy | the same | D |
| gate | gain fitted on Finkelstein's fit half, the gate form, at the delay's start and end, per second on a Full pulse | 0.147 and 0.000 | Finkelstein 2021 | `reports/bio/finkelstein_fit/fit_note.md` at c6c35af | B |
| input | measured displacement in the bin 100 ms after the pulse ends, against the plain drift trials of the same side, lick-left and lick-right instructed: early Full, early Mini, late Full, late Mini | +0.290 and -0.796, +0.229 and -0.230, +0.130 and -0.755, +0.198 and -0.203, over 4,168 fit-half trials | Finkelstein 2021 | `reports/bio/d215/prediction.md`, the push run at 7095429, D-218 | B |
| input | form: a signed push and a pull toward the ridge at -0.257, both scaled by the gain and the pulse's share, which is a pull at the same rate toward the reset point ridge plus push over pull, -0.582 from the fit below (D-258) | two parameters, and the thing to fit when the fly and monkey slots are built | none | D-218 | none |
| input | signed push, per second on a Full pulse at gain 1, fitted jointly with the pull to those displacements from the stable points | -0.441 (-0.717 to -0.184) | Finkelstein 2021 | `reports/bio/engine/input_form_stable.md`, D-219, D-220 | B |
| input | pull toward the ridge, a rate per second at gain 1, the same fit | 1.357 (1.107 to 1.616) | Finkelstein 2021 | the same | B |
| input | the same fit from each trial's posterior starts, the first result | push -2.367 and pull 2.892, every lick-left cell's sign wrong, superseded by D-220 | Finkelstein 2021 | `reports/bio/engine/input_form.md`, D-219 | B |
| input | the signed push alone, fitted to those displacements under D-206's rule | -0.681 per second (-0.917 to -0.465), toward the left lick, superseded as a form by D-218 | Finkelstein 2021 | the same, D-215 | B |
| input | strength per pulse, in the toy's units | 1 times the instruction cue | toy | D-185 | D |
| input | strength per pulse on Finkelstein, the fit half's gate gain over the toy's at 1 times the cue, by their means | 0.0341 times the cue | Finkelstein 2021 | `reports/toy/toy_finkelstein_path_d190.md`, D-190 | B |
| input | a Mini pulse against a Full one, by measured power | 0.333 to 0.500 | Finkelstein 2021 | D-189, T-F03 | B |
| input | onsets from the go cue: presample, early delay, late delay | -3.8 s, -1.6 s, -0.8 s, each 0.4 s at 2.25 mW for Full | Finkelstein 2021 | `docs/bio/scouting_finkelstein2021.md`, T-F04 | B |
| input | right licks on S5's lick-left trials: none, presample, early, late | 37% (19 of 51), 97% (56 of 58), 64% (35 of 55), 40% (25 of 63) | Finkelstein 2021, one session | the same, D-172 | B |
| input | the published pattern | "strong early-delay distractors often resulted in a right lick" and "late-delay distractors did not affect behavior" | Finkelstein 2021 | the preprint, quoted in the scout | C |

The measured displacement moves both sides toward the middle, which no signed push gives, so the
signed-push assumption of D-189 is retired for Finkelstein (D-218). Fitted from the stable points,
the push and pull give every cell its measured sign, early Full +0.330 and -0.879 against the
decoded +0.290 and -0.796, where through the posterior starts both sides sit left of the ridge at
the onset and the pull moves both right (D-219, D-220). The gate is graded D: on the toy, only a gain falling through the delay reproduces S5's fall on
Chen's store, and deepening never does (D-185, D-186). On Finkelstein's own fit half the gate form
fitted a gain falling from 0.147 to zero, but the coordinate reads the plan weakly there, 57.2% of
plain errors on the lick's side against 84.5% of correct trials (D-196). At the push that fit gives,
the toy's gate truth falls 0.6 points, 18.5% to 17.9%, and the gate form's margin is -0.7 (-4.2 to
+1.9), not clear of zero (D-190). What would measure it: graded input perturbations at several
timings in the same animals, read through a coordinate that holds the plan on error trials.

## The depth schedule

| part | parameter | value | dataset | record | grade |
|---|---|---|---|---|---|
| depth | schedule within the delay | static, the switching hazard rising through the hold, Weibull k 2.46 (1.25 to 33.9) | Inagaki 2019 | `reports/bio/engine/depth_d226.md`, D-226 | B |
| depth | across trials, the valleys built through training | unmeasured in mice: every dataset is recorded in trained animals, and the engine runs the trained store only. The data it needs are recordings of the same animals through learning | none | D-231 | E |

Two depth inputs, kept apart (D-231). The first is the schedule within the delay, below. The
second is depth across trials, the building of the valleys through training. It is unmeasured in
mice, because every dataset the engine reads is recorded in trained animals, and it stays at grade
E until recordings of the same animals through learning exist. The engine runs the trained store
only and refuses any other stage of training. Within a session, the store read on the first and
last thirds of Chen's undisturbed trials is the one check the data allow
(`reports/bio/chen_fit/exploratory_depth_thirds.md`).

Static by the curve's shape (D-226). A store that deepens through the hold makes switching slow, a
hazard that falls with delay. On Inagaki's 34 random-delay sessions, each with its own share of
errors no switch makes, a Weibull hazard fits k = 2.46 (1.25 to 33.9) and beats a constant hazard by
a likelihood ratio of 6.92 (p = 0.009), and k falls below 1 in 1.1% of resamples of sessions, so the
hazard rises through the hold where deepening would make it fall, as a static store's does while a
ball leaves its well (`reports/bio/engine/depth_d226.md`). A mixture of trials with different
hazards would pull the pooled hazard down, not up, so it does not explain the rise. On Chen the
spread of the filtered positions grows through the delay, +0.737 per second on lick-left trials and
+0.700 on lick-right, where a deepening store would pull it in (D-197). What the static store does
not fit is the level. At the pooled read sigma, 1.513, the shared store's lifetime is 5.8 s (4.6 to
7.8) and predicts a rise of 9.41 points per second (7.49 to 11.34) against the mice's 1.83, and the
slope the mice show needs a lifetime near 36 s by the same formula. So the read sigma overstates the
noise that moves the plan, or the store's barrier is higher than the fit gives, and behaviour
supports neither the shared fit's lifetime nor the sessions' lifetimes pooled (D-223, D-226). On
Finkelstein's toy twins no deepening of Chen's store gives the early-over-late fall, and a deepening
truth is not detectable through the distractor trials, depth over neither +1.1 (-35.4 to +34.6)
(D-185, D-186). The decisive experiment: graded silencing at several powers with the light off and
half a second of delay remaining, graded input perturbations at several timings in the same animals,
delays of several seconds, at Neuropixels resolution.

## Recovery and the two hemispheres

| part | parameter | value | dataset | record | grade |
|---|---|---|---|---|---|
| recovery | time from the end of full power to 80% of the undisturbed selectivity: left ALM, right ALM, both | 0.407 s, 0.310 s, 0.505 s, with 54 of 57, 57 of 58 and 38 of 58 sessions recovering | Chen 2021 | `results_note.md` | B |
| recovery | the same at 0.1, 0.2 and 0.3 mW, mean and s.e.m. | 261 ms (49), 453 ms (65), 573 ms (92) | Inagaki 2019 | `reports/bio/stage2_inagaki_reproduction.md` | B |
| recovery | the paper's figure | 784 ms (s.e.m. 259) | Inagaki 2019 | the paper, quoted in the same | C |
| hemispheres | compensation: after one-sided silencing the other hemisphere restores the plan, and after two-sided silencing nothing does | as stated | Li 2016 | Li, Daie, Svoboda and Druckmann 2016, Nature 532 | E |
| hemispheres | one-sided readings beside it: Chen's one-sided median shifts, and 000363's left ALM displacement at light off and 100 ms after | within 0.07 of zero, and -0.52 fading to -0.08 | Chen 2021, 000363 | `v3_development.md`, D-206 | B |

Mouse v1 holds one store variable, so compensation enters only as the one-sided sites' smaller
displacement. The two-hemisphere store is the candidate second variable (D-75). The 000363
transient may be the light's unknown ramp (T-M02).

## Trial timing, the light and the read

| part | parameter | value | dataset | record | grade |
|---|---|---|---|---|---|
| timing | sample and delay | 1.3 s and 1.7 s | Chen 2021 | `reading.CHEN_SAMPLE_S`, `CHEN_DELAY_S` | B |
| timing | sample and delay, fixed-delay task | 1.15 s and 2.0 s | Inagaki 2019 | `analysis_set.SAMPLE_S`, `DELAY_S` | B |
| timing | the random-delay task's thirteen delays | 0.3 to 5.0 s | Inagaki 2019 | `reports/bio/exploratory_delay_errors.md`, T-I17 | B |
| timing | sample's start to the delay, and the delay | 0.85 s and 2.0 s | Finkelstein 2021 | `reading.FINKELSTEIN_SAMPLE_S`, T-F02 | B |
| timing | sample and delay | 0.65 s and 1.2 s | 000363 | `reading.MAP_SAMPLE_S`, `MAP_DELAY_S` | B |
| timing | sample and delay | 0.65 s and 1.2 s | 000363 late light | the same | B |
| light | Inagaki's early-delay light: from the delay's start, full power then a ramp | 0.6 s and 0.4 s | Inagaki 2019 | the label's tokens, D-38, T-I29 | C |
| light | Chen's light off, per trial | from the laser trace | Chen 2021 | `chen.light_off` | B |
| light | 000363's early light, from the delay's start, its ramp unknown | 0.5 s | 000363 | D-203, T-M02 | B |
| light | 000363's late light, from the delay's start, onset and time on, the medians of the fit half's light events, its ramp unknown and set at 0 | 0.700 s and 0.500 s | 000363 late light | `reports/bio/engine/map_late_d259.md`, D-259 | B |
| read | the side, at the hill | the unstable point, -0.257 | Chen 2021 | the cross-lab spec's rulings | B |
| read | the time the side is read, after the go cue, median over sessions of the first lick on plain trials | 0.284 s, ranging 0.116 to 0.537 s over the twins' sessions | Finkelstein 2021 | `reports/toy/toy_finkelstein_sweep.md`, D-174 | B |

## The cell generator

| part | parameter | value | dataset | record | grade |
|---|---|---|---|---|---|
| cells | baseline rates, log-normal, mu ln(median) and sigma ln(Q3/Q1)/1.349 | from each unit's mean rate, sample start to go cue | Inagaki 2019 | the Inagaki data card, D-85 | B |
| cells | tuning shapes, sigmoid and bump cells, their mix and ranges | as configured | none | D-84 | D |
| cells | units and reading error per twin | each session's units, R matched by one knob | per session | D-143 | B |

## Species slots

Monkey has no rows. The fly's rows are below, measured and exploratory, on the ring in degrees: the
goal bump of FC2 and the compass bump of EPG, in different flies. They come from the scouts of
Mussells Pires, Zhang, Parache, Abbott and Maimon 2024 (D-266, D-267), Kim, Rouault, Druckmann and
Jayaraman 2017 (D-273), and Kim, Hermundstad, Romani, Abbott and Jayaraman 2019 (D-274). The ring
instrument registers nothing on these data (D-275). The rows down to the lifetime were written from
D-266 and D-267 in #226. The rows after them are written by `scripts/bio/engine_fly_rows.py` from
the records it names, none typed by hand, three of them fitted with the engine itself on D-273's
records as development data. The engine's fly slot, fly v1
(`docs/bio/2026-11-30_engine_fly_v1_spec.md`), loads them by the keys that start with fly.

| part | parameter | value | dataset | record | grade |
|---|---|---|---|---|---|
| fly, noise | the FC2 goal's reading error, the square root of R, without light, on stable stretches | 7.0° (6.4 to 7.9), 0.039 of the half ring | Mussells Pires 2024, the unlit FC2 flies | `reports/bio/mussellspires2024_scout/step4.json`, 4a, D-266 | B |
| fly, noise | the FC2 goal's sigma | 11.5° per square root of a second (9.4 to 15.1) | the same | the same | B |
| fly, noise | the EPG compass's reading error, the square root of R | 12.1° (9.9 to 16.2) on the authors' Fourier phase, the primary read, and 11.2° on the population vector | Mussells Pires 2024, 9 EPG flies | `reports/bio/mussellspires2024_scout/step4_epg_fourier.json`, D-267 | B |
| fly, read | frames under the amplitude floor | 34% of each unlit FC2 recording (17% to 64%), 87% of the frames between lights in the CsChrimson flies | Mussells Pires 2024 | `step4.json`, 4a, D-266 | B |
| fly, store | where the goals sit on the ring, the pooled uniformity test in the column frame | the 54 stable stretches placed anywhere, Watson's U² at p 0.42, no preferred place shared across flies | Mussells Pires 2024, 10 unlit FC2 flies | `step4.json`, 4c, D-266 | B |
| fly, drift | the FC2 goal's drift, the variance of its change against lag | 123 deg² at one frame, about 550 by 7 to 9 s and flat to 39 s, against the heading's 1,600 | the same | `step4.json`, 4b, D-266 | B |
| fly, direct | a 30 s light's landing, as a share of the way from the goal to the lit site | 0.69 (0.54 to 0.82), against -0.03 in the control flies | Mussells Pires 2024, 16 CsChrimson and 10 control flies | `step4.json`, 4c, D-266 | B |
| fly, direct | after the light, the return to the old goal | 94% of 245 classed lights, 3 holding the site, against 33% at the antipode, the return rule's chance rate | the same | `step4.json`, 4c, and `checks_outside_spec.json`, D-266 | B |
| fly, direct | the time to settle after the light | a median of 2.1 to 3.0 s by line and site | the same | `step4.json`, 4c, D-266 | B |
| fly, gate | the gain of the heading channel onto the goal, the FC2 phase's movement in a 90° bar jump's direction, the median per fly | 11° (2.6 to 12.7), a gain of 0.12 (0.03 to 0.14) of the jump, the phase moving beyond the read bound on 75% of readable jumps against 56% at sham onsets | Mussells Pires 2024, 15 FC2 flies, 223 readable jumps | `step4.json`, 4d, D-266, the interval over resampled flies computed for this row (D-275) | B |
| fly, heading | the compass's movement on the bar jumps, in other flies | a median per fly of 62° (-1 to 107) on the Fourier phase, moving on 91% of readable jumps against 54% at sham onsets | Mussells Pires 2024, 9 EPG flies, 146 readable jumps | `step4_epg_fourier.json`, D-267 | B |
| fly, goal | the goal valley's stiffness k_g, the log of the landing's distance from the old goal over the read bound, 1.96 √R, over the time to settle | 0.41 to 0.88 per s, carried as the interval, from 86° in 2.1 s at site A and 47° in 3.0 s at site B over a bound of 13.8°. Beside it as a limit that sets nothing, the plateau's rate, sigma² over the plateau near 564 deg², 0.23 per s with τ near 4 s, the plateau a variance of the change (the spec corrected on #227), since a plateau appears on a flat ring under the authors' selection (D-271). The return's rival, a reset of the goal by the heading, is not separated | Mussells Pires 2024, 16 CsChrimson flies | `reports/bio/mussellspires2024_scout/step4.json`, 4a to 4c, D-266, read by `scripts/bio/engine_fly_rows.py` | B |
| fly, goal | the goal valley's width w_g, the distance from the old goal at which the return share crosses one half, by a logistic of the return against the landing's distance across D-266's classed lights with a readable landing | the return share 0.95 at 0°, 0.94 at 90° and 0.92 at 180° over 85 lights, returned landings 63°, 107° and 132° from the old goal at the median and the 75th and 90th percentiles. No crossing inside 180°, the fitted crossing at 1,091°, so the valley spans the ring with no rim within 180° and the engine runs it rimless, at 180°. It replaces the bound of 86°, site A's median landing, set after the Maimon light preset missed at that bound, the miss kept in the presets' report | Mussells Pires 2024, 16 CsChrimson flies | `reports/bio/mussellspires2024_scout/step4.json`, 4c, D-266, D-276, read by `scripts/bio/engine_fly_rows.py` | B |
| fly, direct | the goal light's strength at each end of the valley's stiffness, a pull toward the site solved by the engine so that the landing read at D-266's time, the first frame after the 30 s light, lies at the measured median share | 1.123, 2.094 and 3.420 per s at the low, middle and high stiffness, landing the bump at 0.69 to 0.69 against the measured 0.69 (0.54 to 0.82) of 300 lights in 16 flies. It replaces the equilibrium formula, k_g times the share over one less the share, which read the landing at equilibrium and not at D-266's frame | the same | `reports/bio/engine_fly_rows.json`, written by `scripts/bio/engine_fly_rows.py`, from `reports/bio/mussellspires2024_scout/step4.json`, 4c, D-266, D-276 | B |
| fly, gate | the compass-to-goal gain, derived, a ratio across two populations of flies, FC2 in some and EPG in others: the goal's median per fly over the compass's on 90° bar jumps. A later measurement in one population replaces it | 0.176, 10.9° (2.5 to 12.7) over 61.8° (24.9 to 75.6). The engine composes 0.122 from the scene to the goal against the measured 0.121. A light on the compass reaches the goal at this gain as a consequence of the wiring, untested, since no recording has both rings, grade D for that consequence | Mussells Pires 2024, 15 FC2 and 9 EPG flies, 223 and 146 readable jumps | `reports/bio/mussellspires2024_scout/step4.json` and `step4_epg_fourier.json`, 4d, D-266, D-267, D-275, read by `scripts/bio/engine_fly_rows.py` | B |
| fly, comparator | the turning's gain K, the turning K sin(goal less compass) in radians per second | 1, a convention. The read of the wing beats in Kim 2017's unread behaviour sessions would measure it | none | the engine fly v1 spec, written by `scripts/bio/engine_fly_rows.py` | E |
| fly, heading | the compass's gain on the fly's own turning, which moves the compass and its place c | 1, a convention, implied by the spec's heading channel fed by the turning and not named in it. Kim 2019's inverse-mapping subset, unread, would measure it | none | the engine fly v1 spec, written by `scripts/bio/engine_fly_rows.py` | E |
| fly, landscape | the compass landscape's form, fitted by the engine to figure 5's mean share against time in bump shifting and three-site power at 90° to 180° from each moved light's own landing in darkness, the form to be kept by the Kolmogorov distance to figure 4's settled shares | a basin of width 150°, k_c 0.156 per s. The Kolmogorov distances tie at 0.158 and 0.159 against a pull everywhere, k_c 0.219 per s, so the two forms are not separable on D-273's data. By Aarushi's ruling on #227 the basin is kept on the recorded tiebreak, figure 5's least squares, 10.7 against 13.1, with the other form as a sensitivity row below. The rival, the fly steering its compass back through its wings, is not separated, the fit giving the whole return to the landscape | Kim 2017, 527 moved lights | `reports/bio/engine_fly_rows.json`, written by `scripts/bio/engine_fly_rows.py`, from `reports/bio/kim2017_scout/step4.json` and `step4_lights.json.gz`, D-273 | B |
| fly, landscape | the sensitivity, the other form fitted the same way and not loaded by the engine | a pull everywhere, k_c 0.219 per s, figure 5's least squares 13.1, Kolmogorov 0.159 | Kim 2017, 527 moved lights | `reports/bio/engine_fly_rows.json`, written by `scripts/bio/engine_fly_rows.py`, D-273 | B |
| fly, direct | the compass light's strength per protocol, setting and distance, a pull toward the site solved so that the engine's share of readable landings at the site matches the record's, with the landscape kept | 0.513 to 2.958 per s over 21 cells, 0 of them more than 0.02 from the record's share at the solver's limit. The control flies' light is 0 by rule | Kim 2017, bump shifting at setting 35, two-site and three-site power by tertile | `reports/bio/engine_fly_rows.json`, written by `scripts/bio/engine_fly_rows.py`, D-273 | B |
| fly, heading | the scene's pull on the compass, solved so that a 90° jump in open loop moves the compass by the EPG flies' median per fly, with the landscape kept | 0.935 per s, moving the compass 61.8° against 61.8°, a share of 0.69 | Mussells Pires 2024, 9 EPG flies | `reports/bio/engine_fly_rows.json`, written by `scripts/bio/engine_fly_rows.py`, D-267 | B |
| fly, training | the trained shift's share of the attempted shift on the authors' flight read, after training and at 195 s after it, set by a preset and not learned | one bar 0.84 and 0.86, natural scene 0.89 and 0.79 | Kim 2019, 8 and 10 flies | `reports/bio/kim2019_scout/step4.json`, D-274, read by `scripts/bio/engine_fly_rows.py` | B |
| fly, training | the 60° partial-mapping group, its inside shift set by construction to the measured change for the preset, its outside carried by the trained map's falloff in v1.1 | 82° inside, set, against 30° measured outside the span. v1's hard span put the outside at the engine's noise alone (D-276), and in v1.1 the falloff row below, fitted on other flies, predicts it (D-281). Read with the group's error on its offset to the scene and the one-bar group's unreadable share and dark sigma, borrowed, the partial groups having no dark read | Kim 2019, OFFSET07v2, 10 flies | `reports/bio/kim2019_scout/step4.json`, 4e, D-274, D-276, read by `scripts/bio/engine_fly_rows.py` | rule |
| fly, noise | the FC2 goal's sigma over the whole recording, D-266's multi-lag line over every run of readable frames, the authors' stretches not selected and the bar jumps left out, a check row the engine does not load | 12.5° per square root of a second (11.2 to 13.9), with R 61 deg², beside the stable-stretch row's 11.5°, which the engine keeps. The engine's own goal read the same way is checked against this interval | Mussells Pires 2024, the 15 unlit FC2 flies | `reports/bio/fly_v1_1/goal_changes.json`, D-281, read by `scripts/bio/engine_fly_rows.py` | B |
| fly, goal | the goal changes, a move of the FC2 phase beyond 41.0° between D-266's windows that holds for 5 s, outside the bar jumps and the sham windows, entering the engine as a Poisson process that moves the valley's centre and the bump together, so the stored goal changes | 4.39 a minute pooled and 5.38 (3.53 to 5.76) per fly, 1,098 changes in 250 minutes, a median size of 46° and 47% positive, carried as 21 quantiles. A floor, since a change below the threshold is neither counted nor added and the null that set it leaves the valley out. The engine's own goal scanned the same way with no changes gives 0.47, 0.22 and 0.12 a minute at the low, middle and high stiffness, a check outside the spec kept by Aarushi's ruling | Mussells Pires 2024, the 15 unlit FC2 flies | `reports/bio/fly_v1_1/goal_changes.json` and `null_scan.json`, D-281, read by `scripts/bio/engine_fly_rows.py` | B |
| fly, training | the trained map's falloff outside its span, f(d) = 2^(-d/w) of the inside shift at the distance d from the span's nearest edge, w fitted by least squares of each outside probe's change, signed along its half map's inside change, on f(d) times the inside change | w 32.5° (1.0 to 91.8 over resampled flies, 205 of 1,000 at the search's floor of 1°), fitted on outside probes 20° to 110° from the edge, so f is 0.042 at 148°. Loosely fixed, the share by distance not falling steadily | Kim 2019, OFFSET07 and OFFSET07v5, the two 180° groups, 20 flies, spans on the shortest arc (D-281) | `reports/bio/fly_v1_1/map_falloff.json`, D-281, read by `scripts/bio/engine_fly_rows.py` | B |
| fly, training | the trained map's unsigned movement at the outside probes against the inside's, per fly, an exploratory reading the engine does not load | outside 58.8° (43.2 to 91.7), against the inside probes read alone, as each outside probe is, 47.1° (20.7 to 73.6) and the half maps' inside means 63.5°, the outside above the inside read alone in 13 of 20 flies. Training moves the map outside the span as much as inside it, mostly not in the inside change's direction, with the intervals overlapping | Kim 2019, OFFSET07 and OFFSET07v5, the two 180° groups, spans on the shortest arc | `reports/bio/fly_v1_1/map_falloff.json`, D-282, read by `scripts/bio/engine_fly_rows.py` | B |
| fly, lifetime | the goal's dwell, the time between moves of the FC2 goal of at least 41° that hold for 5 s, read by D-282's scan over the whole recordings, and its hazard | a median of 10.9 s per fly (9.5 to 15.4 over resampled flies), a ceiling since the counted rate of moves is a floor, 538 of 1,098 dwells ending in a move and the rest censored. The hazard per fly, binned from the Kaplan-Meier curve at 2 to 5, 5 to 10, 10 to 20, 20 to 40 s and beyond, is flat from 2 to 10 s and falls after, 0.083, 0.073, 0.048, 0.031, 0.020 per s as medians over flies, so it does not rise. Beside it, the Weibull shape k, 1.22 (1.12 to 1.31) truncated at 2 s and 0.84 (0.79 to 0.87) shifted to 2 s. The truncated fit is governed by the data at the truncation point and is not read. The plateau on the authors' selected stretches stays not measurable, the toy's selection control showing it in 45%, 64% and 84% of datasets at 8, 15 and 30 flies (D-271) | Mussells Pires 2024, the 15 unlit FC2 flies | `reports/bio/fly_dwell/dwell.json`, D-286, read by `scripts/bio/engine_fly_rows.py`, and `reports/bio/fly_ring_toy/pooled_sizes_claim3_summary.json`, D-271 | B |
| fly, read | the readability mask, each frame unreadable at random at the dataset's share. Real unreadable frames come in runs and the mask does not, a v1 simplification | the shares of the read rows above and of D-273 and D-274 | each dataset | the scouts' records, read by `scripts/bio/engine_fly_rows.py` | B |

## The engine's load list

What `intention.bio.engine` reads from this table, one key per value it runs on, each a JSON value
taken from a row above. A key absent here is a parameter without a row, and the engine refuses a
trial that needs it. A grade of rule marks a convention set by a ruling, not a measurement.

| key | value | grade | row above |
|---|---|---|---|
| `store.record` | `"reports/bio/chen_fit/runs/chen_fit.json.gz"` | B | the store, its shape at 650ea8e |
| `store.commit` | `"650ea8e"` | B | the same |
| `store.left` | `-1.509` | B | store, left stable point |
| `store.ridge` | `-0.257` | B | store, the hill |
| `store.right` | `1.491` | B | store, right stable point |
| `store.range` | `[-5.1816, 4.0408]` | B | store, range, where the ball reflects |
| `depth.schedule` | `"static"` | B | depth, schedule within the delay, static by the curve's shape (D-226) |
| `depth.across_trials` | `"trained"` | E | depth, across trials, the valleys built through training, unmeasured in mice (D-231) |
| `noise.chen2021` | `{"record": "reports/bio/chen_fit/runs/chen_fit.json.gz", "median": 1.04}` | B | noise, Chen 2021 |
| `noise.inagaki2019` | `{"record": "reports/bio/runs/nuisance_table.json.gz", "median": 1.66}` | B | noise, Inagaki 2019 |
| `noise.finkelstein2021` | `{"record": "reports/bio/finkelstein_fit/runs/finkelstein_fit.json.gz", "median": 0.80}` | B | noise, Finkelstein 2021 |
| `noise.map2024` | `{"record": "reports/bio/runs/map2024_nuisance.json.gz", "median": 1.29}` | B | noise, 000363 |
| `noise.map2024_late` | `{"record": "reports/bio/runs/map2024_nuisance_late.json.gz", "median": 1.65}` | B | noise, 000363 late light |
| `noise.factor` | `0.453` | C | noise, the behavioural sigma, the factor on each session's read sigma at which the ball's error curve fits Inagaki's (D-247, D-253) |
| `lapse.chen2021` | `{"right_far_left": 0.122, "left_far_right": 0.127}` | B | readout, a sensitivity, the two lapse rates, Chen 2021 (D-214, D-253) |
| `lapse.inagaki2019` | `{"right_far_left": 0.124, "left_far_right": 0.109}` | B | readout, a sensitivity, the two lapse rates, Inagaki 2019 (D-214, D-253) |
| `lapse.finkelstein2021` | `{"right_far_left": 0.122, "left_far_right": 0.127}` | B | the same, Chen 2021, borrowed for Finkelstein 2021, which has none of its own (D-253) |
| `lapse.map2024_late` | `{"right_far_left": 0.122, "left_far_right": 0.127}` | B | the same, Chen 2021, borrowed for 000363's late light, which has none of its own (D-259) |
| `timing.chen2021` | `{"sample": 1.3, "delay": 1.7}` | B | timing, Chen 2021 |
| `timing.inagaki2019` | `{"sample": 1.15, "delay": 2.0}` | B | timing, Inagaki 2019 |
| `timing.finkelstein2021` | `{"sample": 0.85, "delay": 2.0}` | B | timing, Finkelstein 2021 |
| `timing.map2024` | `{"sample": 0.65, "delay": 1.2}` | B | timing, 000363 |
| `timing.map2024_late` | `{"sample": 0.65, "delay": 1.2}` | B | timing, 000363 late light |
| `timing.inagaki2019.random_delays` | `[0.3, 0.5, 0.6, 0.7, 0.9, 1.2, 1.8, 2.0, 2.4, 3.2, 3.6, 4.0, 5.0]` | B | timing, the random-delay task's thirteen delays |
| `read.latency.finkelstein2021` | `0.284` | B | read, the time the side is read after the go cue |
| `read.latency.chen2021` | `0.0` | rule | read at the go cue, as the cross-lab spec reads it |
| `read.latency.inagaki2019` | `0.0` | rule | the same |
| `read.latency.map2024` | `0.0` | rule | the same |
| `read.latency.map2024_late` | `0.0` | rule | the same |
| `light.inagaki2019` | `{"onset": 0.0, "full": 0.6, "ramp": 0.4}` | C | light, Inagaki's early-delay light |
| `light.map2024` | `{"onset": 0.0, "full": 0.5, "ramp": 0.0}` | B | light, 000363's early light |
| `light.chen2021` | `{"onset": 0.004, "full": 0.610, "ramp": 0.154}` | B | light, Chen's light from the laser trace, the fit half's medians (rule C6, D-258) |
| `light.map2024_late` | `{"onset": 0.700, "full": 0.500, "ramp": 0.0}` | B | light, 000363's late light, the fit half's medians (D-259) |
| `direct.chen2021.both.13.7` | `{"form": "pull to zero", "g": 0.625}` | B | direct, push g, a pull toward the middle, stable point starts, D-259, D-261 |
| `direct.chen2021.left.4.4` | `{"form": "pull to zero", "g": 1.592}` | B | direct, push g, a pull toward the middle, stable point starts, D-259, D-261 |
| `direct.chen2021.right.4.4` | `{"form": "pull to zero", "g": 1.176}` | B | direct, push g, a pull toward the middle, stable point starts, D-259, D-261 |
| `direct.inagaki2019.both.0.2` | `{"form": "pull to zero", "g": 2.381}` | B | direct, push g, a pull toward the middle, stable point starts, D-259, D-261 |
| `direct.inagaki2019.both.0.3` | `{"form": "pull to zero", "g": 1.997}` | B | direct, push g, a pull toward the middle, stable point starts, D-259, D-261 |
| `direct.map2024.left.5.5` | `{"form": "pull to zero", "g": 0.561}` | B | direct, push g, a pull toward the middle, stable point starts, D-259, D-261 |
| `direct.map2024.right.5.5` | `{"form": "pull to zero", "g": 0.000}` | B | direct, push g, a pull toward the middle, stable point starts, D-259, D-261 |
| `direct.map2024.both.5.5` | `{"form": "pull to zero", "g": 0.130}` | B | direct, push g, a pull toward the middle, stable point starts, D-259, D-261 |
| `direct.map2024.no_opsin.5.5` | `{"form": "pull to zero", "g": 0.0}` | rule | light without opsin silences nothing, SC043 (D-203) |
| `direct.map2024_late.left.5.5` | `{"form": "pull to zero", "g": 0.000}` | B | direct, push g, 000363 late light, D-259 |
| `direct.map2024_late.right.5.5` | `{"form": "pull to zero", "g": 0.187}` | B | the same |
| `direct.map2024_late.both.5.5` | `{"form": "pull to zero", "g": 0.000}` | B | the same |
| `direct.map2024_late.no_opsin.5.5` | `{"form": "pull to zero", "g": 0.000}` | B | direct, SC043's own pull, 000363 late light, D-259 |
| `gate.ratio` | `0.1` | D | gate, gain schedule |
| `input.finkelstein2021.right` | `{"push": -0.441, "pull": 1.357}` | B | input, signed push and pull from the stable points |
| `input.pulse` | `0.4` | B | input, onsets and pulse length |
| `input.mini` | `0.333` | B | input, a Mini pulse against a Full one, the median over sessions |
| `input.onsets` | `{"presample": -1.8, "early": 0.4, "late": 1.2}` | B | input, onsets, here from the delay's start |
| `cells.config` | `"configs/bio/toy_mouse.yaml"` | D | cells, tuning shapes, with baselines from the Inagaki card (B) |
| `engine.dt` | `0.001` | rule | Euler at 1 ms, as every engine run here |
| `fly.goal.sigma` | `11.52` | B | fly, noise, the FC2 goal's sigma |
| `fly.goal.stiffness` | `{"low": 0.415, "high": 0.882}` | B | fly, goal, the valley's stiffness, carried as the interval |
| `fly.goal.width` | `180.0` | B | fly, goal, the valley's width, 180 for no rim within 180° (D-276) |
| `fly.gate` | `{"gain": 0.1764}` | B | fly, gate, the compass-to-goal gain, derived |
| `fly.comparator` | `1.0` | E | fly, comparator, K, a convention |
| `fly.compass.turning` | `1.0` | E | fly, heading, the compass's gain on the turning, a convention |
| `fly.read.mussellspires2024` | `{"frame_s": 0.1987, "goal": {"sqrt_r": 7.03, "unreadable": 0.341}, "compass": {"sqrt_r": 12.05, "unreadable": 0.062}}` | B | fly, noise and read, the read error, the unreadable share and the frame |
| `fly.read.mussellspires2024_chr` | `{"frame_s": 0.2974, "goal": {"sqrt_r": 10.53, "unreadable": 0.908}}` | B | fly, noise and read, the read error, the unreadable share and the frame |
| `fly.read.kim2017_bump_shifting` | `{"frame_s": 0.09, "compass": {"sqrt_r": 7.48, "unreadable": 0.51}}` | B | fly, noise and read, the read error, the unreadable share and the frame |
| `fly.read.kim2017_control` | `{"frame_s": 0.07, "compass": {"sqrt_r": 11.43, "unreadable": 0.647}}` | B | fly, noise and read, the read error, the unreadable share and the frame |
| `fly.read.kim2017_two_site_power` | `{"frame_s": 0.1298, "compass": {"sqrt_r": 12.94, "unreadable": 0.78}}` | B | fly, noise and read, the read error, the unreadable share and the frame |
| `fly.read.kim2017_three_site_power` | `{"frame_s": 0.1271, "compass": {"sqrt_r": 7.28, "unreadable": 0.537}}` | B | fly, noise and read, the read error, the unreadable share and the frame |
| `fly.read.kim2019_one_bar` | `{"frame_s": 0.102, "compass": {"sqrt_r": 7.27, "unreadable": 0.628}}` | B | fly, noise and read, the read error, the unreadable share and the frame |
| `fly.read.kim2019_natural_scene` | `{"frame_s": 0.102, "compass": {"sqrt_r": 6.81, "unreadable": 0.462}}` | B | fly, noise and read, the read error, the unreadable share and the frame |
| `fly.read.kim2019_partial_60` | `{"frame_s": 0.102, "compass": {"sqrt_r": 5.87, "unreadable": 0.628}}` | B | fly, noise and read, the group's read error on its offset to the scene and the one-bar group's unreadable share, borrowed, the partial groups having no dark read |
| `fly.compass.sigma.mussellspires2024` | `26.91` | B | fly, noise, the compass's sigma |
| `fly.compass.sigma.mussellspires2024_chr` | `26.91` | B | fly, noise, the compass's sigma |
| `fly.compass.sigma.kim2017_bump_shifting` | `16.97` | B | fly, noise, the compass's sigma |
| `fly.compass.sigma.kim2017_control` | `9.0` | B | fly, noise, the compass's sigma |
| `fly.compass.sigma.kim2017_two_site_power` | `12.15` | B | fly, noise, the compass's sigma |
| `fly.compass.sigma.kim2017_three_site_power` | `13.38` | B | fly, noise, the compass's sigma |
| `fly.compass.sigma.kim2019_one_bar` | `10.26` | B | fly, noise, the compass's sigma |
| `fly.compass.sigma.kim2019_natural_scene` | `8.34` | B | fly, noise, the compass's sigma |
| `fly.compass.sigma.kim2019_partial_60` | `10.26` | B | fly, noise, the one-bar group's dark sigma, borrowed |
| `fly.training.one_bar` | `{"after": 0.841, "195 s": 0.857}` | B | fly, training, the trained share after training and at 195 s |
| `fly.training.natural_scene` | `{"after": 0.888, "195 s": 0.793}` | B | fly, training, the trained share after training and at 195 s |
| `fly.training.partial_60` | `{"set": 1.0}` | rule | fly, training, the 60° partial group's inside shift set to the measured change by construction, the preset passing it as the attempted shift (D-276) |
| `fly.goal.changes` | `{"rate_per_min": 4.394, "sizes_quantiles_deg": [-170.8, -76.0, -58.8, -52.7, -48.7, -46.5, -45.0, -44.1, -43.0, -42.2, -41.4, 41.4, 42.3, 43.6, 44.7, 46.0, 48.0, 51.8, 59.3, 73.0, 177.0]}` | B | fly, goal, the goal changes' rate a minute and their sizes' 21 quantiles, a floor (D-281) |
| `fly.training.edge` | `{"form": "2^(-d/w)", "half_deg": 32.5}` | B | fly, training, the trained map's falloff outside its span and its half distance (D-281) |
| `fly.compass.landscape` | `{"form": "basin", "k": 0.1559, "w": 150.0}` | B | fly, landscape, the form kept and its fitted numbers |
| `fly.compass.scene` | `{"pull": 0.9352, "share": 0.6865}` | B | fly, heading, the scene's pull on the compass and the share of a 90° jump it gives |
| `fly.light.goal.mussellspires2024_chr` | `{"pull": {"low": 1.1231, "middle": 2.0942, "high": 3.4198}, "landing_share": 0.6896}` | B | fly, direct, the goal light's strength at each end of the stiffness (D-276) |
| `fly.light.compass.kim2017_bump_shifting.135-180` | `{"pull": 2.099}` | B | fly, direct, the compass light, bump shifting, 135 to 180 |
| `fly.light.compass.kim2017_bump_shifting.45-90` | `{"pull": 1.757}` | B | fly, direct, the compass light, bump shifting, 45 to 90 |
| `fly.light.compass.kim2017_bump_shifting.90-135` | `{"pull": 2.011}` | B | fly, direct, the compass light, bump shifting, 90 to 135 |
| `fly.light.compass.kim2017_three_site_power.135-180.10-and-above` | `{"pull": 1.298}` | B | fly, direct, the compass light, three-site power, 135 to 180, setting 10 and above |
| `fly.light.compass.kim2017_three_site_power.135-180.7.8-to-below-10` | `{"pull": 1.316}` | B | fly, direct, the compass light, three-site power, 135 to 180, setting 7.8 to below 10 |
| `fly.light.compass.kim2017_three_site_power.135-180.below-7.8` | `{"pull": 0.88}` | B | fly, direct, the compass light, three-site power, 135 to 180, setting below 7.8 |
| `fly.light.compass.kim2017_three_site_power.45-90.10-and-above` | `{"pull": 2.567}` | B | fly, direct, the compass light, three-site power, 45 to 90, setting 10 and above |
| `fly.light.compass.kim2017_three_site_power.45-90.7.8-to-below-10` | `{"pull": 1.733}` | B | fly, direct, the compass light, three-site power, 45 to 90, setting 7.8 to below 10 |
| `fly.light.compass.kim2017_three_site_power.45-90.below-7.8` | `{"pull": 2.958}` | B | fly, direct, the compass light, three-site power, 45 to 90, setting below 7.8 |
| `fly.light.compass.kim2017_three_site_power.90-135.10-and-above` | `{"pull": 2.386}` | B | fly, direct, the compass light, three-site power, 90 to 135, setting 10 and above |
| `fly.light.compass.kim2017_three_site_power.90-135.7.8-to-below-10` | `{"pull": 1.195}` | B | fly, direct, the compass light, three-site power, 90 to 135, setting 7.8 to below 10 |
| `fly.light.compass.kim2017_three_site_power.90-135.below-7.8` | `{"pull": 1.264}` | B | fly, direct, the compass light, three-site power, 90 to 135, setting below 7.8 |
| `fly.light.compass.kim2017_two_site_power.135-180.6-to-below-8` | `{"pull": 0.629}` | B | fly, direct, the compass light, two-site power, 135 to 180, setting 6 to below 8 |
| `fly.light.compass.kim2017_two_site_power.135-180.8-and-above` | `{"pull": 0.594}` | B | fly, direct, the compass light, two-site power, 135 to 180, setting 8 and above |
| `fly.light.compass.kim2017_two_site_power.135-180.below-6` | `{"pull": 0.682}` | B | fly, direct, the compass light, two-site power, 135 to 180, setting below 6 |
| `fly.light.compass.kim2017_two_site_power.45-90.6-to-below-8` | `{"pull": 0.924}` | B | fly, direct, the compass light, two-site power, 45 to 90, setting 6 to below 8 |
| `fly.light.compass.kim2017_two_site_power.45-90.8-and-above` | `{"pull": 0.624}` | B | fly, direct, the compass light, two-site power, 45 to 90, setting 8 and above |
| `fly.light.compass.kim2017_two_site_power.45-90.below-6` | `{"pull": 0.654}` | B | fly, direct, the compass light, two-site power, 45 to 90, setting below 6 |
| `fly.light.compass.kim2017_two_site_power.90-135.6-to-below-8` | `{"pull": 0.534}` | B | fly, direct, the compass light, two-site power, 90 to 135, setting 6 to below 8 |
| `fly.light.compass.kim2017_two_site_power.90-135.8-and-above` | `{"pull": 0.513}` | B | fly, direct, the compass light, two-site power, 90 to 135, setting 8 and above |
| `fly.light.compass.kim2017_two_site_power.90-135.below-6` | `{"pull": 0.598}` | B | fly, direct, the compass light, two-site power, 90 to 135, setting below 6 |
| `fly.light.compass.kim2017_control.45-90` | `{"pull": 0.0}` | rule | fly, direct, the control flies' light pulls nothing, D-273 |
| `fly.light.compass.kim2017_control.90-135` | `{"pull": 0.0}` | rule | fly, direct, the control flies' light pulls nothing, D-273 |
| `fly.light.compass.kim2017_control.135-180` | `{"pull": 0.0}` | rule | fly, direct, the control flies' light pulls nothing, D-273 |
