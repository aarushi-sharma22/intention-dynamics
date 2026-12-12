# The hold and drive law on read data: the fly and the mouse

Written 11 December 2026 under D-374 to D-387. This report is meant to be read on its own,
without the repository. Every number in it is reproduced by the scripts named at the end.

## 1. The law and its two numbers

The law says that a state carrying the animal's intention during a wait should both hold and
drive. It should hold against a conflicting input that arrives while the animal waits, and it
should drive the action the animal takes when the wait ends.

Two numbers read this on recorded neural states.

The hold share is 1 less the follow share. The follow share is the change a conflicting input
causes in the recorded state, divided by the change the original input of the same strength
caused in that state. A state that moves as far for the distractor as it moved for the
instruction follows fully and holds nothing. A state that does not move holds fully.

The drive share is the loss of goal-matching actions when the state is removed or replaced,
divided by how far above chance the animal performed. For a replacement it is the share of actions
that follow the new state, rescaled so chance is 0.

Four rules apply everywhere. The reading axis is fitted on trials that are not used for the
number. The labels (which recorded state is the goal, which the comparison, which the negative
control) come from the task's design before any number is read. Every recorded state is listed.
The drive share is read under a removal the system cannot repair, else it is a lower bound.

A recipe is ready only when every threat the audit raised is checked or excluded, both controls
behave, and the intervals order the states. A system that fails this is reported as not
measurable, with the reason.

## 2. The fly (D-381)

### 2.1 The data and the states

Mussells Pires and colleagues (2024, Zenodo deposit 10145317) imaged two cell populations in the
fly's central complex while the fly walked on a ball in a virtual arena with one bright bar. The
compass cells (EPG) carry the fly's heading. The goal cells (FC2) carry the direction the fly is
trying to hold. Only the read part of the deposit is used: 16 EPG recordings from 9 flies and 27
FC2 recordings from 15 flies, with the 11 flies set aside under the project's lock untouched.

The conflicting input is a 90° jump of the bar while the fly walks in closed loop. The original
input of the same strength is the bar itself, whose position the state tracks before the jump, so
the follow share is the state's displacement after the jump divided by the jump the bar made. The
removal for the drive share is a replacement: a light on the goal cells at one of two sites, which
writes a new goal direction into them, and the action is the fly's heading over the 25 s after
the light.

By the task's design the goal cells are the goal state, the compass cells the comparison, and a
random axis through the same recordings the negative control. The law predicts the goal cells hold
more than the compass cells.

### 2.2 The hold share

| State | Readable jumps | Flies | Follow share | Hold share | Admitted |
|---|---|---|---|---|---|
| compass (EPG) | 44 of 80 | 7 of 9 | 0.75 (0.47 to 1.01) | 0.25 (0.00 to 0.53) | yes, 0.77 (0.49 to 1.02) |
| goal (FC2) | 54 of 135 | 8 of 15 | 0.19 (0.10 to 0.29) | 0.81 (0.71 to 0.90) | yes, 0.17 (0.08 to 0.26) |
| random axis | 1 and 0 | under 5 | not measurable | | no |

