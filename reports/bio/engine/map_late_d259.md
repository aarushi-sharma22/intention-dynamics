# D-259, steps 3 to 5 on 000363's late-light set

Built by `scripts/bio/map_late_d259.py` at dc4b8d6, on the fit half, positions only, no outcome of a silenced trial read and nothing scored. Intervals are 95% over 1,000 resamples of sessions. g is a phenomenological rate of the decoded collapse, read where the decode reads the silenced population (D-259).

## Step 3, the late light's profile

Over 2666 fit-half silenced trials, the light comes on 0.700 s after the delay's start, range 0.699 to 0.701, and stays on 0.500 s, range 0.500 to 0.500. The events hold no laser trace, so the ramp is 0, as the early light's row has it.

## Step 4, each site's pull, and step 5, SC043's

| group | condition | sessions | trials, right and left instructed | g per second | undisturbed sides under the light, right and left |
|---|---|---|---|---|---|
| model-based set | alm_both, 5.5 mW | 45 | 433 and 412 | 0.000 (0.000 to 0.366) | +0.359 and -0.538 |
| model-based set | alm_left, 5.5 mW | 46 | 472 and 431 | 0.000 (0.000 to 0.396) | +0.355 and -0.536 |
| model-based set | alm_right, 5.5 mW | 45 | 439 and 376 | 0.187 (0.000 to 1.070) | +0.359 and -0.538 |
| SC043 | alm_both, 5.5 mW | 2 | 24 and 12 | 0.029 (0.000 to 0.445) | +0.226 and -0.252 |
| SC043 | alm_left, 5.5 mW | 2 | 22 and 8 | 0.024 (0.000 to 0.516) | +0.226 and -0.252 |
| SC043 | alm_right, 5.5 mW | 2 | 19 and 17 | 0.000 (0.000 to 0.172) | +0.226 and -0.252 |

## The secondary, the reset-point form, read as D-260 reads it

| group | condition | reset point on the engine's coordinate | share of the gap, both, right and left instructed | rate g per second |
|---|---|---|---|---|
| model-based set | alm_both, 5.5 mW | -0.400 (-2.523 to +1.526) | +0.370, +0.444 and +0.310 | 4.36 (0.050 to 200.000) |
| model-based set | alm_left, 5.5 mW | -0.640 (-2.441 to +0.863) | +0.290, +0.398 and +0.155 | 9.82 (2.338 to 200.000) |
| model-based set | alm_right, 5.5 mW | -0.762 (-2.395 to +0.653) | +0.249, +0.287 and +0.221 | 25.54 (5.839 to 200.000) |
| SC043 | alm_both, 5.5 mW | -6.473 (-6.473 to +7.292) | -1.655, -0.627 and -3.636 | 62.44 (0.050 to 200.000) |
| SC043 | alm_left, 5.5 mW | -7.274 (-7.274 to +7.428) | -1.922, -1.210 and -4.144 | 200.00 (0.050 to 200.000) |
| SC043 | alm_right, 5.5 mW | +5.066 (-4.365 to +5.066) | +2.192, +3.438 and +1.006 | 2.29 (1.576 to 2.291) |

D-203's rule for SC043, that its fitted push spans zero: alm_both, 5.5 mW spans zero, alm_left, 5.5 mW spans zero, alm_right, 5.5 mW spans zero.
