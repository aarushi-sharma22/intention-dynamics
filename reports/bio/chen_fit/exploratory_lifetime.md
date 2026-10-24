# Exploratory: lifetime and the descriptive margin on Chen's fitted store

Exploratory, not registered. Section 7 of prereg-bio1-v2 defines lifetime and the descriptive margin for a store with two stable points, and the fitted store holds three, so neither is defined as registered (D-165). This reads both on one pair of its stable points, at Aarushi's request of 24 October (#176). Everything comes from the fit record of 650ea8e, the shared store and each session's sigma, and no trial is read, held-out or not. Built by `scripts/bio/chen_lifetime_exploratory.py` at 80ba427.

## Lifetime, exploratory

Between the stable points at -1.51 and 1.49, either side of the unstable point at -0.257, in the rescaled decode's units. Per session, runs of the shared store's drift with that session's sigma, Euler at 1 ms, reflecting at the range's edges, -5.18 and 4.04, 1,000 from each stable point until first reaching the other, capped at 600 s, and the median over the 2,000 runs, as v1 read lifetime (D-89), with the cap raised from v1's 60 s at Aarushi's request. Pooled as the mean over sessions with its 95% percentile interval over 1,000 resamples of sessions.

Over 58 sessions the mean lifetime is 37.522 s, 95% interval 21.269 to 62.075 s, and the median over sessions 12.045 s. 16 sessions had runs that reached the 600 s cap, and in 1 the median itself is at the cap. Such a session's lifetime is at least 600 s, so the mean and its interval are lower bounds.

| session | sigma | lifetime (s) | runs at the cap |
|---|---|---|---|
| BAYLORGC12_2018_04_05 | 0.125 | 600.000 | 2000 |
| BAYLORGC13_2018_04_25 | 0.501 | 165.488 | 474 |
| BAYLORGC13_2018_04_23 | 0.523 | 111.769 | 345 |
| BAYLORGC87_2019_09_10 | 0.537 | 110.596 | 281 |
| BAYLORGC86_2019_07_25 | 0.547 | 93.701 | 182 |
| BAYLORGC95_2019_12_13 | 0.548 | 102.062 | 236 |
| BAYLORGC95_2019_12_19 | 0.575 | 77.100 | 118 |
| BAYLORGC4_2018_03_20 | 0.583 | 68.848 | 105 |
| BAYLORGC50_2018_12_07 | 0.585 | 67.991 | 94 |
| BAYLORGC86_2019_07_31 | 0.593 | 61.891 | 72 |
| BAYLORGC4_2018_03_25 | 0.611 | 58.822 | 37 |
| BAYLORGC4_2018_03_22 | 0.623 | 51.058 | 22 |
| BAYLORGC50_2018_12_13 | 0.641 | 47.456 | 15 |
| BAYLORGC86_2019_08_01 | 0.641 | 44.594 | 12 |
| BAYLORGC93_2019_11_27 | 0.660 | 41.115 | 5 |
| BAYLORGC4_2018_03_21 | 0.679 | 36.809 | 2 |
| BAYLORGC21_2018_07_18 | 0.716 | 29.972 | 0 |
| BAYLORGC75_2019_06_08 | 0.728 | 29.188 | 0 |
| BAYLORGC86_2019_07_27 | 0.743 | 26.989 | 0 |
| BAYLORGC50_2018_12_06 | 0.750 | 26.470 | 0 |
| BAYLORGC18_2018_05_31 | 0.762 | 25.925 | 0 |
| BAYLORGC15_2018_05_11 | 0.796 | 22.476 | 0 |
| BAYLORGC86_2019_07_26 | 0.812 | 21.120 | 0 |
| BAYLORGC72_2019_05_15 | 0.846 | 19.212 | 0 |
| BAYLORGC95_2019_12_16 | 0.859 | 18.549 | 0 |
| BAYLORGC87_2019_09_09 | 0.913 | 15.650 | 0 |
| BAYLORGC22_2018_07_28 | 0.985 | 13.001 | 0 |
| BAYLORGC4_2018_03_23 | 1.009 | 12.318 | 0 |
| BAYLORGC17_2018_06_11 | 1.026 | 11.997 | 0 |
| BAYLORGC25_2018_09_17 | 1.050 | 11.753 | 0 |
| BAYLORGC93_2019_11_28 | 1.053 | 11.365 | 0 |
| BAYLORGC72_2019_05_14 | 1.055 | 12.093 | 0 |
| BAYLORGC75_2019_06_09 | 1.100 | 10.259 | 0 |
| BAYLORGC12_2018_04_04 | 1.113 | 10.041 | 0 |
| BAYLORGC25_2018_09_21 | 1.125 | 10.689 | 0 |
| BAYLORGC87_2019_09_12 | 1.166 | 10.006 | 0 |
| BAYLORGC87_2019_09_13 | 1.277 | 7.953 | 0 |
| BAYLORGC17_2018_06_08 | 1.278 | 7.882 | 0 |
| BAYLORGC50_2018_12_11 | 1.310 | 7.504 | 0 |
| BAYLORGC93_2019_12_02 | 1.456 | 6.059 | 0 |
| BAYLORGC26_2018_10_24 | 1.468 | 6.281 | 0 |
| BAYLORGC21_2018_07_20 | 1.609 | 5.062 | 0 |
| BAYLORGC75_2019_06_10 | 1.650 | 5.035 | 0 |
| BAYLORGC26_2018_10_26 | 1.695 | 4.761 | 0 |
| BAYLORGC15_2018_05_09 | 1.784 | 4.199 | 0 |
| BAYLORGC19_2018_06_21 | 1.823 | 4.137 | 0 |
| BAYLORGC19_2018_06_20 | 1.887 | 3.798 | 0 |
| BAYLORGC22_2018_07_25 | 1.950 | 3.716 | 0 |
| BAYLORGC26_2018_10_25 | 2.171 | 3.053 | 0 |
| BAYLORGC72_2019_05_10 | 2.229 | 3.092 | 0 |
| BAYLORGC19_2018_06_22 | 2.520 | 2.470 | 0 |
| BAYLORGC93_2019_11_29 | 2.608 | 2.255 | 0 |
| BAYLORGC12_2018_04_06 | 2.617 | 2.099 | 0 |
| BAYLORGC15_2018_05_07 | 2.686 | 2.024 | 0 |
| BAYLORGC22_2018_07_27 | 2.766 | 2.014 | 0 |
| BAYLORGC21_2018_07_19 | 2.949 | 1.758 | 0 |
| BAYLORGC15_2018_05_10 | 3.056 | 1.643 | 0 |
| BAYLORGC15_2018_05_08 | 3.910 | 1.141 | 0 |

## The descriptive margin, exploratory and coordinate-dependent

In the decoder's rescaled coordinate. Margin in position units depends on the coordinate it is measured in, while lifetime does not, so these numbers are descriptive only (D-151, T-T30). v1's margin is each stable point's distance to the unstable point between them over the two stable points' separation (`score.margins`), and the depth is the rise of the potential, U = -integral of the drift, from each stable point to the unstable point, in squared rescaled position units per second.

| stable point | margin, v1's | depth to the unstable point |
|---|---|---|
| -1.51 | 0.417 | 0.325 |
| 1.49 | 0.583 | 0.600 |

## The third stable point

At 3.51, 0.53 from the range's upper edge and 8.69 from its lower edge, with 23 populated bins of the shared fit below it and 2 above. It enters neither the lifetime nor the margin above.