Both states had settled within the 2 s read window (settle times 1.0 s and 0.8 s, fitted on the
other half of the jumps). Shuffled jump labels give a follow of 0.00 for both. The admission test
(each fly's real follow less its shuffled follow, bootstrapped over flies) admits both states. The
ordering rule (the difference of the two follow shares over flies, resampled 10,000 times) reads
0.56 (0.27 to 0.83), so the goal cells hold more than the compass cells and the two hold intervals
do not overlap.

### 2.3 The drive share

Of 120 lights on the goal cells in the CsChrimson flies, 62 landed with a steady pre-light goal
and 17 of those had a readable landing of the goal bump. In none of the 17 did the bump land at
the lit site, and at the two sham sites rotated 90° away it landed in 7% of cases. The push did
not take above its rotated sites (difference 0.08 the other way, interval 0.19 the other way to
0.00, 9 flies), so the drive share has no reading. The fly's heading share over all 62 classed
lights, 0.28 (0.02 the other way to 0.57), is described and not read as the law's number, because
the random axis scores 0.54 on the same classing.

The drive share is not measurable in the fly by this recipe. The reason is in the data, not the
recipe: the light's own fluorescence hides the bump for two frames, after which the bump is
readable on 17 lights and has not moved to the lit site on any of them.

### 2.4 The threat audit and the twins

Three fresh reviewers read the protocol and the code (statistics, instrument and imaging,
behaviour and layout) and raised 67 threats, merged with the ruling's ten seed threats into a
table of 37 rows. Each row has a check: a control on the read data, an argument from documents,
or a planted twin (a synthetic dataset where the answer is known, 1,000 datasets per arm).

The batch before the fixes ran 58 arms. Under the judge rules of that time 18 passed, 20 failed
and 20 were reported without a bar. The failures grouped into four findings:

1. The took rule was reading chance. With no push planted, 95% of datasets reached 10 took
   lights, because a landing within 45° of the lit site happens by chance about a quarter of the
   time. With a push planted the rule reached 10 took lights on 1% of datasets at the deposit's
   readability.
2. A slow state read as settled. A compass that follows the bar with a 0.3 s lag read 0.94 of a
   planted full follow, one with a 1.5 s lag read 0.56, and the settle rule called both settled.
3. The ordering had under 80% power at 15 and 9 flies (60% and 76% on the two power arms).
4. A planted echo of 6% in an idle state was admitted as a follow of 0.06, which is a correct
   read, not a false hit, so the judge was reclassed.

The one round of fixes, made all at once: the push is admitted only when the took share at the
lit site exceeds the same share at the sites rotated 90° either way, bootstrapped over flies,
and the drive share is read on at least 10 took lights. A state is flagged unsettled when its
last 0.4 s still rises by over a tenth of the jump, and its follow is then a lower bound. A fly
enters with at least 4 readable jumps, an interval needs at least 5 flies, and the displacement
is wrapped about half the jump. The jump sham averages five shifts. The bar must be within 135°
of the fly's front at the jump.

The batch after the fixes, the same arms run from the fixed protocol, takes about 3 hours on
mains power and had not started when this report was written, the machine being on battery. Its
results will replace this paragraph. Quick checks of the fixed protocol at 40 datasets an arm
read a planted full follow as 0.98, admitted a state nothing moved on 2.5% of datasets, flagged
a 0.3 s lag as unsettled, admitted a planted push that took on every dataset and a light alone
on none, and ordered a planted 0.2 against 0.5 on 55% of datasets at 15 and 9 flies.

### 2.5 The fly's verdict

On Mussells Pires 2024's read data the hold share orders the goal above the compass, 0.81 (0.71
to 0.90) against 0.25 (0.00 to 0.53). The drive share is not measurable in the fly by this
recipe, because the light's push did not take above its rotated sites on any of the 17 readable
landings. The threat table is the finding. One more thing must be said about the hold ordering:
it is what the anatomy predicts. The compass cells receive the bar, the goal cells do not, so a
pass on hold alone is not evidence for the law beyond that anatomy (threat T8 in the table).

## 3. The mouse (Part 1c), exploratory

### 3.1 The data and the states

Finkelstein and colleagues (2021, DANDI dandiset 000060) recorded single units in a mouse that
reports a whisker touch by licking. A brief photostimulus to the left sensory cortex (vS1) during
the sample period instructs a lick to the right, no stimulus instructs a lick to the left, and a
2 s delay separates the instruction from the go cue. On some lick-left trials a second
photostimulus of the same strength (the Full distractor, 2.25 mW for 0.4 s) arrives in the delay,
early (1.6 s before go) or late (0.8 s before go). The recorded areas are the anterior lateral
motor cortex (ALM) on the left and on the right, and the left vS1.

The project's lock on this dataset stands. The distractor trials of the ALM sessions are split
into a fit half and a score half, and the score half has never been opened. This report uses the
fit half, so the mouse numbers are exploratory and are labelled so. The vS1 sessions, which the
lock does not list, are split by the same seeded rule and only the fit half is used.

By the task's design the choice signal in ALM (left and right) is the goal state, the sensory
signal in vS1 the comparison, and a random axis the negative control. Two readable non-plan axes
are read beside them: the light axis in ALM, fitted on the instruction pulse the way vS1's axis
is, and the mean rate axis. The law predicts ALM holds more than vS1 against the late distractor.
Three things must be said about that prediction before any number. It is what the site of the
light predicts, since vS1 is the tissue the laser excites and any downstream area attenuates. It
is the paper's own published finding. And the hold is of one plan in one direction, the lick-left
plan pushed toward right, since nothing in the deposit pushes a lick-right plan the other way.

### 3.2 The read

