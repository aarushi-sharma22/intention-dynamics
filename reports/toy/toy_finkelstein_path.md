# The Finkelstein toy twins: the path test (D-179, D-185)

Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at dcee182 under D-179 as D-185 amends it, with D-181's settings (#202). Four engine forms are fitted through the grid filter on the twins' fit halves and scored on their score halves, on Chen's fitted store with each twin's true sigma its session's read sigma (D-184). Each form's margin is its score-half log-likelihood over neither's, summed over twins, less its added parameters, with a 95% percentile interval over 1,000 resamples of twins, the fit held fixed.

## The gate truth

Chen's store, static with the push's gain falling to 1/10, at 1 times the cue, its flip share 66.5% at the early distractor and 43.7% at the late. 32 twins have a path session, 17 dropped under D-123 since their session gives no sigma (D-181). The spline's range is -2.40 to 2.68, the 5th to 95th percentile, where v2's 1st to 99th would give -4.12 to 4.62.

| form | over neither, raw | penalty | margin | 95% interval |
|---|---|---|---|---|
| depth | +124.4 | 1 | +123.4 | +23.7 to +223.6 |
| gate | +343.7 | 1 | +342.7 | +117.8 to +659.0 |
| both | +467.1 | 2 | +465.1 | +193.1 to +852.0 |

| form | fit log-likelihood | evaluations | converged | depth ratio | gain at the delay's start and end |
|---|---|---|---|---|---|
| neither | -4153101.9 | 504 | yes | 1.000 | 2.026, 2.026 |
| depth | -4153002.3 | 377 | yes | 0.452 | 1.938, 1.938 |
| gate | -4152724.9 | 858 | yes | 1.000 | 4.146, 0.161 |
| both | -4152612.1 | 532 | yes | 0.410 | 4.168, 0.092 |

## The depth truth

Chen's store, at depth ratio 10 with a constant gain, at 1 times the cue, its flip share 53.1% at the early distractor and 61.0% at the late. 35 twins have a path session, 14 dropped under D-123 since their session gives no sigma (D-181). The spline's range is -2.24 to 2.39, the 5th to 95th percentile, where v2's 1st to 99th would give -3.43 to 4.26.

| form | over neither, raw | penalty | margin | 95% interval |
|---|---|---|---|---|
| depth | +2.1 | 1 | +1.1 | -35.4 to +34.6 |
| gate | +3.1 | 1 | +2.1 | -9.2 to +14.0 |
| both | +4.8 | 2 | +2.8 | -32.9 to +36.1 |

| form | fit log-likelihood | evaluations | converged | depth ratio | gain at the delay's start and end |
|---|---|---|---|---|---|
| neither | -3969508.1 | 672 | yes | 1.000 | 1.848, 1.848 |
| depth | -3969494.2 | 390 | yes | 0.740 | 1.831, 1.831 |
| gate | -3969505.7 | 117 | yes | 1.000 | 1.691, 1.978 |
| both | -3969492.6 | 126 | yes | 0.742 | 1.703, 1.947 |

## The pass conditions

| truth | condition | met |
|---|---|---|
| gate | gate wins | yes |
| gate | depth spans zero | no |
| gate | neither loses | yes |
| depth | depth wins | no |
| depth | gate spans zero | yes |
| depth | neither loses | no |

All met: no.
