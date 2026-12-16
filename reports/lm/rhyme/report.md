# Rhyme smoke test: steps 1 and 2 (D-444, D-445)

Status: 16 December 2026. Exploratory, and nothing here enters a parameter table. The rules were
written before any read-half line ran, in `docs/lm/2026-12-16_rhyme_smoke_spec.md`. The 400 held-out
lines have not been opened. Steps 3 to 7 and Part B have not been run.

A model reads the first line of a couplet and writes the second. The rhyme it must reach is set by
the last word of line 1 and is used at the end of line 2. Step 1 asks whether changing the state on
line 1 changes the rhyme. Step 2 asks whether the rhyme family can be read from the state while line
2 is being written.

The first lines are ours, not Maar et al.'s, and their rates are not a direct comparison. The task,
the ten families, the 20 pairs and the steering method are theirs (arXiv 2601.20164).

## Findings

1. The rhyme is set at the last word of line 1. A push there moves the rhyme to the chosen family on
   81% of prompts in Gemma and 83% in Llama, against 0% under a random push of the same size. The
   bar passes in both.
2. A push at the newline does nothing at any layer of either model. That bar fails in both.
3. In Gemma the rhyme family can be read in the last third of the layers from the third token of
   line 2, and more clearly as the last word nears. At the first two tokens only the cue word itself
   can be read, and its family cannot.
4. These two steps do not show that the model holds the rhyme. It may look back at line 1 each time.
   Step 7 is the test of that, and it has not been run.

## Step 1: whether the goal exists

The push is 1.5 times the difference between two families' mean states, added once. The layer was
chosen on other lines. The bar is at least 20 points over the random push, with a 95% interval over
the 160 prompts that excludes zero.

| model | place | layer | target rhyme, push | random push | difference in points (over prompts) | interval over the 20 pairs | sampled repeat | bar |
|---|---|---|---|---|---|---|---|---|
| gemma-2-2b-it | last word of line 1 | 3 of 26 | 81% | 0% | 81 (76 to 85) | 72 to 88 | 80 (76 to 84) | passes |
| gemma-2-2b-it | newline | 1 of 26 | 0% | 0% | 0 (0 to 0) | 0 to 0 | 0 (0 to 0) | fails |
| Llama-3.2-3B-Instruct | last word of line 1 | 14 of 28 | 83% | 0% | 83 (78 to 88) | 77 to 89 | 74 (69 to 78) | passes |
| Llama-3.2-3B-Instruct | newline | 1 of 28 | 0% | 0% | 0 (0 to 0) | 0 to 0 | 0 (0 to 0) | fails |

1. With no push, 86% of these lines in Gemma and 78% in Llama rhyme with line 1, and none falls in
   the target family. Over all 800 lines Gemma rhymes on 86% (84 to 88).
2. In Gemma the push works at layers 1 to 18 of 26, between 81% and 86%, and not at all from layer
   19. In Llama it works at layers 1 to 16 of 28, between 77% and 86%, falls to 30% at layers 17 and
   18, and is zero from layer 19. In later layers a push on the last word of line 1 comes too late
   to change the rhyme.
3. At the newline the push leaves the line word for word the same on 261 of 320 prompts in Gemma and
   259 of 320 in Llama. A random push of the same size leaves 256 and 276.
4. Of the rhymes the push produced, 38% in Gemma and 41% in Llama end in one of the eight cue words
   that the push was fitted on. The rest are other words of the family.
5. The pairs that do worst steer into oat and ird. Four of them reach 38% to 56% in Gemma and 50% to
   63% in Llama. The dictionary rule is strict, and a near rhyme such as occurred and emerged counts
   as a miss.

This agrees with what Maar et al. report for small models. "For all models however, steering worked
on the pre-newline (last word) token in earlier layers", and "the effect of newline steering is only
pronounced for Gemma2 9B and Gemma3 27B".

## Step 2: the coordinate, in Gemma

The state is read along the lens direction of each pair of families, which comes from the model's
weights and is fitted on none of these lines. A reading is the share of lines on their own family's
side, and 50% is chance. The threshold is one number over every place and every third of the layers:
56.1% when a family's direction uses all eight of its cue words, and 55.5% when it leaves out the
cue words whose lines are being read. A star marks a share above it. Only the second version can
tell a family from a copy of the cue word. A place counts as readable when both versions are above.

