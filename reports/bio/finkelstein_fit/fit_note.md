# The Finkelstein fit, the stages that read no outcome

Run at commit c6c35af from 2026-10-29T18:07:21Z to 2026-10-29T18:53:57Z, 47 minutes, by `scripts/bio/run_finkelstein_fit.py` under D-179, D-181, D-184, D-186, D-187, D-188, D-189, the list's SHA-256 `82f104a8d4e2` matching D-188. Every ALM session was read through the lock. The fit read the plain trials and the fit half's distractor trials, and no trial of the score half, which the runner checks before it writes the record. The held-out scoring function was not called. These are fits on the fit half and say nothing about the gate, which waits for the held-out score after the preregistration is tagged.

## Pooled

72 ALM sessions, 49 with a fit. The fitting trials are 1,994 plain drift trials and 4,168 fit-half distractor trials, 831 early Full, 1,032 early Mini, 1,364 late Full, 941 late Mini. The spline's range is -3.34 to 2.10, the 5th to 95th percentile, where v2's 1st to 99th would give -6.33 to 3.30 (D-181).

| form | parameters | fit log-likelihood | over neither, fit half, raw | evaluations | converged | depth ratio | gain at the delay's start and end | stable points | unstable points |
|---|---|---|---|---|---|---|---|---|---|
| neither | 11 | -8541805.8 | +0.0 | 408 | yes | 1.000 | 0.045, 0.045 | 1.720 | none |
| gate | 12 | -8541804.3 | +1.5 | 104 | yes | 1.000 | 0.147, 0.000 | 1.720 | none |
| depth | 12 | -8541793.4 | +12.4 | 156 | yes | 1.479 | 0.036, 0.036 | 1.739 | none |
| both | 13 | -8541791.1 | +14.7 | 112 | yes | 1.486 | 0.158, 0.000 | 1.736 | none |

The gain is in the rescaled units of the coordinate per second, on a Full pulse. A Mini pulse takes 0.333 to 0.500 of a Full one's push, by its session's measured power, set against the session's Full distractors in 11 sessions and against its instruction pulse in 23 (D-189). 15 sessions hold no Mini trial. The likelihoods are on the fit half, where every form was fitted, so a difference here is not a held-out margin.

## By session

Sessions without a fit: 23, sub-353936_ses-20170519 (too few trials), sub-353936_ses-20170612 (noise), sub-353938_ses-20170615 (too few trials), sub-353938_ses-20170618 (too few trials), sub-353938_ses-20170619 (too few trials), sub-353938_ses-20170621 (too few trials), sub-353938_ses-20170622 (too few trials), sub-353938_ses-20170626 (too few trials), sub-359855_ses-20161221 (too few trials), sub-359855_ses-20161222 (too few trials), sub-359856_ses-20170222 (too few trials), sub-359856_ses-20170301 (too few trials), sub-359856_ses-20170303 (too few trials), sub-365938_ses-20171017 (too few trials), sub-365938_ses-20171020 (too few trials), sub-365938_ses-20171021 (too few trials), sub-365938_ses-20171027 (too few trials), sub-365939_ses-20171019 (too few trials), sub-365939_ses-20171021 (too few trials), sub-365942_ses-20170708 (noise), sub-365942_ses-20170720 (too few trials), sub-365943_ses-20170712 (too few trials), sub-365943_ses-20170713 (too few trials). Flagged noise-unreliable, an intercept-to-slope ratio above 200 bins, and kept in the pooled fit: sub-353938_ses-20170617, sub-365939_ses-20171017, sub-365942_ses-20170711, sub-365942_ses-20170719.

