# Chen fit, the stages that read no outcome: the status before scoring

Run at commit 650ea8e under D-132 to D-156 in the order of D-158 (#159), started 2026-10-24T15:58:35Z and finished 2026-10-24T16:15:58Z, in 1043 s. The run came before the v2 preregistration was drafted, and the preregistration is not tagged. The v2 held-out list's SHA-256 `ceb806241c0e29020775118b1a7e55ae773e920bfeba263ee79092cfca0d10df` matched D-157 on every read. Nothing called the held-out scoring function and no trial of the score half was binned. The record lists every trial the fit read, and `test_the_fit_record_touched_no_score_half_trial` checks them against the list. This note reports the fit and does not read it against the law.

Early licks. v1's Amendment 1 put early-lick trials out. Chen's raw files hold no lick timestamps apart from the outcome rows: the Chen card's data dictionary, built from all 135 files, lists no lick field, and the only lick information is trialTypeMat's LickEarly row, which CH2 drops for a silenced trial. So the fit half keeps its early-lick trials, a difference from v1's Amendment 1, and the undisturbed trials are those `reading.chen_rows` keeps, correct and incorrect (D-89).

## The sessions

59 standard-task sessions were prepared and 58 have a fit. The others: BAYLORGC12_2018_04_03, noise.

Positions are in the rescaled decode's units, where the training trials' mean over the last 100 ms of the delay is +1 on right trials and -1 on left. Trials are training / drift / fit half used. R is the reading error, half the multi-lag intercept, and sigma the multi-lag sigma, both from the drift trials' last 600 ms of the delay, as the nuisance table reads them. A session whose intercept-to-slope ratio exceeds 200 bins is flagged noise-unreliable and stays in, as section 8 of the v2 draft and v1's section 8 say (D-119). Recovery is the fit-half trials with two or more bins from light off to the go cue. Pairs are the filter's consecutive bins over all its fitting trials. Light off is the median from the delay's start.

| session | units | trials | R | sigma | ratio | flagged | fit half left / right / both | recovery | pairs | light off (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| BAYLORGC12_2018_04_03 | 108 | no fit: noise | 1.59 | none | none | none | none | none | none | none |
| BAYLORGC12_2018_04_04 | 107 | 90 / 139 / 72 | 0.647 | 1.11 | 20.91 | no | 22 / 26 / 24 | 72 | 2753 | 0.768 |
| BAYLORGC12_2018_04_05 | 89 | 86 / 136 / 73 | 1.36 | 0.125 | 3487 | yes | 23 / 24 / 26 | 73 | 2737 | 0.768 |
| BAYLORGC12_2018_04_06 | 57 | 121 / 184 / 111 | 6.86 | 2.62 | 40.08 | no | 37 / 40 / 34 | 111 | 3911 | 0.768 |
| BAYLORGC13_2018_04_23 | 114 | 72 / 89 / 56 | 0.606 | 0.523 | 88.55 | no | 20 / 19 / 17 | 56 | 1931 | 0.768 |
| BAYLORGC13_2018_04_25 | 71 | 56 / 68 / 34 | 0.542 | 0.501 | 86.35 | no | 8 / 14 / 12 | 34 | 1326 | 0.768 |
| BAYLORGC15_2018_05_07 | 92 | 92 / 117 / 69 | 3.72 | 2.69 | 20.65 | no | 24 / 23 / 22 | 69 | 2460 | 0.768 |
| BAYLORGC15_2018_05_08 | 121 | 72 / 125 / 79 | 7.1 | 3.91 | 18.56 | no | 26 / 28 / 25 | 79 | 2718 | 0.768 |
| BAYLORGC15_2018_05_09 | 126 | 80 / 125 / 72 | 1.15 | 1.78 | 14.44 | no | 25 / 23 / 24 | 72 | 2599 | 0.768 |
| BAYLORGC15_2018_05_10 | 116 | 74 / 100 / 64 | 6.12 | 3.06 | 26.23 | no | 22 / 21 / 21 | 64 | 2188 | 0.768 |
| BAYLORGC15_2018_05_11 | 119 | 118 / 182 / 94 | 1.11 | 0.796 | 69.82 | no | 28 / 34 / 32 | 94 | 3600 | 0.768 |
| BAYLORGC17_2018_06_08 | 143 | 100 / 142 / 87 | 0.495 | 1.28 | 12.11 | no | 27 / 28 / 32 | 87 | 3041 | 0.767 |
| BAYLORGC17_2018_06_11 | 172 | 60 / 107 / 61 | 1.41 | 1.03 | 53.43 | no | 17 / 26 / 18 | 61 | 2214 | 0.768 |
| BAYLORGC18_2018_05_31 | 160 | 97 / 114 / 78 | 0.457 | 0.762 | 31.43 | no | 26 / 27 / 25 | 78 | 2580 | 0.768 |
| BAYLORGC19_2018_06_20 | 122 | 85 / 127 / 67 | 0.846 | 1.89 | 9.503 | no | 22 / 25 / 20 | 67 | 2536 | 0.767 |
| BAYLORGC19_2018_06_21 | 92 | 47 / 84 / 40 | 0.601 | 1.82 | 7.237 | no | 13 / 14 / 13 | 40 | 1604 | 0.767 |
| BAYLORGC19_2018_06_22 | 101 | 100 / 158 / 97 | 1.32 | 2.52 | 8.286 | no | 32 / 34 / 31 | 97 | 3387 | 0.767 |
| BAYLORGC21_2018_07_18 | 202 | 115 / 166 / 93 | 1.1 | 0.716 | 86.28 | no | 27 / 34 / 32 | 93 | 3407 | 0.768 |
| BAYLORGC21_2018_07_19 | 171 | 92 / 161 / 87 | 6.3 | 2.95 | 28.98 | no | 29 / 28 / 30 | 87 | 3250 | 0.768 |
| BAYLORGC21_2018_07_20 | 130 | 134 / 177 / 99 | 1.09 | 1.61 | 16.84 | no | 31 / 34 / 34 | 99 | 3630 | 0.768 |
| BAYLORGC22_2018_07_25 | 145 | 96 / 133 / 77 | 1.94 | 1.95 | 20.45 | no | 25 / 26 / 26 | 77 | 2772 | 0.768 |
| BAYLORGC22_2018_07_27 | 85 | 104 / 135 / 83 | 2.3 | 2.77 | 12.03 | no | 27 / 27 / 29 | 83 | 2896 | 0.768 |
| BAYLORGC22_2018_07_28 | 141 | 109 / 153 / 81 | 1.06 | 0.985 | 43.78 | no | 25 / 30 / 26 | 81 | 3060 | 0.768 |
| BAYLORGC25_2018_09_17 | 183 | 98 / 169 / 87 | 0.98 | 1.05 | 35.54 | no | 29 / 31 / 27 | 87 | 3338 | 0.768 |
| BAYLORGC25_2018_09_21 | 116 | 58 / 99 / 44 | 0.441 | 1.13 | 13.94 | no | 16 / 14 / 14 | 44 | 1837 | 0.768 |
| BAYLORGC26_2018_10_24 | 196 | 102 / 162 / 81 | 0.759 | 1.47 | 14.07 | no | 30 / 25 / 26 | 81 | 3159 | 0.768 |
| BAYLORGC26_2018_10_25 | 157 | 92 / 145 / 78 | 0.687 | 2.17 | 5.835 | no | 25 / 27 / 26 | 78 | 2921 | 0.768 |
| BAYLORGC26_2018_10_26 | 149 | 78 / 141 / 69 | 0.466 | 1.69 | 6.494 | no | 23 / 25 / 21 | 69 | 2724 | 0.768 |
| BAYLORGC4_2018_03_20 | 119 | 118 / 155 / 89 | 0.519 | 0.583 | 61.12 | no | 26 / 32 / 31 | 89 | 3218 | 0.768 |
| BAYLORGC4_2018_03_21 | 96 | 120 / 155 / 104 | 0.242 | 0.679 | 21.03 | no | 35 / 38 / 31 | 104 | 3473 | 0.768 |
| BAYLORGC4_2018_03_22 | 104 | 132 / 153 / 95 | 0.45 | 0.623 | 46.37 | no | 35 / 29 / 31 | 95 | 3298 | 0.768 |
| BAYLORGC4_2018_03_23 | 102 | 139 / 170 / 100 | 0.54 | 1.01 | 21.21 | no | 30 / 37 / 33 | 100 | 3570 | 0.768 |
| BAYLORGC4_2018_03_25 | 57 | 136 / 160 / 93 | 0.368 | 0.611 | 39.41 | no | 27 / 37 / 29 | 93 | 3341 | 0.768 |
| BAYLORGC50_2018_12_06 | 139 | 118 / 153 / 90 | 0.463 | 0.75 | 32.94 | no | 25 / 35 / 30 | 90 | 3213 | 0.768 |
| BAYLORGC50_2018_12_07 | 221 | 113 / 159 / 101 | 0.0699 | 0.585 | 8.17 | no | 35 / 33 / 33 | 101 | 3466 | 0.768 |
| BAYLORGC50_2018_12_11 | 171 | 206 / 268 / 169 | 0.496 | 1.31 | 11.56 | no | 56 / 55 / 58 | 169 | 5821 | 0.768 |
| BAYLORGC50_2018_12_13 | 168 | 166 / 192 / 123 | 0.135 | 0.641 | 13.17 | no | 38 / 44 / 41 | 123 | 4203 | 0.768 |
| BAYLORGC72_2019_05_10 | 116 | 79 / 130 / 70 | 7.44 | 2.23 | 59.88 | no | 24 / 26 / 20 | 70 | 2620 | 0.768 |
| BAYLORGC72_2019_05_14 | 97 | 118 / 198 / 102 | 0.933 | 1.06 | 33.53 | no | 32 / 32 / 38 | 102 | 3912 | 0.768 |
| BAYLORGC72_2019_05_15 | 82 | 95 / 184 / 89 | 0.865 | 0.846 | 48.32 | no | 34 / 27 / 28 | 89 | 3537 | 0.768 |
| BAYLORGC75_2019_06_08 | 101 | 77 / 127 / 82 | 0.422 | 0.728 | 31.85 | no | 26 / 28 / 28 | 82 | 2791 | 0.768 |
| BAYLORGC75_2019_06_09 | 143 | 59 / 112 / 78 | 0.804 | 1.1 | 26.58 | no | 26 / 27 / 25 | 78 | 2558 | 0.768 |
| BAYLORGC75_2019_06_10 | 54 | 71 / 123 / 80 | 3 | 1.65 | 44.08 | no | 27 / 26 / 27 | 80 | 2713 | 0.768 |
| BAYLORGC86_2019_07_25 | 196 | 102 / 128 / 88 | 0.295 | 0.547 | 39.3 | no | 28 / 28 / 32 | 88 | 2904 | 0.768 |
| BAYLORGC86_2019_07_26 | 162 | 82 / 93 / 64 | 0.366 | 0.812 | 22.21 | no | 19 / 24 / 21 | 64 | 2111 | 0.768 |
| BAYLORGC86_2019_07_27 | 138 | 63 / 84 / 42 | 0.528 | 0.743 | 38.28 | no | 15 / 13 / 14 | 42 | 1638 | 0.768 |
| BAYLORGC86_2019_07_31 | 184 | 120 / 147 / 87 | 0.289 | 0.593 | 32.94 | no | 30 / 28 / 29 | 87 | 3096 | 0.768 |
| BAYLORGC86_2019_08_01 | 181 | 128 / 145 / 84 | 0.245 | 0.641 | 23.83 | no | 24 / 32 / 28 | 84 | 3023 | 0.768 |
| BAYLORGC87_2019_09_09 | 199 | 91 / 123 / 74 | 0.483 | 0.913 | 23.19 | no | 27 / 24 / 23 | 74 | 2611 | 0.768 |
| BAYLORGC87_2019_09_10 | 154 | 166 / 211 / 122 | 0.415 | 0.537 | 57.56 | no | 38 / 42 / 42 | 122 | 4395 | 0.768 |
| BAYLORGC87_2019_09_12 | 293 | 150 / 178 / 98 | 0.464 | 1.17 | 13.66 | no | 32 / 35 / 31 | 98 | 3624 | 0.768 |
| BAYLORGC87_2019_09_13 | 239 | 148 / 172 / 94 | 0.203 | 1.28 | 4.978 | no | 31 / 34 / 29 | 94 | 3490 | 0.768 |
| BAYLORGC93_2019_11_27 | 112 | 102 / 161 / 96 | 0.694 | 0.66 | 63.74 | no | 32 / 34 / 30 | 96 | 3403 | 0.768 |
| BAYLORGC93_2019_11_28 | 129 | 88 / 133 / 94 | 0.445 | 1.05 | 16.05 | no | 30 / 29 / 35 | 94 | 3061 | 0.768 |
| BAYLORGC93_2019_11_29 | 133 | 120 / 193 / 113 | 1.52 | 2.61 | 8.913 | no | 40 / 35 / 38 | 113 | 4044 | 0.768 |
| BAYLORGC93_2019_12_02 | 145 | 68 / 96 / 65 | 0.504 | 1.46 | 9.517 | no | 19 / 23 / 23 | 65 | 2161 | 0.768 |
| BAYLORGC95_2019_12_13 | 139 | 58 / 74 / 67 | 0.475 | 0.548 | 63.17 | no | 20 / 22 / 25 | 67 | 1953 | 0.768 |
| BAYLORGC95_2019_12_16 | 169 | 38 / 46 / 40 | 0.314 | 0.859 | 17 | no | 12 / 15 / 13 | 40 | 1186 | 0.768 |
| BAYLORGC95_2019_12_19 | 157 | 29 / 57 / 37 | 0.0852 | 0.575 | 10.32 | no | 11 / 14 / 12 | 37 | 1256 | 0.768 |

## The fit half's steps

The v2 list puts 5,363 silenced trials of these sessions in the fit half. Each step removes the trials no earlier step removed, in this order, and the sessions with a fit use 4,763.

| step | what it removes | trials |
|---|---|---|
| CE5 to CE8 | the exclusion rules of D-137 | 370 |
| delay | a delay other than 1.7 s | 139 |
| decision 5 | fewer than 40 units recording | 0 |
| side or go cue | an unknown instructed side or go cue | 0 |
| no light off | no light off measured in the trace | 0 |
| site | a site other than left, right or both ALM | 0 |

## The pooled fit

The range is -5.18 to 4.04, the first and last kept bin centres of the shared fit's 25 bins over the 1st to 99th percentile of the start positions of 80,971 decoded recovery pairs at w = 0 (D-132). On those pairs single_well's k is 7.06 and cue_driven's k and c are 8.01 and 0.435. Through the filter, single_well's k is 0.0201 and cue_driven's k and c are 0.19 and 2.32, the start of D-148's shapes, fitted on 10 coefficients.

| shape | edf | log-likelihood on the fitting trials | evaluations | converged |
|---|---|---|---|---|
| store | 10 | -10,623,806.0 | 352 | yes |
| single_well | 8 | -10,624,366.6 | 363 | yes |
| cue_driven | 17 | -10,623,716.7 | 396 | yes |

The edf is the store's coefficient count and each constrained shape's distinct coefficient values, as for an isotonic fit (D-148). The fixed points are the fitted drift's zeros inside the range, stable where it falls through zero and unstable where it rises.

store:

| kind | position |
|---|---|
| stable | -1.51, 1.49, 3.51 |
| unstable | -0.257, 2.9 |

single_well:

| kind | position |
|---|---|
| stable | 1.23 |
| unstable | none |

cue_driven:

| kind | position |
|---|---|
| left cue, stable | -1.98 |
| left cue, unstable | none |
| right cue, stable | 1.64 |
| right cue, unstable | none |

The store's slope changes sign 5 times inside the range.

Coefficients, on equally spaced knots over the range:

| shape | coefficients |
|---|---|
| store | 3.61, 5.36, 2.83, 2.48, -1.23, 0.565, 0.688, -2.65, 3.77, -8.32 |
| single_well | 5.64, 5.46, 4.71, 0.288, 0.0978, 0.0978, 0.0978, -0.802, -2.54, -4.26 |
| cue_driven right | 5.91, 5.9, 5.39, 0.972, 0.559, 0.559, 0.559, -1.49, -3.1, -4.95 |
| cue_driven left | 5.58, 5.33, 4.53, 0.0362, -0.358, -0.377, -0.377, -1.28, -3.02, -4.74 |

The shared fit's bins, which D-155 reads for data on both sides of a stable point:

| centre | pairs | binned drift |
|---|---|---|
| -5.18 | 288 | 49.3 |
| -4.8 | 255 | 43.9 |
| -4.41 | 378 | 32.8 |
| -4.03 | 484 | 29.3 |
| -3.64 | 492 | 24.8 |
| -3.26 | 692 | 20.4 |
| -2.88 | 939 | 21.4 |
| -2.49 | 1713 | 18.8 |
| -2.11 | 3077 | 15.8 |
| -1.72 | 4868 | 11 |
| -1.34 | 6457 | 7.55 |
| -0.955 | 7613 | 5.89 |
| -0.57 | 7215 | 3.02 |
| -0.186 | 7153 | 0.356 |
| 0.198 | 6661 | -1.37 |
| 0.582 | 7888 | -3.44 |
| 0.967 | 6568 | -5.64 |
| 1.35 | 6186 | -9.26 |
| 1.74 | 4365 | -14.5 |
| 2.12 | 2319 | -16.5 |
| 2.5 | 1592 | -20.1 |
| 2.89 | 909 | -20.4 |
| 3.27 | 576 | -38.2 |
| 3.66 | 374 | -34.9 |
| 4.04 | 290 | -41.9 |

![The three shapes' fitted drifts](figures/chen_fit_drifts.png)

*Left, the three shapes' drifts fitted through the filter over the range, with the store's stable and unstable points. Right, on its own axis, the binned drift of the decoded recovery pairs, the shared fit at w = 0 whose bins set the range and give D-155's data. Source: `reports/bio/chen_fit/runs/chen_fit.json.gz`.*

## What waits

No margin is computed, no pass rule is applied and nothing is scored. The held-out score runs only after the v2 preregistration is approved and tagged and Aarushi writes score (D-158).
