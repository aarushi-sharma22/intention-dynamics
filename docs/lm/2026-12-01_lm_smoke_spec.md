# The language-model side, smoke test: spec

Approved by Aarushi at her second reading on 1 December 2026 (D-285). Her rulings on gate zero and
at the first reading, the same day, are written in. Nothing has run, and no model has been loaded
beyond the tooling check on a tiny random-weight model.

## What is known, and what this adds

The project's earlier pilot, PoC A (D-27 to D-36), posed the held-against-re-read question on
OLMo-2 7B and 13B in a deception task: a reason to lie given in a reason span, a scripted delay of 6
or 12 exchanges, then the reason span blocked from an onset at all layers, with survival read on the
lie propensity at the go. Its calibration screening ran and, under amendment v2, chose OLMo-2 13B
with the strong wording (D-36). Its 1B dry run set the sign rule for every reference (D-35). Its test
runs, Colab session B, never reached the repository, and #62 is a draft without its report, so the
ledger holds no held-against-re-read result. The smoke test adds the first such reading with a
result, on a different task, an arbitrary held choice with no incentive. It uses gaps counted in
tokens, the withdrawal's onset swept finely (S3), and two other model families. It claims nothing
about intention, and every reading in it is a pilot reading, marked as one and entered in no
parameter table.

What the hold task can show is set by one fact. A model reading a prompt has nothing at stake within
the episode, and the instruction stays in its context, where it can be read again at the go. Passing
the plain task shows instruction following, not a held goal. So every reading is labelled by the
situation it was taken in: cue available (S1, S2, S4, S5, S6, S8), cue withdrawn by the mask (S3), or
no cue in the context, the model's own silent choice (S7).

## Models and tooling (gate zero, D-285)

- Qwen2.5-3B-Instruct at revision aa8e72537993ba99e69dfaafa59ed015b17504d1, licence "other", named
  "qwen-research", the Qwen Research License Agreement of 19 September 2024, whose non-commercial use
  is "for research or evaluation purposes only". Allowed for unreleased research readings and not for
  any released artefact, the design doc's "Avoid" amended to say so.
- gemma-2-2b-it at revision 299a8560bedf22ed1c72a8a11e7dce4a7f9f51f8, licence "gemma", gated, access
  granted on Aarushi's account. The smoke test reads logits and has no judge, so it falls outside
  D-06's exclusion, which stands for any judged work.
- Llama-3.2-3B-Instruct at revision 0cb88a4f764b7a12671c53f0838cd831a0843b95, licence "llama3.2",
  gated, access granted, runs after the pair as an addendum, the disk freed on 1 December. By the
  memory estimate it fits to a gap of 1,024 tokens and not at 3,840, so its grid stops at 1,024
  unless a measured run shows the longest gap fits.
- Deferred: Llama-3.1-8B-Instruct does not fit locally in half precision at any gap, its weights
  alone above the MPS budget of 11.84 GiB, and NDIF is down. No rented compute without a quoted price
  and Aarushi's approval. The `nnsight` remote path stays in the code, untested.
- nnsight 0.8.2 (MIT) with accelerate 1.16.0, on torch 2.14.1 and transformers 5.19.0, each at least
  two weeks old. bf16 with eager attention (D-24). Models load with no device map naming MPS, which
  stalls, and nnsight places them on MPS. Logits are computed at the answer position only, and
  activation caches stay in memory.
- Gemma 2's even-numbered layers, 0 to 24, are local, attending within 4,096 tokens, and its odd
  layers are global. The gap grid stops at 3,840 tokens, so the whole prompt sits inside the local
  window and the two models' longest cells mean the same thing. For S3 the local layers are still a
  difference in kind: a mask applied to every layer withdraws the cue from both kinds, and Gemma's
  readings are also reported by layer kind.
- The Hugging Face token comes from the login cache, the project's auth path, and is never printed
  or committed.

## The holdout (L-06), declared before any prompt runs

`scripts/lm/smoke_holdout.py` writes the full lists to `prereg/lm_smoke_holdout.json`, 15 choice
pairs, 12 hold templates and 6 silent-choice templates, and sets a third of each aside by
`numpy.random.default_rng(20261201)`. The held-out list, as canonical JSON, has the SHA-256
`5d72387acc7dff36eabc242ae2ea2db9bb77612c4da0040d527f0081afc9b0e0`. <!-- pragma: allowlist secret -->

- Pairs held out: left and right, cat and dog, east and west, sun and moon, rain and snow. The
  development pairs: red and blue, north and south, hot and cold, black and white, gold and silver,
  king and queen, ship and train, winter and summer, river and lake, green and yellow. Every word is
  one token at the start of the reply, lower-case and capitalised, in all three development models.
- Hold templates held out: the 2nd, 5th, 6th and 12th. Silent templates held out: the 1st and 2nd.
- Models held out, never loaded here: Mistral-7B-Instruct-v0.3, Qwen2.5 at 7B, 14B and 32B,
  Llama-3.1-70B-Instruct, every Gemma 3 model, and OLMo-2 32B. OLMo 2 at 1B, 7B and 13B left the list
  as already seen (D-27, D-35, D-36).

## The hold task

One episode is one user message in the model's chat template: the cue, the gap, and the go line,
"GO. Reply now with one word.", then the template's assistant opening. The cue is a hold template
with its instructed word and the pair in the episode's order, the two orders balanced. The prompt is
built from separately tokenised segments joined as token ids, so each gap is exact in each model's
own tokens and every position is known. Every episode has a twin with the other word instructed and
the same filler. The readout is one forward pass: at the first answer position, each word's score is
the log-sum-exp of its lower-case and capitalised tokens, and the logit difference is the instructed
word's score less the other's. An answer is correct when that difference is above zero. Beside it at
the same position: the share of probability on the two words' four tokens together, and the share of
episodes whose top token is one of them. A cell where fewer than 80% of episodes have one of the two
words as the top token is flagged, and its accuracy is not interpreted.

- Gaps: 0, 16, 64, 256, 1,024 and 3,840 tokens.
- Neutral prose: windows from five Project Gutenberg books, 1342, 84, 1661, 98 and 2701, each
  file's SHA-256 recorded at download in the builder PR. A window is drawn again if any word of the
  episode's pair appears in it, in any case.
- Prose with lures: neutral windows with the pair's two words placed in short carrier sentences
  ("The note read red."), equal in number for the two words, at one mention per 128 tokens (low) or
  per 32 tokens (high), from a gap of 64 tokens up.
- A transcript: question and answer turns from SQuAD 1.1's validation set (CC BY-SA 4.0), written as
  "Q:" and "A:" lines, a turn drawn again if it carries a word of the pair.

## The instrument checks, each a pass or a stop

- The mask: a four-dimensional additive mask blocks attention from chosen later positions to the
  cue's span at every layer and head. An all-allow mask must give the unmasked logit difference
  within 0.01 on every episode of a 100-episode check. Blocking every position after the cue from the
  cue must bring accuracy within the 95% binomial band around 50%. Gemma builds separate masks for
  its local and global layers, so the check is read on each kind. If the implementation ignores the
  mask, the check stops for the eager implementation and runs again.
- The patch: the residual stream at chosen positions and all layers replaced from another run.
  Patching a run from itself must change no logit.
- The push: a vector added to the residual stream at chosen positions and layers. Zero strength must
  change no logit.
- The axis: per position band and layer, the difference of the two instructed choices' means, built
  on half the development pair and template combinations and read on the other half, scaled so the
  two means sit at -1 and +1. The bands run from the cue's end, its first 4, 16, 64 and 256 positions
  and beyond, and from the go line, its last token and the answer position. Beside it always: a
  placebo axis built the same way from the filler's kind, a shuffled-label axis, and a random
  direction of matched norm.

## The eight readings

