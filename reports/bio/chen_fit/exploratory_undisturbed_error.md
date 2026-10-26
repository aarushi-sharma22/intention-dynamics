# Exploratory: the undisturbed-error check on Chen's fitted store

Exploratory, not registered, at Aarushi's request of 24 October (#182). Per session, the store's lifetime and the session's sigma give a predicted share of undisturbed trials that end on the wrong side over the 1.7 s delay, set against the share the session's mice got wrong. Only undisturbed trials are read, and the run stops if any is silenced, so no trial of the v2 held-out list is read. Built by `scripts/bio/chen_undisturbed_error_exploratory.py` at 6c77a30, from the fit record of 650ea8e and the lifetime record of 40b9460.

## How each share is made

Observed: each session's undisturbed correct and incorrect trials as the instrument reads them (`reading.chen_rows`), and the share of incorrect among them.

From the lifetime: a switch taken as a memoryless escape whose median wait is the session's lifetime between the stable points at -1.51 and 1.49 (`exploratory_lifetime.md`, cap 600 s), so the share switched by the go cue is 1 - 2^(-1.7 / lifetime). In 1 session the lifetime is at the cap, so the share there is an upper bound.

From sigma, a check on that conversion: 1,000 runs of the shared store's drift with the session's sigma from each of the two stable points, Euler at 1 ms, reflecting at the range's edges, for 1.7 s, and the share ending on the other side of the unstable point at -0.257, each side weighted by the session's undisturbed trials of that instructed side.

Neither prediction holds the sample epoch, so an error made before the delay starts counts in the observed share and in neither predicted one.

## Pooled

Over 58 sessions and 13,846 undisturbed trials, the mean over sessions with its 95% percentile interval over 1,000 resamples of sessions.

| share | mean over sessions | observed less this |
|---|---|---|
| observed | 17.79% (15.97 to 19.73) | |
| from the lifetime | 14.82% (10.95 to 19.41) | 2.97% (-1.04 to 6.71) |
| from sigma | 14.80% (11.20 to 18.56) | 2.99% (-0.37 to 6.30) |

## By session

From the lifetime, the predicted share runs from 0.20% to 64.41% over sessions, above the observed share in 18 of 58, with a rank correlation with the observed share of 0.39 (Spearman).
From sigma, the predicted share runs from 0.00% to 43.72% over sessions, above the observed share in 23 of 58, with a rank correlation with the observed share of 0.41 (Spearman).

The spread follows each session's sigma, from 0.00% at sigma 0.125 to 43.72% at the highest, 3.910, and the toy found the same pull of Chen's measured sigma, its ball crossing the ridge more often than the mice err ([T-T21](../../../docs/bio/traps.md)).

