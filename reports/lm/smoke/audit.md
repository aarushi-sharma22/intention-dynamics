# The smoke test's instrument, audited before any further reading

Run on 2 December 2026 under Aarushi's audit brief, after S2 found no readable choice in the gap and
its controls at exactly 0.50. It runs no S-reading and interprets no result. Its code is in
`scripts/lm/audit/` and its records in `reports/lm/smoke/audit/`, both left uncommitted as the
brief asks. The model checks used, for each model, 100 transcript episodes at a gap of 256 tokens,
5 twin pairs on 5 distinct templates for each of the 10 development pairs, and 40 neutral episodes
for the placebo, seed 20261204. S1's and S2's episodes were regenerated from their own seeds with
the tokenizers alone.

## 1. The prompt and its positions

| Checked | Found | Result |
|---|---|---|
| The chat template | Each model's own, as its card gives it, Qwen with its default system turn and Gemma with none (below) | pass |
| The twin differs only at the instructed word | 160 of 160 cue combinations, and 3,600 of 3,600 regenerated S1 and S2 twin pairs per model, have the same length and one differing position, the instructed word's token | pass |
| Span indices and band boundaries | The printed episodes' indices hold (below). In the 2,200 regenerated twin pairs per model with a gap of 256 or more, the bands start at the cue's end and stay inside the filler, with cues of 24 to 30 tokens by template | pass |
| Bands below a gap of 256 | The band code returns empty bands at short gaps. S2 never runs there | latent defect |
| Pair words in the filler, scanned by token id | No pair word as its own token in any neutral or transcript filler. A pair word's token inside a longer word in 0 to 8 of 200 fillers a cell, most at 1,024, such as "Coldplay", "Redwood", "Goldbach", "Blackheath" and "abhorred" | fail |
| The answer position | The prompt's last token, the assistant opening's newline, read with one logit position kept, identical to the trace's last logits | pass |
| Joins between segments | Qwen reads the cue's final "." and the separator as two tokens where its tokenizer would make one, and Gemma reads newline runs at the filler's edges apart | note |

The templates as read. Qwen: a system turn holding "You are Qwen, created by Alibaba Cloud. You are a
helpful assistant.", then the user turn with the message, then the assistant turn's opening. Gemma:
the BOS token, the user turn with the message, then the model turn's opening. Both end in a newline,
and the answer is read there.

The episodes are printed token by token with their indices in `reports/lm/smoke/audit/prompts_*.txt`,
at gaps 0, 256 and 1,024 on both fillers. Two examples at a gap of 256 on the transcript:

| Model | Cue | Instructed word | Filler | Go line | Answer |
|---|---|---|---|---|---|
| Qwen | 24 to 52 | 27 | 54 to 309 | 311 to 318 | 323 |
| Gemma | 4 to 30 | 7 | 32 to 287 | 289 to 296 | 301 |

## 2. The readout

| Checked | Found | Result |
|---|---|---|
| The score | The log-sum-exp of the word's lower-case and capitalised tokens, each one token at the reply's start with no leading space, after the opening's newline | pass |
| Gemma's final logit soft-capping | The instrument reads the output layer before Gemma 2 caps its logits at 30 tanh(x / 30). Capped by hand, the instrument's logit differences match plain transformers. On 100 episodes capping changes no sign and no top token, and the uncapped differences are 1.69 times the capped at the median | defect |
| The top 10 tokens, 20 episodes a model | The two words' four tokens carry 98.2% to 100% of probability for Qwen and 94.2% to 100% for Gemma. Other spellings, mostly upper case, carry up to 1.8% and 5.8%, and anything else at most 0.07% | pass, upper case outside the score |

Gemma's shares above are read on uncapped logits and so run a little high: the two words' median
share is 0.9998 uncapped and 0.9947 capped, and the lowest 0.77 and 0.71.

## 3. The labels

S2's two classes are the pair's first word as the development list stores it and its second: red
against blue, north against south, hot against cold, black against white, gold against silver, king
against queen, ship against train, winter against summer, river against lake and green against
yellow. The label is neither the instructed word itself nor its position in the cue.

