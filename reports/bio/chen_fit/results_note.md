# Chen, the v2 held-out score: results

The store fails the primary test of section 7 of prereg-bio1-v2, which it passes only on both parts of the rule together. Scored once at 09a9b8a on 4,867 held-out silenced trials in 58 sessions, 53,537 transitions, with 95% percentile intervals over 1,000 resamples of sessions, its penalised margin is 155.9 (47.2 to 264.3) over single_well, clear of zero, and 5.4 (-115.2 to 117.9) over cue_driven, not clear of zero. So the first part, an interval wholly above zero against every rival (D-153), fails. The store's fitted drift holds three stable points and two unstable points, and the second part, as the toy applied it, asks for exactly two stable points with one unstable point between them, each with binned data on both sides (D-152, D-155, D-163). So the second part fails, although every stable point has binned data on both sides.

Beside the likelihood margin, raw 157.9 (49.2 to 266.3) over single_well and -1.6 (-122.2 to 110.9) over cue_driven, the store's fit holds three stable points, at -1.51, 1.49 and 3.51, and two unstable points, at -0.257 and 2.897. Both parts fail, so each alone decides the fail: the first on cue_driven's interval, the second on the count of stable points. The third stable point, at 3.51, 0.53 from the range's upper edge, with 23 populated bins below it and 2 above, is reported as found. It was seen on the fit half before the tag (section 7).

## The primary result

The store's pooled held-out path log-likelihood less each rival's, summed over the 58 sessions, raw and less the store's effective degrees of freedom over the rival's, the store's 10 against single_well's 8 and cue_driven's 17, with each margin's 95% percentile interval over 1,000 resamples of sessions, the fit held fixed.

| rival | raw margin | edf difference | penalised margin | clear of zero |
|---|---|---|---|---|
| single_well | 157.9 (49.2 to 266.3) | 2 | 155.9 (47.2 to 264.3) | yes |
| cue_driven | -1.6 (-122.2 to 110.9) | -7 | 5.4 (-115.2 to 117.9) | no |

## The pass rule's second part

The store's fixed points inside the range of -5.18 to 4.04, with each one's distance from the range's edges and D-155's count of populated bins, at least 20 pairs, centred below and above it. Read as the toy applied it (`routes.filtered.two_wells`), the second part asks for exactly two stable points and one unstable point between them: not met. Data on both sides of every stable point: yes.

| kind | position | from the lower edge | from the upper edge | bins below | bins above | data on both sides |
|---|---|---|---|---|---|---|
| stable | -1.509 | 3.67 | 5.55 | 10 | 15 | yes |
| unstable | -0.257 | 4.92 | 4.30 | 13 | 12 | yes |
| stable | 1.491 | 6.67 | 2.55 | 18 | 7 | yes |
| unstable | 2.897 | 8.08 | 1.14 | 22 | 3 | yes |
| stable | 3.506 | 8.69 | 0.53 | 23 | 2 | yes |

## By site and power

Each site is its own condition at its own power, the median of the scored trials' measured peaks. The penalty belongs to the shared fit and is not split by site. A site is set against section 9's minimum of 30 sessions and 2,074 scored trials on its own.

| site | power (mW) | sessions | scored trials | transitions | store less single_well | store less cue_driven | against the minimum |
|---|---|---|---|---|---|---|---|
| left ALM | 4.43 | 58 | 1,587 | 17,457 | 69.2 | 12.4 | below it |
| right ALM | 4.43 | 58 | 1,675 | 18,425 | 60.6 | -21.6 | below it |
| both ALM | 13.70 | 58 | 1,605 | 17,655 | 28.0 | 7.7 | below it |

## Per session

Each session's raw contribution, the store's held-out path log-likelihood less each rival's, ordered by the margin over cue_driven, the rival with the smaller penalised pooled margin.

