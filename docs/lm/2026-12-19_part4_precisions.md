# Part 4, Huginn: precisions written before gate 2

Status: written on 19 December 2026 under D-489, which started Part 4 of
`docs/lm/2026-12-17_wait_axes_spec.md`, and D-490, which recorded its check and set the order and
size of gates 2 to 4, and D-491, which ruled on the scoring, the choices below and the driver. It
is committed before any task episode is run. The precisions of gate 4 are
added before that gate's ruling. The document is written for a reader who cannot open the project's
repository. Decisions are cited by their number in the project's decision ledger.

## The check, gate 1

The model is Huginn, tomg-group-umd/huginn-0125, at revision bb6621b, run in 16 bits on the Mac's
GPU with transformers 5.19. The record is `reports/lm/wait_axes/part4_check.json`.

| what was checked | result |
|---|---|
| size | 3.56 billion parameters, 15.6 GB on disk in 32 bits |
| memory | 8.2 GB on the GPU after loading, 8.3 GB at the largest batch |
| one pass of 64 tokens, batch of 1 | 6.1 s at 32 iterations and 12.0 s at 64, against the spec's 6 s and 11 s |
| the same in batches of 8 | 4.3 s an episode at 32 iterations and 8.6 s at 64 |
| the starting state | the same seed gives the same scores. Two seeds, or a start at zero, move no score by more than 0.19, against a spread of 1.32 over the vocabulary, and the top word stays the same |

The last row is description, measured on a counting text of digits and not on the task (D-490 item
2). The run took 233 s on battery. Two earlier tries stopped, and are recorded here as D-490 item 1
asks.

1. The first stopped while loading. The repository's class lists its tied weights in the form of
   transformers 4.44, and transformers 5.19 reads a mapping. The script gives the class the same tie
   as a mapping before it loads. The loading record then shows the head tied to the embedding and no
   weight missing or unexpected.
2. The second loaded and stopped at the first pass. The script had passed the number of iterations
   as a tensor with no dimension, and the repository's code takes its length. The script passes a
   whole number since.

## The apparatus

1. The model runs the repository's own code at the pinned revision, read before it ran, and the
   repository's files are not changed. The tokenizer is loaded by its standard class, which its
   configuration names, so it runs no custom code (D-490 item 1).
2. The repository's `forward` sets its attention mask to None. Its masked path calls flex_attention,
   which does not run on the Mac's GPU. So the driver, `src/intention/lm/huginn.py`, calls the
   repository's modules in the order of its `forward`: the embedding and its scale, the first
   layers, the starting state, the block's step, the final norm, the last layers, the final norm
   again and the head. In the loaded module only, the name flex_attention is bound to PyTorch's
   attention with a dense mask. Where no mask is needed, the module's own causal path runs. This
   binding is recorded beside the fix of the tied weights as apparatus (D-491 item 3).
3. The driver was tested against the repository's `forward` on the digit text before any episode
   ran. The record is `reports/lm/wait_axes/part4_driver.json`, and its results are recorded as
   description (D-491 item 3).

| what was tested | largest difference in a score |
|---|---|
| the driver with no mask against the repository's `forward`, after 32 iterations | 0.016 |
| a dense causal mask against the module's own causal path | 0 |
| an episode alone against the same episode padded in a batch of two, after 20 and 32 iterations | 0.13 and 0.10 |
| a reading after 32 iterations in a run to 64 against a run to 32 | 0 |
| the cue changed, with the slot never reading it | 0 |
| the cue changed, with the slot reading it for 16 iterations and cut from the 17th | 0.99 |

   The scores spread by 1.32 over the vocabulary. The differences of 0.016 to 0.13 are of the order
   of rounding in 16 bits, from kernels that change with the batch's shape. The masks cost no time:
   in batches of 8 the masked run and the plain one both take 3.2 s an episode at 32 iterations and
   6.3 s at 64. That is less than in the check, because the head is applied at the slot alone.

4. Each episode has one fixed seed, shared by every arm (D-490 item 2). Its starting state is made
   on the CPU by the repository's own initialisation, so that it does not depend on the batch. The
   seed is the episode's number in its half, and in the held-out half 1,000,000 is added to it.
5. Episodes of one batch are padded on the right with the pad token. The slot is each episode's last
   real position, so no padding is before it and none is read by it.

## The episodes

1. Part 4 runs the rule task alone. Its spec names no copy task, and its coordinate is fitted on the
   read half (D-425), so no copy reading is subtracted from it (D-491 item 2).
2. Each half has 1,600 episodes, the number gate 3 needs. For each of the 20 pairs there are 40
   twins, each with a template and a passage, and each twin has both words as the cue. The templates
   are split as in Part 1 by numpy's default_rng(20261217). The read half uses templates 2, 3 and 4
   and the held-out half 0 and 1.
3. The form is Part 1's. Huginn's chat template is put around the user's message, which holds the
   instruction ending on the cue word, a separator, a passage of 16 tokens, a separator and the go
   line. The chat template adds no system message. Prompts in the read half are 59 to 65 tokens.
4. The passages are turns of the transcript corpus used since the audit, clear of the pair's words,
   drawn from seed 20261221, which no earlier run used. No earlier run used this tokenizer, so no
   episode can match one of theirs token for token (D-413).
5. The held-out half is written once to the data folder, with its hash in
   `prereg/lm_wait_axes_part4.json`, and is not opened until the part is tagged and Aarushi writes
   "score".

## The slot, the masks and the wait

