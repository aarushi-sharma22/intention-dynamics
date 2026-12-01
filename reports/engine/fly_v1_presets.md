# The engine's presets, fly v1.1

Built by `scripts/bio/engine_fly_presets.py` at a0e90e0 in 109 s, each preset run by `intention.bio.engine` on its rows of `docs/bio/engine_parameters.md` and read by its scout's own rule, 1,000 runs a trial or a light's distance repeated. Every preset is a reproduction of a scout's reading, not a prediction, and the engine's intervals are over resampled runs. The record is `reports/engine/fly_v1_presets.json`.

## Mussells Pires 2024, a 30 s light on the goal at sites A and B

Channel direct. Source D-266, `reports/bio/mussellspires2024_scout/step4.json`, 4c. Run at the rows of D-276: the valley with no rim within 180° and the light's strength solved on the landing read at D-266's time. The landing share reproduces by construction. In v1.1 the goal changes act under the light and after it, so the landing and the return are a consequence of them, reported beside v1's in `reports/bio/fly_v1_1/tests.md` and not a test (D-281).

| reading | engine | measured |
|---|---|---|
| landing share | low 0.74 (0.69 to 0.80), high 0.75 (0.70 to 0.82) | 0.69 (0.54 to 0.82) |
| returns | low 0.66 (0.63 to 0.68), high 0.64 (0.62 to 0.66) | 0.95 (0.93 to 0.97) |
| holds | low 0.08 (0.07 to 0.10), high 0.08 (0.07 to 0.10) | 0.01 (0.00 to 0.03) |
| return rule at the antipode | low 0.51 (0.49 to 0.53), high 0.50 (0.48 to 0.53) | 0.33 (0.21 to 0.45) |

## Mussells Pires 2024, bar jumps of 90° either way, compass and goal

Channel input. Source D-266, D-267, `step4.json` and `step4_epg_fourier.json`, 4d. Open loop, each jump 1.99 s, read by D-266's windows and bound with the read error and the mask, as the read check confirms. The compass's median movement reproduces by construction. In v1.1 the goal carries the measured goal changes, and whether its moved shares at the jumps and at sham onsets come within the flies' intervals is Test A (D-281), reported in `reports/bio/fly_v1_1/tests.md`.

| reading | engine | measured |
|---|---|---|
| compass, moved | 0.98 (0.98 to 0.99) | 0.91 |
| compass, moved at sham onsets | 0.45 (0.43 to 0.47) | 0.54 |
| compass, movement in the jump's direction, median | 63.2 (62.0 to 64.3) | 61.8 |
| goal, moved | 0.59 (0.57 to 0.61) | 0.75 |
| goal, moved at sham onsets | 0.47 (0.45 to 0.49) | 0.56 |
| goal, movement in the jump's direction, median | 11.0 (10.2 to 11.6) | 10.9 |

The read check: compass read error 12.1° against the row's 12.1°, unreadable 0.06 against 0.06, goal read error 7.0° against the row's 7.0°, unreadable 0.34 against 0.34.

## Kim 2017, bump shifting at setting 35, by distance

Channel direct. Source D-273, `reports/bio/kim2017_scout/step4.json`, 4b. Each cell's strength was solved on this reading, a reproduction by construction.

| reading | engine | measured |
|---|---|---|
| at the site, 45 to 90 | 0.55 (0.52 to 0.58) | 0.58 (0.48 to 0.70) |
| at the site, 90 to 135 | 0.76 (0.73 to 0.78) | 0.76 (0.61 to 0.88) |
| at the site, 135 to 180 | 0.88 (0.85 to 0.90) | 0.89 (0.73 to 1.00) |

## Kim 2017, three-site power by setting and distance, and the share against time

Channel direct. Source D-273, `step4.json`, 4b and 4c. Each setting and distance's strength was solved on this reading. The settings pooled and the share against time, from the engine's own landings, are the engine's own.