Each session's plain trials (no distractor, a delay of 2 s, any outcome) are split in two by a
seeded rule. One half fits the reading axis on its correct trials, the choice axis in ALM over
the delay and the sensory axis in vS1 over the instruction pulse. The other half, every outcome
kept, gives the denominator: the instruction's change along the axis, read 0.4 to 0.8 s after the
instruction pulse, less the 0.4 s before it. The distractor's change is read in the same window
after the distractor's onset, on the fit-half lick-left distractor trials, against the plain
lick-left trials of the same half. The two groups are selected by the same rule, trial type and
timing, so that neither is selected on a column the lock closes. The follow share is the ratio of
the two means over sessions, with one bootstrap drawn over mice for both at once (every session
of a drawn mouse kept), and the interval over sessions beside it.

A state is admitted at an onset when the instruction moved it, when its follow share lies above a
permutation null's floor, and when the two groups did not differ before the distractor arrived.
The goal state is placed as a plan state only when its axis also reads the lick that was made: on
the open plain trials, the share of errors whose late-delay position sits on the side of the lick
made must lie above one half with its interval, and so must the same share on correct trials. A
state whose displacement on lick-right distractor trials runs toward the middle is being
disturbed and not instructed, and has no reading.

### 3.3 The threat audit and the fixes

Three fresh reviewers raised 68 threats (statistics 27, instrument and data 22, behaviour and
task 19), merged into 24 rows. The three they agreed mattered most, and what the fix found:

1. The two groups were selected by different rules. The draft's plain trials needed a response
   while the distractor trials, whose outcomes are locked, kept every trial, a third of them from
   a mouse that did not lick. Under the same rule the groups no longer differ before the
   distractor, and the follow shares rise from 0.70, 0.59 and 0.79 to 0.83, 0.94 and 1.00 (left
   ALM, right ALM, vS1, late). The draft's apparent hold came from the selection.
2. The admission admitted a sensory transient. The plan criterion now asks the axis to sort error
   trials to the lick's side. Left ALM does (64% of 221 errors, 59 to 69). Right ALM does not (51%
   of 92, 43 to 61), so its hold share has no reading as a plan state. The light axis in ALM moves
   with the pulse and has a cosine of 0.17 and 0.33 with the choice axis, so the choice axis is
   mostly not the light's.
3. A transient could read as following, since the read window's lag is set by the go cue. The
   time course shows the opposite in ALM: the distractor's change grows toward the go cue (left
   ALM late, 0.4 in the first 0.1 s bin to 1.3 in the last) and does not decay at the early onset
   (persisting share 1.5). The state moves toward lick-right and stays there.

The permutation null replaced a sham that could not fail. The interval is over mice, the test's
unit, and the ordering rule per hemisphere is written with its pass logic. The early onset, with
3 to 4 mice in every area, is described and not tested.

### 3.4 The hold share, after the fixes

| State | Onset | Sessions (mice) | Trials | Follow share | Hold share | Placed |
|---|---|---|---|---|---|---|
| ALM left choice | late | 18 (6) | 527 | 0.83 (0.67 to 1.02) | 0.17 (0.02 the other way to 0.33) | yes, as a plan state |
| ALM right choice | late | 11 (5) | 376 | 0.94 (0.49 to 2.14) | 0.07 (1.14 the other way to 0.51) | admitted, not a plan state |
| vS1 sensory | late | 12 (5) | 319 | 1.00 (0.81 to 1.29) | 0.00 (0.29 the other way to 0.19) | yes |
| mean rate axis, left ALM | late | 18 (6) | 527 | 1.19 (0.61 to 1.84) | 0.19 the other way | admitted, no plan |
| random axis | late | | | not admitted | | no |
| ALM left choice | early | 14 (4) | 444 | 1.07 (over 4 mice, no interval) | 0.07 the other way | described |
| ALM right choice | early | 8 (3) | 300 | 1.11 (over 3 mice, no interval) | 0.11 the other way | described |
| vS1 sensory | early | 9 (4) | 243 | 1.02 (over 4 mice, no interval) | 0.02 the other way | described |

Every late follow interval contains 1, so no state is distinguishable from full following. The
ordering rule reads vS1 less left ALM at 0.17 (0.11 the other way to 0.55) and vS1 less right ALM
at 0.07 (1.12 the other way to 0.65), neither ordered. Within sessions holding both onsets, ALM
follows less late than early (left 0.26, 0.01 the other way to 0.49, right 0.61, 0.08 to 1.91,
over sessions), which is the paper's gating in these numbers, read on the fit half.

The numbers are not stable to the split. Under a second seed for the halving, left ALM reads 1.01
(0.82 to 1.40) and fails the pre-window gate, right ALM then reads the plan and 1.04 (0.68 to
1.60), and the two hemispheres swap standing. The verdict is the same under the standard
deviation floor at 0.5 or 2 Hz, the unit floor at 10, with the tolerance's dropped trials read,
and with each session left out.

