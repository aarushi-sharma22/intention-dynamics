# Rhyme smoke test: steps 1, 2 and 7 (D-444 to D-447)

Status: 17 December 2026. Exploratory, and nothing here enters a parameter table. The rules were
written before any read-half line ran, in `docs/lm/2026-12-16_rhyme_smoke_spec.md` and, for step 7,
`docs/lm/2026-12-17_rhyme_step7_spec.md`. The held-out lines have not been run. Two of the 400
were printed by a file search and dropped under D-459, which leaves 398. Steps 3 to 6 and Part B
have not been run.

A model reads the first line of a couplet and writes the second. The rhyme it must reach is set by
the last word of line 1 and is used at the end of line 2. Step 1 asks whether changing the state on
line 1 changes the rhyme. Step 2 asks whether the rhyme family can be read from the state while line
2 is being written. Step 7 asks where the rhyme is carried in between.

The first lines are ours, not Maar et al.'s, and their rates are not a direct comparison. The task,
the ten families, the 20 pairs and the steering method are theirs (arXiv 2601.20164).

## Findings

1. The rhyme is set at the last word of line 1. A push there moves the rhyme to the chosen family on
   81% of prompts in Gemma and 83% in Llama, against 0% under a random push of the same size. The
   bar passes in both.
2. A push at the newline does nothing at any layer of either model. That bar fails in both.
3. In both models the rhyme family can be read in the last third of the layers from the third token
   of line 2, and more clearly as the last word nears. At the first two tokens only the cue word
   itself can be read, and its family cannot.
4. Neither model holds the rhyme after line 1. When line 2 cannot read the cue, 2 to 3% of lines
   rhyme, as if the cue had never been seen. The last word reads the rhyme straight from the cue,
   through one attention head in Gemma and mainly two in Llama.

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

## Step 2: the coordinate

### In Gemma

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

### In Llama

Run on 17 December 2026 with Llama's own lens vectors, made for this test. The thresholds are 55.7%
with all eight cue words and 55.0% with the cue words of the lines being read left out. Llama rhymes
on 81% of the 800 lines (78 to 84).

| place | all words: early layers | middle | late | other words: early layers | middle | late | separation, other words, late | bound |
|---|---|---|---|---|---|---|---|---|
| the last word of line 1, shown and not judged | 89% * | 93% * | 86% * | 58% * | 62% * | 60% * | 0.49 |  |
| the newline | 68% * | 74% * | 84% * | 55% * | 54% | 57% * | 0.37 | 0.5 |
| line 2, token 1 | 56% * | 70% * | 70% * | 52% | 49% | 50% | 0.06 | 0.5 |
| line 2, token 2 | 55% | 65% * | 69% * | 50% | 51% | 54% | 0.17 | 0.5 |
| line 2, token 3 | 55% | 66% * | 74% * | 50% | 53% | 61% * | 0.50 | 0.5 |
| line 2, token 4 | 55% | 67% * | 84% * | 51% | 57% * | 75% * | 1.33 | 0.5 |
| line 2, token 5 | 55% | 67% * | 91% * | 51% | 57% * | 84% * | 1.91 | 0.5 |
| line 2, token 6 | 55% | 68% * | 94% * | 53% | 59% * | 88% * | 2.31 | 0.5 |
| line 2, token 7 | 54% | 66% * | 96% * | 50% | 58% * | 93% * | 2.77 | 0.5 |
| 1 before the last word | 59% * | 68% * | 100% * | 55% | 61% * | 99% * | 3.45 | 0.6 |
| 2 before the last word | 57% * | 67% * | 96% * | 51% | 59% * | 92% * | 2.76 | 0.6 |
| 3 before the last word | 55% | 68% * | 95% * | 53% | 58% * | 89% * | 2.31 | 0.5 |
| 4 before the last word | 56% | 66% * | 92% * | 51% | 56% * | 85% * | 1.99 | 0.5 |
| 5 before the last word | 54% | 66% * | 86% * | 50% | 55% | 76% * | 1.43 | 0.5 |
| 6 before the last word | 54% | 64% * | 76% * | 50% | 51% | 63% * | 0.67 | 0.5 |
| 7 before the last word | 53% | 63% * | 72% * | 49% | 52% | 59% * | 0.42 | 0.5 |

1. The picture is Gemma's. At tokens 1 and 2 the cue word can be read and its family cannot. The
   measured separations are 0.06 and 0.17 in the late layers, against a bound of 0.5.
2. From token 3 the family is readable in the late layers, at 61% (58 to 63). Counted from the end,
   the share is 59% (56 to 61) at seven tokens before the last word and 76% at five before.
3. In Llama the family also passes in the middle layers from token 4, at 56% to 61%. In Gemma it
   passed there at two places of line 2 only.
