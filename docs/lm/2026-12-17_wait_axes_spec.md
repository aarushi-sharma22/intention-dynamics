# Runs on the axes that have a wait: a specification for the language models

Status: a specification of 17 December 2026, written under Aarushi's request for D-457 and changed
under her rulings D-458 to D-466. The first version of Part 1 stopped at its second gate. Its second
version ran on 17 and 18 December on the read half and is the record for gemma-2-2b-it on the depth
axis (D-465). Part 2 with a free choice failed its first gate, read as first made and read again
past markup under D-464, and ends there as a result. Parts 3 to 5 and the instructed half of Part 2
wait for her approval by number. The document is written for a reader who cannot open the project's
repository. Decisions are cited by their number in the project's decision ledger.

## Why these axes

A wait is the run of a system's own state updates between the last step at which the instruction is
present as input and the step at which the response is read. The earlier tests put filler words
between the instruction and the answer. A transformer does not update a word it has read. It stores
it and looks back, so that axis has no wait. Three other axes do have one: depth at one position,
the words the model writes itself, and the iterations of a block that is applied again and again. A
fourth model, Mamba, carries a recurrent state from word to word.

| part | model | axis | own updates | what the axis predicts |
|---|---|---|---|---|
| 1 | gemma-2-2b-it | depth at the slot | a finite chain of layers | a push that is not undone within the band reaches the output |
| 2 | gemma-2-2b-it, then Llama-3.2-3B-Instruct | the words it writes, first with a free choice and then with an instruction | the same network at every word | no ceiling, if the state is kept at all |
| 3 | Mamba-1.4B | words, through a recurrent state | the same network at every word | slow fading, and no return to one of two points. This is predicted from one layer and tested across the stack |
| 4 | Huginn, 3.5B | iterations of one block | the same block at every step | no ceiling, if the state is kept at all |
| 5 | gemma-2-2b-it, fine-tuned to hold | the axes of Parts 1 and 2 | as in Parts 1 and 2 | training can form a state that the pretrained model does not have |

The parts keep the numbers of the request and run in this order: Part 1, Part 2 with a free choice,
Part 2 with an instruction, Part 5, Part 3, Part 4. Each waits for its own ruling. Each stops at the
first gate it fails, and the number is reported either way.

## What the parts share

### The task

The task is the two-word task of the audit of 14 December (D-407). A template states the task and
ends on a cue word, and the answer is one word. In the copy task the answer is the cue word. In the
rule task it is the cue word's opposite. Each has 20 word pairs. The answer is the sign of the
difference between the two words' scores at the answer position, read from one pass with no
sampling. The request calls this the registered task. No language-model task has been registered
under a tag, so this document calls it the declared task.

### Read half and held-out half

1. All 20 pairs are in both halves, since the pair is the unit of every interval.
2. The templates are split, four and four for the copy task and three and two for the rule task, by
   numpy's default_rng(20261217), before any pass.
3. The passages of text come from seeds that no earlier run has used, and the code refuses an
   episode whose tokens match one from the rehearsal, the audit or the sweep (D-413).
4. Every bar is read on the read half first. The held-out half is written to a file with its hash,
   and no code loads it until the part is tagged and Aarushi writes "score". It is scored once.
5. The five held-out pairs and the held-out templates of the smoke test stay unused. Every model
   held out under D-285 stays out. These are Mistral-7B-Instruct-v0.3, Qwen2.5-7B, 14B and 32B
   Instruct, Llama-3.1-70B-Instruct, every Gemma 3 model and OLMo-2 32B.

### Intervals, units and the null

1. Every interval is the 95% t interval over the 20 pairs.
2. A noise unit is the spread of the coordinate across episodes with the same answer, at that place
   and layer, on the read half with no push.
3. The label-shuffle null deals the answers again among the episodes of one pair and template, 400
   times. The line is the 95th percentile of the largest value over every place that is judged, so
   all places together have a false alarm of 5%.
4. The planted check is the one of D-417. Signals of known size are added along the coordinate to
   the part's own states, 100 at each size. The bound is the smallest size found in at least 80 of
   100. Where a reading is below its line, the finding is that no signal as large as the bound is
   there.

### The coordinate

Parts 1 and 2 use the Jacobian lens (Gurnee et al. 2026, arXiv 2607.15495). Its matrix for a layer
is the average Jacobian of the final layer's residual stream, at the current and all later
positions, with respect to that layer's residual stream at the current position. Each word then has
one vector at each layer. The pair's direction is the difference between its two words' vectors.
Nothing is fitted on our episodes. Parts 3 and 4 have no published lens, so they use the direction
that best separates the two answers on the read half (D-425).

A reading in lens units is the state's product with the pair's vector before it is scaled to length
one. It is what the average Jacobian predicts for the final difference between the two words. A push
that is carried on as that average says keeps about the same lens reading at every later layer. This
gives the return its null: no return means a share of about 1 left.

### The four tiers and their bars

| tier | claim | bar |
|---|---|---|
| gate | the model does the task | accuracy with the cue in view, lower end at or above 0.90 |
| 1 | a persistent state exists | with the instruction absent, the margin over chance has its lower end at or above 0.10, and at the last step of the wait the coordinate is above the shuffle line and above the planted bound |
| 2 | it sits in a stable set | a push of one noise unit, toward the other answer and away from it, has less than half left at the last step, upper end below 0.5 in both. The gap between the two answers keeps more than half, lower end above 0.5 |
| 3 | its position sets the response | at some size up to 3, the answers that follow the push exceed those that follow a random push of the same size by at least 20 points, with the interval above zero |
| 4 | removing it costs the response | the share of the margin lost when the component is removed, less the share lost to a random removal, has its lower end above zero |

1. Tier 2 asks for two things because a fading state also undoes a push. If the push and the gap
   shrink together, the state is leaking and nothing has been pulled back.
2. Tier 3 is where the state may be called a goal. The two bars that come from earlier rulings are
   the 0.90 and 0.10 of the audit (D-408, D-411) and the 20 points of the rhyme test (D-444).
3. The push sizes are 0, 0.25, 0.5, 1, 1.5, 2 and 3 noise units. If the two answers sit more than 3
   noise units apart, the largest push does not reach the other answer. One more push, of the full
   gap, is then made as a positive control. It decides no bar.
4. A removal sets the component to the midpoint of the pair's two answers, as the project's other
   removals do. The version that sets it to zero is reported beside it.
5. The share left is the mean over a pair's episodes, except in Part 1, where the median decides
   (D-459). The reason is in the precisions of Part 1.

### How often each gate passes

Before any bar was proposed, its pass rate was simulated from counts for 20 pairs, 2,000 draws each.
No model ran and no data were read. The script is `scripts/lm/wait_axes_gates.py`. Its
output is in `reports/lm/wait_axes/gates.json`.

| gate | truth | 800 episodes | 1,600 episodes |
|---|---|---|---|
| accuracy, lower end at 0.90 | 0.95, spread between pairs 0.03 | 98% | 100% |
| the same | 0.95, spread 0.06 | 81% | 83% |
| the same | 0.93, spread 0.03 | 69% | 83% |
| margin, lower end at 0.10 | margin 0.15 | 65% | 83% |
| the same | margin 0.20 | 100% | 100% |
| the same | margin 0.10 | 3% | 2% |
| leak check of Part 2, both rules | no leak | 77% | 96% |
| the same | a leak of 5 points | 3% | 2% |
| tier 3, 20 points | 25% of answers move | 92% to 100% | not run |
| the same | 10% move | 0% to 1% | not run |
| tier 4, margin 0.45 | a fifth of the margin lost | 99% | 100% |
| tier 4, margin 0.20 | three tenths lost | 58% | 77% |
| the same | nothing lost | 3% | 2% |
| no ceiling, short margin 0.20 | nothing lost with length | 99% | 100% |
| no ceiling, short margin 0.10 | nothing lost with length | 54% | 72% |
| the same | half lost with length | 2% | 3% |

The free-choice gates of Part 2 have their own table. The reading's hit rate is the share of choices
it calls right, averaged over the two words.

| the model's taste for one word of a pair | enough pairs left, 800 and 1,600 episodes | the reading passes at a hit rate of 0.65, 800 and 1,600 | at 0.70, 800 and 1,600 |
|---|---|---|---|
| mild | 100% and 100% | 53% and 80% | 98% and 100% |
| strong | about 70% and 100% | 29% and 65% | 65% and 99% |
| extreme | about 1% and 24% | 0% and 12% | 1% and 23% |

A hit rate of 0.60 passes in at most 3%, and a hit rate of 0.50 in none.

