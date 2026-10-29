# The Finkelstein toy twins on Chen's fitted store (D-183)

Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at a80de4a under D-183 (#202). The landscape is Chen's fitted store, the v2 fit at 650ea8e, its spline as fitted over its fitted range, -5.18 to 4.04, with stable points at -1.51 and 1.49 and the hill between them at -0.257. Each trial is held at its instructed side's stable point through the sample and runs from there, the ball reflecting at the range's ends, and its side is read at the hill. Each twin's true sigma is calibrated under D-178 so that its read sigma matches its session's. The first check is kept memory at the lick against the 78.6% floor, before anything else runs.

| twins | true sigma over the session's, median | read sigma over the session's | R reached over target | k - k_blur | kept memory | plausible |
|---|---|---|---|---|---|---|
| 49 | 1.68 | 1.014 | 0.975 | 0.140 | 75.7% | no |

Kept memory is 75.7%, below its floor even on Chen's store at Finkelstein's read sigma, so the sweep does not run, and the two datasets' read sigma stand side by side below (D-183).

From the calibration's own first step, where each twin's true sigma equals its session's read sigma, as #183 took it on Chen, kept memory on the store is 87.9% over 49 twins, while the toy's read sigma is then 0.619 of the session's at the median. Matching the session's read sigma takes a true sigma 1.68 times it, and that noise costs the memory. These come from the calibration's record, with no run of their own.

| dataset | twins | read sigma, median (middle half) | R, median | units recording, median |
|---|---|---|---|---|
| Finkelstein, ALM | 49 | 0.795 (0.611 to 1.277) | 0.570 | 59 |
| Chen, standard task | 58 | 1.038 (0.665 to 1.684) | 0.572 | 121 |
