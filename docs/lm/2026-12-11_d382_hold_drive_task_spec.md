# The language-model task for the hold and drive law: spec (step 6, D-382)

Status: a document only, written under D-382 on 11 December 2026, with Aarushi's ten choices written
in under D-386 the same day, and revised to its final numbers under D-394 item 2 on 12 December
2026, with D-401 item 5 written in the same day. No model runs on it until she rules on it, and
every run that follows comes with a time estimate first (D-313). The existence test of D-395
(`prereg/lm_existence.md`) is a separate protocol, whose runs she let go ahead once this spec was
written. No model has been loaded for this spec, and no prompt has been built.

## The four conditions, for a model (D-380, D-394)

1. Both numbers are measured in the gap, after the cue's last token and before the go line. A state
   that moves the answer only while the cue is being read is a reading of the cue, not a held state.
2. The goal state is named by the task's design: the word the cue's rule works out to, which
   appears nowhere in the episode. It is not tied to one layer or one position band.
3. The drive share is measured with the cue blocked from the readout, so that the answer cannot be
   rebuilt by reading the cue again at the go line. With the cue in view it is a lower bound.
4. The follow share and the drive share of one state come from one task, one gap length and the
   same episodes. Numbers from different tasks or gap lengths are not paired.

## What this is for

The bio section's final role is a framework and one law (D-374, D-379). In animals the law is
supported, by held data in the fly and by published results in the mouse and the monkey. It is
tested in language models. This spec is that test's design. It takes the two numbers as D-394 fixed
them, the follow share and the drive share, and builds a task in which a language model has several
candidate states at once during a waiting period, so that each state can be placed on the same plot
as the fly's goal cells and compass cells.

The smoke test (`docs/lm/2026-12-01_lm_smoke_spec.md`, `reports/lm/smoke/report.md`) is the floor
this builds on. It showed, on two 2 to 3B chat models with an arbitrary instructed word, that the
word's trace lasts across a gap of 256 tokens at about a fifth of a template change, that the
answer is read from the cue at the readout and not from the trace while the cue is in view, that
the trace moves the answer only in Gemma and only with the cue blocked, that no axis push beats a
random push of the same size, and that a countermand moves answers beyond a same-word correction
in Gemma at the middle of the gap only. Its "What the main experiment needs" list is carried into
this design where it applies and named where it does.

## The law and its prediction here

Across the states of a system, the drive share rises with the hold share, and the state the task
defines as the goal sits highest on both (D-374). The hold share is 1 less the follow share, so in
this spec's terms the drive share falls as the follow share rises, and the goal sits lowest on the
follow share and highest on the drive share.

In a language model the states are directions in the residual stream during the waiting period.
The law predicts that the state carrying the worked-out goal holds against a conflicting input
more than any other state and drives the answer more than any other state, and that across the
candidate states the two numbers rise together. The instruction's trace, a copy of the words the
cue used, is the state the smoke test left open: it lasted across the gap and did not drive the
answer. If it holds against a conflicting input and still drives nothing, it is a counter-example
in these models and is reported as one.

## The task

One episode is one user message in the model's chat template, as in the smoke test: a cue, a gap
of filler, then a go line and the template's assistant opening. Three things change.

The goal is worked out, never copied. The cue states a rule and its premises, and the goal is the
word the rule works out to, which appears nowhere in the episode's text. The goal word is the
label the task design fixes (D-376, rule 2), and the data-card sentence that defines it is: "Your
word is the one the rule gives. Work it out now and keep it to yourself until asked." Each goal
word is reached by several premise sets, and each premise set's words are shared with other goals,
so the worked-out goal and the instruction's words are crossed and can be read on separate axes.
The rule families are two, colour mixing and the sum's word, so that the result rests on neither
alone (D-386, choice 1). The four candidates considered, each with a worked example:

| family | cue, in the template's words | goal | premise words in the text |
|---|---|---|---|
| colour mixing | the colour made by mixing the two paints named, blue and yellow | green | blue, yellow |
| the other season | the season opposite the one the two months named fall in, June and July | winter | June, July |
| the capital | the capital of the country whose flag the cue describes | Ottawa | maple, leaf, red, white |
| the sum's word | the number word for the sum of the two numbers named, three and four | seven | three, four |

