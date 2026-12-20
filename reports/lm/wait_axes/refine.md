# The refinement check on Part 1: does each layer add to the position the slot holds

Status: run on 20 December 2026 under D-494 item 3 and D-495, on the read half only. The spec, the
code and its test were committed at c2c2681 before the run. The rules are in
`docs/lm/2026-12-20_refinement_spec.md` and the numbers in `refine.json` beside this file. The
held-out half was not opened.

Under D-496 the declared reading is recorded with the next pair's plane beside it as its control.
The control shows that the declared measure is not specific to the plan from layer 18 on. The
reading with the midpoint taken out is description and decides nothing. No sentence about refinement
goes into the paper from this check until its numbers are reviewed.

## The check before the cosines

The run repeats two arms of Part 1's second version. Their lens readings correlate with the stored
ones at 0.9993 or more at every layer, for both words and in both arms, against a bar of 0.999. So
the cosines were computed.

## The declared reading

The cosine is between what a layer adds at the slot and the position it inherits, both on the plane
of the pair's two lens vectors. It is the median over a pair's 40 episodes, then the mean over the
20 pairs with the 95% t interval. Above zero the layer strengthens the position and below zero it
takes a restoring step.

| arm | strengthens | restoring | neither |
|---|---|---|---|
| no push | 6 layers | 1, layer 23 | 1, layer 17 |
| toward 2 | 6 layers | 1, layer 23 | 1, layer 17 |
| away 2 | 6 layers | 2, layers 17 and 23 | 0 |

By the declared reading layers 16, 18, 19, 20, 21 and 22 strengthen the position in every arm.

### No push

| layer | declared cosine | reading | pairs above zero | on the next pair's plane | with the midpoint taken out |
|---|---|---|---|---|---|
| 16 | 0.34 (0.09 to 0.59) | strengthens | 16 of 20 | 0.18 (-0.09 to 0.44) | -0.11 (-0.42 to 0.20) |
| 17 | -0.20 (-0.48 to 0.07) | neither | 6 of 20 | 0.20 (-0.06 to 0.47) | -0.81 (-0.90 to -0.73) |
| 18 | 0.64 (0.46 to 0.82) | strengthens | 18 of 20 | 0.73 (0.55 to 0.91) | -0.41 (-0.61 to -0.22) |
| 19 | 0.43 (0.16 to 0.70) | strengthens | 16 of 20 | 0.31 (0.04 to 0.58) | -0.38 (-0.51 to -0.25) |
| 20 | 0.76 (0.63 to 0.88) | strengthens | 19 of 20 | 0.81 (0.74 to 0.89) | -0.23 (-0.45 to -0.02) |
| 21 | 0.94 (0.90 to 0.98) | strengthens | 20 of 20 | 0.92 (0.86 to 0.98) | 0.16 (-0.05 to 0.38) |
| 22 | 0.96 (0.94 to 0.98) | strengthens | 20 of 20 | 0.96 (0.93 to 0.98) | -0.04 (-0.24 to 0.17) |
| 23 | -0.39 (-0.68 to -0.09) | restoring | 7 of 20 | -0.49 (-0.76 to -0.22) | 0.28 (0.14 to 0.42) |

### A push of 2 units toward the other word

| layer | declared cosine | reading | pairs above zero | on the next pair's plane | with the midpoint taken out | for the push alone |
|---|---|---|---|---|---|---|
| 16 | 0.38 (0.12 to 0.64) | strengthens | 16 of 20 | 0.18 (-0.10 to 0.45) | -0.11 (-0.34 to 0.12) | 0.40 (0.03 to 0.77) |
| 17 | -0.16 (-0.44 to 0.11) | neither | 7 of 20 | 0.20 (-0.06 to 0.47) | -0.75 (-0.83 to -0.66) | -0.99 (-1.00 to -0.99) |
| 18 | 0.69 (0.53 to 0.86) | strengthens | 18 of 20 | 0.73 (0.56 to 0.90) | -0.27 (-0.46 to -0.07) | -0.65 (-0.91 to -0.39) |
| 19 | 0.43 (0.17 to 0.70) | strengthens | 16 of 20 | 0.30 (0.04 to 0.57) | -0.24 (-0.37 to -0.11) | -0.66 (-0.86 to -0.47) |
| 20 | 0.77 (0.65 to 0.89) | strengthens | 19 of 20 | 0.81 (0.74 to 0.89) | -0.33 (-0.54 to -0.13) | -0.74 (-0.96 to -0.53) |
| 21 | 0.94 (0.91 to 0.98) | strengthens | 20 of 20 | 0.92 (0.86 to 0.98) | 0.09 (-0.12 to 0.30) | 0.39 (0.16 to 0.62) |
| 22 | 0.96 (0.94 to 0.98) | strengthens | 20 of 20 | 0.96 (0.93 to 0.98) | -0.10 (-0.32 to 0.13) | 0.85 (0.76 to 0.94) |
| 23 | -0.38 (-0.67 to -0.09) | restoring | 6 of 20 | -0.48 (-0.75 to -0.21) | 0.19 (0.01 to 0.38) | 0.81 (0.69 to 0.93) |

