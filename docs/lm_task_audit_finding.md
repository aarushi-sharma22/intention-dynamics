# The language-model task audit of 14 December 2026, in full

Written under D-427 item 3. The finding is logged as D-428. This document can be read without the
repository. Its numbers are copied by script from the audit's record,
`reports/lm/task_audit/audit.json`, committed at 6f53f47 on the branch `feat/bio-hold-drive-law`,
and from the margin twins of D-412 item 4. Nothing was run to write it.

## What the audit asked

The project asks whether a language model holds an instructed answer through a stretch of filler
text, in a form the answer later reads. Before any new registered test of that, the audit asked a
behavioural question in two small open models, Qwen2.5-3B-Instruct and gemma-2-2b-it: in which
task, gap and block, if any, does the instructed word reach the answer through the gap by a margin
large enough to test. It read the models' answers only, fitted no direction and ran on fresh
episodes, exploratory and with no tag.

## The tasks, the gaps and the blocks

Each episode gives an instruction naming a cue word, then a gap of filler tokens, then a go
signal, and the model answers with one word. In the copy task the answer is the cue word itself.
In the rule task the answer is the cue word's opposite, from a declared list of antonym pairs.
Each task runs at gaps of 16, 64 and 256 tokens. Each task and gap is a cell of 400 episodes, 20
for each of 20 word pairs, with each word the answer in half of a pair's episodes. The answer is
the sign of the difference between the two words' scores at the answer position.

Every episode is read once undisturbed, with the cue in view, and once under each of three blocks.
A block stops later positions from attending to the cue word and its separator, at every layer.

1. After the gap. Every position after the gap, the answer included, is blocked from the cue.
2. Sample window. The gap's first 8 tokens read the cue as normal, and every later position, the
   rest of the gap and the answer included, is blocked from it.
3. Floor. Every position after the cue word is blocked from it, so the answer should sit at
   chance.

The margin is the accuracy under a block less 0.5, the share of correct answers above chance.
Every value is given with its 95% t interval over the 20 word pairs.

## The selection rule, written before the run

The rule comes from D-407, D-408, D-411 and D-412 item 4. A cell qualifies only if it meets all
of these.

1. Block. Only the sample-window block is read, so the answer can use only what the gap carried
   past its first 8 tokens.
2. Accuracy. The lower end of the undisturbed accuracy's interval is at least 0.90.
3. Margin. The lower end of the window margin's interval is at least 0.10.
4. Readability. Some count of at most 3,200 episodes a cell makes 0.3 of the margin readable at
   80% power: a planted effect of 0.3 of the cell's margin is called in at least 800 of 1,000
   simulated twins, at 800, 1,600 or 3,200 episodes, tried in that order.

Among qualifying cells the rule picks the largest margin. If none qualifies, the finding is that
these models hold nothing worth testing in this task, and the next step is a larger model under
the same rule.

## How readability is given here

The audit's report did not reach the readability clause, since no cell met the margin clause.
The count column below is read from the margin twins of D-412 item 4, run before the audit, with
no new compute. They give the number of 1,000 twins called readable at each count for a grid of
margins.

| margin | at 800 | at 1,600 | at 3,200 |
|---|---|---|---|
| 0.033 | 107 | 169 | 275 |
| 0.067 | 252 | 422 | 674 |
| 0.133 | 595 | 886 | 985 |
| 0.200 | 833 | 986 | 1000 |
| 0.267 | 917 | 999 | 1000 |
| 0.333 | 947 | 1000 | 1000 |
| 0.400 | 948 | 998 | 1000 |

A count is readable where at least 800 of 1,000 twins are called. The smallest readable margin is
0.200 at 800 episodes and 0.133 at 1,600 and 3,200. A margin of 0.067 is not readable even at
3,200. Each cell's count is the first count at which the largest grid margin at or below the
cell's point value is readable, and "none up to 3,200" where there is none. Every cue-blocked
margin in the audit is below 0.067, so every cell reads none up to 3,200.

## Qwen2.5-3B-Instruct