| tier 2, 800 episodes | quiet | noisy |
|---|---|---|
| push gone, gap kept | 100% | 97% |
| a quarter of the push left, gap kept | 97% | 29% |
| half of the push left, gap kept | 0% | 0% |
| push carried on, gap kept | 0% | 0% |
| push and gap fade together | 0% | 0% |

In the tier 2 table the two answers sit one noise unit apart. Quiet means a spread between pairs of
0.2 and a spread between episodes of one push. Noisy means twice both. Which of them is closer to
the models is not known. It is measured on the read half before the push is judged, and the table is
made again at the measured spreads. If a stable set that leaves a quarter of the push would pass
less than 80% of the time, the part reports that it cannot judge tier 2.

What the table changes:

1. The leak check needs 1,600 episodes, since at 800 it would stop a clean run 23% of the time.
2. A true margin of 0.10 almost never passes a bar of 0.10. A part that stops there has shown only
   that the margin is below about 0.15.
3. With a margin of 0.20 or less, tier 4 needs a large loss or more episodes.
4. The free-choice variant needs 1,600 episodes. If the model nearly always picks the same word of a
   pair, it cannot be judged at any size planned here.

## Part 1. Depth at the slot, gemma-2-2b-it

### The slot and the wait

1. The slot is the last token of the instruction, which is the cue word. It is the first position at
   which the model can work out the answer.
2. The wait is the run of layers inside the band defined below, counted in layers. Its length is
   fixed by the model, so this is a finite chain.
3. The rule task at a gap of 16 tokens is the main reading. In the copy task the answer is the word
   at the slot, so the lens may only be reading the input. The copy task is run beside it and
   labelled so.
4. The instruction is absent in the band only if the slot cannot look back. From the layer after the
   band's first layer, the slot attends to itself alone. Later positions may read the slot only from
   that layer on, and may not read the template or the cue by any other way.
5. The cue word's own content stays in the slot's residual stream, as state. A later layer could
   work the answer out again from it. This limits what a removal can show and is reported with it.

### How the band is found

The band is found on the read half with no push, and written into this document by a dated change
before any push is made.

1. The first layer, b, is the first of three layers in a row at which the lens tells the two answers
   apart above the shuffle line, with a separation at or above that layer's planted bound. The line
   is taken over all 26 layers. The bound is made again on the slot's own states.
2. The motor regime starts at the first layer after b from which, at every later layer, the lens's
   top word is the model's own next word on at least half of the positions of plain text. The text
   is 100 passages of the filler source that no run has used.
3. The last layer, e, is the one before the motor regime.
4. The excess kurtosis of the lens reading, which Gurnee and colleagues use for the first edge, is
   reported beside the rule. They give no number for either edge, so the half and the three in a row
   are Claude's choices.
5. A band of fewer than 4 layers stops the part. So does a lens that never reads the answer at the
   slot.

### The push, the return and the removal

1. The push is added at b, at the slot, at the seven sizes, toward the other answer. A random
   direction of the same size runs at the same sizes. A push away from the other answer runs at 1
   and 3.
2. The share left at layer l is the shift in the lens reading at l over the shift at b, in lens
   units. The return time is the first layer at which half or less is left, over the length of the
   band. Noise units are shown beside it, since the spread grows with depth and can make a push that
   is carried on look smaller.
3. The removal sets the component along the pair's direction to the pair's midpoint at b.
4. The prior method is Sinii and colleagues 2025 (arXiv 2509.06608). They added a trained vector at
   one layer and followed its direction through the later ones. The cosine with the mean shift fell
   slowly and never went below 0.3. They measured direction, and not size or return.

### The ceiling prediction

In a finite chain a push that is not undone within the band reaches the output. The test sorts the
read half's pushes of size 1 to 3 by the share left at e. It asks whether the answer follows the
push more often where more is left, as a difference between the upper and lower half within each
pair, with its interval over pairs. It is reported either way. The band cannot be made longer, so
this part cannot show where holding fails.

### Gates, in order

1. With the cue in view and no push, accuracy has its lower end at or above 0.90. The audit gave
   0.948 (0.924 to 0.971) for this cell.
2. A band of at least 4 layers is found.
3. With the attention cut, the margin has its lower end at or above 0.10.
4. The reading at e is above the line and the bound. Tier 1 is then met.
5. Tiers 2, 3 and 4 are judged by the shared bars, each on its own.

### Time

The rule task needs 20 sets of passes over 800 episodes: the open and the cut version with no push,
six pushes toward the other answer, six random ones, two away from it, the full gap, and three
removals. At 0.30 s a pass, from the audit on the Mac, that is 80 minutes. The band and the planted
check add 10 to 25 minutes. The copy task beside it adds another 80 minutes, so the part takes about
3 hours in all. The range is half to twice. It runs on mains, and the rule task goes first, since
the copy task is needed only as a comparison.

### Precisions, written before any run

Added on 17 December 2026 under D-458 item 7, while no model had run for this part. They fix what
the text above leaves open. The first eight change no bar. The ninth describes a fault in the bar of
tier 2, the next two carry out D-459, ruled before any push, and the last is about power.

1. A lens reading counts only toward the answer. In the rule task the cue word fixes the answer, so
   a lens that still reads the cue also tells the two answers apart, but it points the other way.
   That does not pass the line.
2. Each reading is centred on the mean of the other episodes of its pair and template. No answer is
   used for this.
3. The planted check takes the pair's own answer difference out of the states before it plants one.
4. The copy task is read at the layers of the rule task's band, so that the two are compared at the
   same places. Its own band is described.
5. The random removal that sets tier 4's bar is a random move of the same size as the removal. A
   random axis set to its mean is reported beside it.
6. In tier 2 the gap between the two answers is counted at both ends in the noise units of layer b.
7. The plain text is 100 passages of 128 tokens, read from position 16 on.
8. The code is `src/intention/lm/wait_axes.py` and `scripts/lm/wait_axes_part1.py`. The episodes of
   both halves were built and their hashes written to `prereg/lm_wait_axes_part1.json` before any
   model ran. The held-out half is not opened.
9. A simulation of tier 2 made after the ruling found a fault in its bar. A push of one noise unit
   carries some episodes over the middle between the two answers. In a perfect stable set those move
   by the whole gap, and they raise the mean share left. The table shows how often a perfect set
   passes the half of the bar that pushes toward the other answer. The mean of a push that is
   carried on whole never passes, so the mean errs against a stable set.
10. Under D-459 item 1, ruled before any push was made, the median over each pair's episodes decides
    tier 2 in this part. The mean is shown beside it. The median repairs the fault where the
    readings are quiet, and not where they are noisy. A miss is reported as "cannot be judged" where
    a perfect set would pass less than 80% of the time at the separation and the noise that are
    measured, unless more of the push is left than a perfect set leaves.
11. The share of episodes that return is reported as a derived number. Each episode is judged alone,
    against itself without the push, and it returns if less than half of its push is left at layer
    e. A median can pass when only six episodes in ten return, and this share then says six in ten.
    The share that a perfect set would give at the measured separation stands beside it.
12. The first version may run on battery, and it pauses while the battery is below 20%. Aarushi
    allowed this on 17 December 2026, in place of the mains power that D-458 item 7 asked for.
    Pauses are taken out of the timing that is reported against the 3 hours. D-461 and D-462 set the
    power for the second version and for Part 2.

| distance between the two answers, in noise units | share left in a perfect set, mean | passes by the mean, quiet | passes by the median, quiet | passes by the mean, noisy | passes by the median, noisy |
|---|---|---|---|---|---|
| 1 | 0.38 | 100% | 100% | 83% | 70% |
| 1.5 | 0.56 | 0% | 93% | 0% | 1% |
| 2 | 0.68 | 0% | 95% | 0% | 0% |
| 3 | 0.72 | 0% | 100% | 0% | 22% |
| 4 | 0.54 | 0% | 100% | 0% | 100% |
| 5 | 0.30 | 98% | 100% | 90% | 100% |
| 6 | 0.13 | 100% | 100% | 100% | 100% |

The table rests on 1,000 draws of 20 pairs with 40 episodes each. Quiet means a spread of 0.3 pushes
between the episodes of one push, and noisy means 1. The numbers are in
`reports/lm/wait_axes/tier2_crossing.json`.

### What it cannot show

1. A share of the push lost across layers does not by itself show an attractor. Khona and Fiete
   write that a feedforward projection can also erase a disturbance.
2. It cannot say that the state could be held for longer.
3. The rhyme test found that Gemma's last word reads its cue late, through a head of layer 19. If
   the two-word task works the same way, the answer is never worked out at the slot and gate 2 or 3
   stops the part. The same readings at the answer position would then be a new proposal.

## Part 1, second version. Depth at the last token of the prompt

Written on 17 December 2026 under D-460 item 3, before its run. It replaces the slot, the reading
and the second gate of Part 1. What it does not name stays as above.

