# The runs with noise: bars drafted and simulated before any run

Status: a draft of 18 December 2026, written under D-467 for Aarushi's ruling. Nothing has run and
no model was loaded. The simulations are in `scripts/lm/noise_runs_sim.py`, with 2,000 twins for
each number, and their output is in `reports/lm/wait_axes/noise_runs_sim.json`. The twins take
their numbers from the recorded result of Part 1's second version. The document is written for a
reader who cannot open the project's repository. Decisions are cited by their number in the
project's decision ledger.

## What the runs test

Under D-466 one amendment covers statements 1 and 6 of the law, as a proposal: where the wait adds
noise, a system that holds a persistent state across the wait has a stable set, and a state without
one does not set the response. Three runs test it (D-466 item 3, D-467).

| run | model and axis | noise | readouts |
|---|---|---|---|
| A | gemma-2-2b-it, the words it writes, Part 2's instructed handover arm | sampling at temperature 0.7, seed 7, with greedy decoding on the same prompts as the comparison | the gates and tiers of Part 2's instructed variant |
| B | gemma-2-2b-it, depth, the band of Part 1's second version | state noise added at every layer of the band | the push, the return and the removal of Part 1 |
| C | Mamba-1.4B, the filler of Part 3 | state noise added at every filler step | the push, the return and the removal of Part 3 |

The same table says what each run means for the amendment, at each noise size.

| tier 1, a state at the end of the wait | tier 2, a stable set | tiers 3 and 4, the state sets the response | what is said of the amendment |
|---|---|---|---|
| fails | any | any | not read. No state is held at this noise |
| passes | passes | any | agrees with its first clause. The second is not read |
| passes | cannot be judged | any | not read |
| passes | fails | tier 3 or tier 4 passes | against both clauses |
| passes | fails | neither passes | against the first clause, and agrees with the second |

The verdict of a run is read at its largest noise size, which is the noise of the mouse's wait. The
smaller sizes describe how the readings change with noise and decide nothing.

## The sizes

Chen 2021 has s of 1.12 noise units per root second (D-443), and its delay is a fixed 1.7 s. The
noise over its wait is therefore 1.12 times the root of 1.7, which is 1.46 noise units. The sizes
are 0, 0.37, 0.73, 1.10 and 1.46 noise units over the whole wait, in quarters of that. Spread over n
steps, each step adds a normal draw with a spread of the size over the root of n. A noise unit is
the spread of the coordinate between episodes with the same answer, as in each part.

## Run B, Gemma's depth axis

### What is done

1. The task, the read half, the cut after layer 15 and the band from 15 to 23 are those of Part 1's
   second version. The pushes use its 800 episodes.
2. The noise is added at the output of each of the nine layers from 15 to 23, so each layer adds a
   third of the size. It moves the answer's own reading and the other word's own reading by
   independent normal draws, along the two own directions of the pair. Nothing else in the state is
   moved.
3. Every row of an episode, with and without a push and with the removal, gets the same draws. The
   share left then measures what the layers do to a push in the presence of noise, and not a new
   draw of the noise.
4. The copy task gets noise of the same size along the same two directions, since its reading is
   taken off the answer's.
5. A control adds noise of the top size in a random plane, with no push and with the removal only.
   It should leave the margin where it is.
6. A check comes first, on 40 episodes. At a size of 0 the code must give Part 1's numbers. At the
   top size the noise measured along the own directions must be within 5% of its declared size. The
   random plane must move the own readings by less than 0.05 noise units.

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
why a push of one noise unit changes few answers. Tier 2 uses the spreads measured in Part 1, 0.28
between pairs and 0.18 between episodes. In the noisy setting the spread between episodes grows by
0.3 for each noise unit added.

| world | tier | size 0 | 0.37 | 0.73 | 1.10 | 1.46 |
|---|---|---|---|---|---|---|
| carried, as measured | 1, rough | 100% | 100% | 100% | 100% | 100% |
| carried, as measured | 2, quiet and noisy | 0% | 0% | 0% | 0% | 0% |
| carried, as measured | 3 | 100% | 100% | 100% | 100% | 100% |
| carried, as measured | 4 | 100% | 100% | 100% | 100% | 100% |
| carried, as measured | margin | 0.198 | 0.197 | 0.196 | 0.194 | 0.190 |
| half of the push left, gap kept | 2 | 0% | 0% | 0% | 0% | 0% |
| a third left, gap kept | 2, quiet | 90% | 89% | 89% | 89% | 90% |
| a third left, gap kept | 2, noisy | 90% | 88% | 87% | 85% | 82% |
| a quarter left, gap kept | 2 | 100% | 100% | 100% | 100% | 100% |
| a stable set, gap kept | 2 | 100% | 100% | 100% | 100% | 100% |
| a stable set, gap narrowing as Gemma's did | 2 | 47% | 46% | 47% | 46% | 46% |

Tier 1 is a rough twin. The answer's reading sits 1.61 noise units above the words of the other
pairs, as at layer 23 under the cut, and carries the added noise while the other words do not.

Beyond the sizes ruled, for a carried state:

| noise over the wait | tier 3 | tier 4 | margin | margin above zero |
|---|---|---|---|---|
| 3 | 100% | 100% | 0.171 | 100% |
| 6 | 75% | 100% | 0.128 | 100% |
| 9 | 9% | 96% | 0.098 | 100% |
| 12 | 0% | 84% | 0.078 | 99% |

### What the twins show

1. Up to the mouse's noise a carried state keeps nearly all of its margin, 0.19 against 0.20. If
   Gemma's band stays carried with noise in it, run B reports against both clauses in nearly every
   twin. It can tell a carried state from one that returns, through tier 2, but it cannot show the
   second clause at these sizes.
