# Stage 2: Inagaki's endpoint split and recovery time, reproduced

Draft for Aarushi. This is pre-lock reproduction (D-105, #120): it uses Inagaki et al.'s own data and settings, fits no landscape and predicts no outcome. The held-out lock of `prereg/bio_phase1.md` section 5 is still not implemented. Settings and choices are in `scripts/bio/reproduce_inagaki.py`, and the source is bioRxiv 10.1101/203448 v3, Methods. Built at 33f9fe6.

## Sessions

| Session | Units | Trials, codes 1 to 4 | Kept, every unit covers | Direction trials | Projected correct, right / left | Silenced codes |
|---|---|---|---|---|---|---|
| HI124_020617 | 23 | 426 | 202 | 29 | 63 / 55 | 2, 3 |
| HI124_020717 | 23 | 312 | 261 | 40 | 79 / 81 | 2, 3 |
| HI124_020817 | 16 | 404 | 281 | 43 | 87 / 84 | 2, 3, 4 |
| HI124_020917 | 24 | 303 | 202 | 31 | 73 / 52 | 2, 3, 4 |
| HI125_022817 | 39 | 488 | 267 | 38 | 77 / 74 | 2, 3, 4 |
| HI125_030117 | 25 | 436 | 324 | 43 | 85 / 88 | 2, 3, 4 |
| HI125_030217 | 37 | 460 | 336 | 45 | 82 / 96 | 2, 3, 4 |
| HI125_030317 | 36 | 459 | 362 | 46 | 99 / 85 | 2, 3, 4 |
| HI126_032117 | 35 | 353 | 323 | 43 | 98 / 73 | 2, 3, 4 |
| HI127_031317 | 31 | 378 | 237 | 29 | 66 / 52 | 2, 3, 4 |
| HI127_031417 | 21 | 360 | 317 | 40 | 81 / 80 | 2, 3, 4 |
| HI127_031517 | 36 | 426 | 421 | 52 | 112 / 97 | 2, 3, 4 |
| HI127_031617 | 37 | 272 | 247 | 31 | 68 / 58 | 2, 3, 4 |
| HI129_040417 | 56 | 352 | 183 | 22 | 43 / 47 | 2, 3, 4 |
| HI129_040517 | 59 | 412 | 276 | 33 | 62 / 68 | 2, 3, 4 |
| HI129_040617 | 57 | 302 | 299 | 33 | 68 / 63 | 2, 3, 4 |
| HI129_040717 | 87 | 255 | 250 | 32 | 57 / 71 | 2, 3, 4 |
| HI130_050817 | 43 | 349 | 294 | 30 | 50 / 68 | 2, 3, 4 |
| HI130_050917 | 37 | 321 | 203 | 21 | 41 / 44 | 2, 3, 4 |
| HI130_051217 | 33 | 519 | 23 | 3 | 6 / 5 | 2, 3, 4 |

## The endpoint split

Endpoints are the normalised projection in the last window before the go cue, with each session's right median at 1 and left median at 0, for the unperturbed trials not used to build the direction. Values outside -0.5 to 1.5 are counted in the end bins. The share of correct trials' endpoints between 0.25 and 0.75 is 0.207.

| Endpoint bin | Correct, right | Correct, left | Incorrect, licked right | Incorrect, licked left |
|---|---|---|---|---|
| -0.5 to -0.4 | 4 | 105 | 2 | 13 |
| -0.4 to -0.3 | 4 | 73 | 2 | 11 |
| -0.3 to -0.2 | 4 | 114 | 2 | 11 |
| -0.2 to -0.1 | 14 | 173 | 2 | 8 |
| -0.1 to -0.0 | 16 | 201 | 4 | 11 |
| -0.0 to 0.1 | 20 | 171 | 9 | 10 |
| 0.1 to 0.2 | 20 | 118 | 17 | 19 |
| 0.2 to 0.3 | 28 | 97 | 11 | 20 |
| 0.3 to 0.4 | 37 | 59 | 14 | 15 |
| 0.4 to 0.5 | 48 | 68 | 20 | 28 |
| 0.5 to 0.6 | 71 | 37 | 19 | 10 |
| 0.6 to 0.7 | 88 | 31 | 21 | 11 |
| 0.7 to 0.8 | 102 | 29 | 18 | 12 |
| 0.8 to 0.9 | 108 | 20 | 7 | 5 |
| 0.9 to 1.0 | 129 | 13 | 15 | 3 |
| 1.0 to 1.1 | 155 | 10 | 19 | 8 |
| 1.1 to 1.2 | 127 | 4 | 11 | 5 |
| 1.2 to 1.3 | 130 | 7 | 6 | 4 |
| 1.3 to 1.4 | 89 | 1 | 12 | 3 |
| 1.4 to 1.5 | 203 | 10 | 33 | 4 |

## Recovery time

Selectivity is the mean normalised projection of instructed-right minus instructed-left trials. Recovery is the centre of the first window starting at or after the end of full power, 1.4 s before the go cue, whose silenced selectivity reaches 80% of the unperturbed trials' selectivity at the same time, measured from the end of full power. A session with no such window by the go cue has not recovered. The s.e.m. is from 1,000 bootstrap resamples of sessions. The paper reports 784 ± 259 ms (mean ± s.e.m.).

| Power (mW) | Sessions | Recovered | Mean (ms) | s.e.m. (ms) |
|---|---|---|---|---|
| 0.1 | 19 | 17 | 261 | 49 |
| 0.2 | 19 | 18 | 453 | 65 |
| 0.3 | 18 | 17 | 573 | 92 |

Each session's recovery averaged over its powers: 408 ± 47 ms over 20 sessions.
