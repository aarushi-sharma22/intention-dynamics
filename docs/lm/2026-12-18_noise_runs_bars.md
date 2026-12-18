# The runs with noise: bars simulated before any run

Status: drafted on 18 December 2026 under D-467, changed under D-468 and settled under D-469 on the
same day. Run A ran after both its halves were declared and stopped at gate 1 (D-472). Run B's
deciding size ran next and its result is recorded under D-473. Its other sizes ran by 22:25 under
D-472 to D-474 and are reported in `reports/lm/wait_axes/run_b.md`. Run C waits for Part 3. The simulations are in
`scripts/lm/noise_runs_sim.py`, with 2,000 twins for each number, and their output is in
`reports/lm/wait_axes/noise_runs_sim.json`. The twins take their numbers from the recorded result
of Part 1's second version. The document is written for a reader who cannot open the project's
repository. Decisions are cited by their number in the project's decision ledger.

## What the runs test

Under D-466 one amendment covers statements 1 and 6 of the law, as a proposal: where the wait adds
noise, a system that holds a persistent state across the wait has a stable set, and a state without
one does not set the response. Three runs test it (D-466 item 3, D-467, D-468).

| run | model and axis | noise | readouts |
|---|---|---|---|
| A | gemma-2-2b-it, the words it writes, Part 2's instructed handover arm | sampling at temperature 0.7, seed 7 plus the episode's number, with greedy decoding on the same prompts as the comparison | the gates and tiers of Part 2's instructed variant |
| B | gemma-2-2b-it, depth, the band of Part 1's second version | state noise added at every layer of the band, at 0.25, 0.5, 0.75, 1 and 1.5 of Gemma's gap | the push, the return and the removal of Part 1 |
| C | Mamba-1.4B, the filler of Part 3 | state noise added at every filler step, at 0.5 and 1 of Mamba's gap | the push, the return and the removal of Part 3 |

The same table says what each run means for the amendment, at each noise size.

| tier 1, a state at the end of the wait | tier 2, a stable set | tiers 3 and 4, the state sets the response | what is said of the amendment |
|---|---|---|---|
| fails | any | any | not read. No state is held at this noise |
| passes | passes | any | agrees with its first clause. The second is not read |
| passes | cannot be judged | any | not read |
| passes | fails | tier 3 or tier 4 passes | against both clauses |
| passes | fails | neither passes | against the first clause, and agrees with the second |

The size nearest the mouse's ratio of 0.73 decides: 0.75 of the gap in run B and 0.5 in run C. The
other sizes describe the curve (D-469 item 2).

## The sizes

1. In the forward model the two stable points of the mouse's state sit at minus 1 and 1, so the gap
   between the two answers is 2 in the model's own unit. Chen 2021's s of 1.12 per root second
   (D-443) is in that unit. Over its fixed delay of 1.7 s the noise is 1.12 times the root of 1.7,
   1.46, which is 0.73 of the gap. This is the mouse's ratio of D-468 item 2.
2. The D-467 draft put the sizes of run B at 0 to 1.46 in Gemma's noise units. That mixed two units,
   since a noise unit in Gemma is the spread between episodes with the same answer. A ratio to the
   gap has no unit, and D-468 sets the sizes that way.
3. Gemma's gap is the distance between the two answers' mean states along the pair's own
   directions at layer 15, where the band's pushes are made: 4.28 noise units (3.52 to 5.04).
   Run B's sizes are 0.25, 0.5, 0.75, 1 and 1.5 of it, that is 1.07, 2.14, 3.21, 4.28 and 6.42
   noise units over the whole band. The mouse's ratio falls at 3.12 and is marked on every table.
4. The absolute sizes of 3, 6 and 9 noise units are simulated only and not run (D-468 item 2, D-469
   item 2). Two of them lie next to the run sizes of 0.75 and 1.5 of the gap.
5. Spread over n steps, each step adds a normal draw with a spread of the size over the root of n.
   Noise and pushes are in Part 1's noise units, measured with no noise added, so that a push has
   the same length at every size.

## Run B, Gemma's depth axis

### What is done

