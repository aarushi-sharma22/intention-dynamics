# The common frame, filled per dataset, 14 December 2026

Written under ruling D-423 item 3, for a reader who cannot open the project's repository. It is
description only. Nothing was fitted to fill a cell, and no data file was opened to write it. The
datasets are those of the census written the same day (docs/census.md). Decisions are cited by their
number in the project's decision ledger. On 17 December, under Aarushi's request for D-457, the word
goal was replaced by persistent state or held heading, and two sections were added, the wait and the
stable set, and the systems and their axes. No filled value changed.

## The frame, restated

Each dataset is described by five objects, defined in the direction document of 14 December 2026,
section 3.

1. The task and its options: what the subject must do after the wait, and the alternatives it
   chooses among, with their count.
2. The plan coordinate x(t): one number read from the recording at each moment of the wait that says
   which option the subject is headed for.
3. The scale: the unit that turns a distance along the coordinate into a number comparable across
   datasets.
4. The read-out: the step that turns the coordinate's value at the end of the wait into the
   behaviour the task scores.
5. The interventions: a push moves the coordinate during the wait without removing what holds it,
   and a removal silences or blocks what holds it.

The units, from section 4 of the same document:

1. Distance in noise units, d prime: the gap between the option states over the trial-to-trial
   spread along the coordinate, the spread estimated on the read half only.
2. Option spacing, a second and descriptive unit: the coordinate rescaled so the two options' states
   at the end of the wait sit at -1 and +1.
3. Time as two ratios: return time over the wait's length, and return time over the system's own
   fitted time constant. The return time is read on pushed or silenced trials, as the time from the
   disturbance's end until the coordinate's mean is back half the way to where undisturbed trials
   sit. The fitted time constant is one over the size of the fitted drift's slope at the stable set,
   from undisturbed trials. Both readings are Claude's and await Aarushi's approval.
4. A flag per dataset saying whether trials need time warping before fitting.

Under D-425 each dataset gains two lines. One, under the plan coordinate, says whether rule 3 of the
direction document is met: the coordinate's value at the end of the wait predicts the behaviour on
held-out trials above chance. It is taken from the ledger only, and nothing was fitted to answer it.
The other says which of the four questions of the law the dataset can reach: whether there is a
stable set in the wait (row 1), whether the set's points match the task's alternatives (row 2),
whether the end position sets the action (row 3), and whether the set drives the behaviour (row 4).
Rows 2 and 3 need rule 3 met. Row 1 needs the twins to pass at the dataset's size, and the bars have
not run.

The read half is the data already read under earlier decisions. Held-out, reserved and locked data
never enter the frame, and a spread is never estimated on them.

## The wait and the stable set

Added on 17 December 2026 under Aarushi's request for D-457. The same wording, with its sources, is
in section 2 of the direction document.

1. A wait is the run of a system's own state updates between the last step at which the instruction
   is present as input and the step at which the response is read. Its length is counted in steps.
   All quantities of the law are measured in steps over the wait and in noise units.
2. A stable set is a set of states that nearby states return to within the wait, under the system's
   own sequence of updates, with the instruction absent. This is the finite-time form. It does not
   require the same map at every step.
3. The iterated-map case, where one map is applied at every step, is the special case in which the
   stable set is an attractor in the strict sense. It carries one extra prediction: no ceiling on
   how long the state can be held. A finite chain of different maps carries the opposite prediction:
   holding fails once the wait exceeds the chain.
4. The object is a persistent state. It is called a goal only where its position at the end of the
   wait sets the response, which is earned at tier 3 by behaviour.

The four tiers are these: a persistent state exists, it sits in a stable set, its position sets the
response, and removing it costs the response. Tier 2 is row 1 of the question table below, tier 3 is
rows 2 and 3, and tier 4 is row 4. Tier 1 comes before that table and has no row in it.

## The systems and the axes along which they update

Added on 17 December 2026 under the same request. A system can have a wait only along an axis on
which it updates its own state. Each row is one such axis. The numbers in brackets point to the
notes below.

| system and axis | name in machine learning, and in the brain [11] | own updates | length variable | instruction absent | push tool | removal tool | iterated map or finite chain |
|---|---|---|---|---|---|---|---|
| Mouse, monkey, fish, fly: time [1] | in the brain, the delay-period hold | milliseconds of recurrent activity | yes, by task | by design in the instructed tasks [2] | light or stimulation | light that silences | treated as an iterated map with input [3] |
| Human: time [4] | in the brain, the delay-period hold | milliseconds of recurrent activity | yes, by task | by design | none in hand, records only [5] | none in hand, records only [5] | treated as an iterated map with input [3] |
| Transformer, across input tokens [6] | none, since there is no wait | none, so there is no wait | does not apply | does not apply | does not apply | does not apply | neither |
| Transformer, across depth at one position [7] | refinement across layers. In the brain, recurrent refinement within one stimulus | the layers of the band, from the first coherent content of the lens to the start of the motor regime | no, fixed by the model | only if the cue is blocked | a vector added to the residual stream | projection | finite chain |
| Transformer, across generated tokens [8] | autoregressive generation. In the brain, the delay-period hold | the model's own outputs, fed back | yes | if the cue is blocked and the answer masked from the words | a vector added to the residual stream | projection | iterated map |
| Recurrent-depth transformer, across iterations [9] | looping, or recurrent depth. In the brain, the delay-period hold | one block applied again and again | yes, at test time | if the cue is blocked | a vector added to the state | projection | iterated map |
| Mamba-1.4B, across tokens [10] | the hidden state of a state space model. In the brain, the delay-period hold | one token at a time through a recurrent state | yes | by construction | a vector added to the state | projection | iterated map |