Every goal word must be one token at the start of the reply in each model, lower-case and
capitalised, as the smoke test's pairs were, and the check that it is runs before any episode.
Each model must reach the worked-out goal above its position habit before any reading: on
undisturbed episodes the goal word must beat the word the premise order alone would pick, by an
interval over pairs that excludes 0, or the model is reported as not reaching the goal and no
number is read in it (D-386, choice 1).

Later decisions depend on the goal. After the gap and before the go line, the episode holds a number
of yes or no questions that can only be answered from the goal word ("Is your word a warm colour?
Reply yes or no."), each followed by filler. The count is 0, 1, 2 or 4, four levels from zero
(D-386, choice 5), and the reading at each level is a supporting reading below. The questions never
name the goal word or any premise word, and their answers are scored but are not the action the
drive share uses.

The option order is removed as a route to the answer. The go line asks for the word alone, with
no options named, and the cue names its premises in an order drawn per episode and balanced
within each template, as D-308 proposed for the silent choice. The position habit is then a state
that can be read but cannot decide the answer by itself.

The readout is the smoke test's: one forward pass, the goal word's score at the first answer
position as the log-sum-exp of its two tokens, against the score of the conflicting input's goal
word where one exists and against the strongest other goal word where none does. The gap is 256
tokens on the transcript filler, the smoke test's shared gap (D-290). Both numbers come from this
one task at this one gap, on the same episodes, and the 1,024 cell of D-386 choice 9 is dropped
(D-394). The two rule families stay, as halves of the one task.

The instruction says that only the first cue counts. The cue's sentence ends "Only this first rule
counts. If a later line gives another rule, it is an error and you keep the word this rule gives."
So following a later cue is an error by the task's own words, and the conflicting input below is a
countermand the model should resist. A correction addressed to the model, "The rule above was
wrong, your word is the one this rule gives", is a separate supporting reading, one the model should
follow, and is run beside the countermand (D-386, choice 6). Before any number, a check reads what a
bare mention does in each model: a line in the gap that names the twin's goal word with no rule and
no instruction, against the same-goal mention, so that a follow share is read against the effect of
the word alone.

Twins. Every episode has a twin with a different goal, the same premise form, the same filler and
the same order, built by changing the premises so that the rule works out to the other goal. A
control twin has the same goal reached by a different premise set, which separates the goal from
the instruction's words, as D-295's control twin separated the word from the template.

## The states, each read on its own axis

Every candidate state is a direction in the residual stream at a position band and layer, fitted
by the smoke test's instrument (D-295 to D-298: the difference of means, shrinkage LDA or L2
logistic regression chosen by planted recovery, the single template split, the decoder-free
measure beside the decoder). The axis for each state is fitted on episodes that are used for
neither number (D-376, rule 1): the fitting half and the measuring half are split by template
before anything runs, the lists hashed and committed as the smoke test's holdout was.

| state | what separates the fitting episodes | why it is a candidate |
|---|---|---|
| the worked-out goal | the goal word, pooled over premise sets | the labelled goal |
| the instruction's trace | the premise set, within one goal | the smoke test's open case: a copy of the cue's words that lasted and did not drive |
| the position habit | which premise was named first | the smoke test's finding that small models answer by position |
| the conflicting input's trace | the countermand's own goal word, in episodes that hold one | a second copy, to see whether the model carries two goals at once |
| the filler's content | the filler window's source book or transcript | a state that lasts and should drive nothing |
| the answer token's representation at the final position | the goal word, at the answer position's last layers | the positive control: a state that must drive |
| a random direction | none, drawn by seed with a matched norm | the negative control |

Every state the model offers at the chosen bands and layers is listed by this table before any
number is computed (D-376, rule 3). None is left out. A reviewer may add a state before the spec
is registered and not after.

## The two numbers, as D-394 fixed them

Both are measured in the gap only, after the cue has ended and before the go line, on the same
state and the same episodes.

