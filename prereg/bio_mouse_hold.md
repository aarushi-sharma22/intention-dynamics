# The hold share in the mouse: Finkelstein 2021, the fit half, exploratory

Status: rehearsal of the recipe's hold share on the mouse (D-383, Part 1c), exploratory, as fixed
after the threat audit and the one round of fixes of 11 December 2026. Not registered. The data
are partly read (D-188 to D-194, D-215, D-219, D-227), so every number here is exploratory. The
lock of D-172 and D-188 stands: the score half of the distractor trials in the motor cortex
sessions stays unseen, and this protocol reads the fit half alone. No outcome of a distractor
trial is read, the lock masking them, and no lick event is read. The outcomes of plain trials are
open (D-194) and are read for the axis fit and the plan criterion only.

## The data

Finkelstein, Fontolan, Economo, Li, Romani and Svoboda 2021, Nature Neuroscience 24, 843, DANDI
000060. 98 session files in nine mice, each file one area: left ALM, right ALM or left vS1, as its
electrode table names it. Mice learn to lick right after a photostimulus to left vS1 in the sample
epoch and to lick left after none, then wait through a 2 s delay to an auditory go cue. On most
trials a second vS1 pulse, the distractor, comes at a fixed time, and the Full distractor has the
instruction's own power and duration. The loader and its notes are
`src/intention/bio/data/finkelstein2021.py`, the processed sessions
`data/processed/finkelstein2021/`, the lock `prereg/bio_phase1_finkelstein_heldout.tsv`.

The paper split its mice into distractor-naive and distractor-trained, and no file says which
mouse is which, so the sessions pool the two groups. The record lists the sessions by mouse.

## The system, its states and its labels, fixed before any number

The system is the mouse holding a lick plan through the delay. The task defines the goal as the
instructed lick, and under D-376's rule 2 the goal state is the choice signal in the anterior
lateral motor cortex, ALM, the state the authors read the plan from, taken separately in the left
and the right hemisphere, since each session records one, and reported as two states. The
comparison state is the sensory cortex signal in left vS1, the area the instruction and the
distractor both enter. Two readable non-plan axes are read beside them as comparison axes: the
light axis in ALM, fitted on the instruction's pulse exactly as vS1's axis is, and the mean rate
axis, every kept unit with the same weight. The negative control state is a random axis in the
same units. Every recorded state the deposit offers is in
`reports/bio/hold_drive_law/phase1/mouse.md`, section 4.

The waiting period is the delay, from its start to the go cue. The conflicting input is the Full
distractor on lick-left trials, where it argues for the other lick, early in the delay at 1.6 s
before the go cue, 0.4 s into the delay, and late at 0.8 s before the go cue, 1.2 s in. The
original input of the same strength is the lick-right instruction, a pulse of the same power and
duration at 2.5 s before the go cue. Both are 0.4 s long. The same strength is a statement about
the laser, not about the drive the state received: the instruction arrives before any plan exists
and the distractor arrives on a formed plan, and the paper's own claim is that the same pulse is
gated by epoch.

What the mouse can test. The ordering the law predicts, ALM holding above vS1, is what the site of
the light predicts before any plan exists: vS1 is the tissue the laser excites, so its follow is
one evoked response over another in the same cortex, and any downstream area attenuates. It is
also this paper's own published finding, that ALM's response to a late distractor is gated while
vS1's is not. So a pass here reproduces the anatomy and the paper and is not evidence for the law
beyond that, as the fly's T8 says of the fly. The hold share is of the lick-left plan alone, since
nothing in the deposit pushes a lick-right plan the other way. On a lick-left trial the mouse has
no event marking the delay, so the early onset tests plan formation under an ambiguous instruction
and only the late onset tests holding.

The law's prediction, written before any number: the goal state, ALM's choice signal, sits above
the sensory signal on hold in both hemispheres at the late onset, and the early onset is described
beside it. The declared test is in the verdict section. What breaks it: an ALM follow share not
below vS1's by the ordering rule, or a goal state the admission test does not place as a plan
state.

## The read