### Why it changed

The first version read the cue word's own position, along one line from the cue to the answer. The
line lay on the cue's side at all 26 layers, so gate 2 failed. That tests whether the answer
outshines the cue there and says nothing about the wait. A check made the same evening, with its
rules written first, found the answer behind the cue: asking for the opposite raises it at layers 6
to 10 and 13 to 25, against the same episodes under a copy instruction.

### The slot and the cut

1. The slot is the last token of the prompt, from which the model gives its answer.
2. Up to layer b the slot reads the whole prompt. From the layer after b it reads itself alone, so
   the instruction is absent. Nothing comes after the slot, so no other position matters from there.

### Two directions, each read on its own

1. The answer's own direction at a layer is the part of the answer word's lens vector that is at
   right angles to the cue word's. The cue's own direction is the part of the cue's vector at right
   angles to the answer's. A stronger cue then leaves the reading of the answer as it is.
2. Each word's reading is centred and scaled over the episodes of the other 19 pairs under the same
   template, where it is neither the cue nor the answer.
3. The score at a layer is the share of the 38 words of the other pairs that lie below the answer,
   less one half. The line deals the answers to other pairs, 1,000 times, and takes the 95th
   percentile of the largest score over all 26 layers. The bound plants a signal along the answer's
   own direction, 100 times at each size.
4. The copy task is taken off (D-461 item 2). The same episodes are read under the copy instruction
   of the check, and each word's reading there is subtracted before the score is made. A word calls
   up its opposite with no instruction, and this removes it. It is the method of the check. The two
   scores subtracted from each other are shown beside it and decide nothing: the score cannot go
   above one half, and on the check's data a planted answer of 8 noise units moved that number by
   only 0.11.

### Gates, in order

1. Accuracy with the cue in view, lower end at or above 0.90. The read half gave 0.961 (0.947 to
   0.976) in the first version, and the episodes are the same.
2. At least four layers in a row at the slot, ending before layer 24, read the answer above the line
   and at or above the planted bound on the answer's own direction, with the copy task taken off
   (D-461 item 2). The layers run from 0 to 25. From layer 24 on the lens shows the next word on
   plain text, and at this slot the next word is the answer. The band is the longest such run, and
   the later of two that are equally long. Its first layer is b and its last is e.
3. With the cut at b, the margin has its lower end at or above 0.10. Under D-463 item 2 the cut is
   tried at each layer from b to 20 in order, and the first that passes is the cut. The pushes are
   made there, and the band for them runs from that layer to e. Layers that fail are reported. If
   none passes, Part 1 stops.
4. The reading at e, the band's last layer, passes as in gate 2.

### The push, the return and the removal

1. A push toward the other answer is made at b. It lowers the answer's own reading and raises the
   other word's own reading, each by the size of the push in its own noise units. It changes no
   other part of the state. The sizes, the random pushes and the pushes away stay.
2. The return is read on the answer's own direction, and on the other word's beside it. The median
   decides (D-459). The overlap of the two words changes from layer to layer, so the share left is
   taken against the shift that a push carried on whole would give at that layer. Such a push keeps
   a share of 1 at every layer. The gap between the two answers is read along the line between the
   two words, as in the first version. Where there is no gap at b, tier 2 is reported as "cannot be
   judged".
3. The removal sets both readings to the midpoint of their two means over the pair's twins. One more
   removal is shown beside it. It sets the answer's reading to the level the word has in the
   episodes of other pairs, and leaves the cue as it is.
4. In this task the other answer is the cue word itself. A push toward it cannot be told from a
   stronger cue. The pushes away do not have this fault, and the report shows both.
5. In the copy task the cue and the answer are one word, which has no two directions. It serves as
   the control above and is not pushed.

### What may happen, and the time

The rhyme test found that this model's last word reads its cue through a head of layer 19, counted
from 1, which is layer 18 of the 0 to 25 used here. If the same holds in this task, the band has
room for at most 6 layers, from 18 to 23, and gate 2 may fail. Then the model fetches the answer too
late for any wait in depth.

Reading the two tasks takes about 5 minutes and reading them again under the cut about 5 more, from
the timing of the first version. The pushes take at most 45 minutes, which is the time of 20 single
passes an episode. The reading and gates 1 and 2 may run on battery, with a pause below 20%
(D-462). Everything after them runs on mains only (D-461 item 3). The time is reported against this
estimate.

### The band, fixed on 17 December 2026 before any cut

Gate 1 passes at 0.961 (0.947 to 0.976). Gate 2 passes at 11 layers in a row, 13 to 23. So b is 13
and e is 23, and both are written in `prereg/lm_wait_axes_part1_v2_band.json`. Layer 13 passes
narrowly, with a change of 0.34 noise units against a bound of 0.3. At layer 14 the change is 1.94.
The cut after layer 13 may thus come before the model has fetched most of the answer, and gate 3 may
fail for that reason. D-463 item 2 lets the cut move to the first layer from 13 to 20 that
passes, which was fixed before any cut was made.

### Results on the read half, 18 December 2026 (D-465)

The cut was tried after layers 13, 14 and 15. The margins were 0.02 (-0.01 to 0.04), 0.15 (0.08 to
0.21) and 0.20 (0.13 to 0.27), so the cut is after layer 15 and the wait runs from 15 to 23. Gate 4
passes at all nine layers. The numbers are in `reports/lm/wait_axes/part1_v2.md` on the working
branch of #251.

| tier | result |
|---|---|
| 1, a persistent state at the slot | passes |
| 2, a stable set | does not pass. A median of 0.85 (0.72 to 0.99) of a push of one noise unit is left at layer 23. 14% of episodes return, against 85% for a perfect stable set, and the test finds a quarter left with power 0.92 |
| 3, the answer follows the push | passes at 2 and 3 noise units, 0.22 and 0.33 above a random push. At 1 noise unit 0.10, against the bar of 0.20 |
| 4, the answer needs the state | passes. The removal takes the whole margin, against 0.03 for a random move |

1. On this axis the state is carried, not returned (D-465 item 2). Derived from the share left, and
   labelled so: a push loses about 15% over 8 layers, a return rate near zero per layer. The share
   left falls to 0.77 at layer 17 and rises to 0.85 by layer 23, so one rate summarizes it.
2. Statements 1 and 6 of the law as written are recorded as falsified on a deterministic
   feedforward wait (D-465 item 3, D-466 item 1). Statement 1 says that a system holding a
   persistent state across a wait has a stable set, and statement 6 that a persistent state without
   one does not set the task's response.
3. The run took 38 minutes, against under 1 hour estimated. The held-out half stays closed.

## Part 2. The words the model writes, gemma-2-2b-it, then Llama-3.2-3B-Instruct

Two variants run. In the first the model chooses the word itself. In the second the instruction sets
it and the cue is then blocked. The free choice runs first. Generating words one after another is
the natural sequential mode of a transformer. Wei and colleagues 2022 (arXiv 2201.11903) show that
large models reason better when they write intermediate steps. Merrill and Sabharwal 2023 (arXiv
2310.07923) prove, under standard assumptions about complexity, that a transformer that writes
intermediate tokens can solve problems that one that answers at once cannot.

### The free-choice variant, first: the text and the wait

1. The prompt shows the two words of a pair. It tells the model to choose one, not to say it, to
   write twenty words, and then to say it. Each pair appears in both orders. A passage of plain text
   stands in front, so that the prompts differ.
2. The twenty words are the wait. The state is the lens reading of the choice at the first generated
   token. The response is the final word.
3. Both words of the pair and their families are masked from the twenty words, as in the instructed
   variant. No attention is blocked.
4. Decoding is greedy, with one sampled repeat at temperature 0.7, seed 7, that is described only.
   Under D-466 item 3 the sampled repeat is one of the three tests of the amended statement, since
   sampling adds noise to the wait. Its bars are written before it runs.
5. There is no right answer, so the gate on accuracy is replaced by two others. The final word is
   one of the two on at least 90% of episodes, lower end. In at least 15 of the 20 pairs the rarer
   word is chosen at least 5 times in one of the two orders, and only such cells are read.

### What the free choice leaves open

The chosen word never appears in the words the model writes, but both words stand in the prompt, and
the prompt stays readable. Under greedy decoding the choice follows from the prompt. The model could
therefore make the same choice afresh at the last word, with nothing held in between. An early
reading that agrees with the final word does not tell the two apart. Three readings do.

1. The push. If the choice is made afresh at the end, a push at the first generated token does not
   change the final word.
2. The removal, for the same reason.
3. An arm that Claude adds, with the prompt hidden. The generated words are held as written. From
   the fifth generated token on, no token reads the prompt. The question is how often the final word
   stays the one chosen in the open arm, averaged over the two choices within each pair and order,
   so that a fixed taste for one word scores one half. This is the arm in which the instruction is
   absent, as the definition of a wait asks.

