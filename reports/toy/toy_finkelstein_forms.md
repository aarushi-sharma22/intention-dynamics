# The Finkelstein toy twins: three forms of the gate, side by side

Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at d48107f under D-174 to D-177 (#202), from the three sweeps' records: the flat wells with their depth scaled through the delay (D-176), the curved-bottom quartic wells of T-T28 with their depth scaled the same way, and the flat wells static with the push's gain falling through the delay, a gate form rather than a depth form (D-177). Every form has the same 49 twins, the side read at the lick (D-174), the read sigma check (D-175) and the pushes 0.5, 1 and 2 times the cue, a Mini pulse at half a Full one an assumption. A depth ratio is the depth at the go cue over the depth at the delay's start, a gain ratio the push's gain at the go cue over its gain at the delay's start, each schedule averaging 1.

The yardstick is S5's one-session fall of 24 points, 64% of lick-left trials licking right after the early-delay distractor against 40% after the late one. A fall is in points, early less late, beside twice its standard error from the two shares.

## The finding

A fall of S5's order is read here as within a factor of two of its 24 points, 12 to 48.

- flat wells, depth: no fall of that order, its largest 4.5 points, ratio 10 at 0.5 times the cue, plausible yes.
- quartic wells, depth: falls of that order at ratio 3 and 2 times the cue, 20.1 points from 30.2% to 10.2%, not plausible, ratio 5 and 2 times the cue, 29.4 points from 37.7% to 8.3%, not plausible, ratio 10 and 2 times the cue, 35.9 points from 44.1% to 8.1%, not plausible.
- flat wells, push gain: falls of that order at ratio 1/5 and 1 times the cue, 15.8 points from 54.4% to 38.6%, not plausible, ratio 1/10 and 1 times the cue, 20.0 points from 55.9% to 35.9%, not plausible, ratio 1/10 and 2 times the cue, 14.5 points from 84.0% to 69.5%, not plausible.

In this toy a fall of S5's order comes from the gate form, a push whose gain falls through the delay, whose shares lie near S5's own, and from deepening only in the stiff quartic wells and only at the strongest push, from lower shares. The flat wells' depth gives none. The gate form's cells are not plausible as the read sigma check is applied, since its static landscape's read sigma is 0.716 of the sessions', while its ball's own is 0.754, within v2's band. None of the quartic wells' ratios passes the read sigma check.

## Plausibility by ratio

A ratio is plausible when it passes calibration, the pull, kept memory at the lick and the read sigma (D-176). The gate form's landscape is the static flat wells at every gain ratio, so its checks are the flat sweep's ratio 1. Its read sigma ratio is under the 0.75 floor, while its ball's own sigma ratio is within v2's band, which D-175 reports and does not gate on. Ratio 5 of the flat wells misses the read sigma floor by 0.00002, noise against a soft threshold, noted here with the rule left alone.

| form | ratio | read sigma ratio | true sigma ratio | kept memory | plausible |
|---|---|---|---|---|---|
| flat wells, depth | 1 | 0.716 | 0.754 | 83.6% | no |
| flat wells, depth | 2 | 0.781 | 0.741 | 84.2% | yes |
| flat wells, depth | 3 | 0.782 | 0.737 | 84.2% | yes |
| flat wells, depth | 5 | 0.750 | 0.739 | 84.2% | no |
| flat wells, depth | 10 | 0.796 | 0.731 | 84.3% | yes |
| quartic wells, depth | 1 | 0.487 | 0.063 | 84.5% | no |
| quartic wells, depth | 2 | 0.528 | 0.044 | 91.7% | no |
| quartic wells, depth | 3 | 0.395 | 0.040 | 94.7% | no |
| quartic wells, depth | 5 | 0.447 | 0.036 | 95.9% | no |
| quartic wells, depth | 10 | 0.485 | 0.033 | 95.5% | no |
| flat wells, push gain | 1 | 0.716 | 0.754 | 83.6% | no |
| flat wells, push gain | 1/2 | 0.716 | 0.754 | 83.6% | no |
| flat wells, push gain | 1/3 | 0.716 | 0.754 | 83.6% | no |
| flat wells, push gain | 1/5 | 0.716 | 0.754 | 83.6% | no |
| flat wells, push gain | 1/10 | 0.716 | 0.754 | 83.6% | no |

## The three grids

Each cell gives the early and late shares of lick-left distractor trials licking right at the lick, and the fall in points with twice its standard error.

| ratio row | push | flat wells, depth | quartic wells, depth | flat wells, push gain |
|---|---|---|---|---|
| 1 | 0.5 | 1: 24.1 to 25.8, -1.7 (2 SE 2.4), not plausible | 1: 16.5 to 15.1, +1.4 (2 SE 2.0), not plausible | 1: 24.1 to 25.8, -1.7 (2 SE 2.4), not plausible |
| 1 | 1 | 1: 45.3 to 57.0, -11.7 (2 SE 2.8), not plausible | 1: 17.1 to 15.6, +1.4 (2 SE 2.1), not plausible | 1: 45.3 to 57.0, -11.7 (2 SE 2.8), not plausible |
| 1 | 2 | 1: 76.7 to 87.5, -10.8 (2 SE 2.1), not plausible | 1: 22.9 to 24.0, -1.0 (2 SE 2.4), not plausible | 1: 76.7 to 87.5, -10.8 (2 SE 2.1), not plausible |
| 2 | 0.5 | 2: 24.9 to 24.0, +0.9 (2 SE 2.4) | 2: 8.9 to 7.7, +1.2 (2 SE 1.5), not plausible | 1/2: 26.2 to 23.5, +2.7 (2 SE 2.4), not plausible |
| 2 | 1 | 2: 47.4 to 54.1, -6.7 (2 SE 2.8) | 2: 11.4 to 8.4, +3.0 (2 SE 1.7), not plausible | 1/2: 50.4 to 48.6, +1.8 (2 SE 2.8), not plausible |
| 2 | 2 | 2: 79.5 to 85.8, -6.3 (2 SE 2.1) | 2: 25.8 to 14.5, +11.3 (2 SE 2.2), not plausible | 1/2: 81.8 to 80.4, +1.4 (2 SE 2.2), not plausible |
| 3 | 0.5 | 3: 25.6 to 23.2, +2.5 (2 SE 2.4) | 3: 6.6 to 5.1, +1.5 (2 SE 1.3), not plausible | 1/3: 27.1 to 22.2, +4.9 (2 SE 2.4), not plausible |
| 3 | 1 | 3: 47.8 to 53.0, -5.2 (2 SE 2.8) | 3: 9.5 to 5.8, +3.6 (2 SE 1.5), not plausible | 1/3: 52.6 to 43.3, +9.3 (2 SE 2.8), not plausible |
| 3 | 2 | 3: 80.2 to 85.0, -4.8 (2 SE 2.1) | 3: 30.2 to 10.2, +20.1 (2 SE 2.2), not plausible | 1/3: 82.7 to 76.4, +6.3 (2 SE 2.2), not plausible |
| 4 | 0.5 | 5: 26.0 to 22.6, +3.4 (2 SE 2.4), not plausible | 5: 6.2 to 3.9, +2.3 (2 SE 1.2), not plausible | 1/5: 27.9 to 21.4, +6.6 (2 SE 2.4), not plausible |
| 4 | 1 | 5: 48.9 to 51.1, -2.2 (2 SE 2.8), not plausible | 5: 9.5 to 4.6, +4.9 (2 SE 1.4), not plausible | 1/5: 54.4 to 38.6, +15.8 (2 SE 2.7), not plausible |
| 4 | 2 | 5: 80.9 to 83.6, -2.7 (2 SE 2.1), not plausible | 5: 37.7 to 8.3, +29.4 (2 SE 2.2), not plausible | 1/5: 83.3 to 72.8, +10.5 (2 SE 2.3), not plausible |
| 5 | 0.5 | 10: 26.4 to 21.9, +4.5 (2 SE 2.4) | 10: 7.5 to 4.4, +3.1 (2 SE 1.3), not plausible | 1/10: 29.4 to 20.3, +9.1 (2 SE 2.4), not plausible |
| 5 | 1 | 10: 50.0 to 49.5, +0.6 (2 SE 2.8) | 10: 11.5 to 5.2, +6.2 (2 SE 1.5), not plausible | 1/10: 55.9 to 35.9, +20.0 (2 SE 2.7), not plausible |
| 5 | 2 | 10: 81.5 to 82.4, -0.9 (2 SE 2.1) | 10: 44.1 to 8.1, +35.9 (2 SE 2.3), not plausible | 1/10: 84.0 to 69.5, +14.5 (2 SE 2.3), not plausible |

The path test runs only on a form that produces the fall (D-177), and not on the flat wells' cells, whose falls are within noise and undone by more push.