Units. Every unit a session holds, single and multi, counts as recorded on a trial when the
trial lies between its first and its last spike. A unit enters when it was recorded over at least
95% of the trials the protocol uses, and the trials used are then those every entering unit was
recorded on, so no unit is read as silent where it was not recorded. A session enters with at
least 5 such units, the authors' own floor. Each unit's rate in a window is its spike count over
the window's length, standardised by the unit's mean and standard deviation over the delay
window on the axis half of the plain trials, the deviation floored at 1 Hz. The spikes of the
score half's trials enter the span rule, as the existence of a spike on a trial, and the median
delay start is taken over all trials. No position and no outcome of a score-half trial enters any
number.

Trials. Plain trials are the trials with no distractor and the instruction unchanged, with a
finite go cue and delay start and a delay within 0.05 s of 2 s, whatever their outcome, so that
the plain groups and the distractor groups are selected by the same rule, trial type and timing,
and neither by a column the lock closes. Distractor trials are the lick-left trials with a Full
distractor at the early or the late onset, in the fit half of the lock for the ALM sessions and in
the same seeded split applied to the vS1 sessions, which the lock does not list. The vS1 halves
are unlisted and unhashed, their fit-half trial ids are written into the record, and S2's score
half was read by the scout (D-172), so no vS1 score can ever use it. A distractor trial is used
only when its distractor sits within 0.05 s of its named time before the go cue. That tolerance is
a selection on behaviour, since a delay restarted by an early lick moves the go cue, so the
record carries the count it drops per session and onset, and the numbers with those trials read
too are reported beside. The lick-right trials with a Full distractor at the same onset in the fit
half are read for the two-sided check below.

The halves. The plain trials of each session are split by a seeded permutation within instructed
side, half to the axis half and half to the denominator half. Every axis is fitted on the correct
trials of the axis half, the authors' own choice, so the axis reads the lick that was made and
not the instruction alone. Every number is read on the denominator half, every outcome kept, and
on the distractor trials, which no axis saw. This meets D-376's rule 1. The numbers under a second
split seed are reported beside as a stability check.

The axes. The choice axis in an ALM session: each unit's mean standardised rate on lick-right less
lick-left correct axis-half trials over the delay window, the vector normalised to unit length.
The sensory axis in a vS1 session: the same difference over the instruction's pulse, 2.5 to 2.1 s
before the go cue. The light axis in an ALM session: the same difference over the pulse, the axis
along which ALM carries the light, with its cosine against the choice axis reported. The mean
rate axis: every kept unit with the same weight. The random axis: one draw of standard normal
weights per session, normalised, seeded by the session's name. A trial's position on an axis is
the weighted sum of its units' standardised rates in a window.

## The hold share

Windows relative to the go cue. The read window after an input at onset o is o plus 0.4 to o plus
0.8 s, the pulse over and before the next event: early distractor 1.2 to 0.8 s before the go cue,
late distractor 0.4 to 0 s before it, instruction 2.1 to 1.7 s before it. The pre window is the
0.4 s before the onset. The read window's end is set by the go cue, which comes 0.8 s after the
late distractor, so the state is read 0.4 to 0.8 s after each input, the same lag for all three.
The lag is the go cue's, not the state's, so the distractor's change is also reported as a time
course in bins of 0.1 s from its onset to the go cue, and at the early onset, where 1.6 s are
available, as the persisting change over 1.2 to 1.6 s after the onset against the read window's
change. A state whose persisting share's interval lies below 1 is marked as decaying, its follow
share is then an upper bound and its hold share a lower bound.

Per trial the displacement is the position in the read window less the position in the pre
window. The distractor's change in a session: the mean displacement on the distractor trials less
the mean on the denominator-half plain lick-left trials, at the same windows. The instruction's
change, the denominator D-376 names: the mean displacement at the instruction's windows on
denominator-half lick-right trials less lick-left trials. The follow share of an area is the mean
over its sessions of the distractor's change over the mean over the same sessions of the
instruction's change, early and late, a ratio of means and not a mean of ratios, since a
session's instruction change can sit near 0 and a ratio taken there says nothing (seed threat
1). The hold share is 1 minus the follow share, a display transform: the test runs on follow
shares and their differences, and a state whose follow interval contains 0 or 1 is marked as not
distinguishable from no following or from full following. The pre-window difference between the
distractor trials and the plain trials, before the distractor, is a gate (below).