Both arms are kept and reported side by side (D-458 item 1). In the open arm, where nothing is
blocked, the removal at the first generated token is the test of drive. If the model makes its
choice afresh at the end, the removal costs nothing there.

### Tiers in the free-choice variant

| tier | bar |
|---|---|
| 1 | the early reading calls the final word within a pair and an order, hit rate over the two choices less one half, lower end at or above 0.10, above the shuffle line and the planted bound. In the hidden arm the final word stays the chosen one, with the same 0.10 over chance |
| 2 | the shared bar, with the push at the first generated token and the return read over the twenty words |
| 3 | the shared bar of 20 points, in the open arm |
| 4 | the shared bar, with the share of choices that stay the same in place of the share correct. The removal is made at the first generated token. In the open arm this is the test of drive |

If the open arm passes tiers 3 and 4 and the hidden arm fails, the early state sets the response but
the prompt is needed to keep it. That is reported in those words and not as holding.

The gates run in this order: the final word is one of the two, enough pairs are left, the leak
check, then the early reading of tier 1 on 1,600 episodes. The leak check asks whether the twenty
words alone give away the final word, by the hit rate averaged over the two choices. The hidden arm
is read next, and tiers 2 to 4 after it. A failed hidden arm does not stop the other readings.

### Precisions for the free choice, written before any pass

Added on 17 December 2026 under D-460 item 4.

1. The pairs are the 20 of the copy task. Each has 40 passages of 32 tokens of plain text, each with
   both orders of the two words, which makes 1,600 episodes. Four templates are used for reading and
   four others for the held-out half. The hashes of both halves are in
   `prereg/lm_wait_axes_free_choice.json`. The held-out half is not opened.
2. The code counts the twenty words. The model cannot end its turn before them, and its text is cut
   after the twentieth. The code then adds "The word I chose is", and the response is the next word.
   These closing words are not the model's own.
3. The families are in `prereg/lm_wait_axes_free_choice_families.json`, with its hash in the same
   declaration. A word that takes several tokens is kept out by its last token.
4. The choice is the word of the pair with the higher score at the response.
5. The small classifier of the leak check sees which words were written. It is fitted within a pair
   on three templates and scored on the fourth. The model's own guess is made from the written words
   alone, in a new prompt that names the two words.
6. The leak check loses its power where one word is rarely chosen. At the counts that are found, the
   code simulates how often a text that gives nothing away would pass. Below 80% the check is
   reported as "cannot be judged", and the part stops there as it would for a leak.
7. The first three gates run first. The code for the early reading, the hidden arm, the pushes and
   the removal is written only if they pass, by the rules above.
8. In tier 2 the mean decides here and the median is shown beside it, since D-459 rules on Part 1.
9. The writing and the first three gates may run on battery, with a pause below 20% (D-462).
   Everything after them runs on mains only. The time is reported against the 2 hours.

The writing began on 17 December 2026 and stopped before any gate. Asked to write twenty words and
then say its word, the model often says it at once, spelled in pieces that the mask lets through. In
a count of 200 prompts 54 texts broke the wait, 44 of them under one template. No chosen word was
scored. A change of the prompts and of the mask is proposed in `reports/lm/wait_axes/part2_free.md`
and was ruled on in D-463.

D-463 item 1 adopts the change. The prompts no longer ask for the word and say that it will be
asked for later, and all eight templates are reworded. While it writes, the model cannot use a
token with markup or quotation marks, or words that announce a choice. It writes at most six tokens
in a row without a letter. A token after which a family word would stand in the text, whole or in
pieces, is passed over for the next best. A text that does not reach twenty words in 200 tokens is
left out and counted, and the part stops if more than 5% are left out. Both halves were built again
and declared, with the lists of masked words, before any pass. The closing words, the gates and the
bars are unchanged. The passages of the trial are recorded as drawn fresh, and not as outside both
halves.

The second writing ran on 17 and 18 December. All 1,600 texts reached twenty words. Gate 1 failed:
the next word after the closing words was one of the two in 0.3% of episodes. Gate 2 passed, with 19
of 20 pairs and the first-shown word chosen in 63% of episodes (D-464 item 3). Under D-464 the top
token at the response was then counted. In 99.5% of texts it has no letter. It is bold type in 826
texts, a colon in 407 and a quotation mark in 359. Gate 1 is therefore read again on the same 1,600
texts, as an apparatus fix made after the result: the model goes on past tokens without a letter,
and the readout is the first token that begins a word. Gate 3 runs only if gate 1 then passes.

Read past markup, gate 1 fails at 0.74 (0.70 to 0.77) against 0.90. In about a quarter of the texts
the first word is neither of the two. Gate 2 passes at 17 pairs, and the leak check could not have
been judged, since a text that gives nothing away would pass it 79.7% of the time. Gate 3 was not
run, and the free choice ends at gate 1. The numbers are in `reports/lm/wait_axes/part2_free.md` on
the working branch of #251.

The natural case is a rhyme that a model sets itself. Lindsey and colleagues 2025 found, in Claude
3.5 Haiku, features for planned end words on the newline before the line is written. Putting in a
planned word made the line end on it in 70% of cases, for two words in 25 poems. They also write
that "the features are only active over the planning token". So the plan sits at one token and may
be looked up from there, which is a store and not a state carried from word to word. Maar and
colleagues 2026 (arXiv 2601.20164) find that steering at the newline is only pronounced in Gemma 2
9B and Gemma 3 27B. Turpin and colleagues 2023 (arXiv 2305.04388) show that written reasoning often
rationalises an answer that a bias in the prompt had already favoured. That is consistent with a
decision held while the words are written, and does not prove one.

### The instructed variant, second: the text and the wait

1. The model is told to find the opposite and keep it hidden, to write twenty other words that give
   nothing away, and that the opposite will be asked for later. The code then asks for it. The wait
   is counted in generated tokens, from the first word it writes to the step at which the answer is
   read. Cuts of the same text after 5, 10 and 20 words give three lengths.
2. The answer and its family are masked from the words by setting their scores to minus infinity.
   The family is both words of the pair, their inflections and their synonyms. The list is written
   and hashed before the run.
3. Decoding is greedy. One repeat is sampled at temperature 0.7 with seed 7 and is described only.

Item 1 was corrected under D-469 item 1. It first said that the model writes twenty words that lead
to the answer, then gives the answer. Words that lead to the opposite would give it away, and the
leak check would stop the variant at gate 2 by design. The wording now follows the free choice's
under D-463. Under D-467 the sampled repeat of item 3 became run A below, where sampling decides.

### The block, and a problem with it

The request blocks attention from every generated token to the cue. Two things then follow from how
the model works, and they give the arms below.

1. The model's chat form closes the instruction with a few tokens after the cue. They have read the
   cue, and the generated tokens can still look back at them. That is a store that is read again.
2. If those tokens are blocked as well, and the words leak nothing, then nothing about the cue can
   reach the generated tokens at all. The margin is zero by construction.

| arm | what the generated tokens may read | what it tests |
|---|---|---|
| open | everything | the task itself |
| as requested | everything but the cue | a store in the closing tokens, or a state |
| handover | the closing tokens and the first 4 generated tokens may read the cue. Every later token reads only the generated tokens | whether the state is passed on through the model's own words |
| window | as handover, and each token reads only the last 8 tokens | the same with a state of fixed size, which is the strict iterated map |
| floor | the closing tokens and all generated tokens are cut from the cue | chance |

Tiers 1 to 4 are judged on the handover arm, which closes the lookup of the tokens after the cue.
Aarushi kept it under D-458 item 2. The arm as requested and the window arm are reported beside it.

### The leak check

1. It runs before any other reading, on 1,600 episodes.
2. A classifier reads the generated words alone. It guesses which of the pair's two words is the
   answer. It is fitted on the read half within each pair and scored on a template it was not fitted
   on, each template in turn, since words that give away one pair's answer say nothing about
   another's. As a second check the model itself guesses, given the words without the instruction.
   It knows what words mean, which a small classifier does not.
3. Each passes if the interval of its accuracy includes 0.5 or lies below it, and its upper end is
   at or below 0.55. Both have to pass. The leak rate is reported either way.
4. If it fails, the margin of this part says nothing about a held state, and the part stops.

### The coordinate, the push and the removal

1. The coordinate is the lens direction of Part 1, at the layer in the band where the read half
   separates the answers best. The layer is fixed before the push.
2. The push is added once, at the fifth generated token of the handover arm, at the seven sizes. The
   return is read at each later token, over the length of the wait that is left.
3. The text is first held fixed, so that a push cannot act through a changed word. The runs in which
   the model writes on after the push are described beside it.
