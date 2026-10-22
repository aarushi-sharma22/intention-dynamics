# Inagaki fit, stages 1 to 6: the status before scoring

Run at commit d199a0f on the plan tagged prereg-bio1-v1 as Amendment 1 amends it (D-128, D-129, #128), finished 2026-10-22T15:29:57Z in 8.4 s. It replaces the dry run of stages 2 to 6 made before the amendment. The held-out list's SHA-256 matched the preregistration on every read. The held-out scoring function was not called (D-127). This note reports the fit and does not read it against the law.

## Stage 1, the analysis set

The score half holds 537 silenced trials at 0.2 and 0.3 mW, against the minimum of 250 in section 9. The primary path score sums over the full-power conditions, each under its own push (section 7). Each condition's scored count, a condition under the minimum marked as below it on its own:

| condition | scored silenced trials | against the minimum on its own |
|---|---|---|
| alm_both 0.2 mW | 192 | below the minimum |
| alm_both 0.3 mW | 345 | at or above it |

D-123 leaves out the score half of the 2 sessions without a sigma, 34 trials, so the pooled score would hold 503. The counts by session and rule, the early licks among them, are in `analysis_set.md`.

Li. Decision 5 applies to Li (section 9). Over Li's 58 analysable sessions, 101 trials have 40 or more units recording, 59 undisturbed and 42 silenced, in 1 session, so no position-based outcome runs on Li.

## Stages 2 to 5, per session

Positions are in the rescaled decode's units, where the training trials' mean over the last 100 ms of the delay is +1 on right trials and -1 on left. Trials are training / drift / fit half / score half. R is the reading error, half the multi-lag intercept, in position units squared, and sigma the multi-lag noise per square root of a second. The ratio is the intercept over the slope, in bins. A session passes the gate when its slope is positive, so that it has a sigma (D-123), and its ratio is at most 200 bins (section 8). D-126's gate compared sigma with the truth, which real data lacks, and this gate is weaker. The margin is the narrower of the two, and the lifetime the median first passage between the two bottoms in seconds, both only where the store has two bottoms and a ridge between them.

| session | units | trials | R | sigma | ratio | gate pass | ridge inside the data | margin | lifetime (s) |
|---|---|---|---|---|---|---|---|---|---|
| HI129_040417 | 56 | 104 / 154 / 33 / 35 | 1.61 | 2.41 | 11.1 | yes | yes | 0.2 | 0.699 |
| HI129_040517 | 59 | 118 / 171 / 45 / 50 | 0.435 | 0.913 | 20.9 | yes | no | none | none |
| HI129_040617 | 57 | 84 / 132 / 36 / 40 | 0.489 | 0.669 | 43.7 | yes | no | none | none |
| HI129_040717 | 87 | 81 / 125 / 15 / 20 | 1.79 | 1.31 | 42 | yes | no | none | none |
| HI130_050817 | 43 | 90 / 152 / 36 / 39 | 0.466 | 0.805 | 28.7 | yes | no | none | none |
| HI147_051518 | 46 | 36 / 46 / 19 / 20 | 5.73 | 2.53 | 35.8 | yes | no | none | none |
| HI147_051618 | 51 | 34 / 51 / 17 / 21 | 3.2 | 2.38 | 22.6 | yes | no | none | none |
| HI147_051718 | 40 | 14 / 17 / 10 / 8 | 5.27 | 4.19 | 12 | yes | no | none | none |
| HI147_051818 | 51 | 40 / 54 / 27 / 29 | 3.63 | 3.96 | 9.27 | yes | no | none | none |
| HI147_051918 | 42 | 37 / 46 / 34 / 34 | 3.32 | 1.75 | 43.5 | yes | no | none | none |
| HI147_052118 | 41 | 28 / 40 / 23 / 27 | 4.79 | 4.22 | 10.8 | yes | no | none | none |
| HI148_051718 | 46 | 16 / 28 / 8 / 9 | 2.46 | 2.83 | 12.3 | yes | no | none | none |
| HI149_050818 | 73 | 32 / 50 / 13 / 12 | 3.87 | 1.37 | 81.9 | yes | no | none | none |
| HI151_061518 | 54 | 29 / 53 / 15 / 20 | 3.93 | 2.45 | 26.3 | yes | no | none | none |
| HI151_061618 | 59 | 30 / 56 / 17 / 24 | 1.31 | 2.41 | 9 | yes | no | none | none |
| HI151_061818 | 48 | 38 / 65 / 22 / 15 | 0.662 | none | none | no | no fit: noise | none | none |
| HI151_061918 | 44 | 29 / 61 / 18 / 19 | 1.8 | none | none | no | no fit: noise | none | none |
| HI152_060318 | 45 | 42 / 73 / 24 / 26 | 0.172 | 0.452 | 33.6 | yes | no | none | none |
| HI152_060518 | 41 | 38 / 60 / 28 / 27 | 0.533 | 0.628 | 54.1 | yes | yes | 0.0964 | 33.7 |
| HI152_060718 | 41 | 43 / 60 / 36 / 37 | 0.395 | 0.292 | 185 | yes | no | none | none |
| HI152_060818 | 52 | 40 / 64 / 25 / 25 | 0.384 | 0.663 | 35 | yes | yes | none | none |

Sessions with a sigma: 19 of 21. Flagged above the ratio: 0. Passing the gate: 19 of 21.

The ridge inside the data, against the instrument on the toy. The store has a ridge inside its binned range in 3 of the 19 fitted sessions. On the toy, A-plus at 40 cells with the light off at the end of the ramp put a ridge inside the binned range in 7 of 9 two_wells sessions, whose truth has one, and in 0 of 9 single_well sessions, whose truth has none. The toy table's own measure, the true ridge inside the data, was 8 of 9 on two_wells. These toy fits read the linear decode with the one-bin noise, since the small grid's records are the only toy records that keep fitted ridges at 40 cells, while the real fit reads the tuned decode with the multi-lag noise. A toy run at 40 cells under the real fit's instrument is a sensitivity analysis run after scoring (section 10, #132).

The recovery phases against the fitted bottoms. Per session, the range and the central 90% of the fit half's decoded positions from light off to the go cue, beside the store's stable points and ridges.

| session | range in recovery | central 90% in recovery | stable | ridges |
|---|---|---|---|---|
| HI129_040417 | -4.61 to 5.37 | -1.77 to 4.74 | -0.501, 1.19 | -0.163 |
| HI129_040517 | -1.81 to 2.32 | -1.26 to 2.10 | 0.452 | none |
| HI129_040617 | -1.67 to 2.43 | -1.39 to 1.71 | 0.0705 | none |
| HI129_040717 | -2.83 to 2.99 | -2.60 to 2.70 | -0.692 | none |
| HI130_050817 | -2.08 to 2.84 | -1.74 to 2.46 | -0.205 | none |
| HI147_051518 | -5.27 to 8.96 | -3.63 to 5.31 | -0.0814 | none |
| HI147_051618 | -5.52 to 3.76 | -4.57 to 2.85 | 0.0281 | none |
| HI147_051718 | -7.77 to 3.93 | -6.33 to 3.16 | -2.48 | none |
| HI147_051818 | -4.01 to 6.88 | -3.57 to 5.88 | 0.393 | none |
| HI147_051918 | -5.44 to 4.29 | -4.17 to 3.88 | 0.181 | none |
| HI147_052118 | -5.88 to 4.67 | -5.31 to 4.13 | -0.511 | none |
| HI148_051718 | -4.91 to 4.31 | -3.76 to 3.89 | 1.89 | none |
| HI149_050818 | -4.73 to 4.65 | -3.70 to 3.65 | 0.886 | none |
| HI151_061518 | -4.07 to 4.58 | -3.51 to 4.00 | -0.855 | none |
| HI151_061618 | -2.83 to 6.01 | -2.32 to 3.49 | -0.226 | none |
| HI152_060318 | -1.47 to 2.08 | -1.13 to 1.72 | -0.241 | none |
| HI152_060518 | -2.49 to 2.42 | -2.39 to 2.00 | -1.01, 0.572 | -0.857 |
| HI152_060718 | -2.41 to 1.81 | -1.99 to 1.61 | -0.407 | none |
| HI152_060818 | -2.52 to 1.97 | -2.06 to 1.61 | -1.1, -0.255, 0.437 | -0.744, 0.417 |

The fitted landscapes: the binned range, the store's stable points and ridges, single_well's k, cue_driven's k and c, the store's effective degrees of freedom, its nested penalty (D-116), and the fit half's recovery pairs.

| session | range | stable | ridges | single_well k | cue_driven k | cue_driven c | store edf | recovery pairs |
|---|---|---|---|---|---|---|---|---|
| HI129_040417 | -3.52, 5.17 | -0.501, 1.19 | -0.163 | 5.11 | 5.72 | 0.689 | 14.6 | 627 |
| HI129_040517 | -1.73, 2.24 | 0.452 | none | 5.6 | 6.25 | 0.442 | 4 | 855 |
| HI129_040617 | -1.59, 2.36 | 0.0705 | none | 7.46 | 8.96 | 0.396 | 10.6 | 684 |
| HI129_040717 | -2.71, 2.88 | -0.692 | none | 9.89 | 11.4 | 0.533 | 6.51 | 285 |
| HI130_050817 | -1.98, 2.63 | -0.205 | none | 6.46 | 7.44 | 0.409 | 6.13 | 684 |
| HI147_051518 | -5.03, 4.62 | -0.0814 | none | 12.9 | 13.1 | 0.371 | 4 | 361 |
| HI147_051618 | -3.62, 3.58 | 0.0281 | none | 12.9 | 11.9 | 0.0355 | 4 | 323 |
| HI147_051718 | -3.11, 1.74 | -2.48 | none | 5.76 | 8.75 | -0.271 | 4 | 190 |
| HI147_051818 | -3.77, 5.95 | 0.393 | none | 7.1 | 8.78 | 0.693 | 9.6 | 513 |
| HI147_051918 | -4.76, 4.1 | 0.181 | none | 11 | 12.2 | 0.63 | 10.9 | 646 |
| HI147_052118 | -5.62, 4.38 | -0.511 | none | 8.66 | 9.22 | 0.272 | 8.8 | 437 |
| HI148_051718 | -4.08, 3.99 | 1.89 | none | 7.79 | 6.18 | 0.66 | 5.57 | 152 |
| HI149_050818 | -4.38, 4.4 | 0.886 | none | 12.3 | 14.3 | 0.324 | 4 | 247 |
| HI151_061518 | -3.84, 4 | -0.855 | none | 12.6 | 13.1 | 0.0978 | 6.81 | 285 |
| HI151_061618 | -2.59, 2.54 | -0.226 | none | 8.41 | 9.17 | 0.275 | 9.26 | 323 |
| HI151_061818 | none | none | none | none | none | none | none | 418 |
| HI151_061918 | none | none | none | none | none | none | none | 342 |
| HI152_060318 | -1.4, 2.01 | -0.241 | none | 3.55 | 3.87 | 0.414 | 10.5 | 456 |
| HI152_060518 | -2.39, 2.32 | -1.01, 0.572 | -0.857 | 6.05 | 7.19 | 0.573 | 12.8 | 532 |
| HI152_060718 | -2.24, 1.73 | -0.407 | none | 5.51 | 10.2 | 0.668 | 4 | 684 |
| HI152_060818 | -2.33, 1.88 | -1.1, -0.255, 0.437 | -0.744, 0.417 | 4.45 | 5.16 | 0.422 | 12.9 | 475 |

Pooled over sessions, as a description only: sigma 1.94, R 1.71, stable points 0.0847, ridges none, margins none, none, lifetime none s, single_well k 8.19, cue_driven k 9.26 and c 0.445.

![Lag-variance curves](figures/noise_lags.png)

![Fitted drifts](figures/drift.png)

![Pooled drift](figures/drift_pooled.png)

## Secondary outcomes from positions

Each uses the undisturbed trials and the fit half only. The score half waits for the scoring step.

### Bimodality

The share of the undisturbed correct drift trials' normalised endpoints between 0.25 and 0.75, pooled over 19 sessions and 937 trials, is 0.197. The endpoint is the mean decoded position over the last 100 ms of the delay.

### Funnelling

Per session and instructed side, the slope of the across-trial variance against time within the decision-3 window, in position units squared per second, and each model's predicted rate at the window's first bin, 2 Cov(z, f(z)) + sigma^2.

| session | set | side | trials | observed slope | store | single_well | cue_driven |
|---|---|---|---|---|---|---|---|
| HI129_040417 | undisturbed | right | 71 | -0.293 | -69.5 | -67.9 | -76.7 |
| HI129_040417 | undisturbed | left | 83 | 2.99 | -29.6 | -34.2 | -39 |
| HI129_040417 | fit half | right | 16 | 3.18 | -43.1 | -33.6 | -38.3 |
| HI129_040417 | fit half | left | 17 | 1.5 | -18.5 | -16.2 | -18.9 |
| HI129_040517 | undisturbed | right | 84 | 0.403 | -14.9 | -13.4 | -15.1 |
| HI129_040517 | undisturbed | left | 87 | 0.412 | -14 | -14.7 | -16.5 |
| HI129_040517 | fit half | right | 21 | 0.468 | -8.31 | -7 | -7.91 |
| HI129_040517 | fit half | left | 24 | 0.712 | -13.2 | -11.7 | -13.2 |
| HI129_040617 | undisturbed | right | 68 | 0.325 | -14.5 | -13.6 | -16.4 |
| HI129_040617 | undisturbed | left | 64 | 0.767 | -21.1 | -18.5 | -22.3 |
| HI129_040617 | fit half | right | 19 | 0.757 | -18.4 | -16.4 | -19.7 |
| HI129_040617 | fit half | left | 17 | 0.203 | -14.6 | -12.9 | -15.6 |
| HI129_040717 | undisturbed | right | 60 | 0.954 | -46.8 | -52.1 | -60.1 |
| HI129_040717 | undisturbed | left | 65 | 1.09 | -65 | -62.4 | -72 |
| HI129_040717 | fit half | right | 6 | -2.03 | -67.5 | -76.3 | -87.9 |
| HI129_040717 | fit half | left | 9 | 1.96 | -109 | -97.1 | -112 |
| HI130_050817 | undisturbed | right | 74 | 0.334 | -14.3 | -16 | -18.6 |
| HI130_050817 | undisturbed | left | 78 | -0.523 | -18.7 | -19 | -21.9 |
| HI130_050817 | fit half | right | 19 | 1.41 | -13.6 | -13.9 | -16.1 |
| HI130_050817 | fit half | left | 17 | 0.364 | -7.76 | -7.9 | -9.2 |
| HI147_051518 | undisturbed | right | 23 | 0.947 | -179 | -181 | -184 |
| HI147_051518 | undisturbed | left | 23 | 5.95 | -251 | -243 | -247 |
| HI147_051518 | fit half | right | 8 | -4.18 | -213 | -266 | -271 |
| HI147_051518 | fit half | left | 11 | 6.58 | -42.5 | -47.3 | -48.2 |
| HI147_051618 | undisturbed | right | 25 | -1.79 | -159 | -169 | -154 |
| HI147_051618 | undisturbed | left | 26 | 1.93 | -85.9 | -87.9 | -80.2 |
| HI147_051618 | fit half | right | 9 | -3.04 | -125 | -138 | -126 |
| HI147_051618 | fit half | left | 8 | -5.44 | -177 | -204 | -187 |
| HI147_051718 | undisturbed | right | 9 | -4 | -222 | -154 | -244 |
| HI147_051718 | undisturbed | left | 8 | -13.1 | -275 | -180 | -282 |
| HI147_051718 | fit half | right | 6 | -5.86 | -160 | -84.9 | -138 |
| HI147_051718 | fit half | left | 4 | 1.36 | -67.1 | -8.26 | -21.6 |
| HI147_051818 | undisturbed | right | 30 | -2.22 | -97 | -69 | -89 |
| HI147_051818 | undisturbed | left | 24 | 4.05 | -166 | -126 | -159 |
| HI147_051818 | fit half | right | 11 | -3.18 | -90.3 | -102 | -130 |
| HI147_051818 | fit half | left | 16 | 3.05 | -100 | -92.7 | -118 |
| HI147_051918 | undisturbed | right | 24 | -2.56 | -197 | -195 | -217 |
| HI147_051918 | undisturbed | left | 22 | -3.14 | -153 | -158 | -175 |
| HI147_051918 | fit half | right | 15 | 2.34 | -134 | -139 | -155 |
| HI147_051918 | fit half | left | 19 | -3.09 | -122 | -124 | -138 |
| HI147_052118 | undisturbed | right | 18 | -4.8 | -151 | -153 | -164 |
| HI147_052118 | undisturbed | left | 22 | -1.16 | -178 | -171 | -184 |
| HI147_052118 | fit half | right | 10 | 11.5 | -148 | -117 | -126 |
| HI147_052118 | fit half | left | 13 | 0.642 | -191 | -167 | -179 |
| HI148_051718 | undisturbed | right | 12 | 9.21 | -84.9 | -86.9 | -67.1 |
| HI148_051718 | undisturbed | left | 16 | 3.79 | -135 | -187 | -146 |
| HI148_051718 | fit half | right | 3 | -4.78 | 0.755 | -81.8 | -63.1 |
| HI148_051718 | fit half | left | 5 | 2.8 | -151 | -139 | -108 |
| HI149_050818 | undisturbed | right | 22 | -1.34 | -196 | -169 | -197 |
| HI149_050818 | undisturbed | left | 28 | -2.01 | -224 | -192 | -224 |
| HI149_050818 | fit half | right | 6 | 0.723 | -16.3 | -19 | -22.4 |
| HI149_050818 | fit half | left | 7 | -1.68 | -111 | -111 | -129 |
| HI151_061518 | undisturbed | right | 23 | 2.15 | -136 | -134 | -140 |
| HI151_061518 | undisturbed | left | 30 | 0.402 | -144 | -137 | -143 |
| HI151_061518 | fit half | right | 8 | -1.15 | -177 | -175 | -182 |
| HI151_061518 | fit half | left | 7 | 3.5 | -202 | -196 | -204 |
| HI151_061618 | undisturbed | right | 28 | 0.563 | -26.2 | -44.2 | -48.8 |
| HI151_061618 | undisturbed | left | 28 | 3.2 | -17.5 | -26.1 | -29 |
| HI151_061618 | fit half | right | 8 | 3.72 | -56 | -60.5 | -66.5 |
| HI151_061618 | fit half | left | 9 | 2.96 | -29 | -31.8 | -35.2 |
| HI152_060318 | undisturbed | right | 37 | 0.136 | -6.39 | -7.77 | -8.5 |
| HI152_060318 | undisturbed | left | 36 | 0.515 | -5.99 | -5.97 | -6.53 |
| HI152_060318 | fit half | right | 9 | 0.427 | -0.976 | -3.63 | -3.97 |
| HI152_060318 | fit half | left | 15 | 0.284 | -1.69 | -1.8 | -1.98 |
| HI152_060518 | undisturbed | right | 29 | -0.00561 | -22.3 | -21 | -25 |
| HI152_060518 | undisturbed | left | 31 | 0.579 | -19.1 | -21.7 | -25.8 |
| HI152_060518 | fit half | right | 15 | -0.481 | -26.1 | -19.8 | -23.6 |
| HI152_060518 | fit half | left | 13 | 0.588 | -18.4 | -21.5 | -25.6 |
| HI152_060718 | undisturbed | right | 34 | 0.238 | -6.98 | -8.54 | -15.8 |
| HI152_060718 | undisturbed | left | 26 | 0.403 | -8.44 | -7.11 | -13.2 |
| HI152_060718 | fit half | right | 19 | -0.31 | -4.75 | -6.61 | -12.2 |
| HI152_060718 | fit half | left | 17 | -0.212 | -10.3 | -7.47 | -13.8 |
| HI152_060818 | undisturbed | right | 33 | 0.082 | -14.6 | -14.8 | -17.2 |
| HI152_060818 | undisturbed | left | 31 | -0.135 | -17.3 | -16.6 | -19.3 |
| HI152_060818 | fit half | right | 12 | 0.829 | -6.33 | -9.91 | -11.6 |
| HI152_060818 | fit half | left | 13 | 0.229 | -0.706 | -1.72 | -2.07 |

### The recovery endpoint

Per power, the time from the end of full power to the centre of the first 50 ms bin whose fit-half selectivity reaches 80% of the undisturbed drift trials', with the mean and its standard error from 1,000 bootstrap resamples of sessions.

| power | sessions with two trials a side | sessions that recover | mean (s) | s.e.m. (s) |
|---|---|---|---|---|
| 0.2 mW | 15 | 15 | 0.199 | 0.067 |
| 0.3 mW | 19 | 19 | 0.265 | 0.0536 |
