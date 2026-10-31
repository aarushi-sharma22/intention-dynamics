# Exploratory: how far every direction off the choice mode could lower Chen's read sigma (D-238)

Exploratory, not registered. Built by `scripts/bio/chen_nonchoice_bound_exploratory.py` at 6bc3544 on 58 sessions of the v2 fit at 650ea8e, their undisturbed trials alone, positions only. In each hemisphere the directions off the choice mode are the leading components of the training trials' rates less each side's mean in the delay's last 600 ms, the choice mode projected out, and the one-line decoded positions' steps at each lag of 1 to 8 bins lose what both hemispheres' top K components predict, fitted on one half of the drift trials and applied to the other. The read sigma is the instrument's multi-lag line through the steps' variances, pooled over sessions as the root of the mean square weighted by drift trials, and at the median. A session whose line has no positive slope after the regression counts as zero. Each hemisphere holds between 14 and 133 components, the median 56, the fewer of its two hemispheres' counts.

| read | pooled sigma | median sigma | sessions with a positive slope |
|---|---|---|---|
| as read | 1.513 | 1.038 | 58 |
| top 1 off the choice mode, each hemisphere | 1.358 | 0.915 | 58 |
| top 3 off the choice mode, each hemisphere | 1.194 | 0.902 | 58 |
| top 5 off the choice mode, each hemisphere | 1.143 | 0.922 | 58 |
| top 10 off the choice mode, each hemisphere | 1.110 | 0.940 | 58 |
| top 20 off the choice mode, each hemisphere | 1.236 | 1.006 | 58 |

The directions off the choice mode can hold plan that the choice mode misses as well as activity, so the read sigma after the regression is a floor on what removing any activity-like axis could leave, not a reading of the plan's noise. For scale, the mice's within-session error slope on Inagaki's delays needs a lifetime near 36 s, which the shared store gives at a sigma of about 0.78 by D-226's lifetimes at 1.07 and 1.513.

Sessions left out: none.
