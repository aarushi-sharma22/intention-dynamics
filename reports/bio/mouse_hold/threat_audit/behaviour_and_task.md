# Threat audit of the mouse hold share: behaviour and task design

Reviewer: behaviour and task design, fresh context. Read: `prereg/bio_mouse_hold.md`,
`scripts/bio/mouse_hold.py`, `docs/bio/scouting_finkelstein2021.md`,
`reports/bio/hold_drive_law/phase1/mouse.md` section 4, the law, label and threat table sections of
`prereg/bio_fly_hold_drive.md`, and `reports/bio/mouse_hold/draft/summary.json`. No data file was
opened and the numbers script was not run. The draft numbers quoted below are exploratory.

The question asked of each item: how could the task and the mouse's behaviour make the follow
share, and so the hold share, mean something other than what the law needs, namely the share of a
conflicting input that a plan-carrying state ignores while the plan is held. The seed threats T1
to T10 of the fly protocol are applied where they bite and named in the item.

## The threats

B1. The distractor's displacement in ALM may be a collapse toward the middle and not a follow.
D-218 recorded, on this fit half, that the same pulse moves the ALM coordinate toward the middle on
both sides: lick-left trials by +0.13 to +0.29 and lick-right trials by 0.20 to 0.80 the other way,
in the bin after the pulse ends. A state that follows the input moves toward lick-right on both
sides, or not at all on lick-right trials where it already sits there. A state that moves toward
the middle on both sides is being disturbed, not instructed, and on lick-left trials alone the two
cannot be told apart, since both read as a positive change on the choice axis. The protocol reads
lick-left trials only. Check: read the Full distractor on the fit-half lick-right trials with the
same windows and axis, and report the signed displacement on both sides at both onsets. A
toward-middle move on lick-right trials, with its interval away from 0, means the numerator is not
a follow and the hold share has no reading on that state. The lock does not forbid this read, no
outcome being touched. A planted twin with a symmetric pull toward the ridge and no follow should
give the protocol's follow share near the observed one and the two-sided read should catch it.

B2. The state read 0.4 to 0.8 s after a pulse is a transient response, not the held plan. The
scouting note's one session flips 64% of lick-left trials after the early distractor and 40% after
the late one against 37% with none, and the paper says late distractors did not affect behaviour.
A late follow share of 0.74 in left ALM and 0.69 in right ALM (hold 0.26 and 0.31), read in the
last 0.4 s before the go cue, sits beside a lick that almost never flips. Either the lick is not
read from this axis, or the displacement at that lag is an evoked transient that the plan survives.
The instruction's denominator is read at the same lag, so a pure sensory transient in both gives a
ratio near 1 whatever the plan does, and that is what the draft shows early (0.91 against 0.91 in
vS1). Check: the distractor's displacement in 0.1 s bins from its onset to the go cue, on the early
onset where 1.6 s are available, beside the instruction's settle curve. If the early displacement
decays toward the plain lick-left position before the go cue, the read at 0.4 to 0.8 s counts a
transient as following and the hold share is a lower bound, to be reported as one (T4, T5). A
planted twin with a 0.5 s transient and no plan change should return a follow share near the
protocol's.

B3. The choice axis may read the instruction's trace and not the plan (D-196). The axis is
lick-right less lick-left over the delay on plain responded trials, correct and incorrect alike. On
this dataset the project's plan coordinate placed 57.2% of plain errors on the lick's side against
84.5% of correct trials, and D-218 closed the engine run on that ground. A state that stores "a
stimulus was seen" updates when a second stimulus arrives, which is what the law calls following,
while a state that stores "lick left" need not. The protocol cannot tell which it has fitted. Check,
on open data: on the denominator half, the share of plain incorrect trials whose position in the
last 0.4 s before the go cue sits on the side of the lick made, per session and pooled, beside the
same share on correct trials, as D-194 did. A share near 50% says the axis reads the instruction,
and the hold share is then the hold of a sensory memory, which the law does not name as the goal.
Fix if it fails: fit the axis on correct trials alone, the authors' own choice, and report both
reads.

B4. On a lick-left trial the mouse has no plan to hold before the early distractor, only a default.
The plan "lick left" is "no stimulus seen". No event marks the sample epoch's end or the delay's
start on a lick-left trial, which carries no stimulus at all until the go cue, so "0.4 s into the
delay" is the experimenter's clock and not the mouse's. A pulse at 1.6 s before the go cue may be
taken for the instruction arriving within its window, which the behaviour supports (64% flip), and
then the mouse is forming a plan, not failing to hold one. The early hold share of 0.07 to 0.09 in
ALM then says nothing about holding. Check: a document statement of what marks the sample epoch for
the mouse on a lick-left trial, from the paper's Methods or the stored events, and a statement in
the protocol that the early onset tests plan formation under an ambiguous instruction while only
the late onset tests holding. The prediction should be written on the late onset and the early one
reported beside it.