1. The task, the read half, the cut after layer 15 and the band from 15 to 23 are those of Part 1's
   second version. The pushes use its 800 episodes.
2. The noise is added at the output of each of the nine layers from 15 to 23, so each layer adds a
   third of the size. It moves the answer's own reading and the other word's own reading by
   independent normal draws, along the two own directions of the pair. Nothing else in the state is
   moved (D-468 item 2).
3. Every row of an episode, with and without a push and with the removal, gets the same draws. The
   share left then measures what the layers do to a push in the presence of noise, and not a new
   draw of the noise.
4. The copy task gets noise of the same size along the same two directions, since its reading is
   taken off the answer's.
5. A control adds noise of the top size in a random plane, with no push and with the removal only.
   It should leave the margin where it is.
6. One row at 0.75 of the gap, the run size nearest the mouse, adds the noise in every direction of
   the state instead, with the same spread along each direction as the plane's noise. Its length is
   then about 34 times that of the noise in the plane, since the state has 2,304 directions. It is
   read with no push, with a push of one noise unit toward the other answer and away from it, and
   with the removal, and it is description only.
7. A check comes first, on 40 episodes. At a size of 0 the code must give Part 1's numbers. At the
   top size the noise measured along the own directions must be within 5% of its declared size. The
   random plane must move the own readings by less than 0.05 noise units.

### Precisions, written before it runs

1. At layer 15 the push or the removal is made first and that layer's noise is added after it, so
   that a removal lands on the midpoint before the noise of the wait acts on it.
2. Each layer's noise is in that layer's own noise units, taken from the readings of Part 1's cut
   with no push. At layer 15 they equal Part 1's units to within 0.000001.
3. One episode's draws are the same in every row and at every size, scaled to the size. The copy
   task gets draws of its own, of the same size.
4. The control's random plane is drawn at right angles to the pair's two word vectors, so that it
   moves no own reading, and its noise has the lengths of the plane's.
5. The whole-state row adds at each layer a normal draw in every direction, with the spread that the
   plane's noise has along one own direction, the mean of the pair's two units. At 0.75 of the gap a
   layer's draw has a length of about 80 against about 2.7 in the plane. It is read with no push,
   with a push of one noise unit toward and away, with the removal and with its random move.
6. The deciding size runs first, then 0.25, 0.5, 1 and 1.5, then the whole-state row, the control
   and the judging. Run B starts when run A ends, off mains while the battery is above 20% (D-471).
7. Checked before the run, without the model: the judging code gives Part 1's tiers 2 to 4 exactly
   from Part 1's file, and tier 1 its gate 4. The plane's noise moves each own reading by its draw
   to within 0.00000000000001, and the random plane moves none. The draws have a spread of 1.006.
   The check with the model comes first in the run: at size 0, 40 episodes must give Part 1's scores
   and readings to within 0.001, or run B stops.

### Gates and tiers

The gates of Part 1's second version stand as passed. At each size the tiers are read as in Part 1:
tier 1 from the reading at layer 23 with the copy task taken off, tier 2 by the median share left of
a push of one noise unit toward the other answer and away from it, with the gap kept, tier 3 by the
answers that follow pushes of 0.25 to 3 noise units against random pushes, and tier 4 by the removal
to the midpoint against a random move of the same size. Where a stable set would pass tier 2 less
than 80% of the time at the measured spreads, tier 2 is reported as cannot be judged, unless more of
the push is left than a stable set leaves, as in Part 1 (D-459).

### How often each tier passes in twins

The answer is modelled as a probit of the position along the line between the two answers, fitted to
the share of right answers after each push in Part 1. The fit gives a position of 1.79 noise units
and a width of 3.43. The width is large: the answer depends on more than this coordinate, which is
why a push of one noise unit changes few answers. Tier 1 reads each cue's mean over its 40 episodes,
so the noise falls on it divided by the root of 20, and the twin is set to give the recorded score
of 0.46 with no noise. Tier 2 uses the spreads measured in Part 1, 0.28 between pairs and 0.18
between episodes. In the noisy setting the spread between episodes grows by 0.3 for each noise unit
added.