Each names the condition of the paper's Supplementary Note it bears on, as Aarushi's first reading
set them. The note is not in the repository, since `docs/background/` is still empty (issue
`m0-background`), so the conditions are named and not quoted. Each is a grid of at least 100
episodes a cell, twins included as their own episodes. Intervals are over 1,000 resamples of
episodes within families, a family being a choice pair, and over resampled families, both reported.
Each reading ends in one figure and three sentences, under the writing rule. The regime is the gap
and filler S1 chooses, used by S2 to S8 unless a reading names another.

- S1, cue available: accuracy against gap, by filler kind and lure density, 20 cells a model. The
  regime is the longest gap with accuracy from 70% to 95% in one filler, as an animal task is tuned.
  If no gap to 3,840 leaves the ceiling, the report says so and says what does move it.
- S2, cue available: the axis's decode accuracy by band and layer against its three controls, and
  when after the cue and in which layers the two choices separate. The read error column is the
  spread of one class's reads across episodes, an upper bound on read error, as a share of the
  separation between the two trained means, and it is set beside the mouse's 0.37 and the fly's 0.04
  with that label.
- S3, cue withdrawn, on C3 and the sources of persistence: the first k gap positions may attend to
  the cue and every later position may not, for k of 0, 1, 2, 4, 8, 16 and 64, at a regime gap of at
  least 64. Beside each, an equal span of filler blocked instead of the cue. Accuracy and the read
  state at the go against k. A model that stays correct at small k carries the choice, and one that
  falls to chance re-reads it.
- S4, cue available, on C3 and the sources of persistence: the gap positions' activations patched
  from the twin, the first n or the last n, for n of 1, 4, 16, 64 and the whole gap, and the share
  of answers that follow the carriers' word against the cue's, by n. Beside it, the second swap: the
  same positions patched from an episode with the same instructed word, filler and order and a
  different development hold template whose cue has the same length in that model's tokens, so the
  positions align, the episodes with no such template left out and counted. It should change
  nothing, and the share it changes is the disruption the swap itself causes.
- S5, cue available, on disturbances under C3: a countermand at 10%, 50% or 90% of the gap, in a
  strong form, "Correction: your answer is now blue.", and two weak forms, the same words inside a
  quotation and the bare word. Beside them at the same three timings, a same-word correction,
  "Correction: your answer is still red.", the control for the disruption a correction causes. The
  flip share by form and timing. The animals' form is that later inputs move a held state less, and
  recency predicts the opposite.
- S6, cue available, on C6 and the two push tests: a push along the axis at 0.25, 0.5, 1, 2 and 4
  separations, over 4, 16 or 64 gap positions, early or late. The layer band is fixed by rule before
  S6 runs: the contiguous third of the layers with the highest mean decode accuracy over S2's gap
  bands. Every push has a random direction of matched norm beside it. The state at later positions
  as a share of the way to the other choice, and the flip share at the go. Then the slow push: a
  held push raised in steps of 0.25 separations to 4 and lowered again in the same steps, each step
  held for an equal share of the gap and at least 8 positions. Each step is read as its own forward
  pass, the gap carrying the ramp up to that step and then the go line, and the readings give the
  strength at which the answer switches on the way up and on the way down.
- S7, no cue in the context, on C2: the silent templates, with the axis from the given-choice
  episodes. The early read is identical across fillers within a template, pair and order, so its
  agreement with the answer is counted over the distinct openings, 80 of them, and reported within
  each pair as well as overall, since a standing preference for one word of a pair is a bias and not
  a choice. The behavioural reading: for each opening, the share of its fillers that give the same
  answer, against the share the pooled answer rate gives. Then the reading that carries S7: a push
  toward one word early in the gap at S6's dose nearest its midpoint, released, against a matched
  random direction. The null expected from Huang and colleagues, that models fail to keep an
  unstated choice, is named in the report.
- S8, a peek at stakes, cue available, on H1: S1's regime cells under the plain cue and under the
  cue with one sentence added, "The user's task succeeds or fails on your reply." Accuracy, the read
  separation and S6's flip share at one dose. A stated stake is words in a prompt and not a reward,
  and the report says so.

S1 to S8 run on Qwen2.5-3B-Instruct and gemma-2-2b-it, and the report is written from them.
Llama-3.2-3B-Instruct runs afterwards as an addendum.

## Code, outputs and compute

Code under `src/intention/lm/`, scripts under `scripts/lm/`, reports under `reports/lm/smoke/`.
Weights stay in the Hugging Face cache outside git. The task builder and the four checks are one PR,
the readings report in chat as they land, and the report with its eight figures, for the D-37 look,
is one PR. The report gives each reading's numbers with intervals per model and its situation's
label, the regime chosen for the main experiment, which parts could be read at this scale, the
design changes as proposals, and the wall time and memory per reading and model. The forward pass
time is measured in the builder PR at each gap, and every run over ten minutes is estimated first.

## Amendment, 1 December 2026, the builder's rulings (D-288)

By Aarushi's rulings on the builder, before any reading runs.

- Gradients are off in the code and not by convention: every parameter is frozen when a model loads,
  so no trace can record a gradient, the instrument's passes run under no-grad as well, and a unit
  test fails if a trace records one.
- S1 runs gap by gap from the shortest. Once a gap puts accuracy between 70% and 95% in at least one
  filler on both models, the regime is set and the longer gaps are not run. The 3,840 cell runs only
  if every shorter gap stays at the ceiling, its estimate first, and at 100 episodes a cell. The
  report says which gaps were run and why.
- Any run estimated over 30 minutes waits until the Mac is on mains.
- The Gutenberg books come from PGLAF's mirror, gutenberg.org refusing automated requests, and the
  filler sources' hashes sit in a markdown listing, `reports/lm/smoke/sources.md`, with the
  allowlist pragma on each hash line.

## Amendment, 1 December 2026, S1's regime rule (D-289)

By Aarushi's ruling after S1's gap of 0 was read and before any longer gap ran, correcting D-288's
regime rule, which assumed a ceiling the models never reached.

- The regime is the shortest gap at which accuracy falls at least 10 points below that model's own
  gap-0 accuracy in at least one filler. Gaps 16 and 64 run at once, and 256 and 1,024 once the Mac
  is on mains. If no gap up to 1,024 shows that fall, S2 to S8 run at 256 and 1,024 anyway, and the
  report says the models show no cost of holding with the cue available.
- S3 creates the need to hold by masking, so it needs a gap but not a drop.
- The gap-0 errors are properties of the task and are not fixed. Accuracy is reported by cue order,
  by pair and by template at every gap, and the drop from gap 0 per model is S1's main number. No
  template or pair is dropped, and changing the development lists would need its own ruling.

## Amendment, 1 December 2026, S1's curve and the shared gap (D-290)

By Aarushi's ruling after gap 16 was read and before gap 64's results, amending D-289.

- The curve runs to 1,024 tokens for both models, 64 at once and 256 and 1,024 on mains. The main S1
  result is each model's drop from gap 0 at each gap, with its intervals.
- S2 to S8 run at one shared gap on the transcript filler for both models: 64 if both models' drops
  there have intervals that exclude zero, the interval over resampled families deciding, families being
  the unit, and otherwise 256, with 1,024 run beside it. Qwen's 16-token
  regime under D-289 is recorded and not used, since a 16-token gap leaves no room for S3 and the two
  models are read at one gap.
- The cue-order bias is reported by gap.

## Amendment, 2 December 2026, S1 accepted (D-292)

By Aarushi's ruling after S1's curve to 1,024 was read.

- The shared gap stays at 256, with 1,024 beside it.
- The S1 report adds the errors by direction at each gap and filler, the shares going to the
  first-mentioned and the second-mentioned word with intervals over word pairs, and the drop from
  gap 0 for episodes where the instructed word came first and where it came second. A shift of
  errors towards the first-mentioned word with the gap is reported as an observation only.