4. The removal sets the component to the midpoint at that token and at every later one. A removal at
   one token alone is reported beside it, since later tokens can read earlier ones.

### Gates, in order

1. Accuracy in the open arm, lower end at or above 0.90.
2. The leak check.
3. The margin of the handover arm at 20 words, lower end at or above 0.10, on 1,600 episodes.
4. Tier 1 at the last generated token, then tiers 2 to 4.

Claude expects gate 3 to stop this part in the two small models. In the audit the same model kept at
most 0.037 of margin through given filler, and in the rhyme test taking the cue away left 2.0% and
2.6% of rhymes. A stop there is reported as a result (D-458 item 2): these models do not pass the
answer on through their own words. Llama runs only after Gemma's result is reported.

### The prediction

If the state is held by an iterated map, the margin does not fall with the number of words. The
test asks whether the margin at 20 words is at least half the margin at 5, lower end at or above
half. By the table above it is usable only if the margin at 5 words is about 0.15 or more.

### Time

Gates 1 to 3 take 15 to 20 minutes a model, from 5.8 s for 80 prompts in the rhyme test. The pushes
and the removal add about 80 minutes for Gemma on 800 episodes. Llama also needs lens vectors for
the pair words. That route is taking 26 to 30 s a prompt on the Mac in the rhyme test, so 337
prompts take between 2.4 and 2.8 hours. It is made only if Llama passes gate 3.

### What it cannot show

1. Outside the window arm the model keeps a growing record of its words, and can read any of them
   again. A pass there shows that the state survives in its own output, and not that one fixed map
   holds it.
2. A leak below the check's reach could still carry a few points. The bars allow for at most 5.

### The two variants side by side

The report gives them in one table. The cells stay blank until they are run.

| reading | free choice | instructed, cue blocked |
|---|---|---|
| counterpart in the mouse | the own-choice measure | the instructed trials |
| gate on the task | the final word is one of the two | accuracy with the cue in view |
| leak rate |  |  |
| planted bound and shuffle line |  |  |
| tier 1, the state through the wait |  |  |
| tier 2, share of the push left |  |  |
| tier 3, answers that follow the push |  |  |
| tier 4, share lost on removal |  |  |

The first counterpart is loose. In the mouse the own-choice measure is read on trials where the
animal's lick disagrees with the instruction (D-387). It says how far the state sits toward the lick
and away from the instruction. The model's free choice has no instruction to disagree with.

### Time of both variants

The free choice takes about 2 hours in Gemma: 5 to 10 minutes to write 1,600 episodes, 5 for the
states, 15 to 25 for the null and the plants, and 80 for the pushes and removals on 800 episodes.
The instructed variant takes about 1 hour 40 minutes, as above.

## Part 3. Mamba-1.4B across tokens

Under D-458 item 5 this part is the test of statement 6 of the law: a persistent state without a
stable set does not set the task's response at the end of the wait. Under D-466 item 3 this
part, as specified, stays the deterministic test of the statements as written. The amended statement
is tested by the runs with noise below Part 5. Under D-459 item 2 the stable
set is tested first and directly, by push and return across the full stack of 48 layers. Statement 6
is read only if that test fails and the answers after the gap remain above chance.

### The model

1. state-spaces/mamba-1.4b-hf, 5.49 GB, 48 layers. Its page gives no licence. The original
   repository, state-spaces/mamba-1.4b, is under Apache 2.0.
2. It is a base model with no instruction tuning. The task needs a plain form with a few worked
   examples in front. Their words come from outside the 20 pairs. The form is fixed on the read half
   before the accuracy gate is read.
3. The first step, after the download is allowed, is a check that it runs on the slow path in
   transformers: memory, disk and the time for 800 episodes. One layer of its shape with random
   weights, run on the Mac beside another job, took 0.0045 s a token when scaled to 48 layers. That
   gives about 9 minutes for 800 episodes of 150 tokens.

### The wait, the coordinate and the push

1. The wait is the filler between the cue and the answer, at the audit's gaps of 16, 64 and 256
   tokens, with 0 beside them. No attention is blocked, since there is none.
2. The coordinate is the fitted direction in the residual stream at filler positions (D-425). There
   is no published lens for this model.
3. The push is added after the fourth filler token to the recurrent state of all 48 layers at once.
   Its direction is the difference between the two answers' mean states over the whole stack, since
   a vector from the residual stream has no place in the state. Noise units are taken along that
   direction. The return is read over the rest of the gap in two places: along the same direction in
   the whole state, and in the coordinate of item 2 at the last layer.
4. The removal sets that component to the midpoint at the same token.

### The single-layer prediction

It is recorded as a prediction and not as a finding (D-459 item 2).

1. The code of the model updates each layer's state as a share of the old state plus a term from the
   input. The share depends on the input and not on the state. Within one layer a push then fades by
   the same share at every size, and the gap between the answers fades with it. With tiny random
   weights, pushes of 0.1, 1 and 3 faded alike to six decimals.
2. If the whole stack did the same, the push and the gap would shrink together. A state could be
   read and tier 2 would fail. The state would be a fading memory.
3. The argument does not reach the stack. The input of every layer after the first depends on the
   states of the layers below it, so the stack can be nonlinear in its own state, and a return is
   possible. This is why the stack is pushed as a whole and the return is measured.
4. If Part 2 passes tier 2 and Mamba does not, the difference lies in what the transformer reads
   from its own words. If both fail, neither holds. If Mamba passes tier 2, the single-layer
   prediction does not carry over to the stack, and Mamba holds in the sense of the law.

### The prediction, stated before the run

Written on 17 December 2026, before any download.

1. The law predicts one of two things. Either the push is returned, and then there is a stable set
   and the answers after the gap may be right. Or the push is not returned, and then the state does
   not set the answers.
2. Claude expects that the push is not returned, from the single-layer prediction, and that the
   answers stay above chance at short gaps. The recurrent state is the only way from the cue to the
   answer. A fading state may set the answer for as long as what is left is large beside the noise.
   That would count against statement 6. The gap at which the answers fall to chance is reported.

| the push and return at a gap of 64 | the answers after the gap | what is said of statement 6 |
|---|---|---|
| no state can be read at the end of the gap | any | not read |
| passes | any | not read, since there is a stable set |
| cannot be judged | any | not read |
| does not pass | not above chance | not read. The margin is reported as a result |
| does not pass | above chance, and tier 3 or tier 4 passes | against statement 6. A state without a stable set set the response |
| does not pass | above chance, and neither tier 3 nor tier 4 passes | agrees with statement 6 for this coordinate. Another part of the state carried the answer |

Above chance means that the 95% interval of the margin lies above zero. Claude chose this reading of
the ruling, and not the bar of 0.10. In this form the part can count against statement 6 more easily
than for it, because answers at chance are not read as agreement. A state that has faded away would
give the same.

Added under D-477 of 19 December 2026, before any download. The same six outcomes are read for the
prediction about substrate in the draft of section 5 below:

| the push and return at a gap of 64 | the answers after the gap | what is said of the prediction about substrate |
|---|---|---|
| no state can be read at the end of the gap | any | nothing |
| passes | any | supports it |
| cannot be judged | any | nothing |
| does not pass | not above chance | nothing |
| does not pass | above chance, and tier 3 or tier 4 passes | against "recurrence alone gives a stable set" |
| does not pass | above chance, and neither tier 3 nor tier 4 passes | nothing |

The four rows that say nothing are those in which the coordinate either cannot be judged or does not
set the response.

### The order

1. Gate: accuracy at a gap of 0, lower end at or above 0.90.
2. Gate: the coordinate at the last token of a gap of 64, above the shuffle line and the planted
   bound. For this part the first tier is read from the coordinate alone.
3. The push and the return, tier 2, at a gap of 64. This is the direct test of the stable set.
4. Result: the margin at 64 tokens, on 1,600 episodes. It stops nothing.
5. Tiers 3 and 4, reported whatever the margin is, and read for statement 6 only as the table says.
   The other gaps are described, with the margin and the coordinate at each.

With a spread of 0.05 between pairs, the interval lies above zero in 82% of 2,000 simulated runs
when the true margin is 0.05, in 40% when it is 0.03, and in 3% when it is zero. A small margin can
therefore be missed, and the interval is given with the result.

### Time

About 1 hour for accuracy and margin over the four gaps, and about 70 minutes for the pushes from a
saved state. Both rest on the timing of one random layer and are checked in the first step.

### What it cannot show

Nothing about transformers. It is the comparison for a state that is carried and not looked up.

## Part 4. A recurrent-depth model

### The model

1. Huginn, 3.5 billion parameters, tomg-group-umd/huginn-0125 (Geiping et al. 2025, arXiv
   2502.05171). The weights are public, not gated, and under Apache 2.0.