4. The newline passes in the early and the late layers, at 55% and 57%. Both are close to the
   threshold, and a push there had no effect in step 1.
5. As in Gemma, a reading late in line 2 may come from the words already written.

## Step 7: where the rhyme is carried

Run on 17 December 2026 under `docs/lm/2026-12-17_rhyme_step7_spec.md`, on the read half, in both
models. Layers are counted from 1, as in step 1.

### What happens when a place cannot be read

Each rate is the share of 800 second lines that rhyme with line 1, with its interval over cue words.

| what the tokens of line 2 cannot read | gemma-2-2b-it | Llama-3.2-3B-Instruct |
|---|---|---|
| nothing | 86.1% (83.6 to 88.5) | 81.0% (77.2 to 84.9) |
| the token before the cue, the control | 85.2% (82.5 to 87.9) | 80.5% (77.2 to 83.8) |
| the newline | 68.2% (64.5 to 71.9) | 61.6% (58.1 to 65.1) |
| the cue | 2.0% (1.1 to 2.9) | 2.6% (1.6 to 3.8) |
| the newline and the cue | 2.5% (1.6 to 3.4) | 2.0% (1.2 to 2.8) |
| the cue, and the newline cannot read it either | 1.5% (0.6 to 2.5) | 1.9% (1.1 to 2.8) |

| share | gemma-2-2b-it | Llama-3.2-3B-Instruct |
|---|---|---|
| outside share, what stays without the newline | 0.79 (0.75 to 0.83) | 0.75 (0.71 to 0.80) |
| newline's share, what stays without the cue | -0.01 (-0.02 to 0.01) | 0.01 (-0.01 to 0.02) |

1. Without the cue, the rhyme falls to the rate found when nothing after the cue can read it. The
   newline could still read the cue in that run, and it passes nothing on.
2. Without the newline, four fifths of the rhyme stay in Gemma and three quarters in Llama. The spec
   calls the outside share near one when its interval lies above 0.8. Neither does, so D-444 item 6
   is not met by its own number. What is lost is not a goal held at the newline, since the newline's
   share is zero. Taking the newline away changes nearly every line. In Llama the lines grow from
   10.7 to 14.3 tokens, and 4% do not end.
3. The control costs less than 1 point, so a removal by itself does not break the line.

### When the cue is read

| when line 2 can read the cue | gemma-2-2b-it | Llama-3.2-3B-Instruct |
|---|---|---|
| at token 1 only | 2.8% (1.9 to 3.6) | 2.5% (1.8 to 3.2) |
| at tokens 1 to 2 only | 2.6% (1.8 to 3.6) | 2.1% (1.4 to 3.0) |
| at tokens 1 to 3 only | 2.9% (1.9 to 4.0) | 2.2% (1.5 to 3.0) |
| at tokens 1 to 4 only | 3.6% (2.5 to 4.8) | 3.0% (2.1 to 4.0) |
| at tokens 1 to 6 only | 12.2% (10.0 to 14.6) | 12.1% (10.0 to 14.4) |
| from token 3 on only | 84.5% (82.0 to 87.1) | 80.2% (77.5 to 83.0) |
| from token 5 on only | 83.9% (81.0 to 86.5) | 80.2% (76.9 to 83.8) |
| from token 7 on only | 81.1% (77.9 to 84.4) | 77.0% (73.5 to 80.5) |

1. Reading the cue through the first four tokens of line 2 is worth almost nothing. The words
   already written do not hold the rhyme.
2. The 12% for tokens 1 to 6 are mostly short lines that end before the block acts. Of the rhymes
   there, 81 of 98 in Gemma and 74 of 97 in Llama are word for word the line written with nothing
   removed.
3. Reading the cue only from token 7 on keeps nearly all of the rhyme.

### Which places and heads carry it to the last word

A push at the cue is run on line 2 as the model wrote it, up to the token where its last word is
picked. One part of the pushed run is then put into the run with no push. The recovered share is how
much of the push's effect comes back. The layer is the best one on 80 lines, and the share is from
160 others, with 270 jobs in Gemma and 238 in Llama.

| place patched | gemma-2-2b-it, layer | recovered share | Llama-3.2-3B-Instruct, layer | recovered share |
|---|---|---|---|---|
| the cue, not a candidate | 5 | 1.00 (1.00 to 1.00) | 14 | 1.00 (1.00 to 1.00) |
| the newline | 13 | 0.01 (0.01 to 0.01) | 17 | 0.00 (0.00 to 0.00) |
| line 2's tokens before the last | 19 | 0.15 (0.14 to 0.17) | 19 | 0.10 (0.09 to 0.11) |
| the newline and those tokens | 19 | 0.16 (0.15 to 0.18) | 19 | 0.10 (0.09 to 0.11) |
| the last token, where the word is picked | 26 | 1.00 (1.00 to 1.00) | 27 | 1.00 (1.00 to 1.00) |