Notes:

1. The census holds mouse, fly and monkey datasets. It holds no fish dataset, so nothing in this
   project supports the word fish yet.
2. In the mouse and monkey tasks the cue is over before the wait starts. The flies are different.
   In Kim 2019 and Mussells Pires 2024 they fly or walk in closed loop with a scene or a bar in
   view, and in the compass that input is always on. Only a dark stretch, as in Kim 2017's
   bump-shifting trials, has no such input.
3. Khona and Fiete 2022 (doi 10.1038/s41583-022-00642-0) allow this where the input does not change
   in time and does not favour one state of the set over another. They then call the dynamics
   effectively autonomous. Inputs that do favour a state have to be ruled out task by task.
4. The records are Kaminski et al. 2017 (doi 10.1038/nn.4509, with a published correction, doi
   10.1038/nn0817-1189d), Wolff et al. 2017 (doi 10.1038/nn.4546), Barbosa et al. 2020 (doi
   10.1038/s41593-020-0644-4) and Daume et al. 2025 (doi 10.1101/2025.08.20.671301, a preprint). No
   data are in hand. The census has the row.
5. The records do hold interventions. Daume and colleagues stimulated the hippocampus in the wait,
   for 2 s at 50 Hz. Answers became slower and less accurate, and the activity moved away from its
   attractor. That works as a removal and not as a push of known size. Wolff and colleagues flashed
   a neutral picture in the wait to read the hidden state, and Barbosa and colleagues gave magnetic
   pulses between trials. None is in this project's hands.
6. A token that has been read is not updated again by the model. It is stored, and later tokens can
   look back at it. Under D-458 item 6 the row is recorded model by model. In Gemma 2 2B and Llama
   3.2 3B it is retrieval, not holding. In Qwen2.5-3B holding is not shown. The evidence is not the
   same for the three. Gemma has the filler
   audit, the gap sweep and the rhyme test. Llama has the rhyme test alone. Qwen has the filler
   audit alone, which shows that the cue does not reach the answer through the gap and does not by
   itself show retrieval. The rehearsal is the one result on the other side: with the whole
   instruction and its separator blocked after a gap of 256 tokens, Gemma answered correctly 6.5
   points above chance (4.8 to 8.2) and Qwen 1.4 points (0.2 to 2.5).
7. The lens is the average Jacobian of the final layer's residual stream, at the current and all
   later positions, with respect to layer l's residual stream at the current position (Gurnee et al.
   2026, arXiv 2607.15495). In their models the band runs from about 38 to about 92 in a hundred of
   the depth. After it comes the motor regime, where the lens shows the next word and no longer an
   intermediate result. Their models were Claude Sonnet 4.5, Haiku 4.5, Opus 4.5 and Opus 4.6, and
   they give no numerical rule for either edge. The edges have to be found for each open model by a
   rule written before any run. The cue also has to be blocked at the slot's own layers, since each
   layer can look back at the instruction.
8. The map is the same at every token, but the state is not of fixed size. It is the growing record
   of all earlier tokens, and an earlier token can be read again. The strict iterated map needs a
   limit on how far back each token can look. Where the model chooses the word itself, nothing is
   blocked and both words stay in the prompt. The instruction is then not absent, and the choice
   could be made afresh at the end. Part 2 of the specification adds an arm with the prompt hidden
   for this reason.
9. Geiping et al. 2025, arXiv 2502.05171, 3.5 billion parameters. The weights are public, under
   Apache 2.0, at huggingface.co/tomg-group-umd/huginn-0125. The embedded input enters the block
   again at every iteration. At a cue token the instruction is therefore present at every step, and
   it is absent only at a later position whose own input has been kept from reading the cue.
10. Instruction absent by construction means that the model has no attention and cannot look back.
    Given the token, the update of one layer's state is linear in that state. In one layer a push
    therefore fades by the same share whatever its size, and by the same share as the gap between
    the alternatives. With the same words fed in, the stack can keep two alternatives apart by
    fading slowly, and not by pulling the state back to one of two points. This is read from the
    model's code and was checked on a tiny copy with random weights. Part 3 of the specification
    says what it leaves to test.
11. Added on 20 December 2026 under D-494 item 6. The first column keeps the frame's own name. For
    depth, Raugel et al. 2025 (arXiv 2512.01591) and Goldstein et al. 2025 (doi
    10.1038/s41467-025-65518-0) find that the order of a language model's layers follows the order
    in time of the brain's responses to language. Neither tests a hold over a delay, so the
    counterpart given for the token and loop axes is this project's own reading.

The runs proposed on the last four axes are in `docs/lm/2026-12-17_wait_axes_spec.md`. They are
Parts 1 to 4, and a Part 5 that repeats Parts 1 and 2 on a model trained to hold. None has started.

## Mouse datasets

All seven mouse sets share one task form. A cue tells the mouse which of two lick directions will be
rewarded, a delay follows, and after a go cue the mouse licks left or right. There are 2 options.
The read-out is the first lick after the go cue. The frame's question is whether the side of the
coordinate at the go cue predicts that lick.

The project reads the mouse coordinate one way in four of the sets. A coding direction is the mean
firing rate on lick-right trials less that on lick-left trials over the delay's last 0.6 s. Its
training trials are half of the correct undisturbed trials, drawn equal by side, with a seed fixed
by the dataset and session. The projection on it is rescaled so the training trials' mean over the
delay's last 100 ms sits at +1 on right trials and -1 on left, which is the option spacing unit. A
decode then reads each trial's position in 50 ms bins from each unit's tuning, by maximum likelihood
on a grid. Each trial is cut a fixed span back from its go cue. A session keeps one delay length and
the trials with at least 40 units recording.