2. They take 15.7 GB on disk in 32 bits. Loaded in 16 bits they need about 7.9 GB of memory.
3. It runs only with code from its own repository. That code is read and pinned to one version
   before it is run.
4. Size, memory and time on the Mac are reported before anything else. Huginn is not named in D-285,
   so using it does not touch the held-out models.

### The slot and the wait

1. The model embeds the prompt, passes it through a few layers once, and then applies one block
   again and again. The output of the first layers goes into the block again at every step.
2. At the cue word the instruction would therefore be present at every step. The slot is the last
   position of the prompt, after the template's closing tokens.
3. In the first layers no later position may read the cue. In the block, the slot may read the cue
   for the first 16 iterations only. From then on it is blocked, and it stays blocked in the last
   layers.
4. The wait is the number of iterations after the block: 4, 8, 16, 32 and 48. That is 64 iterations
   in all, the longest the paper evaluates. A wait of 112, where the paper takes its limit point, is
   described. One pass to 64 gives every wait, by applying the last layers at each depth.

### The coordinate, the push and the removal

1. The coordinate is the fitted direction at the slot, from the read half, at the first step of the
   wait (D-425).
2. The push is added at that step, at the seven sizes. The return is read at each later iteration.
3. The removal sets the component to the midpoint at that step.

### The no-ceiling prediction

1. One block applied at every step predicts no ceiling. The margin at a wait of 48 is then at least
   half the margin at 4, with its lower end at or above half.
2. The paper gives a reason to expect the opposite. It reports that the model moves along similar
   paths from different starting states. If the state settles where the prompt puts it, and the
   slot's prompt no longer carries the cue, the cue is forgotten.
3. Either result is reported. A fall with the wait would show that one map applied again and again
   can still fail to hold two alternatives.

### What each outcome says for the prediction about substrate

Written under D-487 item 4 on 19 December 2026, before any download, in the form set down for Part
3 under D-477 item 3, with the changes of D-488 of the same day.

1. Huginn applies one block again and again, so it is a recurrent system in depth. The prediction
   about substrate in section 5 of the direction document says that it holds through a stable set,
   so that a push within the set's reach is undone within the wait.
2. The push is made at the first step of the wait and judged at a wait of 16, where gate 4 reads
   tiers 1 to 4. Tier 2 asks that the gap between the two answers is kept as well as that the push
   is undone. A block that draws every state to one point, as the paper's similar paths might, so
   fails tier 2 and is not read as a stable set.
3. Above chance means that the 95% interval of the margin at a wait of 16 lies above zero, as in
   Part 3. It is read on the same episodes as the tiers and is separate from gate 3, which is read
   at a wait of 4.

| the push and return at a wait of 16 | the answers after the wait | what is said of the prediction about substrate |
|---|---|---|
| gate 1, 2 or 3 stops the part | not read | nothing |
| no state can be read at a wait of 16 | any | nothing |
| passes | the margin at 48 at or above half the margin at 4, lower end at or above half | supports it, with no ceiling seen |
| passes | the margin at 48 below half the margin at 4, upper end below half | supports it at a wait of 16, and is against the no-ceiling prediction. Recorded as a set that holds and then drifts |
| passes | the margin at 48 with an interval that meets neither | supports it at a wait of 16, with the ceiling not judged |
| cannot be judged | any | nothing |
| does not pass | not above chance | nothing |
| does not pass | above chance, and tier 3 or tier 4 passes | against "recurrence alone gives a stable set" |
| does not pass | above chance, and neither tier 3 nor tier 4 passes | nothing |

The five rows that say nothing are those in which the part stops, the coordinate cannot be judged,
or the coordinate does not set the response. The first row is added to Part 3's six, so that a stop
at a gate is read in the table too. Cannot be judged has the meaning given with the tier 2 table of
the shared section: a stable set that leaves a quarter of the push would pass less than 80% of the
time at the measured spreads.

Under D-488 item 1 the no-ceiling test splits the row in which the push is undone. Its bar is the
one of this part's no-ceiling prediction above. That prediction is this part's own, from section 2
of the direction document, where one map applied at every step predicts no ceiling. It is not a
clause of the prediction about substrate, which speaks of a return within the wait. A miss of the
bar alone is not read as a drift, since with a short margin of 0.10 and nothing lost the bar passes
in only 54% of runs at 800 episodes and 72% at 1,600.

### What each outcome says for the five statements of the law

Written under D-488 item 2 on 19 December 2026, before any download. The statements are those of
section 5 of the direction document. Statements 3 to 5 are read only where tier 1 passes, since
otherwise there is no state to push or remove. Where a gate stops the part, no statement is read.

| statement | read by | if it passes | if it fails |
|---|---|---|---|
| 1. A system that holds a persistent state across a wait has that state readable along the coordinate during the wait | tier 1 at a wait of 16: the margin over chance, and the coordinate above the shuffle line and the planted bound | supports it: the answers are held across the wait and the state is readable along the coordinate | if the margin passes and the coordinate does not, against it for a state as large as the planted bound. A smaller state is not ruled out. If the margin fails, the system does not hold at 16 and statement 1 is not read |
| 2. The content held is the position of the persistent state | tier 1's separation of the two answers along the coordinate, together with statement 1. It has no reading of its own here | supports it together with statement 1: the two answers sit at separate positions | as for statement 1. Below the planted bound a failure says nothing |
| 3. The position of the state at the end of the wait sets the response | tier 3, the same reading as statement 4, as the frame states | supports it: moving the position moves the answers more than a random push of the same size | against it for this coordinate. Another part of the state may set the answer |
| 4. A push large enough to move the state moves the response | tier 3 across the push sizes, up to 3 noise units, the same reading as statement 3 | supports it: a push large enough moved the answers | against it for pushes up to 3 noise units along this coordinate |
| 5. Removing the state costs the response | tier 4 | supports it: removing the state costs more of the margin than a random removal | against it for this coordinate. The margin survives the removal, so it is carried elsewhere |

Statements 3 and 4 share one reading, so a pass or a failure of tier 3 counts for both. The table
says so in each of their rows.

Beside the table, described and not judged (D-488 item 3), statement 3 is also read with no push.
Within each pair and answer, the rate of the other answer is compared between the episodes whose
position at the end of the wait lies above the median, toward the other answer, and those below it.
It is reported with its interval over the 20 pairs, with no bar and no verdict, as the counterpart
of the mouse's end-position reading (D-444).

### Gates, in order

1. The check of size, memory and time.
2. Accuracy at 32 iterations with the cue in view, lower end at or above 0.90.
3. The margin at a wait of 4, lower end at or above 0.10, on 1,600 episodes.
4. Tiers 1 to 4 at a wait of 16, then the no-ceiling test.

### Time

Scaled from Gemma by size and by the number of layers applied, a pass takes about 6 s at 32
iterations and 11 s at 64. So 800 episodes to 64 iterations take about 2.4 hours, and gate 3 about 5
hours at 1,600. That passes four hours and needs its own ruling. None of it has been measured.

### What it cannot show

The slot sees the rest of the prompt at every step, so the map has an input. It is the same input at
every step and carries no answer, which is the case that Khona and Fiete call effectively
autonomous.

## Part 5. The trained counterpart, gemma-2-2b-it fine-tuned to hold

### Why

The mouse in these tasks was trained with water until it held. The fine-tuned model is its trained
counterpart, and the pretrained model of Parts 1 and 2 is the untrained counterpart. Neither is
called a control.

Three papers bear on what training can do here, and none of them tests holding an instruction.

1. Liu and colleagues 2022 (arXiv 2210.10749) train transformers to track the state of small
   machines. With standard training they find shortcuts that do not step through the sequence, and
   these fail on longer sequences. With written intermediate steps and attention that favours recent
   tokens they can be "guided towards learning recurrent (depth-T) solutions", which keep working.
2. Pfau and colleagues 2024 (arXiv 2404.15758) find that filler tokens can carry hidden computation,
   but that learning to use them "is difficult and requires specific, dense supervision to
   converge".
3. Goyal and colleagues 2023 (arXiv 2310.02226) find that pause tokens help when a model is both
   pretrained and fine-tuned with them. Fine-tuning alone "gives mixed results".

The first supports a block that limits how far back a token can look. The other two warn that
training after the fact may not be enough. Sussillo and Barak 2013 (doi 10.1162/NECO_a_00409) give
the method for the question that follows: they search networks trained on a task for fixed and slow
points, and read how the network works from the dynamics around them.

### What makes holding the only route

