# The Finkelstein toy twins: calibration and realism

Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at b8431ec (D-173, #202), from the twins of `reports/bio/finkelstein_nuisance.md`: 63 ALM sessions with a sigma, the 9 without one getting no twin (D-123). Each twin runs on the v2 toy's flat two_wells under Finkelstein's trial, its drift scaled linearly from the delay's start to the go cue, static at 1 and 1 and deepening from 0.5 to 1.5, with the distractor as a push toward the lick-right well at 0.5, 1 and 2 times the instruction cue, a Mini pulse at half a Full one (`intention.bio.toy.v2.finkelstein`).

The run stops after realism when a check fails, and the path test runs only after every check passes. A check fails, so the run stops here.

| check | static | deepening | rule |
|---|---|---|---|
| calibration, median R reached over target, failures | 0.988, 0 | 1.003, 0 | no failure and the median within 0.9 to 1.1 |
| the pull, median k - k_blur per second | 0.087 | 0.022 | inside the sessions' middle half, -0.069 to 0.585 |
| kept memory, undisturbed correct | 82.3% | 82.7% | at least 78.6%, the mice 86.0% |
| a real sigma, median ball sigma over the twin's | 0.767 | 0.726 | within 0.75 to 1.25 |
| the flip share falls early to late, at every strength | no, reported | no | required on the deepening truth |

Each check passes or not as follows: static calibration yes, static pull yes, static kept_memory yes, static sigma yes, static flip_falls no, deepening calibration yes, deepening pull yes, deepening kept_memory yes, deepening sigma no, deepening flip_falls no.

## The flip shares

The share of lick-left distractor trials whose ball ends on the right, pooled over the twins, each with its own early-delay and late-delay distractor trials. S5's one-session table shows 64% at -1.6 s and 40% at -0.8 s.

| truth | push, times the cue | early, -1.6 s | late, -0.8 s | falls |
|---|---|---|---|---|
| static | 0.5 | 25.1% of 3,207 | 28.6% of 3,654 | no |
| static | 1 | 48.7% of 3,207 | 59.9% of 3,654 | no |
| static | 2 | 78.6% of 3,207 | 88.1% of 3,654 | no |
| deepening | 0.5 | 26.0% of 3,207 | 26.4% of 3,654 | no |
| deepening | 1 | 51.4% of 3,207 | 55.7% of 3,654 | no |
| deepening | 2 | 81.0% of 3,207 | 84.7% of 3,654 | no |

The v2 checks of silenced behaviour against the papers and of recovery after the light do not apply, since Finkelstein's light excites vS1 and silences nothing. The selectivity rise was given up under D-149.
