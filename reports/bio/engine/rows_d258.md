# D-258's rows, the direct channel as a pull toward the measured reset point

Exploratory, built by `scripts/bio/rows_d258.py` at 8814b38. Before is D-253's after, the pull toward zero at g 1.997. After, the pull toward Inagaki's reset point at 0.3 mW, -0.287, at its rate, 47.66 per second, both read from the fit half's positions, nothing fitted to a flip rate. Intervals are 95% over 1,000 resamples of sessions, each paired with one of the read's resampled pairs.

## Row 2, Inagaki at 0.3 mW

Not independent of the sigma's calibration. Targets 13.82% with no light, 20.62% at 0.3 mW, a change of 6.80%.

| start rule | | light off | light on | change | gate | row | change read |
|---|---|---|---|---|---|---|---|
| posterior | before | 43.43% (42.96% to 43.88%) | 43.93% (43.35% to 44.55%) | 0.51% (0.21% to 0.93%) | fails | not a prediction | miss |
| posterior | after | 43.43% (42.96% to 43.91%) | 50.06% (47.93% to 52.08%) | 6.64% (4.51% to 8.82%) | fails | not a prediction | hit |
| stable points | before | 14.87% (13.46% to 16.30%) | 28.61% (22.25% to 37.04%) | 13.74% (7.79% to 21.88%) | holds | miss | miss |
| stable points | after | 14.87% (13.53% to 16.48%) | 50.10% (49.00% to 50.89%) | 35.23% (33.25% to 36.86%) | holds | miss | miss |

## The presets

| preset | before | after |
|---|---|---|
| chen_two_sided | refused | light on 50.00%, light off 16.60% |
| chen_one_sided | refused | light on 35.95%, light off 16.60% |
| inagaki_0.3 | light on 33.02%, light off 20.00% | light on 50.00%, light off 20.00% |
| inagaki_0.2 | refused | light on 50.00%, light off 20.00% |
| finkelstein_presample | refused | refused |
| finkelstein_early | distractor 17.10%, no distractor 16.00% | distractor 17.10%, no distractor 16.00% |
| finkelstein_late | distractor 16.35%, no distractor 16.00% | distractor 16.35%, no distractor 16.00% |
| map2024_no_opsin | light on 2.65%, light off 2.65% | light on 2.65%, light off 2.65% |
| map2024_left | right instructed -0.185, left instructed -0.166 | right instructed -2.289, left instructed +0.647 |
| map2024_right | right instructed -0.617, left instructed -0.480 | right instructed -2.479, left instructed +0.457 |
| map2024_both | right instructed -1.034, left instructed -0.727 | right instructed -1.594, left instructed +1.342 |

000363's displacements 100 ms after light off against the record's interval at that time (D-253).

| site and instructed side | recorded | before | after |
|---|---|---|---|
| left, right | -0.078 (-0.501 to +0.385) | -0.185, hit | -2.289, miss |
| left, left | -0.031 (-0.583 to +0.348) | -0.166, hit | +0.647, miss |
| right, right | -0.376 (-0.896 to +0.077) | -0.617, hit | -2.479, miss |
| right, left | -0.257 (-0.624 to +0.110) | -0.480, hit | +0.457, miss |
| both, right | -0.711 (-1.747 to -0.037) | -1.034, hit | -1.594, hit |
| both, left | -0.054 (-0.813 to +0.470) | -0.727, hit | +1.342, miss |