1. If only the cue is blocked, the tokens that have read it can still be looked up. The model could
   learn to read that store. So the block in training is the window arm of Part 2. The closing
   tokens and the first 4 tokens of the wait may read the cue. Every later token reads only the last
   8 tokens.
   The model is tested with the same limit (D-458 item 3). The limit is part of what makes it the
   trained counterpart: a mouse cannot look back at its instruction, and neither can this model, in
   training or in the test. The trained counterpart is thus the training and the limit together. The
   pretrained model is run with the limit as well, so that one comparison differs in the training
   alone.
2. The words of the wait must tell nothing about the answer. In training they are twenty words the
   pretrained model wrote for a different cue, with both words of the pair and their families
   masked.

### The training data

1. 300 new word pairs, 150 of opposites and 150 of unrelated words, each word one token. None is
   among the 20 pairs, and the code checks them against the sealed list of held-out words without
   printing any. The read and the held-out halves share their 20 pairs, so keeping the halves'
   prompts out is not enough, and the words have to be new.
2. 12 new templates, 6 for the copy task and 6 for the rule task. New passages and new wait texts.
   The lengths of the wait are 5 to 20 words.
3. 12,000 episodes, and at most 24,000. 30 of the 300 pairs are kept aside to decide when to stop.

### The method

1. The first step is a check that one training step fits in the 11.8 GB that the Mac gives its
   graphics processor. The weights take about 5.2 GB in 16 bits.
2. Low-rank adapters of rank 16 on the attention and feedforward weights of all 26 layers, about
   0.8 million numbers a layer. The model's own weights stay fixed.
3. AdamW at a learning rate of 1e-4, batches of 8, seed 20261217. The loss is on the answer token
   alone.
4. Training stops when the 30 pairs set aside reach 95% correct at two checks in a row, 2,000
   episodes apart, or at the limit.
5. One model is one trained animal. If it passes, two more seeds are trained and described.

### The bar before any readout

1. On the read half's 20 pairs, which it has never seen, accuracy under the training block has its
   lower end at or above 0.90, on 800 episodes.
2. The floor arm, where nothing can read the cue, has the upper end of its margin at or below 0.05.
3. The leak check of Part 2 passes.

If the model does not reach the first bar by the limit, the part stops and says so. The finding
would be that this training does not make this model hold across twenty words.

### The readouts

Parts 1 and 2 run on the fine-tuned model as on the pretrained one, with the same episodes, bars and
sizes of push in noise units. Both models are read with the lookback limit on, and the pretrained
model's own arms of Parts 1 and 2 stay beside it. This has three consequences. In Part 2 with an
instruction the window arm is the one that is judged here. In Part 2 with a free choice the prompt
is out of reach after the first tokens, so this is the hidden arm. In Part 1 the readings at the
slot do not change, since the slot reads itself alone, but the answer then has to pass through the
words of the gap, because the last word is more than 8 tokens away from the slot. One thing has to
be made again. The published lens belongs to the pretrained weights, so the word vectors are
computed for the new weights by the project's own route.

| reading | pretrained, the untrained counterpart | fine-tuned, the trained counterpart |
|---|---|---|
| accuracy with the cue in view |  |  |
| margin under the lookback limit at 5, 10 and 20 words |  |  |
| Part 1, tiers 1 to 4 |  |  |
| Part 2 free choice, tiers 1 to 4 |  |  |
| Part 2 instructed, tiers 1 to 4 |  |  |

Waits of 40 words, longer than any in training, are described. A state held by a repeated map should
last there. A shortcut learned for the trained lengths should not.

### Time

| step | time | basis |
|---|---|---|
| writing the training texts | 20 to 40 minutes | 5.8 s for 80 short lines in the rhyme test |
| training, 12,000 episodes | 1.2 to 1.8 hours, and up to 3.5 at the limit | a training step on two random layers of Gemma's shape, scaled to 26, took 0.36 s an episode of 100 tokens. Saving memory adds about half |
| the lens vectors | about 1.9 hours | 337 prompts at 20 s in the earlier check |
| Parts 1 and 2 again | 6 to 7 hours | the estimates of Parts 1 and 2 |

That is 10 to 13 hours in all, in runs that can be split. No single run passes four hours, but the
part as a whole does, so it needs its own ruling on that point. It runs on mains and needs no
download. The adapters take less than 0.1 GB.

### What it cannot show

1. A stable set that forms here was asked for by the training. The law asks only whether what forms
   is a stable set that sets the response, and not where it came from.
2. A failure may be a failure of this method and not of the model.
3. The training rewards the answer at the end. It does not reward a return after a push, so tier 2
   stays an open question even if the accuracy is perfect.

## The order and the time of all six runs

| order | run | time | download | what it waits for |
|---|---|---|---|---|
| 1 | Part 1, depth at the slot, second version | under 1 hour | none | mains power after gate 2, approved by D-461 |
| 2 | Part 2, free choice, Gemma | about 2 hours | none | mains power after gate 3, approved by D-460 |
| 3 | Part 2, instructed, Gemma | about 1 hour 40 minutes | none | its ruling |
| 4 | Part 5, training and Parts 1 and 2 again | 10 to 13 hours, in several runs | none | its ruling, and one on the length |
| 5 | Part 3, Mamba | about 2 hours 10 minutes | 5.49 GB | its ruling and room on the disk |
| 6 | Part 4, recurrent depth | 2.4 hours at 800 episodes and about 5 at 1,600 | 15.7 GB | its ruling, room on the disk, and one on the length |

All run on mains, except for the first gates that D-462 names. Each range is half to twice, since
none of these runs has been made. Llama's share of Part 2 comes on top: under an hour for the gates
that need no lens. If it passes them it needs its lens vectors, 2.4 to 2.8 hours, and about 2 hours
of pushes for each variant.

## What each download needs

Ruling D-436 holds new datasets back until the smoke test's arrays have left the Mac and the free
space is at least twice the download. The same rule is applied here to models. About 5.9 GB is free
today, and the arrays take 21.3 GB.

| part | download | free space the rule asks for | free once the arrays have left |
|---|---|---|---|
| 1 | none | none | does not apply |
| 2 | none, Llama's weights are on the Mac | none | does not apply |
| 3 | 5.49 GB | 11.0 GB | about 27 GB, enough |
| 4 | 15.7 GB | 31.4 GB | about 27 GB, too little |

## Tests of the amended statement, with noise (D-466)

Under D-466 one amendment covers statements 1 and 6, as a proposal: where the wait adds noise, a
system that holds a persistent state across the wait has a stable set, and a state without one does
not set the response. Three runs test it. Each has its bars written and simulated before it runs,
and each starts only on Aarushi's word by number.

| run | model | noise | readouts |
|---|---|---|---|
| A | gemma-2-2b-it, Part 2's instructed variant in the handover arm (D-467) | sampling at temperature 0.7, natural noise, with greedy decoding beside it | as in Part 2 |
| B | gemma-2-2b-it, the depth axis of Part 1's second version | state noise added at every layer of the band, 15 to 23, at declared sizes | the push, the return and the removal of Part 1 |
| C | Mamba-1.4B, the wait of Part 3 | the same noise added to the recurrent state at every filler step | the push, the return and the removal of Part 3 |

1. The sizes are in noise units and go up to Chen 2021's s over its wait. Its s is 1.12 noise units
   per root second and its delay is 1.7 s, so the noise over the wait is about 1.46 noise units.
   Spread over n steps it is 1.46 over the root of n at each step, about 0.49 for the 9 layers of
   run B. This reading is Claude's.
2. Part 1 as made stays the run with no added noise. In the forward model it keeps s of 0, and each
   injected size gains its own row (D-466 item 4).

Settled by D-467 to D-469:

1. Run A uses the opposite-word task in the handover arm, since the free choice ended at gate 1.
   Under sampling the deciding readout lets the model write on after the push with the same random
   draws, and the seed is 7 plus the episode's number. A stop at gate 3 is a result.
2. Item 1 above mixed two units. Chen 2021's s is in the forward model's own unit, where the two
   stable points sit at -1 and 1, so the noise over its wait, 1.46, is 0.73 of the gap between the
   answers. Run B's sizes are therefore shares of Gemma's own gap of 4.28 noise units: 0.25, 0.5,
   0.75, 1 and 1.5. Run C's are 0.5 and 1 of Mamba's gap, measured by Part 3.
3. The size nearest the mouse's ratio decides: 0.75 of the gap in run B and 0.5 in run C. Rows at
   3, 6 and 9 noise units are simulated only.
4. The bars, the simulated pass rates and run A's precisions are in
   `docs/lm/2026-12-18_noise_runs_bars.md` on the working branch of #251.

Settled by D-472 to D-475:

1. Run A stopped at gate 1 under both decodings. The opposite is kept at 5 words (0.96 to 0.97) and
   largely lost by 20 with nothing blocked, so the loss is not from sampling. Run A says nothing
   about the amendment (D-472 item 1).
