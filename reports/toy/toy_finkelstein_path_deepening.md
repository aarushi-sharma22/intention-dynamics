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
