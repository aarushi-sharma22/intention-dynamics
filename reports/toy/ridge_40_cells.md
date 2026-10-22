# The toy at 40 cells under the real fit's instrument

Run at commit 0891163 by `scripts/bio/run_toy_ridge_40.py`, after the Inagaki scoring, as section 10 of the preregistration states it (Amendment 1, item 17, #132), with Amendment 2's blur check on the same sessions. The sessions are the small grid's two_wells and single_well sessions, grid seed 0, at 40 cells. Each is fitted with A-plus with the light off at the end of the ramp, on the tuned decode rescaled so the training trials end at +1 and -1, with the multi-lag noise, as the real fit is.

- two_wells: a ridge inside the binned range in 1 of 8 fitted sessions, k / k_blur from 0.941 to 1.04, median 0.992, 1 failed.
- single_well: a ridge inside the binned range in 0 of 8 fitted sessions, k / k_blur from 0.931 to 1.03, median 1.01, 1 failed.

| landscape | trials | sigma | ridge inside the data | R | Var(z) | k_blur | k | k / k_blur | stable |
|---|---|---|---|---|---|---|---|---|---|
| two_wells | 200 | 0.15 | no | 0.502 | 1.09 | 9.25 | 8.75 | 0.946 | -0.33 |
| two_wells | 200 | 0.3 | failed: filter | | | | | | |
| two_wells | 200 | 0.5 | yes | 0.275 | 1.02 | 5.37 | 5.49 | 1.02 | -0.94, 0.93 |
| two_wells | 400 | 0.15 | no | 0.662 | 1.31 | 10.1 | 9.66 | 0.96 | -0.60 |
| two_wells | 400 | 0.3 | no | 0.314 | 1 | 6.26 | 6.06 | 0.968 | 0.70 |
| two_wells | 400 | 0.5 | no | 0.365 | 1.17 | 6.26 | 6.48 | 1.04 | -0.85 |
| two_wells | 800 | 0.15 | no | 0.956 | 1.93 | 9.91 | 10.2 | 1.03 | -0.56 |
| two_wells | 800 | 0.3 | no | 0.688 | 1.58 | 8.7 | 8.18 | 0.941 | 0.94 |
| two_wells | 800 | 0.5 | no | 0.902 | 1.75 | 10.3 | 10.5 | 1.02 | 0.66 |
| single_well | 200 | 0.15 | failed: filter | | | | | | |
| single_well | 200 | 0.3 | no | 2.23 | 3 | 14.9 | 14.7 | 0.99 | 0.23 |
| single_well | 200 | 0.5 | no | 12.5 | 13.9 | 17.9 | 16.7 | 0.931 | -0.92 |
| single_well | 400 | 0.15 | no | 7.51 | 8.21 | 18.3 | 18.7 | 1.02 | -0.00 |
| single_well | 400 | 0.3 | no | 5.53 | 6.62 | 16.7 | 16.4 | 0.982 | 0.35 |
| single_well | 400 | 0.5 | no | 2 | 3.58 | 11.2 | 11.5 | 1.03 | -0.40 |
| single_well | 800 | 0.15 | no | 3.31 | 4.35 | 15.2 | 15.3 | 1.01 | -0.01 |
| single_well | 800 | 0.3 | no | 1.32 | 2.32 | 11.4 | 11.7 | 1.03 | 0.15 |
| single_well | 800 | 0.5 | no | 0.499 | 1.52 | 6.56 | 6.77 | 1.03 | 0.39 |