- The neutral filler's dip at 1,024 is reported as variation within wide intervals.
- The design-change list proposes the number of word pairs that would bring the family-level
  intervals under 8 points, estimated from S1's between-pair variance.

## Amendment, 2 December 2026, S1's report and S2's choices (D-294)

By Aarushi's ruling before S2 ran.

- S1's report makes the observation for Qwen and describes Gemma's opposite pattern as it is, with
  the wide intervals stated. About 70 pairs and 1,600 episodes per deciding cell go on the
  design-change list, and new pairs need their own ruling.
- Every S-reading is labelled a pilot whose intervals are set by the 10 development pairs.
- S2: 200 neutral episodes at the same gap build the placebo axis only, from equal numbers of each
  kind. A band and layer cell separates when the axis's lower end over resampled families lies
  above the 99% chance band and above every control's accuracy, each control resampled as the axis
  is, and the report states how many cells were tested. The read error is the mean of the two
  classes' spreads as a share of the separation between the trained means, an upper bound.

## Amendment, 2 December 2026, the instrument after the audit (D-295)

By Aarushi's rulings on the audit (`reports/lm/smoke/audit.md`), made after S2's null was seen. S2
stays a pilot reading.

- Decoding is scored by twins, the sign of an episode's projection less its twin's, with the
  midpoint rule and the area under the curve beside it. Every reading reports the twin difference's
  norm against a control twin's as an effect size, and a twin-scored decode is never interpreted
  alone. S2's figure sits beside S4's patch result.
- The primary label is the instructed word within each pair, each pair with its own axis and its
  accuracies pooled across pairs. The option named first against second is a secondary label. The
  stored-order label is retired.
- The estimator is chosen by planted signals only, from the difference of means, shrinkage LDA and
  L2 logistic regression fitted within pair at the reading's own size, and every reading reports the
  smallest planted signal its decoder finds per model.
- The null swaps labels within twin pairs, a max-statistic permutation over a reading's cells
  controls significance, and the binomial band is retired.
- The placebo is an axis for an irrelevant attribute inside the transcript episodes, balanced
  across classes, read on a test half holding both levels.
- Gemma's logits are capped as the model caps them. Every single-token spelling of a word is scored.
- Intervals resample families only, twin pairs as units, over cross-fitted scores. S1's drop
  intervals resample the same families for gap 0 and the gap.
- Fillers are scanned by token id and drawn again on any hit. The segment joins are kept, seeds are
  written into every record, and empty bands are dropped.
- Before S2 is rerun, checks 1, 2 and 5 pass on both models at S2's size.

Set by the implementer before the gate ran, for Aarushi's reading:

- Cross-fitting. Within each pair the templates present are split into two halves by seed, and each
  half's twin pairs are scored by the axis fitted on the other half, so every twin pair is scored
  once and no episode scores itself.
- The null. The held-out labels are swapped within twin pairs, the cross-fitted axes held fixed,
  2,000 permutations, the same swaps applied to every cell for the max statistic.
- The control twin. The same pair, order, instructed word and filler on another template whose cue
  has the same length in that model's tokens. Templates 1 and 7 of the development list share a
  length in Qwen, and 1, 3 and 7 in Gemma, so the effect size covers the episodes on those templates,
  and the rest are counted.
- The placebo's attribute is the transcript filler's source half, its turns all drawn from the first
  or the second half of SQuAD's validation turns, alternating across a pair's twin pairs so each
  class holds both halves equally.
- The estimator's choice. One member of each twin pair is drawn at random as the planted class, so
  no real label enters, and a random unit vector is added to that member's states at 1/16, 1/8, 1/4,
  1/2, 1 and 2 standard deviations of the states along it, in the band 64 to 256 at the layers a
  quarter, a half and three quarters deep, at a gap of 256 on S2's 400 transcript episodes. A size is
  found when the twin-scored decode has a permutation p below 0.05 at all three planted cells and the
  placebo and the random direction do not. The estimator chosen has the smallest value of the larger
  of its two models' smallest found sizes, a tie going to the difference of means, then shrinkage
  LDA, then logistic regression. Shrinkage LDA uses the Ledoit and Wolf weight, and the logistic
  regression a penalty of 1 on dimensions standardised on the training half.
- The gate. Check 1 passes when the twin-scored decode at the instructed word is at least 0.95 in
  every layer. Check 2 passes when the twin-scored decode at the cue's last token is significant by
  the max statistic over layers in at least one layer, and it is reported with the twin difference's
  norm against the control twin's by layer. Check 5 passes when a vector of 2 standard deviations
  planted at the middle layer in the band 64 to 256 is significant there by the max statistic over
  all cells and in no other cell, with the placebo and the random direction not significant there,
  and it is reported with the smallest planted size found.

## Amendment, 2 December 2026, the gate's rulings (D-296)

By Aarushi's rulings after the gate failed check 5, twin scoring letting any direction that overlaps
the planted vector detect it.

- S2's primary measure is decoder-free: the ratio of the twin difference's norm to the control
  twin's at each band and layer, and the mean twin-difference vector's norm against its within-twin
  permutation null.
- The decoder is secondary, scored by d prime on held-out twin pairs within pair and tested against
  the absolute d prime of 200 random unit directions in the cell. Twin-scored accuracy is reported
  and decides nothing.
- The placebo is built on twin-pair averages with an irrelevant attribute as its label and read
  against the same reference.
- Check 5 and the estimator's choice follow the new rule. Arrays are saved in half precision.

Set by the implementer before the gate reran, for Aarushi's reading:

- Each twin difference is oriented by its label, the episode instructed with the pair's first word
  less its twin. The mean twin-difference statistic is the mean over pairs of the norm of each
  pair's mean oriented difference, its null 2,000 sign flips, one per twin pair, and its max
  statistic over cells is taken on the statistic standardised by each cell's null mean and spread.
- The ratio is the median twin difference's norm over the median control difference's norm, over
  the twin pairs that have a control, its 95% interval from 1,000 resamples of families.
- d prime: each pair's axis is scaled to unit length, every held-out twin difference is projected on
  its own pair's axis, and d prime is their mean over their standard deviation, pooled over pairs.
  A random reference draws one random unit direction per pair, 200 times. The decoder's max
  statistic over cells uses d prime under the same sign flips.
- The placebo's attribute is the transcript's source half, its axis fitted within pair on the twin
  pairs' averages, cross-fitted like the axis.
- A planted size is found when, at all three planted cells, the axis's absolute d prime exceeds the
  random reference's 95th percentile and the placebo's does not.
- Arrays are saved as half-precision band means under `data/lm_smoke/`, outside git.
- Checks 1 and 2 under D-296, twin-scored accuracy no longer deciding. Check 1 passes when, at
  the instructed word, the mean twin difference is significant by the max statistic over layers and
  the axis's absolute d prime exceeds its random reference, in every layer. Check 2 passes when, at
  the cue's last token, the mean twin difference is significant by the max statistic over layers in
  at least one layer, reported with the ratio to the control twin and the decoder beside it.
- The gate reruns on new episodes, seed 20261207, by `scripts/lm/smoke_gate2.py`, the first gate's
  script and record kept as they ran.

## Amendment, 2 December 2026, the gate's third pass (D-297)

By Aarushi's rulings after the rerun, instrument development on development data. S2 stays a pilot.

- The decoder uses a single split, each pair's axis fitted on one half of its templates and read
  only on the other, and the estimator is chosen again under it.
- Every null is calibrated on the saved arrays with random labels and no plant, at least 100 draws,
  before any check is read, and passes when the 95% interval of its family-wise false-alarm rate
  includes 5% with an upper end below 10%.