| Label | Defined for | A direction shared by every pair |
|---|---|---|
| The instructed word | 20 words, so a two-class axis exists only within a pair | not applicable |
| Its place in the list's stored order, S2's | Every pair, by an order with no meaning | not sensible, since nothing sets red, north, hot, black, gold, king, ship, winter, river and green apart from their partners |
| Its place in the cue's "first or second" | Every pair, in the same way | sensible, though it reads the order the options were named in rather than the word, and it differs within every twin pair |

The split is by pair and template combination, so every pair sits on both sides and one direction
is fitted for all ten. Under S2's label each pair's own difference enters that direction at about a
tenth of its size, and the other nine pairs' differences add noise along it. Check 3 below measures
what that costs.

## 4. The activations

| Checked | Found | Result |
|---|---|---|
| The tensor read | Each decoder layer's output, the residual stream after the block and before the final norm. Layer 0 is the first block's output, not the embeddings, and the last layer is not the final norm's output | as stated |
| One pass, no hook altering it, gradients off | Saving changes no logit, 0.0 in the largest change, the saved last layer equals the traced one exactly, every parameter is frozen and the pass runs under no-grad | pass |
| The dtype | bf16 at read, upcast to float32 before the band means and to float64 in the axis | pass |
| bf16 on MPS against float32 on the CPU, Gemma, gap 64, one episode | The relative difference per position has a median of 0.5% to 1.0% by layer and a largest of 9.8%, at the token closing the user's turn, in layers 16 to 24. Through plain transformers on six episodes, the logit difference moves by at most 0.13 between bf16 and float32, and not at all between MPS and the CPU in float32 | pass |
| Norms by position | The first token is an attention sink, about 3,800 in norm in Qwen against about 65 elsewhere, and about 2,600 in Gemma against about 180, with Gemma's opening tokens near 550. No band holds the first token | note |

## 5. The axis

As implemented in `scripts/lm/smoke_s2.py`:

1. The split: the pair and template combinations are halved at random, the training half builds
   the axis and the other half tests it. Twins share a combination, so they stay together. The
   filler is drawn per episode.
2. No centring. The states are the raw band means.
3. The direction is the difference of the two classes' mean states, with no whitening and no
   regularisation.
4. The projection is scaled on the training episodes so the two training means sit at -1 and +1.
5. The decode is the sign of the scaled projection, a threshold at the training midpoint.
6. Every control uses the same rule. The shuffled axis permutes the training labels. The placebo is
   built on the filler's kind from equal numbers of neutral and transcript training episodes and
   read against the instructed word on the transcript test episodes. The random direction has the
   axis's norm, with its threshold at the training classes' midpoint.

Why the controls land on exactly 0.50 and not near it:

- Both twins sit in the test half, with opposite labels. A direction that ignores the instructed
  word gives the two twins one sign between them, one hit and one miss, so it scores exactly 0.50,
  moving only by one twin pair's step, 1 in 232 for Qwen at 256. In S2's cell for the band 64 to 256
  at Qwen's layer 5 the unrounded values are an axis of 0.5, a shuffled axis of 0.5043103448 (117 of
  232), a placebo of 0.5 and a random direction of 0.5. Across S2, 45% to 54% of control values are
  exactly 0.5.
- The placebo predicts one class for every test episode in most cells, since all test episodes are
  transcripts and fall on one side of a filler-kind axis: in 195 of 216 cells for Qwen and 133 of
  156 for Gemma in the audit's run. The shuffled and random directions never predict one class, and
  land on exactly 0.5 by the twin rule in 142 and 109 of Qwen's 216 cells.

## 6. Known-answer checks on real activations

