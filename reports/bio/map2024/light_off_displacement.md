# The fit half's decoded displacement at light off, the push's target

Built by `scripts/bio/map2024_light_off_displacement.py` at 7e3afe7 (D-206), on the 23 sessions of the model-based set (D-205). Each session's fit-half silenced trials are decoded with its instrument, positions only and no outcome, and read in the first 50 ms bin at or after light off, which starts at 1.15, 1.20 s after the sample's start. The undisturbed drift trials in the same bin, by instructed side, are the reference. 30 silenced trials whose light fell in a delay they later restarted are left out. Positions are in the rescaled units where the training trials end at -1 and +1, and intervals are over 1,000 resamples of sessions.

| site | instructed | silenced trials | silenced mean | reference mean | displacement | 95% interval |
|---|---|---|---|---|---|---|
| alm_left | right | 158 | -0.953 | -0.435 | -0.518 | -0.972 to -0.011 |
| alm_left | left | 190 | -1.059 | -1.168 | +0.109 | -0.219 to +0.460 |
| alm_right | right | 167 | -0.619 | -0.435 | -0.184 | -0.653 to +0.365 |
| alm_right | left | 174 | -1.345 | -1.168 | -0.177 | -0.570 to +0.312 |
| alm_both | right | 281 | -1.327 | -0.435 | -0.892 | -1.675 to -0.253 |
| alm_both | left | 329 | -1.224 | -1.168 | -0.056 | -0.406 to +0.321 |

## The displacement through the 300 ms after light off

The same displacement in the bin at light off and each of the six 50 ms bins after it, pooled over sessions, to tell a light still ramping down from a moved state.

| site | instructed | +0 ms | +50 ms | +100 ms | +150 ms | +200 ms | +250 ms | +300 ms |
|---|---|---|---|---|---|---|---|---|
| alm_left | right | -0.518 | -0.179 | -0.078 | +0.186 | +0.111 | +0.300 | +0.141 |
| alm_left | left | +0.109 | +0.228 | -0.031 | +0.331 | +0.223 | -0.099 | +0.128 |
| alm_right | right | -0.184 | -0.182 | -0.376 | -0.282 | -0.315 | -0.181 | -0.386 |
| alm_right | left | -0.177 | -0.079 | -0.257 | -0.249 | -0.351 | -0.259 | -0.198 |
| alm_both | right | -0.892 | -0.862 | -0.711 | -0.422 | -0.678 | -0.494 | -0.568 |
| alm_both | left | -0.056 | -0.039 | -0.054 | -0.007 | -0.111 | -0.111 | -0.270 |
