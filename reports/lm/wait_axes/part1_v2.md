# Wait axes, Part 1, second version: depth at the last token of the prompt, gemma-2-2b-it

Status: 17 December 2026. Exploratory, on the read half. The rules are in
`docs/lm/2026-12-17_wait_axes_spec.md`, in the section on the second version, with gate 2 as ruled
in D-461. Gates 1 and 2 pass. The cut, the pushes and the removals have not run. They wait for mains
power (D-462).

## Gates

| gate | bar | result |
|---|---|---|
| 1. accuracy with the cue in view | lower end at or above 0.90 | 0.961 (0.947 to 0.976), passes |
| 2. the answer on its own direction, copy task taken off | at least four layers in a row that end before layer 24 | 11 layers, 13 to 23, passes |
| 3. margin with the cut at layer 13 | lower end at or above 0.10 | not run |
| 4. the reading at layer 23 under the cut | as in gate 2 | not run |

The model follows the copy instruction too, with 0.984 (0.970 to 0.997) correct.

## The answer at the last token

The score is the share of the 38 words of the other pairs that lie below the answer, less one half,
so it runs from -0.5 to 0.5. The line for all 26 layers is 0.19. Intervals are over the 20 pairs.

| layer | score, opposite less copy | change in noise units | bound | passes | score, opposite alone | score, copy alone | the two scores subtracted |
|---|---|---|---|---|---|---|---|
| 0 | -0.23 (-0.32 to -0.15) | -0.07 | 0.1 | no | -0.20 | -0.20 | 0.00 |
| 1 | -0.19 (-0.30 to -0.08) | -0.07 | 0.1 | no | -0.24 | -0.24 | 0.00 |
| 2 | -0.28 (-0.37 to -0.19) | -0.09 | 0.1 | no | -0.30 | -0.30 | -0.01 |
| 3 | -0.14 (-0.24 to -0.04) | -0.06 | 0.1 | no | -0.46 | -0.46 | 0.00 |
| 4 | -0.25 (-0.34 to -0.17) | -0.08 | 0.1 | no | -0.46 | -0.46 | 0.00 |
| 5 | -0.41 (-0.46 to -0.36) | -0.14 | 0.1 | no | -0.47 | -0.47 | 0.00 |
| 6 | -0.31 (-0.39 to -0.23) | -0.11 | 0.1 | no | -0.43 | -0.42 | 0.00 |
| 7 | -0.07 (-0.14 to 0.01) | -0.02 | 0.1 | no | -0.43 | -0.43 | 0.00 |
| 8 | -0.12 (-0.20 to -0.04) | -0.10 | 0.1 | no | -0.43 | -0.43 | 0.00 |
| 9 | 0.11 (0.01 to 0.21) | 0.14 | 0.2 | no | -0.43 | -0.44 | 0.00 |
| 10 | 0.17 (0.07 to 0.27) | 0.19 | 0.2 | no | -0.46 | -0.46 | 0.00 |
| 11 | 0.08 (-0.04 to 0.19) | 0.10 | 0.2 | no | -0.45 | -0.46 | 0.01 |
| 12 | 0.12 (0.01 to 0.24) | 0.19 | 0.3 | no | -0.34 | -0.41 | 0.06 |
| 13 | 0.28 (0.17 to 0.38) | 0.34 | 0.3 | yes | -0.33 | -0.43 | 0.10 |
| 14 | 0.47 (0.43 to 0.51) | 1.94 | 0.5 | yes | 0.33 | -0.45 | 0.78 |
| 15 | 0.48 (0.46 to 0.50) | 2.14 | 0.5 | yes | 0.27 | -0.46 | 0.73 |
| 16 | 0.50 (0.50 to 0.50) | 2.30 | 0.4 | yes | 0.47 | -0.44 | 0.91 |
| 17 | 0.50 (0.50 to 0.50) | 2.45 | 0.4 | yes | 0.49 | -0.46 | 0.95 |
| 18 | 0.50 (0.50 to 0.50) | 2.25 | 0.3 | yes | 0.50 | -0.32 | 0.82 |
| 19 | 0.50 (0.50 to 0.50) | 2.02 | 0.3 | yes | 0.50 | -0.12 | 0.62 |
| 20 | 0.50 (0.50 to 0.50) | 2.03 | 0.2 | yes | 0.50 | -0.20 | 0.70 |
| 21 | 0.50 (0.50 to 0.50) | 1.94 | 0.2 | yes | 0.50 | -0.19 | 0.69 |
| 22 | 0.50 (0.50 to 0.50) | 2.26 | 0.2 | yes | 0.50 | 0.14 | 0.36 |
| 23 | 0.50 (0.50 to 0.50) | 2.43 | 0.2 | yes | 0.50 | 0.25 | 0.25 |
| 24 | 0.50 (0.50 to 0.50) | 2.80 | 0.3 | yes | 0.50 | 0.15 | 0.35 |
| 25 | 0.50 (0.50 to 0.50) | 3.21 | 0.3 | yes | 0.50 | 0.23 | 0.27 |

1. From layer 14 on the answer stands far above the words of other pairs, by 1.9 to 2.5 noise units
   up to layer 23. From layer 18 on it lies above all of them in every pair.
2. Layer 13 passes narrowly. The change there is 0.34 noise units against a bound of 0.3, and the
   answer's score under the opposite instruction alone is still -0.33. Layer 14 is the first at
   which the answer stands out without the subtraction.
3. The rule makes layer 13 the first layer of the band, so the cut is made after it. Most of the
   answer appears one layer later. Gate 3 may therefore fail because the cut comes before the model
   has fetched the answer. The rule was written before the reading and stays as it is unless
   Aarushi rules otherwise.
4. The specification expected the answer to come late, from layer 18, as the rhyme did. It comes
   four to five layers earlier here.
5. Layers 24 and 25 pass as well and are left out, since the lens shows the next word there.

## Time

The reading took 4.5 minutes for 1,600 passes and the gates 0.2, on battery, against about 5
estimated.

The numbers are in `part1_v2_band.json`. The band is fixed in
`prereg/lm_wait_axes_part1_v2_band.json`, which was committed before any cut.
