# The Finkelstein toy twins: the barrier height swept (D-180)

Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at a158a3d under D-180 (#202). The flat wells' barrier between their bottoms is 1, 2, 4, 8 high, at the depth ratios of D-176, each twin's true sigma calibrated under D-178 so that its read sigma matches its session's. A landscape is plausible when calibration, the pull, inside -0.065 to 0.632, and kept memory at the lick, at least 78.6%, pass, the read sigma being matched by construction. D-179's truths are the plausible gate cell, static with a falling push gain, and the plausible depth cell, deepening with a constant gain, each with the largest fall.

Kept memory at the lick is 61.0% to 74.7% and passes its floor on 0 of the 20 landscapes, 0 of them plausible. No landscape keeps memory at any h, which says the read sigma is not the ball's noise, a question about the noise estimator before it is one about the toy, and the work stops here (D-180).

On the static wells kept memory is 74.7%, 70.6%, 68.7%, 61.1% at h 1, 2, 4, 8. The true sigma that matches the read rises with the barrier, 1.22 to 2.18 times the session's, while the ball's own multi-lag sigma in the delay's last 600 ms falls, 0.73 to 0.42 of the true sigma that drives it. A taller barrier holds the ball closer inside its well, so the same read sigma takes more driving noise, which carries the ball over the barrier more often.

| landscape | twins | true sigma over the session's, median | read sigma over the session's | R reached over target | k - k_blur | kept memory | plausible |
|---|---|---|---|---|---|---|---|
| h 1, static | 49 | 1.22 | 1.002 | 1.008 | 0.144 | 74.7% | no |
| h 1, depth ratio 2 | 49 | 1.38 | 1.001 | 0.995 | 0.194 | 72.9% | no |
| h 1, depth ratio 3 | 49 | 1.30 | 0.982 | 0.971 | 0.189 | 73.8% | no |
| h 1, depth ratio 5 | 49 | 1.43 | 1.003 | 1.020 | 0.079 | 71.0% | no |
| h 1, depth ratio 10 | 49 | 1.30 | 0.980 | 1.040 | 0.252 | 72.6% | no |
| h 2, static | 49 | 1.68 | 0.995 | 0.967 | 0.076 | 70.6% | no |
| h 2, depth ratio 2 | 49 | 1.68 | 1.005 | 1.004 | 0.049 | 71.7% | no |
| h 2, depth ratio 3 | 49 | 1.56 | 1.016 | 0.989 | 0.048 | 72.0% | no |
| h 2, depth ratio 5 | 49 | 1.81 | 1.028 | 1.009 | 0.177 | 68.4% | no |
| h 2, depth ratio 10 | 49 | 1.68 | 0.982 | 0.991 | 0.226 | 69.5% | no |
| h 4, static | 49 | 1.68 | 1.009 | 0.981 | 0.201 | 68.7% | no |
| h 4, depth ratio 2 | 49 | 2.16 | 0.994 | 1.011 | 0.153 | 67.4% | no |
| h 4, depth ratio 3 | 49 | 1.98 | 1.021 | 0.989 | 0.319 | 67.0% | no |
| h 4, depth ratio 5 | 49 | 2.19 | 1.024 | 0.996 | 0.122 | 67.4% | no |
| h 4, depth ratio 10 | 49 | 2.09 | 0.995 | 0.985 | 0.068 | 65.7% | no |
| h 8, static | 49 | 2.18 | 0.987 | 1.006 | 0.223 | 61.1% | no |
| h 8, depth ratio 2 | 49 | 2.27 | 0.985 | 0.995 | 0.190 | 62.1% | no |
| h 8, depth ratio 3 | 49 | 2.48 | 1.016 | 0.982 | 0.023 | 63.1% | no |
| h 8, depth ratio 5 | 49 | 2.83 | 1.003 | 1.010 | 0.068 | 62.6% | no |
| h 8, depth ratio 10 | 49 | 2.49 | 1.005 | 1.002 | 0.316 | 61.0% | no |

## The flips, against S5's 24-point fall

| landscape | push gain ratio | push, times the cue | early, -1.6 s | late, -0.8 s | fall, points (2 SE) |
|---|---|---|---|---|---|
| h 1, static | 1 | 0.5 | 33.9% | 35.6% | -1.8 (2.6) |
| h 1, static | 1 | 1 | 47.8% | 60.3% | -12.5 (2.7) |
| h 1, static | 1 | 2 | 72.5% | 84.2% | -11.8 (2.3) |
| h 1, static | 1/2 | 0.5 | 35.5% | 33.4% | +2.0 (2.6) |
| h 1, static | 1/2 | 1 | 51.2% | 53.5% | -2.3 (2.8) |
| h 1, static | 1/2 | 2 | 76.2% | 78.4% | -2.1 (2.3) |
| h 1, static | 1/3 | 0.5 | 36.5% | 32.0% | +4.5 (2.6) |
| h 1, static | 1/3 | 1 | 52.8% | 49.7% | +3.1 (2.8) |
| h 1, static | 1/3 | 2 | 76.9% | 74.9% | +2.0 (2.4) |
| h 1, static | 1/5 | 0.5 | 37.1% | 31.0% | +6.1 (2.6) |
| h 1, static | 1/5 | 1 | 54.3% | 46.6% | +7.8 (2.8) |
| h 1, static | 1/5 | 2 | 77.4% | 71.5% | +5.9 (2.4) |
| h 1, static | 1/10 | 0.5 | 37.7% | 30.2% | +7.5 (2.6) |
| h 1, static | 1/10 | 1 | 55.5% | 43.9% | +11.6 (2.8) |
| h 1, static | 1/10 | 2 | 78.0% | 68.7% | +9.3 (2.4) |
| h 1, depth ratio 2 | 1 | 0.5 | 36.6% | 39.7% | -3.1 (2.7) |
| h 1, depth ratio 2 | 1 | 1 | 52.6% | 60.1% | -7.5 (2.7) |
| h 1, depth ratio 2 | 1 | 2 | 72.4% | 82.0% | -9.7 (2.3) |
| h 1, depth ratio 3 | 1 | 0.5 | 35.9% | 38.2% | -2.3 (2.7) |
| h 1, depth ratio 3 | 1 | 1 | 53.7% | 59.9% | -6.2 (2.7) |
| h 1, depth ratio 3 | 1 | 2 | 73.9% | 81.7% | -7.8 (2.3) |
| h 1, depth ratio 5 | 1 | 0.5 | 37.7% | 38.5% | -0.7 (2.7) |
| h 1, depth ratio 5 | 1 | 1 | 53.9% | 59.1% | -5.2 (2.8) |
| h 1, depth ratio 5 | 1 | 2 | 72.5% | 80.7% | -8.2 (2.3) |
| h 1, depth ratio 10 | 1 | 0.5 | 36.6% | 32.5% | +4.1 (2.6) |
| h 1, depth ratio 10 | 1 | 1 | 51.6% | 54.3% | -2.8 (2.8) |
| h 1, depth ratio 10 | 1 | 2 | 75.8% | 81.3% | -5.5 (2.3) |
| h 2, static | 1 | 0.5 | 32.6% | 35.6% | -3.0 (2.6) |
| h 2, static | 1 | 1 | 42.3% | 48.7% | -6.5 (2.8) |
| h 2, static | 1 | 2 | 61.1% | 72.1% | -11.0 (2.6) |
| h 2, static | 1/2 | 0.5 | 33.8% | 34.4% | -0.6 (2.6) |
| h 2, static | 1/2 | 1 | 45.2% | 45.3% | -0.1 (2.8) |
| h 2, static | 1/2 | 2 | 64.1% | 68.4% | -4.3 (2.6) |
| h 2, static | 1/3 | 0.5 | 34.4% | 34.0% | +0.3 (2.6) |
| h 2, static | 1/3 | 1 | 46.9% | 43.8% | +3.0 (2.8) |
| h 2, static | 1/3 | 2 | 65.6% | 67.1% | -1.4 (2.6) |
| h 2, static | 1/5 | 0.5 | 34.6% | 33.9% | +0.8 (2.6) |
| h 2, static | 1/5 | 1 | 48.0% | 42.3% | +5.7 (2.8) |
| h 2, static | 1/5 | 2 | 67.4% | 63.7% | +3.7 (2.6) |
| h 2, static | 1/10 | 0.5 | 35.2% | 33.5% | +1.7 (2.6) |
| h 2, static | 1/10 | 1 | 49.4% | 41.0% | +8.4 (2.8) |
| h 2, static | 1/10 | 2 | 69.3% | 58.3% | +11.0 (2.6) |
| h 2, depth ratio 2 | 1 | 0.5 | 32.9% | 32.0% | +0.9 (2.6) |
| h 2, depth ratio 2 | 1 | 1 | 43.7% | 45.3% | -1.5 (2.8) |
| h 2, depth ratio 2 | 1 | 2 | 63.7% | 69.7% | -6.0 (2.6) |
| h 2, depth ratio 3 | 1 | 0.5 | 34.1% | 33.7% | +0.4 (2.6) |
| h 2, depth ratio 3 | 1 | 1 | 45.8% | 44.4% | +1.4 (2.8) |
| h 2, depth ratio 3 | 1 | 2 | 63.7% | 70.1% | -6.4 (2.6) |
| h 2, depth ratio 5 | 1 | 0.5 | 38.6% | 37.9% | +0.6 (2.7) |
| h 2, depth ratio 5 | 1 | 1 | 49.1% | 51.1% | -1.9 (2.8) |
| h 2, depth ratio 5 | 1 | 2 | 65.3% | 70.5% | -5.2 (2.6) |
| h 2, depth ratio 10 | 1 | 0.5 | 37.9% | 36.6% | +1.3 (2.7) |
| h 2, depth ratio 10 | 1 | 1 | 47.8% | 46.9% | +0.9 (2.8) |
| h 2, depth ratio 10 | 1 | 2 | 67.8% | 71.4% | -3.6 (2.6) |
| h 4, static | 1 | 0.5 | 34.6% | 34.6% | +0.0 (2.6) |
| h 4, static | 1 | 1 | 40.6% | 42.8% | -2.2 (2.7) |
| h 4, static | 1 | 2 | 53.5% | 60.4% | -6.9 (2.7) |
| h 4, static | 1/2 | 0.5 | 35.0% | 33.9% | +1.2 (2.6) |
| h 4, static | 1/2 | 1 | 42.5% | 40.8% | +1.7 (2.7) |
| h 4, static | 1/2 | 2 | 57.4% | 55.1% | +2.3 (2.8) |
| h 4, static | 1/3 | 0.5 | 35.2% | 33.7% | +1.5 (2.6) |
| h 4, static | 1/3 | 1 | 43.4% | 39.8% | +3.5 (2.7) |
| h 4, static | 1/3 | 2 | 59.4% | 53.1% | +6.3 (2.7) |
| h 4, static | 1/5 | 0.5 | 35.4% | 33.4% | +2.0 (2.6) |
| h 4, static | 1/5 | 1 | 44.1% | 38.7% | +5.4 (2.7) |
| h 4, static | 1/5 | 2 | 62.1% | 50.8% | +11.3 (2.7) |
| h 4, static | 1/10 | 0.5 | 35.6% | 33.0% | +2.6 (2.6) |
| h 4, static | 1/10 | 1 | 44.9% | 38.0% | +6.9 (2.7) |
| h 4, static | 1/10 | 2 | 63.5% | 48.5% | +15.0 (2.7) |
| h 4, depth ratio 2 | 1 | 0.5 | 33.0% | 36.4% | -3.4 (2.6) |
| h 4, depth ratio 2 | 1 | 1 | 41.5% | 42.8% | -1.3 (2.7) |
| h 4, depth ratio 2 | 1 | 2 | 54.7% | 59.9% | -5.2 (2.7) |
| h 4, depth ratio 3 | 1 | 0.5 | 34.6% | 35.0% | -0.4 (2.6) |
| h 4, depth ratio 3 | 1 | 1 | 42.6% | 41.8% | +0.8 (2.7) |
| h 4, depth ratio 3 | 1 | 2 | 53.9% | 54.6% | -0.7 (2.8) |
| h 4, depth ratio 5 | 1 | 0.5 | 35.8% | 35.8% | -0.0 (2.7) |
| h 4, depth ratio 5 | 1 | 1 | 43.6% | 41.1% | +2.5 (2.7) |
| h 4, depth ratio 5 | 1 | 2 | 58.0% | 55.2% | +2.8 (2.8) |
| h 4, depth ratio 10 | 1 | 0.5 | 37.4% | 33.5% | +3.9 (2.7) |
| h 4, depth ratio 10 | 1 | 1 | 44.1% | 39.3% | +4.8 (2.7) |
| h 4, depth ratio 10 | 1 | 2 | 61.3% | 51.5% | +9.8 (2.7) |
| h 8, static | 1 | 0.5 | 38.4% | 38.3% | +0.0 (2.7) |
| h 8, static | 1 | 1 | 41.9% | 41.9% | -0.1 (2.7) |
| h 8, static | 1 | 2 | 48.6% | 52.3% | -3.7 (2.8) |
| h 8, static | 1/2 | 0.5 | 38.5% | 37.9% | +0.6 (2.7) |
| h 8, static | 1/2 | 1 | 42.4% | 41.3% | +1.1 (2.7) |
| h 8, static | 1/2 | 2 | 50.9% | 49.4% | +1.5 (2.8) |
| h 8, static | 1/3 | 0.5 | 38.7% | 37.8% | +1.0 (2.7) |
| h 8, static | 1/3 | 1 | 42.8% | 40.9% | +2.0 (2.7) |
| h 8, static | 1/3 | 2 | 52.3% | 47.8% | +4.4 (2.8) |
| h 8, static | 1/5 | 0.5 | 38.9% | 37.6% | +1.3 (2.7) |
| h 8, static | 1/5 | 1 | 43.1% | 40.5% | +2.6 (2.7) |
| h 8, static | 1/5 | 2 | 53.1% | 46.5% | +6.7 (2.8) |
| h 8, static | 1/10 | 0.5 | 39.0% | 37.5% | +1.5 (2.7) |
| h 8, static | 1/10 | 1 | 43.6% | 40.2% | +3.4 (2.7) |
| h 8, static | 1/10 | 2 | 54.1% | 45.1% | +9.0 (2.8) |
| h 8, depth ratio 2 | 1 | 0.5 | 38.4% | 39.0% | -0.6 (2.7) |
| h 8, depth ratio 2 | 1 | 1 | 43.0% | 43.6% | -0.5 (2.8) |
| h 8, depth ratio 2 | 1 | 2 | 50.2% | 51.3% | -1.1 (2.8) |
| h 8, depth ratio 3 | 1 | 0.5 | 36.1% | 37.0% | -0.9 (2.7) |
| h 8, depth ratio 3 | 1 | 1 | 43.4% | 40.6% | +2.9 (2.7) |
| h 8, depth ratio 3 | 1 | 2 | 51.1% | 48.9% | +2.3 (2.8) |
| h 8, depth ratio 5 | 1 | 0.5 | 39.0% | 39.8% | -0.9 (2.7) |
| h 8, depth ratio 5 | 1 | 1 | 43.2% | 44.2% | -1.0 (2.8) |
| h 8, depth ratio 5 | 1 | 2 | 49.0% | 49.7% | -0.7 (2.8) |
| h 8, depth ratio 10 | 1 | 0.5 | 39.6% | 36.5% | +3.2 (2.7) |
| h 8, depth ratio 10 | 1 | 1 | 44.5% | 40.2% | +4.3 (2.7) |
| h 8, depth ratio 10 | 1 | 2 | 51.0% | 46.2% | +4.8 (2.8) |