The planted twins (23 arms of 1,000 synthetic datasets shaped like the read half) say what the
numbers can and cannot do. The estimators read a planted full follow as 1.00 and a state nothing
moved as 0.00, with a false admission of 3 to 4%. The pre-window gate refuses a planted offset
between the groups on 94 to 100% of datasets. The decaying flag catches a planted transient on 98
to 100%. But the ordering rule has only 38 to 52% power for a difference of 0.2 between two states
at 12 to 20 sessions in 5 mice, reaching 80% for a difference of 0.4, and the interval over 5 to 8
mice covers the truth on 77 to 80% of datasets rather than 90%, so a null is called ordered on 7 to
10% of datasets. The gap the data show is 0.2 or less.

### 3.5 The mouse's verdict

No pass. Left ALM is placed as a plan state and is not ordered above vS1 on hold. Right ALM is
not placed as a plan state, and its hold share has no reading by this recipe. Every state follows
a same-strength distractor about as far as it followed the instruction at the same lag, so the
hold shares sit between 0.00 and 0.17 with intervals that include 0, and they move with the
halving. The hold share is not measurable in the mouse by this recipe at this size, with the
reason that the intervals over 5 to 6 mice are wider than any difference the states show. The
threat table is the finding.

## 4. The mouse drive share (Part 1b), exploratory

Under D-385 the mouse's drive share is read from behaviour alone, on silenced outcomes already read
through the lock: the fall in goal-matching licks under silencing in the delay, as a share of how
far control performance stood above chance, correct over correct and incorrect, chance 0.5. Both
ALM silenced gives the drive share and one ALM a lower bound. Nothing in the reserve was opened.

Late in the delay, DANDI 000363, the 46 sessions of 15 mice whose late-light score half D-264 read
once, counts taken from that record: control 0.820 correct, both ALM silenced 0.723, drive share
0.303 (0.168 to 0.444 over sessions, 0.189 to 0.458 over mice). Left ALM alone 0.197 (0.083 to
0.329) and right ALM alone 0.140 (0.031 to 0.255), both lower bounds.

Early in the delay, Inagaki 2019, the 503 score-half trials of 19 sessions and 7 mice that D-131
read, read a second time through the lock's scoring path for their correctness, disclosed in
`prereg/bio_mouse_drive.md`: control 0.788, both ALM at 0.3 mW 0.702, drive share 0.299 (0.182 to
0.413), at 0.2 mW 0.196 (-0.043 to 0.504), pooled 0.264 (0.168 to 0.387). The cost falls on
left-instructed trials, 0.543 (0.230 to 0.867), and not on right-instructed ones, -0.037 (-0.264
to 0.205). Early less late across the two deposits is -0.039 (-0.215 to 0.141), described and not
a test.

So removing both ALM during the wait costs about three tenths of the mouse's margin over chance,
early in one task and late in another, with intervals that exclude 0. Chen 2021's and Li 2016's
silenced outcomes are closed and give no number. The registered test on held-out trials is drafted
with its twin power check in `prereg/bio_mouse_drive.md`: the 000363 bilateral cells can find a
drive share of 0.2 or more and tell early from late by 0.3, the Inagaki reserve finds 0.3 and
nothing smaller.

Update under D-388, item 7, the same day. The numbers above are kept as first reported. The
goal-matching share is now the mean of the two instructed sides, the interval over mice is
primary, the no-response rate is its own line and the row that counted a no-response as a miss is
removed. Late both ALM in 000363 reads 0.302 (0.189 to 0.453 over mice by percentile, 0.147 to
0.456 by the t interval proposed from the twins), near the paper's own 0.35 for that protocol.
Inagaki's light was 0.2 or 0.3 mW against Li's and Chen's 1.5 mW a spot, so its 0.256 is now a
lower bound, and Li 2016 published two sided early removal at 58.0% and 51.4% correct, a drive
share of 0.76 to 0.96 on Chen's control. The strength of each removal, the predictions for the
reserve and Chen's closed cells, and 1,000 twins on every cell are in `prereg/bio_mouse_drive.md`.

Update under D-389, on 12 December. The t interval over mice is the registered interval, so late
both ALM in 000363 reads 0.302 (0.147 to 0.456). Inagaki's paper reports 0.1 to 0.3 mW a spot
leaving median activity at 20 to 60% of baseline, so its 0.256 is a lower bound confirmed as a
partial removal, and its recordings are from left ALM. The reserve's predictions, the two rivals
for 000363's early two sided cell, the spread of the drive share between mice and the twins of
each difference are in `prereg/bio_mouse_drive.md` and
`reports/bio/hold_drive_law/2026-12-12_d389_report.md`.