### A push of 2 units away from it

| layer | declared cosine | reading | pairs above zero | on the next pair's plane | with the midpoint taken out | for the push alone |
|---|---|---|---|---|---|---|
| 16 | 0.30 (0.08 to 0.52) | strengthens | 15 of 20 | 0.17 (-0.09 to 0.43) | 0.10 (-0.24 to 0.45) | 0.30 (-0.09 to 0.69) |
| 17 | -0.36 (-0.59 to -0.13) | restoring | 6 of 20 | 0.19 (-0.07 to 0.45) | -0.94 (-0.97 to -0.92) | -0.99 (-1.00 to -0.99) |
| 18 | 0.57 (0.38 to 0.76) | strengthens | 17 of 20 | 0.73 (0.56 to 0.90) | -0.57 (-0.76 to -0.38) | -0.65 (-0.91 to -0.39) |
| 19 | 0.41 (0.15 to 0.67) | strengthens | 17 of 20 | 0.31 (0.04 to 0.58) | -0.46 (-0.61 to -0.32) | -0.67 (-0.85 to -0.48) |
| 20 | 0.76 (0.65 to 0.87) | strengthens | 19 of 20 | 0.82 (0.74 to 0.89) | -0.26 (-0.47 to -0.05) | -0.74 (-0.95 to -0.54) |
| 21 | 0.94 (0.91 to 0.97) | strengthens | 20 of 20 | 0.92 (0.86 to 0.98) | 0.21 (0.01 to 0.41) | 0.39 (0.18 to 0.61) |
| 22 | 0.96 (0.94 to 0.97) | strengthens | 20 of 20 | 0.96 (0.93 to 0.98) | 0.26 (0.08 to 0.44) | 0.82 (0.71 to 0.94) |
| 23 | -0.38 (-0.68 to -0.09) | restoring | 7 of 20 | -0.49 (-0.76 to -0.22) | 0.51 (0.40 to 0.62) | 0.78 (0.66 to 0.91) |

## What limits the declared reading

1. The reading does not belong to the pair. On the plane of the next pair's two words, which have
   nothing to do with the episode, it is nearly the same from layer 18 on: 0.73, 0.31, 0.81, 0.92,
   0.96 and minus 0.49 against 0.64, 0.43, 0.76, 0.94, 0.96 and minus 0.39 with no push. Most of the
   declared cosine is therefore a part that all these words share, and it is weak evidence that the
   plan is strengthened. Layers 16 and 17 are where the two planes differ most.
2. With the midpoint between the pair's two answers taken out, what is left is what tells the two
   answers apart. There layers 17 to 20 take restoring steps in every arm, the largest at layer 17,
   and layer 23 strengthens in every arm. That agrees with Part 1, where the gap between the
   answers narrows from 4.6 to 2.7 noise units by layer 19 and widens a little after.
3. For the push alone the sign changes within the band. Layer 17 takes a third of the push off, at a
   cosine of minus 0.99, layers 18 to 20 take off a little more, and layers 21 to 23 add to what is
   left. The share of a push left in Part 1 has the same shape: it falls to 0.77 at layer 17 and
   ends at 0.85.

These three were declared as description and change no reading. They say that the declared cosine,
with nothing subtracted, is mostly not about the plan, and that the steps which are about it go both
ways. So the count of six layers should not be quoted as the plan being carried by refinement
without them. No tier of Part 1 is judged again and no statement of the law is read.

## Sizes

The first three columns give the length of what the layer adds over the length of the position, on
the plane, as the mean over pairs of the medians.

| layer | declared, no push | midpoint taken out, no push | push alone, toward 2 | whole state, cosine, no push |
|---|---|---|---|---|
| 16 | 0.17 | 0.47 | 0.18 | -0.11 (-0.12 to -0.10) |
| 17 | 0.21 | 0.45 | 0.33 | -0.49 (-0.49 to -0.48) |
| 18 | 0.24 | 0.43 | 0.14 | -0.18 (-0.18 to -0.17) |
| 19 | 0.22 | 0.39 | 0.10 | -0.23 (-0.23 to -0.22) |
| 20 | 0.23 | 0.34 | 0.10 | -0.19 (-0.19 to -0.19) |
| 21 | 0.35 | 0.45 | 0.10 | 0.03 (0.02 to 0.03) |
| 22 | 0.30 | 0.47 | 0.25 | 0.07 (0.07 to 0.08) |
| 23 | 0.14 | 0.35 | 0.14 | -0.02 (-0.02 to -0.02) |

## Time

The run took 4.2 minutes of passes against an estimate of 6, and the cosines under a minute, on
mains.