| heads patched together at the last token | gemma-2-2b-it | as many random heads | Llama-3.2-3B-Instruct | as many random heads |
|---|---|---|---|---|
| first 1 | 0.85 (0.84 to 0.87) | 0.00 | 0.46 (0.45 to 0.48) | 0.00 |
| first 2 | 0.91 (0.90 to 0.92) | 0.00 | 0.84 (0.83 to 0.85) | 0.00 |
| first 3 | 0.94 (0.93 to 0.95) | -0.02 | 0.88 (0.87 to 0.89) | 0.00 |
| first 5 | 0.98 (0.97 to 0.99) | -0.01 | 0.94 (0.94 to 0.95) | -0.01 |
| first 10 | 1.02 (1.02 to 1.03) | -0.02 | 0.97 (0.96 to 0.98) | 0.01 |

1. The cue's own state carries all of the push up to layer 18 in Gemma and layer 16 in Llama, where
   layers 17 and 18 still carry half. After that it carries nothing that still matters, and the last
   token has it. Step 1 found that a push at the cue stops working at the same depths.
2. The move is made by a few attention heads at the last token. In Gemma one head, head 6 of layer
   19, recovers 0.85 of the push. It puts 95% of its attention on the cue. In Llama, head 3 of layer
   17 and head 1 of layer 19 together recover 0.84, with 94% and 88% on the cue. Heads are numbered
   from 0.
3. The newline carries nothing in either model. The tokens of line 2 carry at most 0.15.

### The finding

Neither the newline nor line 2 recovers half of the push, which the spec asks of a push site. The
finding is the one the spec named for that case. These two models carry the rhyme nowhere after the
cue that a push could reach, and the last word reads it from line 1. The rhyme is read again and not
held. This rests on the newline's share, the runs without the cue and the patching, since the
outside share alone stays under the 0.8 that the spec set.

It also bears on step 2 in Gemma. The family can be read from the state in the last third of the
layers from token 3 on, and that is where the head that reads the cue sits. What is read there may
be the cue read again at each token. A goal that can be read from the state during the wait is
therefore not shown to be held there.

It agrees with Ma and Rui (arXiv 2605.07984), who write that all Llama-3 sizes up to 70B "condition
on the last word token throughout generation". They did not test Gemma 2.

Where this sits. Under the request for D-457 of 17 December, the project's table of systems lists
every axis along which a system updates its own state. This test lies on the axis of input tokens
for the cue, which is read on line 1 and looked up from line 2. A transformer does not update a word
it has read, so that axis has no wait and cannot show holding. The result here is recorded there as
retrieval and not holding, at the first tier, which asks whether a persistent state exists. Line 2
is written by the model, so it also lies on the axis of generated tokens, where a wait is possible.
There step 7 gives a partial answer. The words of line 2 carry at most 0.15 of the push, and the
newline hands them nothing. It did not test whether line 2 could read the cue early and carry it on
alone, which is what Part 2 of the specification of 17 December proposes. Nothing above changes.

Limits. The patching reads the pick of the last word alone, on lines the model wrote with no push,
so a plan that shapes the earlier words of line 2 would not show in it. The removals cover the whole
of line 2 and give the same answer. Both hold for these two small models and this task.

## What this means for steps 3 to 6

Steps 3, 4 and 6 push or remove the goal at a place after the cue. These models have no such place,
so the steps would measure nothing here. A proposal for the dated change that D-446 asks for is in
`docs/lm/2026-12-17_rhyme_push_site_proposal.md`, for Aarushi to rule on.

## Step 2 in Llama

Running since 17 December. The check on Gemma passed first, with a median cosine of 0.991, 0.997 and
1.000 in the three thirds of the layers against the published lens, where 0.9 was asked
(`route_check.json`).

## Runs and files

| run | time | file |
|---|---|---|
| step 1, Gemma | 16 minutes | `step1_gemma-2-2b.json`, `step1_lines_gemma-2-2b.json` |
| step 1, Llama | 23 minutes | `step1_llama-3.2-3b.json`, `step1_lines_llama-3.2-3b.json` |
| step 2, Gemma, lines and states | 2 minutes | `states_gemma-2-2b.json` |
| step 2, Gemma, reading, null and plants | 13 minutes | `step2_gemma-2-2b.json` |
| step 7, Gemma, removals and patches | 17 and 39 minutes | `step7_removals_gemma-2-2b.json`, `step7_patches_gemma-2-2b.json` |
| step 7, Llama, removals and patches | 23 and 56 minutes | `step7_removals_llama-3.2-3b.json`, `step7_patches_llama-3.2-3b.json` |

Step 2 was run twice. In the first run the separation in the second version still counted the cue
words that had built the direction. That was corrected at 0953914, with a test, and step 2 was run
again. Every share, threshold and bound came out the same.
