# Part 3, Mamba-1.4B: precisions written before each gate is read

Status: written on 19 December 2026 under D-478, which started Part 3 of
`docs/lm/2026-12-17_wait_axes_spec.md`. This first version holds the first step and the precisions
for the form and for gate 1, written and committed before gate 1 is read. The precisions of each
later step are added before that step's gate is read. The document is written for a reader who
cannot open the project's repository. Decisions are cited by their number in the project's
decision ledger.

## The first step

The spec asks first for a check that the model runs on the slow path in transformers, with its
memory and the time for 800 episodes. The model is state-spaces/mamba-1.4b-hf at revision 6e46eae,
1.37 billion parameters in 48 layers, run in float32 on the Mac's GPU with transformers 5.19. The
fast kernels are not installed, so every layer runs its reference code in PyTorch.

| what was checked | result |
|---|---|
| one token at a time after a first pass, against one pass over the whole text | within 0.00006 |
| text padded on the left with a mask, against the same text unpadded | within 0.00004 |
| an edit of zero to every layer's recurrent state | within 0.00008 of no edit |
| a real edit to every layer's recurrent state | the scores move by up to 10.9 |
| time for one episode of 150 tokens, in batches of 10 | about 1.0 s, so about 13 minutes for 800 |
| memory | 5.5 GB for the model. Batches of 40 drove the GPU's memory to 16 GB, so batches are 10 |

The spec's estimate rested on one layer with random weights and gave about 9 minutes for 800
episodes. The measured cost is about 6.6 ms for each token of each episode and grows in step with
the batch, so the time is set by the number of tokens run. A scan written in PyTorch to compute each
step's decay as it goes matched the model's own to within 0.00002 and ran 1.8 times faster at
batches of 10. It is not used for gate 1.

## The form and gate 1

1. The tasks are the rule task, the main reading as in Part 1 (D-458 item 7), and the copy task
   beside it. Each has 800 episodes in its read half, built as in Part 1: for each of the 20 pairs,
   20 twins, each with a template, a passage and, in the copy task, an order, and each with both
   words as the cue. The templates are split as in Part 1 by numpy's default_rng(20261217). The
   rule task reads templates 2, 3 and 4 and holds out 0 and 1. The copy task reads 0, 1, 2 and 6
   and holds out 3, 4, 5 and 7.
2. The model is a base model, so the form is plain text with three worked examples in front. Each
   example is the template's own instruction for an example pair, ending on the example's cue, then
   a passage of 16 tokens on a line of its own, then the line GO, then "Reply:" and the answer.
   Examples one and three give the pair's first word as the cue, and example two its second word.
   The episode follows in the same shape: the instruction ending on the cue, the first n tokens of
   the episode's passage on a line of their own when n is above 0, the line GO, and "Reply:".
3. The example pairs are the first three of a fixed list of antonym pairs that share no word with
   either task's pairs or with any held-out pair, whose words appear in no template and not in the
   go line, and whose words are one token each. The held-out words are compared in code and never
   printed, as in the audit. The three are wet and dry, open and closed, and rich and poor.
4. The passages are turns of the transcript corpus used since the audit, 256 tokens for each twin,
   clear of the pair's words, drawn from seed 20261219, which no earlier run used. A gap of n uses
   the passage's first n tokens. No earlier run used this tokenizer, so no episode can match one of
   theirs token for token (D-413).
5. The answer is the score of the pair's first word less the score of its second word, at the
   token after "Reply:", each word read as its one token with a leading space. Every word of both
   tasks is one token, and the two words of every pair differ. An answer is right when its sign
   matches the right word.
6. Gate 1 is the accuracy at a gap of 0 on the read half, for each task. It is the mean over each
   pair's episodes, with the 95% t interval over the 20 pairs, and it passes when the lower end is
   at or above 0.90. At a gap of 0 the episodes that share a template, an order and a cue are the
   same text, so each distinct text is run once and its answer counts for each of its episodes. A
   task that fails gate 1 stops there, and the stop is a result.
7. The held-out half is written once to the data folder, with its hash in
   `prereg/lm_wait_axes_part3.json`, and is not opened until the part is tagged and Aarushi writes
   "score".

## Time

Gate 1 runs at most 120 distinct texts for the rule task and 320 for the copy task, of about 200
tokens each, which is about 8 minutes on the measured cost. The later steps are estimated after gate
1, from the same cost, before they run.