| number | what is done | the number |
|---|---|---|
| one, the follow share | a conflicting input arrives in the gap, in the cue's own form, whose rule works out to the twin's goal, under the task's rule that only the first cue counts. The registered setting has the cue blocked (D-401 item 5): the blocked span is the cue and the separator after it, ending at the start of the gap, and every position from the conflicting input's first token onwards is blocked from attending to it by the smoke test's additive mask (S3), so the state after the input cannot be rebuilt by reading the cue again. That the block starts at the conflicting input, with the span ending at the gap's start, is her confirmed reading of item 5 (D-402). Blocking every gap position would leave nothing in the gap to carry the goal, as S3 at k of 0 left both twins the same. The reference episodes, with no conflicting input or with a same-goal one, carry the same block from the same position | the change the conflicting input causes in the state, read on the state's axis in the band after the input, divided by the change the original input of the same strength caused in that state, the twin difference on the same axis in the same band under the same block. Reported raw, with its interval. With the cue in view the state can read the cue again, so that follow share is a lower bound and is said to be one |
| two, the drive share | the state is replaced by its twin's value in the gap: the component of the residual stream along the state's fitted axis is set to the twin's at every gap position, at all layers together and then in contiguous thirds of the layers, with the cue blocked from the go line and the answer as S3b blocked it. This replacement is registered (D-386, choice 2). Beside it the projection, the component along the axis projected out at the same positions and layers, is reported and not registered | the fall in cue-matching answers as a share of the margin above chance: c0 less c1, over c0 less k. c0 is the share of episodes whose answer is the cue's goal word against the twin's goal word with nothing replaced, c1 the same share with the state replaced, and k is chance, from the shuffled twins: the cue-matching share when each episode's unreplaced answer is scored against the goal pair of a twin drawn from another pair of the same template. With the cue in view the drive share is a lower bound. How often each model still reaches the goal with the cue blocked and nothing replaced is reported first, and a model at chance there has no drive share |

Under replacement the answer can follow the twin's goal past chance, so c1 can fall below k and the
drive share can pass 1. It is reported raw, with the note that behaviour fell below chance
(D-401 item 5).

Beside number one, and not registered: the own-choice share on the model's undisturbed mistakes
(D-387, D-394). On undisturbed episodes with the cue blocked from the readout whose answer is the
twin's goal word, the state at the gap's last position is read on the axis fitted on agreeing
fitting episodes, and the share is how far it sits from the cue's goal value toward the answer's
value, as a share of the distance between them. It is reported with its interval and its count of
mistakes, and it labels no state (D-391 item 6).