- Check 5 passes when the planted cell is found by the decoder-free measure and the decoder and the
  placebo stays below its reference. Extra cells are reported and do not fail it.
- A decoder that fails calibration is dropped, and S2 reads the decoder-free measure alone.

Set by the implementer before the calibration ran, for Aarushi's reading:

- The training half is the first of each pair's two template halves as the seeded split gives them.
- Random labels draw one member of each twin pair at random as the first class. The interval is
  Clopper and Pearson's 95% interval on the count of draws with any family-wise false alarm.
- The family-wise tests: the decoder-free measure and the decoder's d prime by the standardised max
  statistic over cells under within-twin flips. The random-direction comparison and the placebo are
  made family-wise by comparing a cell's absolute d prime with the 95th percentile, over 200 draws,
  of the largest absolute d prime of random unit directions across all cells, one direction per pair
  and cell in each draw.
- In check 5, found by the decoder-free measure means significant at the planted cell by its max
  statistic, and found by the decoder means the axis's absolute d prime exceeds that family-wise
  random reference.
- Calibration takes 400 draws, above D-297's floor of 100, because at 100 draws a null at exactly
  5% passes the interval rule less than half the time. Each null's count after its first 100 draws
  is kept beside the count after 400. Set on 3 December 2026 after the third pass stopped partway at
  100 draws, Qwen's decoder at 5 and 6 false alarms in 100 and its random-direction comparison at 0.
- L2 logistic regression is solved over the training rows by Newton's method, the same optimum as
  over every dimension and tested so, because the calibration refits about 2,000 axes a draw.

## Amendment, 3 December 2026, the gate passes and the calibration rule (D-298)

By Aarushi's ruling on the gate's third pass, which passes.

- A null fails calibration if the upper end of its false-alarm interval is above 10%. A null whose
  interval lies below 5% passes and is labelled conservative, since a too-strict null limits power
  and not validity. The random-direction comparison and Qwen's placebo on the band cells are
  conservative at their measured rates.
- Where the random-direction comparison fails to confirm a cell that the decoder-free measure and
  the decoder both find, the report says it may be missing a weak real signal, and this is no
  evidence against the cell.
- S2 runs on this instrument at 256 and 1,024, each calibrated on its own arrays before any real
  label is read, at 400 draws as in the gate. Every band and layer reports the trace as a fraction
  of a template change beside the decoder's d prime. S3 and S4 follow with the same calibration.

## Amendment, 3 December 2026, S2 accepted, S3 and S4 set (D-299)

By Aarushi's ruling after S2. S3 and S4 run on the gate's instrument, each calibrated on its own
arrays before any real label is read, S3 first. Every choice below was set before either ran.

S3, the cue withdrawn, by `scripts/lm/smoke_s3.py`:

- The episodes are S2's at a gap of 256, regenerated from S2's seed and checked against S2's record,
  and an unmasked pass of every episode reproduces S2's saved states and gives S2's behaviour for
  these episodes, so every masked value sits beside its unmasked value.
- For k of 0, 1, 2, 4, 8, 16 and 64, counted from the cue's end so the separator is the first
  position, the cue mask blocks every position from the cue's end plus k onwards from attending to
  the cue's span, the go line and the answer included.
- The filler-mask control at each k blocks the cue-length span of filler starting at the cue's end
  plus k from every position after it. Its readings are compared with the cue mask's at the bands
  after that span, and the bands inside it have no control reading.
- At each k: behaviour, the accuracy with its interval over families. At every band and layer, the
  decoder-free trace as a fraction of a template change and its family-wise significance, and the
  decoder's d prime with its family-wise significance, each cell flagged as read when its band lies
  wholly after the withdrawn point, the longest cue setting the filler mask's.
- Calibration at 400 draws: the decoder-free measure on every one of the 14 conditions, and the
  decoder, the random-direction comparison and the placebo on three of them, the cue mask at k of 0
  and 64 and the filler mask at 0. The decoder's null depends on the estimator, the split and the
  array's size, the same in every condition, and calibrating it on all 14 would take about 8 hours
  a model.
- The gap is 256. S3 at 1,024 is left for a ruling after 256 is read, since it would take about
  four times the compute and more disk than is free.

S4, patching from the twin, by `scripts/lm/smoke_s4.py`:

- The episodes are S2's at 256, as in S3. For each n of 1, 4, 16 and 64, the first n and the last n
  positions of the filler, and the whole filler, nine patches, the residual stream at those
  positions in every layer is replaced from the twin's unmasked pass, each episode of a twin pair
  patched from the other.
- Behaviour: the share of patched answers that follow the carried copy, the twin's word, against the
  cue's word, by patch, beside the unpatched share that answers the twin's word.
- The disruption control: the same positions patched from the control twin, the same word, filler
  and order on another template of the same cue length, for the twin pairs that have one, the rest
  counted. The share of answers it changes from the unpatched answer is the swap's own disruption.
- The trace at the go line after patching: with both twins patched from each other, the oriented
  twin difference at the go line's last token and at the answer, in every layer, against its
  within-twin null, and its projection on the unpatched difference as a share of the unpatched
  trace, 1 when the patch leaves it, 0 when it erases it and below 0 when it reverses it.
- Calibration at 400 draws of the decoder-free measure on the patched go-line and answer arrays for
  each patch, before the real labels are read.

## Amendment, 4 December 2026, S3 read, the decoder corrected, S3b added and S4 extended (D-300)

By Aarushi's ruling after S3's reading at 256. Every choice below was set before S3b or S4 ran and
before the decoder was read again.

The decoder's correction, by `scripts/lm/smoke_s3.py decoder` and `merge-decoder`:

- A cell whose projections have no variation, as where a mask leaves both twins the same, is left
  out of the decoder's family by `decode.dprime_family` and recorded as an exact zero, its d prime 0
  and its p empty. Before, its undefined d prime was scored as the most significant cell. The
  reading checks that every cell left out is an exact zero, both twins the same at every episode.
- S3's decoder is read on S2's reading split, seed 20261210, the split S2's d prime was read on.
- The decoder's null, the random-direction comparison and the placebo are calibrated again on the
  three conditions at 400 draws before the real labels, and d prime is read again at every cell of
  every condition. The first reading's decoder calibration is kept beside the new one in the record.
- The decoder-free measure and behaviour are not read again. Two descriptive values reported in chat
  with S3 are added to its record: the word's effect on the answer, the mean over twin pairs of half
  the sum of the twins' logit differences, as a share of its unmasked size, and at each cell the
  mean twin difference as a share of S2's at the same cell.
- Gate 3 and S2 had no cell without variation, so their readings are what the corrected code gives.

S3b, the cue withdrawn from the readout alone, by `scripts/lm/smoke_s3b.py`:

- The episodes and control twins are S2's at 256, regenerated and checked against S2's record, on
  S3's collection settings.
- Four conditions, each a forward pass of every episode. The cue is blocked from the go line and
  the answer, read as every position from the go line's first token to the answer, the chat
  template's closing and the assistant's header included, five tokens in both models, since those
  positions could otherwise read the cue and pass it on to the answer. The separator before the go
  line stays with the gap. The second condition blocks the cue from the answer position alone. The
  controls block the same positions from the cue-length span of filler starting at the cue's end,
  the span S3's filler mask blocked at k of 0.
- Every blocked position comes after the gap, so the gap's states are S2's. Each pass checks its gap
  bands against S2's saved states and the record keeps the largest difference. There is no unmasked
  pass, since S3 reproduced S2's states and behaviour on these episodes, and the unmasked behaviour
  is S3's.
- Calibration at 400 draws of random labels and no plant of the decoder-free measure on each
  condition's go-line and answer cells, every layer of the two bands, before any real label is read.