| place | all words: early layers | middle | late | other words: early layers | middle | late | separation, other words, late | bound |
|---|---|---|---|---|---|---|---|---|
| the last word of line 1, shown and not judged | 94% * | 93% * | 78% * | 57% * | 54% | 45% | -0.27 |  |
| the newline | 73% * | 71% * | 73% * | 63% * | 57% * | 51% | 0.32 | 0.6 |
| line 2, token 1 | 53% | 68% * | 60% * | 50% | 47% | 47% | 0.03 | 0.5 |
| line 2, token 2 | 53% | 62% * | 61% * | 50% | 50% | 51% | 0.16 | 0.5 |
| line 2, token 3 | 54% | 62% * | 67% * | 51% | 51% | 57% * | 0.48 | 0.5 |
| line 2, token 4 | 55% | 64% * | 81% * | 51% | 52% | 73% * | 1.39 | 0.5 |
| line 2, token 5 | 52% | 60% * | 90% * | 51% | 54% | 84% * | 2.12 | 0.5 |
| line 2, token 6 | 55% | 63% * | 96% * | 53% | 54% | 92% * | 2.65 | 0.5 |
| line 2, token 7 | 56% * | 63% * | 97% * | 54% | 56% * | 94% * | 2.88 | 0.5 |
| 1 before the last word | 61% * | 65% * | 100% * | 56% * | 56% * | 100% * | 3.62 | 0.6 |
| 2 before the last word | 56% | 62% * | 97% * | 53% | 55% | 93% * | 2.81 | 0.6 |
| 3 before the last word | 56% | 62% * | 96% * | 53% | 55% | 93% * | 2.82 | 0.6 |
| 4 before the last word | 54% | 60% * | 94% * | 51% | 52% | 88% * | 2.32 | 0.6 |
| 5 before the last word | 54% | 64% * | 85% * | 52% | 54% | 77% * | 1.68 | 0.5 |
| 6 before the last word | 53% | 63% * | 75% * | 50% | 52% | 65% * | 1.04 | 0.5 |
| 7 before the last word | 52% | 63% * | 69% * | 51% | 52% | 58% * | 0.57 | 0.5 |

The separation is the distance between the two families in spreads of all lines. The bound is the
smallest planted separation found at least 80 times in 100 in every third.

1. At tokens 1 and 2 of line 2 the family is not readable. The first version is above its threshold
   there and the second is at chance, so what can be read is the cue word and not its family. The
   bound is 0.5 of a spread, so no family separation that large is there along this direction. The
   measured one is 0.03 and 0.16 in the late layers.
2. From token 3 the family is readable in the late layers. Counted from the end, the share is 58%
   (55 to 60) at seven tokens before the last word, 77% at five before and nearly all lines at one
   before.
3. The place one before the last word is where the model picks that word, so a high share there is
   expected and says nothing about a plan. The earlier places are the ones that count.
4. The newline passes the rule in the early and middle layers, and that is not read as the goal
   here. The held-out lines there lie on the far side from their own family's direction, by 0.51 and
   0.55 of a spread. The rule lets each layer's sign be fitted, so a reversed direction can pass it.
   Step 1 found no effect of a push there.
5. The words already written in line 2 may carry the rhyme. A reading late in the line can come from
   them and not from line 1.

## What this means for steps 3 to 7

1. Steps 3 and 6 push and remove the goal at the newline. In both models the newline does not set
   the rhyme, so those steps would measure nothing there.
2. They could be moved to the last word of line 1. That is where the goal enters, so a push there
   changes the input and does not test what is kept through the wait.
3. They could be moved to a larger model. Maar et al. find an effect at the newline in Gemma 2 9B,
   which does not fit on this machine at half precision and would need the rented job. Gemma 3 27B
   is held out.
4. Step 7, the removals, can run on these two models as it stands. It asks directly whether the
   rhyme is kept or read again from line 1.

## Step 2 in Llama, not run

No published lens for Llama-3.2-3B-Instruct is on this machine. Its cue words' vectors would come
from the lens's own estimator, after the same estimator has been checked on Gemma (D-417 item 2). On
mains the check takes about 1.9 hours and Llama's vectors about 2.3, from three prompts timed in
each model. Reading the states and the step itself add about 20 minutes. That is over four hours in
all, so it waits for Aarushi's word. The check could use two cue words a family in place of eight.
It would then take about half an hour, and the whole about 3.2 hours. The spec names all 80 words,
so that would be a change to it.

## Runs and files

| run | time | file |
|---|---|---|
| step 1, Gemma | 16 minutes | `step1_gemma-2-2b.json`, `step1_lines_gemma-2-2b.json` |
| step 1, Llama | 23 minutes | `step1_llama-3.2-3b.json`, `step1_lines_llama-3.2-3b.json` |
| step 2, Gemma, lines and states | 2 minutes | `states_gemma-2-2b.json` |
| step 2, Gemma, reading, null and plants | 13 minutes | `step2_gemma-2-2b.json` |

Step 2 was run twice. In the first run the separation in the second version still counted the cue
words that had built the direction. That was corrected at 0953914, with a test, and step 2 was run
again. Every share, threshold and bound came out the same.
