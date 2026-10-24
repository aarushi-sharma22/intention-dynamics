# Route B on Chen: the compute estimate

Section 10 of prereg-bio1-v2 fits Route B after scoring, for the landscape only, on the ten standard-task sessions with the lowest R, under its v1 settings, a grid of 16, C held out of the fit, on the CPU, for 200 epochs with no stopping rule (D-159, D-162). Nothing is fitted here. Built by `scripts/bio/estimate_route_b_chen.py`.

The rate comes from v1's timed CPU fit, 988 s for 50 epochs on one half of a two_wells toy session at 100 cells, 76 trials and 40,100 spikes, about 19.8 s an epoch alone (`reports/toy/route_b_timed_fit.md` on #115's branch), and three fits at once ran 1.76 times slower each. Route B's cost follows its spikes, so each session's count is scaled from it. The real sessions hold 96 to 239 units against the anchor's 100, and v1's likelihood passes grew faster than the spike count from 100 to 400 cells, so the estimate is a lower bound by up to about 1.4 at the largest sessions.

D-159 names the sessions and the settings but not the trials Route B reads. Two readings:

- A, as D-150's comparison read the toy: each session's undisturbed drift trials, the last 600 ms of the delay, split in two halves as v1 fitted Route B.
- B, the filter's fitting trials: A's trials and the fit half's recovery phases, from light off to the go cue.

| session | units | drift trials | spikes, A | fit half | recovery spikes |
|---|---|---|---|---|---|
| BAYLORGC50_2018_12_07 | 221 | 159 | 95,232 | 101 | 99,342 |
| BAYLORGC95_2019_12_19 | 157 | 57 | 53,171 | 37 | 53,239 |
| BAYLORGC50_2018_12_13 | 168 | 192 | 103,833 | 123 | 111,809 |
| BAYLORGC87_2019_09_13 | 239 | 172 | 154,497 | 94 | 126,544 |
| BAYLORGC4_2018_03_21 | 96 | 155 | 44,377 | 104 | 49,385 |
| BAYLORGC86_2019_08_01 | 181 | 145 | 114,288 | 84 | 118,493 |
| BAYLORGC86_2019_07_31 | 184 | 147 | 88,021 | 87 | 89,210 |
| BAYLORGC86_2019_07_25 | 196 | 128 | 74,376 | 88 | 86,670 |
| BAYLORGC95_2019_12_16 | 169 | 46 | 25,526 | 40 | 37,420 |
| BAYLORGC86_2019_07_26 | 162 | 93 | 55,293 | 64 | 64,408 |

| reading | spikes | one at a time (h) | three at a time (h) |
|---|---|---|---|
| A | 808,614 | 22.1 | 13.0 |
| B | 1,645,134 | 45.0 | 26.4 |

Either is over four hours, so the run is plugged in under the mains rule, under caffeinate, at most three fits at once, and spans a night. Aarushi chose reading A, the drift trials only, on 24 October (D-166).