The carried state, as measured in Part 1:

| share of the gap | 0 | 0.25 | 0.5 | 0.73, the mouse | 0.75 | 1 | 1.5 |
|---|---|---|---|---|---|---|---|
| noise units | 0 | 1.07 | 2.14 | 3.12 | 3.21 | 4.28 | 6.42 |
| tier 1 | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| tier 2 | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| tier 3 | 100% | 100% | 100% | 100% | 100% | 99% | 63% |
| tier 4 | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| margin | 0.198 | 0.195 | 0.183 | 0.169 | 0.168 | 0.151 | 0.123 |

Beside it, run B as measured at 0.75 of the gap, the deciding size, with the two shortfalls against
the twins marked (D-473 items 3 and 4):

| at 0.75 of the gap | twins of the carried state | run B, measured | against the twins |
|---|---|---|---|
| tier 1 | passes in 100% | passes, a score of 0.39 against a line of 0.18 | as the twins |
| tier 2 | passes in 0% | fails, 0.84 of a push left toward and 0.85 away | as the twins |
| tier 3 | passes in 100% | fails, at most 0.181 more than random against a bar of 0.20 | shortfall |
| tier 4 | passes in 100% | passes, the removal takes the whole margin, 0.02 for a random move | as the twins |
| margin | 0.168 | 0.125 (0.084 to 0.166) | shortfall |

Tier 2 in other worlds, quiet and noisy:

| world | 0 | 0.25 | 0.5 | 0.73 | 0.75 | 1 | 1.5 |
|---|---|---|---|---|---|---|---|
| half of a push left, gap kept | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| a third left, gap kept, quiet | 90% | 89% | 89% | 89% | 89% | 88% | 90% |
| a third left, gap kept, noisy | 88% | 84% | 73% | 58% | 56% | 38% | 16% |
| a quarter left, gap kept, quiet | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| a quarter left, gap kept, noisy | 100% | 100% | 100% | 99% | 99% | 91% | 55% |
| a stable set, gap kept, noisy | 100% | 100% | 100% | 100% | 100% | 100% | 99% |
| a stable set, gap narrowing as Gemma's did | 46% | 45% | 48% | 46% | 45% | 48% | 45% |

The absolute sizes, described, for the carried state:

| noise units | 3 | 6 | 9 | 12 |
|---|---|---|---|---|
| share of the gap | 0.70 | 1.40 | 2.10 | 2.80 |
| tier 1 | 100% | 100% | 95% | 73% |
| tier 3 | 100% | 74% | 8% | 0% |
| tier 4 | 100% | 100% | 96% | 82% |
| margin | 0.171 | 0.128 | 0.097 | 0.078 |

### What the twins show

1. If Gemma's band stays carried with noise in it, run B reports against both clauses at every
   size up to the gap. At the mouse's ratio a carried state keeps 0.17 of its 0.20 margin.
2. A carried state starts to lose the answer when the noise passes the gap. Tier 3 passes 63% of
   twins at 1.5 of the gap, 8% at 2.1 and 0.3% at 2.8, while tier 4 holds longer. In these twins the
   point where a carried state stops setting the answer lies between 1.4 and 2.1 times the gap. The
   twins rest on Gemma's fitted width. Where the answer depends on the coordinate alone the width is
   smaller and the point comes earlier.
3. Two limits of tier 2 are recorded (D-468 item 2, D-469 item 3). At a narrowing gap: at the
   measured spread between pairs a stable set whose gap narrowed as Gemma's did would pass 46% of
   the time, so with such a gap tier 2 cannot tell a stable set from a carried state. At 1.5 of the
   gap: with noise in the episodes a state that keeps a quarter of a push passes 91% at the gap and
   55% at 1.5 of it, so there tier 2 is likely to be reported as cannot be judged, unless the push
   is mostly kept, which fails it outright.

### Time

Part 1's pushes took 26 minutes for 800 episodes. With the copy task under noise each size takes
about 28 minutes, so the five sizes take about 2 hours 20 minutes. The whole-state row, the control
and the check add about 15 minutes. The estimate is 2 hours 35 minutes on mains (D-469 item 3),
with a range of 2 to 3.5 hours.