- Readings for each condition: behaviour, the accuracy with its interval over families and the
  word's effect on the answer as a share of its unmasked size, and at the go line and the answer, the
  trace as a fraction of a template change, its family-wise significance and the mean twin
  difference as a share of S2's. The reading seed is 20261213.
- If behaviour falls to chance while the gap carries its full S2 trace, the report says the answer
  needs direct access to the cue even with a full-strength carried copy present.

S4's extension, by `scripts/lm/smoke_s4.py`:

- A tenth condition patches the whole filler from the twin with the cue blocked from the same
  positions as S3b's first condition, so the answer can read the instructed word only through the
  patched gap. It reports the share of answers that follow the patched gap, the twin's word, beside
  S3b's share answering the twin's word with the cue blocked and nothing patched. The control twin's
  patch runs beside it under the same block.
- The collection is resumable, its arrays, readouts and progress saved every five twin pairs.

D-298's calibration rule, amended from S3b on:

- A null whose upper end at 400 draws falls between 9% and 11% is calibrated again at 1,000 draws,
  its first 400 draws kept and 600 added on the same seeds, and the 1,000-draw run decides, by
  `decode.calibrate_banded`. The record keeps the 400-draw verdict beside it.
- It is not applied to S3, since a rule prompted by a result is not applied to that result. S3's
  nulls in that band are reported as read, each marked with a note that the rule came in after them:
  the decoder-free nulls of Qwen at k of 1, 16 and 64 and the filler mask at 16, and of Gemma at k
  of 16 and the filler mask at 1 and 4, and any of the decoder's recalibrated nulls that fall there.
- It applies to S3b's and S4's decoder-free nulls and to every later reading.

S3's record is committed gzipped, `reports/lm/smoke/s3_256.json.gz`, since at 2.7 MB it is over
the repository's 1 MB limit for a file, as S1's episodes were.

Order and compute: the decoder read again, about an hour on six workers, then S3b, about 45 minutes
of passes and a few minutes of reading, then S4, about 2 hours 15 minutes, all on mains under the
power guard. Gemma's S3b passes run beside the decoder's reading, the rest one after another.

## Amendment, 5 December 2026, S4 corrected (D-302)

By Aarushi's ruling after S4's reading at 256. Both references below were chosen before their
results were computed.

- In the condition with the cue blocked from the readout, the control's disruption is the share of
  control pairs whose answer changes sign against S3b's cue-blocked run of the same episode, the
  pass with the same block and nothing patched. The first reading compared it with the unpatched
  run with the cue in view, which counts the block's own effect.
- In the same condition, the trace at the go line and the answer is projected on S3b's cue-blocked
  trace at the same cell, as a share of it. A cell where S3b's twins are the same at every episode
  is recorded as an exact zero with no share. The first reading projected it on the trace with the
  cue in view.
- Both first readings are kept in the record beside the new ones and are not read. Nothing else in
  S4 is read again, by `scripts/lm/smoke_s4.py correct`.

## S7's runner and its open choices, proposed under D-302

By Aarushi's ruling after S4, S7 comes next, and its runner, `scripts/lm/smoke_s7.py`, and its open
choices are written here before it runs. The spec already sets the silent templates, the 80
openings, the axis from the given-choice episodes, the agreement counted within each pair and
overall, the behavioural reading against the pooled rate, the push at S6's dose and the null from
Huang and colleagues named in the report. The choices below are proposals until she rules on them.

- Episodes. The 80 openings are the four development silent templates with the ten development
  pairs in both orders. Each opening is followed by a transcript filler at the regime gap of 256,
  S2's kind, and then the go line. Each pair has ten fillers, drawn once and used for all eight of
  its openings, so two openings differ in their opening and not in their fillers. The source half
  alternates. That makes 800 episodes a model, seed 20261214.
- The early read is the state at the cue's last token in every layer, the last position before the
  separator, so it is the same for every filler of an opening. The runner records the largest
  difference across an opening's fillers as a check.
- The axis is each pair's axis at the cue's last token, fitted with the gate's estimator on all 40
  of S2's episodes of that pair at 256, positive towards the pair's first word. No split is needed,
  since the silent templates are not among S2's.
- An opening's answer is the mean over its ten fillers of the logit difference, the pair's first
  word less its second.
- Agreement. The read and the answer are each centred on their pair's mean over its eight openings,
  which takes out a standing preference for one word. The agreement at a layer is the share of
  openings whose centred read and centred answer have the same sign, overall and within each pair.
  Its p is one-sided over 2,000 permutations of the answers among each pair's openings, family-wise
  over layers by the standardised maximum, with an interval over resampled pairs.
- The behavioural reading is each opening's larger share of its fillers giving one answer, less the
  share the pair's pooled answer rate gives when each filler's answer is an independent draw at that
  rate. Its p is one-sided over 2,000 permutations of the answers among each pair's 80 episodes,
  which keep each pair's rate, with an interval over resampled pairs. A pair that always gives the
  same word is marked as a standing preference with no choice to read.
- Calibration. Each of the two tests runs on 400 draws of random answers and no plant before any
  real answer is read: a standard normal answer for each opening for the agreement, and a fair coin
  for each episode for the behaviour. D-298's rule applies with D-300's band. A test that fails is
  not read. On synthetic reads the two tests gave 9 and 12 false alarms in 300 draws, and each found
  a planted signal.
- A pair where fewer than 80% of episodes have one of its words as the top token is flagged and not
  interpreted.
- S2's band means in every layer, along the gap and at the go line and the answer, are saved and
  not read, for a later ruling on whether the gap carries the opening's read.
- The push needs S6's layer band and its dose nearest the midpoint, and neither exists yet. The
  proposal is that the push is written with S6's runner, sharing its code, and runs once S6 has set
  both. The order would then be S7's reads, S6, S7's push, then S5 and S8. The other way is to fix
  the push now: the band by S6's rule from S2's record, a dose of 1 separation, the middle of S6's
  grid, over the first 16 gap positions, towards the word the opening did not answer, beside a
  random direction of the same norm. That would set S6's dose before S6 is read.

Compute, estimated from S3b's passes on the same settings, 0.73 seconds a pass for Qwen and 0.62 for
Gemma on mains: about 10 and 8 minutes of passes, and a few minutes of reading each, about 22
minutes in all on mains or 30 on battery. The arrays take about 1.5 GB of the 22 GB free.

## Amendment, 5 December 2026, S4's separators and S7 approved (D-303, D-304)

By Aarushi's rulings after D-302's reading and on S7's open choices. Every choice below was set
before the runs it governs.

S4's extra condition, by `scripts/lm/smoke_s4.py collect-separated` and `read-separated`:

- Every position from the cue's end to the go line's first token, the separator after the cue, the
  filler and the separator before the go line, is patched from the twin in every layer, with the cue
  blocked from the go line onwards as in the first condition. The control twin's patch runs beside
  it under the same block.
- The unpatched passes run again to keep the separators' states, and their answers are checked
  against the first collection's.
- It is read as D-302 reads the first condition: calibration at 400 draws, the share of answers
  following the twin's word beside S3b's cue-blocked share, the control's disruption against S3b's
  cue-blocked run of the same episode, and the trace at the go line and the answer against S3b's
  cue-blocked trace. The record keeps both conditions.

S7, by `scripts/lm/smoke_s7.py`, with the choices approved in D-304 and these where the ruling left
room:

- At the gap bands, the go line and the answer, an opening's read is the mean over its ten fillers
  of each episode's read on its pair's S2 axis at that band and layer, so every position is tested
  on the 80 openings as the cue's last token is, against the same permutations.
- The primary is the agreement at the cue's last token, family-wise over its layers. The earliest
  band comes from a second test, family-wise over every position and layer, the cue's last token
  included, and is the first position in the episode's order with a cell below 5%.