The two-sided check. The Full distractor's displacement on the fit-half lick-right trials, less
the plain lick-right trials' at the same windows, signed so that a move toward lick-right is
positive. A state that follows the input moves toward lick-right on both sides or not at all on
the right. A state whose lick-right interval lies below 0 moves toward the middle on both sides,
is being disturbed and not instructed, and its hold share has no reading (D-218's finding).

Beside it, the same-time denominator: the lick-right less lick-left separation of positions in
the read window itself on the denominator half, which asks how far toward the other plan the
distractor moved the state at that moment. It is reported and not tested. The tested denominator
is the instruction's change at the same lag, declared here before the rerun.

The unit of resampling. Sessions of one mouse share the animal, its training and the probe, so the
test's interval comes from a cluster bootstrap over mice, 1,000 resamples, a resample drawing mice
with replacement and keeping every session of a drawn mouse, numerator and denominator from the
same draw, an interval needing at least 5 mice. The interval over sessions is reported beside, and
so are the ratio over mouse means and the mean of the session ratios, for comparison and not for
the test. The lower end of a 90% interval above 0 is a one-sided test at 5%. A session enters
with at least 10 trials in each plain group, at least 10 correct trials per side in the axis half,
and at each onset it contributes to.

Sensitivity rows, each a rerun of the whole recipe with one constant changed, reported beside the
registered numbers and never tested: the standard deviation floor at 0.5 and 2 Hz, the unit floor
at 10, a second split seed. From the registered run itself: the denominators on responded trials
alone (the draft's selection), the distractor trials the tolerance dropped read too, the follow
share with each session left out, and right ALM without S5, the session whose distractor
outcomes the scout read.

## The controls and the admission

The permutation null. Per session and onset the distractor and plain labels are permuted 200
times over the pooled trials with the group sizes kept, giving 200 null changes with the real
change's variance. Per area the null follow share of each permutation is the mean null change
over sessions over the mean instruction change, and the floor is its 95th percentile, the follow
share below which a state cannot be told from no following. This replaces the shuffled-label
sham, whose mean was 0 by construction and which could not fail.

Admission. A state is placed at an onset only when the instruction moved it (its change over
mice with the interval above 0), the distractor moved it beyond the null (the follow share above
the floor), and the two groups did not differ before the distractor (the pre-window difference
over mice with its interval covering 0). A state admitted on these alone is a state the light
moved, which a sensory transient is. The goal state is placed as a plan state only when its axis
also reads the plan: on the denominator half, whose outcomes are open (D-194), the share of plain
incorrect trials whose position in the last 0.4 s before the go cue sits on the side of the lick
made, against the midpoint of the correct trials' two means, pooled over sessions with its
interval over sessions, must have its lower end above one half, and so must the same share on
the correct trials, the second so that an axis whose late sign is inverted cannot pass on the
errors alone. D-196 read 57.2% of errors on the lick's side with the engine's coordinate, and an
axis at that level is the instruction's, not the plan's. The two-sided check must also show no
collapse toward the middle.

Positive control: the sensory signal follows the distractor more than the choice signal late in
the delay. This is the law's own prediction read once and the anatomy of the lit area, so it is an
instrument check and not evidence. It is the ordering rule itself, per hemisphere.

Negative controls: the random axis, read with the same rules, which the admission must refuse,
and the two comparison axes, the light axis and the mean rate axis, which the pulse moves and
which carry no plan. The goal state's hold share means something only where it sits above the
comparison axes' hold shares.

The ordering rule. Per hemisphere at the tested onset, vS1's follow share less ALM's, each
resampled over its own mice, ordered when the lower end of the interval lies above 0. The late
less early difference within ALM is read paired, within the sessions holding both onsets,
resampled once for both, over mice and over sessions, and described.

## The threat audit

Three fresh reviewers read the protocol and the code, opened no data, and wrote their threats:
`reports/bio/mouse_hold/threat_audit/statistics.md` (S1 to S27),
`instrument_and_data.md` (I1 to I22) and `behaviour_and_task.md` (B1 to B19). The table merges
them with the seed threats of D-377 and Aarushi's two cautions from the inventory: the plan
coordinate read the plan weakly here (D-196), and the D-215 run closed as not a prediction
(D-218). One round of fixes, made all at once on 11 December 2026 after the draft run of the same
day, then one rerun, `reports/bio/mouse_hold/final/`. The draft's record stays in
`reports/bio/mouse_hold/draft/`. The twins are `scripts/bio/mouse_hold_twins.py`, planted at
the level of positions on an axis in sessions shaped like the read half, 23 arms of 1,000
datasets, read with the protocol's own estimators, estimated at 2,360 s single process, run on
three workers, records under `reports/bio/mouse_hold/twins/`.

Constants changed after the draft, with the reason: the plain groups take every outcome and a
delay filter (M5, M18), the axis is fitted on correct trials (M2), the denominators keep every
outcome (M5), the permutation null replaces the sham (M7), the pre-window gate, the plan
criterion and the two-sided check enter the admission (M5, M2, M15), the interval is over mice
(M10), the light and mean axes are read (M8), the ordering rule and the declared test are
written (M9), the time course and the persisting share are read (M4), the test onset is the late
one (M14). No window, floor or tolerance changed.

| id | threat | from | check | result after the fixes | fix |
|---|---|---|---|---|---|
| M1 | the ordering is anatomy and the paper's own finding: vS1 is the lit tissue, ALM attenuates, and the paper reports the gating (T7, T8, T10, T13) | S1, S9, B11, I9 | document, and the light axis in ALM as the readable axis the pulse moves | the light axis in ALM moves with the pulse (left ALM, late: 3.8 to 4.8 in the four bins under the light, then 0.8 to 0.2 the other way) and its cosine with the choice axis is 0.17 (0.10 to 0.24) on the left and 0.33 (0.27 to 0.39) on the right, so the choice axis is mostly not the light's | the law section says the mouse tests the ordering on hold alone, that the ordering is what the site of excitation predicts and what the paper found, and that a pass is not evidence beyond that |
| M2 | the admission admits a sensory transient as a goal state, and the choice axis reads the instruction rather than the plan here (D-196, D-218) | S2, S3, I10, B3, B17 | the plan criterion on open plain outcomes, the axis fitted on correct trials | left ALM sorts 64% of 221 denominator-half errors to the lick's side (59 to 69) and 86% of the correct trials, placed as a plan state. Right ALM sorts 51% of 92 errors (43 to 61), not placed. vS1 sorts 61% of errors but 33% of correct trials, its late sign inverted, not a plan axis | the plan criterion is in the admission, with the correct-trial condition, and the axis is fitted on correct trials |
| M3 | the verdict depends on the denominator, the instruction's change at the same lag or the separation at the same time (T2) | S4, B13 | both in one table, the tested one declared | same lag, tested: left ALM late 0.83, right 0.94, vS1 1.00. Same time, described: 0.47, 0.31, and vS1 below 0 (2.0 the other way), so vS1 has no same-time reading | the same-lag denominator is declared before the rerun, and the protocol says the same strength is the laser's |
| M4 | the lag is the go cue's, a transient the network repairs reads as following (T4, T5) | S5, B2, I8 | the time course in 0.1 s bins, the persisting share flag, twin_transient | in ALM the distractor's change rises toward the go cue and does not decay: left ALM late 0.38 in the first bin to 1.28 in the last, early 0.5 to 1.9 with a persisting share of 1.48. The vS1 course is 56 to 70 under the light, 6 to 9 after it, 3 the other way at the end. Twin twin_transient: a planted response that decays with a time constant of 0.2, 0.5 or 1.0 s reads 0.37, 0.67 or 0.82 of a planted full follow at the 0.4 to 0.8 s lag, and the decaying flag catches it on 98%, 100% and 100% of datasets at the early onset, so a transient would have been flagged and was not | the persisting share and the decaying flag are in the recipe |
| M5 | the two groups differ before the distractor: plain trials were selected on a response, distractor trials on nothing, a third of them from a disengaged mouse (T3) | I1, B6, S6, I19, I22 | the same selection rule for both groups, the pre-window gate, the responded-only denominators beside, twin_group_offset, twin_disengaged | with every outcome in both groups the pre-window differences at the late onset cover 0 in every area: left ALM 0.07 the other way (0.29 the other way to 0.09), right 0.01 (0.07 the other way to 0.15), vS1 0.10 (0.10 the other way to 0.35). The responded-only denominators read 0.70, 0.59 and 0.79 against 0.83, 0.94 and 1.00, so the draft's lower follow shares came from the selection. Twin twin_group_offset: a distractor group offset by 0.5 or 1.0 that relaxes toward the ramp with no distractor effect reads a follow of 0.21 or 0.42 the other way, and the pre-window gate refuses it on 94% and 100% of datasets (admitted on 0.0%, upper end 0.4%). Twin twin_disengaged: a 30% share of distractor trials with no plan and a lower level, following fully while the rest follow 0.3, reads 0.51, so a disengaged mixture biases the follow share toward following, and the gate refuses it on 86% of datasets through the level. With no offset planted the gate wrongly refuses 19 to 23% of datasets, the price of an interval over 5 mice that is too narrow (M10) | the rule and the gate are in the recipe |
| M6 | the onset tolerance drops the distractor trials on which the distractor provoked an early lick | I2, B7, S22 | the counts dropped per session and onset, the numbers with those trials read | dropped: left ALM 7 early and 8 late of 444 and 527, right 1 and 4, vS1 6 and 7. With them read the follow shares are 0.83 against 0.83, 0.90 against 0.94 and 0.89 against 1.00 | the counts are in the record and the tolerance is named a selection on behaviour |
| M7 | the shuffled-label sham cannot fail, its mean is 0 by construction (T12) | S7, B16, I20 | the permutation null with matched group sizes and its floor | floors at the late onset: left ALM 0.15, right 0.44, vS1 0.18. Every state's follow share lies above its floor | the null replaces the sham and the floor is in the admission |
| M8 | the random axis is unreadable, so it is not a negative control (T9) | S8, B16, I20 | the mean rate axis and the light axis as readable non-plan axes | the random axis is never admitted, its instruction change covering 0 in every area. The mean axis is admitted in left ALM late with a follow of 1.19 (0.61 to 1.84), in vS1 0.97 (0.79 to 1.28), and not in right ALM, where its instruction change covers 0. The light axis in left ALM late reads 0.37 (0.16 the other way to 0.63) and fails the pre-window gate (0.51, 0.20 to 0.91) | both comparison axes are in the recipe, and the goal's hold must sit above the mean axis's: left ALM late 0.17 against 0.19 the other way by point, the intervals overlapping |
| M9 | no ordering rule with an interval, no power, the positive control pools the hemispheres (T14) | S10, S11, S21, B14, I14 | the ordering rule per hemisphere over mice, the declared pass logic, twin_order | vS1 less left ALM at the late onset 0.17 (0.11 the other way to 0.55), vS1 less right ALM 0.07 (1.12 the other way to 0.65), neither ordered. Twin twin_order at the read half's spread: a planted 0.7 against 0.9 is ordered on 38%, 43% and 52% of datasets at 12, 14 and 20 sessions in 5 mice, a planted 0.5 against 0.9 on 77%, 82% and 92%, and the null 0.8 against 0.8 on 7.0%, 9.9% and 8.4% over mice (4.8%, 6.8% and 5.4% over sessions). So the rule has no power for a difference of 0.2 at this size, reaches 80% for a difference of 0.4 from 14 sessions, and its false alarm over 5 mice is 7 to 10%, above the 5% the interval names | the rule and the verdict logic are written |
| M10 | the protocol named mice as the unit while the code resampled sessions | S12, S13 | the cluster bootstrap over mice as the test's interval, sessions beside, twin_coverage | over mice left ALM late 0.67 to 1.02 against 0.66 to 1.07 over sessions. The early onset has 3 to 4 mice in every area, no interval over mice. Twin twin_coverage: the 90% interval over mice covers a planted 0.7 on 78%, 77% and 80% of datasets at 5, 6 and 8 mice with a mouse effect of 0.15, and the interval over sessions on 83%, 81% and 82%, so both are too narrow at this size and a lower end above 0 is a one-sided test at about 10%, not 5% | declared, and the early onset is described |
| M11 | the ratio of means weights sessions by their denominators, one large session or one with known outcomes (S5) can carry an area, and null-axis sessions enter with their sign (T1, T7, T15) | S14, S15, S16, S17, B10, I3 | leave one session out, right ALM without S5, the mean of session ratios and the ratio over mouse means beside, twin_dominant, twin_null_axis | left ALM late with each session out runs 0.75 to 0.89, right 0.69 to 1.20, vS1 0.89 to 1.13. Right ALM without S5 1.00 (0.44 to 2.50). The mean of session ratios: left 0.93, right 9.0 (one denominator near 0), vS1 0.0. Sessions with an instruction change below 0 on the held-out half: 1, 1 and 2. Twin twin_dominant: one session with five times the others' denominator and a follow of 1.0 among sessions at 0.3 reads 0.48 by the ratio of means and 0.37 by the mean of ratios, and leaving one session out moves the read from 0.30 to 0.53, so the leave-one-out range is the check that shows it. Twin twin_null_axis: with 20% or 40% of sessions reading no instruction the ratio of means stays at 0.70 and 0.72 for a planted 0.7, its spread rising from 0.17 to 0.27 to 0.32 | reported, the ratio of means stays as declared |
| M12 | the hold share leaves 0 to 1 (T22) | S18 | the flag | every late follow interval contains 1: left ALM 0.67 to 1.02, right 0.49 to 2.14, vS1 0.81 to 1.29, so no state is distinguishable from full following | the flag and the sentence in the hold section |
| M13 | forking paths: 96 cells, four estimators, two denominators, and the fixes after the draft was seen (T7) | S19, I21 | document | the constants changed are listed above with their reasons, the draft's record is kept, the test's cells are declared: hemisphere by hemisphere, the late onset, the same-lag denominator, mice, the ratio of means | document |
| M14 | the early onset has 3 to 4 mice, tests plan formation under an ambiguous instruction, and "more so late" compares populations | S20, B4, B9, I12 | the test onset declared late, the late less early difference paired within sessions | paired within the sessions holding both onsets, early less late: left ALM 0.26 (0.01 the other way to 0.49), right 0.61 (0.08 to 1.91), over sessions, so ALM follows less late than early. Over mice not measurable | the prediction is tested at the late onset, the early onset described |
| M15 | the displacement in ALM may be a collapse toward the middle, and the hold is of the lick-left plan alone (D-218) | B1, B5 | the two-sided read on the fit-half lick-right distractor trials | at the late onset the lick-right change is 0.06 the other way (0.25 the other way to 0.17) in left ALM and 0.04 the other way (0.49 the other way to 0.29) in right ALM, no collapse, and 3.8 (2.4 to 5.0) in vS1, the light driving it further. Early, 0.28 the other way in left ALM over 373 trials, not measurable over 4 mice | the two-sided check is in the admission, and the law section says the hold is of one plan in one direction |
| M16 | distractor-naive and trained mice are pooled, the group is not in the files, and 51 of 98 sessions drop by design | S24, B8, I12, I13 | document, the sessions by mouse in the record | the record lists each area's sessions by mouse and every dropped session with its reason. 47 sessions have no Full delay distractor on lick-left trials, 2 drop at the unit floor, the rest at the trial floor | document |
| M17 | the unit span is inferred from spikes, few kept units weigh as much as many, multi-units and the 1 Hz floor reweight areas differently (T1) | I3, I4, I5, S23 | sensitivity: the floor at 0.5 and 2 Hz, the unit floor at 10 | floor 0.5 Hz: left ALM late 0.84, right 1.01, vS1 1.01. Floor 2 Hz: 0.82, 0.79, 0.94 (vS1 then fails the pre gate). Unit floor 10: 0.88, 0.94, vS1 0.97 over 4 mice, no interval. The verdict is the same under each | reported |
| M18 | nominal times and powers from documents, trials with odd delays, the Full power never compared with the instruction's (T10) | I6, I7, I18, S26, B13 | the delay filter with its counts, document | the filter drops 104, 34 and 52 plain trials in the three areas. The processed files hold no instruction power, so the power comparison is not done and the premise rests on the labels and the two scouted files (T-F03) | the filter is in the recipe, the comparison is stated as not done |
| M19 | vS1 is read after its light, not under it, and its late sign is inverted | B12, I8 | the course, the same-time separation | the vS1 course reads 56 to 70 under the light and 6 to 9 after it, and its same-time separation is 2.0 the other way, lick-right trials sitting below lick-left in the delay | documented, vS1 is read where every state is read, after the pulse |
| M20 | the score half's spikes enter the span rule, the vS1 halves are unlisted, S2's score half is scout-read | I16, I17, S15 | document, the fit-half ids in the record | the ids are in `numbers.json.gz` per session | document |
| M21 | the area is a note from the electrode table, no histology, 97 sessions in the paper against 98 files | I15 | document | no unit is selected by depth or layer | document |
| M22 | the halves rest on one seed, and the settle curve was in-sample (T3) | S25 | the second split seed | under the second seed left ALM late reads 1.01 (0.82 to 1.40) and fails the pre gate (0.33 the other way), right ALM reads the plan (64%) and 1.04 (0.68 to 1.60), vS1 0.96. The standing of the two hemispheres swaps and the verdict stays no pass | reported, the in-sample settle curve is dropped for the held-out time course |
| M23 | the cross-dataset pairing describes and cannot order, and D-218 can repeat | B18, S27 | document | the report pairs as a description only | document |
| M24 | the behavioural check of the hold share is unavailable by design, the score half unseen | B19 | document | stated | document |

## The verdict rule (D-377) and the declared test

The recipe is ready for registration in the mouse only when every threat is checked or excluded,
both controls behave, and each number's interval is narrow enough to order the states. A number
that fails is reported as not measurable in the mouse, with the reason.

The declared test, written before the rerun: at the late onset, in each hemisphere, the ALM
choice signal is placed as a plan state (admitted, reading the plan, no collapse toward the
middle), and vS1's follow share less ALM's has its interval over mice above 0. Both hemispheres
ordered: pass. One: split, described and not passed. Neither: fail. An ALM state not placed as a
plan state has no reading of its hold share by this recipe.

The result of the rerun of 11 December 2026. Left ALM is placed as a plan state and is not
ordered above vS1: follow 0.83 (0.67 to 1.02) against vS1's 1.00 (0.81 to 1.29), difference 0.17
(0.11 the other way to 0.55). Right ALM is not placed as a plan state, its axis sorting 51% of 92
error trials to the lick's side, so its hold share has no reading. Every state's follow interval
contains 1. No pass. The hold shares, display transforms of the follow: left ALM 0.17 (0.02 the
other way to 0.33), right ALM 0.07 (1.14 the other way to 0.51), vS1 0.00 (0.29 the other way to
0.19). Under the second split seed the two hemispheres swap standing and the verdict stays no
pass (M22).

The twin batch ran on 11 December 2026, 23 arms of 1,000 datasets in 14 minutes 36 seconds on
three workers (estimate 2,360 s single process): 10 arms pass, 9 fail and 4 are reported. The
estimators read a planted full follow as 1.00 and nothing moved as 0.00 with a false admission of
3 to 4%, the gate refuses a planted group offset, and the decaying flag catches a transient. The
failures are the test's size: the ordering rule has 38 to 52% power for a difference of 0.2 at
12 to 20 sessions in 5 mice, the 90% interval over mice covers the truth on 77 to 80% of
datasets, and the null is ordered on 7 to 10%. So the mouse at this size cannot order two
states 0.2 apart, which is the gap the data show, and the rehearsal's result is that the hold
share is not measurable in the mouse by this recipe at this size, with that reason. A pass here
would in any case have reproduced the anatomy and the paper.

## What this pairs with

The mouse has no drive share on these states, nothing being removed in this deposit. The report
pairs this hold share with Part 1b's drive share only as a described cross-dataset synthesis,
never a test, and says plainly how the two tasks differ. The within-species alternative, an ALM
drive share from the silencing datasets the inventory lists, has not been computed under the
recipe and shares no session, mouse or task with this one.

## The order

The threat audit, three fresh reviewers. The one round of fixes, each written beside its threat.
The rerun, the sensitivity rows and the twins in one batch, one time estimate first. The verdict
and the report for her look.
