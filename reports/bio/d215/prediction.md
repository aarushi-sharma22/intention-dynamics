# D-215: the engine's prediction of Finkelstein's flip shares by onset

Registered (D-215), run under its spec, `docs/bio/2026-10-30_d215_finkelstein_prediction_spec.md`, by `scripts/bio/d215_prediction.py`. Chen's fitted store gives the landscape's shape, each Finkelstein session's read sigma the noise, and the input channel's gain falls through the delay to 1/10 with mean 1. No score-half outcome has been read.

## The push, at 7095429

On the fit half, positions only, 4,168 distractor trials in 49 sessions. F, the force on a Full pulse at gain 1, is -0.681 per second (-0.917 to -0.465 over 1,000 refits on resampled trials). Each cell's mean displacement in the bin 100 ms after the pulse ends, decoded against the plain drift trials of its side, beside the engine's at F:

| onset | pulse | instructed | trials | decoded | engine at F |
|---|---|---|---|---|---|
| early | Full | left | 447 | +0.290 | -0.295 |
| early | Full | right | 384 | -0.796 | -0.306 |
| early | Mini | left | 636 | +0.229 | -0.116 |
| early | Mini | right | 396 | -0.230 | -0.136 |
| late | Full | left | 693 | +0.130 | -0.151 |
| late | Full | right | 671 | -0.755 | -0.158 |
| late | Mini | left | 532 | +0.198 | -0.059 |
| late | Mini | right | 409 | -0.203 | -0.066 |

Sessions without a bundle: none.
