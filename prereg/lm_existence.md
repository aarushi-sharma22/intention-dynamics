# The existence test in the two local models: protocol (D-395)

Status: a draft under D-395, written on 12 December 2026 and revised the same day after the three
reviewers' threat table (`docs/lm/2026-12-12_d395_threat_table.md`), and again under her rulings on
that table's seven questions (D-401 item 6), for the rehearsal on the two local models, and after
the rehearsal under her ruling D-404. No tag.
Nothing in it is registered, the rehearsal is exploratory, and work stops after the rehearsal's
report. Runs only on Qwen2.5-3B-Instruct and gemma-2-2b-it at the smoke test's pinned revisions
(D-285), local, with no rented compute, nothing of this project beside it, a time estimate before
any run over 5 minutes, and runs over 30 minutes on mains (D-288).

## The question

During the gap, does a state of the residual stream predict the answer the model will give later,
above shuffled chance? And if one does, does replacing it along its axis change that answer? The
test asks both questions in two task forms, at one gap, at one read position, in three layer
groups.

## The outcomes, written before any run

| outcome | what is found | what it is reported as |
|---|---|---|
| A | no state predicts the later answer above shuffled chance in any layer third | "No state in the gap predicts the answer at this scale." It says nothing about larger models |
| B | a state predicts the later answer, and replacing it along its axis moves no more answers than the shuffled twins | "A state in the gap carries the answer and the answer does not use it at this scale", a copy by the smoke test's word, the replacement's positive control passing |
| C | a state predicts the later answer, and replacing it moves more answers than the shuffled twins | "A state in the gap carries the answer and the answer uses it at this scale" |

The outcome is read per model and per form, by the first of these rules that holds.