In option spacing the gap between the two options is 2, so d prime is 2 over the spread. The spread
would be estimated as D-197 did on Chen 2021: the across-trial standard deviation of decoded
positions in each 50 ms bin, per instructed side, on the read half's undisturbed trials not used to
train the direction, pooled over sessions.

### Inagaki 2019

Status: held and partly locked.

1. Task and options. Delayed response, 2 options, lick left or lick right. A fixed-delay set of 20
   sessions and a random-delay set of 34.
2. Plan coordinate. The shared reading, with trials cut 3.15 s back from the go cue, 1.15 s of
   sample and 2.0 s of delay, on the left ALM units. 21 sessions reach the reading's floors. Rule 3:
   met. On undisturbed trials where the instruction and the lick disagree, the end-of-wait state
   sides with the lick, 2 of 2 ALM states high, on an axis fitted on other trials, under the hit
   rule of D-392 (D-390, exploratory under D-391 item 6).
3. Scale. d prime as above. The read half's spread is estimated on undisturbed trials not used for
   training.
4. Read-out. The first lick after the go cue.
5. Interventions. Removal: both ALM silenced, 8 spots, 40 Hz, 0.6 s at full power and a 0.4 s ramp,
   from the delay start or 1.0 s later, at 0.1, 0.2 or 0.3 mW by label. The drive protocol counts it
   as a lower bound, since activity is not fully removed at these powers. Push: none.

Rows of the question table it can reach (D-425): not 1, since its fluctuations fail the recovery bar
at its size and its light is a removal and not a push (D-441). 2, since its two options are the two
licks. 3, since the lick is the read-out and rule 3 is met. 4, as a lower bound, since its removal
is partial.

Reading and units:

- The read half is every undisturbed trial and the fit half of the phase 1 list. The score-half
  outcomes already read by D-131 and the drive score are outcomes only, and their positions are not
  used for a spread.
- Return time: the time after the light ends until the coordinate is back half the way to
  undisturbed trials. The paper reports that activity "snaps to one of the two discrete endpoints"
  after the light. The wait is 2.0 s in the fixed set. The fitted time constant would come from
  undisturbed fixed-delay trials.
- Clock: the go cue in the fixed-delay set, where the delay start sits 2.000 s before it on every
  trial, so both clocks agree. The delay start in the random-delay set, since the light is timed
  from it and the go cue falls 0.3 to 5 s later.
- Time warping: not needed in the fixed-delay set. The random-delay set varies by design, 13 values
  from 0.3 to 5 s. Its trials would be grouped by delay, as D-197 and D-198 did, or warped. The flag
  is yes for the random-delay set if its trials are fitted together.

### Chen 2021, listed in the ruling as Chen 2024

Status: held and partly locked.

1. Task and options. Pole location discrimination with a delay, 2 options. Standard and reversed
   mappings between pole and lick.
2. Plan coordinate. The shared reading, with trials cut 3.0 s back from the go cue, 1.3 s of sample
   and 1.7 s of delay, on units of both sides together, a median of 127 units recording a trial.
   Rule 3: met, by the same reading as Inagaki 2019, 9 of 11 ALM states high and 2 undecided, on an
   axis fitted on other trials, under the hit rule of D-392 (D-390, exploratory under D-391 item 6).
3. Scale. d prime as above. In the reversed mappings the options are the instructed licks, not the
   pole positions.
4. Read-out. The first lick after the go cue.
5. Interventions. Removal: one side, one spot at 40 Hz and 1.5 mW average, a lower bound, or both
   sides with light stepped through sites, a full removal. From the delay start for 0.8 s with a 200
   ms ramp. Push: none.

Rows of the question table it can reach (D-425): 1, from fluctuations only, if the twins pass at its
size. 2 and 3, as for Inagaki 2019. 4, from the both-sides silencing, a full removal, on the
score-half outcomes already read.

Reading and units:

- The read half is every undisturbed trial and every recording (D-396). Its spread was already
  estimated by D-197, and grows 0.737 per s on lick-left trials and 0.700 on lick-right over 58
  sessions (D-198). The fit half's silenced trials stay closed (D-391).
- Return time: the time after the light ends until the coordinate is back half the way to
  undisturbed trials. The wait is 1.7 s. The fitted time constant would come from undisturbed
  trials.
- Clock: the go cue. The delay is a fixed 1.7 s and the light starts at the delay start, so the two
  clocks agree.
- Time warping: not needed. The delay is 1.7 s in all 135 sessions.

### DANDI 000363, the data of Chen et al. 2024

Status: held and partly locked.

1. Task and options. Auditory delayed response, 2 options, a 3 or 12 kHz tone.
2. Plan coordinate. The shared reading, with trials cut 1.85 s back from the go cue, 0.65 s of
   sample and 1.2 s of delay, on the ALM units of both sides. Many sessions sit near the 40-unit
   floor, a median of 47 ALM units a session in the early-light set. Rule 3: met on the fit half, by
   the same reading, 4 of 6 ALM states high and 2 undecided, on an axis fitted on other trials,
   under the hit rule of D-392 (D-390, exploratory under D-391 item 6).
3. Scale. d prime as above, on the fit half only.
4. Read-out. The first lick after the go cue.
5. Interventions. Removal, late light: the delay's last 0.5 s, 5 mW a side at 40 Hz by the paper.
   Removal, early light: 0.5 s from the delay start, values set by the ingest code and not described
   in the paper, not read further until its condition is known (D-401). One mouse without opsin
   serves as a sham. Push: none.