B5. The task is asymmetric and the conflict exists in one direction only. The distractor can push a
lick-left plan toward right, but nothing in the deposit can push a lick-right plan toward left, so
the hold share is the hold of the default plan alone. In S5 a right lick ends 19 of 51 plain
lick-left trials with a response, so the default is weak and biased toward the rewarded stimulus
side before any distractor. A state that holds a weak default poorly is not a state that holds a
goal poorly. Check: per session the plain lick-left and lick-right correct shares on the denominator
half, which are open, reported beside each session's follow share, and the follow share over
sessions whose lick-left correct share is at least 70% beside the full set. Document: the hold
share is of the lick-left plan only, and the law's "goal sits highest" is tested on one direction
of one plan.

B6. Distractor trials of every outcome enter while plain trials enter only with a response. S2
holds 184 no-response trials of 391 and S5 214 of 648, so a third to a half of the distractor group
may be trials on which the mouse did not lick at all, and the denominator group holds none of
those. A disengaged mouse shows the sensory transient without a plan, so the numerator is read on a
mixture and the denominator on engaged trials. The pre-window check already shows the groups
differ before the input: right ALM late 0.48 (0.21 to 0.73) and vS1 early 0.99 (0.36 to 1.67),
both away from 0. Check: the plain no-response share per session, which is open, as an estimate of
the distractor group's disengaged share, and the follow share with the denominator groups taken on
all plain trials regardless of outcome, so that neither group is selected on the locked column.
Admit a session's onset only when the pre-window difference's interval covers 0. A planted twin
with a disengaged share drawn from each session's plain no-response share, on which the pulse moves
the state but no plan exists, should show which way the mixture biases the ratio.

B7. The onset tolerance selects distractor trials by what the mouse did after the pulse. A trial
enters only when its pulse sits within 0.05 s of its named time before the go cue, so any trial on
which an early lick after the distractor restarted the delay is dropped. Those are the trials on
which the pulse most plainly moved the mouse, and dropping them inflates the hold share. The share
is small in the two scouted sessions (10 of 648 and 7 of 391 early licks) but it is not reported.
Check: the count of distractor trials dropped by the tolerance per session and onset, written into
the record, and the plain early-lick count beside it. If the dropped share exceeds 5% at an onset,
the follow share is reported as a lower bound there.

B8. Naive and trained mice are pooled, and the task-defined goal differs between them. Five mice
were distractor-naive and four distractor-trained, and which file is which is not stated in the
deposit. A naive mouse learned that a stimulus anywhere in the trial means lick right, so after a
delay pulse the task's reward rule and the mouse's learned rule disagree, and "the instructed lick"
is the experimenter's label, not the mouse's goal. A trained mouse learned to ignore pulses outside
the sample epoch, so its hold is partly the task's instruction. Pooling gives one number for two
tasks. The ratio of means is also dominated by sessions with large changes (left ALM early: 0.91
by the ratio of means, 0.66 by the mean of session ratios, right ALM 0.93 against 0.27), and the
by-mouse read is not measurable early (4 mice). Check: the group of each mouse from the stored
`task_protocol` value or the session dates and the paper's counts, documented without reading an
outcome, and the follow share by group. If the groups cannot be told apart, the protocol says the
goal label is the experimenter's for 5 of 9 mice (T2, T6).

B9. Early and late are read on different mice. Two mice (365942 and 365943) hold no Full
early-delay trials, so the early numbers in left ALM come from 4 mice and the late from 6, and the
written prediction "more so late than early" compares populations. The code's late-less-early
control resamples the two onsets over different session sets. Check: the late-less-early
difference paired within sessions holding both onsets, resampled over those sessions alone, and the
unpaired form kept beside it.

B10. The sessions that fail to read the instruction still enter the ratio. Seven used sessions
show a negative instruction change on the denominator half (one at 2.98 the other way, with its
distractor changes negative too), so the axis fitted on the axis half does not carry to held-out
trials there. These sessions are the behaviourally dubious ones, since a mouse performing the task
gives a readable instruction signal in ALM, and their distractor changes enter the numerator with
their sign. Check: per session the plain correct share on the denominator half against the
instruction change, and a per-session admission, the instruction change above 0 on the denominator
half, with the follow share with and without those sessions.

B11. The positive control follows from the task's wiring and tests nothing about the law. vS1 is
the light's target, so a second pulse of the same power moves it about as much as the first unless
the opsin or the circuit adapts, and the vS1 follow share of 0.85 to 0.91 is a measurement of that
adaptation. "vS1 follows more than ALM late" is the anatomy of a sensory area under direct
optogenetic drive, the fly's T8 and T13 in another body. It is also the published finding of this
very dataset, that ALM's response to late distractors is gated while vS1's is not, so the
prediction written "before any number" was known from the paper (T7, T10). Check: the protocol
states that the control is anatomy, that the prediction restates Finkelstein's result and that a
pass reproduces it rather than tests the law. The draft fails the control anyway (0.13, 0.06 the
other way to 0.34, late), which says the ALM read is as sensory as vS1's, and that is the finding.

