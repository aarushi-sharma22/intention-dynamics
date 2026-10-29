# The Finkelstein toy twins: the path test under D-186, the gate truth at the fit half's push (D-190)

Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at 4dd51e6 under D-179 as D-185 and D-186 amend it, with D-181's settings (#202). The depth and both forms may only deepen the landscape, their end-to-start ratio at least 1 (D-186). D-185's first run, without that bound, is `toy_finkelstein_path.md`. Four engine forms are fitted through the grid filter on the twins' fit halves and scored on their score halves, on Chen's fitted store with each twin's true sigma its session's read sigma (D-184). Each form's margin is its score-half log-likelihood over neither's, summed over twins, less its added parameters, with a 95% percentile interval over 1,000 resamples of twins, the fit held fixed.

Under D-190 the gate truth's push is 0.0341 times the cue, the fit half's gate gain, 0.147 at the delay's start and 0.000 at its end, over the toy's at 1 times the cue, 4.146 and 0.161, by their means (`reports/bio/finkelstein_fit/fit_note.md` at c6c35af). A twin's Mini pulse takes its session's measured share of a Full one, 0.333 to 0.500 (D-189), only the distractor trials are scored, and D-189's bound holds in the forms. The run at 1 times the cue stays as the validation at the cue's strength (`reports/toy/toy_finkelstein_path_deepening.md`).

## The gate truth

Chen's store, static with the push's gain falling to 1/10, at 0.0341008 times the cue, its flip share 18.5% at the early distractor and 17.9% at the late. 32 twins have a path session, 17 dropped under D-123 since their session gives no sigma (D-181). The spline's range is -2.56 to 2.55, the 5th to 95th percentile, where v2's 1st to 99th would give -4.24 to 4.50.

| form | over neither, raw | penalty | margin | 95% interval |
|---|---|---|---|---|
| depth | +0.1 | 1 | -0.9 | -1.8 to -0.2 |
| gate | +0.3 | 1 | -0.7 | -4.2 to +1.9 |
| both | +0.2 | 2 | -1.8 | -5.0 to +0.9 |

| form | fit log-likelihood | evaluations | converged | depth ratio | gain at the delay's start and end |
|---|---|---|---|---|---|
| neither | -4119541.9 | 588 | yes | 1.000 | 0.205, 0.205 |
| depth | -4119541.9 | 39 | yes | 1.000 | 0.206, 0.206 |
| gate | -4119541.6 | 117 | yes | 1.000 | 0.139, 0.269 |
| both | -4119541.6 | 42 | yes | 1.000 | 0.139, 0.269 |

## The pass conditions

| truth | condition | met |
|---|---|---|
| gate | gate wins | no |
| gate | depth not clear of zero | yes |
| gate | neither loses | no |

Only the gate truth ran (D-190). The gate half met, D-186's rule after D-185's result: no.

## The scored trials

The score halves' trials of the gate truth's twins at each size of the curve and on the full set, by class. The early and late distractors are the trials pushed 1.6 and 0.8 s before the go cue.

| twins | scored trials | plain | distractor | early | late |
|---|---|---|---|---|---|
| 8 | 1,020 | 163 | 857 | 368 | 489 |
| 16 | 1,901 | 317 | 1,584 | 716 | 868 |
| 24 | 2,915 | 579 | 2,336 | 1,097 | 1,239 |
| 32 | 3,868 | 761 | 3,107 | 1,460 | 1,647 |