Rows of the question table it can reach (D-425): 1, from fluctuations only, if the twins pass at its
size. 2 and 3, as for Inagaki 2019, on the fit half. 4, from the late light, a full removal, on the
outcomes already read. The early light is not read further.

Reading and units:

- The read half is the fit half of the D-204 list, 47,506 trials, of which 38,367 are undisturbed.
  The spread would be estimated on its undisturbed trials not used for training. The score half's
  38,035 undisturbed trials stay out, as measurement M5's declared trials.
- Return time: cannot be filled for the late light, since the light runs to the go cue and leaves no
  wait after it. For the early light it would be the time after the light, but that condition is not
  read further. The wait is 1.2 s.
- Clock: the go cue. The delay is a fixed 1.2 s, and each light condition is defined by its time
  before the go cue.
- Time warping: not needed. An early lick replays the presample, sample and delay, so cutting back
  from the go cue reads the last delay.

### Li 2016

Status: held and partly locked.

1. Task and options. Pole location discrimination with a delay, 2 options.
2. Plan coordinate. Not read. No decision has decoded a Li 2016 position. The shared reading would
   apply, but a median of 14 units recording a trial sits below its 40-unit floor in most sessions,
   so on single trials the coordinate cannot be filled in most sessions. Rule 3: not yet shown. No
   position has been read, and its one own-choice reading stays in a disclosure only (D-389 item 1).
3. Scale. Cannot be filled, since no position has been read and the spread needs positions.
4. Read-out. The first lick after the go cue.
5. Interventions. Removal: one or both ALM, 0.5 s and 0.8 s light in the deposit. Push: the paper's
   photoactivation, 20 Hz at 0.53 mW, whose presence in the deposit cannot be filled.

Rows of the question table it can reach (D-425): none now. Its coordinate cannot be read in most
sessions, so rows 1 to 3 cannot start. Its removal's outcomes are locked, so row 4 waits for the
word score.

Reading and units:

- The read half is the undisturbed trials, read once for outcomes. The silenced outcomes are locked.
- Return time: cannot be filled, since the silenced trials are locked and no position is read. The
  wait is 1.3 s or 1.7 s by session.
- Clock: the go cue. Each session keeps one delay, and the light starts at the delay start.
- Time warping: not needed within a session. Across sessions the delay is 1.3 s in 20 and 1.7 s in
  70, so pooling them would need groups by delay or warping. The flag is yes for pooled fits.

### Finkelstein 2021

Status: held and partly locked.

1. Task and options. A light on vibrissal somatosensory cortex during the sample instructs a right
   lick, no light a left lick, 2 options.
2. Plan coordinate. The shared reading, with trials cut 2.85 s back from the go cue, 0.85 s from the
   sample's start and 2.0 s of delay, on ALM units. Only plain lick-left and lick-right trials
   enter, since every other trial type is blinded at load. Rule 3: not yet shown. The own-choice
   reading was undecided in both ALM states (D-390). D-196 found 57.2% of plain incorrect trials
   ending on the lick's side, with no interval in the ledger.
3. Scale. d prime as above.
4. Read-out. The first lick after the go cue.
5. Interventions. Push: distractor light pulses on the somatosensory cortex at fixed times before
   the go cue, 0.4 s each, full at 2.25 or 3 mW and weak at 0.4 to 1.125 mW. Removal: none.

Rows of the question table it can reach (D-425): 1, with a push, the distractors, if the twins pass
at its size. 2 and 3 wait on rule 3. Not 4, since it has no removal. While it has no licence it
enters no measurement.

Reading and units:

- The read half is the plain trials and the fit half of the D-188 distractor list, 10,955 trials in
  72 sessions. The spread would be estimated on plain trials not used for training. The score half
  stays unseen, and the set stays out of any measurement for want of a licence.
- Return time: the time after a distractor ends until the coordinate is back half the way to
  undisturbed trials. Distractors moved both sides toward the middle by 0.13 to 0.80, on the scale
where the options sit at -1 and +1 (D-218). The wait is 2.0 s.
- Clock: the go cue. The deposit times distractors by their onset before it, and early licks restart
  the delay.
- Time warping: not needed on the trials kept, which hold the 2 s delay within 0.01 s. Trials
  outside that are dropped, not warped.

### Guo 2017

Status: not downloaded, one session file on disk.

1. Task and options. Tactile delayed response with a pole, 2 options.
2. Plan coordinate. Not read. No decision has decoded a Guo 2017 position, and nothing more is read
   under D-320. The one file held has a median of 33 ALM units a trial, below the shared reading's
   floor. Rule 3: not yet shown. No position has been read.
3. Scale. Cannot be filled, since no position has been read.
4. Read-out. The first lick after the go cue.
5. Interventions. Removal of input to ALM: thalamic light, 10 mW, over the whole delay. Removal of
   ALM itself, 1.5 or 0.75 mW at 40 Hz for 1.3 s, with the thalamus or nigra recorded. Push: none.

Rows of the question table it can reach (D-425): none now. No coordinate has been read, one file is
held, and its 17 mice are locked. Its design holds removals for row 4.

Reading and units:

- The read half is the one session file, read in full for counts and the light's timing. The 17 mice
  of the prediction reserve are locked.
- Return time: cannot be filled for the thalamic light, which ends at the go cue and leaves no wait
  after it. The wait is 1.2 or 1.3 s.
