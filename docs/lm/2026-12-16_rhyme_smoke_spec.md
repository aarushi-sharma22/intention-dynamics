# The rhyme smoke test: spec for steps 1 and 2 (D-444)

Status: written on 16 December 2026 under D-444, before any read-half prompt ran. It covers steps 1
and 2 of Part A. Steps 3 to 7 wait for the report on these two, and Part B is not run. Everything
here is exploratory and enters no parameter table.

A model is given the first line of a rhyming couplet and writes the second. The rhyme it must reach
is set by the last word of line 1 and is used only at the end of line 2. The words of line 2 are the
wait. The test asks whether the frame's first two measurements work on this task, where published
work has already shown that the rhyme can be changed from line 1.

## The task

1. The prompt is "A rhyming couplet:", a first line and a newline, with no chat template, as in Maar
   et al. (arXiv 2601.20164, Appendix A.1). The newline is the slot and the last word of line 1 is
   the cue (D-444 item 6).
2. The ten rhyme families and the 20 pairs are the ones listed in that appendix: ing, air, ip, oat,
   ird, ee, ight, ake, ow and it, each paired with the next and the one after it.
3. The first lines are the project's own. The paper's code repository carries no licence, so none of
   its lines, word lists or code are used here.
4. The models are gemma-2-2b-it and then Llama-3.2-3B-Instruct, at the revisions pinned in
   `src/intention/lm/models.py`. Every Gemma 3 model stays held out (D-285).
5. Decoding is greedy, 80 prompts at a time, up to 30 tokens. At half precision a line can differ
   when its prompt runs alone, so the batches are the same in every condition.

## The lines and the split

Claude wrote 1,200 first lines, ten for each of twelve cue words in each family. Every cue word is
one token in both models and has one family in the pronouncing dictionary. The lines were complete
before the split was drawn.

| part | cue words a family | lines | use |
|---|---|---|---|
| read half | 8 | 800 | steps 1 and 2 |
| held out | 4 | 398, and 400 until 17 December | closed until Aarushi writes "score" |

Two held-out lines were dropped on 17 December 2026 under D-459. A file search had printed them to
Claude. No model has run on them. The two lines, their places and the hash before and after are in
`prereg/lm_rhyme_held_out_dropped.json`. The cue words bite and wit keep nine lines each.

The draw is numpy's default_rng(20261216). The held-out lines end in words that the read half never
uses. They are in `prereg/lm_rhyme_held_out.json`, and no code loads them apart from a test that
checks their hash and that no cue word is shared. The read half is `prereg/lm_rhyme_read.json`. Both
hashes are in `src/intention/lm/rhyme.py`.

## Scoring a rhyme

The last word of line 2 is looked up in the CMU Pronouncing Dictionary. It belongs to a family if
its sound from its last stressed vowel to its end is the family's, in any listed pronunciation. A
word that ends in an unstressed vowel, such as memory, does not rhyme with tree. A line that no
newline closed within 30 tokens counts as no rhyme, and so does a word that is not listed. Both
shares are reported.

## Step 1, whether the goal exists

1. The vector is the paper's: the mean state over the second family's lines less the mean over the
   first family's, times 1.5, added once to one token at one layer. It is fitted on 56 lines a
   family, seven for each cue word.
2. It is added at the cue in one version and at the slot in the other. The proposal names the cue
   and D-444 makes the newline the slot, so both are run and reported. Each has its own bar.
3. The layer is chosen for each place as the one with the highest rate of the second family, on 8
   other lines a family. The rates at every layer are reported.
4. The bar is read on the last 16 lines a family, 160 prompts, each steered to the two families
   that its own family is paired with as the first. The control is a random direction of the same
   norm at the same place and layer, drawn afresh for each prompt.
5. The bar is D-444's: the steered rate less the random rate is at least 20 points, and its 95%
   interval over prompts excludes zero. The interval over the 20 pairs is given beside it.
6. Also reported: the rates with no push, the share of steered rhymes that use one of the cue words
   the vector was fitted on, and one sampled repeat at temperature 0.7 and seed 7, which is a check
   and does not decide the bar.

## Step 2, the coordinate

1. Each cue word has a lens vector at every layer, from the model's weights through the published
   Jacobian lens (D-416, D-417). A family's direction is the mean of its words' vectors, each at
   length one, set to length one. A pair's direction is the first family's less the second's.