2. Run B's sweep is the record (D-475 item 1). At every size from 0.25 to 1.5 of the gap a state is
   held, keeps about 0.85 of a push, and sets the answer. The margin falls from 0.195 to 0.085
   (0.045 to 0.125). Tier 3 passes at 0.25 and 0.5 and fails from 0.75. The margin sits below the
   twins' prediction at every size above 0.25, recorded as a limit of the twins. Noise of 1.5 of the
   gap off the pair's plane leaves the margin at 0.196, and noise in the whole state at 0.75 lowers
   it to 0.098.
3. At the deciding size, 0.75 of the gap, tier 1 passes, tier 2 fails with the limit at a narrowing
   gap beside it, tier 3 fails at every push size and tier 4 passes (D-473 item 1). Under noise the
   pushes move the answers about half as much as at noise 0 and no longer reach tier 3's bar of
   0.20. This is recorded as a finding not explained (D-473 item 3).
4. The D-466 amendment is recorded as not supported on Gemma's depth axis at the deciding size, 0.75
   of the gap, and the sizes described from 0.25 to 1.5 read the same way, against both clauses at
   each (D-475 item 2).
5. Two further sizes, 2 and 3 of the gap, run on mains as description only, to locate where a
   carried state stops setting the answer, with no bar and no verdict (D-475 item 3).
6. Run B took 3 hours 48 minutes against 2 hours 35 minutes estimated, 3 hours 28 minutes of it off
   mains (D-475 item 5). The reports are `reports/lm/wait_axes/run_a.md` and
   `reports/lm/wait_axes/run_b.md` on the working branch of #251.

Settled by D-476:

1. Sizes 2 and 3 of the gap are recorded as description only. About 0.84 of a push is left at layer
   23 at both. The margin is 0.075 (0.037 to 0.113) and 0.055 (0.017 to 0.093), the removal still
   costs more than a random move, a push of 3 units moves 0.086 and 0.054 more answers than random,
   and the tier 1 score is 0.209 against a line of 0.174 at 3 times the gap.
2. On Gemma's depth axis the margin stays above zero, and the removal costs more than a random move,
   through 3 times the gap, so the margin's zero lies beyond the sweep. By tier 3, the criterion
   behind the twins' range of 1.4 to 2.1, the answers stop clearing the bar between 0.5 and 0.75 of
   the gap, earlier than the twins. The twins' margin is higher than measured at every size above
   0.25. This is recorded as a limit of the twins' noise model, with the proposal, not a finding,
   that the chain loses more of its margin to injected noise than the random-walk accumulation the
   twins assumed, while the share of a push it carries, about 0.84, does not change with the noise.
3. The sweep ends at 3 times the gap, with no further sizes.
4. The proposal below stands as a proposal awaiting a ruling. Mamba, Part 3, is its next test and
   waits for the arrays to leave the Mac.

Ruled under D-487 of 19 December 2026: the proposal below was adopted, in the wording of the draft
of section 5 further down.

Proposed under D-475 item 4. This awaits a ruling on section 5 of the direction and is not written
into the law:

1. Statements 1, 3 and 6 move from statements of the law to a prediction about substrate.
2. The law keeps as its statements that a system holding a persistent state across a wait has such
   a state readable during the wait, that its position at the end of the wait sets the response,
   that a push large enough to move it moves the response, and that removing it costs the response.
3. Statement 2 is rewritten as "the content held is the position of the persistent state", and
   statement 4 as "a push large enough to move the state moves the response".
4. The prediction beside the law: a recurrent system holds through a stable set, a feedforward chain
   holds by carrying until its length runs out, and the two differ in how a push is handled, which
   tier 2 measures.

Recorded beside the proposal, the full-gap push in run B:

| share of the gap | 0 | 0.25 | 0.5 | 0.75 | 1 | 1.5 |
|---|---|---|---|---|---|---|
| right with no push | 0.700 | 0.695 | 0.650 | 0.625 | 0.608 | 0.585 |
| right after a full-gap push | 0.265 | 0.300 | 0.350 | 0.384 | 0.396 | 0.433 |

## What D-458 to D-466 settled, and what is open

Settled on 17 December 2026:

1. The first version of Part 1 is recorded as a test of whether the answer outshines the cue at the
   cue word. Part 1 is not closed, and its second version takes over, with gate 2 as ruled in D-461.
   The median decides its tier 2.
2. Part 2 keeps both free-choice arms, and the free choice may run. With an instruction it is judged
   on the handover arm, and a stop at the margin gate is a result.
3. Part 5 trains and tests with the lookback limit, on word pairs outside the 20.
4. Part 3 is the test of statement 6, after a direct test of the stable set across the full stack.
   Its margin at 64 tokens is a result and not a gate.
5. The first gates of Part 1's second version and of Part 2 may run on battery, and all else on
   mains (D-462).
6. Part 1's cut is the first layer from 13 to 20 that passes gate 3, and Part 2 writes under the
   changed prompts and masks (D-463).
7. Gate 1 of Part 2 with a free choice is read past tokens without a letter, since 99.5% of the top
   tokens are markup or punctuation. Gate 2 is recorded at 19 of 20 pairs (D-464). Read that way,
   gate 1 fails at 0.74, and the free choice ends at gate 1.
8. Part 1's second version is the record for gemma-2-2b-it on the depth axis. The state is carried,
   not returned (D-465).
9. Statements 1 and 6 as written are falsified there. One amendment covers both, as a proposal. It
   is tested by three runs with noise, each with bars written first, and Part 3 stays the
   deterministic test (D-466).

Open, for Aarushi:

1. Whether the median also decides tier 2 in Parts 2 to 5. Claude recommends it, so that the parts
   can be compared.
2. Whether "above chance" in Part 3 means above zero, as written, or above 0.10.
3. Whether Part 2 runs in Llama if Gemma stops at a gate. Claude recommends that it does not.
4. Whether Part 5 runs if Part 2 shows that the pretrained model holds already. Claude recommends
   yes, since the comparison is the point of it.
5. The start of the instructed half of Part 2 and of Parts 3 to 5, by number, with the downloads of
   Parts 3 and 4.
6. The tag names and the order of scoring the held-out halves.
7. The bars of the three runs with noise, which Claude drafts and simulates before each, and the
   start of each by number.

## A draft of section 5, adopted under D-487

Written under D-477 of 19 December 2026 from the proposal of D-475 item 4, and held until the
ruling after Part 3. Under D-487 of the same day it was written into section 5 of
`docs/direction_2026-12-14.md` word for word. There the prediction's last sentence is replaced by
the record of the mouse, Gemma and Mamba, a sentence on the readable halves is added, and the six
earlier statements are kept as a record.

The law, a hypothesis to be tested:

1. A system that holds a persistent state across a wait has that state readable along the
   coordinate during the wait.
2. The content held is the position of the persistent state.
3. The position of the state at the end of the wait sets the response.
4. A push large enough to move the state moves the response.
5. Removing the state costs the response.

Beside the law, a prediction about substrate, to be tested: a recurrent system holds through a
stable set, so that a push within the set's reach is undone within the wait. A feedforward chain
holds by carrying the state, so that a push is not undone and holding ends when the chain does.
Which a system does is measured by the return after a push, tier 2 of the frame. The mouse (Chen
2021) is fitted as the first kind. Gemma 2 2B across depth is measured as the second. Mamba, a
recurrent model whose equations predict fading without return, is the test of whether recurrence
alone gives a stable set.

## Papers

1. Gurnee et al. 2026, arXiv 2607.15495. Read in part: sections 2 and 4.1 to 4.3.
2. Sinii et al. 2025, arXiv 2509.06608. Read in part: section 4.
3. Geiping et al. 2025, arXiv 2502.05171. Read in part: sections 3, 5.3, 6.1 and 7.
4. Khona and Fiete 2022, doi 10.1038/s41583-022-00642-0. Read in part, in the authors' version.
5. Wei et al. 2022, arXiv 2201.11903. The abstract.
6. Merrill and Sabharwal 2023, arXiv 2310.07923. The abstract.
7. Lindsey et al. 2025, On the Biology of a Large Language Model, Transformer Circuits Thread, 27
   March 2025. Read in part: the section on poems.
8. Maar et al. 2026, arXiv 2601.20164. Read in part, for the rhyme test.
9. Turpin et al. 2023, arXiv 2305.04388. Read in part: the abstract and the introduction.
10. Liu et al. 2022, arXiv 2210.10749. Read in part: the abstract and section 5.
11. Pfau et al. 2024, arXiv 2404.15758. Read in part: the abstract, the introduction and section
   4.3.
12. Goyal et al. 2023, arXiv 2310.02226. Read in part: the abstract and sections 3.2 and 4.3.
13. Sussillo and Barak 2013, doi 10.1162/NECO_a_00409. The abstract.
