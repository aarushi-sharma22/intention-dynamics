# Exploratory: readout, the lick against the plan at the go cue

Exploratory, on unlocked data, at Aarushi's request of 30 October (D-214). Built by `scripts/bio/engine_production_readout.py` at b3bf527, from Chen's v2 fit of 650ea8e, in 164 s. Undisturbed trials only, each session's drift trials, the undisturbed trials that did not train its decode, run through the grid forward filter over every 50 ms bin from the sample's start to the go cue, from a flat prior at the first bin, with Chen's fitted store as the drift and the session's sigma. Inagaki has no store of its own under this filter, so Chen's store is its drift, as the cross-lab record ran it (D-169), and its sigma is read from its own drift trials. 0 sessions give no sigma or no instrument and are left out under D-123. The decode trains on half of each side's correct trials, so the drift trials hold every error and half the correct trials, and each correct drift trial is weighted by its side's correct trials over its side's correct drift trials, each error by one, so that the weighted trials stand for all of a session's undisturbed trials with a response. Intervals are 95% percentile intervals over 1,000 resamples of sessions. Every drift trial responded, since the trials R reads are the correct and incorrect ones. The lick is the instructed side on a correct trial and the other side on an incorrect one. The logistic is P(right) = 1 / (1 + exp(-k (z - m))), z the posterior mean in the go cue's bin, fitted by weighted maximum likelihood to the trials. The weighted error share stands beside the mice's as a check on the weights.

| dataset | sessions | drift trials | errors among them | weighted error share | slope k | midpoint m |
|---|---|---|---|---|---|---|
| Chen 2021 | 58 | 8118 | 2385 | 17.2% | 1.05 (0.81 to 1.33) | +0.01 (-0.07 to +0.10) |
| Inagaki 2019 | 18 | 1372 | 477 | 21.1% | 1.01 (0.71 to 1.38) | -0.05 (-0.21 to +0.09) |

## With a lapse rate at each end, a sensitivity

Set here and not ruled. P(right) = a + (1 - a - b) / (1 + exp(-k (z - m))), with a the share of right licks far to the left and b the share of left licks far to the right, each held below 0.5, fitted the same way. A lapse is a lick that does not follow the position at the go cue, which is what the decomposition calls a non-switch error (D-196).

| dataset | slope k | midpoint m | lapse a, right licks far left | lapse b, left licks far right |
|---|---|---|---|---|
| Chen 2021 | 2.48 (2.05 to 2.92) | +0.00 (-0.11 to +0.12) | 0.122 (0.077 to 0.161) | 0.127 (0.081 to 0.171) |
| Inagaki 2019 | 2.11 (1.43 to 3.09) | -0.02 (-0.41 to +0.36) | 0.124 (0.052 to 0.193) | 0.109 (0.026 to 0.207) |

## Chen 2021, by bin

| posterior mean at the go cue | drift trials | right licks | share right, weighted |
|---|---|---|---|
| -7.00 to -6.75 | 1 | 0 | 0.0% |
| -6.50 to -6.25 | 3 | 1 | 33.6% |
| -6.25 to -6.00 | 3 | 2 | 50.3% |
| -5.75 to -5.50 | 5 | 1 | 25.1% |
| -5.50 to -5.25 | 4 | 2 | 40.0% |
| -5.25 to -5.00 | 12 | 6 | 39.0% |
| -5.00 to -4.75 | 13 | 4 | 27.4% |
| -4.75 to -4.50 | 10 | 3 | 25.1% |
| -4.50 to -4.25 | 10 | 2 | 16.8% |
| -4.25 to -4.00 | 12 | 6 | 43.0% |
| -4.00 to -3.75 | 17 | 11 | 64.0% |
| -3.75 to -3.50 | 25 | 8 | 26.2% |
| -3.50 to -3.25 | 27 | 9 | 26.3% |
| -3.25 to -3.00 | 35 | 9 | 27.5% |
| -3.00 to -2.75 | 34 | 8 | 16.7% |
| -2.75 to -2.50 | 70 | 15 | 18.1% |
| -2.50 to -2.25 | 94 | 17 | 14.9% |
| -2.25 to -2.00 | 156 | 24 | 12.6% |
| -2.00 to -1.75 | 266 | 41 | 12.9% |
| -1.75 to -1.50 | 516 | 64 | 10.2% |
| -1.50 to -1.25 | 656 | 73 | 8.5% |
| -1.25 to -1.00 | 603 | 98 | 15.2% |
| -1.00 to -0.75 | 454 | 105 | 20.8% |
| -0.75 to -0.50 | 407 | 135 | 31.0% |
| -0.50 to -0.25 | 342 | 144 | 41.8% |
| -0.25 to +0.00 | 287 | 130 | 45.0% |
| +0.00 to +0.25 | 290 | 147 | 51.2% |
| +0.25 to +0.50 | 339 | 203 | 59.8% |
| +0.50 to +0.75 | 406 | 278 | 70.6% |
| +0.75 to +1.00 | 553 | 407 | 77.6% |
| +1.00 to +1.25 | 658 | 541 | 86.0% |
| +1.25 to +1.50 | 636 | 548 | 88.9% |
| +1.50 to +1.75 | 415 | 353 | 88.2% |
| +1.75 to +2.00 | 274 | 221 | 84.4% |
| +2.00 to +2.25 | 163 | 138 | 87.6% |
| +2.25 to +2.50 | 83 | 74 | 89.4% |
| +2.50 to +2.75 | 53 | 43 | 84.3% |
| +2.75 to +3.00 | 54 | 40 | 77.4% |
| +3.00 to +3.25 | 40 | 28 | 78.3% |
| +3.25 to +3.50 | 27 | 17 | 66.1% |
| +3.50 to +3.75 | 16 | 8 | 56.1% |
| +3.75 to +4.00 | 22 | 15 | 71.1% |
| +4.00 to +4.25 | 14 | 11 | 76.1% |
| +4.25 to +4.50 | 4 | 2 | 66.5% |
| +4.50 to +4.75 | 4 | 2 | 50.0% |
| +5.00 to +5.25 | 2 | 1 | 66.4% |
| +5.25 to +5.50 | 1 | 1 | 100.0% |
| +5.50 to +5.75 | 2 | 1 | 33.3% |