| session | scored trials | transitions | store less single_well | store less cue_driven |
|---|---|---|---|---|
| BAYLORGC93_2019_11_29 | 111 | 1,221 | 16.3 | 22.3 |
| BAYLORGC21_2018_07_19 | 90 | 990 | 14.8 | 18.0 |
| BAYLORGC95_2019_12_19 | 42 | 462 | 13.7 | 15.5 |
| BAYLORGC21_2018_07_18 | 94 | 1,034 | 9.5 | 14.1 |
| BAYLORGC12_2018_04_05 | 76 | 836 | -4.7 | 14.1 |
| BAYLORGC15_2018_05_11 | 100 | 1,100 | 13.4 | 9.7 |
| BAYLORGC86_2019_08_01 | 89 | 979 | 21.6 | 7.7 |
| BAYLORGC13_2018_04_23 | 52 | 572 | 3.3 | 6.5 |
| BAYLORGC93_2019_11_28 | 94 | 1,034 | 1.1 | 6.1 |
| BAYLORGC4_2018_03_21 | 107 | 1,177 | 16.6 | 5.3 |
| BAYLORGC86_2019_07_31 | 90 | 990 | 11.6 | 4.3 |
| BAYLORGC19_2018_06_21 | 43 | 473 | 3.0 | 4.0 |
| BAYLORGC18_2018_05_31 | 77 | 847 | 12.5 | 3.2 |
| BAYLORGC13_2018_04_25 | 38 | 418 | 1.4 | 2.7 |
| BAYLORGC17_2018_06_08 | 86 | 946 | 6.3 | 2.6 |
| BAYLORGC50_2018_12_07 | 110 | 1,210 | 0.9 | 2.1 |
| BAYLORGC87_2019_09_13 | 98 | 1,078 | 5.7 | 1.6 |
| BAYLORGC86_2019_07_25 | 92 | 1,012 | 3.5 | 1.6 |
| BAYLORGC15_2018_05_08 | 71 | 781 | 1.4 | 1.4 |
| BAYLORGC72_2019_05_10 | 68 | 748 | 0.9 | 0.9 |
| BAYLORGC93_2019_12_02 | 68 | 748 | 1.0 | 0.9 |
| BAYLORGC22_2018_07_25 | 74 | 814 | 0.8 | 0.9 |
| BAYLORGC19_2018_06_20 | 65 | 715 | 1.7 | 0.6 |
| BAYLORGC50_2018_12_06 | 89 | 979 | 1.9 | 0.5 |
| BAYLORGC95_2019_12_16 | 42 | 462 | 1.7 | 0.4 |
| BAYLORGC86_2019_07_27 | 44 | 484 | 1.6 | 0.1 |
| BAYLORGC4_2018_03_25 | 101 | 1,111 | 8.8 | -0.1 |
| BAYLORGC26_2018_10_26 | 70 | 770 | -0.0 | -0.2 |
| BAYLORGC75_2019_06_08 | 79 | 869 | 6.9 | -1.0 |
| BAYLORGC87_2019_09_09 | 77 | 847 | 2.5 | -1.1 |
| BAYLORGC87_2019_09_12 | 98 | 1,078 | 2.1 | -1.4 |
| BAYLORGC15_2018_05_10 | 65 | 715 | -0.4 | -1.5 |
| BAYLORGC75_2019_06_10 | 79 | 869 | -1.6 | -1.5 |
| BAYLORGC4_2018_03_22 | 106 | 1,166 | 11.8 | -1.7 |
| BAYLORGC15_2018_05_07 | 71 | 781 | -1.1 | -1.7 |
| BAYLORGC95_2019_12_13 | 68 | 748 | -1.1 | -1.8 |
| BAYLORGC26_2018_10_25 | 78 | 858 | 0.8 | -1.8 |
| BAYLORGC25_2018_09_21 | 50 | 550 | -3.0 | -2.0 |
| BAYLORGC4_2018_03_20 | 90 | 990 | 7.0 | -2.3 |
| BAYLORGC17_2018_06_11 | 51 | 561 | -0.8 | -2.5 |
| BAYLORGC4_2018_03_23 | 101 | 1,111 | 4.1 | -2.5 |
| BAYLORGC21_2018_07_20 | 103 | 1,133 | -0.2 | -2.9 |
| BAYLORGC87_2019_09_10 | 128 | 1,408 | -0.5 | -3.7 |
| BAYLORGC26_2018_10_24 | 95 | 1,045 | -3.9 | -3.8 |
| BAYLORGC75_2019_06_09 | 79 | 869 | 0.0 | -3.9 |
| BAYLORGC25_2018_09_17 | 92 | 1,012 | 0.5 | -3.9 |
| BAYLORGC12_2018_04_04 | 71 | 781 | -2.1 | -4.4 |
| BAYLORGC50_2018_12_11 | 170 | 1,870 | 4.0 | -4.7 |
| BAYLORGC15_2018_05_09 | 61 | 671 | -3.0 | -4.8 |
| BAYLORGC22_2018_07_27 | 82 | 902 | -0.3 | -5.6 |
| BAYLORGC72_2019_05_15 | 94 | 1,034 | -5.6 | -6.2 |
| BAYLORGC12_2018_04_06 | 112 | 1,232 | -4.4 | -6.8 |
| BAYLORGC19_2018_06_22 | 98 | 1,078 | -3.0 | -7.0 |
| BAYLORGC50_2018_12_13 | 125 | 1,375 | 18.9 | -8.0 |
| BAYLORGC93_2019_11_27 | 100 | 1,100 | -8.3 | -10.0 |
| BAYLORGC86_2019_07_26 | 63 | 693 | -10.1 | -15.0 |
| BAYLORGC72_2019_05_14 | 107 | 1,177 | -13.4 | -16.1 |
| BAYLORGC22_2018_07_28 | 93 | 1,023 | -8.2 | -18.6 |