| session | plain trials | training | drift trials | sigma | R | ratio | Mini share | fit half | early Full | early Mini | late Full | late Mini |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sub-353936_ses-20170608 | 226 | 98 | 128 | 0.646 | 0.2029 | 19.4 | 0.333 | 44 | 0 | 24 | 0 | 20 |
| sub-353936_ses-20170609 | 188 | 88 | 100 | 1.104 | 0.6308 | 20.7 | 0.333 | 29 | 0 | 14 | 0 | 15 |
| sub-353936_ses-20170610 | 113 | 48 | 65 | 0.722 | 0.5604 | 43.0 | none | 140 | 70 | 0 | 70 | 0 |
| sub-353936_ses-20170611 | 81 | 31 | 50 | 0.695 | 0.6362 | 52.7 | none | 142 | 70 | 0 | 72 | 0 |
| sub-353936_ses-20170617 | 95 | 38 | 57 | 2.144 | 2.1673 | 18.9 | none | 332 | 151 | 0 | 181 | 0 |
| sub-353936_ses-20170618 | 113 | 48 | 65 | 1.601 | 1.3453 | 21.0 | none | 145 | 72 | 0 | 73 | 0 |
| sub-353936_ses-20170619 | 97 | 41 | 56 | 1.370 | 2.5451 | 54.3 | 0.333 | 112 | 0 | 53 | 0 | 59 |
| sub-353938_ses-20170612 | 137 | 44 | 93 | 0.914 | 0.1398 | 6.7 | none | 75 | 31 | 0 | 44 | 0 |
| sub-353938_ses-20170614 | 59 | 26 | 33 | 1.354 | 0.6331 | 13.8 | 0.333 | 69 | 0 | 34 | 0 | 35 |
| sub-353938_ses-20170616 | 78 | 32 | 46 | 0.764 | 0.1026 | 7.0 | none | 90 | 43 | 0 | 47 | 0 |
| sub-353938_ses-20170617 | 77 | 32 | 45 | 0.231 | 0.4724 | 353.5 | none | 93 | 44 | 0 | 49 | 0 |
| sub-353938_ses-20170623 | 38 | 16 | 22 | 0.873 | 0.2927 | 15.4 | none | 54 | 29 | 0 | 25 | 0 |
| sub-353938_ses-20170624 | 100 | 44 | 56 | 0.726 | 0.1478 | 11.2 | none | 67 | 27 | 0 | 40 | 0 |
| sub-353938_ses-20170625 | 80 | 34 | 46 | 0.771 | 0.1379 | 9.3 | 0.333 | 48 | 0 | 27 | 0 | 21 |
| sub-353939_ses-20170112 | 45 | 21 | 24 | 0.621 | 1.0778 | 111.9 | 0.333 | 37 | 0 | 18 | 0 | 19 |
| sub-353939_ses-20170113 | 34 | 16 | 18 | 1.228 | 1.4748 | 39.1 | 0.333 | 37 | 0 | 22 | 0 | 15 |
| sub-353939_ses-20170114 | 80 | 34 | 46 | 0.347 | 0.1591 | 52.9 | 0.333 | 76 | 0 | 44 | 0 | 32 |
| sub-353939_ses-20170115 | 25 | 11 | 14 | 0.376 | 0.2232 | 63.0 | 0.333 | 25 | 0 | 12 | 0 | 13 |
| sub-353939_ses-20170116 | 60 | 27 | 33 | 0.682 | 0.1728 | 14.9 | 0.333 | 50 | 0 | 26 | 0 | 24 |
| sub-359855_ses-20161220 | 80 | 34 | 46 | 1.299 | 1.2095 | 28.7 | 0.333 | 76 | 0 | 39 | 0 | 37 |
| sub-359856_ses-20170218 | 56 | 24 | 32 | 2.297 | 1.9609 | 14.9 | 0.335 | 52 | 0 | 29 | 0 | 23 |
| sub-359856_ses-20170219 | 68 | 31 | 37 | 0.502 | 0.2074 | 32.9 | 0.335 | 71 | 0 | 42 | 0 | 29 |
| sub-359856_ses-20170220 | 66 | 27 | 39 | 0.560 | 0.3112 | 39.7 | 0.335 | 49 | 0 | 27 | 0 | 22 |
| sub-359856_ses-20170221 | 29 | 14 | 15 | 1.239 | 0.5145 | 13.4 | 0.333 | 39 | 0 | 25 | 0 | 14 |
| sub-359856_ses-20170223 | 26 | 13 | 13 | 0.333 | 0.3153 | 113.5 | 0.333 | 26 | 0 | 14 | 0 | 12 |
| sub-359856_ses-20170224 | 56 | 28 | 28 | 1.492 | 0.6180 | 11.1 | 0.333 | 58 | 0 | 35 | 0 | 23 |
| sub-359856_ses-20170227 | 62 | 30 | 32 | 1.505 | 0.3555 | 6.3 | 0.333 | 67 | 0 | 40 | 0 | 27 |
| sub-359856_ses-20170228 | 59 | 29 | 30 | 1.760 | 0.5695 | 7.4 | 0.333 | 54 | 0 | 28 | 0 | 26 |
| sub-359856_ses-20170302 | 34 | 17 | 17 | 0.987 | 0.1719 | 7.1 | 0.333 | 46 | 0 | 28 | 0 | 18 |
| sub-365938_ses-20171019 | 46 | 20 | 26 | 0.842 | 1.5219 | 85.8 | none | 66 | 32 | 0 | 34 | 0 |
| sub-365938_ses-20171024 | 111 | 39 | 72 | 1.720 | 5.3211 | 72.0 | none | 165 | 79 | 0 | 86 | 0 |
| sub-365938_ses-20171025 | 92 | 36 | 56 | 1.197 | 2.6571 | 74.2 | none | 138 | 67 | 0 | 71 | 0 |
| sub-365939_ses-20171017 | 68 | 25 | 43 | 0.541 | 2.2584 | 308.9 | none | 76 | 33 | 0 | 43 | 0 |
| sub-365939_ses-20171018 | 111 | 45 | 66 | 0.732 | 0.3493 | 26.1 | none | 94 | 44 | 0 | 50 | 0 |
| sub-365939_ses-20171020 | 60 | 23 | 37 | 3.819 | 0.7947 | 2.2 | none | 83 | 39 | 0 | 44 | 0 |
| sub-365942_ses-20170709 | 72 | 33 | 39 | 1.103 | 0.7206 | 23.7 | 0.333 | 96 | 0 | 50 | 0 | 46 |
| sub-365942_ses-20170710 | 99 | 48 | 51 | 1.107 | 0.4635 | 15.1 | 0.500 | 49 | 0 | 25 | 0 | 24 |
| sub-365942_ses-20170711 | 58 | 27 | 31 | 0.321 | 0.8423 | 326.5 | 0.500 | 122 | 0 | 38 | 42 | 42 |
| sub-365942_ses-20170712 | 41 | 20 | 21 | 0.650 | 0.4822 | 45.7 | 0.500 | 98 | 0 | 36 | 34 | 28 |
| sub-365942_ses-20170713 | 42 | 20 | 22 | 0.611 | 0.3539 | 38.0 | 0.500 | 121 | 0 | 37 | 46 | 38 |
| sub-365942_ses-20170714 | 48 | 24 | 24 | 0.407 | 0.4745 | 114.5 | 0.500 | 108 | 0 | 38 | 34 | 36 |
| sub-365942_ses-20170715 | 55 | 24 | 31 | 0.687 | 0.4950 | 41.9 | 0.500 | 133 | 0 | 38 | 53 | 42 |
| sub-365942_ses-20170717 | 80 | 36 | 44 | 1.277 | 0.7314 | 17.9 | 0.500 | 104 | 0 | 32 | 45 | 27 |
| sub-365942_ses-20170718 | 60 | 28 | 32 | 0.795 | 1.0863 | 68.7 | 0.500 | 115 | 0 | 36 | 47 | 32 |
| sub-365942_ses-20170719 | 53 | 24 | 29 | 0.530 | 1.7767 | 252.6 | 0.500 | 116 | 0 | 28 | 54 | 34 |
| sub-365943_ses-20170708 | 37 | 12 | 25 | 0.534 | 0.7520 | 105.6 | 0.333 | 55 | 0 | 28 | 0 | 27 |
| sub-365943_ses-20170711 | 36 | 13 | 23 | 1.025 | 2.7123 | 103.2 | 0.333 | 71 | 0 | 15 | 26 | 30 |
| sub-365943_ses-20170719 | 46 | 22 | 24 | 1.289 | 0.6422 | 15.5 | 0.333 | 115 | 0 | 38 | 39 | 38 |
| sub-365943_ses-20170720 | 24 | 12 | 12 | 0.542 | 0.3195 | 43.5 | 0.333 | 40 | 0 | 12 | 15 | 13 |

Steps that left the fit half's distractor trials, summed over the sessions with a fit: onset 2846, delay 66, decision 5 578, side or go cue 0.
