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

## The light-off gate, at 20da09f

On the plain lick-left drift trials of 49 sessions, no pulse. The observed right-lick share over their 1,727 plain lick-left trials with a response is 15.7%.

| starts drawn at | predicted | 95% interval | holds the observed share |
|---|---|---|---|
| the early onset's time | 33.4% | 27.8% to 39.2% | no |
| the late onset's time | 28.2% | 23.2% to 33.5% | no |

The gate fails, so the row reads not a prediction, with this table as the reason, and the prediction does not run.

## The width, on the toy, at 9cb4247

W, twice the gap between the gate engine and the constant-gain engine on the toy twins at this dataset's size and push: early 1.4 points, late 1.2 points (`reports/toy/toy_finkelstein_d215_width.md`).