2. A carried state stops setting the answer only when the noise approaches the gap between the two
   answers, 4.28 noise units at layer 15. Tier 3 fails from about 9 noise units, six times the
   mouse's, and tier 4 still passes at 12.
3. Tier 2 tells a carried push from a quarter left with certainty. Its gap half is weak at the
   measured spread between pairs: a stable set whose gap narrowed as Gemma's did would pass 46% of
   the time. The rule above then reports cannot be judged.

### Time

Part 1's pushes took 26 minutes for 800 episodes. With the copy task under noise and the control,
each nonzero size takes about 30 minutes, so the four take about 2 hours on mains, with the check.

## Run C, Mamba's state

### What is done

1. The task, the gaps, the coordinate, the push and the removal are those of Part 3. The verdict is
   read at a gap of 64 tokens, and the gaps of 16 and 256 are described.
2. The noise is added to the recurrent state of all 48 layers after every filler token of the gap,
   along the push's direction, the difference between the two answers' mean states over the whole
   stack. At a gap of 64 each step adds an eighth of the size.
3. Common draws, the control in a random direction and the check at size 0 are as in run B.

### How often each tier passes in twins

Mamba's numbers are not known until Part 3 runs. The twins borrow Gemma's fit and let the state fade
to a share r over the gap, with the push and the spread between episodes fading with it. Tier 2
fails in all of these, since the push either stays or fades with the gap.

| share of the state left over the gap | noise | tier 3 | tier 4 | margin | margin above zero |
|---|---|---|---|---|---|
| 1, carried | 0 | 100% | 100% | 0.198 | 100% |
| 1, carried | 1.46 | 100% | 100% | 0.191 | 100% |
| 0.5 | 0 | 18% | 98% | 0.107 | 100% |
| 0.5 | 1.46 | 12% | 97% | 0.101 | 100% |
| 0.2 | 0 | 0% | 38% | 0.043 | 64% |
| 0.2 | 1.46 | 0% | 33% | 0.042 | 61% |
| 0.05 | 0 | 0% | 5% | 0.011 | 8% |
| 0.05 | 1.46 | 0% | 5% | 0.011 | 8% |

1. With Gemma's width the noise up to the mouse's changes the margin by less than 0.01. What run C
   says is set by how much of the state Mamba keeps over the gap, which Part 3 already measures with
   no noise.
2. The table is made again at the values Part 3 measures, the share kept, the margin and the width,
   before run C is ruled on. A narrower width, where the answer depends on the coordinate alone,
   makes the noise count for more.

### Time and what comes first

Run C needs Part 3 first, and Part 3 needs its download, which waits under D-436 item 3. Part 3
estimates 70 minutes for its pushes. With four sizes run C takes about 5 hours, which is over the 4
hours that are reported first. Two sizes, half and the top, would take about 2.5 hours.

## Run A, the words Gemma writes

### What is done

1. The task is Part 2's instructed variant, the opposite word, in the handover arm. The cue is
   blocked, the closing tokens and the first 4 generated tokens may read it, and every later token
   reads only the generated tokens. The read half has 1,600 episodes.
2. Each prompt is written twice, greedy and sampled at temperature 0.7. The sampler is seeded with 7
   and the episode's number, so that each draw can be made again. Adding the episode's number is
   Claude's reading of seed 7.
3. The pushes and the removal are those of Part 2, at the fifth generated token. Under sampling the
   return is read in two ways. In the first the model writes on after the push, with the same
   random draws in the runs with and without it, so that the noise of sampling acts between the
   push and the end of the wait. In the second the sampled text is held fixed, as Part 2 does under
   greedy decoding. With the text fixed the sampling noise is the same in both runs and does not act
   on the push, so the first way decides and the second is shown beside it.

### Gates, in order, for each decoding

1. Accuracy in the open arm, in that decoding, lower end at or above 0.90.
2. The leak check, on the words of each decoding.
3. The margin of the handover arm at 20 words, lower end at or above 0.10, on 1,600 episodes.
4. Tiers 1 to 4 at the last generated token. The verdict on the amendment is read on the sampled
   arm. The greedy arm is described beside it.

### How often gate 3 passes in twins

| true margin of the handover arm | gate 3 passes |
|---|---|
| 0 | 0% |
| 0.037, the most the audit found through given filler | 0% |
| 0.10 | 3% |
| 0.15 | 82% |
| 0.20 | 100% |

The spread between pairs is 0.05. Part 2 expects gate 3 to stop this variant in the small models:
the audit kept at most 0.037 of margin through given filler, and the rhyme test kept 2.0% and 2.6%
of rhymes when the cue was taken away. If it stops there, run A says nothing about the amendment.

### Time

Gates 1 to 3 take 15 to 20 minutes for each decoding. If gate 3 passes, the pushes and the removal
take about 80 minutes for each, so about 3.5 hours in all on mains.

## Open, for Aarushi

1. Whether the sizes stay at 0 to 1.46 noise units as ruled, or rows at 3, 6 and 9 are added and
   described. The second clause can only show at sizes near the gap between the answers.
2. Whether the noise of run B stays in the plane of the pair's two own directions, which is Claude's
   choice, or is spread over the whole state. Spread over the whole state at the same size along the
   own directions, its length would be about 34 times that of the noise in the plane, since the
   state has 2,304 directions, and it would test the model's tolerance of noise more than the wait.
3. Whether the return under sampling in run A is read with the model writing on, as proposed.
4. Whether run C waits for Part 3, its download and its measured values, and whether it runs at two
   sizes or four.
5. The start of each run, by number.
