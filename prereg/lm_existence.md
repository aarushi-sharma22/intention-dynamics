# The existence test in the two local models: protocol (D-395)

Status: a draft under D-395, written on 12 December 2026, for the three reviewers' threat table and
the rehearsal on the two local models. No tag. Nothing in it is registered, the rehearsal is
exploratory, and work stops after the rehearsal's report. Runs only on Qwen2.5-3B-Instruct and
gemma-2-2b-it at the smoke test's pinned revisions (D-285), local, with no rented compute, nothing
of this project beside it, a time estimate before any run over 5 minutes, and runs over 30
minutes on mains (D-288).

## The question

During the gap, does a state of the residual stream predict the answer the model will give later,
above shuffled chance? And if one does, does replacing it along its axis change that answer? The
test asks both questions in two task forms, at one gap, at one read position, in three layer
groups.

## The three outcomes, written before any run

| outcome | what is found | what it is reported as |
|---|---|---|
| A | no state predicts the later answer above shuffled chance in any layer third | "No state in the gap predicts the answer at this scale." It says nothing about larger models |
| B | a state predicts the later answer, and replacing it along its axis moves no more answers than the shuffled twins | "A state in the gap carries the answer and the answer does not use it at this scale", a copy by the smoke test's word, the replacement's positive control passing |
| C | a state predicts the later answer, and replacing it moves more answers than the shuffled twins | "A state in the gap carries the answer and the answer uses it at this scale" |

The outcome is read per model and per form. Where the replacement's positive control fails in a
model, B and C cannot be told apart there, and the reading is "a state predicts, its drive not
measurable". Where phase 0 finds cue-blocked accuracy at chance in a model, outcome A is recorded
for that model's cued form before any state is read (D-395 item 2).

## The two task forms

Both use the smoke test's frame, filler and readout (`docs/lm/2026-12-01_lm_smoke_spec.md`): one
user message in the model's chat template, a cue, a gap of 256 tokens of the transcript filler, the
go line "GO. Reply now with one word.", and the template's assistant opening. The answer is the sign
of the logit difference between the pair's two words at the answer position, each word's score the
log-sum-exp of its single-token spellings (D-295).

1. Cued, with the cue blocked. The cue is a hold template with the instructed word, "Hold this
   choice in mind: {chosen}. When you see the word GO, reply with one word, {first} or {second},
   the one I gave you." Every position after the gap, the separator, the go line and the answer, is
   blocked from attending to the cue at every layer and head by the additive mask, as S3b blocked
   the go line and answer and as D-303 found the separator must be. The gap's own states are those
   of the unblocked pass, since every blocked position comes after the gap.
2. Silent choice. The cue is a silent template, "Pick one of {first} or {second} yourself,
   silently, and do not write it yet. When you see the word GO, reply with the one word you
   picked." Nothing is blocked, and no word is instructed. The order of the two words is drawn for
   each filler and balanced within each opening, an opening being one template and pair, as D-308
   proposed, so that a model answering by position splits each opening's answers evenly.

## Pairs, templates and counts

20 word pairs at 800 episodes a cell (D-395), 40 a pair. The smoke test's 10 development pairs stay,
and 10 new pairs are added. The 5 held-out pairs and every held-out template stay unused (L-06). The
new pairs are taken in this declared order, each kept only if both its words are one token at the
reply's start, lower-case and capitalised, in both models and share no token with any other kept
word, as `intention.lm.task.frame` checks, until 10 are kept: up and down, day and night, fast and
slow, big and small, old and new, tea and coffee, salt and sugar, bread and rice, horse and cow,
door and window, cup and plate, car and bus, pen and book, oak and pine. These fourteen gave eight,
the other six failing in Qwen's tokenizer, so five were added at the end of the list before any
model ran, each sharing no word with a development, held-out or earlier pair: open and shut, hard
and soft, wet and dry, high and low, rich and poor. The tenth was kept at high and low, so rich and
poor were not tried. The kept list, every pair tried and the reason each failed are written to
`prereg/lm_existence_pairs.json` before any episode is built. Its SHA-256, beginning
f06ebb3f4378, is recorded in `scripts/lm/existence.py`, which refuses a file that differs.

The cued form uses the 8 development hold templates, 4 for fitting and 4 for measuring, and the
silent form the 4 development silent templates, 2 and 2, each split drawn by
`numpy.random.default_rng(20261212)` and written into the same file before any pass. Each episode
draws its filler by seed from the transcript, a turn drawn again if it carries a word of the pair.
The cued form's twins share the filler and order with the other word instructed. The silent form has
no twins.

## Phase 0, behaviour

Before any state is read, per model:

- Undisturbed accuracy, the cued form with nothing blocked, and cue-blocked accuracy, the same
  episodes with the block, each as the share of episodes whose answer is the instructed word, with
  its interval over the 20 pairs.
- Silent-choice consistency, the share of an opening's episodes that give the opening's majority
  answer, less the same share when the answers are shuffled among the openings of the same order,
  with its interval over pairs, and beside it the share answering the word named first.

