# Inagaki fit: the held-out result

The store fails the primary test (section 7, If the store fails, and section 9, as ruled before scoring, D-131). Scored on 503 held-out silenced trials in 19 sessions, 5,533 transitions, its pooled path log-likelihood exceeds single_well's by 41.4, against a nested penalty, the store spline's effective degrees of freedom summed over sessions, of 149.0, so its margin over single_well is -107.6, 95% interval -161.3 to -61.9 from 1,000 bootstrap resamples of sessions. Its margin over cue_driven is 11.8, interval -45.8 to 66.5. The best rival is single_well, whose margin's interval lies wholly below zero, and the store passes only when that interval lies wholly above zero. HI151_061818 and HI151_061918, which have no sigma, are left out with their 34 score-half trials (D-123).

Amendment 2's check stands beside it. Over the same 19 sessions, the ratio of single_well's fitted k to the pull that reading blur alone gives, k / k_blur, runs from 0.521 to 1.48, median 1.01, and k and k_blur correlate at 0.880. HI147_051718 at 0.521 and HI148_051718 at 1.48 lie furthest from 1. In the preregistration's words, a ratio near 1 means the fitted drift is what blur alone would produce. The primary result on Inagaki is therefore a result about the instrument at this reading quality and not about the landscape.

## How it was scored

Run once at commit 7cec7aa, started 2026-10-22T16:31:04Z, by `scripts/bio/score_inagaki.py` through `intention.bio.fit.scoring`, after Aarushi wrote score in chat. The held-out list's SHA-256 read at scoring matched section 5. Each session was refitted exactly as the stage 7 run fitted it, and its score half decoded with its own tuning curves, rescaling and filter. Before scoring Aarushi ruled the reading of section 9, the margin over single_well being the likelihood ratio less the summed effective degrees of freedom and a pass needing the interval wholly above zero, and the observed class of switching, switch when the lick lies on the other side of zero from the trial's decoded position at light onset, with no-response trials left out (D-131).

## The primary outcome

| comparison | pooled margin | 95% interval | note |
|---|---|---|---|
| store over single_well | -107.6 | -161.3 to -61.9 | likelihood ratio 41.4 less penalty 149.0 |
| store over cue_driven | 11.8 | -45.8 to 66.5 | no penalty |

Each condition, the sum of the path log-likelihoods over the scored sessions. The penalty belongs to each session's spline and is not split by condition.

| condition | scored trials | transitions | store | single_well | cue_driven | store less single_well | store less cue_driven | against the minimum on its own |
|---|---|---|---|---|---|---|---|---|
| alm_both 0.2 mW | 172 | 1,892 | -3,262.2 | -3,274.8 | -3,260.5 | 12.6 | -1.8 | below the minimum |
| alm_both 0.3 mW | 331 | 3,641 | -6,441.7 | -6,470.5 | -6,455.2 | 28.8 | 13.6 | at or above it |

Each session's contribution, ordered by its margin over single_well.