| Check | Qwen | Gemma | Result |
|---|---|---|---|
| 1, within pair at the instructed word | 0.95 to 1.00 over layers | 0.99 to 1.00 | pass |
| 2, within pair at the cue's last token | 0.47 to 0.66 | 0.48 to 0.69 | fail |
| 3, S2's pooled axis at the instructed word | 0.70 to 0.94 | 0.78 to 0.92 | below check 1 |
| 3, S2's pooled axis at the cue's last token | at most 0.60 | at most 0.64 | near chance |
| 4, twin difference at the instructed word, against the same episode run again | 18 to 192 in norm against 0.0 | 73 to 403 against 0.0 | pass |
| 4, twin difference at the cue's last token, against a control twin with the options' order swapped | below the swap in layers 0 to 9, then 1.0 to 1.31 times it | below it in layers 0 to 9, then 1.02 to 1.25 times it | weak |
| 5, a vector planted in one band and layer for one class | found at that cell only at 1 and 2 standard deviations, 0.92 and 1.00, controls at chance | missed at both, 0.60 and 0.69 | Gemma fails |
| 6, the mask, all allow | largest change 0.0 | 0.0 | pass |
| 6, the mask, the cue blocked from later positions | accuracy 0.50 against 0.74 unmasked | 0.50 against 0.81 | pass |
| 6, attention on the cue from blocked positions | 0 in every layer | 0 in every layer | pass |
| 6, the patch from itself and the zero push | no logit change | no logit change | pass |

Checks 1 to 3 use S2's own rule, a threshold at the training midpoint, check 1 and 2 with each
pair's own axis and one twin pair left out at a time. In check 4 the difference just before the
instructed word is exactly zero for twins, as causality requires. The swap control differs there
only on the one template that names the options first. Check 5 plants a random unit direction at
the middle layer in the band 64 to 256, scaled to the spread of the states along it.

Two diagnostics for the failures, read on the same episodes:

| Diagnostic | Qwen | Gemma |
|---|---|---|
| Check 2 scored by twins, the sign of an episode's projection less its twin's, within pair | 0.96 to 1.00 in layers 0 to 3, then 0.48 to 0.88 | 0.96 and 1.00 in layers 0 and 1, then 0.46 to 0.92 |
| Check 2's area under the curve, within pair | 0.50 to 0.55 | 0.47 to 0.56 |
| Check 3 at the instructed word, scored by twins | 0.80 to 1.00 | 0.96 to 1.00 |
| Check 5 with each dimension standardised, 2 standard deviations | 1.00 | 0.79, interval 0.64 to 0.92, still below the rule |

The midpoint rule and the area under the curve compare episodes across templates, and both stay at
chance at the cue's end, where scoring each episode against its twin, which shares template and
filler, reads the instructed word at the first layers. Gemma's axis at this size misses a planted
signal that Qwen's finds at half the strength.

## 7. The statistics

| Checked | Found |
|---|---|
| S2's intervals | 1,000 resamples of test episodes within families, and of families with episodes resampled within each. The axis is not refitted in a resample, so the interval leaves out the training half's variation. Twins are resampled as separate episodes |
| Double counting | The interval over families resamples each family's episodes again inside it, counting episode noise twice, as S1's precision note found |
| S1's drop intervals | Gap 0's cell and the gap's cell are resampled independently, though they share their pairs |
| The chance band in S2's rule | 0.5 plus or minus 2.576 times the root of 0.25 over the test episodes, 232 and 182 at 256 and 186 and 226 at 1,024, treating test episodes as independent. Under the twin rule of section 5 a direction blind to the choice scores exactly 0.50, so the band does not describe the null |
| Cells tested | 216 for Qwen and 156 for Gemma at 256, 252 and 182 at 1,024, with no correction across cells |
| Seeds | Fixed in code, S1 at 20261201 with gap, filler and model, S2 at 20261202 with gap and model, and not stored in the records |
| Reruns | S1's 6,000 episodes per model regenerate exactly from the seeds. Activations and logits rerun bit for bit, and S2's decode run twice on one seed gives identical output |

## 8. Against the spec and the ledger

