# Part 3b, Mamba-1.4B: gate 1 on the read half with the new form

Status: run on 19 December 2026 under D-481, once, on Part 3's read half. The form, the pilot's
numbers and the rule that the rule task decides were committed at b20a4e1 before the pass, in
`docs/lm/2026-12-19_part3b_spec.md`. The held-out half was not opened. The numbers are in
`part3b_gate1.json` beside this file, and the pilot's in `part3b_pilot.json`.

## Gate 1

Gate 1 is the accuracy at a gap of 0, the mean over each pair's 40 episodes with the 95% t interval
over the 20 pairs. It passes when the lower end is at or above 0.90.

| task | accuracy | interval | gate 1 | distinct texts | tokens in a text |
|---|---|---|---|---|---|
| rule | 1.000 | 1.000 to 1.000 | passes | 120 | 318 to 372 |
| copy | 0.361 | 0.281 to 0.442 | fails | 316 | 345 to 390 |

In the rule task every one of the 800 episodes is right. In Part 3, with three examples, it was
0.861 (0.769 to 0.954). In the copy task one pair reaches 0.80 and the other 19 are below 0.70.
The share of copy episodes whose score favours the other word of the pair fell from 0.95 in Part 3
to 0.64.

## What it means

The rule task decides (D-481). It passes, so Part 3b goes on with the rule task alone. The copy
task stops at gate 1.

The answer is read from two words, the cue and its opposite. A model that leans away from the cue
gives the opposite whether or not it applies the rule, and the copy task shows that this model still
leans away from the cue in 64% of its episodes. The two readings cannot be told apart from the rule
task's answers. In both, the answer depends on which word was the cue, and that dependence is what
the later steps test across the wait.

## Time

| run | minutes | estimate |
|---|---|---|
| Part 3, first step check | about 2 | 3 |
| Part 3, gate 1 | 6.4 | 8 |
| pilot, first run, stopped after swapping | about 30 | 12 |
| pilot | 7.2 | 12 |
| Part 3b, gate 1 | 11.8 | 12 |

Part 3's runs were on battery and the others on mains.
