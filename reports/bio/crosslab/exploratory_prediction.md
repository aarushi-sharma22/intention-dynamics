# Exploratory: the first cross-lab prediction, Chen's landscape on Inagaki's silencing

Exploratory, not registered, and run once under its spec ([2026-10-24_crosslab_prediction_spec.md](../../../docs/bio/2026-10-24_crosslab_prediction_spec.md)), as Aarushi approved it with her three rulings on #181 (#184). It bears on no registered outcome. No trial of the v2 held-out list was read, and no Inagaki outcome entered any input. Built by `scripts/bio/crosslab_prediction_exploratory.py` at 99a3e0d from Chen's fit record of 650ea8e, in 41 s.

## The result

Inagaki's Supplementary Table 2 gives a wrong side share of 20.62% (16.19 to 24.84) at 0.3 mW over its 18 sessions with a value, the interval over 1,000 resamples of them. The store predicts 44.84% (43.93 to 45.68) over Chen's 58 sessions, an interval 1.75 points wide, which spans the spread of Chen's per-session sigma and the draws, and not the uncertainty in the push or in the starts. The table's 20.62% lies below it, a miss. Neither rival's interval holds it either.

| model | light on, 95% interval | width (points) | light off, 95% interval | table's 0.3 mW share inside |
|---|---|---|---|---|
| store | 44.84% (43.93 to 45.68) | 1.75 | 44.02% (43.07 to 44.87) | no |
| single_well | 46.08% (45.39 to 46.75) | 1.35 | 44.92% (44.19 to 45.66) | no |
| cue_driven | 28.86% (26.79 to 30.87) | 4.08 | 29.61% (27.92 to 31.42) | no |
| Table 2 | 20.62% (16.19 to 24.84) | 8.65 | 13.82% (10.15 to 17.69), unperturbed | |

The light off column is the spec's check on the engine, the same starts with no push, against the table's unperturbed 13.82%, and is not part of the hit. The check fails: with the light off the store gives 44.02% (43.07 to 44.87), so most of the predicted share is there before any push acts, and 39.21% of the starts already sit on the wrong side of -0.257 at the light's onset. The rivals run under the store's push, so the rows differ only in the landscape.

## The push and the starts

g is 0.521 per second, fitted on 278 fit-half 0.3 mW trials in 18 Inagaki sessions with a sigma, 5,560 transitions under the light, after 17 evaluations. The pooled filter log-likelihood of those transitions is -118,540.2, against -118,559.7 with no push. Left out for want of a sigma: HI151_061818, HI151_061918, HI152_060718. The starts are those 278 trials' decoded positions in the last bin before the light, 129 instructed right and 149 left. 39.21% already sit on the wrong side of -0.257 there, and 8 lie outside Chen's range and are held at its ends.

## Without the ratio-flagged session, a sensitivity

Outside the hit, as D-119 reports a flagged session's figures. The ratio flag marks BAYLORGC12_2018_04_05.

| model | light on | light off |
|---|---|---|
| store | 44.88% (44.03 to 45.80) | 44.05% (43.11 to 44.93) |
| single_well | 46.14% (45.45 to 46.85) | 44.96% (44.20 to 45.67) |
| cue_driven | 29.06% (27.03 to 31.02) | 29.76% (27.99 to 31.39) |

## By Chen session