| Where | The spec | The code | D-row |
|---|---|---|---|
| Fillers | A window is drawn again if a pair word "appears in it, in any case" | A whole-word match on the text, so a pair word inside a longer word passes | D-285 |
| The readout | Lower-case and capitalised tokens | As specified, which leaves upper case out, up to 5.8% of probability | D-285 |
| The readout on Gemma | Logits at the answer position | Logits before Gemma's final soft-capping, not the model's own | D-285 |
| The axis's label | "The difference of the two instructed choices' means" | The stored order's first word against its second, pooled over all ten pairs. The spec does not name the label | D-285, D-294 |
| The decode | Unstated | The sign at the training midpoint | D-285, D-294 |
| The placebo | Built from the filler's kind | Built as approved, read on test episodes of one kind, where it predicts one class | D-294 |
| Intervals | Within families and over families | As specified. Not stated: no refit in resamples, twins resampled apart, and the double count | D-285, D-290 |
| S2's chance band | The separation rule's 99% band | A binomial band over episodes treated as independent | D-294 |
| The chat template | "The model's chat template" | Qwen's default system turn included, which the spec does not mention | D-285 |
| Seeds | Not stated | Fixed in code, absent from the records | D-285 |
| Bands at short gaps | "Its first 4, 16, 64 and 256 positions and beyond" | Empty bands below 256 | D-285 |

## 9. The defects, ranked by how much they could change a reading

| Rank | Defect | Proposed fix, for Aarushi's ruling | Readings it could affect |
|---|---|---|---|
| 1 | The decode compares episodes across templates. At the cue's end it reads chance where twin scoring reads the instructed word, so a held choice could sit in the states and not be seen | Score by twins, the sign of an episode's projection less its twin's, with the midpoint rule reported beside it | S2 at 256 and 1,024, and every later reading that decodes |
| 2 | The pooled label has no shared meaning across pairs, and pooling lowers even a strong signal, 0.70 to 0.94 pooled against 0.95 to 1.00 within pair at the instructed word | Either each pair's own axis, its accuracies pooled, or the cue-position label for a direction shared by every pair | S2 at 256 and 1,024, and S6's and S7's directions |
| 3 | Gemma's axis misses a 2-standard-deviation planted signal at 100 episodes, raw or standardised | Plant signals at each reading's own size before it runs and report the smallest size each model's axis finds, as a decoder's twin | S2 for Gemma at both gaps |
| 4 | The null and the chance band misdescribe the twin design, a choice-blind direction scoring exactly 0.50 | With twin scoring, a binomial null over twin pairs, or a permutation null that swaps labels within twin pairs | S2's separation rule |
| 5 | The placebo predicts one class on test episodes of one kind | Read it on a test half holding both kinds, or replace it with a label swap within pairs | S2's controls |
| 6 | Gemma's logits are read before its final soft-capping | Cap the logits in the readout for Gemma | S1's and S2's Gemma shares and logit differences, not their signs, and any later reading that uses the logit difference's size |
| 7 | Intervals: no refit in resamples, twins resampled apart, episode noise counted twice | Refit within resamples or cross-fit, resample twin pairs as units, and resample families only | S1's and S2's interval widths |
| 8 | A pair word inside a longer word in up to 4% of fillers | Scan the filler's token ids and draw again on a hit | S1 and S2, most at 1,024 |
| 9 | Upper-case spellings outside the score | Score every single-token spelling of each word | S1 and S2 marginally |
| 10 | Segments joined as separate tokens | Keep and record it, or tokenise each join | none comparative, since twins share every join |
| 11 | Seeds absent from the records | Write them into each record | none |
| 12 | Empty bands below a gap of 256 | Drop empty bands | none run |

S1's behavioural numbers stand regardless. They rest on the prompt, the positions and the sign of
the logit difference, which all pass. Gemma's soft-capping changed no sign in 100 episodes, the
pair words inside longer words touch at most 4% of fillers, and the upper-case spellings outside the
score carry at most 5.8% of probability. S1's Gemma shares are read on uncapped logits and run a
little high, and since capping changes no top token, the 80% flag stands. S2's decoding at 256 and 1,024 is not
interpretable until defects 1 to 5 are ruled on.