## 5. How the two tasks differ

The fly's conflicting input is a change in the world the animal sees and keeps seeing. The bar
jumps and stays jumped, the compass must decide whether to follow it, and the fly can act
throughout. The mouse's conflicting input is a second copy of the instruction itself, delivered
to the same cortex at the same strength, and the mouse must wait for a go cue before it can act.
In the fly the original input is the bar's own position, read on the same trials. In the mouse
the original input is the instruction pulse 0.9 to 1.7 s earlier, read on separate trials.

The fly's read is one bump's phase on a ring, with a known unit (degrees of heading). The mouse's
read is a fitted axis through tens of units, in standardised firing rate, so its denominator
depends on which trials fitted the axis. The fly's wait has no fixed end. The mouse's does.

And the two species give different halves of the law. The fly gives a hold share that the
anatomy predicts, and no drive share. The mouse gives a hold share that the anatomy and the paper
predict and the data do not show at this size, and no drive share in this deposit, because
nothing is removed in it.

## 6. The described cross-dataset synthesis

Under D-383 the mouse's hold share may be set beside a drive share only as a described synthesis,
never as a test.

The pairing is now within the mouse. In Finkelstein's task the ALM choice signal follows a
same-strength distractor almost fully, early and late, so its hold share is near 0 with intervals
too wide to order it against vS1 (section 3). In Inagaki's and 000363's tasks, removing both ALM in
the delay costs about three tenths of the margin over chance, early and late (section 4). Read as
one sentence: the mouse's ALM drives the lick and does not hold against a second copy of the
instruction. The sentence pairs a hold share from 9 mice in one task with a drive share from 7 and
15 mice in two others, none sharing a session, mouse or task, so it describes and cannot test the
law. Under D-387 the hold share is no longer the first number, and the pairing that phase 3 will
make is the own-choice share with the drive share on the same ALM recordings.

## 7. Two open monkey datasets (Part 1d), documents and metadata only

Nothing was downloaded. The full note is in the repository.

Mendoza-Halliday and colleagues 2024 (Dryad 10.5061/dryad.547d7wmfr, CC0, 158 MB, 2 macaques,
areas MT, MST, LIP and posterior lateral prefrontal cortex) silenced each area bilaterally with
the opsin Jaws during a working memory delay, from 0.3 s after the cue offset for 2 s, and in a
separate condition from the test onset. The deposit holds mean rates by condition, not trials. A
lower-bound drive share for the prefrontal area could be read from the paper's behaviour alone.
No hold share is possible, since there is no conflicting input.

Soldado-Magraner and colleagues 2025 (Zenodo 10.5281/zenodo.15640851, CC BY-NC-SA 4.0, 7.2 GB,
2 macaques, area 8Ar with Utah arrays) microstimulated the recorded array for 150 ms at 350 Hz
in the delay of a memory-guided saccade, 500 to 700 ms after the target offset. The push is
direct on the recorded neurons and D-378 does not admit it as a conflicting input, and nothing
is removed, so neither number can be read. The archive also exceeds the project's 5 GB limit
without approval.

## 8. What was not done

The fly's 11 reserved flies and the unseen-trials reserve stay unopened. The mouse hold numbers
come from the fit half, the mouse drive numbers from silenced trials read once before, and both are
exploratory. No figure is committed until Aarushi has seen it. The language model task (Part 2) is
a specification only, with her ten choices written in and its two numbers to be revised under
D-387 before it goes for its readings. The goal test's phase 1 inventory is at
`reports/bio/hold_drive_law/phase1_v2.md`.

## 9. Where the numbers come from

Fly protocol `prereg/bio_fly_hold_drive.md`, numbers `scripts/bio/fly_hold_drive.py`, twins
`scripts/bio/fly_hold_drive_twins.py`, controls `scripts/bio/fly_hold_drive_controls.py`,
records under `reports/bio/fly_hold_drive/`. Mouse protocol `prereg/bio_mouse_hold.md`, numbers
`scripts/bio/mouse_hold.py`, twins `scripts/bio/mouse_hold_twins.py`, records under
`reports/bio/mouse_hold/`. Mouse drive share `prereg/bio_mouse_drive.md`, numbers
`scripts/bio/mouse_drive.py`, twins `scripts/bio/mouse_drive_twins.py`, records under
`reports/bio/mouse_drive/`. Monkey note `reports/bio/hold_drive_law/monkey_open_datasets.md`.
Decisions D-374 to D-387 in `docs/decisions.md`.
