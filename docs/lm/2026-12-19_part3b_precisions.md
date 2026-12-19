# Part 3b, Mamba-1.4B: precisions written before each gate is read

Status: written on 19 December 2026 under D-482, after gate 1 passed in the rule task and before
gate 2 is run. Part 3b goes on with the rule task alone, on the 800 rule episodes of Part 3's read
half, with the form of `docs/lm/2026-12-19_part3b_spec.md` in front of every text. The precisions of
each later step are added here before that step's gate is read. The document is written for a
reader who cannot open the project's repository. Decisions are cited by their number in the
project's decision ledger.

## How the episodes are run

1. A template's eight worked examples are the same in every episode of that template. They are run
   once for each of the three read-half templates, and the model's state after them is copied to
   every episode of the template. Each episode is then run one token at a time from that state:
   the instruction ending on the cue, a line break and the passage. This is the model's own code
   for one token, the path that matched one pass to within 0.00007 in Part 3's first step.
2. Copying one state to many episodes is new, so it is checked before gate 2 runs, under D-482
   item 3. On two episodes of each template, the scores and the residual stream after each of the
   48 layers at the last token of a gap of 64 are compared with one pass over the whole text. The
   stepped path is used only if the largest difference in the scores is below 0.001 and the
   largest difference in any layer's state is below 0.001 of that state's length. If not, gate 2
   runs on one pass over each whole text. The check is committed before gate 2 runs.

## Gate 2

1. The readings are the residual stream after each of the 48 layers at the last token of a gap of
   64, the passage's 64th token, for each of the 800 rule episodes. The copy of the last layer
   after the final norm is not judged.
2. The coordinate is fitted on the read half (D-425). For each pair and layer it is the difference
   between the mean state of the episodes answered by the pair's first word and the mean state of
   those answered by its second, scaled to length one. Every twin holds both answers, so this is
   the mean difference within a twin. For each twin it is fitted on the pair's other 19 twins, and
   the twin's two episodes are read on it, so that no reading uses its own episode's answer. An
   episode's reading is its state's product with its twin's coordinate.
3. The rest follows the spec's section on intervals, units and the null, as in Parts 1 and 2. Each
   reading is centred on the other twins of its pair and template. The share is the share of
   episodes whose centred reading lies toward their answer, less 0.5. The line is the 95th
   percentile, over 400 dealings of the answers within each pair and template, of the largest
   share over the 48 layers, so that all layers together have a false alarm of 5%. The noise unit,
   the separation in noise units and the planted bound are those of D-417, with 100 plants at each
   separation. The random draws use seed 20261220 with key 5.
4. Gate 2 passes when at least one layer has a share above the line and a separation at or above
   its planted bound. The passing layers are reported. The last layer's values are reported
   whatever they are, since the spec reads the return in the coordinate there.
5. If gate 2 fails, Part 3b stops there, and the stop is a result. It is the first row of both of
   Part 3's outcome tables, no state can be read at the end of the gap: statement 6 is not read,
   and nothing is said of the prediction about substrate. D-479 item 4 covers a stop at gate 1
   only, so a stop at gate 2 is reported as this row and not as the model being unable to do the
   task.
6. Nothing else is read in this pass. The scores after the gap, and so the margin at 64, are not
   computed until their step.

## Time

The check takes about 2 minutes. Gate 2 steps about 90 tokens for each of 800 episodes, in batches
of up to 100 within a template, at about 0.78 seconds a step for a batch of 100. That is about 11
minutes on mains.

## The margin at 64, described under D-483 item 3

Written on 19 December 2026 after Part 3b stopped at gate 2 and before the margin is run. It
decides nothing.

1. The 800 rule episodes of the read half are run as in gate 2, from the copied state of their
   template's examples, one token at a time through the instruction, a line break, the passage's
   first 64 tokens and the go line. The answer is the score of the pair's first word less its
   second at the token after "Reply:", as at gate 1.
2. The margin is the share of episodes answered right less 0.5, by pair, with the 95% t interval
   over the 20 pairs. It is reported beside gate 1's accuracy of 1.000 at a gap of 0.
3. The random line is the 95th percentile of the margin over 400 dealings of the answers within
   each pair and template, with seed 20261220 and key 6.
4. Above chance means that the margin's interval lies above zero, as the spec reads it for Part 3.
   If it is, the report carries the sentence, as a proposal: the answers still follow the cue at
   64, so the cue is held in a form the fitted coordinate does not read. If not, it carries: the
   answers no longer follow the cue at 64, so Mamba-1.4B does not hold the cue across the gap.
   Beside the second sentence the report adds that the worked examples carry passages of at most
   16 tokens, so a passage of 64 tokens is also longer than any the form shows.
5. It takes about 12 minutes on mains, about 95 steps for each episode in batches of up to 100.