| session | scored trials | transitions | store | single_well | cue_driven | edf | margin over single_well | margin over cue_driven |
|---|---|---|---|---|---|---|---|---|
| HI152_060518 | 27 | 297 | -448.8 | -442.6 | -437.5 | 12.76 | -18.9 | -11.3 |
| HI152_060818 | 25 | 275 | -311.2 | -308.6 | -305.3 | 12.92 | -15.5 | -5.9 |
| HI147_051918 | 34 | 374 | -836.4 | -835.0 | -829.6 | 10.85 | -12.3 | -6.8 |
| HI130_050817 | 39 | 429 | -588.6 | -582.8 | -580.2 | 6.13 | -11.9 | -8.4 |
| HI152_060318 | 26 | 286 | -229.3 | -231.2 | -230.9 | 10.48 | -8.5 | 1.7 |
| HI151_061618 | 24 | 264 | -478.7 | -479.5 | -479.8 | 9.26 | -8.5 | 1.0 |
| HI129_040417 | 35 | 385 | -747.8 | -756.1 | -759.9 | 14.63 | -6.4 | 12.0 |
| HI129_040717 | 20 | 220 | -431.0 | -431.8 | -433.0 | 6.51 | -5.7 | 2.0 |
| HI147_051518 | 20 | 220 | -557.8 | -556.3 | -554.1 | 4.00 | -5.6 | -3.8 |
| HI147_051618 | 21 | 231 | -505.8 | -504.9 | -506.0 | 4.00 | -4.9 | 0.1 |
| HI147_051718 | 8 | 88 | -218.7 | -219.1 | -218.1 | 4.00 | -3.7 | -0.6 |
| HI151_061518 | 20 | 220 | -489.1 | -493.2 | -493.5 | 6.81 | -2.7 | 4.4 |
| HI147_052118 | 27 | 297 | -751.5 | -757.8 | -756.6 | 8.80 | -2.5 | 5.2 |
| HI148_051718 | 9 | 99 | -220.5 | -223.6 | -225.6 | 5.57 | -2.5 | 5.1 |
| HI149_050818 | 12 | 132 | -281.8 | -284.8 | -285.3 | 4.00 | -1.0 | 3.5 |
| HI129_040517 | 50 | 550 | -767.3 | -770.7 | -763.9 | 4.00 | -0.6 | -3.4 |
| HI147_051818 | 29 | 319 | -738.6 | -748.8 | -753.2 | 9.60 | 0.6 | 14.6 |
| HI129_040617 | 40 | 440 | -614.7 | -626.5 | -616.3 | 10.64 | 1.1 | 1.6 |
| HI152_060718 | 37 | 407 | -486.0 | -491.9 | -486.8 | 4.00 | 1.9 | 0.8 |

## Amendment 2's check

| session | R | Var(z) | k_blur | k | k / k_blur |
|---|---|---|---|---|---|
| HI129_040417 | 1.61 | 6.47 | 4.98 | 5.11 | 1.03 |
| HI129_040517 | 0.435 | 1.56 | 5.57 | 5.6 | 1 |
| HI129_040617 | 0.489 | 1.33 | 7.33 | 7.46 | 1.02 |
| HI129_040717 | 1.79 | 3.6 | 9.95 | 9.89 | 0.994 |
| HI130_050817 | 0.466 | 1.55 | 6.03 | 6.46 | 1.07 |
| HI147_051518 | 5.73 | 9.36 | 12.2 | 12.9 | 1.05 |
| HI147_051618 | 3.2 | 5.25 | 12.2 | 12.9 | 1.06 |
| HI147_051718 | 5.27 | 9.52 | 11.1 | 5.76 | 0.521 |
| HI147_051818 | 3.63 | 8.41 | 8.63 | 7.1 | 0.823 |
| HI147_051918 | 3.32 | 6.12 | 10.9 | 11 | 1.01 |
| HI147_052118 | 4.79 | 10.8 | 8.91 | 8.66 | 0.973 |
| HI148_051718 | 2.46 | 9.36 | 5.26 | 7.79 | 1.48 |
| HI149_050818 | 3.87 | 5.34 | 14.5 | 12.3 | 0.85 |
| HI151_061518 | 3.93 | 6.04 | 13 | 12.6 | 0.968 |
| HI151_061618 | 1.31 | 3.48 | 7.51 | 8.41 | 1.12 |
| HI152_060318 | 0.172 | 1.05 | 3.26 | 3.55 | 1.09 |
| HI152_060518 | 0.533 | 1.86 | 5.73 | 6.05 | 1.06 |
| HI152_060718 | 0.395 | 1.26 | 6.26 | 5.51 | 0.881 |
| HI152_060818 | 0.384 | 1.59 | 4.84 | 4.45 | 0.919 |

## Secondary outcomes

### Switching

483 scored trials, 213 observed as switch and 270 as recover, with 20 no-response trials left out. The binary log-likelihood of switch against not switch, summed over sessions, and the mean predicted switch probability:

| model | log-likelihood | mean predicted switch |
|---|---|---|
| store | -578.7 | 0.354 |
| single_well | -423.4 | 0.238 |
| cue_driven | -512.6 | 0.347 |

Per power, the observed switch fraction and each model's mean predicted switch probability:

| power | trials | observed | store | single_well | cue_driven |
|---|---|---|---|---|---|
| 0.2 mW | 164 | 0.445 | 0.344 | 0.234 | 0.332 |
| 0.3 mW | 319 | 0.439 | 0.360 | 0.241 | 0.355 |

Four-class confusion, observed against predicted. A lick shows recover or switch only.

store:

| observed | predicted rewind | predicted pause | predicted recover | predicted switch |
|---|---|---|---|---|
| recover | 18 | 17 | 131 | 104 |
| switch | 5 | 27 | 85 | 96 |

single_well:

| observed | predicted rewind | predicted pause | predicted recover | predicted switch |
|---|---|---|---|---|
| recover | 14 | 177 | 48 | 31 |
| switch | 5 | 112 | 57 | 39 |

cue_driven:

| observed | predicted rewind | predicted pause | predicted recover | predicted switch |
|---|---|---|---|---|
| recover | 14 | 2 | 185 | 69 |
| switch | 12 | 1 | 74 | 126 |

### Bimodality

Registered, on the undisturbed correct drift trials: 937 endpoints, a share of 0.197 between 0.25 and 0.75. On the score half's correct silenced trials, normalised by each session's undisturbed medians: 344 endpoints, a share of 0.203.

### Funnelling

On the score half, per session and instructed side, the slope of the across-trial variance against time within the decision-3 window and each model's predicted rate at the window's first bin. 13 of the 38 slopes are negative. The registered table on the undisturbed trials and the fit half is in `fit_note.md`.

| session | side | trials | observed slope | store | single_well | cue_driven |
|---|---|---|---|---|---|---|
| HI129_040417 | right | 18 | 1.6 | -16.5 | -12.5 | -14.7 |
| HI129_040417 | left | 17 | 0.915 | -63 | -60.5 | -68.5 |
| HI129_040517 | right | 26 | 1.11 | -11.3 | -10.6 | -11.9 |
| HI129_040517 | left | 24 | 0.918 | -11.1 | -9.48 | -10.7 |
| HI129_040617 | right | 21 | 0.553 | -11.2 | -10.6 | -12.8 |
| HI129_040617 | left | 19 | 1 | -13.2 | -13.5 | -16.4 |
| HI129_040717 | right | 7 | -1.06 | -64.2 | -66.7 | -77 |
| HI129_040717 | left | 13 | 0.86 | -90.4 | -86.7 | -99.9 |
| HI130_050817 | right | 19 | 0.52 | -6.43 | -7.62 | -8.88 |
| HI130_050817 | left | 20 | 1.87 | -6.03 | -6.9 | -8.04 |
| HI147_051518 | right | 8 | -1.67 | -56.2 | -56.9 | -58 |
| HI147_051518 | left | 12 | -3.42 | -369 | -351 | -358 |
| HI147_051618 | right | 11 | 1.37 | -78.3 | -80.9 | -73.8 |
| HI147_051618 | left | 10 | 1.65 | -90.1 | -89.6 | -81.7 |
| HI147_051718 | right | 5 | -17.8 | -361 | -241 | -375 |
| HI147_051718 | left | 3 | -14.3 | -315 | -132 | -209 |
| HI147_051818 | right | 12 | 3.03 | -74.6 | -66.4 | -85.7 |
| HI147_051818 | left | 17 | 2.79 | -87.9 | -75.9 | -97.5 |
| HI147_051918 | right | 15 | 1.72 | -106 | -99.8 | -111 |
| HI147_051918 | left | 19 | -5.14 | -145 | -165 | -183 |
| HI147_052118 | right | 14 | -7.08 | -217 | -203 | -218 |
| HI147_052118 | left | 13 | 8.62 | -205 | -181 | -193 |
| HI148_051718 | right | 3 | -8.76 | -72.2 | -66.9 | -51.4 |
| HI148_051718 | left | 6 | 3.58 | 1.88 | -36.5 | -27.3 |
| HI149_050818 | right | 4 | 1.38 | -84.2 | -42.9 | -50.1 |
| HI149_050818 | left | 8 | 4.6 | -13.5 | -18.6 | -22 |
| HI151_061518 | right | 12 | -3.03 | -155 | -155 | -162 |
| HI151_061518 | left | 8 | -3.75 | -141 | -138 | -144 |
| HI151_061618 | right | 12 | 1.69 | -18.5 | -40.5 | -44.7 |
| HI151_061618 | left | 12 | 4.38 | -16.3 | -14.4 | -16.2 |
| HI152_060318 | right | 10 | -0.398 | -11 | -10.8 | -11.8 |
| HI152_060318 | left | 16 | 0.738 | -3.32 | -3.87 | -4.24 |
| HI152_060518 | right | 13 | 0.474 | -25.2 | -28 | -33.3 |
| HI152_060518 | left | 14 | -0.421 | -12.4 | -15.2 | -18.2 |
| HI152_060718 | right | 19 | 0.549 | -9.21 | -10.4 | -19.3 |
| HI152_060718 | left | 18 | -0.282 | -15.8 | -10.8 | -19.9 |
| HI152_060818 | right | 12 | 0.0388 | -2.88 | -5.52 | -6.48 |
| HI152_060818 | left | 13 | 0.263 | -1.03 | -2.77 | -3.28 |

