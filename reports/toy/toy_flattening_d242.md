# D-242, the flattening test: the landscape read on decoded positions and on the ball's own

Built by `scripts/bio/toy_flattening_d242.py` at 659242c on the existing v2 twin records, the realistic toy's cached builds at f0c319d, Li setting, 22 standard-task twins a truth under variant A. Nothing here is a result about mice. Both fits are the shared fit on the recovery and undisturbed pairs at full weight, the ball's positions first put in the decode's units by the decode's rule. Depth is the rise of U, the negative integral of the drift, from a well to the hill, and the intervals are 95% over 1,000 resamples of twins.

| truth | positions | left well | hill | right well | depth, left | depth, right |
|---|---|---|---|---|---|---|
| two_wells | decoded | -0.865 | -0.051 | +0.910 | 1.339 (0.371 to 2.247) | 2.941 (1.382 to 3.935) |
| two_wells | true | -0.908 | -0.015 | +0.975 | 0.387 (0.356 to 0.656) | 0.386 (0.372 to 0.550) |
| slope_barrier | decoded | -0.728 | -0.429 | +0.988 | 0.069 (0.005 to 1.670) | 5.022 (4.419 to 5.874) |
| slope_barrier | true | -0.770 | -0.491 | +1.095 | 0.017 (0.001 to 0.057) | 1.145 (1.078 to 1.227) |
| cue_driven | decoded | -0.896 | -0.058 | +0.973 | 1.497 (0.242 to 2.683) | 2.768 (1.361 to 3.710) |
| cue_driven | true | -1.065 | +0.090 | +1.035 | 0.425 (0.286 to 0.530) | 0.379 (0.267 to 0.507) |
| single_well | decoded | +0.147 | +0.212 | +0.961 | 0.000 () | 0.177 () |
| single_well | true | no two wells with one hill between | | | | |
| line | decoded | -0.888 | -0.246 | +0.922 | 0.387 (0.009 to 1.096) | 2.422 (1.354 to 3.360) |
| line | true | no two wells with one hill between | | | | |

## Decoded less true, over resamples where both fits keep two wells

| truth | resamples | depth, left | depth, right | hill |
|---|---|---|---|---|
| two_wells | 732 | -0.156 to +1.802 | +0.913 to +3.447 | -0.191 to +0.005 |
| slope_barrier | 599 | -0.016 to +1.649 | +3.311 to +4.686 | -0.121 to +0.284 |
| cue_driven | 994 | -0.133 to +2.194 | +1.002 to +3.289 | -0.223 to +0.057 |
| line | 211 | +0.007 to +1.092 | +1.331 to +3.276 | -0.775 to +0.326 |

## The read sigma against the ball's, twin by twin

Each twin's read sigma over its ball's sigma in the decode's units, the median with the quartiles, and the median over the half of the twins with the lower and with the higher ball's sigma.

| truth | median read sigma | median ball's sigma | ratio | lower half | higher half |
|---|---|---|---|---|---|
| two_wells | 1.146 | 1.151 | 0.88 (0.56 to 1.01) | 0.59 | 0.94 |
| slope_barrier | 1.052 | 1.212 | 0.94 (0.87 to 1.01) | 0.93 | 0.97 |
| cue_driven | 1.036 | 1.076 | 0.86 (0.72 to 0.98) | 0.75 | 0.98 |
| single_well | 1.576 | 1.811 | 0.94 (0.82 to 1.00) | 0.97 | 0.83 |
| line | 1.276 | 1.439 | 0.89 (0.78 to 0.96) | 0.91 | 0.87 |

## The lifetime each implies

The median escape time between the wells, at the decoded positions' read sigma pooled over twins for both fits, with 95% intervals over 200 resamples of twins, and the true fit at the ball's own pooled sigma beside, both sigmas in the decode's units.

| truth | read sigma | ball's sigma | decoded fit (s) | true fit at the read sigma (s) | decoded over true | true fit at the ball's sigma (s) |
|---|---|---|---|---|---|---|
| two_wells | 1.595 | 1.600 | 2.3 (1.2 to 3.7) | 2.0 (1.7 to 2.2) | 0.64 to 2.01 | 2.0 |
| slope_barrier | 1.544 | 1.552 | 2.1 (1.6 to 4.4) | 2.0 (1.8 to 2.2) | 0.77 to 2.20 | 2.0 |
| cue_driven | 1.454 | 1.517 | 3.6 (1.5 to 6.2) | 2.7 (2.4 to 2.8) | 0.58 to 2.51 | 2.4 |
