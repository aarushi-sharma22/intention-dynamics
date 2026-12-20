# Part 3b, Mamba-1.4B: gates 1 and 2 on the read half with the new form

Status: gate 1 run on 19 December 2026 under D-481, once, on Part 3's read half, and gate 2
under D-482. The form, the pilot's numbers and the rule that the rule task decides were committed
at b20a4e1 before the pass, in `docs/lm/2026-12-19_part3b_spec.md`. The held-out half was not
opened. The numbers are in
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

## Gate 2

Gate 2 was run on 19 December 2026 under D-482, with its precisions in
`docs/lm/2026-12-19_part3b_precisions.md` committed at e5152e9 and the check of the stepped path
committed at 467db39, both before the run. The check found the stepped path within 0.00019 of one
pass in the scores and within 0.0000033 of a state's length at every layer. The numbers are in
`part3b_gate2.json`.

| at the last token of a gap of 64 | value |
|---|---|
| layers that pass, of 48 | none |
| largest share, at layer 30 | 0.028 |
| shuffle line over the 48 layers | 0.051 |
| separation, in noise units, over the layers | 0.009 to 0.108 |
| planted bound, over the layers | 0.3 to 0.4 |
| last layer: share, separation, bound | 0.001, 0.013, 0.4 |

Gate 2 fails. Part 3b stops there, and the stop is a result. It is the first row of both of Part
3's outcome tables, no state can be read at the end of the gap. Statement 6 is not read, and
nothing is said of the prediction about substrate. D-479 item 4 covers a stop at gate 1 only, so
this is not recorded as the model being unable to do the task. The margin at 64 and the steps after
it were not run.

## Described after gate 2 was read

These two readings were written after gate 2 was read. They decide nothing. Their numbers are in
`part3b_gate2_control.json` and `part3b_gate2_trace.json`.

1. The same readout one token after the cue, on the line break that ends the instruction, passes
   at all 48 layers. Every episode reads toward its answer, and the separations are 2.4 to 15.9
   noise units against a line of 0.033. The readout finds a state where there is one. Between one
   token and 64 tokens after the cue, the separation falls from at least 2.4 noise units to at
   most 0.11.
2. The two episodes of a twin have the same text except the cue. At the end of the gap their states
   differ by 0.08% to 1.6% of a state's length, by layer. Within a pair these differences point
   the same way more than chance: their mean cosine is 0.06 to 0.25 by layer, against 0.002 to
   0.008 between twins of different pairs. A trace of the cue is therefore left at 64 tokens and is
   consistent within a pair. It is small beside the spread that the passages give across twins,
   which is what the noise unit counts, and the gate's reading does not see it.

## The margin at 64, described under D-483 item 3

Run on 19 December 2026 after Part 3b stopped at gate 2, with its precisions committed at dd26ee2
before the run. It decides nothing. The numbers are in `part3b_margin64.json`.

| on the read half's 800 rule episodes | value |
|---|---|
| accuracy at a gap of 0 (gate 1) | 1.000 |
| margin at a gap of 64 | -0.050 (-0.085 to -0.015) |
| random line, 95th percentile of 400 dealings | 0.025 |
| 2.5th percentile of the same dealings | -0.033 |
| pairs with a margin above zero | 3 of 20 |

The margin's interval does not lie above zero. The second sentence of D-483 item 3 was written for
a result at chance and does not fit one below it, so under D-484 it is replaced with: "The answers
no longer follow the rule at 64. They fall below chance, toward the cue word itself (margin -0.050,
-0.085 to -0.015, against a random line of 0.025, the cue word favoured in 55% of episodes).
Something that depends on the cue therefore reaches the answer through the recurrent state, while
the rule's answer, the opposite word, is not produced above chance. Read as a proposal: a trace of
the cue is carried across the gap and the rule is not applied to it."

Two facts stand beside it. First, the interval lies wholly below zero, and none of the 400 dealings
went as low as -0.050. Mamba has no attention, so anything of a word 64 tokens back that reaches
the answer has passed through its recurrent state. Second, a limit of the form: the worked examples
carry passages of at most 16 tokens and the test gap is 64, so Part 3b cannot tell a loss of the
state from a loss of the task frame (D-484 item 2). Part 3c read the form with passages of 64 tokens
and stopped at gate 2 in the same way, and the form question is closed (D-486). Its report is
`part3c.md` beside this file.

## Time

| run | minutes | estimate |
|---|---|---|
| Part 3, first step check | about 2 | 3 |
| Part 3, gate 1 | 6.4 | 8 |
| pilot, first run, stopped after swapping | about 30 | 12 |
| pilot | 7.2 | 12 |
| Part 3b, gate 1 | 11.8 | 12 |
| Part 3b, check of the stepped path | about 1 | 2 |
| Part 3b, gate 2 | 7.7 | 11 |
| Part 3b, readout one token after the cue | 2.3 | none given |
| Part 3b, margin at 64 | 8.1 | 12 |

Part 3's runs were on battery and the others on mains.
