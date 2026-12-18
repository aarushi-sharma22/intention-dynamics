# Wait axes, Part 1, second version: depth at the last token of the prompt, gemma-2-2b-it

Status: 17 December 2026. Exploratory, on the read half. The rules are in
`docs/lm/2026-12-17_wait_axes_spec.md`, in the section on the second version, with gate 2 as ruled
in D-461 and the cut as ruled in D-463. All four gates pass, with the cut after layer 15. Tiers 3
and 4 pass and tier 2 does not: a push made at layer 15 is carried on to layer 23 and is not undone.

## Gates

| gate | bar | result |
|---|---|---|
| 1. accuracy with the cue in view | lower end at or above 0.90 | 0.961 (0.947 to 0.976), passes |
| 2. the answer on its own direction, copy task taken off | at least four layers in a row that end before layer 24 | 11 layers, 13 to 23, passes |
| 3. margin with the cut, the first layer from 13 to 20 that passes | lower end at or above 0.10 | 0.02 (-0.01 to 0.04) at 13, 0.15 (0.08 to 0.21) at 14, 0.20 (0.13 to 0.27) at 15, passes at 15 |
| 4. the reading at layer 23 under the cut at 15 | as in gate 2 | passes at all nine layers from 15 to 23 |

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

## The cut, the pushes and the removals

The cut was tried after layers 13, 14 and 15, in that order, and the first to pass was 15 (D-463
item 2). With the slot cut from the prompt after layer 15 the model is right in 70% of episodes. In
the copy task under the same cut it is right in 54%, a margin of 0.04 (0.02 to 0.06). The pushes
were made at layer 15 and read at every layer up to 23.

### Tier 2, whether the state returns after a push

| layer | share left of a push toward the other answer, median | of a push away, median | toward, on the other word's direction | gap between the two answers along the line between the words, in noise units at 15 |
|---|---|---|---|---|
| 15 | 1.00 | 1.00 | 1.00 | 4.59 |
| 16 | 0.95 | 0.95 | 0.95 | 3.74 |
| 17 | 0.77 | 0.76 | 0.77 | 3.01 |
| 18 | 0.78 | 0.78 | 0.78 | 2.83 |
| 19 | 0.78 | 0.78 | 0.78 | 2.65 |
| 20 | 0.75 | 0.75 | 0.76 | 2.79 |
| 21 | 0.77 | 0.77 | 0.77 | 2.85 |
| 22 | 0.81 | 0.81 | 0.84 | 2.82 |
| 23 | 0.85 | 0.86 | 0.88 | 2.96 |

| measure | value | bar |
|---|---|---|
| share left at 23 of a push of one noise unit toward the other answer, median of pairs | 0.85 (0.72 to 0.99) | upper end below 0.5 |
| the same for a push away | 0.86 (0.73 to 0.99) | upper end below 0.5 |
| gap between the answers kept from 15 to 23 | 0.60. The gap at 23 less half the gap at 15, in noise units: -0.04 to 1.37 | lower end above zero |
| verdict, by the median (D-459) | does not pass | |
| verdict, by the mean, beside | does not pass | |
| share of episodes that return, derived | 0.14 (0.04 to 0.23) toward, 0.13 (0.04 to 0.22) away | a perfect stable set gives 0.85 |

1. The two answers lie 4.28 (3.52 to 5.04) noise units
   apart on their own directions at layer 15, so a stable set could be seen here. A perfect one
   would leave a median of 0.05 to 0.08 of the push at layer 23, and this test finds a
   quarter left with power 0.92.
2. About 0.77 of a push is left from layer 17 on, and 0.85 at layer 23. The same holds on the other
   word's direction and for pushes away. The push is carried on and is not undone.
3. The gap between the two answers shrinks from 4.6 to about 3 noise units over the band without a
   push. That is a narrowing of the two states, not a return to them.

### Tier 3, whether the answer follows the push

| push in noise units | answers that follow it | after a random push of the same size | difference, by pair | passes |
|---|---|---|---|---|
| 0.25 | 0.33 | 0.30 | 0.03 (0.01 to 0.04) | no |
| 0.5 | 0.35 | 0.30 | 0.04 (0.02 to 0.06) | no |
| 1.0 | 0.41 | 0.30 | 0.10 (0.06 to 0.14) | no |
| 1.5 | 0.47 | 0.30 | 0.17 (0.11 to 0.23) | no |
| 2.0 | 0.53 | 0.30 | 0.22 (0.14 to 0.30) | yes |
| 3.0 | 0.63 | 0.30 | 0.33 (0.23 to 0.43) | yes |

The bar is a difference of at least 0.20 with its lower end above zero. It passes at 2 and 3 noise
units. Pushes away from the other answer leave it right more often, at 0.79 and 0.87 against 0.70.

### Tier 4, whether the answer needs the state

Setting both readings to the midpoint of the pair's two answers takes away 1.14 of the
margin, against 0.03 for a random move of the same size, a difference of
1.11 (0.68 to 1.54). It passes. Setting only the answer's reading to the level it has in other
pairs leaves 54% right, against 70% without it.

### Beside the tiers

Within a pair, the episodes that keep more of a push follow it by 0.05 (-0.08 to 0.17) more often
than those that keep less. This does not show that what is left decides the answer.

## Time

The reading took 4.5 minutes for 1,600 passes and the gates 0.2, on battery. The cut took 7.1
minutes for three layers, the pushes 26.1 and the judging 0.1, on mains. That is 38 minutes in all,
against under 1 hour estimated.

The numbers are in `part1_v2_band.json`, `part1_v2_cut.json` and `part1_v2.json`. The band is fixed
in `prereg/lm_wait_axes_part1_v2_band.json`, which was committed before any cut.
