# Review package, version 2: draft

Started on 26 October 2026 (#188). Not yet sent. Aarushi decides when it goes and what it holds,
and sections are added as it is built.

## Results

The lifetime, exploratory, as D-253 leaves it. Read through the one-line instrument, Chen's fitted
store run at each session's read sigma gives lifetimes with a mean of 27.7 s, 95% interval 19.5 to
36.0 s, and a median of 12.0 s, over 57 sessions with the one session the registered ratio flag
marks set aside (#177, `reports/bio/chen_fit/exploratory_lifetime.md`), and the shared store at the
pooled read sigma, 1.513, has a lifetime of 5.8 s, 4.6 to 7.8 (D-226,
`reports/bio/engine/depth_d226.md`). Behaviour asks for more. The mice's error rate rises 1.83
points per second within session on Inagaki's delays, 0.88 to 2.75, which the same store gives at a
lifetime of 36.5 s, reached at a pooled sigma of 0.682 (D-239,
`reports/toy/two_axis_sigma_factor.md`). That figure came through a constant hazard, but the ball's
own error curve across Inagaki's thirteen delays asks for the same store: a factor of 0.453, 0.341
to 0.614, on every session's read sigma and a first-passage lifetime of 36.1 s, 18.9 to 95.5, so the
misfit is real in level and not a slope read as a lifetime (D-247,
`reports/toy/toy_lifetime_curve_d247.md`). The instrument explanations of the gap were checked and are
ruled out. Activity off the choice axis does not inflate the read noise: four activity axes carry at
most about 6% of the one-line steps' variance (D-237,
`reports/bio/chen_fit/exploratory_activity_modes.md`), every direction off the choice mode together
takes the pooled read sigma at most to 1.110 (D-238,
`reports/bio/chen_fit/exploratory_nonchoice_bound.md`), and twins built to test it could not be made
to load activity onto the read as Chen's data do (D-240, D-241,
`reports/toy/toy_two_axis_stage1.md`). The decode does not read the valleys too shallow or the noise
too high: on the v2 twins it reads the wells deeper than the ball's, keeps the read sigma at or a
little below the ball's, and leaves the lifetime at the same sigma unchanged (D-242,
`reports/toy/toy_flattening_d242.md`). So the misfit is in the model's picture and not in its
reading (D-243). The proposal, not a finding: the store is distributed across nodes that cover for
each other, the two hemispheres and the loops through thalamus and cerebellum, so that one
population's wells are left more often than the animal's goal is, and the lifetime the law is about
belongs to the loop. On Chen's two hemispheres, each read from its own units, the lick follows both
together more than either alone, but one store read through two noisy windows would give the same
pattern (`reports/bio/chen_fit/exploratory_hemispheres_d243.md`). The control on twins settles it
for this form. Calibrated to each hemisphere's crossing rate and to the mice's wrong licks where
neither hemisphere crossed, twins of one store match both follow rates, 19.8% and 49.2% against the
mice's 20.6% and 48.9%, and twins of two coupled stores, pulled so that the pair has the mice's
lifetime, match neither, 11.9% and 23.8% (D-245, D-246, `reports/toy/toy_hemispheres_d246.md`). The
hemisphere test favours one store, the two-store form of the proposal is not supported, and the
misfit is open. The engine now runs at the behavioural sigma, 0.453 of each session's read sigma,
with the comparator's measured lapses, a change in two parameters so that no hit is credited to
sigma alone. Run before and after with the same random numbers, the silencing row under stable
point starts comes nearer the mice without a hit, the undisturbed error rate on Chen loses its hit,
17.79% observed against 15.20% (14.04 to 16.60) predicted, and the two gates that failed still fail,
from their starts and not from the sigma (D-253, `reports/bio/engine/behavioural_sigma_d253.md`).

The lifetime carried across datasets, exploratory (D-197, D-198, D-221). Over Inagaki's 34
random-delay sessions, whose undisturbed trials run at delays from 0.3 to 5.0 s, the mice's error
rate rises 1.83 points per second within session, 0.88 to 2.75, and 2.72 pooled over sessions, 1.69
to 3.61 (`reports/bio/exploratory_delay_errors.md`). The engine, Chen's store run at each Chen
session's sigma in turn and read at the ridge at each delay, predicts 5.46 within session, 4.56 to
6.30 over resamples of Chen's sessions, a miss with the prediction above
(`reports/bio/engine/row1_reconcile.md`, D-221). The figure first given here, 2.38, came from the
mean lifetime, 1 - 2^(-d / 27.7), which understates a pooled error rate: averaging the sessions'
switched shares weights the fast sessions, whose lifetimes have a harmonic mean of 6.5 s against the
arithmetic 27.7 s. From each session's own lifetime pooled the same way the slope is 6.90, 5.39 to
8.61, and the engine sits below that because a ball that crossed the ridge can come back. The level
is offset too: at 0.3 s the mice err on 16.8% of trials against 3.8% from the engine, since the
store predicts switches only, and errors made for other reasons set the level, as the decomposition
in the Finkelstein draft's Known limits proposes (D-196).

## Depth

Static by the curve's shape (D-226), first written as a proposal with D-198. A store that deepens
through the hold makes switching slow, a hazard that falls with delay. On Inagaki's 34 random-delay
sessions, each with its own share of errors no switch makes, a Weibull hazard fits k = 2.46 (1.25 to
33.9) and beats a constant hazard by a likelihood ratio of 6.92 (p = 0.009), and k falls below 1 in
1.1% of resamples of sessions, so the hazard rises through the hold where deepening would make it
fall, as a static store's does while a ball leaves its well (`reports/bio/engine/depth_d226.md`). A
mixture of trials with different hazards would pull the pooled hazard down, not up, so it does not
explain the rise. What the static store does not fit is the level. At the pooled read sigma, 1.513,
the shared store's lifetime is 5.8 s (4.6 to 7.8) and predicts a rise of 9.41 points per second
(7.49 to 11.34) against the mice's 1.83, and the slope the mice show needs a lifetime near 36 s by
the same formula. So the read sigma overstates the noise that moves the plan, or the store's barrier
is higher than the fit gives, and behaviour supports neither the shared fit's lifetime nor the
sessions' lifetimes pooled (D-223, D-226). The first two were later checked and ruled out, as the
lifetime paragraph above gives (D-237 to D-243). On Chen the spread across trials of the filtered
positions grows through the delay, +0.74 per second on trials instructed left and +0.70 on trials
instructed right. On the left it rises from its low near 0.3 s to the go cue, and on the right to
1.76 at 1.5 s, then dips to near 1.71 over the last 0.15 s. Apart from that dip it does not narrow
late, as a store deepening through the hold would make it by pulling the positions toward its wells
(D-197, `reports/bio/chen_fit/exploratory_filter_variance.md`). On the Finkelstein toy the
distractor's effect is carried by the gate, the push's gain falling through the delay, and not by
depth. On Chen's measured store a gain falling to a tenth lowers the flip share 22.8 points from the
early distractor to the late, 66.5% to 43.7%, while no deepening lowers it at all, every depth
cell's flip share rising from early to late. The store's pull between its wells is at most 0.52 per
second against a push of 5 per second, and deepening to ten times scales it by at most 1.82 at the
go cue, so the path test cannot see it: on the twins of a store deepening to ten times, the depth
form's margin over neither is -0.9, 95% interval -2.8 to +0.8 (D-185, D-186,
`reports/toy/toy_finkelstein_store_sweep.md`, `reports/toy/toy_finkelstein_path_deepening.md`). The
place where depth is set and measured directly is the language model, where the landscape's depth is
a quantity the experiment controls rather than one it must infer.