B12. vS1's state is read after its light, not under it. The sensory axis is fitted over the pulse
(2.5 to 2.1 s before the go cue) and the positions are read from the pulse's end, 2.1 to 1.7 s, so
the vS1 "follow" is of the after-discharge or rebound, and the same-time separation on plain
trials in the delay is negative (1.9 and 1.6 the other way), the lick-right trials sitting below
lick-left on the axis. Whatever this is, it is not the signal the instruction carries while the
light is on. Document: say what the vS1 displacement at this lag is, and report the under-light
read (onset to onset plus 0.4 s) beside it for vS1 alone, since the law's comparison state should
be read where it carries the input.

B13. The same strength is the same light, not the same input to the state. The pulse has the
instruction's power and duration, but it arrives in another epoch, after a plan has formed in
ALM, and the paper's claim is that the same pulse is gated by epoch. The denominator in ALM is
the instruction's change, which includes the formation of the plan from nothing, while the
numerator is a push on an existing plan. The two are not the same input to ALM in any sense but
the light's. The protocol should say this plainly (T2). Check on data: per session the Full
distractor's stored power equals the plain lick-right instruction's stored power, since the
inventory lists 2.25 and 3 mW Full pulses and the code never compares them.

B14. Both hemispheres are called the goal state, and the instruction enters one of them first.
Left ALM is ipsilateral to the stimulated vS1 and right ALM contralateral, so the sensory transient
of B2 reaches them by different routes, and the protocol places two goal points on the plot with
no rule for a split verdict. Document: the verdict when one hemisphere sits above vS1 and the other
does not, written before the rerun, and the hemispheres reported as two states rather than one
goal.

B15. The late read window ends at the go cue and sits in the strongest preparatory ramp. ALM's
activity in the last 0.4 s before the go cue rises on both sides, and the plain lick-left trials
subtract the ramp only if the distractor trials ramp alike, which B6 doubts. Check: the late
displacement with the read window moved to 0.5 to 0.1 s before the go cue, and the pre window at
the same offset, to show the number does not turn on the final 0.1 s.

B16. The shuffled-label control cannot fail and the random axis cannot pass. The sham gives a
follow near 0 and a hold near 1 by construction, as the fly protocol says, and the random axis has
an instruction change around 0, so its follow share is a ratio of noise (left ALM early 0.77 the
other way, 5.1 the other way to 8.5). Neither tells whether a behaviourally wrong state would be
caught. Check: a readable non-plan state from the same recording, the mean rate axis (all units
weighted equally), read through the pipeline. It is moved by a pulse and by the go cue's approach
and carries no plan, so it should follow near 1 and sit at the bottom of the plot. If it holds as
much as ALM, the ALM number is not about the plan (T9, T12).

B17. The engine's prior failure on this dataset is a warning about this axis, not another recipe.
D-218 closed D-215 as not a prediction because the engine with no pulse ended 33.4% and 28.2% of
plain lick-left runs on the right against the mice's 15.7%, through a coordinate that held the
plan weakly. The present axis is the same kind of difference axis on the same plain trials, so the
weakness carries over unless B3's check shows otherwise. Document: the protocol cites D-218 and
says what in the present read differs from the D-215 coordinate, if anything does.

B18. The cross-dataset pairing can describe and cannot order. The mouse has no removal here, so the
drive share comes from another task (the fly's or the silencing datasets of Part 1b), another
training, other mice and in the fly another species. The law's ordering is across the states of one
system, and a hold share on Finkelstein's ALM paired with a drive share on Li's or Inagaki's ALM is
two points from two systems placed on one plot. Document: the report says the pairing is a
description, names the task differences (whisker against photostimulus detection, tactile against
optogenetic instruction, distractor-trained against untrained mice), and places no ordering claim
on the drive axis for the mouse. vS1 has no drive share anywhere, so the mouse's law plot has one
state with both numbers at best.

B19. The threat table's one-session behaviour table is one session, and the flip shares come from
plots. The protocol's reasoning about the late onset (B2) rests on the paper's figures and on S5's
counts, which the lock places in the fit half. Document: the protocol says so and makes no number
from them (T10). The lock keeps the score half's flip shares unseen, so the protocol cannot read
whether its own hold share predicts the lick, and should say that the behavioural check of B2 is
unavailable here by design.

## Can the protocol fail its own prediction, and what matters most

Yes, and the draft already does on the early onset, where ALM follows as much as vS1 (0.91 against
0.91), and fails the positive control late at the interval. That failure is real information: the
displacement read in ALM 0.4 to 0.8 s after a pulse behaves like a sensory response, and the law
has not been tested on a plan. The one change that matters most is B1 together with B2: read the
Full distractor on the lick-right trials as well, with the displacement in 0.1 s bins to the go
cue. If the pulse moves ALM toward the middle on both sides, or if the early displacement decays
before the go cue, the numerator is not a follow and the hold share should be reported as not
measurable on ALM by this recipe, with that reason, rather than as a low hold that the law then
fails. Without that read, every other fix adjusts a number whose meaning is not yet fixed.
