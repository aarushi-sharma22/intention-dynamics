# Exploratory: the activity level a on Chen's undisturbed trials (D-235, D-236)

Exploratory, not registered, the two-axis toy's step 1. Built by `scripts/bio/chen_activity_axis_exploratory.py` at d0ebe0f on the 58 sessions of the v2 fit at 650ea8e with a sigma, their undisturbed trials alone, positions only. a is each hemisphere's mean z-scored count over its units in 50 ms bins, every unit weighted alike, read on the drift trials over the delay's bins after each side's mean time course is taken off. Each cell gives the median over sessions with the quartiles. The process's white and fluctuating variances are in z-score units squared, the fluctuation relaxing with the time constant given, and the offset is the variance over trials of each trial's mean, less what the other two leave in it. A unit's coupling is its slope on the mean of the other units of its hemisphere.

| hemisphere | sessions | units | white variance | fluctuation's variance | time constant (s) | trial offset's variance | units' coupling, median a session |
|---|---|---|---|---|---|---|---|
| left | 58 | 66 (46.5 to 82), 58 sessions | 0.0144 (0.0108 to 0.0192), 58 sessions | 0.0057 (0.00317 to 0.0203), 58 sessions | 0.463 (0.208 to 5.19), 58 sessions | 0.00118 (0 to 0.00269), 58 sessions | 0.16 (0.0537 to 0.229), 58 sessions |
| right | 58 | 64.5 (52.2 to 85.5), 58 sessions | 0.014 (0.0111 to 0.018), 58 sessions | 0.00465 (0.0029 to 0.00946), 58 sessions | 0.376 (0.249 to 0.723), 58 sessions | 0.00129 (0.000534 to 0.00231), 58 sessions | 0.136 (0.0905 to 0.196), 58 sessions |

## The one-line axis's loading on a

In the last 600 ms of the delay, the one-line instrument's decoded positions regressed on both hemispheres' a within each side and bin, and their steps of one bin on a's steps, over 58 sessions with both hemispheres. The share is the part of each variance a accounts for, and the coefficients are in rescaled units per unit of a.

| read | coefficient on left a | coefficient on right a | share of the variance |
|---|---|---|---|
| positions | 0.345 (-0.587 to 1.14), 58 sessions | -0.0747 (-1.06 to 0.953), 58 sessions | 0.0283 (0.0137 to 0.0648), 58 sessions |
| steps of one bin | 0.0804 (-0.221 to 0.579), 58 sessions | -0.00179 (-0.492 to 0.375), 58 sessions | 0.00972 (0.00279 to 0.0202), 58 sessions |

The share of the one-line steps' variance a accounts for at each lag the read sigma's multi-lag line uses, median over sessions with the quartiles:

| lag (bins) | share of the steps' variance |
|---|---|
| 1 | 0.00972 (0.00279 to 0.0202), 58 sessions |
| 2 | 0.0114 (0.00592 to 0.0246), 58 sessions |
| 3 | 0.0129 (0.0056 to 0.0282), 58 sessions |
| 4 | 0.0125 (0.00738 to 0.0305), 58 sessions |
| 5 | 0.0191 (0.00809 to 0.0308), 58 sessions |
| 6 | 0.0177 (0.00767 to 0.0377), 58 sessions |
| 7 | 0.0175 (0.00764 to 0.0433), 58 sessions |
| 8 | 0.0165 (0.00844 to 0.039), 58 sessions |

## Against the read sigma

a's share of the steps at lag 8 rises with the session's read sigma, a rank correlation of 0.37 (p = 0.004) over 58 sessions, the median share 0.037 in the sessions above the median sigma and 0.011 below. Taken off each session's read variance in full, the share moves the read sigma pooled over sessions, weighted by drift trials, from 1.513 to 1.482, and the median from 1.038 to 1.011.

Sessions left out: none.
