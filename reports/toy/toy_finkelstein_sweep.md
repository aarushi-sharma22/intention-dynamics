# The Finkelstein toy twins: the depth sweep

Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at aebff07 under D-174 to D-176 (#202), after D-173's first run stopped on two checks. 49 twins, one per ALM session with a sigma once decision 5 applies, the 23 others getting none. Each twin's side is read at its session's median first-lick latency after the go cue, a median over twins of 0.284 s, from 0.116 to 0.537 s (D-174). The depth runs from s to r times s over the delay, the mean of the two 1, at end-to-start ratios r of 1, 2, 3, 5 and 10, a ratio of 1 being static. The push is 0.5, 1 and 2 times the instruction cue, and a Mini pulse at half a Full one is an assumption (D-173).

## The realism checks by ratio

A ratio is plausible when it passes all four (D-176). The sigma check reads the toy's decoded sigma at its calibrated knob against the session's own, the same measure in the same window (D-175). The ball's own sigma over the session's is reported and does not gate. The pull's band is the ALM sessions' middle half, -0.065 to 0.632, and the mice's plain trials are 87.3% correct.

| ratio | R reached over target, failures | median k - k_blur | kept memory at the lick | read sigma ratio | true sigma ratio, reported | plausible |
|---|---|---|---|---|---|---|
| 1 | 1.003, 0 | 0.018 | 83.6% | 0.716 | 0.754 | no |
| 2 | 1.004, 0 | 0.056 | 84.2% | 0.781 | 0.741 | yes |
| 3 | 0.998, 0 | 0.018 | 84.2% | 0.782 | 0.737 | yes |
| 5 | 1.014, 0 | -0.003 | 84.2% | 0.750 | 0.739 | no |
| 10 | 1.013, 0 | 0.054 | 84.3% | 0.796 | 0.731 | yes |

## The flip grid

The share of lick-left distractor trials whose ball ends on the right at the lick, pooled over the twins. S5's one-session table shows 64% at -1.6 s and 40% at -0.8 s, a fall.

| ratio | push, times the cue | early, -1.6 s | late, -0.8 s | falls | plausible |
|---|---|---|---|---|---|
| 1 | 0.5 | 24.1% of 2,454 | 25.8% of 2,749 | no | no |
| 1 | 1 | 45.3% of 2,454 | 57.0% of 2,749 | no | no |
| 1 | 2 | 76.7% of 2,454 | 87.5% of 2,749 | no | no |
| 2 | 0.5 | 24.9% of 2,454 | 24.0% of 2,749 | yes | yes |
| 2 | 1 | 47.4% of 2,454 | 54.1% of 2,749 | no | yes |
| 2 | 2 | 79.5% of 2,454 | 85.8% of 2,749 | no | yes |
| 3 | 0.5 | 25.6% of 2,454 | 23.2% of 2,749 | yes | yes |
| 3 | 1 | 47.8% of 2,454 | 53.0% of 2,749 | no | yes |
| 3 | 2 | 80.2% of 2,454 | 85.0% of 2,749 | no | yes |
| 5 | 0.5 | 26.0% of 2,454 | 22.6% of 2,749 | yes | no |
| 5 | 1 | 48.9% of 2,454 | 51.1% of 2,749 | no | no |
| 5 | 2 | 80.9% of 2,454 | 83.6% of 2,749 | no | no |
| 10 | 0.5 | 26.4% of 2,454 | 21.9% of 2,749 | yes | yes |
| 10 | 1 | 50.0% of 2,454 | 49.5% of 2,749 | yes | yes |
| 10 | 2 | 81.5% of 2,454 | 82.4% of 2,749 | no | yes |

Realism passes: ratio 2 at 0.5 times the cue, ratio 3 at 0.5 times the cue, ratio 10 at 0.5 times the cue, ratio 10 at 1 times the cue give the fall and are plausible. The path test would run at those cells and their neighbours, (1, 0.5), (2, 0.5), (2, 1), (3, 0.5), (3, 1), (5, 0.5), (5, 1), (10, 0.5), (10, 1), (10, 2), and does not run until Aarushi has seen this grid.