## Secondary outcomes

### The reversed-task secondary

cue_driven as fitted on the primary set, scored on each reversed session's score half with each trial's drift chosen by its instructed lick and, apart, by its pole position through the task's mapping (decision 19, T-C21). The margin is the lick-indexed score less the cue-indexed, summed over sessions, with its 95% percentile interval over 1,000 resamples of sessions. It is descriptive, with no pass rule (D-160, D-162).

| task | sessions | scored trials | lick-indexed less cue-indexed | against the minimum |
|---|---|---|---|---|
| fully reversed | 40 | 3,875 | 831.3 (557.5 to 1,139.6) | at or above it |
| reversed contingency | 14 | 1,042 | 126.5 (75.6 to 187.3) | below it |
| reversed tactile stimulus | 21 | 1,447 | 0.0 (0.0 to 0.0) | identical by construction, margin zero |
| pooled, fully reversed and reversed contingency | 54 | 4,917 | 957.9 (687.6 to 1,316.7) | at or above it |

Reversed-task sessions without a score: BAYLORGC80_2019_07_11, noise.

### The recovery endpoint, on the fit half

From the end of full power to the centre of the first 50 ms bin whose selectivity on the fit half reaches 80% of the undisturbed drift trials', the mean over the sessions that recover and its standard error from 1,000 bootstrap resamples, each site its own condition. A session is read when it holds two trials a side at the site (v1 section 7, D-161).

| site | sessions read | sessions that recover | mean (s) | s.e.m. (s) |
|---|---|---|---|---|
| left ALM | 57 | 54 | 0.407 | 0.038 |
| right ALM | 58 | 57 | 0.310 | 0.028 |
| both ALM | 58 | 38 | 0.505 | 0.051 |

### Bimodality

On the undisturbed correct drift trials, 5,733 endpoints, the mean over the last 100 ms of the delay, each session's right median at 1 and left median at 0: a share of 0.175 between 0.25 and 0.75 (v1 section 7, D-161).

### Lifetime

Not defined as registered. Section 7 times first passage between the store's two stable points, and v1 computed lifetime only for a store with exactly two. The store holds three.

### Margin in the decoder's coordinate, descriptive

Not defined as registered, for the same reason: the margin is read for a store with two stable points and a ridge between them, and the store holds three.

## The run

Scored once by `scripts/bio/score_chen.py` at 09a9b8aa607194e32ffe06fb9e4915acac5d4d77, started 2026-10-24T20:23:03Z and finished 2026-10-24T20:24:23Z, in 79.5 s, after Aarushi wrote score. The v2 held-out list's SHA-256 as read at scoring was `ceb806241c0e29020775118b1a7e55ae773e920bfeba263ee79092cfca0d10df`, D-157's. The models are the fit's of 650ea8e, rebuilt from its record with the same fixed points, and each session's sigma matched the fit record's. No outcome of a silenced trial was read. The record is `reports/bio/chen_fit/runs/score.json.gz`, and the tag bio1-chen-scored marks the commit (D-165). <!-- pragma: allowlist secret -->

## Exploratory: Chen's lifetime carried to Inagaki's random delays

Exploratory and not registered, added after scoring at Aarushi's request of 29 October (D-197, D-198). A static store with Chen's fitted lifetime, 27.7 s, interval 19.5 to 36.0 s over 57 sessions with the flagged session out (`reports/bio/chen_fit/exploratory_lifetime.md`), predicts that the share of trials switched by the end of a delay d is 1 - 2^(-d / lifetime). Carried across datasets to Inagaki's 34 random-delay sessions, whose undisturbed trials run at delays from 0.3 to 5.0 s, its slope against delay is the prediction. The arithmetic: at 27.7 s the predicted share after 1 s of delay is 1 - 2^(-1 / 27.7), 2.5%, and a least-squares line through the predicted shares at the sessions' delays, weighted by their trials, rises 2.38 points per second, 1.85 to 3.30 over the lifetime's interval. Observed, pooled over sessions, the error rate rises 2.72 points per second, 95% interval 1.69 to 3.61 over 1,000 resamples of sessions. Within session, each session's own slope pooled over sessions rises 1.83 points per second, 0.88 to 2.75, against the prediction's 2.38, 1.85 to 3.31, taken the same way (`reports/bio/exploratory_delay_errors.md`).

The level is not predicted. At 0.3 s the observed error rate is 16.8% against 0.7% predicted, since the store predicts switches only and errors made for other reasons offset the level, as the decomposition in the Finkelstein draft's Known limits proposes (D-196). The slope, not the level, is what is compared.
