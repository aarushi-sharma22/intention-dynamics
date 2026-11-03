# The Finkelstein toy twins on Chen's fitted store: the sweep (D-183, D-184)

Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at 4e7887e under D-183 and D-184 (#202), on Chen's fitted store as `toy_finkelstein_store.md` sets it out, at the depth ratios of D-176, the pushes at 0.5, 1 and 2 times the cue and, on the static store, the gain ratios of D-177, the flips read at the lick. Each twin's true sigma is its session's read sigma, m = 1, as #183 took it on Chen (D-184), and its R knob is calibrated to its session's R. The toy's read sigma over its true sigma is reported beside the checks as a known limit of the toy decode and does not gate. A landscape is plausible when calibration, the pull, inside -0.065 to 0.632, and kept memory at the lick, at least 78.6%, pass. D-179's truths are the plausible gate and depth cells with the largest fall inside S5's order, 12 to 48 points.

The gate truth is Chen's store, static, push gain ratio 1/10, at 1 times the cue, falling 22.8 points (2.7 at 2 SE), 66.5% early to 43.7% late. No plausible depth cell falls by S5's order, so there is no depth truth.

At m = 1 the toy reads no sigma, its multi-lag slope not positive, from 13 twins at static, 15 twins at depth ratio 2, 14 twins at depth ratio 3, 14 twins at depth ratio 5, 13 twins at depth ratio 10. Their knob is calibrated on R all the same, and the read-to-true ratio is over the rest.

| landscape | twins | the toy's read sigma over its true sigma, median, a known limit | R reached over target | k - k_blur | kept memory | plausible |
|---|---|---|---|---|---|---|
| static | 49 | 0.619 | 0.985 | 0.054 | 87.9% | yes |
| depth ratio 2 | 49 | 0.675 | 0.987 | -0.051 | 87.9% | yes |
| depth ratio 3 | 49 | 0.695 | 0.993 | 0.032 | 88.0% | yes |
| depth ratio 5 | 49 | 0.677 | 1.018 | 0.121 | 87.9% | yes |
| depth ratio 10 | 49 | 0.717 | 1.025 | 0.078 | 87.9% | yes |

## The finding

On Chen's fitted store, each twin's true sigma its session's read sigma, only a push whose gain falls through the delay reproduces S5's fall. At gain ratio 1/10 and 1 times the cue the flip share falls 22.8 points, from 66.5% at the early distractor to 43.7% at the late, against S5's 64% to 40%. Deepening the store never does: at every depth ratio from 2 to 10 and every push the flip share rises from early to late, by 0.9 to 8.3 points, much as on the static store at a constant gain. This is a finding about the model on the toy and not about mice: in this engine, on this landscape, the distractor's fall comes from the push's gain and not from the landscape's depth.

## The store's pull

| where | drift's slope (per second) | time constant (s) |
|---|---|---|
| left stable point, -1.509 | -1.461 | 0.68 |
| right stable point, 1.491 | -1.365 | 0.73 |

Between the two wells the drift is at most 0.52 per second, against the push of 5 per second at 1 times the cue over its 0.4 s pulse. Deepening the store to 10 times its start scales the drift by at most 1.82 at the go cue.

## The flips, against S5's 24-point fall

| landscape | push gain ratio | push, times the cue | early, -1.6 s | late, -0.8 s | fall, points (2 SE) |
|---|---|---|---|---|---|
| static | 1 | 0.5 | 29.7% | 32.3% | -2.6 (2.6) |
| static | 1 | 1 | 52.4% | 60.9% | -8.5 (2.7) |
| static | 1 | 2 | 84.6% | 90.0% | -5.3 (1.9) |
| static | 1/2 | 0.5 | 32.2% | 29.2% | +2.9 (2.6) |
| static | 1/2 | 1 | 58.4% | 55.6% | +2.8 (2.7) |
| static | 1/2 | 2 | 87.9% | 85.6% | +2.3 (1.9) |
| static | 1/3 | 0.5 | 33.6% | 27.5% | +6.1 (2.6) |
| static | 1/3 | 1 | 61.3% | 51.6% | +9.7 (2.7) |
| static | 1/3 | 2 | 89.2% | 82.0% | +7.2 (1.9) |
| static | 1/5 | 0.5 | 35.5% | 26.1% | +9.4 (2.6) |
| static | 1/5 | 1 | 63.9% | 47.4% | +16.5 (2.7) |
| static | 1/5 | 2 | 90.3% | 78.5% | +11.8 (2.0) |
| static | 1/10 | 0.5 | 37.1% | 25.0% | +12.1 (2.6) |
| static | 1/10 | 1 | 66.5% | 43.7% | +22.8 (2.7) |
| static | 1/10 | 2 | 91.1% | 74.4% | +16.7 (2.0) |
| depth ratio 2 | 1 | 0.5 | 30.0% | 32.2% | -2.2 (2.6) |
| depth ratio 2 | 1 | 1 | 52.7% | 61.0% | -8.3 (2.7) |
| depth ratio 2 | 1 | 2 | 84.5% | 90.1% | -5.6 (1.9) |
| depth ratio 3 | 1 | 0.5 | 30.2% | 31.9% | -1.8 (2.6) |
| depth ratio 3 | 1 | 1 | 52.8% | 60.9% | -8.0 (2.7) |
| depth ratio 3 | 1 | 2 | 84.6% | 90.1% | -5.5 (1.9) |
| depth ratio 5 | 1 | 0.5 | 30.6% | 31.7% | -1.1 (2.6) |
| depth ratio 5 | 1 | 1 | 52.9% | 60.9% | -7.9 (2.7) |
| depth ratio 5 | 1 | 2 | 84.6% | 90.2% | -5.6 (1.8) |
| depth ratio 10 | 1 | 0.5 | 30.6% | 31.4% | -0.9 (2.6) |
| depth ratio 10 | 1 | 1 | 53.1% | 61.0% | -8.0 (2.7) |
| depth ratio 10 | 1 | 2 | 84.5% | 90.2% | -5.7 (1.9) |