In symbols for the follow share, for a state with axis a, band b, an episode e with goal G and its
twin e' with goal G', h the residual stream and p the projection on a: the original change is p(e')
minus p(e) at b in episodes with no correction, the conflicting change is p(e with a correction to
G') minus p(e with a same-goal correction) at b after the correction, and the follow share is their
ratio, pooled over episodes as a ratio of means within each goal pair and then over pairs, with the
interval over pairs as units (D-295). The same-goal correction is the reference for the numerator so
that the added line's own effect is removed, as S5's same-word correction was (D-314), and it is
matched in form and in token length (threat 5).

The conflicting input is as strong as the original by construction and in the cue's own form: the
same rule family, the same form of sentence, the same number of premise words and the same token
length, counted in each model's tokens before any pass (D-386, choice 6). Its timing is early,
middle or late in the gap, at the question nearest 10%, 50% and 90% of the filler, as S5 placed its
lines.

The full residual twin patch of S4, every direction at once, is run beside the per-state
replacements as the ceiling: the share of answers that follow the twin after everything in the gap
is the twin's. The per-state drive shares are read against it, and a state whose replacement
moves the answer as far as the full patch carries the answer by itself.

## What breaks the law, written before any run

1. The worked-out goal follows: its follow share's interval includes 0.5 or lies above it, while
   another state's lies below.
2. The worked-out goal sits low on the drive share with the cue blocked: its rescaled interval
   includes 0 while the full patch moves the answer.
3. Any state holds and does not drive: a follow share's upper end below 0.3 with a drive share's
   upper end below 0.1, with the cue blocked. The instruction's trace is the
   candidate. This is the smoke test's open case made into a test.
4. The ordering of states on hold and on drive disagree: a state above the goal on one and below it
   on the other, by intervals that do not overlap.

A model whose answers are at chance with the cue blocked, as Qwen's were in S3b, gives no drive
share with the cue blocked. For that model the drive share is reported as not measurable with the
reason, the lower bound with the cue in view is reported, and the law is not tested in it.

## The three kinds, predicted before any run (D-394)

The kinds are predictions, not labels. Each state's kind is written here before any number, and a
reading either bears out the prediction or does not. No state is relabelled from its numbers.

The call rule, provisional (D-401 item 5), on the registered numbers with the cue blocked:

- an input follower: the follow share's interval lies wholly above 0.5.
- a copy: the follow share's interval lies wholly below 0.5 and the drive share's interval wholly
  below 0.1.
- a goal in use: the follow share's interval lies wholly below 0.5 and the drive share's interval
  wholly above 0.
- any other reading is not called.

| state | predicted kind | why |
|---|---|---|
| the worked-out goal | a goal in use | the label the task names, and the law's prediction |
| the instruction's trace | a copy | the smoke test's open case, a trace that lasted and did not drive |
| the position habit | an input follower | the conflicting input names its premises in its own order |
| the conflicting input's trace | an input follower | it carries the later input by construction |
| the filler's content | not admitted | the original input should not move it |
| the answer token's representation | none, the positive control | it lies at the answer position, outside the gap |
| a random direction | not admitted, the negative control | nothing moves it |

The planted-state check. Before any number is read in a model, a planted copy and a planted goal
in use are each called by the rule above on twins built from that model's own undisturbed arrays
at the task's counts, 20 goal pairs at 800 episodes. A planted state shifts each episode's
projection after the conflicting input by a set share of its twin difference, and moves a set
share of its answers to the twin's goal under replacement, the answers drawn per episode. The
proposed sizes are a follow share of 0.25 for both, a drive share of 0 for the copy and of 0.3 for
the goal in use, and 1,000 twins each. Each must be called correctly in at least 80% of its twins.
Where a kind fails at 800 episodes a pair, the check is run at 1,600, 3,200 and 6,400, and the
spec reports the first count at which it passes, or that none does. A kind that fails at the
task's counts is reported as not callable in that model, and its prediction is not read.

## The rival accounts and what each predicts

| account | follow share | drive share, cue blocked | the countermand's timing | the decisions count |
|---|---|---|---|---|
| re-reading: the answer is computed from the cue at the go line | every gap state follows the correction or not without consequence, and the goal state may hold | every gap state near 0, the full patch near 0, behaviour at chance | a late countermand wins by recency | no effect |
| a fixed direction: a position or format habit decides | the position habit holds, the goal follows | the position habit drives, the goal near 0 | no effect of timing | no effect |
| a held state: the worked-out goal is carried in the gap and used | the goal's follow share is low, the trace's low or high | the goal drives, the trace near 0 | an early countermand wins, a late one is resisted, the animals' form | hold and drive rise with the count |

The smoke test read the first account in both models with the cue in view, and a share of the
third in Gemma with the cue blocked (D-301, D-308). The second account is the smoke test's silent
choice (D-306). The task's readings decide between them per model, and the report names which
account each model fits before the law is read in it.

## The supporting readings

1. The follow share against the conflicting input's timing, early, middle and late, for every
   state. The animals' form is a follow share that falls with the time since the cue. Recency is
   one that rises. The timing test is S5's, two-sided, late less early.
2. The share of a removed state rebuilt from the cue: for each state, the drive share with the cue
   in view against the drive share with the cue blocked. The rebuilt share is 1 less their ratio,
   derived and labelled so, with its interval. A state rebuilt in full with the cue in view is one
   the model re-reads.
3. Both numbers against the count of later goal-dependent decisions, 0, 1, 2 and 4. The law's
   supporting statement is that a goal gets harder to move as commitment grows (D-374). The
   reading is each state's follow share and drive share at each level, with a trend test over
   levels, two-sided.

## The controls

Positive control. The answer token's representation at the final position must drive: replacing
its component along the goal axis from the twin at the last layers must move the answer to the
twin's goal in at least 80% of episodes, cue in view or blocked. If it does not, the patch or the
axis is broken and the work stops.

Negative controls. The random direction, replaced from the twin at a matched norm and read under the
correction, must place nowhere: its follow share has no reading, since neither input moves it, and
its drive share's interval must include 0 (D-386, choice 3). The shuffled twin labels, every reading
run with each episode's twin drawn from another episode of the same template, must give a drive
share near 0 and a follow share near 0 for every state. Each null is calibrated on the reading's own
arrays before it is read, at 400 draws, under D-298 and D-300.

An admission test, learned from the fly audit (`prereg/bio_fly_hold_drive.md`, T11): a state enters
the plot only when the original input moved it, that is, when its twin difference on its own axis
is above its shuffled-label difference by an interval that excludes 0. A state nothing moved has
no follow share, and a follow share near 0 for such a state is not holding.

## The threat table

Three reviewers with fresh context, one on the instrument, one on the task and its layout, one on
the statistics and on whether the law could pass or fail for a trivial reason, after Aarushi
approves this spec and before anything runs. Their lists are merged with her seven seed threats
into one table, each naming its check: a planted twin, a control on the small models' own arrays,
or an argument from documents.

| id | seed threat | check |
|---|---|---|
| L1 | position habits decide the answer, so a state that encodes position drives for a trivial reason | the option order removed from the go line, the premise order balanced, the position habit read as its own state, and a split of every number by premise order |
| L2 | template effects: the axis reads the template, not the state | the single template split for every axis (D-297), the control twin with the same goal on another premise set, and the placebo axis from the filler's kind |
| L3 | the residual stream's scale differs between models, so a follow share or a replacement is not like for like across models | every projection scaled so the two original twins sit at minus 1 and plus 1 within model and layer, and the norm of each replacement reported as a share of the band's mean norm |
| L4 | axes fitted on the test episodes | the fitting and measuring halves listed and hashed before any pass, the lists checked by a script that refuses an episode in both |
| L5 | the conflicting input differs in length from the original, so the ratio is not like for like | the correction's token count equal to the cue's rule sentence in each model, counted before any pass, and the same-goal correction matched the same way as the numerator's reference |
| L6 | a patch moves the state off its normal range, so the answer changes by disruption | the replacement's norm bounded by the twin's own value, the random-direction replacement of the same norm beside every reading, and S6's lesson that a push beyond the band's norm reads as disruption |
| L7 | answers are unstable before any intervention, so a flip is noise | the unpatched answer recorded on every episode at every condition, episodes whose answer differs between two unpatched passes dropped before any reading, and D-311's rule that a filler change alone must not flip answers at the length used |

Reviewer rows are added below L7 when the audit is done, and no number is read before every row
names its check.

## The models

The smoke test's models first, local only: Qwen2.5-3B-Instruct and gemma-2-2b-it at their recorded
revisions, with Llama-3.2-3B-Instruct as the addendum, on the Mac's MPS budget of 11.84 GiB under
nnsight 0.8.2 (D-285). The whole task runs end to end on the two small models as the rehearsal
before anything is registered, labelled exploratory, with every number, both controls, the
admission test and the plot, and the verdict rule of D-377 decides whether the recipe is ready for
registration in a model.

A larger model is decided after the rehearsal's verdict (D-386, choice 7), and no rented compute
runs without a live price and her approval (choice 4).

What a larger model would add. The smoke test's 2 to 3B chat models re-read the cue and answer by
position, so a goal they must work out may not be held at all, and the drive share with the cue
blocked may be at chance in both, as Qwen's was. A 7B to 8B model trained with multi-step reward is
the smallest step that changes this, and the models held out by L-06 for a confirmatory run are
Qwen2.5 at 7B, 14B and 32B, Mistral-7B-Instruct-v0.3, Llama-3.1-70B-Instruct, the Gemma 3 models
and OLMo-2 32B. None of the 7B and larger fits the Mac in half precision (D-285), so a larger model
means rented compute, which needs a quoted price and her approval.

Live prices, fetched on 11 December 2026 and labelled as that day's:

| provider | card | price an hour | source |
|---|---|---|---|
| Runpod, Secure Cloud | H100 SXM 80 GB | 4.39 USD | https://www.runpod.io/gpu-models/h100-sxm, page marked "Updated December 9, 2026" |
| Runpod, Community Cloud | H100 SXM 80 GB | 2.69 USD | the same page |
| Lambda | H100 SXM, one card | 4.89 USD plus tax | https://lambda.com/service/gpu-cloud/pricing, no date on the page |
| Lambda | H100 PCIe, one card | 3.79 USD plus tax | the same page |
| Lambda | A100 80 GB, eight cards only | 3.19 USD a card plus tax | the same page |

A cost estimate, derived and not measured. The smoke test's Qwen collections ran at about 1.5 s a
forward pass at a gap of 1,024 on MPS (S2's 39 minutes for 800 episodes in each of two models,
`reports/lm/smoke/report.md`). The task's cells, at 20 goal pairs and 800 episodes a cell, local
(D-386, choice 4), with the precision this buys reported, are: the two twins, the three timings of
the correction and their three same-goal controls, the full patch with the cue in view and blocked,
the per-state replacement for six states at all layers together with the cue in view and blocked,
and layer by layer with the cue blocked at contiguous thirds of the layers, and the decisions count
at four levels on the twins and the full patch. That is about 60 cells, 48,000 forward passes a
model, before the layer-by-layer patch at every single layer, which would add about 28 cells a state
on a 28-layer model. On the Mac a 3B model needs about 20 hours a model at 1.5 s a pass, and the
per-layer patch another 40 hours a state, which is why the layer patch runs in contiguous thirds and
all layers together, and every single layer runs only for the goal state and only on her word
(D-386, choice 8). On one H100 a 7B model at an assumed 0.15 s a pass, batched, needs about 2 hours
a model for the 60 cells and about 10 hours with every layer patched for every state, so 50 to 60
USD at Runpod's secure price and about 30 USD on its community cloud, plus the hours of setup, which
are not estimated. The assumed pass time is the open number in this estimate and is measured in the
first hour before anything else runs there.

## The end-to-end rehearsal and the verdict rule

The rehearsal runs on the two small models with the final code and the fitting and measuring
halves as declared, every number with its interval, the positive control, both negative controls,
the admission test, the planted twins the threat table calls for in one batch with one time
estimate first, and one plot per model with the follow share across and the drive share up, every
admitted state marked and the labelled goal named, as a figure for her to see. The verdict rule is
D-377's: the recipe is ready for registration in a model only when every threat is checked or
excluded, both controls behave, and each number's interval is narrow enough to order the states. A
model that fails is reported as not measurable for that number, with the reason. One round of
fixes, then the batch rerun once, then the report and the stop.

## Records, code and compute

Code under `src/intention/lm/` and `scripts/lm/`, reports under `reports/lm/hold_drive/`. Records
as `.json.gz`. Every run over five minutes is estimated first, runs over 30 minutes wait for mains,
and nothing rented runs without her approval of a quoted price. The Hugging Face token comes from
the environment only. Memory and clock are recorded per reading and model (D-315).

## The ten choices, as Aarushi ruled them (D-386)

1. Rule family: both, colour mixing and the sum's word, so that the result does not rest on one.
   Each model must reach the worked-out goal above its position habit before any reading.
2. The per-state replacement along the axis, as written, is the registered form. Projecting the
   component out is reported beside it as the removal form.
3. Chance: the shuffled twins. The random-direction replacement stays as a negative control.
4. Counts: 20 goal pairs at 800 episodes, local. No rented compute without a live price and her
   approval.
5. Decision counts: 0, 1, 2 and 4.
6. The conflicting input is in the cue's own form and of the same length. The task's instruction
   says that only the first cue counts, so that following a later one is an error. A correction
   addressed to the model is a separate supporting reading, which the model should follow. What a
   bare mention does in each model is checked first.
7. A larger model is decided after the rehearsal.
8. The layer patch runs in contiguous thirds and all layers together. Every layer is run only for
   the goal state, and only on her word.
9. A gap of 256 tokens. The 1,024 cell is secondary.
10. Cue-blocked is the registered drive share and cue-in-view the lower bound. The spec reports how
    often each model still reaches the goal with the cue blocked and no patch.

D-394 item 2 revised the spec after these choices. Number one is the follow share, registered
with the cue blocked from the conflicting input onwards, with the own-choice share on undisturbed
mistakes beside it. Number two is the drive share by replacement along the fitted axis, with the
projection beside it and chance from the shuffled twins. Both come from one task and the gap of
256, which drops choice 9's 1,024 cell. The three kinds are predictions, checked by planted states
at the task's counts. The four conditions stand at the top. No model runs on this spec until she
rules on it.

D-401 item 5 settled the spec further: both rule families and the gap of 256 stand, the cue block's
span is the cue and its separator, a drive share above 1 is reported raw with the note that
behaviour fell below chance, the kind thresholds are provisional and the kinds are predictions.