| session | sigma | store, on | store, off | single_well, on | cue_driven, on |
|---|---|---|---|---|---|
| BAYLORGC12_2018_04_05 | 0.125 | 42.8% | 42.0% | 43.0% | 17.2% |
| BAYLORGC13_2018_04_25 | 0.501 | 36.9% | 36.8% | 40.3% | 18.8% |
| BAYLORGC13_2018_04_23 | 0.523 | 38.7% | 37.9% | 41.2% | 19.5% |
| BAYLORGC87_2019_09_10 | 0.537 | 40.9% | 40.5% | 44.4% | 19.5% |
| BAYLORGC86_2019_07_25 | 0.547 | 36.4% | 37.2% | 39.8% | 17.3% |
| BAYLORGC95_2019_12_13 | 0.548 | 42.8% | 41.1% | 45.9% | 22.4% |
| BAYLORGC95_2019_12_19 | 0.575 | 43.4% | 43.2% | 43.3% | 22.5% |
| BAYLORGC4_2018_03_20 | 0.583 | 42.6% | 41.4% | 45.8% | 22.2% |
| BAYLORGC50_2018_12_07 | 0.585 | 41.0% | 41.0% | 42.7% | 20.6% |
| BAYLORGC86_2019_07_31 | 0.593 | 39.2% | 37.2% | 41.8% | 19.3% |
| BAYLORGC4_2018_03_25 | 0.611 | 42.2% | 40.5% | 44.8% | 21.0% |
| BAYLORGC4_2018_03_22 | 0.623 | 41.9% | 40.9% | 44.4% | 21.2% |
| BAYLORGC50_2018_12_13 | 0.641 | 42.5% | 42.1% | 44.3% | 23.0% |
| BAYLORGC86_2019_08_01 | 0.641 | 40.0% | 38.8% | 43.3% | 20.2% |
| BAYLORGC93_2019_11_27 | 0.660 | 42.8% | 41.2% | 44.4% | 21.5% |
| BAYLORGC4_2018_03_21 | 0.679 | 44.1% | 42.7% | 46.9% | 22.1% |
| BAYLORGC21_2018_07_18 | 0.716 | 41.9% | 41.3% | 42.9% | 22.8% |
| BAYLORGC75_2019_06_08 | 0.728 | 44.9% | 43.9% | 45.0% | 22.6% |
| BAYLORGC86_2019_07_27 | 0.743 | 42.6% | 40.4% | 43.8% | 22.2% |
| BAYLORGC50_2018_12_06 | 0.750 | 41.1% | 41.4% | 43.4% | 23.0% |
| BAYLORGC18_2018_05_31 | 0.762 | 44.5% | 42.3% | 45.9% | 23.4% |
| BAYLORGC15_2018_05_11 | 0.796 | 41.8% | 41.1% | 45.0% | 24.4% |
| BAYLORGC86_2019_07_26 | 0.812 | 42.6% | 41.1% | 43.7% | 22.2% |
| BAYLORGC72_2019_05_15 | 0.846 | 43.0% | 41.4% | 44.0% | 21.9% |
| BAYLORGC95_2019_12_16 | 0.859 | 46.2% | 44.8% | 49.0% | 29.4% |
| BAYLORGC87_2019_09_09 | 0.913 | 41.2% | 40.3% | 44.2% | 24.1% |
| BAYLORGC22_2018_07_28 | 0.985 | 46.7% | 45.9% | 48.9% | 29.1% |
| BAYLORGC4_2018_03_23 | 1.009 | 46.1% | 45.6% | 46.7% | 28.3% |
| BAYLORGC17_2018_06_11 | 1.026 | 44.8% | 43.0% | 46.7% | 27.5% |
| BAYLORGC25_2018_09_17 | 1.050 | 45.4% | 45.0% | 47.1% | 29.9% |
| BAYLORGC93_2019_11_28 | 1.053 | 46.3% | 44.6% | 47.2% | 29.5% |
| BAYLORGC72_2019_05_14 | 1.055 | 47.4% | 46.1% | 48.9% | 28.7% |
| BAYLORGC75_2019_06_09 | 1.100 | 46.8% | 45.5% | 48.2% | 31.1% |
| BAYLORGC12_2018_04_04 | 1.113 | 44.4% | 43.3% | 46.2% | 27.0% |
| BAYLORGC25_2018_09_21 | 1.125 | 45.8% | 44.8% | 47.9% | 26.8% |
| BAYLORGC87_2019_09_12 | 1.166 | 49.0% | 47.4% | 50.1% | 33.6% |
| BAYLORGC87_2019_09_13 | 1.277 | 45.4% | 44.0% | 46.3% | 29.3% |
| BAYLORGC17_2018_06_08 | 1.278 | 43.1% | 41.2% | 44.0% | 28.1% |
| BAYLORGC50_2018_12_11 | 1.310 | 47.1% | 46.5% | 49.3% | 32.9% |
| BAYLORGC93_2019_12_02 | 1.456 | 44.8% | 44.6% | 45.9% | 31.9% |
| BAYLORGC26_2018_10_24 | 1.468 | 45.6% | 46.4% | 45.8% | 32.2% |
| BAYLORGC21_2018_07_20 | 1.609 | 44.9% | 44.4% | 45.6% | 32.6% |
| BAYLORGC75_2019_06_10 | 1.650 | 46.3% | 45.7% | 45.3% | 33.0% |
| BAYLORGC26_2018_10_26 | 1.695 | 48.1% | 48.1% | 47.8% | 36.1% |
| BAYLORGC15_2018_05_09 | 1.784 | 49.3% | 48.3% | 49.5% | 38.2% |
| BAYLORGC19_2018_06_21 | 1.823 | 50.1% | 48.4% | 50.4% | 37.8% |
| BAYLORGC19_2018_06_20 | 1.887 | 47.8% | 47.7% | 47.5% | 38.2% |
| BAYLORGC22_2018_07_25 | 1.950 | 49.9% | 49.3% | 49.7% | 39.0% |
| BAYLORGC26_2018_10_25 | 2.171 | 48.5% | 47.4% | 47.5% | 38.4% |
| BAYLORGC72_2019_05_10 | 2.229 | 48.0% | 48.5% | 47.4% | 39.2% |
| BAYLORGC19_2018_06_22 | 2.520 | 49.8% | 49.5% | 49.9% | 40.4% |
| BAYLORGC93_2019_11_29 | 2.608 | 49.7% | 50.0% | 49.7% | 41.6% |
| BAYLORGC12_2018_04_06 | 2.617 | 49.2% | 48.1% | 48.8% | 41.7% |
| BAYLORGC15_2018_05_07 | 2.686 | 51.6% | 50.3% | 50.9% | 43.0% |
| BAYLORGC22_2018_07_27 | 2.766 | 47.2% | 46.7% | 47.2% | 39.1% |
| BAYLORGC21_2018_07_19 | 2.949 | 49.9% | 50.3% | 50.1% | 42.4% |
| BAYLORGC15_2018_05_10 | 3.056 | 46.7% | 46.2% | 46.1% | 40.8% |
| BAYLORGC15_2018_05_08 | 3.910 | 47.0% | 47.6% | 46.9% | 41.9% |
