# Exploratory: does depth drift within a session on Chen? (D-231)

Exploratory, not registered. Built by `scripts/bio/chen_depth_thirds_exploratory.py` at 28f065a from the fit record of 650ea8e and the sessions' undisturbed trials alone, over 58 sessions. Each session's undisturbed trials are split by trial order into thirds, and the shared store is fitted through the grid filter on the first third's drift trials and on the last third's, each trial's last 600 ms of the delay at the session's sigma, and beside them on all the drift trials. The fitted store of the v2 fit, which also read the silenced trials' recovery phases, is the first row. Positions are in the rescaled units where the training trials end at -1 and +1, and depth is the rise of U, the negative integral of the drift, from a well to the hill, in those units squared per second.

| fit | drift trials | left well | hill | right well | depth, left | depth, right |
|---|---|---|---|---|---|---|
| the v2 fit's store, recovery phases and drift trials | all, with recovery phases | -1.509 | -0.257 | +1.491 | 0.325 | 0.600 |
| all drift trials, undisturbed only | 8,118 | -1.518 | -0.268 | +1.551 | 0.308 | 0.598 |
| first third | 2,754 | -1.506 | -0.291 | +1.502 | 0.277 | 0.573 |
| last third | 2,718 | -1.502 | -0.199 | +1.445 | 0.280 | 0.431 |

## The last third less the first

Over 1,000 resamples of sessions, the same draw for both thirds, in 1,000 of which both thirds keep two wells with one hill between. Each resample's refit is one Newton step from the third's fit, its per-session gradients and pooled Hessian by central differences.

| quantity | last less first | 95% interval |
|---|---|---|
| depth of the left well | +0.003 | -0.221 to +0.251 |
| depth of the right well | -0.142 | -0.440 to +0.157 |
| the hill's position | +0.092 | -0.194 to +0.401 |

Each third alone, 95% intervals over the same resamples: depth of the left well +0.094 to +0.504 on the first third and +0.119 to +0.477 on the last, depth of the right well +0.364 to +0.867 on the first third and +0.209 to +0.748 on the last, the hill's position -0.603 to +0.036 on the first third and -0.474 to +0.149 on the last.

## The one-step resamples against full refits

The first 3 resamples were also refitted in full on both thirds, started from the third's fit. The largest gap between the step and the refit, against the difference's interval width, is 0.014 against 0.472 in the depth of the left well, 0.015 against 0.596 in the depth of the right well, 0.051 against 0.595 in the hill's position.

## Each third's own read sigma

The fits above hold each session's sigma from all its drift trials. Read on each third's drift trials alone, the multi-lag sigma has a median of 0.989 on the first third over 54 sessions and 1.059 on the last over 56, and weighted by drift trials over the sessions with both, 1.620 and 1.460, the last less the first -0.157 (-0.459 to +0.102) over the same resamples.

Sessions left out: 0. The run took 7.1 minutes.