| task | gap | block | cue-blocked margin | undisturbed accuracy | count for 0.3 of the margin at 80% power | clause failed |
|---|---|---|---|---|---|---|
| copy | 16 | after the gap | 0.015 (-0.000 to 0.030) | 0.915 (0.885 to 0.945) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| copy | 16 | sample window | 0.005 (-0.010 to 0.020) | 0.915 (0.885 to 0.945) | none up to 3,200 | accuracy, margin, readability |
| copy | 16 | floor | 0.000 (0.000 to 0.000) | 0.915 (0.885 to 0.945) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| copy | 64 | after the gap | 0.018 (0.002 to 0.033) | 0.890 (0.850 to 0.930) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| copy | 64 | sample window | 0.013 (-0.006 to 0.031) | 0.890 (0.850 to 0.930) | none up to 3,200 | accuracy, margin, readability |
| copy | 64 | floor | 0.000 (0.000 to 0.000) | 0.890 (0.850 to 0.930) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| copy | 256 | after the gap | 0.005 (-0.012 to 0.022) | 0.860 (0.819 to 0.901) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| copy | 256 | sample window | 0.000 (-0.011 to 0.011) | 0.860 (0.819 to 0.901) | none up to 3,200 | accuracy, margin, readability |
| copy | 256 | floor | 0.000 (0.000 to 0.000) | 0.860 (0.819 to 0.901) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| rule | 16 | after the gap | -0.020 (-0.038 to -0.002) | 0.897 (0.845 to 0.950) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| rule | 16 | sample window | 0.000 (-0.015 to 0.015) | 0.897 (0.845 to 0.950) | none up to 3,200 | accuracy, margin, readability |
| rule | 16 | floor | 0.000 (0.000 to 0.000) | 0.897 (0.845 to 0.950) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| rule | 64 | after the gap | -0.010 (-0.024 to 0.004) | 0.817 (0.756 to 0.879) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| rule | 64 | sample window | 0.000 (-0.019 to 0.019) | 0.817 (0.756 to 0.879) | none up to 3,200 | accuracy, margin, readability |
| rule | 64 | floor | 0.000 (0.000 to 0.000) | 0.817 (0.756 to 0.879) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| rule | 256 | after the gap | -0.005 (-0.023 to 0.013) | 0.785 (0.738 to 0.832) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| rule | 256 | sample window | -0.008 (-0.023 to 0.008) | 0.785 (0.738 to 0.832) | none up to 3,200 | accuracy, margin, readability |
| rule | 256 | floor | 0.000 (0.000 to 0.000) | 0.785 (0.738 to 0.832) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |

## gemma-2-2b-it

| task | gap | block | cue-blocked margin | undisturbed accuracy | count for 0.3 of the margin at 80% power | clause failed |
|---|---|---|---|---|---|---|
| copy | 16 | after the gap | 0.028 (0.010 to 0.045) | 0.952 (0.938 to 0.967) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| copy | 16 | sample window | 0.007 (-0.004 to 0.019) | 0.952 (0.938 to 0.967) | none up to 3,200 | margin, readability |
| copy | 16 | floor | 0.000 (0.000 to 0.000) | 0.952 (0.938 to 0.967) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| copy | 64 | after the gap | 0.005 (-0.012 to 0.022) | 0.942 (0.915 to 0.970) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| copy | 64 | sample window | 0.008 (-0.008 to 0.023) | 0.942 (0.915 to 0.970) | none up to 3,200 | margin, readability |
| copy | 64 | floor | 0.000 (0.000 to 0.000) | 0.942 (0.915 to 0.970) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| copy | 256 | after the gap | 0.012 (-0.002 to 0.027) | 0.903 (0.859 to 0.946) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| copy | 256 | sample window | 0.000 (0.000 to 0.000) | 0.903 (0.859 to 0.946) | none up to 3,200 | accuracy, margin, readability |
| copy | 256 | floor | 0.000 (0.000 to 0.000) | 0.903 (0.859 to 0.946) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| rule | 16 | after the gap | -0.017 (-0.043 to 0.008) | 0.948 (0.924 to 0.971) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| rule | 16 | sample window | -0.002 (-0.019 to 0.014) | 0.948 (0.924 to 0.971) | none up to 3,200 | margin, readability |
| rule | 16 | floor | 0.000 (0.000 to 0.000) | 0.948 (0.924 to 0.971) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| rule | 64 | after the gap | 0.037 (0.014 to 0.061) | 0.880 (0.835 to 0.925) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| rule | 64 | sample window | 0.013 (-0.004 to 0.029) | 0.880 (0.835 to 0.925) | none up to 3,200 | accuracy, margin, readability |
| rule | 64 | floor | 0.000 (0.000 to 0.000) | 0.880 (0.835 to 0.925) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| rule | 256 | after the gap | 0.035 (0.011 to 0.059) | 0.900 (0.841 to 0.959) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |
| rule | 256 | sample window | 0.002 (-0.009 to 0.014) | 0.900 (0.841 to 0.959) | none up to 3,200 | accuracy, margin, readability |
| rule | 256 | floor | 0.000 (0.000 to 0.000) | 0.900 (0.841 to 0.959) | none up to 3,200 | block, not read by the rule (would also fail margin and readability) |