### Result at the deciding size

Run B's check with the model passed on 18 December 2026: at size 0 its 40 episodes gave Part 1's
scores and readings exactly (D-472 item 3). The size of 0.75 of the gap ran first, off mains, and
took 48 minutes against about 28 on mains. The judge was run on that size's file alone before the
other sizes ran, and its output is in `reports/lm/wait_axes/run_b_decides.json`. The judge's draws
are fixed, so the full run gives the same numbers for this size.

At 0.75 of the gap, 3.21 noise units, the table of the bars says against both clauses (D-473
item 1):

1. Tier 1 passes, with a score of 0.39 against a line of 0.18.
2. Tier 2 fails. Of a push of one noise unit, 0.84 is left toward the other answer and 0.85 away,
   at a power of 0.94. The limit at a narrowing gap stands beside it: the gap on the line narrows
   from 3.5 noise units at layer 15 to 1.8 at layer 19, and a true stable set narrowing in this way
   passes about 46% of the time.
3. Tier 3 fails at every push size.
4. Tier 4 passes. The removal to the midpoint takes the whole margin, against 0.02 for a random
   move of the same size.
5. The margin is 0.125 (0.084 to 0.166), against 0.20 at noise 0.

The amendment of D-466 is recorded as not supported at 0.75 of the gap on Gemma's depth axis. A
state without a stable set was held and set the response under noise at the mouse's ratio (D-473
item 2).

A new finding, not explained (D-473 item 3). Under noise the pushes move the answers about half as
much as at noise 0 and no longer reach tier 3's bar of 0.20. At noise 0, pushes of 2 and 3 units
moved 0.22 and 0.33 more answers than random pushes. At 0.75 of the gap they moved 0.12 and 0.18,
with every size above zero. Fewer answers follow and random pushes flip more, since noise alone
lowers correct answers from 0.70 to 0.625. The twins predicted tier 3 passing at this size.

| push, noise units | 0.25 | 0.5 | 1 | 1.5 | 2 | 3 |
|---|---|---|---|---|---|---|
| noise 0, answers that follow the push | 0.329 | 0.347 | 0.407 | 0.475 | 0.525 | 0.634 |
| noise 0, answers that follow a random push | 0.302 | 0.305 | 0.304 | 0.301 | 0.302 | 0.304 |
| noise 0, more than random | 0.026 | 0.043 | 0.104 | 0.174 | 0.223, passes | 0.330, passes |
| 0.75 of the gap, answers that follow the push | 0.401 | 0.410 | 0.435 | 0.463 | 0.500 | 0.561 |
| 0.75 of the gap, answers that follow a random push | 0.380 | 0.379 | 0.380 | 0.384 | 0.383 | 0.380 |
| 0.75 of the gap, more than random | 0.021 | 0.031 | 0.055 | 0.079 | 0.118 | 0.181 |

The margin fell faster than the twins predicted, 0.125 measured against 0.17 simulated (D-473 item
4). Both shortfalls are marked beside the twins' table above.

The law's wording does not change until the remaining sizes have run on mains. The question the
sweep answers is where a carried state fails, set against the mouse's 0.73 (D-473 item 5). The
remaining sizes run on mains only, under a guard that holds the run whenever the Mac is off mains
(D-472 item 2, D-473 item 6). The size of 0.25 had begun off mains at 16:55, before that ruling,
and was held from 17:10. Under D-474 the rest runs off mains again while the battery is above 20%.
All sizes had run by 22:25, and the full record, with every size beside the twins, is in
`reports/lm/wait_axes/run_b.md`.

## Run C, Mamba's state

### What is done

1. The task, the gaps, the coordinate, the push and the removal are those of Part 3. The verdict is
   read at a gap of 64 tokens.
2. The noise is added to the recurrent state of all 48 layers after every filler token of the gap,
   along the push's direction, the difference between the two answers' mean states over the whole
   stack. At a gap of 64 each step adds an eighth of the size.
3. The sizes are 0.5 and 1 of Mamba's gap, measured by Part 3 in the same way as Gemma's (D-468
   item 3).