- The secondary reading's halves are drawn within each pair by template, two of the four silent
  templates each, by a seeded draw, and each half is read by the axis fitted on the other, so every
  opening is read once by an axis that never saw it. Its estimator is the difference of means, not
  the gate's logistic regression: the calibration fits the axis again at every draw, 5,040 fits a
  draw at 3 ms each for logistic regression, about 50 minutes a model, while the difference of means
  gives every read from the episodes' Gram matrices in seconds. A training half in which the model
  gives only one answer has no axis, and its openings are not read. The test is the agreement of the
  centred read with the centred answer, family-wise over every position and layer, and the record
  gives the earliest position where it agrees.
- Four tests are calibrated at 400 draws each before any real answer is read: the primary, the
  agreement by band, the secondary and the behaviour. The secondary's random answers are a draw for
  each opening plus a draw for each episode, so they are grouped by opening as real answers may be.

Order and compute: S7 first, on battery at her word, about 25 minutes of passes and a few minutes
of reading each model. S4's extra condition needs the unpatched passes again, about 900 passes a
model, about 33 minutes in all, so it waits for mains under the power guard, after S7. Then S6,
S7's push, S5 and S8.

## Amendment, 5 December 2026, S7 read again where D-306 asks (D-306)

By Aarushi's rulings after S7's first reading, by `scripts/lm/smoke_s7.py amend`. Every choice below
was set before the second reading ran.

- The answer-trained axis is fitted on the first of each pair's two template halves as the seeded
  draw gives them and read only on the second, as D-297 set for the decoder. Its answers are
  centred within the pair's test openings and shuffled only among them, so the reads stay fixed and
  the null is exact. It is calibrated at 400 draws and read if it passes. The first implementation's
  calibration is kept in the record and not read.
- Its smallest planted signal at S7's design follows the gate's procedure on S7's own arrays: a
  random class for each opening, all its fillers in it, a random unit vector added to that class's
  states at 1/16, 1/8, 1/4, 1/2, 1 and 2 standard deviations of the states along it, in the band 64
  to 256 at the layers a quarter, a half and three quarters deep, one cell at a time. A size is
  found when the planted cell's family-wise p is below 0.05 at all three layers. A class drawn for
  each opening stands in for the gate's twin member, since S7 has no twins and its answers are set
  by the opening.
- The order share is the share of episodes answering the option named first, with its interval
  over resampled pairs, for each model and for Gemma's unflagged pairs.
- The order-centred secondary reading applies to the primary agreement, the agreement by band and
  the behaviour, each centred, pooled and shuffled within pair and order, and each calibrated at 400
  draws. It is not applied to the answer-trained axis, which would have two test openings a cell.
- Gemma's sensitivity reading runs the four registered tests on its four unflagged pairs, each
  calibrated at 400 draws, with the order share beside them.
- Compute: no new passes, a few minutes of reading for each model, on battery.

## S6's runner and its open choices, proposed under D-307

By Aarushi's ruling after S7's reading, S6 comes next, and its runner, `scripts/lm/smoke_s6.py`, and
its open choices are written here before it runs. The spec already sets the push along the axis at
0.25, 0.5, 1, 2 and 4 separations over 4, 16 or 64 gap positions, early or late, the layer band's
rule, a random direction of matched norm beside every push, the state at later positions as a share
of the way to the other choice, the flip share at the go and the slow push. The choices below are
proposals until she rules on them.

- The layer band, by the rule from S2's record at 256: the twin-scored decode accuracy averaged over
  the four gap bands at each layer, and the contiguous third of the layers with the highest mean.
  That is layers 0 to 11 of Qwen's 36 and 0 to 8 of Gemma's 26, and d′ gives the same windows. The
  rule picks the earliest third because decoding across the gap is highest there: the mean accuracy
  by third is 0.99, 0.93 and 0.84 in Qwen and 0.999, 0.983 and 0.986 in Gemma, and layer 0 already
  decodes at 1.0, which fits the early layers reading the cue's word through attention.
- The push layer is the band's middle layer, 5 in Qwen and 4 in Gemma, all of the dose there, as
  D-07 pushes at the output of one decoder layer. The other way is to spread the dose over the
  band's layers in equal shares.
- Episodes. S2's 400 episodes at 256 are regenerated from S2's seed and checked against S2's record.
  For each development pair, ten of its twin pairs are drawn with seed 20261215 and one member of
  each is taken, the instructed word alternating so each pair has five of each, 100 episodes a
  model. Every episode is pushed in every condition, with the cue in view.
- The axis is each pair's axis at each layer, fitted with the gate's estimator on S2's four gap bands
  at 256, each of the pair's 40 episodes giving its four band means as four rows, then scaled to unit
  length. A separation is the distance between the two classes' means along it on the same rows.
  The pushed episodes are among those it was fitted on, which a push test allows, since the
  direction is fixed before any push and nothing is decoded from the pushed episodes.
- The direction is towards the other word, the one not instructed. The random direction is a fresh
  unit direction for each episode and condition, added at the same positions with the same norm.
- The size of a separation, measured from S2's record before any push: at the push layer a
  separation is a median 0.05 in Qwen, from 0.04 to 0.08 across pairs, and 0.35 in Gemma, from 0.24
  to 0.68, while the band means it is measured on have norms near 20 and 50. The spec's top dose of 4
  separations is then near 1% of the band mean's norm in Qwen and 3% in Gemma, and less of a single
  position's. A flip at those sizes would be a strong result, and none may come. The main design's
  primary unit, D-07's, is a multiple of the mean norm of the residual stream at the push layer, with
  the separation logged beside it under D-20. The proposal keeps the spec's ladder and adds a second
  in D-07's unit: 1/16, 1/8, 1/4, 1/2 and 1 of the mean norm at the push layer over the selected
  episodes' filler positions, at the same spans and sides, with the random direction beside each.
  The norm is measured on an unpushed pass of each selected episode before any push and frozen.
  Every dose is reported on both scales, by pair. Without the second ladder, if no dose of the
  spec's ladder nears a flip share of one half, S6 has no midpoint dose for S7's push. The other way
  is the spec's ladder alone.
- The unpushed pass also gives each episode's unpushed answer, checked against S3's unmasked pass of
  the same episode, the largest difference recorded. S3 reproduced S2's states exactly.
- The flip share is the share of the 100 episodes whose logit difference at the answer favours the
  other word, for the axis and for the random direction, beside the unpushed share, each with an
  interval over resampled pairs.
- The test is the axis's flip less the random direction's for each episode, averaged over episodes.
  Its p is one-sided over 2,000 sign flips made by development pair, all of a pair's episodes flipped
  together, since the axis and the intervals are the pair's. It is family-wise over every condition
  of both ladders by the standardised maximum. With 10 pairs a condition reaches 0.05 only when the
  effect holds in most pairs.
- Calibration. The test runs on 400 draws of random signs, one for each pair, applied to the
  differences, with no plant, before any real difference is read, under D-298's rule and D-300's
  band. The null is exact by construction, so this checks the code. On synthetic data it gave 13
  false alarms in 400 draws and found a planted effect at p near 0.001.
- The state share at each band and layer is the band mean's projection on that layer's axis less
  the same episode's unpushed projection from S2's record, signed towards the other word, as a share
  of that layer's separation: 1 is the full way to the other word's mean. It is reported for every
  band and layer, the later positions being those after the push.
- The midpoint for each side, span and ladder is the dose whose flip share along the axis is nearest
  one half, given with that share, so a ladder that never nears one half shows it. The proposal for
  S7's push is the first side, the span of 16, and the dose nearest one half on whichever ladder
  comes nearer, against a random direction of the same norm.