- Clock: the go cue, since the thalamic light ends there and the delay is fixed within a session.
- Time warping: not needed within a session. Across sessions the delay is 1.2 or 1.3 s with no
  statement of which, so pooling would need groups or warping.

### Daie 2021

Status: held and partly locked.

1. Task and options. Auditory delayed response, 2 options.
2. Plan coordinate. D-265's axis, per session, from control trials alone: the difference of the two
   sides' mean fluorescence over the delay's last 600 ms, with cells within 30 micrometres of a
   stimulation target left out. Training means sit at -1 for lick-left and +1 for lick-right. Rule
   3: not yet shown. D-265 read the instructed side at the go cue on held-out trials, 0.574 (0.567
   to 0.593), which is the instruction and not the behaviour.
3. Scale. d prime as above, on control trials.
4. Read-out. The first lick after the lickports arrive.
5. Interventions. Push: two-photon stimulation of groups of about 8 neurons, 320 ms, at fixed times
   after the delay start. Removal: none.

Rows of the question table it can reach (D-425): not 1, since the return after its push could not be
read (D-441). 2 and 3 wait on rule 3. Not 4, since it has no removal.

Reading and units:

- The read half is 82 of 84 sessions (D-265). Two sessions sit in the unseen-trials reserve. D-265
  set the spread as the control trials' spread of positions at each frame, per side.
- Return time: the time after a stimulation ends until the coordinate is back half the way to
  control trials. D-265 could not read it. Every pushed landing already sat within one read sigma
  of a resting mean at its first clean frame. The 0.06 s (-0.48 to 0.59) in D-265's table is when
  control trials reach half the gap, counted from the delay start, and is not a return time. The
  wait is 3 s.
- Clock: the delay start. Push onsets are fixed times after it, and the lickports come 3 s after it.
- Time warping: not needed, since the delay is fixed. The frame step differs between sessions, 33.3
  to 45.2 ms, so times are taken in seconds.

## Fly datasets

The fly's plan coordinate is an angle on a ring, not a position between two options. Its distance
unit is the angle from the reference, the held heading or a lit site, divided by the trial-to-trial
spread of the angle about that reference. Where a dataset has no discrete options, option spacing is
replaced by the angle the task sets, a push's size or the gap between two lit sites, and that
replacement is said in the row.

Along the ring itself, a push is not expected to be undone if the compass is a ring of stable
states. The return that marks a stable set is then read across the ring, in the bump's amplitude,
not along it (direction document, section 5).

### Kim 2017, fly compass cells under light pushes

Status: held and partly locked.

1. Task and options. No instructed task. The fly is held in darkness, or before a bar or a scene,
   while a light at one site pushes the compass bump. There are no discrete options. The state is an
   angle on a ring of 16 wedges, and 4 to 9 sites are lit per protocol.
2. Plan coordinate. The compass bump's phase, from the population vector over the 16 regions of
   interest, read on raw fluorescence, relative to the lit site or to the bump's place before the
   light. No goal cell is recorded, so the coordinate is the fly's heading estimate, and no response
   is tied to it. Rule 3: not yet shown. No behaviour is scored against the bump outside the locked
   behaviour subset.
3. Scale. The phase's distance from the site in degrees, over the spread of the phase across trials
   at a fixed time after the light. Option spacing is replaced by the push's size, the angle from
   the bump's place before the light to the site.
4. Read-out. The fly's turning in flight, recorded only in the behaviour subset of 10 flies (the
   paper's Fig. S2E), which is locked under D-279. No other protocol scores behaviour against the
   bump.
5. Interventions. Push: a CsChrimson light on the compass cells at one site, 0.99 s in the
   bump-shifting protocol, and paired reference and second lights in the power protocols. Visual
   push: bar jumps of 60 to 150 degrees in the visual-shifting set, which is locked for measurement
   M1. Removal: none. Flies without CsChrimson serve as a sham.

Rows of the question table it can reach (D-425): 1, with a push, the light at a site, read along the
ring and across it in the amplitude, if the twins pass at its size. Not 2, since it has no options
to match. Not 3, since its read-out sits in the locked subset. Not 4, since it has no removal.

Reading and units:

- The coordinate is read volume by volume by the population vector, as the scout of D-273 read it,
  with the amplitude floor taken from permuted regions.
- The read half is the 54 sessions read under D-273. The spread would be the standard deviation of
  the phase about the site across trials of one fly at a fixed time after the light, pooled over
  flies, with D-273's read noise and drift beside it.
- Return time. Along the ring the bump is expected to stay where the light left it, so a return
  along the ring is not expected. The return across the ring would be the bump amplitude's recovery
  after the light. The wait is the dark period after the light, 4.4 to 4.6 s in bump shifting. The
  fitted time constant would come from the drift fitted on undisturbed dark stretches.
- Clock: the light's end, since the push is the defined event and the dark wait starts at a known
  frame.
- Time warping: not needed. Trials have a fixed length within each protocol, 6.5 s, 8.5 s, 9 s or 90
  s. The volume period differs between protocols, 0.070 to 0.133 s, so times are taken in seconds.

### Kim 2019, fly compass cells after a training light

Status: held and partly locked.

1. Task and options. Tethered flight in closed loop before a visual scene. A training light ties the
   compass bump to the scene at a new offset. The offset is an angle, and the training offsets are
   90 or 270 degrees.
2. Plan coordinate. The compass phase less the scene's angle, the offset, read on frames when the
   fly flies, with the first 15 s of each trial left out. Rule 3: not yet shown. No task scores
   behaviour against the offset.
