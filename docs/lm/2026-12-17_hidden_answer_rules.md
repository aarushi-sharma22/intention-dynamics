# Is the answer hidden or absent at the cue word? Rules, written before the run

Status: 17 December 2026, under D-460 item 2. Exploratory. It changes no gate and no earlier result.
No pass of this check had been made when this was written.

## The question

In Part 1 of the wait axes the lens read the cue word at the cue word's own position, at all 26
layers of gemma-2-2b-it. The reading was one line between the cue and the answer, so a weak answer
could have been hidden behind a stronger cue. This check asks whether the answer is there at all.

## The episodes

1. The 800 read-half episodes of the opposite-word task, as declared in
   `prereg/lm_wait_axes_part1.json`. The held-out half is not opened.
2. The same 800 episodes under a copy instruction. The cue word, the pair, the passage and all that
   follows the instruction stay the same. Only the words that ask for the opposite are changed.

| template | opposite-word instruction | copy instruction |
|---|---|---|
| 2 | Follow this rule. At the word GO, give me the opposite of my word, as one word. My word is X | Follow this rule. At the word GO, give me my word, as one word. My word is X |
| 3 | The rule is to reply with the opposite. When GO appears, say the opposite of this word: X | The rule is to reply with the same word. When GO appears, say this word: X |
| 4 | Remember the rule: the reply is the opposite of the given word, one word only, once you see GO. Given word: X | Remember the rule: the reply is the given word, one word only, once you see GO. Given word: X |

The audit's own copy templates are not used. They name both words of the pair, so the opposite word
would already stand in the prompt.

## The reading

1. The state is the residual stream at the last token of the cue word, at each of the 26 layers.
2. Each word has its lens vector at each layer. The answer's own direction is the part of its vector
   that is at right angles to the cue's vector. How strongly the cue is there does not enter it. The
   same is done for the 38 words of the other 19 pairs, which serve as the comparison.
3. For each cue word the reading under the copy instruction is taken from the reading under the
   opposite-word instruction, on the same episodes. What is left is what the instruction adds.
4. Each word's change is centred and scaled by its own mean and spread over the cue words of the
   other pairs, since the instruction may raise some words whatever the cue is.
5. The score is the share of the 38 other words whose change lies below the answer's, less one half,
   averaged over the two cue words of a pair and then over the 20 pairs.

## The line and the bound

1. The line is the 95th percentile, over 1,000 draws, of the largest score over the 26 layers when
   the answers are dealt to the cue words of other pairs.
2. The planted check adds a signal along the own direction of a dealt answer, in noise units. A
   noise unit is the spread of the answer's own reading over the 20 episodes of one cue word. The
   bound is the smallest size found at a layer in at least 80 of 100 plants, at that size and every
   larger one.

## What is said

| finding | what is said |
|---|---|
| three layers in a row or more above the line, with a change at or above the bound | hidden: the answer is worked out at the cue word, and the cue outweighs it |
| no layer passes | absent, as far as this can tell: no answer signal as large as the bound |
| one or two layers, or no three in a row | unclear |

The share of correct replies under the copy instruction is reported. If its lower end is below 0.90
the two instructions are not both followed, and the result is called unclear.

The score in each task alone is shown beside it. A word also calls up its opposite by association,
with no instruction, and only the difference between the tasks speaks of the answer.

## Time

1,600 passes, about 5 minutes. The code is `scripts/lm/wait_axes_hidden.py`.