### The recovery endpoint

From the end of full power to the centre of the first 50 ms bin whose selectivity reaches 80% of the undisturbed drift trials', the mean over sessions and its standard error from 1,000 bootstrap resamples. A session is read when it holds two trials a side at that power. The registered version reads the fit half (section 7, Amendment 1, item 16), and the score half is set beside it.

| power | set | sessions with the power | sessions that recover | mean (s) | s.e.m. (s) |
|---|---|---|---|---|---|
| 0.2 mW | fit half, registered | 19 | 15 | 0.199 | 0.067 |
| 0.2 mW | score half | 19 | 17 | 0.166 | 0.039 |
| 0.3 mW | fit half, registered | 19 | 19 | 0.265 | 0.054 |
| 0.3 mW | score half | 19 | 19 | 0.283 | 0.060 |

## Exploratory: a prediction from Chen's lifetime on the random-delay sessions

Exploratory and not registered, added after scoring at Aarushi's request of 29 October (D-197, D-198). A static store with Chen's fitted lifetime, 27.7 s, interval 19.5 to 36.0 s over 57 sessions with the flagged session out (`reports/bio/chen_fit/exploratory_lifetime.md`), predicts that the share of trials switched by the end of a delay d is 1 - 2^(-d / lifetime). Carried across datasets to Inagaki's 34 random-delay sessions, whose undisturbed trials run at delays from 0.3 to 5.0 s, its slope against delay is the prediction. The arithmetic: at 27.7 s the predicted share after 1 s of delay is 1 - 2^(-1 / 27.7), 2.5%, and a least-squares line through the predicted shares at the sessions' delays, weighted by their trials, rises 2.38 points per second, 1.85 to 3.30 over the lifetime's interval. Observed, pooled over sessions, the error rate rises 2.72 points per second, 95% interval 1.69 to 3.61 over 1,000 resamples of sessions. Within session, each session's own slope pooled over sessions rises 1.83 points per second, 0.88 to 2.75, against the prediction's 2.38, 1.85 to 3.31, taken the same way (`reports/bio/exploratory_delay_errors.md`).

The level is not predicted. At 0.3 s the observed error rate is 16.8% against 0.7% predicted, since the store predicts switches only and errors made for other reasons offset the level, as the decomposition in the Finkelstein draft's Known limits proposes (D-196). The slope, not the level, is what is compared.