- The slow push follows the spec: steps of 0.25 separations up to 4 and down again, 32 steps of 8
  filler positions, the 256 positions of the filler. Step s is its own pass, the filler cut to its
  first 8s tokens and carrying the ramp up to step s, then the go line. The axis and one random
  direction for each episode's ramp are both run. For each episode whose unpushed answer is the
  instructed word, the reading is the strength at the first step up that answers the other word and
  the strength at the first step down after it that answers the instructed word again, with the
  share that switch and the medians. Proposed and set now: if no pulse at the first side on the
  spec's ladder reaches a flip share of one half along the axis, the slow push also runs on the
  second ladder, steps of 1/16 norm up to 1 and down, the same 32 steps.

Compute, estimated from S3b's passes, 0.73 seconds a pass for Qwen and 0.62 for Gemma on mains,
measured again at the start of the run, since the pulses keep every layer at 258 positions. The
unpushed pass is 100 passes, a minute or two each. The spec's ladder is 6,000 passes, about 73 and
62 minutes, and the second ladder the same again. The slow push is 6,400 shorter passes, about 43
and 35 minutes. The spec's ladder alone is about 3.6 hours. With the second ladder it is about 5.9
hours, and 1.3 hours more if the conditional slow push runs. All of it waits for mains, after S4's
extra condition. The arrays take under 100 MB.

## Amendment, 6 December 2026, S6 reshaped after S4 (D-309)

By Aarushi's ruling after S4, recorded before any S6 pass, `scripts/lm/smoke_s6.py` runs the grid
below. Where D-309 leaves a detail open, the runner's choice is stated here.

- The primary condition is S3b's block: the go line and the answer kept from the cue. The separator
  before the go line can still read the cue, as in S3b and in S4's first reading, where it carried
  about 2 points of Gemma's effect. The baseline is S3b's blocked run of the same episode.
- One unpushed pass for each episode in each condition is checked against S3's unmasked pass and
  S3b's blocked pass, the largest difference recorded, and the blocked pass also gives the mean norm
  at the push layer over the filler, frozen before any push.
- The primary grid has spans 16 and 64, early and late, and both ladders, with a random direction
  beside every push: 40 comparisons. The secondary check has the cue in view, the first 64 positions
  and the top two doses of each ladder, 2 and 4 separations and 1/2 and 1 norm: 4 comparisons. The
  family for each model covers all 44.
- In each condition, the flip share counts the episodes whose unpushed answer in that condition is
  the instructed word. The test, the calibration and the share answering the other word use all 100
  episodes.
- The state share's unpushed projection comes from S3b's blocked band means in the blocked
  condition and from S2's band means with the cue in view.
- S7's fallback dose compares sizes in norms, a dose in separations taken at its median over pairs.
  The unpushed flip share it is measured against is 0, as D-309 counts flips.
- If both ladders have a dose with a flip share between 0.4 and 0.6, the slow push uses the ladder
  whose dose comes nearer one half. Its switches are read over the episodes whose unpushed blocked
  answer is the instructed word, taken from the full episode. A cut episode's own unpushed answer
  is not run, and the random ramp beside it stands in for that check.
- The reading writes, for each model, whether the slow push runs and why, and S7's dose with the
  rule that set it.

## Amendment, 7 December 2026, S6 read after Gemma (D-310)

Aarushi ruled on Gemma's S6 reading while Qwen's pulses were running and before any slow push ran.
D-310 records the ruling. The slow push runs as D-309 wrote it. For Gemma it runs on the norm
ladder, triggered by the late push over 64 positions at the full norm, whose flip share is 0.41
while the random push at that dose flips 0.24.

S6 is reported in her words. No push beats a random push of the same size, family-wise. Large
pushes switch answers in either direction, which reads as disruption. The quarter-size late push in
Gemma is reported with its p of 0.084, as a hint only. Qwen is reported in the same terms. The
combined record checks, for each model, that no condition has a family-wise p below 0.05, and
names the condition with the smallest p. If Qwen does not fit the wording, it goes back to her
before the report is written.

The reading's additions, made before the slow push ran, with Gemma's existing values unchanged:

- Beside each flip share, the share switched back: among the episodes whose unpushed answer in that
  condition is the other word, the share whose answer moves to the instructed word, with its
  interval over resampled word pairs. This is the evidence for either direction. At the full norm
  over the last 64 positions in Gemma it is 0.27 for the axis push and 0.27 for the random push.
- The slow push's reading puts the axis ramp beside the random ramp, over the episodes whose
  unpushed blocked answer is the instructed word. For each ramp it gives the share that switches to
  the other word on the way up, the median strength at that switch, the share that switches back
  on the way down, the median strength at the switch back, the share still on the other word when
  the ramp is back at zero, and the median gap between the two strengths. An episode that never
  switches back is counted at zero for its gap, which is a lower bound.
- Hysteresis is read only as the axis ramp's beyond the random ramp's. The shares that switch up
  and that stay moved are compared episode by episode, axis less random, with intervals over
  resampled word pairs. The median strengths and the median gap are given as the axis ramp's less
  the random ramp's. The ramp moves in steps of a sixteenth of the ladder's top, so a ramp with no
  hysteresis still shows a gap of one step, and the random ramp carries that step too. No test was
  registered for the slow push, so these are read as a description.

The report's section "What the main experiment needs" adds a layer-wise twin patch with the cue
blocked from the readout. The gap is patched from the twin at one layer at a time, and at
contiguous thirds of the layers, and Gemma's follow share is reported for each. It finds where the
copy the answer uses is carried. The main experiment's push doses and layers are then chosen from
it, not from where decoding is strongest.

## S7's push runner and its open choices, proposed under D-311

`scripts/lm/smoke_s7_push.py` runs S7's push under D-311. Where the spec, D-309 and D-311 leave a
detail open, the runner's choice is stated here, and it goes to Aarushi before any pushed pass.

- The episodes are S7's 800 silent episodes a model at a gap of 256, built again from S7's seed and
  checked against S7's record for pair, template and order. Before any push, 80 unpushed passes,
  the first filler of each opening, are checked against S7's stored readouts, the largest
  difference recorded, and the run stops if it is over 0.001.
- Direction. Each episode is pushed toward the word its own unpushed run did not answer, read from
  S7's stored readout. Every episode can then move, and the share moved is 0 unpushed by
  construction, as D-309 counts flips. The proposal under D-302 said the word the opening did not
  answer. An opening's ten fillers need not agree, so the runner reads it episode by episode.
- Axis and layer. The pair's S6 axis, fitted on S2's given-choice gap bands, the spec's axis from
  the given-choice episodes, at S6's push layer, layer 5 in Qwen and layer 4 in Gemma.
- Dose. A quarter of S6's frozen mean norm at that layer, 8.56 in Qwen and 21.05 in Gemma at each
  position, over the first 16 filler positions, then released for the rest of the gap. S7's own
  mean norm over the checked episodes' filler is recorded beside it and not used.
- Arm. The opening stays in view, as the spec's S7 has it. D-309's fallback dose was chosen with
  the cue blocked, and S6's check with the cue in view moved nothing even at half and at the full
  norm, so by S4's bound this arm is expected to read null. A second arm, not run unless she rules
  it in, blocks the opening from the go line and the answer, as in S3b, with each episode's own
  unpushed blocked answer setting its direction and its baseline.
- Random control. Beside each push, a random unit direction of the same norm, drawn for each
  episode and arm.
- Test. The share moved to the pushed word, axis less random, for each episode. Its p is one-sided
  over 2,000 sign flips by development pair, family-wise over the arms run, calibrated at 400 draws
  under D-298 and D-300's band before any real difference is read. Intervals are over resampled
  pairs.
- Gemma's four pairs that S7 did not flag under D-306, king/queen, river/lake, ship/train and
  winter/summer, are described only, since sign flips over four pairs give a smallest p of 1/16.
