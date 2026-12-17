# Wait axes, Part 1: depth at the cue word, gemma-2-2b-it (D-458 to D-461)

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

## Is the answer hidden or absent? (D-460 item 2)

Exploratory, on the read half. The rules were committed before the run, in
`docs/lm/2026-12-17_hidden_answer_rules.md`. It changes no gate.

The answer is there, and the cue outweighs it. The same 800 episodes were read under the
opposite-word instruction and under a copy instruction that differs in nothing else. Each word was
read along its own direction, with the cue's direction taken out. Asking for the opposite raises the
answer above the words of the other 19 pairs at layers 6 to 10 and again at layers 13 to 25. The
rule for calling it hidden was three layers in a row.

| layer | score, opposite less copy | change in noise units | bound | passes | score, opposite alone | score, copy alone |
|---|---|---|---|---|---|---|
| 0 | -0.04 (-0.15 to 0.08) | -0.06 | 0.2 | no | 0.37 | 0.37 |
| 1 | 0.08 (-0.03 to 0.19) | 0.45 | 0.3 | no | 0.36 | 0.36 |
| 2 | -0.04 (-0.17 to 0.08) | -0.08 | 0.3 | no | 0.41 | 0.41 |
| 3 | -0.06 (-0.18 to 0.07) | -0.02 | 0.3 | no | 0.43 | 0.43 |
| 4 | 0.01 (-0.12 to 0.14) | -0.09 | 0.2 | no | 0.46 | 0.45 |
| 5 | 0.11 (-0.03 to 0.25) | 0.19 | 0.3 | no | 0.44 | 0.44 |
| 6 | 0.33 (0.24 to 0.42) | 0.83 | 0.3 | yes | 0.45 | 0.45 |
| 7 | 0.34 (0.25 to 0.42) | 0.62 | 0.3 | yes | 0.45 | 0.44 |
| 8 | 0.34 (0.26 to 0.42) | 0.65 | 0.4 | yes | 0.45 | 0.44 |
| 9 | 0.31 (0.23 to 0.38) | 0.72 | 0.4 | yes | 0.45 | 0.44 |
| 10 | 0.27 (0.19 to 0.36) | 0.72 | 0.4 | yes | 0.43 | 0.43 |
| 11 | 0.11 (0.01 to 0.22) | 0.25 | 0.5 | no | 0.41 | 0.42 |
| 12 | 0.22 (0.12 to 0.32) | 0.58 | 0.6 | no | 0.41 | 0.42 |
| 13 | 0.15 (0.03 to 0.27) | 1.81 | 0.6 | yes | 0.35 | 0.35 |
| 14 | 0.25 (0.15 to 0.34) | 1.16 | 0.6 | yes | 0.38 | 0.36 |
| 15 | 0.34 (0.26 to 0.42) | 1.28 | 0.6 | yes | 0.35 | 0.33 |
| 16 | 0.41 (0.35 to 0.47) | 2.66 | 0.8 | yes | 0.41 | 0.36 |
| 17 | 0.38 (0.31 to 0.45) | 1.99 | 0.5 | yes | 0.38 | 0.30 |
| 18 | 0.44 (0.40 to 0.48) | 1.29 | 0.4 | yes | 0.35 | 0.28 |
| 19 | 0.42 (0.37 to 0.47) | 1.42 | 0.4 | yes | 0.38 | 0.31 |
| 20 | 0.41 (0.35 to 0.47) | 1.55 | 0.4 | yes | 0.37 | 0.32 |
| 21 | 0.37 (0.31 to 0.43) | 1.33 | 0.4 | yes | 0.35 | 0.28 |
| 22 | 0.34 (0.28 to 0.41) | 1.90 | 0.4 | yes | 0.38 | 0.35 |
| 23 | 0.26 (0.17 to 0.35) | 1.07 | 0.5 | yes | 0.33 | 0.30 |
| 24 | 0.22 (0.11 to 0.33) | 0.74 | 0.5 | yes | 0.34 | 0.28 |
| 25 | 0.14 (0.02 to 0.27) | 0.55 | 0.4 | yes | 0.36 | 0.31 |

The score is the share of the 38 other words that lie below the answer, less one half, so it runs
from -0.5 to 0.5. The line is 0.14. Intervals are over the 20 pairs. The model follows both
instructions: 0.961 correct for the opposite and 0.984 (0.970 to 0.997) for the copy.

1. The opposite is already among the closest words when the model is only asked to copy, with a
   score of 0.28 to 0.45. A word calls up its opposite with no instruction. Only the difference
   between the two tasks speaks of the answer.
2. The difference is largest at layer 18, at 0.44. At layers 5, 11 and 12 it does not pass.
3. The layers were judged one by one against one line for all 26. The two runs of layers are not
   tested against each other, so nothing is said about why the score dips at 11 and 12.
4. This shows that the instruction changes what stands at the cue word. It does not show that the
   model uses it there. No push or removal was made. The rhyme test found that a word can be read
   late and straight from the cue.

It took 4.9 minutes for 1,600 passes, against the 5 that were estimated.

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

## What follows

Under D-460 the gate 2 result stays on record as a test of whether the answer outshines the cue at
the cue word. It says nothing about the wait, and Part 1 is not closed. Its second version reads the
last token of the prompt, with the cue and the answer each on its own direction. D-461 records
the check above as exploratory, and as showing that the answer is present at the cue word and not
that it is used there. It also sets gate 2 of the second version: at least four layers in a row at
the slot, ending before layer 24, with the copy task taken off. The second version is approved, runs
on mains power only, and has not been run.