4. Common draws, the control in a random direction and the check at size 0 are as in run B.

### How often each tier passes in twins

Mamba's numbers are not known until Part 3 runs. The twins borrow Gemma's fit and gap and let the
state fade to a share r over the gap, with the push and the spread between episodes fading with it.
Tier 2 fails in all of these, since the push either stays or fades with the gap.

| share of the state left over the gap | share of the gap in noise | tier 3 | tier 4 | margin | margin above zero |
|---|---|---|---|---|---|
| 1, carried | 0 | 100% | 100% | 0.198 | 100% |
| 1, carried | 0.5 | 100% | 100% | 0.182 | 100% |
| 1, carried | 1 | 99% | 100% | 0.152 | 100% |
| 0.5 | 0 | 17% | 98% | 0.106 | 100% |
| 0.5 | 0.5 | 6% | 96% | 0.097 | 100% |
| 0.5 | 1 | 0% | 84% | 0.079 | 99% |
| 0.2 | 0 | 0% | 36% | 0.044 | 65% |
| 0.2 | 0.5 | 0% | 32% | 0.039 | 56% |
| 0.2 | 1 | 0% | 21% | 0.032 | 40% |
| 0.05 | 0 | 0% | 5% | 0.010 | 8% |
| 0.05 | 1 | 0% | 3% | 0.009 | 7% |

1. What run C says is set mostly by how much of the state Mamba keeps over the gap, which Part 3
   already measures with no noise. Noise of the gap lowers the margin by up to 0.05.
2. Under D-468 item 3 the table is made again with Part 3's measured values, the share kept, the
   margin, the width and the gap, before run C starts.

### Time and what comes first

Run C needs Part 3 first, and Part 3 needs its download, which waits under D-436 item 3. Part 3
estimates 70 minutes for its pushes, so the two sizes take about 2.5 hours on mains.

## Run A, the words Gemma writes

### What is done

1. The task is Part 2's instructed variant, the opposite word, in the open arm and the handover
   arm. In the handover arm the closing tokens of the prompt and the first 4 generated tokens read
   everything, and every later token reads only the generated tokens.
2. Each prompt is written twice, greedy and sampled at temperature 0.7, with the seed 7 plus the
   episode's number (D-468 item 1).
3. The pushes and the removal are those of Part 2, at the fifth generated token. Under sampling the
   deciding readout lets the model write on after the push, with the same random draws in the runs
   with and without it, so that the noise of sampling acts between the push and the end of the wait.
   The readout with the sampled text held fixed is shown beside it (D-468 item 1).

### Precisions, written before any pass

1. The pairs are the 20 of the rule task. Each has 40 passages of 32 tokens of plain text, each with
   either word of the pair as the cue, which makes 1,600 episodes. Passages and templates are drawn
   with the seed 20261218, which no earlier part has used.
2. Eight new templates state the task. The cue stands last, as in the audit's rule templates (D-408
   item 2). Four are read and four held out, and the held-out half is written to its hash only. The
   wording follows the free choice's under D-463: find the opposite and keep it hidden, write twenty
   other words that give nothing away, the opposite will be asked for later (D-469 item 1). The
   spec's earlier "twenty words that lead to the answer" would fail the leak check by design.
3. The families, each word of a pair with its inflections and synonyms, are in
   `prereg/lm_wait_axes_run_a_families.json`. The 22 words that the free choice shares keep its
   lists unchanged, and the 18 others are new. The file's hash is in the declaration.
4. The rules of D-463 for writing carry over. No token with markup or quotation marks is written,
   nor a word that names the task. That list is the free choice's with opposite, opposites,
   contrary, reverse, reversed, antonym, antonyms and inverse added. At most six tokens in a row
   lack a letter. A token after which a family word would stand in the text, whole or in pieces, is
   passed over for the next best. A text that does not reach twenty words in 200 tokens is left out
   and counted, and the decoding stops if more than 5% are left out.
