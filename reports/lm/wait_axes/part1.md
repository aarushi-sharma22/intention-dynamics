# Wait axes, Part 1: depth at the cue word, gemma-2-2b-it (D-458, D-459)

Status: 17 December 2026. Exploratory, and nothing here enters a parameter table. The rules are in
Part 1 of `docs/lm/2026-12-17_wait_axes_spec.md`, written before any pass. The part stopped at its
second gate. No attention was cut, no push or removal was made, and the held-out half was not
opened.

## The question and the answer

The question was whether the model works out the answer at the cue word, the last word of the
instruction, and then holds it there from layer to layer. The main task asks for the opposite of the
cue word, so the cue and the answer are different words.

The lens never reads the answer at the cue word. At all 26 layers the reading lies on the side of
the cue word. There is therefore no run of layers that can be called a wait, and tiers 1 to 4 were
not tested.

| gate | bar | result | |
|---|---|---|---|
| 1, accuracy with the cue in view | lower end at or above 0.90 | 0.961 (0.947 to 0.976) | passes |
| 2, a band of layers that read the answer | at least 4 layers | none | fails |
| 3 and 4, and the push, the return and the removal | | not run | |

Beside it, the copy task has an accuracy of 0.990 (0.983 to 0.997), and its lens reads the word at
layers 0 to 25, with the motor regime from layer 24. In that task the answer is the word at the
slot, so this only shows that the lens can read the word it stands on. By the rules the copy task is
read at the layers of the main task's band. There is none, so it stops too.

## The reading by layer

The separation is the distance between the two answers in spreads. It is positive where the lens
points to the answer and negative where it points to the other word of the pair, which in the main
task is the cue. The bound is the smallest planted separation found in at least 80 of 100 tries.

| layer | opposite word, separation | bound | copy, separation | bound | lens top word is the next word |
|---|---|---|---|---|---|
| 0 | -147.03 | 0.10 | 240.07 | 0.10 | 0% |
| 1 | -131.82 | 0.20 | 156.46 | 0.30 | 0% |
| 2 | -87.53 | 0.20 | 89.51 | 0.20 | 1% |
| 3 | -66.12 | 0.30 | 74.76 | 0.20 | 1% |
| 4 | -52.74 | 0.20 | 59.20 | 0.30 | 1% |
| 5 | -42.80 | 0.20 | 56.15 | 0.30 | 1% |
| 6 | -30.77 | 0.20 | 48.80 | 0.30 | 1% |
| 7 | -32.12 | 0.20 | 43.61 | 0.30 | 1% |
| 8 | -30.83 | 0.30 | 38.63 | 0.30 | 1% |
| 9 | -24.64 | 0.30 | 36.62 | 0.20 | 1% |
| 10 | -22.85 | 0.30 | 34.58 | 0.20 | 1% |
| 11 | -27.90 | 0.20 | 33.88 | 0.20 | 1% |
| 12 | -22.27 | 0.20 | 28.28 | 0.30 | 1% |
| 13 | -20.27 | 0.20 | 25.46 | 0.30 | 3% |
| 14 | -19.55 | 0.20 | 17.20 | 0.20 | 3% |
| 15 | -16.50 | 0.20 | 16.46 | 0.30 | 4% |
| 16 | -16.42 | 0.50 | 17.96 | 0.20 | 5% |
| 17 | -14.52 | 0.60 | 17.98 | 0.30 | 4% |
| 18 | -17.37 | 0.40 | 17.97 | 0.30 | 8% |
| 19 | -16.27 | 0.40 | 15.61 | 0.30 | 10% |
| 20 | -13.41 | 0.40 | 11.78 | 0.30 | 17% |
| 21 | -12.94 | 0.40 | 11.68 | 0.30 | 26% |
| 22 | -10.42 | 0.60 | 8.82 | 0.20 | 35% |
| 23 | -10.75 | 0.60 | 8.54 | 0.20 | 46% |
| 24 | -7.86 | 0.60 | 5.82 | 0.20 | 58% |
| 25 | -1.08 | 0.40 | 0.92 | 0.20 | 98% |

The distance toward the cue shrinks with depth, from 147 spreads to 1. It does not cross to the
answer's side at any layer.

## What this does and does not say

1. Along the line between the two words of a pair, the state at the cue word leans to the cue at
   every layer, and never to the answer.
2. It does not say that the answer is absent. The reading is one line between the two words of a
   pair, and the cue and the answer pull in opposite directions along it. An answer that is present
   but weaker than the cue would look like this. This limit was not spelled out in the
   specification.
3. It agrees with the late reading that the rhyme test found in the same model, where the last word
   looks back at its cue through a head of layer 19. It does not prove the same route here.
4. It says nothing for or against the law, since no state was found to push.

## Running it

| step | time |
|---|---|
| instrument check | 0.5 minutes |
| cue in view, 1,600 episodes | 4.8 minutes |
| lens on plain text, 100 passages | 8.1 minutes |
| gates 1 and 2 | 0.3 minutes |

That is 14 minutes on battery in low power mode, against 10 to 25 minutes estimated for this
stretch. The 3 hours were for the whole part. The other steps did not run, so that estimate was not
tested.

The instrument check failed on its first run, at a largest difference of 0.098 from the audit's
scores against a limit of 0.001. The model applies its final cap in bfloat16, and the audit applies
it in float32. With the cap in float32 the 20 episodes agree exactly. The limit was not changed. Two
other starts ended before any result, one when the disk ran low while Llama was still in memory and
one on a number format that the graphics chip does not support.

The numbers are in `part1_check.json`, `part1_motor.json` and `part1_band.json` in this folder.

## What could follow

Neither of these is in the approved rules, and neither has been run.

1. Read the answer word at the cue word in a way that the cue cannot mask. After the same cue word,
   compare the answer word's reading in the opposite-word task with its reading in the copy task,
   each taken against the words of the other 19 pairs. The cue is the same in both, so what is left
   is what the instruction adds. This would tell an absent answer from a masked one. It needs one
   more set of passes on the read half, about 5 minutes.
2. Read the same things at the position where the answer is given, as the specification names. Any
   wait there would start only after the model has looked back at the cue, so it may be very short.

Claude recommends the first, with its rules written before it runs.