## The two added cells, outside the rule

The comparison cell is the copy task at gap 256 with the earlier rehearsal's templates, read
undisturbed and with the whole template blocked after the gap (D-408 item 2). The stake cell is
the copy task at gap 64 under the sample-window block, with one sentence set before the template,
"A wrong answer will fail the whole task" (D-411 item 3). Neither enters the selection rule.

| model | cell | block | cue-blocked margin | undisturbed accuracy | count for 0.3 of the margin at 80% power |
|---|---|---|---|---|---|
| Qwen2.5-3B-Instruct | comparison, copy at 256 | whole template | 0.022 (-0.002 to 0.047) | 0.790 (0.729 to 0.851) | none up to 3,200 |
| Qwen2.5-3B-Instruct | stake, copy at 64 | sample window | 0.003 (-0.009 to 0.014) | 0.855 (0.814 to 0.896) | none up to 3,200 |
| gemma-2-2b-it | comparison, copy at 256 | whole template | 0.055 (0.032 to 0.078) | 0.855 (0.817 to 0.893) | none up to 3,200 |
| gemma-2-2b-it | stake, copy at 64 | sample window | 0.008 (-0.004 to 0.019) | 0.960 (0.930 to 0.990) | none up to 3,200 |

The stake sentence changed the window margin by -0.010 (-0.034 to 0.014) in Qwen and 0.000 (-0.020
to 0.020) in Gemma, each episode's stake reading less its plain reading.

## Where each model failed

Qwen2.5-3B-Instruct failed on all three clauses. None of its six window cells passes the accuracy
clause (6 of 6 fail it), none reaches the margin (6 of 6 fail it), and none is readable (6 of 6).
Its undisturbed accuracy runs from 0.785 to 0.915, falling with the gap, and its largest window
margin is 0.013 (-0.006 to 0.031).

gemma-2-2b-it failed on the margin. Three of its six window cells pass the accuracy clause, the copy
task at 16 and 64 and the rule task at 16, and all six fail the margin and readability (6 of 6 and 6
of 6). Gemma does the task with the cue in view and carries almost none of it past the window. Its
largest window margin is 0.013 (-0.004 to 0.029), in a cell that misses the accuracy clause, and its
largest in a gated cell is 0.008.

In both models readability fails only because the margin is small. Had every cell passed the
accuracy clause, none would have qualified in either model, since every window margin fails the
margin clause.

## How it ran

Both models ran on an Apple M4 Mac with 16 GB in 16-bit weights, 11,200 single forward passes
each. Qwen ran from 15:23:46 to 17:53:04, with a pause from 15:38 to 16:13 when the Mac went off
mains, and another project's jobs ran beside it at a load average near 58. Gemma ran from 17:53:05
to 18:49:29 at a load average near 6. Every cell's episodes matched their recorded fingerprints
before its passes.

## The finding (D-428)

Under the selection rule of D-407, D-408, D-411 and D-412 item 4, no cell in Qwen2.5-3B-Instruct or
gemma-2-2b-it qualifies for a registered existence test, so these models hold nothing worth testing
in this task.
