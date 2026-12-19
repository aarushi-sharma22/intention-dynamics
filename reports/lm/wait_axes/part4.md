# Part 4, Huginn: gate 2 on the read half

Status: run on 19 December 2026 under D-489 to D-492, on the read half only. The precisions, the
episodes and gate 2 were written and committed at 72a64cd before any episode was run, and the time
on the real prompts at d691632. The held-out half was written once, with its hash in
`prereg/lm_wait_axes_part4.json`, and was not opened. The numbers are in `part4_gate2.json` and
`part4_plain.json` beside this file.

## Gate 2

Gate 2 is the accuracy after 32 iterations with the cue in view, the first two layers masked as in
every arm and the block and the last layers causal throughout. It is the mean over each pair's 80
episodes with the 95% t interval over the 20 pairs, and it passes when the lower end is at or above
0.90.

| task | accuracy | interval | gate 2 | episodes | tokens in a prompt |
|---|---|---|---|---|---|
| rule | 0.249 | 0.184 to 0.314 | fails | 1,600 | 59 to 65 |

The accuracy lies far below chance. The answer is the sign of the score of one word of the pair less
the other, so the model favours the cue word itself, which the rule task asks it to turn into its
opposite, in 75% of the episodes. No pair reaches 0.5. The highest are 0.49, in two pairs, and the
lowest 0.03. By template the accuracy is 0.37 for template 2 and 0.18 and 0.19 for templates 3 and
4.

After the gate was read the labels were checked in code: in every episode the right word is the one
that is not the cue, and the mean score difference is 1.08 when the cue is the pair's first word and
minus 0.75 when it is the second. The scores lean toward the cue in both orders.

Under D-491 item 2 the model with no mask at all then ran on the first four twins of each pair, 160
episodes, as description. Its accuracy is 0.238 (0.134 to 0.341), the same value with the same
interval as the masked arm's on the same episodes, so the mask on the first two layers is not the
cause. The model's top word at the slot is the cue in 4 of the 160 episodes, the answer in none and
another token in 156. Those tokens were counted in code and not shown. The model mostly replies with
neither word of the pair, and the sign compares two words to which it gives little weight.

## What it means

Part 4 stops at gate 2, and the stop is a result (the precisions, gate 2 item 1). The cut, the
pushes and the removals were not run, so no row of either outcome table is reached beyond the row
for a stop at a gate. That row says nothing for the prediction about substrate, and no statement of
the law is read. The stop is a result about this form on this model. It does not test the state
held across iterations.

The form was fixed in the precisions before any episode ran, with no other form tried. Any change of
form now comes after the result.

## Time

Gate 2 took 5,382 s, 1.50 hours, against the estimate of 1.45 on the real prompts. It ran on battery
under D-492, from 76% to 41%, and the 30% guard never froze it. The description took 544 s of
passes, about 10 minutes with loading, against an estimate of 10, on battery from 41% to 38%.
