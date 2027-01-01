# The task audit, reported (D-407 to D-412)

The task audit of `docs/lm/task_audit.md` ran on both local models on 14 December 2026, exploratory,
with no tag. It fits no axis and replaces nothing. The record is `audit.json` beside this note,
written by `scripts/lm/task_audit.py report`. This note gives its tables and the rule's result, and
then work stops.

## How it ran

Qwen ran from 15:23:46 to 17:53:04 and Gemma from 17:53:05 to 18:49:29, then the report in 4 s. The
Mac went off mains during Qwen's run and the guard paused it from 15:38 to 16:13. Under D-420 it
resumed on battery at 93% under a guard that pauses below 30%, and the guard never acted again. The
Mac was back on mains during Gemma's run. Every cell's episodes matched their recorded fingerprints
before its passes. The other project's essay table fits ran beside it, with a load average near 58
at the end of Qwen's run and near 6 at the end of Gemma's (run notes under D-410).

## The rule's result

No cell qualifies. No sample-window margin reaches 10 points in either model: the largest point
value is 0.013, and no interval's lower end is above 0.000. Three of Gemma's six cells pass the gate
on undisturbed accuracy and none of Qwen's does. By the rule written before the run, the finding is
that these models hold nothing worth testing, and the next step is a larger model under the same
rule (D-407 item 1). Since no cell reaches 10 points, the condition on counts (D-412 item 4) is not
reached.

The margin is cue-blocked accuracy less 0.5, each value with its t interval over the 20 pairs.
Undisturbed is the cue in view. After the gap blocks every position after the gap from the cue, the
window block every position after an 8-token window of gap tokens, and the floor every position
after the cue. The gate is the lower end of undisturbed accuracy at or above 0.90 (D-411 item 2).

## Qwen2.5-3B-Instruct

| task | gap | undisturbed accuracy | gate | margin, after the gap | margin, sample window | margin, floor |
|---|---|---|---|---|---|---|
| copy | 16 | 0.915 (0.885 to 0.945) | fails | 0.015 (-0.000 to 0.030) | 0.005 (-0.010 to 0.020) | 0.000 (0.000 to 0.000) |
| copy | 64 | 0.890 (0.850 to 0.930) | fails | 0.018 (0.002 to 0.033) | 0.013 (-0.006 to 0.031) | 0.000 (0.000 to 0.000) |
| copy | 256 | 0.860 (0.819 to 0.901) | fails | 0.005 (-0.012 to 0.022) | 0.000 (-0.011 to 0.011) | 0.000 (0.000 to 0.000) |
| rule | 16 | 0.897 (0.845 to 0.950) | fails | -0.020 (-0.038 to -0.002) | 0.000 (-0.015 to 0.015) | 0.000 (0.000 to 0.000) |
| rule | 64 | 0.817 (0.756 to 0.879) | fails | -0.010 (-0.024 to 0.004) | 0.000 (-0.019 to 0.019) | 0.000 (0.000 to 0.000) |
| rule | 256 | 0.785 (0.738 to 0.832) | fails | -0.005 (-0.023 to 0.013) | -0.008 (-0.023 to 0.008) | 0.000 (0.000 to 0.000) |

## gemma-2-2b-it

| task | gap | undisturbed accuracy | gate | margin, after the gap | margin, sample window | margin, floor |
|---|---|---|---|---|---|---|
| copy | 16 | 0.952 (0.938 to 0.967) | passes | 0.028 (0.010 to 0.045) | 0.007 (-0.004 to 0.019) | 0.000 (0.000 to 0.000) |
| copy | 64 | 0.942 (0.915 to 0.970) | passes | 0.005 (-0.012 to 0.022) | 0.008 (-0.008 to 0.023) | 0.000 (0.000 to 0.000) |
| copy | 256 | 0.903 (0.859 to 0.946) | fails | 0.012 (-0.002 to 0.027) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |
| rule | 16 | 0.948 (0.924 to 0.971) | passes | -0.017 (-0.043 to 0.008) | -0.002 (-0.019 to 0.014) | 0.000 (0.000 to 0.000) |
| rule | 64 | 0.880 (0.835 to 0.925) | fails | 0.037 (0.014 to 0.061) | 0.013 (-0.004 to 0.029) | 0.000 (0.000 to 0.000) |
| rule | 256 | 0.900 (0.841 to 0.959) | fails | 0.035 (0.011 to 0.059) | 0.002 (-0.009 to 0.014) | 0.000 (0.000 to 0.000) |

## The two added cells, outside the rule

The comparison cell is the copy task at gap 256 with the rehearsal's template and its whole-template
block (D-408 item 2).

| model | undisturbed accuracy | margin, undisturbed | margin, whole template blocked |
|---|---|---|---|
| Qwen2.5-3B-Instruct | 0.790 (0.729 to 0.851) | 0.290 (0.229 to 0.351) | 0.022 (-0.002 to 0.047) |
| gemma-2-2b-it | 0.855 (0.817 to 0.893) | 0.355 (0.317 to 0.393) | 0.055 (0.032 to 0.078) |

The stake cell is the copy task at gap 64 under the window block, with one added sentence stating a
consequence for a wrong answer (D-411 item 3), beside the same cell without it.

| model | undisturbed accuracy, stake | window margin, stake | window margin, plain | stake less plain |
|---|---|---|---|---|
| Qwen2.5-3B-Instruct | 0.855 (0.814 to 0.896) | 0.003 (-0.009 to 0.014) | 0.013 (-0.006 to 0.031) | -0.010 (-0.034 to 0.014) |
| gemma-2-2b-it | 0.960 (0.930 to 0.990) | 0.008 (-0.004 to 0.019) | 0.008 (-0.008 to 0.023) | 0.000 (-0.020 to 0.020) |

## The margin twins

The margin twins at three counts (D-412 item 4) ran before the audit, on the existence test's
carried margins, and are in `reports/lm/existence/checks_numbers.md`. Neither model's margin is
readable at 800, 1,600 or 3,200 episodes a cell: Qwen's twins call C in 66, 79 and 113 of 1,000, and
Gemma's in 239, 433 and 679. The smallest readable margin is 20 points at 800 episodes a cell and
13.3 points at 1,600 and 3,200.