| session | sigma | lifetime (s) | trials | observed | from the lifetime | from sigma |
|---|---|---|---|---|---|---|
| BAYLORGC12_2018_04_05 | 0.125 | 600.000 | 222 | 22.07% | 0.20% | 0.00% |
| BAYLORGC13_2018_04_25 | 0.501 | 165.488 | 124 | 9.68% | 0.71% | 0.54% |
| BAYLORGC13_2018_04_23 | 0.523 | 111.769 | 161 | 11.80% | 1.05% | 0.64% |
| BAYLORGC87_2019_09_10 | 0.537 | 110.596 | 377 | 11.67% | 1.06% | 0.69% |
| BAYLORGC86_2019_07_25 | 0.547 | 93.701 | 230 | 11.30% | 1.25% | 0.67% |
| BAYLORGC95_2019_12_13 | 0.548 | 102.062 | 132 | 12.12% | 1.15% | 0.74% |
| BAYLORGC95_2019_12_19 | 0.575 | 77.100 | 86 | 32.56% | 1.52% | 0.92% |
| BAYLORGC4_2018_03_20 | 0.583 | 68.848 | 273 | 13.55% | 1.70% | 1.15% |
| BAYLORGC50_2018_12_07 | 0.585 | 67.991 | 272 | 16.91% | 1.72% | 1.37% |
| BAYLORGC86_2019_07_31 | 0.593 | 61.891 | 267 | 10.11% | 1.89% | 0.88% |
| BAYLORGC4_2018_03_25 | 0.611 | 58.822 | 296 | 8.45% | 1.98% | 1.66% |
| BAYLORGC4_2018_03_22 | 0.623 | 51.058 | 285 | 6.67% | 2.28% | 2.24% |
| BAYLORGC50_2018_12_13 | 0.641 | 47.456 | 358 | 7.26% | 2.45% | 1.69% |
| BAYLORGC86_2019_08_01 | 0.641 | 44.594 | 273 | 6.23% | 2.61% | 1.31% |
| BAYLORGC93_2019_11_27 | 0.660 | 41.115 | 263 | 22.43% | 2.83% | 2.14% |
| BAYLORGC4_2018_03_21 | 0.679 | 36.809 | 275 | 12.73% | 3.15% | 2.30% |
| BAYLORGC21_2018_07_18 | 0.716 | 29.972 | 281 | 17.79% | 3.86% | 3.93% |
| BAYLORGC75_2019_06_08 | 0.728 | 29.188 | 204 | 25.00% | 3.96% | 3.62% |
| BAYLORGC86_2019_07_27 | 0.743 | 26.989 | 147 | 13.61% | 4.27% | 3.61% |
| BAYLORGC50_2018_12_06 | 0.750 | 26.470 | 271 | 12.92% | 4.35% | 3.53% |
| BAYLORGC18_2018_05_31 | 0.762 | 25.925 | 211 | 8.53% | 4.44% | 3.80% |
| BAYLORGC15_2018_05_11 | 0.796 | 22.476 | 300 | 21.67% | 5.11% | 3.39% |
| BAYLORGC86_2019_07_26 | 0.812 | 21.120 | 175 | 6.86% | 5.43% | 4.91% |
| BAYLORGC72_2019_05_15 | 0.846 | 19.212 | 279 | 31.54% | 5.95% | 6.22% |
| BAYLORGC95_2019_12_16 | 0.859 | 18.549 | 84 | 10.71% | 6.16% | 7.09% |
| BAYLORGC87_2019_09_09 | 0.913 | 15.650 | 214 | 15.42% | 7.25% | 8.72% |
| BAYLORGC22_2018_07_28 | 0.985 | 13.001 | 262 | 16.79% | 8.66% | 9.99% |
| BAYLORGC4_2018_03_23 | 1.009 | 12.318 | 309 | 9.71% | 9.12% | 10.76% |
| BAYLORGC17_2018_06_11 | 1.026 | 11.997 | 167 | 28.14% | 9.36% | 10.91% |
| BAYLORGC25_2018_09_17 | 1.050 | 11.753 | 267 | 26.59% | 9.54% | 12.17% |
| BAYLORGC93_2019_11_28 | 1.053 | 11.365 | 221 | 20.81% | 9.85% | 11.85% |
| BAYLORGC72_2019_05_14 | 1.055 | 12.093 | 316 | 25.32% | 9.28% | 11.42% |
| BAYLORGC75_2019_06_09 | 1.100 | 10.259 | 171 | 31.58% | 10.85% | 11.22% |
| BAYLORGC12_2018_04_04 | 1.113 | 10.041 | 229 | 21.40% | 11.07% | 11.06% |
| BAYLORGC25_2018_09_21 | 1.125 | 10.689 | 157 | 26.11% | 10.44% | 14.54% |
| BAYLORGC87_2019_09_12 | 1.166 | 10.006 | 328 | 8.54% | 11.11% | 14.12% |
| BAYLORGC87_2019_09_13 | 1.277 | 7.953 | 320 | 7.50% | 13.77% | 16.75% |
| BAYLORGC17_2018_06_08 | 1.278 | 7.882 | 242 | 18.18% | 13.89% | 19.38% |
| BAYLORGC50_2018_12_11 | 1.310 | 7.504 | 474 | 13.08% | 14.53% | 18.32% |
| BAYLORGC93_2019_12_02 | 1.456 | 6.059 | 164 | 16.46% | 17.67% | 23.38% |
| BAYLORGC26_2018_10_24 | 1.468 | 6.281 | 264 | 21.97% | 17.10% | 23.82% |
| BAYLORGC21_2018_07_20 | 1.609 | 5.062 | 311 | 13.50% | 20.77% | 24.86% |
| BAYLORGC75_2019_06_10 | 1.650 | 5.035 | 194 | 26.29% | 20.87% | 27.95% |
| BAYLORGC26_2018_10_26 | 1.695 | 4.761 | 219 | 28.31% | 21.93% | 25.78% |
| BAYLORGC15_2018_05_09 | 1.784 | 4.199 | 205 | 21.46% | 24.47% | 26.42% |
| BAYLORGC19_2018_06_21 | 1.823 | 4.137 | 131 | 29.01% | 24.78% | 29.12% |
| BAYLORGC19_2018_06_20 | 1.887 | 3.798 | 212 | 19.81% | 26.68% | 28.58% |
| BAYLORGC22_2018_07_25 | 1.950 | 3.716 | 229 | 15.72% | 27.18% | 30.01% |
| BAYLORGC26_2018_10_25 | 2.171 | 3.053 | 237 | 22.36% | 32.02% | 34.05% |
| BAYLORGC72_2019_05_10 | 2.229 | 3.092 | 209 | 23.92% | 31.69% | 34.28% |
| BAYLORGC19_2018_06_22 | 2.520 | 2.470 | 258 | 22.09% | 37.93% | 37.74% |
| BAYLORGC93_2019_11_29 | 2.608 | 2.255 | 313 | 23.32% | 40.71% | 37.09% |
| BAYLORGC12_2018_04_06 | 2.617 | 2.099 | 305 | 20.66% | 42.96% | 36.92% |
| BAYLORGC15_2018_05_07 | 2.686 | 2.024 | 209 | 11.00% | 44.12% | 35.70% |
| BAYLORGC22_2018_07_27 | 2.766 | 2.014 | 239 | 13.81% | 44.29% | 37.70% |
| BAYLORGC21_2018_07_19 | 2.949 | 1.758 | 253 | 26.88% | 48.84% | 40.68% |
| BAYLORGC15_2018_05_10 | 3.056 | 1.643 | 174 | 15.52% | 51.18% | 40.46% |
| BAYLORGC15_2018_05_08 | 3.910 | 1.141 | 197 | 26.40% | 64.41% | 43.72% |