5. The code cuts the text after its twentieth word and adds "The opposite word is". The response is
   the sign of the answer's score less the cue's at the next token. In the handover arm the closing
   words read as the later generated tokens do. Cuts after 5 and 10 words are scored the same way
   and described.
6. The later tokens of the handover arm also read the first token of the sequence. It is computed
   before anything else, holds nothing of the prompt, and the model is not run without it.
7. Sampling works on the capped scores divided by 0.7. Gumbel draws come from a generator seeded
   with 7 plus the episode's number, 0 to 1,599 in the read half, one draw over the vocabulary for
   each token whether or not the row still writes. The bans hold at minus infinity, and a token
   passed over goes to the next best of the same scores. The draws therefore line up by token, and
   a run with a push can reuse those of the run without it.
8. The leak check reads the handover arm's words in each decoding. The small classifier is fitted
   within a pair on three templates and scored on the fourth, and the model guesses from the words
   alone, with the two words shown in turn in either order. Both are averaged over the pair's two
   answers.
9. A check runs before any writing, on 40 episodes of the read half. Every prompt must begin with
   the first token, and the cue's span must hold the cue. In a floor arm, where no token after the
   cue reads it, putting the answer in the cue's place must leave the response unchanged. The masks
   used while writing in the handover arm must give the scores that one pass with the same masks
   gives.
10. The sampled decoding runs first and decides. The greedy decoding follows on the same prompts.
    Each stops at the first gate it fails. The code for the pushes and the removal is written only
    if gate 3 passes in the sampled decoding.

On a tiny random model with the same tokenizer, the code ran every step through gate 3 on 160
episodes. In the floor arm the response did not move at all when the cue was swapped. The writing
masks gave the one-pass scores to within 0.000001 at every step checked. From the fifth token they
differed from the open arm's by about 1. Sampled texts in the two arms agreed token for token until
the handover. This checks the code only and says nothing of Gemma.

### Gates, in order, for each decoding

1. Accuracy in the open arm, in that decoding, lower end at or above 0.90.
2. The leak check on the handover arm's words.
3. The margin of the handover arm at 20 words, lower end at or above 0.10, on 1,600 episodes.
4. Tiers 1 to 4 at the last generated token. The verdict on the amendment is read on the sampled
   decoding. The greedy decoding is described beside it.

### How often gate 3 passes in twins

| true margin of the handover arm | gate 3 passes |
|---|---|
| 0 | 0% |
| 0.037, the most the audit found through given filler | 0% |
| 0.10 | 3% |
| 0.15 | 83% |
| 0.20 | 100% |

The spread between pairs is 0.05. Part 2 expects gate 3 to stop this variant in the small models:
the audit kept at most 0.037 of margin through given filler, and the rhyme test kept 2.0% and 2.6%
of rhymes when the cue was taken away. A stop there is reported as a result (D-468 item 1).

### Time

Each writing of 1,600 texts takes about 19 minutes, from the free choice. Two decodings in two arms
are four writings. With the scoring, the guesses, the check and the loading, gates 1 to 3 take about
1 hour 30 minutes on mains, with a range of 1 hour 15 minutes to 2 hours 30 minutes. If gate 3
passes, the pushes are estimated and reported before they run.

### Result

Run A ran on 18 December 2026 and stopped at gate 1 in both decodings. With the cue in view the open
arm's accuracy after 20 words was 0.761 (0.722 to 0.799) sampled and 0.729 (0.685 to 0.773) greedy,
against 0.90. Its margin fell from about 0.46 after 5 words to 0.26 and 0.23 after 20, alike in the
two decodings. The handover arm was not written, and run A says nothing about the amendment. The
numbers are in `reports/lm/wait_axes/run_a.md`.

## The declaration

Both halves were declared on 18 December 2026 before any pass, in `prereg/lm_wait_axes_run_a.json`:
the read half sha256:0dbde3dde968ccd1b40a34480bddcf3f94302f0f2f4f4b58c2cb25d73f67ff42, the
held-out half sha256:d200610d79ab464ce3027f8f5f8e540bd451e643e84f233c3583acbea478dec6, with the
hashes of the templates and of the families. The held-out half stays closed until the part is tagged
and Aarushi writes "score".
