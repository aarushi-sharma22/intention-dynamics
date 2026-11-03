# D-258's rows with the direct rows back in D-253's form

Exploratory, built by `scripts/bio/rows_pull_d261.py` at 1b12952. The last column runs the load list as it now stands, every direct row a pull toward the middle at the g of `pull_g_d261.md`. Beside it D-253's after, the reset-point rows read as raw positions, and the same rows read as shares of the undisturbed gap. Under D-253, 000363's direct rows were the constant force per site of D-206, fitted on the toy twins to those displacements, so the first column is not this form on 000363.

Row 2, Inagaki at 0.3 mW, is D-253's after as it ran, the same pull at the same g:

| start rule | light off | light on | change | gate | row | change read |
|---|---|---|---|---|---|---|
| posterior | 43.43% (42.96% to 43.88%) | 43.93% (43.35% to 44.55%) | 0.51% (0.21% to 0.93%) | fails | not a prediction | miss |
| stable points | 14.87% (13.46% to 16.30%) | 28.61% (22.25% to 37.04%) | 13.74% (7.79% to 21.88%) | holds | miss | miss |

## The presets

| preset | D-253's after | raw positions | shares | pull, D-261 |
|---|---|---|---|---|
| chen_two_sided | refused | light on 50.00%, light off 16.60% | light on 50.00%, light off 16.60% | light on 18.38%, light off 16.60% |
| chen_one_sided | refused | light on 35.95%, light off 16.60% | light on 41.02%, light off 16.60% | light on 23.97%, light off 16.60% |
| inagaki_0.3 | light on 33.02%, light off 20.00% | light on 50.00%, light off 20.00% | light on 50.00%, light off 20.00% | light on 33.02%, light off 20.00% |
| inagaki_0.2 | refused | light on 50.00%, light off 20.00% | light on 50.00%, light off 20.00% | light on 36.45%, light off 20.00% |
| finkelstein_presample | refused | refused | refused | refused |
| finkelstein_early | distractor 17.10%, no distractor 16.00% | distractor 17.10%, no distractor 16.00% | distractor 17.10%, no distractor 16.00% | distractor 17.10%, no distractor 16.00% |
| finkelstein_late | distractor 16.35%, no distractor 16.00% | distractor 16.35%, no distractor 16.00% | distractor 16.35%, no distractor 16.00% | distractor 16.35%, no distractor 16.00% |
| map2024_no_opsin | light on 2.65%, light off 2.65% | light on 2.65%, light off 2.65% | light on 2.65%, light off 2.65% | light on 2.65%, light off 2.65% |
| map2024_left | right instructed -0.185, left instructed -0.166 | right instructed -2.289, left instructed +0.647 | right instructed -0.845, left instructed +2.092 | right instructed -0.260, left instructed +0.259 |
| map2024_right | right instructed -0.617, left instructed -0.480 | right instructed -2.479, left instructed +0.457 | right instructed -0.877, left instructed +2.059 | right instructed +0.000, left instructed +0.000 |
| map2024_both | right instructed -1.034, left instructed -0.727 | right instructed -1.594, left instructed +1.342 | right instructed +2.177, left instructed +5.114 | right instructed -0.065, left instructed +0.062 |

000363's displacements 100 ms after light off against the record's interval at that time (D-253).

| site and instructed side | recorded | D-253's after | raw positions | shares | pull, D-261 |
|---|---|---|---|---|---|
| left, right | -0.078 (-0.501 to +0.385) | -0.185, hit | -2.289, miss | -0.845, miss | -0.260, hit |
| left, left | -0.031 (-0.583 to +0.348) | -0.166, hit | +0.647, miss | +2.092, miss | +0.259, hit |
| right, right | -0.376 (-0.896 to +0.077) | -0.617, hit | -2.479, miss | -0.877, hit | +0.000, hit |
| right, left | -0.257 (-0.624 to +0.110) | -0.480, hit | +0.457, miss | +2.059, miss | +0.000, hit |
| both, right | -0.711 (-1.747 to -0.037) | -1.034, hit | -1.594, hit | +2.177, miss | -0.065, hit |
| both, left | -0.054 (-0.813 to +0.470) | -0.727, hit | +1.342, miss | +5.114, miss | +0.062, hit |

Hits of 6: D-253's after 6, raw positions 1, shares 1, pull, D-261 6.
