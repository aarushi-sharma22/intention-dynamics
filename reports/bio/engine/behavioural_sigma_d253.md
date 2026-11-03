# D-253, the engine at the behavioural sigma with the measured lapses

Exploratory, built by `scripts/bio/engine_behavioural_sigma_d253.py` at efd0f8c. The engine changed in two parameters, every session's read sigma times 0.453 and the comparator's measured lapses, Finkelstein's borrowed from Chen, so no hit is credited to sigma alone. Before is the read sigma with no lapse, with the same random numbers. Only the engine's runs change.

## Row 2, Inagaki at 0.3 mW, both start rules

Not independent of the sigma's calibration, which used Inagaki's undisturbed trials. Targets: 13.82% unperturbed, 20.62% at 0.3 mW, a change of 6.80% (4.27% to 9.37%).

| start rule | | light off | light on | change | gate | row | change read |
|---|---|---|---|---|---|---|---|
| posterior | before | 44.46% (43.66% to 45.16%) | 45.14% (44.26% to 46.04%) | 0.67% (0.24% to 1.26%) | fails | not a prediction | miss |
| posterior | after | 43.43% (42.96% to 43.88%) | 43.93% (43.35% to 44.55%) | 0.51% (0.21% to 0.93%) | fails | not a prediction | miss |
| stable points | before | 16.25% (12.23% to 19.88%) | 34.46% (28.44% to 40.60%) | 18.21% (12.68% to 24.10%) | holds | miss | miss |
| stable points | after | 14.87% (13.46% to 16.30%) | 28.61% (22.25% to 37.04%) | 13.74% (7.79% to 21.88%) | holds | miss | miss |

## Row 4, Chen's undisturbed error rate

Observed 17.79%, and the record's prediction from sigma 14.80%. Before, predicted 14.80% (11.39% to 18.57%), hit. After, 15.20% (14.04% to 16.60%), miss.

## Row 5's gate, Finkelstein's plain lick-left trials

Plain trials only. The score half stays unread whatever the gate does.

| | observed | early onset | late onset | gate |
|---|---|---|---|---|
| before | 15.69% | 33.42% (27.84% to 39.15%) | 28.20% (23.22% to 33.48%) | fails |
| after | 15.69% | 31.46% (26.17% to 37.51%) | 29.22% (25.42% to 33.62%) | fails |

## The inagaki_0.3 preset, by row 2's rule

| | light off | light on | change | gate | row | change read |
|---|---|---|---|---|---|---|
| before | 24.68% (23.34% to 26.01%) | 39.52% (38.01% to 41.04%) | 14.85% (12.83% to 16.87%) | fails | not a prediction | miss |
| after | 20.00% (18.76% to 21.24%) | 33.02% (31.57% to 34.48%) | 13.02% (11.11% to 14.94%) | fails | not a prediction | miss |

## The presets

| preset | before | after |
|---|---|---|
| chen_two_sided | refused | refused |
| chen_one_sided | refused | refused |
| inagaki_0.3 | light on 39.52%, light off 24.68% | light on 33.02%, light off 20.00% |
| inagaki_0.2 | refused | refused |
| finkelstein_presample | refused | refused |
| finkelstein_early | distractor 20.50%, no distractor 17.30% | distractor 17.10%, no distractor 16.00% |
| finkelstein_late | distractor 17.70%, no distractor 17.30% | distractor 16.35%, no distractor 16.00% |
| map2024_no_opsin | light on 14.85%, light off 14.85% | light on 2.65%, light off 2.65% |
| map2024_left | right instructed -0.207, left instructed -0.186 | right instructed -0.185, left instructed -0.166 |
| map2024_right | right instructed -0.666, left instructed -0.545 | right instructed -0.617, left instructed -0.480 |
| map2024_both | right instructed -1.077, left instructed -0.824 | right instructed -1.034, left instructed -0.727 |

000363's displacements 100 ms after light off, with the record's interval at that time computed here from D-206's run file.

| site and instructed side | recorded | before | after |
|---|---|---|---|
| left, right | -0.078 (-0.501 to +0.385) | -0.207, hit | -0.185, hit |
| left, left | -0.031 (-0.583 to +0.348) | -0.186, hit | -0.166, hit |
| right, right | -0.376 (-0.896 to +0.077) | -0.666, hit | -0.617, hit |
| right, left | -0.257 (-0.624 to +0.110) | -0.545, hit | -0.480, hit |
| both, right | -0.711 (-1.747 to -0.037) | -1.077, hit | -1.034, hit |
| both, left | -0.054 (-0.813 to +0.470) | -0.824, miss | -0.727, hit |