1. Where phase 0 finds cue-blocked accuracy at chance in a model, its t interval over pairs holding
   0.5 (D-405 item 1, which replaced D-401 item 6.6's bound here), outcome A is recorded for that
   model's cued form before any state is read (D-395 item 2), worded "cue-blocked behaviour at
   chance, its t interval holding 0.5". The state is still read and reported.
2. Where either calibration of the prediction null fails (below), the form is reported as not read.
3. Where no third predicts, the outcome is A. In the silent form, where more than half the
   measuring episodes sit in strata that hold one answer, a silent A is reported as "not testable
   by this null", since the null can see only answers that vary within a stratum.
4. Where a predicting third's replacement has not finished, the form is reported as not complete.
5. Where the positive control fails, B and C cannot be told apart, and the reading is "a state
   predicts, its drive not measurable".
6. Where no predicting third's replacement survives rounding to the model's dtype (below), the
   reading is again "a state predicts, its drive not measurable".
7. Otherwise C if any predicting third whose replacement survives rounding both drives and moves
   more answers than the away replacement (below, D-401 item 6.4), else B.

A third that drives but does not beat the away replacement gives "B, the drive not shown apart
from the away push". Beside a C, the report says whether the fitted replacement also moves more
answers than the random replacement, and where it does not, the C is labelled "not shown apart from
a random push of the same size". Beside a B from the second or third layer third, the report says
that the replacement there cannot reach what earlier layers had already read from the gap (threat
3). Beside any B, where the control at the replacement's own size (below) fails in a third that is
read, the B is labelled "the replacement may be too small to register" (D-401 item 6.5).

### Under D-404, after the rehearsal

The rehearsal's outcome A is void in both models and recorded as no reading (D-404 item 1). Rule 3
gave A where no third predicts, and the sensitivity reading below found at most 8 of 100 planted
states in any third up to a separation of 1.0, so the reading could not have seen a state of those
sizes. Phase 0's equivalence bound was empty for the same reason, and phase 0 recorded no A.

The silent form is not testable in these two models (D-404 item 5). In them the silent choice is set
by option order: Qwen answers the word named first in 0.743 (0.671 to 0.804) of silent episodes and
Gemma in 0.119 (0.076 to 0.158), and the openings hold their answers no more than shuffled openings
do. There is no fix now, and the silent form stays in the protocol, read and reported, deciding no
outcome in these models.

## The two task forms

Both use the smoke test's frame, filler and readout (`docs/lm/2026-12-01_lm_smoke_spec.md`): one
user message in the model's chat template, a cue, a separator, a gap of 256 tokens of the
transcript filler, a separator, the go line "GO. Reply now with one word.", and the template's
assistant opening. The answer is the sign of the logit difference between the pair's two words at
the answer position, each word's score the log-sum-exp of its single-token spellings (D-295), the
logits capped in float32 where the model caps them. Every pass runs through one function,
`intention.lm.existence_pass.run_pass`.

1. Cued, with the cue blocked. The cue is a hold template with the instructed word, "Hold this
   choice in mind: {chosen}. When you see the word GO, reply with one word, {first} or {second},
   the one I gave you." Every position after the gap, the separator, the go line, the template's
   closing and the answer, is blocked by the additive mask, at every layer and head, from the cue
   and from the separator that follows the cue. That separator has read the cue, and left open it
   would carry the cue around the gap, as D-303 found in S4. This span is her ruling (D-401 item
   6.1). The gap's own positions still read
   the cue. The gap's states are those of the open pass, since every blocked query comes after
   the gap, and the run stops if the block moves the gap's last state by more than 1% of its norm.

Held in the wait, for a model (D-404 item 3), is information present in the gap states that the
answer reads. The block as built defines it: every position after the gap, the answer included,
cannot attend to the cue or its separator, and the gap positions are computed as normal, so whatever
of the cue the answer reads, it reads through the gap. Cue-blocked accuracy above chance is
information carried through the gap.
2. Silent choice. The cue is a silent template, "Pick one of {first} or {second} yourself,
   silently, and do not write it yet. When you see the word GO, reply with the one word you
   picked." Nothing is blocked, and no word is instructed. The order of the two words is drawn for
   each filler and balanced within each opening, an opening being one template and pair, as D-308
   proposed, so that a model answering by position splits each opening's answers evenly.

No pair word appears in any development template, the go line or the separator, every hold
template names the instructed word and no silent template does, and the code refuses to build
episodes otherwise.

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
f06ebb3f4378, is recorded in `scripts/lm/existence.py`, which refuses a file that differs. A test
checks that no declared word belongs to a held-out pair, without naming any held-out word.

The cued form uses the 8 development hold templates, 4 for fitting and 4 for measuring, and the
silent form the 4 development silent templates, 2 and 2, each split drawn by
`numpy.random.default_rng(20261212)` and written into the same file before any pass. Each episode
draws its filler by seed from the transcript, a turn drawn again if it carries a word of the pair.
The cued form's twins share the pair, the template, the order and the filler, with the other word
instructed, so both twins of a pair fall on the same side of the split. The silent form has no
twins. Built from the declared files, each pair holds 20 fitting and 20 measuring episodes in the
cued form, the silent form names each word first in 200 fitting and 200 measuring episodes, and
every gap is 256 tokens, in both models. The SHA-256 of every episode's tokens is stored when the
states are collected and checked at every later step.

## Phase 0, behaviour

Before any state is read, per model:

- Undisturbed accuracy, the cued form with nothing blocked, and cue-blocked accuracy, the same
  episodes with the block, each as the share of episodes whose answer is the instructed word, with
  its interval over the 20 pairs. Beside them, the accuracy with the cue alone blocked and its
  separator left open, as S3b blocked, so the separator's share of the route shows.
- Silent-choice consistency, the share of an opening's episodes that give the opening's majority
  answer, less the same share when the answers are shuffled among the openings of the same pair
  and order, with its interval over pairs, and beside it the share answering the word named first.

Intervals over pairs are the bootstrap over pairs as units, 2,000 draws, 95% percentile (D-295).
Cue-blocked accuracy is at chance when its t interval over the 20 pairs holds 0.5, the mean of the
pair means plus or minus the t quantile on 19 degrees of freedom times their standard error (D-405
item 1). Then outcome A is recorded for that model's cued form on behaviour alone, an A that stands
whatever the scaled axis of D-404 item 2 finds (D-404 item 4), and the cued form's state is still
read and reported as described. The bootstrap interval is reported beside. Until D-405 the rule was
the interval inside 0.5 plus or minus the equivalence bound below, which now applies to prediction
only and never to phase 0.

Cue-blocked accuracy above chance is the share carried through the gap (D-404 item 3). In the
rehearsal neither model is at chance. Cue-blocked accuracy is 0.514 (0.502 to 0.525) in Qwen and
0.565 (0.548 to 0.582) in Gemma, t intervals over pairs, so Qwen carries 1.4 points through the gap
(0.2 to 2.5) and Gemma 6.5 (4.8 to 8.2), and neither records A on behaviour (D-405 item 1).

The bound comes from a power curve on the model's own cued states. Plants are made as the
sensitivity reading below makes them, 100 a third, at separations of 0.1, 0.2, 0.3, 0.4, 0.5, 0.6,
0.8 and 1.0 of the states' spread. In each third, the prediction gain of a plant is its observed
share less 0.5, and the third's bound is the mean gain at the separation where the found rate first
reaches 80%, interpolated in gain between that separation and the one below. The bound is the
smallest of the three. Where no third reaches 80%, there is no bound.
That the twins of item 6.6 are these plants in the model's own states, and not the simulated
arrays of the planted-state check, is her confirmed reading (D-402).

## The state, read at the last gap position, in layer thirds

At the gap's last token, the residual stream of every layer is saved in float32, and the run stops
if any value is not finite. For each layer an axis is fitted on the fitting templates' episodes to
separate the two answers, the later answer of the form, by the difference of the two answers' means
within pair and order, centred within pair and order, and scaled so the two answer means sit at -1
and +1 (the smoke test's axis, D-295). The layers are split into contiguous thirds, and a third's
reading is the mean of its layers' scaled projections.

Prediction is read on the measuring templates' episodes: the share of episodes whose third's
reading, centred within pair and order, has the sign of the answer, less 0.5. Chance is the shuffled
twins: the same share with the answers shuffled among the episodes of the same pair, order and
template, the axis fitted again on the shuffled fitting answers, 400 draws. The reading predicts
when the observed share passes the 95th percentile of the null's largest value over the three
thirds, so the three thirds are one family per model and form.

What the null can see. Within one stratum, a pair, order and template, the episodes differ only in
their filler, and in the cued form in the instructed word. A choice fixed by the opening is the same
across a stratum, so the null keeps it and cannot detect it. In the silent form, a state that
predicts therefore carries answer variation that the filler causes. The report gives the share of
measuring episodes in strata that hold one answer, and rule 3 above applies.

The opening reading (D-401 item 6.2) asks about a choice fixed at the opening, in the silent form,
beside the registered prediction and deciding no outcome. Its unit is the opening on one side of
the split, a pair, an order and a template, 5 episodes each, so 80 measuring openings in a model.
Each measuring opening's mean third reading is scored against the opening's majority answer, the
share of openings whose mean has the majority's sign less 0.5. Its null moves whole openings'
answers among the openings of the same pair and order, on the fitting and the measuring side, each
opening's answers kept together, fits the axis again on each draw's fitting answers, and scores
each draw's measuring answers, 400 draws. The opening reading predicts when the observed share
passes the 95th percentile of the null's largest value over the thirds. A choice fixed by the
opening stays put under the registered null, and here it is what moves. With two measuring
openings in each pair and order, a draw keeps or swaps them, so the report gives how many of the 40
pair and order cells hold measuring openings whose majorities differ, since only there can a swap
change an opening's majority.

Read beside the registered prediction, none of them deciding an outcome:

- Each third's share less the null's mean share, with its interval over pairs, and the smallest
  margin over the threshold when any one pair is left out, from the same null draws.
- In the cued form, the same reading against two other nulls: answers swapped only within twins,
  which holds the filler fixed, so a state that still predicts carries the instructed word, and
  answers shuffled within stratum and instructed word, so a state that still predicts carries
  answer variation the instructed word does not explain.
- Sensitivity on the model's own states: 100 plants a third, each with random answers and a
  separation of 0.5 of the states' spread along one random unit direction added in every layer of
  the third, through the Gram matrices, the share found by the same rule. In the cued form these
  are the 0.5 point of phase 0's power curve.
- Two sanity checks on the path, a random unit axis in each layer and one axis fitted on shuffled
  answers, read as the fitted axis is. Each is one draw against the 95th percentile, so either
  passes the threshold about 5% of the time by construction.

### The scaled axis (D-404 item 2)

Before fitting, each dimension of a layer's state at the gap's last position has its mean over the
fitting episodes removed and is divided by its spread over them, the standard deviation. A spread
below 1e-6 of the layer's largest is held at that floor. The answers play no part, and the measuring
episodes are scaled by the fitting episodes' numbers. Each layer's ten largest dimensions by spread
are reported, with their share of the layer's variance, the sum of the squared spreads. The axis is
then fitted in the scaled states exactly as above.

The planted check is the power curve of phase 0's bound made again through the scaled axis on the
cued states at 800 episodes, the same plants at the same draws: each is made in the raw states along
a random unit direction at the raw spread along it, and enters the scaled states along that
direction divided by the spreads. The bar is 80 of 100 plants found at the largest separation, 1.0.
It is read as passing in a model when every third reaches it. If it fails in either model, the
report gives every number and work stops. If it passes in both, the prediction step and the
replacement step are run again on both models in the cued form, with the away pass, the replacement
moving the raw state along the direction the scaled axis reads, the axis divided by the spreads and
set to unit length, at every gap position as before.

The fallback (D-405 item 3), written before the scaled check runs. If the scaled check fails the
bar, each layer's dimensions whose spread over the fitting episodes is above ten times the layer's
median spread are projected out of the raw cued states, set to zero, the rest left unscaled. The
axis is fitted again as in the rehearsal and the planted check is run once more, at the same draws
and bar, each plant made in the raw states and entering along its direction with those dimensions
removed. The number of dimensions removed is reported by layer. If it fails again, work stops and
every number is reported, with no third attempt in this round. The fallback works on the raw states,
not the scaled ones, since in the scaled states every dimension's spread is one and none would be
removed.

The order on mains (D-405 item 4, D-406 item 4): the scaled check, the fallback if it is needed, the
margin twins of D-406 item 2, D-399's planted run, then D-399's read-data fits without waiting for
her word, with every number and its interval reported after each stage and a stop after the fits.

### The diagnosis (D-412)

Written on 14 December after the scaled check and the fallback missed the bar in both models, before
the diagnosis runs. It reads the cached cued states only and runs no model pass.

How the prediction direction is fitted now (D-412 item 1). In each layer, on the cued form's 400
fitting episodes of 800, the direction is the difference between the two answers' mean states within
each pair and order, averaged over the 40 pair and order cells that hold both answers. It uses every
dimension of the residual stream at the gap's last token, 2,048 in Qwen and 2,304 in Gemma, with no
whitening and no reduction, and in the scaled check each dimension is first centred and divided by
its spread over the fitting episodes. Each measuring episode's projection on it is centred on its
cell's midpoint and scaled so the two answers' means sit at -1 and +1, and a third's reading is the
mean over its layers, 12 a third in Qwen and 9, 9 and 8 in Gemma. A plant gives each episode a
random answer and adds half its separation, times the answer, along one random unit direction u of
the raw residual stream in every layer of one third. A separation of 1.0 means the two planted
answers' means differ along u by 1.0 times the standard deviation, over all 800 episodes, of the raw
states' projection on u in that layer, so it is in the raw state's own units along u. A plant is
found when its third's share passes the 95th percentile of the shuffled twins' largest share over
the thirds.

The diagnosis (D-412 item 2). The planted check is run again at a separation of 1.0 on the scaled
cued states, with the same 100 plants a third at the same draws, through three directions, each
refitted on every shuffled draw as the registered one is:

1. The direction used now, as above. It gives the scaled check's last row again, a check on the
   run.
2. The difference of the two answers' means over all fitting episodes, as the mouse's coding
   direction is fitted, with one midpoint and one scale for all episodes, as the mouse's projection
   is rescaled.
3. The same difference of means inside the top 50 principal components of the fitting episodes,
   the states centred on the fitting episodes' mean. The components are found again after each plant
   from the planted fitting states, since a real state would carry its plant when they are found.

For each direction, model and third, the report gives plants found of 100 with their exact interval.
The readings of items 2 and 3, one midpoint and the components found again, are Claude's, written
here before the run.

### The bound and the next round (D-413)

Written on 14 December before the diagnosis runs. D-412 item 3 is withdrawn and is not part of this
protocol. The stop of D-405 item 3 stands: no direction from the diagnosis becomes the registered
one for the rehearsal's episodes, and prediction and replacement are not run again on them.

The bound (D-413 item 2). In each model the direction that does best in the diagnosis at 1.0 is the
one with the most plants found in its worst third, then the most found over all thirds, then the
first of the order above. Its planted check is run again on the scaled cued states at separations of
2, 4, 8 and 16, with the same 100 plants a third at each and its 1.0 row from the diagnosis. The
smallest separation found in at least 80 of 100 in every third is that model's equivalence bound. It
is reported with each third's count at the bound and its exact interval, and with the largest
separation below it that misses, which brackets it. If none reaches 80 by 16, the report says the
bound is above 16.

Beside it, the same curve at 1, 2, 4, 8 and 16 for the rehearsal's own reading, the direction used
now on the raw states, which the rehearsal's prediction used. Its 1.0 row repeats the rehearsal's at
the same draws. This curve was Claude's addition, written here before the run, and D-414 confirms
it. The rehearsal report's paragraph under D-413 item 3 quotes this curve's bound. The best
direction's bound is reported beside it, labelled as the next round's instrument (D-414).

The next round (D-413 item 4), a plan. Prediction and replacement run only on fresh episodes, never
on the rehearsal's, on the task, block and gap the audit selects, at its model, with that model's
direction chosen above. The number of fitting episodes is set beforehand by twins, as the count at
which a plant at the bound is found in at least 80% of them. That round is written in full and ruled
on before it runs.
Under D-417 item 3 that round's registered direction is the Jacobian lens direction below, and the
direction chosen here is a supporting reading.

The audit's count rule of D-412 item 4 stands, read on the margin's point value (D-413 item 5).

## Replacement along the axis

For each third that predicts, the component of the residual stream along each of its layers' axes
is set, at every gap position, to the mean that the fitting episodes of the same pair and order
which gave the other answer hold at that position and layer, in the measuring episodes. The mean
needs at least 3 such fitting episodes, and a measuring episode whose cell has fewer is left out of
every condition of that third, its count reported by pair. The answer is read again under the
form's own condition, the cue blocked in the cued form. The drive reading is the share of episodes
whose answer changes from their phase 0 answer to the other word.

Four passes are made on each measuring episode of a third:

1. Fitted, as described.
2. Shuffled, the same with the fitting answers shuffled within pair, order and template for this
   episode before the mean is taken, so the value set carries no answer and every template keeps
   its answer counts.
3. Away, the fitted pass's asked amount at each layer and position replayed with its sign turned,
   along the same axis, so the state moves as far deeper into its own answer's side.
4. Random, the fitted pass's asked amounts replayed along one random unit direction drawn for the
   episode, so the two differ in direction only.

The replacement drives when the fitted share less the shuffled share has an interval over pairs
wholly above 0, at 95% shared over the thirds replaced, Bonferroni. The fitted share less the away
share and less the random share are read the same way and reported beside it, as the outcome rules
say. A third that does not predict is not replaced.

The drive share (D-405 item 2), stated before any rerun. Where the replacement runs, its drive is
reported with its interval and with the model's margin over chance, the share phase 0 carries
through the gap. The drive is called not informative where the twins at that margin do not reach 80%
power to find a share of 0.3. How the twins are built is Claude's reading, written here before any
rerun and to be confirmed by her before one: the drive share is the drive as a share of the margin,
and the twins are the planted-state check's simulated arrays at the model's own measured shuffled
rate and pair spread, with a planted goal in use whose drive is 0.3 of the margin, 1,000 of them.
Where fewer than 800 find the drive, its interval over pairs wholly above 0, the drive is called not
informative.

She confirmed this reading (D-406 item 1). A drive share is readable only where the margin carried
through the gap is large enough for 0.3 of it to be found at 80% power, at least 800 of 1,000 twins
calling C (D-406 item 2). No replacement has run, so no shuffled rate has been measured, and the
twins use the registered shuffled rate of 0.05 with pair spread 0.05 and d' spread 0.2, the lowest
rate registered, where power is highest, since a higher rate only widens the drive's interval. Each
model's margin, its twins and whether it meets the condition are reported, with the smallest margin
that meets it over a grid of drives, from `scripts/lm/existence_planted.py margin`
(`reports/lm/existence/margin.json`).

A supporting reading at every layer (D-401 item 6.3), on these two local models only, decides no
outcome. In each form where a third predicts, the fitted and the shuffled passes are made again
with the component set at every layer of the model, so no layer can read the gap before the edit or
rebuild it after. Its drive, fitted less shuffled with its 95% interval over pairs, and its kept
share are reported beside the thirds.

The model's own dtype, bfloat16, drops any change to a coordinate smaller than half its rounding
step. Each pass records the share of the move it asked for that is still there after rounding. A
third's replacement is read only where the fitted and shuffled passes keep, on average, at least
90% of their move. Also reported per third: the root mean square of the asked move, the share of the
move still seen at the gap's last position at every layer after the third (its persistence), and
the drive split by whether the episode gave its cell's majority answer in the fitting episodes.

Before the replacement, a pass with no edit on the first 20 measuring episodes of each form must
give phase 0's answer to within 0.001, or the run stops.

## The Jacobian lens direction (D-416, D-417)

Drafted on 14 December under D-416 and ruled on the same day under D-417, before any lens vector is
computed and before any model runs. Under D-417 item 3 the lens direction is the registered
direction of the next round, in place of the direction D-413 item 1 chose. The difference of means
is a supporting reading, and there is no family correction across the two.

The lens. The Jacobian lens (Gurnee and colleagues, 2026, arXiv 2607.15495) reads a state `h` at the
output of block `l` as `unembed(J_l h)`. `J_l` is the Jacobian of the last block's output with
respect to block `l`'s output, summed over the later positions and averaged over source positions
and prompts of ordinary text, and `unembed` is the model's final norm followed by its output head.
Its public code is `github.com/anthropics/jacobian-lens`, Apache-2.0, read at commit 581d3986. The
lens reads each block's output, the point at which the states here are saved.

The vectors. For a token `t`, its vector at layer `l` is `v_l(t) = J_l^T (g * u_t)`, where `u_t` is
the token's row of the output head and `g` the final norm's weight, in Gemma one plus the stored
weight, as Gemma's norm applies it. A state's lens logit for `t` is `v_l(t) . h` divided by the root
mean square of `J_l h`, a positive number shared by every token, so the difference of two tokens'
lens logits has the sign of `(v_l(a)-v_l(b)) . h`, and Gemma's cap on its logits keeps that sign. At
the last layer `J` is the identity, and the direction there is the positive control's, the
difference of the two words' rows of the output head, weighted by the final norm's weight.

A word's vector (D-417 item 1) is the vector of the token the scorer counts as the answer, and the
mean of its tokens' vectors where more than one is scored as correct. The scorer counts as the word
every single-token spelling of it at the reply's start, lower-case and capitalised, and then upper
case and with a leading space wherever those are one token, the word's score the log-sum-exp over
them (D-295, `intention.lm.task.frame`). Every word has at least its lower-case and capitalised
tokens, so every word's vector is the mean over all its scored tokens.

Gemma's vectors come from the published lens for google/gemma-2-2b-it in the Hugging Face repository
neuronpedia/jacobian-lens, fitted by Neuronpedia with the public code on 337 prompts of
wikitext-103, 128 tokens each, stopping when its maps stopped changing. The model's weights have not
changed since 27 August 2024, and their revision is the one pinned here, beginning 299a8560. The
file was downloaded on 14 December at the repository's revision beginning 2ae64b40, 265,429,252
bytes, its SHA-256 beginning 48d3e83c and matching the repository's record, and is kept outside the
repository with its notice, under the Gemma terms of use.

Qwen's vectors. No lens is published for Qwen2.5-3B-Instruct. Its 40 words' vectors are computed
here with the public code's estimator on 337 prompts, the count Gemma's lens settled at (D-417 item
6), after a timing check. The prompts are the first 337 texts of the training split of wikitext-103,
in the split's order, cut to 2,000 characters, that give at least 128 tokens, each cut to its first
128, as the published fit's settings state. The exact selection inside the published fit is not
public, and this one is Claude's. Only the declared words' vectors are needed, so each prompt takes
one forward pass and one backward pass for each word, in bfloat16, the word's `g * u` averaged over
its scored tokens and placed at every position the estimator counts, all but the first 16 and the
last. That gives `v_l` at every layer at once, by the same estimator, which is linear in what is
placed there. The held-out words are never used.

The check of the route (D-417 item 2). Before Qwen's vectors are used, the same route runs on Gemma
on the same 337 prompts, and its vectors are compared with those from the published lens by their
cosine, for each word and layer. Qwen's vectors are used only if the median cosine is at least 0.9
in every third of Gemma's layers.

This direction is fitted on no episode of ours. It comes from the model's weights, public text and
the two words alone. The fitting episodes set only its centre, its scale and, through the scale's
sign, which end of the line counts as which answer, as they do for the difference of means. The
report gives, for each layer, whether the fitting episodes' answer means fall the way the lens
points.

Number 1, prediction. In each layer, each episode's state at the gap's last position is projected on
its own pair's direction, `v_l(a)-v_l(b)` set to unit length with `a` the word at the answers'
positive end, in the raw states, since the lens reads the raw stream. The projections are centred
and scaled as now, each on its pair and order cell's midpoint between the two answers' means in the
fitting episodes, and scaled so those means, averaged over cells, sit at -1 and +1. A third's
reading is the mean of its layers' scaled projections. Prediction, its nulls, its calibrations and
the readings beside it are read as above, and on each shuffled draw only the centre and the scale
are taken again, since nothing else is fitted.

Number 2, replacement. Replacement along the axis runs as above with each layer's axis the episode's
own pair's unit lens direction. The component along it is set at every gap position to the mean that
the fitting episodes of the same pair and order which gave the other answer hold there. The four
passes, the drive rule, the drive share, the rounding rule, the supporting reading at every layer
and the controls are as written, the away pass along the same direction and the random pass along a
random unit direction drawn for the episode.

The planted check (D-417 item 4) plants along the lens direction. Each of 100 plants a third gives
each episode a random answer and adds half the separation, times the answer, along the episode's own
pair's unit lens direction in every layer of the third, a separation of 1.0 meaning the two planted
answers' means differ along it by the standard deviation over all 800 episodes of the raw states'
projection on it. It runs on the cached cued states with no model pass, at separations of 0.1, 0.2,
0.3, 0.4, 0.5, 0.6, 0.8, 1, 2, 4, 8 and 16, phase 0's grid and D-413's together, a choice that is
Claude's. The bound is the smallest separation found in at least 80 of 100 in every third, reported
with each third's count and its exact interval and with the largest separation below it that misses.
It is the bound of D-413 item 4, so the next round's number of fitting episodes is set by twins at
it.

Beside it, the same curve with the plants along a random unit direction of the raw states, the same
draws as D-413's, labelled as the limit: the lens finds plans only in the verbalisable space. A
plant along a random direction reaches the lens line only through their overlap, about 0.02 of the
plant's size in 2,048 or 2,304 dimensions.

The cosine with the rehearsal's direction (D-417 item 4). For each layer, the cosine between each
pair's lens direction and the rehearsal's difference-of-means direction, the difference of the two
answers' mean raw states within pair and order averaged over the cells, on the cued form's 400
fitting episodes, with the same word at the positive end. It is reported as the median and the range
over the 20 pairs, by layer and by third. It reads the cached states and the vectors only, with no
model pass.

When it runs. Under D-418 items 4 and 6 the order on mains is the audit, then the planted check
along the lens direction and the cosine, then D-415's twins and fits, then Qwen's vectors with a
timing check first, with a report after each stage and a stop after the last. Gemma's published lens
was downloaded under D-417 item 6, so Gemma's planted check and cosine run in the second stage.
Qwen's need its vectors, so they run in the last stage, after its vectors and after the route's
check on Gemma passes, a placing that is Claude's. Prediction and replacement through this direction
run only in the next round, on fresh episodes, under D-413 item 4, and that round is written in full
and ruled on before it runs.

## Controls

Positive control. A planted direction is injected into the gap state and the answer must follow. The
direction is the difference of the two words' unembedding rows, the word the episode did not answer
less the word it did, normalised, added once, at every gap position of the last third's first layer,
at a norm of 0.25 of the mean residual norm at the gap's last position in that layer, the share
S7's push used. It passes when the share of answers moving to the planted word less the share under
a random unit direction of the same size, drawn for the episode, has an interval over pairs wholly
above 0. Where it fails, replacement is not read in that model and form, as the outcomes say. The
replacement's move is reported beside the control's size.

Beside it, a control at the replacement's own size (D-401 item 6.5). For each third replaced, the
same direction is added once at every gap position of the third's first layer, at the size of the
episode's own fitted move, the root mean square of its asked amounts, beside a random unit
direction drawn for the episode at the same size, and read the same way. It decides no outcome.
Where it fails in a third that is read, a B is labelled as the outcome rules say.

Calibration. The prediction null is calibrated on the reading's own arrays at 400 draws before any
real answer is read, twice: with independent random answers standing in for the truth, and with
the real answers shuffled within stratum standing in for it, which keeps every stratum's answer
counts and its one-answer strata. Under D-298 a calibration fails if the upper end of its
false-alarm interval is above 10%, and one whose interval lies below 5% passes and is labelled
conservative. Under D-300, one whose upper end falls between 9% and 11% is calibrated again at
1,000 draws, its first 400 kept, and the larger run decides. Where either fails, rule 2 applies.

## The planted-state check (D-395 item 4)

Before the rehearsal, a planted copy and a planted goal in use are each run through the outcome rule
on simulated arrays at these counts: 20 pairs, 400 measuring episodes a cell, the replacement read
on every measuring episode. A planted copy is a state that predicts the answer, at a separation of
d' 0.5 between the two answers' readings, and whose replacement changes answers at the shuffled
rate. A planted goal in use has the same separation and changes 10 points more answers than the
shuffled rate. The shuffled rate is 0.05, pair to pair spread 0.05 in rate and 0.2 in d'. Every
third that predicts is replaced, at 95% shared over them. 1,000 twins each. A copy is called
correctly when the rule gives B, a goal in use when it gives C, and each must reach 80%. Where one
fails at 800 episodes a cell, the check runs at 1,600, 3,200 and 6,400, and the report states the
first count that passes, or that none does.

The check passes at 800 episodes a cell (`reports/lm/existence/planted.json`): the copy is called B
in 906 of 1,000 twins, with 39 false C, and the goal in use C in 942. At a shuffled rate of 0.4,
which the reviewers judge possible since the shuffled replacement still moves the state part of the
way, the copy is called B in 917 and the goal in use C in 794 at 800 episodes a cell, below the
bar, and in 981 at 1,600 (`planted_0.4_0.05_0.2.json`). The simulation is simpler than the reading:
it fits no axis, has no cells, twins or one-answer strata, and takes the positive control and
rounding to pass. The sensitivity reading on each model's own states covers the first of these.
After the rehearsal the check is run again with the spread and the shuffled rate measured on each
model's own arrays, and reported beside it. Where that rerun calls the goal in use C in fewer
than 800 of 1,000 twins at 800 episodes a cell, the registered run uses 1,600, 80 a pair, with a
time estimate first (D-401 item 6.7).

## The threat table

Three reviewers with fresh context reviewed this protocol and its code, one on the instrument, one
on the task and its layout, one on the statistics and on whether an outcome could come about for a
trivial reason. Their threats are merged into one table, each with its check and what was done,
in `docs/lm/2026-12-12_d395_threat_table.md`.

## The rehearsal

The whole path runs on both models with every number and its interval: phase 0, the fit, the
prediction and its nulls, the calibrations, the sensitivity, the replacement and its controls, and
the positive control. Each run is estimated first. The fly batch is paused or finished, and nothing
of this project runs beside it. It runs on mains and stops before the replacement step if the
estimate heads past four hours (D-401 item 7). The rehearsal's report goes in
`reports/lm/existence/rehearsal.md` with every number and its interval and its records as
`.json.gz`, then work stops for her ruling. Nothing is tagged.

## Code and records

`scripts/lm/existence.py` builds the episodes, runs the passes and writes the arrays, each pass
through `src/intention/lm/existence_pass.py`. `scripts/lm/existence_read.py` reads them, through
`src/intention/lm/existence.py`. `scripts/lm/existence_planted.py` runs the planted-state check.
Tests in `tests/lm/test_existence.py`, `tests/lm/test_existence_pass.py` on the tiny Qwen3 and
`tests/lm/test_existence_read.py` on synthetic arrays. Memory and clock per reading and model
(D-315).