| reading | engine | measured |
|---|---|---|
| at the site, 45 to 90, setting 10 and above | 0.88 (0.75 to 0.97) | 0.86 (0.77 to 1.00) |
| at the site, 45 to 90, setting 7.8 to below 10 | 0.89 (0.85 to 0.94) | 0.84 (0.73 to 0.93) |
| at the site, 45 to 90, setting below 7.8 | 0.95 (0.92 to 0.97) | 0.90 (0.78 to 0.96) |
| at the site, 90 to 135, setting 10 and above | 0.99 (0.98 to 1.00) | 0.99 (0.97 to 1.00) |
| at the site, 90 to 135, setting 7.8 to below 10 | 0.91 (0.87 to 0.95) | 0.92 (0.82 to 0.97) |
| at the site, 90 to 135, setting below 7.8 | 0.87 (0.82 to 0.91) | 0.90 (0.76 to 1.00) |
| at the site, 135 to 180, setting 10 and above | 0.98 (0.97 to 0.99) | 0.98 (0.95 to 1.00) |
| at the site, 135 to 180, setting 7.8 to below 10 | 0.98 (0.96 to 0.99) | 0.99 (0.95 to 1.00) |
| at the site, 135 to 180, setting below 7.8 | 0.81 (0.76 to 0.86) | 0.85 (0.47 to 0.97) |
| at the site, 45 to 90, settings pooled | 0.93 (0.90 to 0.95) | 0.88 (0.79 to 0.94) |
| at the site, 90 to 135, settings pooled | 0.94 (0.92 to 0.95) | 0.95 (0.89 to 0.99) |
| at the site, 135 to 180, settings pooled | 0.95 (0.94 to 0.96) | 0.96 (0.94 to 0.99) |
| mean share, 90 to 135, 0 s after the first clean volume | 0.90 (0.90 to 0.91) | 0.95 |
| mean share, 90 to 135, 1 s after the first clean volume | 0.78 (0.76 to 0.79) | 0.76 |
| mean share, 90 to 135, 3 s after the first clean volume | 0.55 (0.54 to 0.57) | 0.64 |
| mean share, 90 to 135, 4 s after the first clean volume | 0.50 (0.48 to 0.52) | 0.40 |
| mean share, 135 to 180, 0 s after the first clean volume | 0.90 (0.90 to 0.91) | 0.97 |
| mean share, 135 to 180, 1 s after the first clean volume | 0.84 (0.82 to 0.85) | 0.77 |
| mean share, 135 to 180, 3 s after the first clean volume | 0.67 (0.65 to 0.69) | 0.64 |
| mean share, 135 to 180, 4 s after the first clean volume | 0.62 (0.59 to 0.63) | 0.49 |

## Kim 2017, the control flies' light, by distance

Channel direct. Source D-273, `step4.json`, 4b. The control flies' light pulls nothing, by rule, and the shares are the drift's.

| reading | engine | measured |
|---|---|---|
| at the site, 45 to 90 | 0.00 (0.00 to 0.00) | 0.03 (0.00 to 0.10) |
| at the site, 90 to 135 | 0.00 (0.00 to 0.00) | 0.01 (0.00 to 0.05) |
| at the site, 135 to 180 | 0.00 (0.00 to 0.00) | 0.03 (0.00 to 0.08) |

## Kim 2019, partial mapping over a 60° span, inside and outside

Channel training. Source D-274, `reports/bio/kim2019_scout/step4.json`, 4e. The inside shift is set to the measured change by construction. Outside the span the offset falls off by the row fitted on the two 180° groups, the outside probes at ±178°, 148° from the edge, where the flies' sat. The outside, signed and absolute, is Test B's prediction across groups (D-281, D-282), reported in `reports/bio/fly_v1_1/tests.md`.

| reading | engine | measured |
|---|---|---|
| absolute change inside the span, degrees | 82.3 (82.0 to 82.6) | 82.3 (16.7 to 88.2) |
| absolute change outside the span, degrees | 4.8 (4.5 to 5.0) | 29.6 (16.7 to 82.6) |
| change outside the span signed along the inside shift, degrees | 3.2 (2.8 to 3.4) | read after the prediction, Test B |

## Kim 2019, training on one bar and in a natural scene

Channel training. Source D-274, `reports/bio/kim2019_scout/step4.json`, 4c and 4d. The trained share is set by its row, a reproduction by construction. The attempted shift is the record's median absolute actual shift over its median share, the flies having been shifted both ways.

| reading | engine | measured |
|---|---|---|
| one bar, share after | 0.84 (0.84 to 0.84) | 0.84 (0.40 to 1.17) |
| one bar, share 195 s | 0.85 (0.85 to 0.86) | 0.86 (0.42 to 1.89) |
| natural scene, share after | 0.89 (0.89 to 0.89) | 0.89 (0.06 to 1.70) |
| natural scene, share 195 s | 0.79 (0.79 to 0.80) | 0.79 (0.44 to 1.17) |

## Mussells Pires 2024, the light on the goal at the rows before D-276

Channel direct. Source D-266, D-276. The miss that set D-276, kept: at the width of 86°, site A's landing 9° inside the rim, the goal's noise carries the bump over it within the 30 s light and the light drags it to the site, where it stays, and the equilibrium formula reads the landing at equilibrium and not at D-266's frame.

| reading | engine | measured |
|---|---|---|
| landing share | low 0.94 (0.88 to 0.97), high 0.95 (0.89 to 0.98) | 0.69 (0.54 to 0.82) |
| returns | low 0.62 (0.59 to 0.64), high 0.61 (0.58 to 0.63) | 0.95 (0.93 to 0.97) |
| holds | low 0.10 (0.09 to 0.11), high 0.10 (0.09 to 0.12) | 0.01 (0.00 to 0.03) |
| return rule at the antipode | low 0.59 (0.57 to 0.62), high 0.59 (0.57 to 0.61) | 0.33 (0.21 to 0.45) |
