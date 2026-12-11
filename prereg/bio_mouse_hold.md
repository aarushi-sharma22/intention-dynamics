# The hold share in the mouse: Finkelstein 2021, the fit half, exploratory

Status: rehearsal of the recipe's hold share on the mouse (D-383, Part 1c), exploratory. Not
registered. The data are partly read (D-188 to D-194, D-215, D-219, D-227), so every number here
is exploratory. The lock of D-172 and D-188 stands: the score half of the distractor trials in
the motor cortex sessions stays unseen, and this protocol reads the fit half alone. No outcome of
a distractor trial is read, the lock masking them, and no lick event is read.

## The data

Finkelstein, Fontolan, Economo, Li, Romani and Svoboda 2021, Nature Neuroscience 24, 843, DANDI
000060. 98 session files in nine mice, each file one area: left ALM, right ALM or left vS1, as its
electrode table names it. Mice learn to lick right after a photostimulus to left vS1 in the sample
epoch and to lick left after none, then wait through a 2 s delay to an auditory go cue. On most
trials a second vS1 pulse, the distractor, comes at a fixed time, and the Full distractor has the
instruction's own power and duration. The loader and its notes are
`src/intention/bio/data/finkelstein2021.py`, the processed sessions
`data/processed/finkelstein2021/`, the lock `prereg/bio_phase1_finkelstein_heldout.tsv`.

## The system, its states and its labels, fixed before any number

The system is the mouse holding a lick plan through the delay. The task defines the goal as the
instructed lick, and under D-376's rule 2 the goal state is the choice signal in the anterior
lateral motor cortex, ALM, the state the authors read the plan from, taken separately in the left
and the right hemisphere, since each session records one. The comparison state is the sensory
cortex signal in left vS1, the area the instruction and the distractor both enter. The negative
control state is a random axis in the same units. Every recorded state the deposit offers is in
`reports/bio/hold_drive_law/phase1/mouse.md`, section 4.

The waiting period is the delay, from its start to the go cue. The conflicting input is the Full
distractor on lick-left trials, where it argues for the other lick, early in the delay at 1.6 s
before the go cue, 0.4 s into the delay, and late at 0.8 s before the go cue, 1.2 s in. The
original input of the same strength is the lick-right instruction, a pulse of the same power and
duration at 2.5 s before the go cue. Both are 0.4 s long.

The law's prediction, written before any number: the goal state, ALM's choice signal, sits above
the sensory signal on hold in both hemispheres, more so late in the delay than early. What breaks
it: an ALM hold share at or below vS1's, or a goal state the admission test does not admit.

## The read

Units. Every unit a session holds, single and multi, counts as recorded on a trial when the
trial lies between its first and its last spike. A unit enters when it was recorded over at least
95% of the trials the protocol uses, and the trials used are then those every entering unit was
recorded on, so no unit is read as silent where it was not recorded. A session enters with at
least 5 such units, the authors' own floor. Each unit's rate in a window is its spike count over
the window's length, standardised by the unit's mean and standard deviation over the delay
window on the axis half of the plain trials, the deviation floored at 1 Hz.

Trials. Plain trials are the trials with no distractor and the instruction unchanged, with a
response, correct or incorrect, their outcomes being open (D-194). Distractor trials are the
lick-left trials with a Full distractor at the early or the late onset, in the fit half of the
lock for the ALM sessions and in the same seeded split applied to the vS1 sessions, which the lock
does not list. A distractor trial is used only when its distractor sits within 0.05 s of its named
time before the go cue, so no delay restarted after it. Its outcome is locked and not read, so
trials with no response stay in, and the threat table carries that.

The halves. The plain trials of each session are split by a seeded permutation within instructed
side, half to the axis half and half to the denominator half. Every axis is fitted on the axis
half. Every number is read on the denominator half and the distractor trials, which no axis saw.
This meets D-376's rule 1.

The axes. The choice axis in an ALM session: each unit's mean standardised rate on lick-right less
lick-left axis-half trials over the delay window, the vector normalised to unit length. The
sensory axis in a vS1 session: the same difference over the instruction's pulse, 2.5 to 2.1 s
before the go cue. The random axis: one draw of standard normal weights per session, normalised,
seeded by the session's name. A trial's position on an axis is the weighted sum of its units'
standardised rates in a window.

## The hold share

Windows relative to the go cue. The read window after an input at onset o is o plus 0.4 to o plus
0.8 s, the pulse over and before the next event: early distractor 1.2 to 0.8 s before the go cue,
late distractor 0.4 to 0 s before it, instruction 2.1 to 1.7 s before it. The pre window is the
0.4 s before the onset. The read window's end is set by the go cue, which comes 0.8 s after the
late distractor, so the state is read 0.4 to 0.8 s after each input, the same lag for all three,
and the settling of the response inside that lag is reported from the axis half as the curve of
the instruction's displacement in bins of 0.1 s.

Per trial the displacement is the position in the read window less the position in the pre
window. The distractor's change in a session: the mean displacement on the distractor trials less
the mean on the denominator-half plain lick-left trials, at the same windows. The instruction's
change, the denominator D-376 names: the mean displacement at the instruction's windows on
denominator-half lick-right trials less lick-left trials. The follow share of an area is the mean
over its sessions of the distractor's change over the mean over the same sessions of the
instruction's change, early and late, a ratio of means and not a mean of ratios, since a
session's instruction change can sit near 0 and a ratio taken there says nothing (seed threat
1). The hold share is 1 minus the follow share, reported raw with its interval and clipped to 0
to 1 on the plot. The pre-window difference between the distractor trials and the plain trials,
before the distractor, is reported beside as a check on the two groups.

Beside it, the same-time denominator: the lick-right less lick-left separation of positions in
the read window itself on the denominator half, which asks how far toward the other plan the
distractor moved the state at that moment. It is reported and not tested.

Per area the interval comes from a bootstrap over sessions, 1,000 resamples, numerator and
denominator taken from the same resampled sessions, an interval needing at least 5 sessions. The
same ratio over mouse means is reported beside, and so is the mean of the session ratios, for
comparison and not for the test. A session enters with at least 10 trials in each plain group
and at each onset it contributes to.

## The controls

Positive control: the sensory signal follows the distractor more than the choice signal late in
the delay, the difference of the two follow shares over sessions, vS1 less ALM, with its
interval above 0.

Negative controls: the random axis, read with the same rules, and the shuffled distractor labels,
the distractor's label given to a random half of the denominator-half plain lick-left trials and
their displacement read against the other half, which gives a follow share near 0 by
construction and so a hold share near 1, a hold that is no reading, as the fly protocol says.

Admission: a state is placed on the plot only when both inputs moved it: the instruction's
change over sessions with its interval above 0, and per session the distractor's change less
the shuffled labels' change with its interval over sessions above 0.

## The threat audit

Three fresh reviewers read this protocol and the code, open no data, and write their threats.
The table merges them with the seed threats of D-377 and Aarushi's two cautions from the
inventory: the plan coordinate read the plan weakly here (D-196), and the D-215 run closed as not
a prediction (D-218). One round of fixes, then one rerun.

## What this pairs with

The mouse has no drive share on these states, nothing being removed in this deposit. The report
pairs this hold share with Part 1b's drive share only as a described cross-dataset synthesis,
never a test, and says plainly how the two tasks differ.