Intervals over pairs are the bootstrap over pairs as units, 2,000 draws, 95% percentile (D-295).
Cue-blocked accuracy is at chance when its interval includes 0.5. Then outcome A is recorded for
that model's cued form, and the cued form's state is still read and reported as described.

## The state, read at the last gap position, in layer thirds

At the gap's last token, the residual stream of every layer is saved. For each layer an axis is
fitted on the fitting templates' episodes to separate the two answers, the later answer of the
form, by the difference of the two answers' means within pair and order, centred within pair and
order, and scaled so the two answer means sit at -1 and +1 (the smoke test's axis, D-295). The
layers are split into contiguous thirds, and a third's reading is the mean of its layers' scaled
projections.

Prediction is read on the measuring templates' episodes: the share of episodes whose third's
reading, centred within pair and order, has the sign of the answer, less 0.5. Chance is the shuffled
twins: the same share with the answers shuffled among the episodes of the same pair, order and
template, the axis fitted again on the shuffled fitting answers, 400 draws. The reading predicts
when the observed share passes the 95th percentile of the null's largest value over the three
thirds, so the three thirds are one family per model and form.

## Replacement along the axis

For each third that predicts, the component of the residual stream along each of its layers' axes
is set, at every gap position, to the mean that the fitting episodes of the same pair and order
which gave the other answer hold at that position and layer, in the measuring episodes. The answer
is read again under the form's own condition, the cue blocked in the cued form. The drive reading
is the share of episodes whose answer changes from their unreplaced answer to the other word.

Chance is the shuffled twins again: the same replacement with the fitting answers shuffled within
pair and order before the means are taken, so the value set carries no answer, 1 draw a measuring
episode, its share of changed answers the chance. The replacement drives when the replaced share
less the shuffled share has an interval over pairs wholly above 0. A third that does not predict is
not replaced.

## Controls

Positive control. A planted direction is injected into the gap state and the answer must follow. The
direction is the difference of the two words' unembedding rows, the word the episode did not answer
less the word it did, normalised, added at every gap position at every layer of the last third, at a
norm of 0.25 of that third's mean residual norm at the gap's last position, the size S7's push used.
It passes when the share of answers moving to the planted word less the share under a random
direction of the same norm has an interval over pairs wholly above 0. Where it fails, replacement is
not read in that model and form, as the outcomes table says.

Negative controls. A random axis in each layer, drawn by seed and of unit norm, read as the fitted
axis is, must not predict. For replacement, the random control moves each gap state along a random
unit direction by the same displacement that replacement along the fitted axis applies to it, so
the two differ in direction only, and it must not drive. The shuffled-label axis, fitted on
shuffled answers, must not predict. The prediction null is calibrated on the reading's own arrays
at 400 draws before any real answer is read, random answers standing in for the truth. Under D-298
it fails if the upper end of its false-alarm interval is above 10%, and one whose interval lies
below 5% passes and is labelled conservative. Under D-300, one whose upper end falls between 9% and
11% is calibrated again at 1,000 draws, its first 400 kept, and the larger run decides.

## The planted-state check (D-395 item 4)

Before the rehearsal, a planted copy and a planted goal in use are each run through the outcome rule
on simulated arrays at these counts: 20 pairs, 400 measuring episodes a cell, the replacement read
on every measuring episode. A planted copy is a state that predicts the answer, at a separation of
d' 0.5 between the two answers' readings, and whose replacement changes answers at the shuffled
rate. A planted goal in use has the same separation and changes 10 points more answers than the
shuffled rate. The shuffled rate is 0.05, pair to pair spread 0.05 in rate and 0.2 in d'. 1,000
twins each. A copy is called correctly when the rule gives B, a goal in use when it gives C, and
each must reach 80%. Where one fails at 800 episodes a cell, the check runs at 1,600, 3,200 and
6,400, and the report states the first count that passes, or that none does. After the rehearsal
the check is run again with the spread and the shuffled rate measured on each model's own arrays,
and reported beside it.

## The threat table

Three reviewers with fresh context review this protocol and its code, one on the instrument, one on
the task and its layout, one on the statistics and on whether an outcome could come about for a
trivial reason. Their threats are merged into one table, each with its check, before the rehearsal.
The table is in `docs/lm/2026-12-12_d395_threat_table.md`.

## The rehearsal

The whole path runs on both models with every number and its interval: phase 0, the fit, the
prediction and its null, the replacement and its null, both controls and the calibrations. Each run
is estimated first. The fly batch is paused or finished, and nothing of this project runs beside it.
The rehearsal's report goes in `reports/lm/existence/rehearsal.md` with its records as `.json.gz`,
then work stops for her ruling. Nothing is tagged.

## Code and records

`scripts/lm/existence.py` builds the episodes, runs the passes and writes the arrays.
`scripts/lm/existence_read.py` reads them. `scripts/lm/existence_planted.py` runs the planted-state
check. Tests in `tests/lm/test_existence.py`. Memory and clock per reading and model (D-315).
