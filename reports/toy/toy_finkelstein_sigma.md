# The Finkelstein toy twins: the true sigma calibrated (D-178)

Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at bf1b46c under D-178 (#202). Each twin's true sigma is calibrated with its R knob so that the toy's read sigma, the multi-lag sigma of its decoded plain trials, comes within 5% of its session's read sigma, the same measure on both. The sigma check is then met by construction and does not gate, and the true sigma is reported beside it. It runs on every form's landscapes: the flat and the quartic wells at each depth ratio, the static flat wells carrying the gate form's falling push gain. A landscape is plausible when calibration, the pull, inside -0.065 to 0.632, and kept memory at the lick, at least 78.6%, pass.

| landscape | twins | true sigma over the session's, median | read sigma over the session's | R reached over target | k - k_blur | kept memory | plausible |
|---|---|---|---|---|---|---|---|
| flat wells, static | 49 | 1.22 | 1.002 | 1.008 | 0.144 | 74.7% | no |
| flat wells, depth ratio 2 | 49 | 1.38 | 1.001 | 0.995 | 0.194 | 72.9% | no |
| flat wells, depth ratio 3 | 49 | 1.30 | 0.982 | 0.971 | 0.189 | 73.8% | no |
| flat wells, depth ratio 5 | 49 | 1.43 | 1.003 | 1.020 | 0.079 | 71.0% | no |
| flat wells, depth ratio 10 | 49 | 1.30 | 0.980 | 1.040 | 0.252 | 72.6% | no |
| quartic wells, depth ratio 1 | 49 | 2.22 | 1.009 | 0.977 | 0.239 | 67.0% | no |
| quartic wells, depth ratio 2 | 49 | 2.48 | 1.023 | 0.967 | 0.344 | 64.3% | no |
| quartic wells, depth ratio 3 | 49 | 2.65 | 1.001 | 1.012 | 0.266 | 64.8% | no |
| quartic wells, depth ratio 5 | 49 | 2.59 | 1.019 | 1.015 | 0.209 | 60.2% | no |
| quartic wells, depth ratio 10 | 49 | 2.83 | 1.026 | 1.012 | 0.278 | 60.5% | no |

The median read sigma lands within 3% of the session's on every landscape, the check's own statistic. Twin by twin, 34 to 40 of 49 are within 10% and 41 to 49 within 25%. The misses lean to twins of high R: 65% of them are above the median R, their median R 0.84 against 0.51 for the rest, and a high R twin's read sigma can jump between nearby true sigmas, so the bisection keeps the closest step it tried.

Kept memory at the lick is 60.2% to 74.7% and fails its floor of 78.6% on 10 of the 10 landscapes, so no landscape is plausible. Matching the session's read sigma takes a ball 1.2 to 2.8 times noisier than the session's sigma, which forgets more of the cue.

0 cells fall by S5's order, 12 to 48 points. The largest fall is 11.6 points (2.8 at 2 SE), on the flat wells, static with push gain ratio 1/10 at 1 times the cue.

## The flips, against S5's 24-point fall

| landscape | push gain ratio | push, times the cue | early, -1.6 s | late, -0.8 s | fall, points (2 SE) |
|---|---|---|---|---|---|
| flat wells, static | 1 | 0.5 | 33.9% | 35.6% | -1.8 (2.6) |
| flat wells, static | 1 | 1 | 47.8% | 60.3% | -12.5 (2.7) |
| flat wells, static | 1 | 2 | 72.5% | 84.2% | -11.8 (2.3) |
| flat wells, static | 1/2 | 0.5 | 35.5% | 33.4% | +2.0 (2.6) |
| flat wells, static | 1/2 | 1 | 51.2% | 53.5% | -2.3 (2.8) |
| flat wells, static | 1/2 | 2 | 76.2% | 78.4% | -2.1 (2.3) |
| flat wells, static | 1/3 | 0.5 | 36.5% | 32.0% | +4.5 (2.6) |
| flat wells, static | 1/3 | 1 | 52.8% | 49.7% | +3.1 (2.8) |
| flat wells, static | 1/3 | 2 | 76.9% | 74.9% | +2.0 (2.4) |
| flat wells, static | 1/5 | 0.5 | 37.1% | 31.0% | +6.1 (2.6) |
| flat wells, static | 1/5 | 1 | 54.3% | 46.6% | +7.8 (2.8) |
| flat wells, static | 1/5 | 2 | 77.4% | 71.5% | +5.9 (2.4) |
| flat wells, static | 1/10 | 0.5 | 37.7% | 30.2% | +7.5 (2.6) |
| flat wells, static | 1/10 | 1 | 55.5% | 43.9% | +11.6 (2.8) |
| flat wells, static | 1/10 | 2 | 78.0% | 68.7% | +9.3 (2.4) |
| flat wells, depth ratio 2 | 1 | 0.5 | 36.6% | 39.7% | -3.1 (2.7) |
| flat wells, depth ratio 2 | 1 | 1 | 52.6% | 60.1% | -7.5 (2.7) |
| flat wells, depth ratio 2 | 1 | 2 | 72.4% | 82.0% | -9.7 (2.3) |
| flat wells, depth ratio 3 | 1 | 0.5 | 35.9% | 38.2% | -2.3 (2.7) |
| flat wells, depth ratio 3 | 1 | 1 | 53.7% | 59.9% | -6.2 (2.7) |
| flat wells, depth ratio 3 | 1 | 2 | 73.9% | 81.7% | -7.8 (2.3) |
| flat wells, depth ratio 5 | 1 | 0.5 | 37.7% | 38.5% | -0.7 (2.7) |
| flat wells, depth ratio 5 | 1 | 1 | 53.9% | 59.1% | -5.2 (2.8) |
| flat wells, depth ratio 5 | 1 | 2 | 72.5% | 80.7% | -8.2 (2.3) |
| flat wells, depth ratio 10 | 1 | 0.5 | 36.6% | 32.5% | +4.1 (2.6) |
| flat wells, depth ratio 10 | 1 | 1 | 51.6% | 54.3% | -2.8 (2.8) |
| flat wells, depth ratio 10 | 1 | 2 | 75.8% | 81.3% | -5.5 (2.3) |
| quartic wells, depth ratio 1 | 1 | 0.5 | 33.8% | 34.7% | -0.9 (2.6) |
| quartic wells, depth ratio 1 | 1 | 1 | 38.4% | 41.1% | -2.7 (2.7) |
| quartic wells, depth ratio 1 | 1 | 2 | 49.7% | 55.0% | -5.3 (2.8) |
| quartic wells, depth ratio 2 | 1 | 0.5 | 37.4% | 36.6% | +0.8 (2.7) |
| quartic wells, depth ratio 2 | 1 | 1 | 40.7% | 41.7% | -0.9 (2.7) |
| quartic wells, depth ratio 2 | 1 | 2 | 51.1% | 51.3% | -0.2 (2.8) |
| quartic wells, depth ratio 3 | 1 | 0.5 | 35.8% | 36.3% | -0.5 (2.7) |
| quartic wells, depth ratio 3 | 1 | 1 | 41.7% | 40.3% | +1.4 (2.7) |
| quartic wells, depth ratio 3 | 1 | 2 | 53.7% | 50.6% | +3.1 (2.8) |
| quartic wells, depth ratio 5 | 1 | 0.5 | 42.0% | 40.8% | +1.2 (2.7) |
| quartic wells, depth ratio 5 | 1 | 1 | 47.1% | 46.0% | +1.1 (2.8) |
| quartic wells, depth ratio 5 | 1 | 2 | 59.9% | 53.6% | +6.2 (2.7) |
| quartic wells, depth ratio 10 | 1 | 0.5 | 42.8% | 40.2% | +2.6 (2.7) |
| quartic wells, depth ratio 10 | 1 | 1 | 45.3% | 43.8% | +1.5 (2.8) |
| quartic wells, depth ratio 10 | 1 | 2 | 57.5% | 50.2% | +7.3 (2.8) |
