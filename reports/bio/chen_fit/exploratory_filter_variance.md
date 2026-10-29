# Exploratory: the spread of Chen's filtered positions through the delay

Exploratory, not registered, at Aarushi's request of 29 October (D-197). Built by `scripts/bio/chen_filter_variance_exploratory.py` at 4e7975c, from the v2 fit of 650ea8e. On the 58 standard-task sessions with a sigma, each session's drift trials, the undisturbed trials that did not train its decode, are run through the grid forward filter over the delay's 50 ms bins with the fit's shared store drift and the session's sigma, from a flat prior at the delay's start. In each bin the variance across trials of the filter's posterior mean position is taken per instructed side, pooled over sessions weighted by their trials less one. The slope against time is a least-squares line, its interval over 1,000 resamples of sessions. Only undisturbed trials' positions are read.

| side | sessions | trials | variance at 0.025 s | variance at 0.425 s | variance at 0.875 s | variance at 1.275 s | variance at 1.675 s | slope per second | 95% interval |
|---|---|---|---|---|---|---|---|---|---|
| left | 58 | 3966 | 0.792 | 0.686 | 0.942 | 1.372 | 1.832 | +0.737 | +0.542 to +0.996 |
| right | 58 | 4152 | 0.938 | 0.761 | 1.149 | 1.547 | 1.716 | +0.700 | +0.465 to +0.995 |

Times are the bins' centres from the delay's start, and the variance is in the rescaled coordinate squared. The full curve is in the run file.