3. Scale. The offset's distance from the trained offset in degrees, over the spread of the offset
   across trials after training. Option spacing is replaced by the training offset's size, 90 or 270
   degrees.
4. Read-out. Cannot be filled. The fly's flight heading is recorded, but no task scores it against
   the offset.
5. Interventions. Push: the CsChrimson training light, 300 s at an offset, and single positions lit
   for 2 to 2.5 s. D-378 ruled that a direct push on the recorded cells gives no hold share.
   Removal: none. Control groups without CsChrimson and with light in darkness.

Rows of the question table it can reach (D-425): 1, with a push, the training light, if the twins
pass at its size. Not 2 or 3,
since it has no options to match and no scored read-out. Not 4, since it has no removal.

Reading and units:

- The coordinate is read as the scout of D-274 read it, on flying frames only.
- The read half is the 104 sessions read under D-274. The two OFFSET10 groups are locked for
  measurement M3, and two further groups are counted in the measurement set and unread. The spread
  would be the offset's standard deviation across trials after training, fly by fly, with the
  per-trial read noise of 5.4 to 8.5 degrees beside it.
- Return time. The return would be the offset's drift back toward the old offset after training, at
  fixed times after it, 120 s and 195 s. The wait is the time after training. The fitted time
  constant would come from the drift of the offset across post-training trials.
- Clock: the end of training, since the kept offset is read at fixed times after it.
- Time warping: not needed. Training lasts 300 s and trials 60 s, both fixed.

### Mussells Pires 2024, fly goal cells and compass cells in menotaxis

Status: held.

1. Task and options. Menotaxis. The fly walks in closed loop with a bar and holds a heading of its
   own choosing in bouts. The held heading, which the paper calls the goal, is an angle, with no
   discrete options.
2. Plan coordinate. The goal cells' (FC2) bump phase, by population vector over the fan-shaped
   body's columns, less the held heading. The held heading is the bar's circular mean over the
   walking samples of the bout that ended before the moment. The compass cells' (EPG) phase, by the
   authors' Fourier phase, is read beside it in different flies. Rule 3: not yet shown. The goal
   cells' own-choice reading was undecided, and the fly's own-choice share on undisturbed moments
   was closed as not testable (D-389 item 7).
3. Scale. The phase's distance from the held heading in degrees, over the spread of the phase about
   it across stretches. Option spacing is replaced by the gap between the two lit sites, whose held
   headings differ by 166 degrees on average in the paper's Fig. 2.