1. The slot is the last position of the prompt, after the template's closing tokens. The reply's
   first word is read there.
2. The cue is the cue word's tokens, which end the instruction. The code checks this for every
   episode, as in Part 1.
3. In the first two layers no position after the cue word reads it, in every arm.
4. In the block the slot reads the whole prompt for the first 16 iterations. From the 17th on it
   reads only the positions before the cue word and itself. The positions between the cue word and
   the slot have read the cue in the block, so reading them would carry the cue on, and the spec's
   block is taken to cover them (D-491 item 2). The other positions keep their causal view, which
   the slot no longer reads.
5. A reading after n iterations applies the last layers to the state after the nth. Up to 16 they
   see the whole prompt, and after 16 the slot sees what it sees in the block.
6. The wait is counted in iterations after the 16th. Waits of 4, 8, 16, 32 and 48 are read after
   20, 24, 32, 48 and 64 iterations.
7. After the 16th iteration the slot still takes in, at every step, the output of the first layers
   at its own position. That output carries the rest of the prompt and not the cue. The cue is then
   held only in the slot's state.

## The answer

1. The answer is the score of the pair's first word less that of its second word at the slot. A
   word's score is the log of the summed exponentials of its scored spellings' scores, as in Part 1.
   An answer is right when its sign matches the right word.
2. Of the six spellings of Part 1, lower case, capitalised and upper case, each with and without a
   leading space, a pair is scored on those that are one token for both of its words after Huginn's
   blank line, where the reply begins (D-491 item 1). A spelling is one token there when the chat
   text followed by it tokenizes as the chat text and one token more. The two words of a pair never
   share a token. All 20 pairs stay. Under the rule of Part 1, which asks the lower case and the
   capitalised spelling of every word to be one token, three pairs would fail: winter and summer,
   where both words split in lower case and summer splits capitalised as well, and day and night
   and early and late, where the capitalised second word splits.
3. The spellings scored are these, also in `prereg/lm_wait_axes_part4.json`.

| pair | words | lower | capitalised | upper | space, lower | space, capitalised | space, upper |
|---|---|---|---|---|---|---|---|
| 0 | north, south | yes | yes | no | yes | yes | no |
| 1 | hot, cold | yes | yes | no | yes | yes | no |
| 2 | black, white | yes | yes | no | yes | yes | no |
| 3 | winter, summer | no | no | no | yes | yes | no |
| 4 | up, down | yes | yes | yes | yes | yes | no |
| 5 | day, night | yes | no | no | yes | yes | no |
| 6 | fast, slow | yes | yes | no | yes | yes | no |
| 7 | big, small | yes | yes | no | yes | yes | no |
| 8 | old, new | yes | yes | yes | yes | yes | no |
| 9 | hard, soft | yes | yes | no | yes | yes | no |
| 10 | high, low | yes | yes | no | yes | yes | no |
| 11 | light, dark | yes | yes | no | yes | yes | no |
| 12 | long, short | yes | yes | no | yes | yes | no |
| 13 | good, bad | yes | yes | no | yes | yes | no |
| 14 | early, late | yes | no | no | yes | yes | no |
| 15 | full, empty | yes | yes | no | yes | yes | no |
| 16 | top, bottom | yes | yes | no | yes | yes | no |
| 17 | true, false | yes | yes | yes | yes | yes | yes |
| 18 | near, far | yes | yes | no | yes | yes | no |
| 19 | strong, weak | yes | yes | no | yes | yes | no |

## Gate 2

1. Gate 2 is the accuracy after 32 iterations with the cue in view: the first layers masked as in
   every arm, and the block and the last layers causal throughout. It is the mean over each pair's
   episodes, with the 95% t interval over the 20 pairs, on the 1,600 episodes of the read half, and
   it passes when the lower end is at or above 0.90. A failure stops the part, and the stop is a
   result.
2. If gate 2 fails, the model with no mask at all runs on the first four twins of each pair, 160
   episodes, as description. It tells a failure of the model from a failure of the mask on the
   first layers, and it decides nothing (D-491 item 2).
3. Gate 2 runs on mains, about 1.4 hours on the digit text (D-491 item 4). Its time is estimated
   again on the real prompts and recorded before it starts (D-490 item 3). Timed on 64 episodes of
   the read half, in 8 batches spread over the lengths, with no score read, it takes 3.3 s an
   episode, 1.45 hours for the read half. The record is `reports/lm/wait_axes/part4_estimate.json`.

## Gate 3

1. Gate 3 is the margin at a wait of 4, after 20 iterations with the slot cut from the 17th. The
   margin is the accuracy less one half, the mean over each pair's episodes, with the 95% t interval
   over the 20 pairs, on the same 1,600 episodes. It passes when the lower end is at or above 0.10.
2. If the estimate on the real prompts stays under 4 hours, the same passes run to 64 iterations
   (D-490 item 4). They write the scores at waits of 8, 16, 32 and 48, and the slot's state after
   iterations 16, 17, 20, 24, 32, 48 and 64, to the data folder. None of these is read until gate
   4's ruling. Otherwise gate 3 runs to 20 iterations alone.
3. Gate 3 to 64 iterations takes about 2.8 hours on the digit text (D-491 item 4). Timed in the
   same way, with the states kept, it takes 6.6 s an episode, 2.95 hours for the read half. That is
   under 4 hours, so gate 3 runs to 64 iterations under D-490 item 4. It runs on mains and waits for
   gate 2's result.