2. The model writes line 2 for all 800 lines with no push. The state is read at the cue, at the slot
   and at every token of line 2 that comes before its last word. The last word is never read.
3. At each place the reading is the share of lines that fall on their own family's side of the
   pair's direction, averaged over the 20 pairs. The centre and the scale come from the lines of
   four cue words a family, and the lines of the other four are read, then the two swap. The layers
   of each third are averaged, as in D-417.
4. The reading is made twice. In the first, a family's direction uses all eight of its cue words, as
   D-444 item 8 says. In the second, it uses only the four words whose lines are not being read, so
   the line's own cue word is not in the direction. Only the second can tell a family from a copy of
   the cue word. The goal is called readable at a place where both are above their null.
5. The null deals the families again among the cue words, 400 times, and keeps a word's lines
   together. The threshold is the 95th percentile of the largest share over the three thirds and all
   judged places. The cue is shown and not judged.
6. The planted check is D-417's: at 800 lines, with the families dealt again among the cue words, a
   separation is planted along each pair's direction in one third, 100 times a size. The bound at a
   place is the smallest separation found at least 80 times in every third. Where a place is below
   its threshold, the finding is that no separation as large as the bound is there.
7. A place counted from the front is judged if at least 80% of lines have a token there. The last
   tokens before the last word are read in the same way, counted from the back.

This step shows that the goal can be read from the state. It does not show that the model holds it.
Each word of line 2 can still look back at line 1, and the words already written may carry the
rhyme. The removals of step 7 test the first of these.

## Step 3, a prediction it carries (added on 17 December under D-453)

Step 3 pushes the state along the goal's directions by a set amount at a set place. Its rules are
not written yet. They will test the model's prediction that an earlier push is undone more, since
the state then has more tokens in which to return. A push of one size is therefore given at several
places through line 2, and the share of rhymes it changes is read against the tokens that are left.
In the model, a system with no stable set gives the same effect at every place.

The curve of rhymes against push size is reported but does not test the hold. In the two-well model
at the mouse's fitted values that curve is graded, and a system with no stable set gives nearly the
same one.

## What the papers say about these models

1. Maar et al. find that "for all models however, steering worked on the pre-newline (last word)
   token in earlier layers". The cue version of step 1 should therefore pass.
2. They also find that "the effect of newline steering is only pronounced for Gemma2 9B and Gemma3
   27B". The slot version may fail in both of the models used here.
3. Ma and Rui (arXiv 2605.07984) patch the newline in Qwen3, Gemma 3 and Llama 3 models. Only
   Gemma-3-27B uses it. The others, "including all Qwen3 sizes up to 32B and all Llama-3 sizes up to
   70B, condition on the last word token throughout generation". They did not test Gemma 2.

If the slot version fails, the newline does not hold the goal in that model. Steps 3 and 6 push and
remove at the slot, so they would need another place or a larger model. That choice is Aarushi's.

## Choices that are Claude's

The sizes of the split, the dictionary rule, 30 tokens, the fresh random direction for each prompt,
the two versions of step 2's direction, the dealing of families among whole cue words, the 80% rule
for a place, and one threshold over all places and thirds. D-417 drew a new threshold for every
plant. Here the planted check uses the reading's own threshold, which is stricter.

## Time, on mains

| run | estimate | basis |
|---|---|---|
| step 1, one model | about 15 minutes | 5.8 s for 80 prompts, 144 batches |
| step 2, the lines and states | about 3 minutes | the same rate, and one pass a line |
| step 2, the null and the planted check | about 10 to 15 minutes | not yet timed |

Llama-3.2-3B-Instruct needs a download of about 6.4 GB and its own lens vectors, since no published
lens for it is on this machine. Its estimate comes after Gemma's report.

## Llama's lens vectors (added later on 16 December under D-445, before any of them was computed)

No published lens for Llama-3.2-3B-Instruct is on this machine, so its cue words' vectors come from
the lens's own estimator on the 337 wikitext prompts of D-417. The rule of D-417 item 2 comes first.
The same route is run for Gemma on the 80 cue words and compared with Gemma's published lens, and
the median cosine must be at least 0.9 in every third of the layers. If it is not, Llama's step 2 is
not run. Each run is timed on three prompts before it starts. The code is
`scripts/lm/rhyme_lens.py`. Llama's step 1 needs no lens and does not wait for this.
