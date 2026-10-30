# Two intervals for the two-axis acceptance tests

Built by `scripts/bio/two_axis_acceptance_targets.py` at fb52c8f from two committed run files alone, no data loaded (D-230).

## 000363's displacement 100 ms after light off

From D-206's run file, 23 sessions of the model-based set, fit half, positions only. The displacement is the silenced trials' mean less the undisturbed drift trials' mean of the same instructed side in the bin 100 ms after light off, in the rescaled units where the training trials end at -1 and +1, pooled over sessions weighted by their trials. Intervals are over the 1,000 resamples of sessions D-206's script draws.

| site | instructed | silenced trials | displacement | 95% interval |
|---|---|---|---|---|
| alm_left | right | 158 | -0.078 | -0.505 to +0.365 |
| alm_left | left | 190 | -0.031 | -0.546 to +0.326 |
| alm_right | right | 167 | -0.376 | -0.898 to +0.132 |
| alm_right | left | 174 | -0.257 | -0.618 to +0.128 |
| alm_both | right | 281 | -0.711 | -1.682 to -0.064 |
| alm_both | left | 329 | -0.054 | -0.765 to +0.465 |

## Finkelstein's right-lick share on plain lick-left trials

From D-215's gate run file at 20da09f, 49 sessions, the plain lick-left drift trials with a response, no pulse. The share is the sum of right licks over the sum of trials, with its 95% interval over 1,000 resamples of sessions.

| sessions | trials | right licks | share | 95% interval |
|---|---|---|---|---|
| 49 | 1,727 | 271 | 15.7% | 12.1% to 19.6% |