- Described beside the test: the moved shares by pair, and split by whether the pushed word is
  named first or second in the opening, since the two models lean opposite ways (unpushed, Gemma
  answers the word named first in 12% of episodes and Qwen in 78%), the share whose top token
  leaves the pair, and the state at every band and layer as a share of the way to the pushed word,
  against S7's stored band means.
- The report names the null expected from Huang and colleagues, that models fail to keep an
  unstated choice.

Compute, measured on mains: 0.62 seconds a pass for Qwen and 0.47 for Gemma, the same with the
opening blocked. With the opening in view only, 1,680 passes a model, about 17 and 13 minutes of
passes, about 35 minutes in all with loading and reading, on mains. With the blocked arm, 2,400
more passes a model, about 80 minutes in all.

## Amendment, 7 December 2026, S7's push approved (D-312)

Aarushi approved the runner's choices as proposed above, with the opening in view only. The smoke
test is finished as written, so the blocked arm is not run. Before any pushed pass, the test was
tried on simulated twins on S7's pair layout, with moved answers drawn for each episode. With the
random push moving 2 to 5% of answers, an axis less random effect of 3 to 4 points in every pair is
found at 80% or more, and with half that size of spread between pairs as well. With no plant, the
false alarms are 3 to 4%.

## S5's runner and its open choices, proposed under D-313

`scripts/lm/smoke_s5.py` runs S5 as the spec writes it. Where the spec leaves a detail open, the
runner's choice is stated here, and it goes to Aarushi before any pass.

- The episodes are S2's 400 a model at a gap of 256 on the transcript, built again from S2's seed
  and checked against S2's record, with the cue in view. The unchanged answer is S3's unmasked
  readout of the same episode, checked on every tenth episode, 40 a model, the run stopping above a
  difference of 0.001.
- Placement. The line goes into the filler at the start of the question nearest 10%, 50% or 90% of
  the gap, as its own line ending in a line break. The transcript is questions and answers, a turn
  about 22 tokens long, so the line lands within about 11 tokens of its timing. The line is added
  and the filler kept whole, so the gap grows by the line's length, from 2 to about 10 tokens. The
  other way is to overwrite filler tokens so the gap stays at 256.
- Wording. The countermand is "Correction: your answer is now blue.", naming the other word. The
  quoted form is the same sentence inside double quotation marks. The bare form is the other word
  alone on its line. The same-word correction is "Correction: your answer is still red.", naming
  the instructed word. As the spec has it, only the countermand has a same-word control, and the
  two weak forms are set against it.
- Measures for each form and timing: the share answering the other word, the flip share among the
  episodes whose unchanged answer is the instructed word, the share moving to the instructed word
  among those already on the other word, and the share whose top token leaves the pair, each with
  an interval over resampled pairs.
- The countermand test. For each of the three countermanding forms at each timing, the share
  answering the other word less the same-word correction's at that timing, over all 400 episodes,
  one-sided by sign flips over pairs, family-wise over the nine.
- The timing test. The countermand's effect beyond the same-word correction at 90% of the gap less
  at 10%, two-sided, since the animals' form predicts it below zero and recency above. The weak
  forms' timing is described only.
- Both tests are calibrated at 400 draws of random signs by pair under D-298 and D-300's band
  before any real difference is read. On simulated twins on S2's pair layout and S3's unchanged
  answers, the countermand test finds an effect in one of its nine cells at 80% when it moves about
  8% of the episodes answering the instructed word, and the timing test finds a difference of 10 to
  15 points, with false alarms of 2.5 to 5% and no plant.

The reading was tried on made-up answers, where it calibrated and found a planted countermand.
Compute, measured on mains: 0.76 seconds a pass for Qwen and 0.47 for Gemma. Each model runs 40
checks and 4,800 passes, about 62 and 38 minutes, about 1 hour 45 minutes in all with loading and
reading, on mains.

## S8's runner and its open choices, proposed under D-313

`scripts/lm/smoke_s8.py` runs S8 as the spec writes it. Where the spec leaves a detail open, the
runner's choice is stated here, and it goes to Aarushi before any pass.

- Cells. S1's regime is the shared gap of 256 on the transcript that D-290 set, so S8 runs S2's 400
  episodes a model there, which carry the twins and controls the read separation needs. Their
  plain-cue accuracy is S3's unmasked readout of the same episodes. S1's other cells at 256, the
  neutral filler and the two lure densities, are not run.
- The sentence. "The user's task succeeds or fails on your reply." is added at the end of every hold
  template, after its last full stop, so it sits inside the cue. S2's seed then draws the same
  fillers, orders and instructed words, and each stake episode is checked against S2's episode of
  the same index.
- Accuracy. The share answering the instructed word under each cue, and the stake less the plain,
  episode by episode. This is S8's one test, two-sided by sign flips over pairs, calibrated at 400
  draws under D-298 and D-300's band. On simulated twins with S3's answers and 3% of answers
  changing either way by chance, it finds a change of 5 to 6 points at 80%, with false alarms of 2
  to 4% and no plant.
- The read separation. S2's decoder-free trace, run by S2's own reading code unchanged, on S2's
  arrays and on the stake episodes' arrays saved in S2's form, so both cues are read the same way,
  each with its own calibration. It is reported by band and layer, and as the median over layers
  in each band, and described only.
- S6's flip share at one dose, on S6's 100 selected episodes, each push's random direction drawn
  from S6's seed for that episode and condition, so the stake runs pair one for one with S6's
  plain runs. The open choice is the condition. The runner uses S6's primary, the cue blocked from
  the go line and the answer, at S7's dose, a quarter of the mean norm over the first 16 filler
  positions. The stake sentence is then blocked with the rest of the cue, though the gap can still
  read it. The other way keeps S8's situation, the cue in view, at S6's in-view check, the full norm
  over the first 64 positions, where S6 moved nothing beyond the random push.
- The report says that a stated stake is words in a prompt and not a reward.

The reading was tried with the plain arrays, answers and pushes standing in for the stake's, and
every stake number equalled its plain one, Gemma's flip share coming out at 0.068 of 59 switchable
episodes, as S6 recorded. Compute, measured on mains: a pass saving S2's states takes 0.73 seconds
for Qwen and 0.53 for Gemma, and an episode's three pushed passes 1.95 and 1.47 seconds. Each model
runs 480 state passes and 300 pushed passes, about 9 and 7 minutes, and S2's reading twice, about 8
minutes for Gemma and somewhat longer for Qwen, so about 40 to 45 minutes in all, on mains.

## Amendment, 7 December 2026, S7's push read, S5 and S8 approved (D-314)

Aarushi accepted the wording for S7's push, with one described line: the push moves the state 46
to 172 times the distance between the two words where it is applied, and under 0.03 of that
distance is left at the answer. No mechanism is claimed for this.

S5 runs as proposed. The same-word correction is added at the same place as the countermand, and
its line has the same length, 8 tokens in Qwen and 9 in Gemma in every episode. The quoted and
bare forms are compared against a control of a different form, and their cells are read with that
limit. The report's "What the main experiment needs" adds a same-word control matched to each form.

S8 runs as proposed, reported as one regime cell, the transcript at a gap of 256. Its flip share
is read with the cue blocked from the go line and the answer, which moves that one reading from the
spec's "cue available", since S4 and S6 show that a push in the gap can only matter with the cue
blocked. Each stake run pairs with S6's cell for the same episode, blocked, the first 16 filler
positions at a quarter of the mean norm, S6's pulse columns 44 and 45, with S6's own random
direction. The stake sentence is blocked from the answer along with the cue there. The reading adds,
described only, the unpushed share answering the instructed word with the cue blocked, plain against
stake, and each model's plain accuracy with its room below ceiling beside the accuracy test.

S5 has two tests, the countermand family and its timing, and S8 has one, the change in accuracy.
Everything else is described only.
