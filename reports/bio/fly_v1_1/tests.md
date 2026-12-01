# Fly v1.1, the tests

Run by `scripts/bio/fly_v1_1_tests.py` at 763d67e after the presets at the same commit, by the spec's rules (`docs/bio/2026-12-01_engine_fly_v1_1_spec.md`, D-281, amended by D-282). The 60° group's signed outside was not read when this was written. The record is `reports/bio/fly_v1_1/tests.json`.

## Test A, the goal's moved shares

The jumps preset's goal with the goal changes, read by D-266's windows and bound with the row's read error and mask. The flies: 56% at sham onsets (48% to 63%) and 75% at the jumps (70% to 80%). v1's engine: 38% and 53%.

| stiffness | sham onsets | against the flies | jumps | against the flies |
|---|---|---|---|---|
| low | 49% (47% to 51%) | within | 60% (58% to 62%) | outside |
| middle | 47% (45% to 49%) | outside | 59% (57% to 61%) | outside |
| high | 45% (43% to 47%) | outside | 58% (56% to 60%) | outside |

At the middle stiffness the miss does not close. The sham rate lies 2 points below the flies' interval, and the moved share lies 11 points below the flies' interval.

## Test A's check, the whole-recording sigma

200 engine flies of 600 s each with no jump, read with the row's read error and random mask and by Measurement A's multi-lag line, against the flies' 12.47 (11.22 to 13.93). The check is not met at the middle stiffness.

| stiffness | median sigma | flies with a sigma | against the flies |
|---|---|---|---|
| low | 16.76 | 196 | outside |
| middle | 16.36 | 194 | outside |
| high | 16.03 | 192 | outside |

## The light on the goal, a consequence

The goal changes act under the light and after it. Beside v1's engine and the record:

| reading | v1 | v1.1 | measured |
|---|---|---|---|
| landing share, low stiffness | 0.71 (0.67 to 0.73) | 0.74 (0.69 to 0.80) | 0.69 (0.54 to 0.82) |
| landing share, high stiffness | 0.72 (0.69 to 0.73) | 0.75 (0.70 to 0.82) | 0.69 (0.54 to 0.82) |
| returns, low stiffness | 1.00 (1.00 to 1.00) | 0.66 (0.63 to 0.68) | 0.95 (0.93 to 0.97) |
| returns, high stiffness | 1.00 (1.00 to 1.00) | 0.64 (0.62 to 0.66) | 0.95 (0.93 to 0.97) |
| holds, low stiffness | 0.00 (0.00 to 0.00) | 0.08 (0.07 to 0.10) | 0.01 (0.00 to 0.03) |
| holds, high stiffness | 0.00 (0.00 to 0.00) | 0.08 (0.07 to 0.10) | 0.01 (0.00 to 0.03) |
| return rule at the antipode, low stiffness | 0.00 (0.00 to 0.00) | 0.51 (0.49 to 0.53) | 0.33 (0.21 to 0.45) |
| return rule at the antipode, high stiffness | 0.00 (0.00 to 0.00) | 0.50 (0.48 to 0.53) | 0.33 (0.21 to 0.45) |

## Test B, the two predictions

The signed outside at 148° from the edge, from the falloff row: 3.5°, with 0.0° to 26.9° across w's interval, 1.0° to 91.8°. The range is wide and a hit inside it weak. The engine's own signed outside, with its read and drift, is 3.2 (2.8 to 3.4) degrees. The flies' signed outside is read after this, in its own commit.

The unsigned outside, the engine's own under the falloff with its noise and mask: 4.8 (4.5 to 5.0) degrees, against the flies' 29.6 (16.7 to 82.6) degrees, read by D-274, a second reading. It lies outside the flies' interval.

## The presets whose rows did not move

Against v1's record at the tag engine-fly-v1: Kim 2017's bump shifting identical, three-site power identical, the control flies identical, Kim 2019's training identical, the jumps preset's compass identical.
