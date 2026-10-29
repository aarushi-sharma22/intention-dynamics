# Review package, version 2: draft

Started on 26 October 2026 (#188). Not yet sent. Aarushi decides when it goes and what it holds,
and sections are added as it is built.

## Results

The lifetime on Chen's fitted store, exploratory: 27.7 s, 95% interval 19.5 to 36.0 s, median
12.0 s, over 57 sessions, with the one session the registered ratio flag marks set aside, and no
session's median at the 600 s cap, so the figures are exact (#177,
`reports/bio/chen_fit/exploratory_lifetime.md`).

The lifetime carried across datasets, exploratory (D-197, D-198). A static store with that lifetime
predicts that the share of trials switched by the end of a delay d is 1 - 2^(-d / 27.7), 2.5% after
1 s. Over Inagaki's 34 random-delay sessions, whose undisturbed trials run at delays from 0.3 to
5.0 s, a least-squares line through the predicted shares at their delays, weighted by their trials,
rises 2.38 points per second, 1.85 to 3.30 over the lifetime's interval. The mice's error rate
rises 2.72 points per second pooled over sessions, 95% interval 1.69 to 3.61, and 1.83 within
session, 0.88 to 2.75, against the prediction's 2.38 taken the same way, 1.85 to 3.31
(`reports/bio/exploratory_delay_errors.md`). The prediction lies inside both observed intervals.
The level is offset: at 0.3 s the mice err on 16.8% of trials against 0.7% predicted, since the
store predicts switches only, and errors made for other reasons set the level, as the decomposition
in the Finkelstein draft's Known limits proposes (D-196).

## A proposal on depth

A proposal, not a finding (D-198). On the mice there is no measurable deepening of the store across
a hold of about two seconds. On Inagaki's random delays the error rate rises at the slope a static
store with Chen's lifetime predicts, above. On Chen the spread across trials of the filtered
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