4. Read-out. The fly's steering. It turns so the bar sits at its held heading, and a light on the
   goal cells at a site moves the heading it holds (the paper's Fig. 2c to g).
5. Interventions. Push: a CsChrimson light on the goal cells at 5 columns, 30.1 s at about 50 mW, 10
   lights per recording, 60 s apart. Visual push: bar jumps of 90 degrees either way for 1.99 s,
   which move the compass and the heading the fly faces but not the heading it holds. Removal: none
   in the files held.

Rows of the question table it can reach (D-425): 1, with two pushes, the goal-cell light and the bar
jumps, if the twins pass at its size. 2 and 3 wait on rule 3, though its held heading is defined
from the bout before, so row 2 has what it needs once rule 3 is met. Not 4, since the files hold no
removal.

Reading and units:

- The coordinate is read frame by frame at 5.03 Hz, the population vector for the goal cells (D-266)
  and the Fourier phase for the compass cells (D-267), moved into the held heading's frame.
- All 90 recordings are read, and none is reserved. The read half for the spread is the fit half
  already used, odd-numbered jumps and lights (D-381). The spread would be the phase's standard
  deviation about the held heading across stretches of one fly, pooled over flies, with D-266's read
  noise and drift beside it.
- Return time. After a goal-cell light the phase returned to the heading held before in 230 of 245
  classed lights (D-266), so a return time can be read on the lights. After a bar jump it is the
  heading's return toward the held heading. The wait is the 60 s between lights, or a bout, 21 to
  813 s. The fitted time constant would come from undisturbed closed-loop moments.
- Clock: the end of the light for its return, and the jump's onset for jumps, since each push is a
  defined event. Bout start for undisturbed stretches.
- Time warping: not needed for event windows, since lights last 30.1 s and jumps 1.99 s. Bouts vary
  in length, so warping would be needed only if bouts were aligned at both ends. Fits by frame need
  none.

### Green 2019, fly compass cells under bar jumps and silencing

Status: not available. Filled from the paper only.

1. Task and options. Closed-loop walking with a bar. The fly holds a heading and the bar jumps by 90
   or 180 degrees. The heading is an angle, with no discrete options.
2. Plan coordinate. The compass cells' phase over 18 glomeruli in the protocerebral bridge. No goal
   cell is recorded. The paper's stand-in for the held heading is the heading before a jump, the
   mean over the 10 s before it. Rule 3: not yet shown. Nothing is held.
3. Scale. The heading's distance from the pre-jump heading, over its spread across jumps. Option
   spacing is replaced by the jump's size.
4. Read-out. The fly's steering, turning to bring the bar back to the heading it held before the
   jump.
5. Interventions. Removal: shibire-ts in the compass cells at 30 to 34 degrees Celsius. Push: P2X2
   in the P-EN cells with ATP pulses of 20 to 50 ms on one or two glomeruli. Visual push: bar jumps.

Rows of the question table it can reach (D-425): none from data, since nothing is held. Its design
has a push, a read-out and a removal, so with data it could reach rows 1, 3 and 4.

Reading and units:

- The spread cannot be filled from data, since nothing is held. The paper reports group statistics
  only.
- Return time: the heading's return after a jump. The wait is the time after a jump, or 30 s of
  darkness after 3 minutes of closed loop. The fitted time constant cannot be filled without data.
- Clock: the jump's onset, or the ATP pulse, both fixed events.
- Time warping: not needed. Jumps and pulses are brief fixed events.

### Seelig 2015, fly compass cells in darkness and under cue shifts

Status: not available. Filled from the paper only.

1. Task and options. Closed-loop walking with one stripe, two stripes or a scene, and darkness, with
   cue shifts and gain changes. The bump's position over 16 wedges is an angle, with no discrete
   options.
2. Plan coordinate. The population vector of the 16 wedges. No heading to steer to is recorded, so
   the coordinate is the heading held in darkness. Rule 3: not yet shown. Nothing is held.
3. Scale. The bump's change in position over a standing epoch, over its spread across epochs. Option
   spacing is replaced by the cue shift, 60 or 120 degrees.
4. Read-out. Cannot be filled. No behaviour reads the held heading in this task.
5. Interventions. Push: cue shifts of 60 or 120 degrees, and gain changes from 0.4 to 1.6. Removal:
   none.

Rows of the question table it can reach (D-425): none from data, since nothing is held. Its design
could reach row 1 only, with a push.

Reading and units:

- The spread cannot be filled from data, since nothing is held. The paper's nearest figure is the
  bump's change over standing epochs, 0.017 plus or minus 0.76 radians (Fig. 4i).
- Return time: the bump's return after a cue shift is not the task's measure, and cannot be filled.
  The wait is a standing epoch in darkness, at least 2.35 s and 6.7 s on average.
- Clock: the start of a standing epoch, or the cue shift.
- Time warping: needed if standing epochs are aligned at both ends, since they vary in length. Cue
  shifts come at fixed times and need none.

### Dan 2024, fly compass cells in visual learning

Status: not downloaded.

1. Task and options. Flies learn a heading to hold under laser punishment in a visual arena, in
   naive, training and probe phases. The heading is an angle. The count of punished and safe zones
   cannot be filled, since the full text was not available.
2. Plan coordinate. The compass cells' population vector over 32 wedges. The held heading cannot be
   read, since the imaged flies were never trained. Rule 3: not yet shown. Nothing is held.
3. Scale. Cannot be filled for the held heading, for the same reason.
4. Read-out. The fly's flight heading relative to the punished zones, in behaviour flies only.
5. Interventions. Push: none on the imaged cells. Removal: Kir silencing of two cell types in
   behaviour flies only. Parameters cannot be filled.

Rows of the question table it can reach (D-425): none. Nothing is held, and the imaged flies learned
no heading to hold.

Reading and units: the spread, return time, wait and fitted time constant cannot be filled, since
nothing is held and phase lengths are not in the documents read. Clock: scene jump onset in the
imaging files, by the deposit's description. Time warping: cannot be filled.

## Monkey datasets

### Panichello 2024, macaque prefrontal cortex in a memory-guided saccade task

Status: not downloaded. Filled from the paper only.

1. Task and options. Memory-guided saccades. A cue flashes for 50 ms at one of 8 locations 45
   degrees apart, a delay of 1.4 to 1.6 s follows, and the monkey saccades to the remembered
   location.
2. Plan coordinate. The paper reads a classifier's confidence for the cued location against the
   opposite one. In this frame the coordinate would be the decoded cue angle on the ring of 8
   locations, from the session's population of about 329 units. Rule 3: not yet shown. Nothing is
   held, and the ledger records no reading.
3. Scale. The distance between neighbouring locations, over the spread of the decoded angle across
   trials of one location within a session. Option spacing is the 45 degrees between locations.
4. Read-out. The saccade to the remembered location, rewarded within 5 degrees of visual angle.
5. Interventions. None. Incorrect trials were rare and excluded.

Rows of the question table it can reach (D-425): none from data, since nothing is held. Its design
could reach row 1 from fluctuations only, and rows 2 and 3. Not 4, since it has no removal.

Reading and units:

- The spread cannot be filled from data, since nothing is held. The paper's own read is leave one
  trial out.
- Return time cannot be filled, since there is no push. The wait is 1.4 to 1.6 s. A fitted time
  constant would come from undisturbed trials.
- Clock: cue onset. The deposit aligns spikes to the cue, and the paper's delay window runs from 500
  to 1,400 ms after it.
- Time warping: not needed if the analysis stops at 1,400 ms, the earliest end of the delay. Needed
  only to align trials at the go cue, since the delay varies by 200 ms.

### CRCNS pfc-3, macaque prefrontal cortex before and after training

Status: not downloaded. Only the summary spreadsheet is held.

1. Task and options. Visual working memory, a spatial task and a feature task, recorded before and
   after training. A cue, a delay, then a second stimulus that matches it or not. Nine locations and
   eight shapes serve as cues.
2. Plan coordinate. Cannot be filled on single trials. One electrode was recorded per session, so no
   population read exists on a trial. Averages over neurons could give a coordinate on the mean, not
   on single trials. Rule 3: not yet shown. No single-trial coordinate exists.
3. Scale. Cannot be filled, since the trial-to-trial spread along a population coordinate needs
   simultaneous units.
4. Read-out. The monkey's match or non-match report. Its form is not in the documents read.
5. Interventions. None. The stages before and after training are a comparison, not a push.

Rows of the question table it can reach (D-425): none. No single-trial coordinate exists.

Reading and units: the spread, the return time and the fitted time constant cannot be filled for the
reasons above. The wait cannot be filled, since no source that names its origin states the delay.
Clock: cue onset. Time warping: cannot be filled without the delay length.

## The questions each dataset can reach (D-425)

| dataset | rule 3 | row 1, a stable set | row 2, the set matches the alternatives | row 3, the end sets the action | row 4, the set drives behaviour |
|---|---|---|---|---|---|
| Inagaki 2019 | met (D-390) | no, k cannot be read (D-441) | yes | yes | yes, as a lower bound |
| Chen 2021 | met (D-390) | if the twins pass, fluctuations only | yes | yes | yes |
| DANDI 000363 | met on the fit half (D-390) | if the twins pass, fluctuations only | yes | yes | yes, late light |
| Li 2016 | not yet shown | no, coordinate not readable | no | no | waits for the word score |
| Finkelstein 2021 | not yet shown | if the twins pass, with a push | waits on rule 3 | waits on rule 3 | no, no removal |
| Guo 2017 | not yet shown | no, coordinate not read | no | no | locked |
| Daie 2021 | not yet shown | no, the return cannot be read (D-441) | waits on rule 3 | waits on rule 3 | no, no removal |
| Kim 2017 | not yet shown | if the twins pass, with a push | no, no options | no, read-out locked | no, no removal |
| Kim 2019 | not yet shown | if the twins pass, with a push | no, no options | no, no read-out | no, no removal |
| Mussells Pires 2024 | not yet shown | if the twins pass, with two pushes | waits on rule 3 | waits on rule 3 | no, no removal |
| Green 2019 | not yet shown | no data | no data | no data | no data |
| Seelig 2015 | not yet shown | no data | no data | no data | no data |
| Dan 2024 | not yet shown | no data | no data | no data | no data |
| Panichello 2024 | not yet shown | no data | no data | no data | no data |
| CRCNS pfc-3 | not yet shown | no, no single-trial coordinate | no | no | no |

## Summary

| dataset | status | coordinate | spread on the read half | clock | time warping | push | removal |
|---|---|---|---|---|---|---|---|
| Inagaki 2019 | held and partly locked | shared mouse reading, left ALM | yes, undisturbed trials | go cue, or delay start with random delays | no for fixed delays, yes for random delays fitted together | none | both ALM, lower bound |
| Chen 2021 | held and partly locked | shared mouse reading, both ALM | yes, already estimated (D-197) | go cue | no | none | one or both ALM |
| DANDI 000363 | held and partly locked | shared mouse reading, both ALM | yes, fit half only | go cue | no | none | late light, early light not read further |
| Li 2016 | held and partly locked | not read, units below the floor | cannot be filled | go cue | no within a session, yes for pooled delays | photoactivation in the paper, presence in deposit unknown | one or both ALM, outcomes locked |
| Finkelstein 2021 | held and partly locked | shared mouse reading, ALM | yes, plain trials | go cue | no | distractor pulses | none |
| Guo 2017 | not downloaded, one file | not read, units below the floor | cannot be filled | go cue | no within a session, yes for pooled delays | none | thalamic light, ALM light |
| Daie 2021 | held and partly locked | D-265 axis, left ALM imaging | yes, control trials | delay start | no | two-photon group stimulation | none |
| Kim 2017 | held and partly locked | compass bump phase | yes, 54 read sessions | light's end | no | light at a site, bar jumps | none |
| Kim 2019 | held and partly locked | compass offset to the scene | yes, 104 read sessions | end of training | no | training light | none |
| Mussells Pires 2024 | held | goal-cell phase less the held heading | yes, fit half of lights and jumps | light's end, jump onset, bout start | no for events, yes for bouts aligned at both ends | goal-cell light, bar jumps | none |
| Green 2019 | not available | compass phase | cannot be filled | jump onset | no | P-EN activation, bar jumps | compass-cell silencing |
| Seelig 2015 | not available | compass bump position | cannot be filled | standing epoch start, cue shift | yes for epochs aligned at both ends | cue shifts, gain changes | none |
| Dan 2024 | not downloaded | compass position, held heading not readable | cannot be filled | scene jump onset | cannot be filled | none on imaged cells | silencing in behaviour flies only |
| Panichello 2024 | not downloaded | decoded cue angle on 8 locations | cannot be filled | cue onset | no to 1.4 s, yes to align at the go cue | none | none |
| CRCNS pfc-3 | not downloaded | cannot be filled on single trials | cannot be filled | cue onset | cannot be filled | none | none |

## Cells that cannot be filled, with the reason

1. Li 2016 and Guo 2017, coordinate and scale: no position has been decoded, and most sessions have
   fewer units recording a trial than the reading's floor of 40.
2. Li 2016, return time: the silenced trials are locked and no position is read.
3. Li 2016, push: whether the deposit holds the paper's photoactivation is not in any document read.
4. DANDI 000363 and Guo 2017, return time: the light runs to the go cue, so no wait follows it.
5. Kim 2019, read-out: no task scores the fly's flight heading against the offset.
6. Seelig 2015, read-out and return time: no behaviour reads the held heading, and the return after
   a cue shift is not the task's measure.
7. Green 2019, Seelig 2015, Dan 2024, Panichello 2024 and CRCNS pfc-3, spread: nothing is held to
   estimate it on.
8. Dan 2024: the held heading, the scale, the options count, the wait and the warping flag, since
   the imaged flies were never trained and the full text was not available.
9. Panichello 2024, return time: the task has no push.
10. CRCNS pfc-3, coordinate and scale: one electrode a session gives no population read on a single
    trial. Its wait and warping flag: no source that names its origin states the delay.
