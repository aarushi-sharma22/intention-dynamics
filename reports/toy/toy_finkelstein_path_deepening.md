# The Finkelstein toy twins: the path test under D-186

Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at b283123 under D-179 as D-185 and D-186 amend it, with D-181's settings (#202). The depth and both forms may only deepen the landscape, their end-to-start ratio at least 1 (D-186). D-185's first run, without that bound, is `toy_finkelstein_path.md`. Four engine forms are fitted through the grid filter on the twins' fit halves and scored on their score halves, on Chen's fitted store with each twin's true sigma its session's read sigma (D-184). Each form's margin is its score-half log-likelihood over neither's, summed over twins, less its added parameters, with a 95% percentile interval over 1,000 resamples of twins, the fit held fixed.

## The gate truth

Chen's store, static with the push's gain falling to 1/10, at 1 times the cue, its flip share 66.5% at the early distractor and 43.7% at the late. 32 twins have a path session, 17 dropped under D-123 since their session gives no sigma (D-181). The spline's range is -2.40 to 2.68, the 5th to 95th percentile, where v2's 1st to 99th would give -4.12 to 4.62.

| form | over neither, raw | penalty | margin | 95% interval |
|---|---|---|---|---|
| depth | +0.1 | 1 | -0.9 | -1.7 to +0.1 |
| gate | +343.7 | 1 | +342.7 | +117.8 to +659.0 |
| both | +343.8 | 2 | +341.8 | +116.7 to +657.8 |

| form | fit log-likelihood | evaluations | converged | depth ratio | gain at the delay's start and end |
|---|---|---|---|---|---|
| neither | -4153101.9 | 504 | yes | 1.000 | 2.026, 2.026 |
| depth | -4153101.8 | 39 | yes | 1.000 | 2.026, 2.026 |
| gate | -4152724.9 | 858 | yes | 1.000 | 4.146, 0.161 |
| both | -4152724.9 | 42 | yes | 1.000 | 4.146, 0.161 |

## The depth truth

Chen's store, at depth ratio 10 with a constant gain, at 1 times the cue, its flip share 53.1% at the early distractor and 61.0% at the late. 35 twins have a path session, 14 dropped under D-123 since their session gives no sigma (D-181). The spline's range is -2.24 to 2.39, the 5th to 95th percentile, where v2's 1st to 99th would give -3.43 to 4.26.

| form | over neither, raw | penalty | margin | 95% interval |
|---|---|---|---|---|
| depth | +0.1 | 1 | -0.9 | -2.8 to +0.8 |
| gate | +3.1 | 1 | +2.1 | -9.2 to +14.0 |
| both | +3.2 | 2 | +1.2 | -9.6 to +12.9 |

| form | fit log-likelihood | evaluations | converged | depth ratio | gain at the delay's start and end |
|---|---|---|---|---|---|
| neither | -3969508.1 | 672 | yes | 1.000 | 1.848, 1.848 |
| depth | -3969508.1 | 52 | yes | 1.000 | 1.848, 1.848 |
| gate | -3969505.7 | 117 | yes | 1.000 | 1.691, 1.978 |
| both | -3969505.7 | 42 | yes | 1.000 | 1.691, 1.979 |

## The pass conditions

| truth | condition | met |
|---|---|---|
| gate | gate wins | yes |
| gate | depth spans zero | yes |
| gate | neither loses | yes |
| depth | depth wins | no |
| depth | gate spans zero | yes |
| depth | neither loses | no |

All met, D-179's rule: no. The gate half met, D-186's rule after D-185's result: yes.

## The size curve

| truth | twins | depth over neither (95% interval) | gate over neither (95% interval) | both over neither (95% interval) |
|---|---|---|---|---|
| gate | 8 | -1.0 (-1.3 to -0.7) | +65.6 (+5.2 to +150.5) | +64.6 (+4.3 to +149.4) |
| gate | 16 | -0.9 (-1.5 to -0.4) | +86.9 (+26.4 to +182.1) | +85.8 (+24.9 to +181.5) |
| gate | 24 | -1.0 (-2.1 to -0.0) | +166.1 (+68.4 to +266.5) | +165.1 (+67.7 to +265.5) |
| gate | 32 | -0.9 (-1.7 to +0.1) | +342.7 (+117.8 to +659.0) | +341.8 (+116.7 to +657.8) |

## The pass conditions under D-187

D-187 reads the second condition as the other form not clear of zero, its interval's lower end at or below zero, in place of D-179's "spans zero", after D-186's run showed that a form fitted at its bound sits at minus its penalty with an interval below zero. Recomputed from the fits of b283123, nothing refitted.

| truth | twins | condition | met under D-187 | met under D-179's words |
|---|---|---|---|---|
| gate | full set | gate wins | yes | yes |
| gate | full set | depth not clear of zero | yes | yes |
| gate | full set | neither loses | yes | yes |
| depth | full set | depth wins | no | no |
| depth | full set | gate not clear of zero | yes | yes |
| depth | full set | neither loses | no | no |
| gate | 8 | gate wins | yes | yes |
| gate | 8 | depth not clear of zero | yes | no |
| gate | 8 | neither loses | yes | yes |
| gate | 16 | gate wins | yes | yes |
| gate | 16 | depth not clear of zero | yes | no |
| gate | 16 | neither loses | yes | yes |
| gate | 24 | gate wins | yes | yes |
| gate | 24 | depth not clear of zero | yes | no |
| gate | 24 | neither loses | yes | yes |

Under D-187 the gate half is met on the full set and at every size: yes. Both halves, D-179's rule: no.

## The scored trials

The score halves' trials of the gate truth's twins at each size of the curve and on the full set, by class. The early and late distractors are the trials pushed 1.6 and 0.8 s before the go cue.

| twins | scored trials | plain | distractor | early | late |
|---|---|---|---|---|---|
| 8 | 1,020 | 163 | 857 | 368 | 489 |
| 16 | 1,901 | 317 | 1,584 | 716 | 868 |
| 24 | 2,915 | 579 | 2,336 | 1,097 | 1,239 |
| 32 | 3,868 | 761 | 3,107 | 1,460 | 1,647 |

## The margins by trial class

The fits above rescored on their score halves by trial class, nothing refitted (b283123). On a plain trial the push is absent, so gate and neither share a form there, but each is fitted on its own and their splines differ, so the plain trials carry part of the margin. The margins on the distractor trials alone are less one parameter for gate and depth and two for both, as above.

| truth | twins | plain trials, gate over neither, raw | gate over neither, distractor trials | depth over neither, distractor trials |
|---|---|---|---|---|
| gate | 32 | +16.8 | +325.9 (+111.9 to +632.1) | -0.7 (-1.3 to -0.1) |
| depth | 35 | +1.2 | +0.9 (-9.5 to +12.1) | -1.2 (-2.8 to +0.3) |
| gate | 8 | +1.5 | +64.1 (+7.5 to +144.6) | -1.0 (-1.2 to -0.7) |
| gate | 16 | +2.5 | +84.4 (+22.9 to +171.6) | -1.0 (-1.4 to -0.5) |
| gate | 24 | +2.8 | +163.3 (+72.3 to +266.7) | -0.8 (-1.5 to -0.0) |
