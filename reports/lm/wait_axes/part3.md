# Part 3, Mamba-1.4B: the first step and gate 1 on the read half

Status: run on 19 December 2026 under D-478, on the read half only. The form, the halves and gate 1
were written and committed at e788a2a before any pass. The held-out half was written once, with its
hash in `prereg/lm_wait_axes_part3.json`, and was not opened. The numbers are in
`part3_check.json` and `part3_gate1.json` beside this file.

## The first step

The check ran again before gate 1, on the committed script.

| what was checked | result |
|---|---|
| one token at a time after a first pass, against one pass | within 0.00006 |
| text padded on the left with a mask, against the same text unpadded | within 0.00004 |
| a real edit to every layer's recurrent state | the scores move by up to 12.4 |
| one episode of 150 tokens, in batches of 10 | 0.99 s, so 13.2 minutes for 800 |
| memory | 5.5 GB on the GPU |

The scratch check of the precisions gave 10.9 for the real edit. The edit is random noise scaled to
each layer's state, so the two runs differ.

## Gate 1

Gate 1 is the accuracy at a gap of 0, the mean over each pair's 40 episodes with the 95% t interval
over the 20 pairs. It passes when the lower end is at or above 0.90.

| task | accuracy | interval | gate 1 | distinct texts | tokens in a text |
|---|---|---|---|---|---|
| rule | 0.861 | 0.769 to 0.954 | fails | 120 | 161 to 185 |
| copy | 0.051 | 0.025 to 0.078 | fails | 316 | 173 to 193 |

In the rule task 11 of the 20 pairs are right in every episode. Four pairs are below 0.70, the
lowest at 0.325 and 0.475. In the copy task no pair is above 0.175, and 9 pairs are at 0.

The copy task's accuracy lies far below chance. The answer is the sign of the score of one word of
the pair less the other, so the model favours the word that was not the cue in 95% of the copy
episodes and in 86% of the rule episodes. After the gate was read, four copy texts and four rule
texts were decoded with the model's six top words to rule out a fault in the code. The texts read
as the precisions state and the labels are right. In three of the four copy texts the top word is
the other word of the pair. In the fourth it is rich, an answer of the worked examples, with the
other word second and the cue fifth. In all four rule texts the top word is the right one. The
model's score favours the other word of the pair in both tasks, which the rule task asks for and the
copy task does not. The 95% and 86% are read from the sign of the two words' scores, not from the
model's top word, which may be neither.

## What it means

Each part stops at the first gate it fails, and the number is reported either way. Part 3 stops at
gate 1 in both tasks. The push and return at a gap of 64 were not run, so no row of either outcome
table is reached. Statement 6 is not read, and Part 3 says nothing about the prediction about
substrate. The stop is a result about this form on this model. It does not test the recurrent
state.

The spec let the form be fixed on the read half before gate 1 was read. The form was fixed in
advance, with no other form tried, and gate 1 was read on it. Any change of form now comes after
the result.

Run C's sizes are fractions of Mamba's measured gap over the wait (D-468 item 3). That gap is
measured after gate 1, so Part 3's values for run C do not exist.

## Time

The check took about 2 minutes and gate 1 took 6.4, both on battery, against estimates of 3 and 8.