## Inagaki 2019, by bin

| posterior mean at the go cue | drift trials | right licks | share right, weighted |
|---|---|---|---|
| -6.25 to -6.00 | 1 | 1 | 100.0% |
| -6.00 to -5.75 | 3 | 2 | 61.5% |
| -5.75 to -5.50 | 1 | 0 | 0.0% |
| -5.00 to -4.75 | 2 | 1 | 52.4% |
| -4.25 to -4.00 | 2 | 1 | 32.8% |
| -3.75 to -3.50 | 3 | 0 | 0.0% |
| -3.50 to -3.25 | 4 | 0 | 0.0% |
| -3.25 to -3.00 | 7 | 2 | 18.0% |
| -3.00 to -2.75 | 10 | 6 | 57.6% |
| -2.75 to -2.50 | 18 | 1 | 3.0% |
| -2.50 to -2.25 | 20 | 5 | 23.3% |
| -2.25 to -2.00 | 35 | 4 | 9.9% |
| -2.00 to -1.75 | 47 | 7 | 11.0% |
| -1.75 to -1.50 | 77 | 10 | 11.7% |
| -1.50 to -1.25 | 90 | 10 | 9.2% |
| -1.25 to -1.00 | 127 | 29 | 19.8% |
| -1.00 to -0.75 | 73 | 17 | 19.7% |
| -0.75 to -0.50 | 60 | 26 | 43.1% |
| -0.50 to -0.25 | 61 | 23 | 37.5% |
| -0.25 to +0.00 | 47 | 24 | 53.6% |
| +0.00 to +0.25 | 62 | 33 | 54.8% |
| +0.25 to +0.50 | 64 | 41 | 67.0% |
| +0.50 to +0.75 | 52 | 39 | 77.9% |
| +0.75 to +1.00 | 68 | 44 | 66.3% |
| +1.00 to +1.25 | 84 | 66 | 81.0% |
| +1.25 to +1.50 | 129 | 111 | 86.2% |
| +1.50 to +1.75 | 76 | 63 | 86.8% |
| +1.75 to +2.00 | 46 | 41 | 88.2% |
| +2.00 to +2.25 | 23 | 21 | 89.9% |
| +2.25 to +2.50 | 26 | 20 | 81.7% |
| +2.50 to +2.75 | 7 | 6 | 90.9% |
| +2.75 to +3.00 | 10 | 9 | 88.5% |
| +3.00 to +3.25 | 8 | 8 | 100.0% |
| +3.25 to +3.50 | 5 | 4 | 75.7% |
| +3.50 to +3.75 | 6 | 6 | 100.0% |
| +3.75 to +4.00 | 4 | 4 | 100.0% |
| +4.00 to +4.25 | 6 | 6 | 100.0% |
| +4.25 to +4.50 | 1 | 1 | 100.0% |
| +4.50 to +4.75 | 3 | 3 | 100.0% |
| +4.75 to +5.00 | 2 | 2 | 100.0% |
| +5.00 to +5.25 | 2 | 2 | 100.0% |
