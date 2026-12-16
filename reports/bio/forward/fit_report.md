# k and s fitted on the read halves, 16 December 2026

Run under D-442 item 3. The fit is on the whole spread curve through the wait (D-437), on
undisturbed read-half trials, with the trials that train the axis left out. Intervals are 95% over
animals, 1,000 resamples. The rules were committed at 64c2989 before any curve was fitted. The code
is `scripts/bio/forward_fit_data.py`. No held-out or silenced trial was opened. Kim 2017's trials are
the dark after a light that moved the bump, read from 1 s after the light ends.

## The fitted values

k is per second. Its line is the one D-442 adopted. Recovery is the share of twins, planted at the
dataset's own fitted k and s, that give both back within a factor of 1.5. The bar is 80%.

| dataset | k | line | clears | recovery | k under D-442 item 2 |
|---|---|---|---|---|---|
| DANDI 000363 | 2.64 (0.05 to 6.38) | 0.766 | yes | 69 of 100 | not readable at that size |
| Chen 2021 | 3.38 (1.47 to 6.10) | 1.042 | yes | 100 of 100 | read |
| Mussells Pires 2024, compass cells | 0.233 (0.099 to 1.021) | 0.061 | yes | 71 of 100 | not readable at that size |
| Mussells Pires 2024, goal cells | 0.121 (0.085 to 0.182) | 0.129 | no | 47 of 100 | not readable at that size |
| Kim 2017, bump shifting | 4.44, the top of the search | 0.084 | yes | 97 of 100 | passes as written, see below |

s is in option spacing per root second for the mouse and degrees per root second for the fly.

| dataset | s | s of the bars | fitted over the bars' | s given back by the twins |
|---|---|---|---|---|
| DANDI 000363 | 2.42 (1.99 to 3.96) | 0.893 | 2.71 | 100 of 100 |
| Chen 2021 | 1.12 (0.99 to 1.27) | 0.893 | 1.25 | 100 of 100 |
| Mussells Pires 2024, compass cells | 2.5 (2.1 to 5.3) | 26.9 | 0.09 | 86 of 100 |
| Mussells Pires 2024, goal cells | 2.1, the bottom of the search | 11.5 | 0.18 | 68 of 100 |
| Kim 2017, bump shifting | 12.5 (9.8 to 14.4) | 17.0 | 0.73 | 97 of 100 |

## Chen 2021 gives a k

1. The pull is 5.74 over the 1.7 s wait, with an interval of 2.51 to 10.37. The low end of k's
   interval is above the line.
2. The model follows the curve. The measured spread goes from 0.31 to 0.84 and the model's from 0.31
   to 0.87, with the small dip near the start in both. The misfit is 0.44 of the curve's own
   standard error.
3. The spec warned that k in Chen 2021 might not be told from zero, because the spread grows through
   the wait. In the model it grows because some trials cross to the other option while the rest are
   held.
4. The twins return k a little high, with a median of 3.76 for a planted 3.38.

## DANDI 000363 gives no k

The twins planted at its fitted values miss the bar, and the interval for k runs from below the line
to 6.38. The fitted s is 2.7 times the bars' s, outside the range that the adopted line covers. The
line at that s is 0.023 (0.019 to 0.023), which the fitted k clears, but the recovery decides. The
measured spread climbs almost straight, 0.80 to 1.60, where the model bends and ends at 1.40.

## The ring model does not describe the three fly recordings

The pass rule asks whether the fit can be trusted on data that obey the model. It does not ask
whether the recording obeys it. In the fly sets it does not, so none of their values of k or s
should be used as the fly's. The check below ran after the fits were seen and changes none of them.
The code is `scripts/bio/forward_fit_check.py`.

The spread of the angle across trials, in radians squared, in the first and the last fifth of the
wait:

| dataset | data, first | data, last | change in the data | model, first | model, last |
|---|---|---|---|---|---|
| Mussells Pires 2024, compass cells | 1.46 | 1.15 | -0.31 (-0.59 to 0.02) | 1.49 | 1.50 |
| Mussells Pires 2024, goal cells | 1.58 | 1.28 | -0.29 (-0.61 to -0.04) | 1.51 | 1.51 |
| Kim 2017, bump shifting | 0.81 | 1.88 | 1.07 (0.85 to 1.26) | 0.66 | 0.79 |

1. In both Mussells Pires sets the spread falls. The ring has no pull along the angle, so there its
   spread can only grow or stay. The fit answers by taking s to the bottom of the search. That s is
   not the fly's noise.
2. Part of the fall seems to come from which stretches last. Only 241 of 991 compass stretches and 110 of
   860 goal stretches run the whole wait. In those alone the change is -0.13 (-0.21 to -0.11) and
   -0.13 (-0.22 to 0.01).
3. In Kim 2017 the spread grows more than twofold, and the model at its fitted values misses most of
   that growth. The model gives the angle and the bump's amplitude the same noise. The angle needs a
   large s. The amplitude varies little, so with that s it needs a very strong pull. The search
   stops k at 4.44 per second, and s settles between the two.
4. With a wider search Kim 2017 goes to k of 54 per second and s of 39 degrees per root second. That
   is a return in 18 ms, shorter than the 90 ms between frames, so it cannot be timed. It follows
   from the shared noise and is not a measured return.
5. Kim 2017's recovery of 97 of 100 says little. Twins planted at the top of the search cannot be
   fitted above it, so nearly all of them land there.

The line at the fitted s, for the two sets outside the covered range, is 0.113 for the compass cells
and 2.03 for the goal cells. Neither changes an outcome.

## What this leaves

One dataset of the five, Chen 2021, gives a k that passes the rule and comes from a model that
follows the recording. Kim 2017 passes the rule as written. Claude's advice is to report it as not
readable, and that is for Aarushi to rule.

The fits are in `fit_data.json`, the check in `fit_check.json` and the recomputed lines in
`line_again.json`. The fits and their twins took 6.7 minutes on mains, the check 2.1 and the lines
1.1.
