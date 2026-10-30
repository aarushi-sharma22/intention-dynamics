# The fit half's decoded displacement at light off, the push's target

Built by `scripts/bio/map2024_light_off_displacement.py` at 440f979 (D-206), on the 23 sessions of the model-based set (D-205). Each session's fit-half silenced trials are decoded with its instrument, positions only and no outcome, and read in the first 50 ms bin at or after light off, which starts at 1.15, 1.20 s after the sample's start. The undisturbed drift trials in the same bin, by instructed side, are the reference. 30 silenced trials whose light fell in a delay they later restarted are left out. Positions are in the rescaled units where the training trials end at -1 and +1, and intervals are over 1,000 resamples of sessions.

| site | instructed | silenced trials | silenced mean | reference mean | displacement | 95% interval |
|---|---|---|---|---|---|---|
| alm_left | right | 158 | -0.953 | -0.435 | -0.518 | -0.972 to -0.011 |
| alm_left | left | 190 | -1.059 | -1.168 | +0.109 | -0.219 to +0.460 |
| alm_right | right | 167 | -0.619 | -0.435 | -0.184 | -0.653 to +0.365 |
| alm_right | left | 174 | -1.345 | -1.168 | -0.177 | -0.570 to +0.312 |
| alm_both | right | 281 | -1.327 | -0.435 | -0.892 | -1.675 to -0.253 |
| alm_both | left | 329 | -1.224 | -1.168 | -0.056 | -0.406 to +0.321 |
