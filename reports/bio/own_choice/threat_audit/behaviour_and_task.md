# Threat audit of the goal test, version 2: behaviour and task

Reviewer: behaviour and task, fresh context, 11 December 2026. Read: `prereg/bio_goal_test_v2.md`,
ledger rows D-376, D-383, D-385, D-387 and D-388, `prereg/bio_mouse_hold.md` with its threat table
and the earlier B1 to B19 of `reports/bio/mouse_hold/threat_audit/behaviour_and_task.md`,
`prereg/bio_mouse_drive.md`, the phase 1 reports for the mouse and the fly, the task and outcome
sections of the five mouse data cards, `docs/bio/scouting_mussellspires2024.md`, the fly audit's
B1 to B20 in `reports/bio/fly_hold_drive/threat_audit/behaviour_and_layout.md`, and the design
constants of `scripts/bio/fly_hold_drive.py` and the share functions of
`scripts/bio/mouse_drive.py`. No data file was opened and no script that reads data was run. The
numbers quoted below are the ones those documents already carry, every one exploratory.

The question asked of each item: how could the task and the animal's behaviour make the own-choice
share, or the drive share, mean something other than what the claim needs, which is that a state
at the end of the wait carries the animal's own choice rather than the input, and that removing it
costs goal-matching actions. The mouse hold's B1 to B19 and the fly audit's B1 to B20 are not
repeated. Where one of them bites the new recipe it is named and extended.

## The eight seed threats

### 1. A mistake can come from misreading the input

The own-choice share reads a state on trials where input and behaviour disagree. If the animal
misread the input, a sensory state that faithfully carries the misread input sides with the
behaviour for an honest reason, and the share calls it a choice.

Finkelstein 2021. The instruction is a light pulse into left vS1 for lick right and nothing for
lick left, in "mice trained to detect optogenetic stimulation of the vibrissal sensory cortex".
This is a detection task, so on a right-instructed error the mouse missed the pulse, and on a
left-instructed error it reported a pulse that was not there. A state that stores "a pulse was
detected" reads lick-left on a miss and lick-right on a false alarm, which is exactly the
behaviour-matching value in both cases. The draft says this for vS1 alone. It holds for ALM as
well, since in a detection task the detection signal and the plan signal are the same quantity at
the end of the delay, and the mouse hold's B3 and M2 already found the ALM axis here reads the
instruction about as much as the plan. A misread cannot be told from a choice in any of the three
Finkelstein states. The report should say so, and should give the share by instructed side, since
misses and false alarms are different behaviours.

Chen 2021 and Li 2016. The input is a pole position on the whisker pad. A misread pole is possible
and no sensory area is recorded, so a misread cannot be told from a choice. The one handle is
indirect: in Chen's reversed tasks the errors made by the old mapping are rule errors and not
misreads, and if the share is the same in the standard and the reversed sessions, misreads are
not what drives it. That is a described comparison across sessions, never a test.

Inagaki 2019 and DANDI 000363. The input is a sound, inferred in Inagaki and high or low tone in
000363. ALM alone is recorded, so a misread cannot be told from a choice. One indirect handle
exists in Inagaki's random-delay sessions: a misread happens in the sample and does not depend on
the delay, while a forgotten cue does, so the share plotted against delay length separates the two
error kinds only if they give different shares, which nothing guarantees. It can be described.

The fly. The input is the bar, and the compass is the state that reads it, so for EPG a misread is
the state itself and the question dissolves. For FC2 the misread is a bar the fly cannot see well.
T29 of the fly audit found the compass follows a jump 0.60 with the bar within 135° of the front
and 0.07 with it behind. A disagreeing frame with the bar behind the fly is a frame where the
input is poorly read, and a compass that has not updated sits where it was, near the goal. The
draft does not restrict the disagreeing frames to the bar in front. This can be told apart, by
restricting the frames and reporting both reads (B12 below).

### 2. States close to the movement side with the choice by construction

The mouse states are read in the last 0.4 s before the go cue. Early-lick trials are out by the
trial rule, but a lick is the only movement the trial table records. Jaw, tongue, nose and whisker
movements before the go cue are choice-correlated in these tasks and ALM carries them. What the
datasets offer: Li 2016 has a lick photodiode trace on every trial, 000363 has lick times and video
tracking of jaw, nose, tongue and whisker, Finkelstein has lick events, Inagaki has a first-lick
time and no trace, Chen has no lick record at all. Every one of these is named and not read by the
draft, and the lick times and events are locked where outcomes are. A trace read before the go cue
reveals no outcome, so a described check on Li's trace and 000363's video in the read window on
the fit half's undisturbed trials is possible under a ruling, and without one the plan cannot be
told from its first movement in any mouse dataset. The 0.8 to 0.4 s window is the draft's only
check, and it is a weak one, since a preparatory posture can be held through the whole delay.

The one behavioural handle that needs no new read is Inagaki's random-delay sessions. With delays
from 0.3 to 5 s the go cue cannot be anticipated, so a movement timed to the go cue cannot sit in
the last 0.4 s there, while in the fixed-delay sessions it can. The same ALM state read in both
kinds of session, with the share reported for each, tells an anticipatory movement from a plan to
the extent the two shares differ. The draft folds both into one Inagaki number.

The fly moves throughout. In closed loop the bar moves only when the fly turns, so every off-goal
excursion begins with the fly's own turn away and ends with its turn back, and both are movement.
The draft's first-half rule removes the turn back and keeps the turn away. The share by fifths of
the excursion, and on frames where the yaw velocity is small, tells a goal signal that is steady
through the excursion from a turning signal that is strongest at its ends (B10).

### 3. Few disagreeing trials and small denominators

Per dataset, the disagreeing trials are the plain errors. The mouse hold's final record gives the
scale for Finkelstein: 221 denominator-half errors in left ALM over about 40 sessions and 92 in
right ALM, so a handful per session. Inagaki's sessions table shows 30 to 90 errors a session, and
000363's fit half at 0.82 correct gives tens per session. Chen's are many and fully read. The
shares are not clamped, so with three errors in a session a single trial far off the axis gives a
session mean of 3 or minus 2, and the number is a mean over sessions weighted by error counts. The
twins "few trials" and "small denominator" cover the statistics. What they do not cover is the
behaviour behind the counts: the sessions with the most errors carry the most weight, and those
are the sessions where the mouse performed worst, so the number leans on the sessions where an
error is most likely a lapse or a disengaged lick rather than a choice against the input (B3, B4,
B19). The separation test guards the denominator with d at least 0.5, which is right.

In the fly the denominator is the angle from bar plus offset to goal plus offset, at least 45° by
the disagreeing rule, so it cannot be small. It can be near 180°, where the signed angle's sign is
arbitrary and the share flips or explodes (B16). The counts are frames at 5 Hz inside excursions
that last seconds, so the frames are not independent, and the draft's only count floor is five
flies. A fly with one long excursion in one stretch enters with the same weight as a fly with
twenty (B15).

### 4. The axis is fitted on the trials it is tested on

The mouse recipe meets the rule: the axis and the standardisation come from the axis half of the
correct trials, v_L and v_R from the read half, the errors from nothing. The separation test runs
on the read half before any error is read. The unit span rule uses all trials but no outcome.

The fly recipe meets it for the offset, fitted on odd stretches and read on even ones, and fails it
for the goal. The behaviour-matching value is goal plus offset, and the goal is the circular mean
of the bar over the very stretch whose disagreeing frames are read, those frames included. The
excursion pulls the goal toward itself, which shrinks the disagreement, and if the fly changes
goal inside the stretch, which it does every 11 s on median (D-287, 4.4 counted changes a minute
in D-282), the "goal" is a blend of two goals and the frames at the new goal are read as off the
old one. The goal has to come from frames the read does not touch: the stretch's frames outside
the excursion being read, or the 10 s before the excursion begins, with the requirement that the
fly comes back to that goal afterwards, else the excursion is a goal change and is counted as one
(B9).

One more point under this seed is the Finkelstein halves. The mouse hold already split the plain
trials by a seeded rule and read, on the denominator half, that 64% of 221 left ALM errors sit on
the lick's side in the last 0.4 s (M2). That is the own-choice share in all but name, on the same
trials, with a similar axis and the same window. If the own-choice recipe reuses that seed, the
Finkelstein number is not new, and its positive control is already known (B21).

### 5. Trial groups selected by different rules

The draft applies one rule to agreeing and disagreeing trials in each dataset, which is the lesson
of M5. The remaining gaps are per dataset.

000363 carries `auto_water` and `free_water` columns, water given without a lick as a training
aid, marked not read in the card. A trial with water given before a choice can be labelled a hit
without the mouse having chosen. These columns are not outcomes and can be read. Such trials should
be excluded from both groups, with their count reported (B6).

Inagaki's random-delay sessions admit trials with a delay of at least 0.8 s. Error rates rise with
delay (D-197, D-198), so the error group has longer delays on average than the correct group, and
a state that ramps through the delay then sits at a different level on the errors for a reason
that has nothing to do with the choice. The fixed-delay sessions, where every trial has 2 s, do not
have this problem, and the random-delay trials should be stratified by delay or kept as a described
row beside (B5).

Chen and Li carry the authors' performing flag, GoodTrials, which marks disengaged stretches, and
the project's exclusion rules CE5 and E5 use it. The draft does not say whether the flag is
applied. Applied to both groups alike it is fine, and applied to neither it admits the disengaged
stretches into both. It should be named (B4).

The separation test selects sessions, not trials, and by the correct trials alone, so it is not a
group-wise selection. It still selects by behaviour, since a weak separation is what a poorly
performing session gives, and the surviving sessions are the ones with the fewest errors (B19).

In the fly the agreeing frames fit the offset and the disagreeing frames are read, both on walking
frames above the floor. The floor is applied to both, but the FC2 amplitude is not the same on and
off the goal, so the share of frames the floor removes differs between the two groups, and the
surviving disagreeing frames may be the ones where the bump is strong, which may be the frames
where the fly has already turned back (B13).

### 6. A state that carries the choice only through posture or uninstructed movement

This is the route to a false copy. A state that reads a choice-correlated posture during the delay
gets a high own-choice share, and if it has no drive share or a low one it is called a copy, or a
goal in use if its drive share happens to be high because the silenced area also moves the body.
Nothing in the mouse recipe separates a posture readout from a plan. The drive share does not help,
since a posture state and a plan state can both be silenced into a lost lick.

Datasets. In Chen, Inagaki and Finkelstein no movement record exists beyond the lick, so this
cannot be told apart. In Li the lick trace before the go cue, and in 000363 the video tracking in
the read window, could be regressed out of the state's projection on the fit half's undisturbed
trials, a read of behaviour before the go cue that reveals no outcome, under a ruling. Without it,
the one internal check is a readable non-plan state through the same pipeline, the mean rate axis
over the same units as the mouse hold's M8 used. If its own-choice share is high, the recipe reads
movement in that session, and the goal state's share means nothing more (B22). In the fly the
posture is the turn, and T28 found the compass moves with the fly's own yaw. The share on
low-yaw frames and by angular velocity tercile is the check (B10).

### 7. Silencing that spreads or is repaired, and behaviour at ceiling or chance

The drive share is read on 000363's late bilateral ALM light at 5.5 mW and Inagaki's early
bilateral light at 0.2 and 0.3 mW. D-388's fix 7a labels each from the paper's methods. Behaviour
adds one thing the methods cannot: Inagaki's own finding is that after early bilateral silencing
the activity recovers toward the correct endpoint on most trials, the recover class D-131 kept,
and the exploratory drive share of 0.26 to 0.30 says that about seven tenths of the margin over
chance survives a removal that took out both hemispheres. A removal that the system recovers from
is repaired from another store by definition, whatever the methods call it, so the "full removal"
label for Inagaki early is contradicted by the dataset's own behaviour. A copy verdict in Inagaki
would rest on a floor, not a drive share, and the claim's part three could not be read there
(B17). The same question stands for 000363 late, where the light runs to the go cue and leaves no
time to recover, which is the better case for a full removal.

Ceiling and chance. Control performance is 0.79 to 0.82, below ceiling. Chance is 0.5 for a mouse
with no bias, and Inagaki's silencing costs licks on one instructed side only, so the mean of the
two sides (fix 7c) is the right primary and the draft has it. The no-response trials are the open
behavioural question. Late silencing in 000363 raises the no-response rate from 13% to 17%, and a
no-response can be a lost goal or a suppressed lick. Lick times would tell them apart by latency,
and they are locked. The responded-only rule assumes the no-response trials are missing at random
with respect to what the lick would have been, and the counted row assumes they are all lost
goals. Neither can be checked here, and the report should say the truth lies between (B18).

For the own-choice share, a session at chance has errors that are not choices against the input
but coin flips, and the draft has no performance floor. The separation test may still pass in such
a session because the correct trials, half of them, still separate. A session floor on the
read-half correct share, fixed now, applied to sessions and not to trial groups, is needed (B19).
The fly's FC2 drive share took 0 of 17 readable landings and is carried as not measurable, which
is the right reading of a ceiling of a different kind.

### 8. The three kinds are assigned by thresholds chosen after seeing the numbers

The thresholds, 0.5 and 0.1, are fixed before any own-choice share exists. They are not fixed
before every related number exists. Known now: the drive shares of 0.30 (000363 late) and 0.26 to
0.30 (Inagaki early), so 0.1 is a threshold both known values clear with room. Known now: 64% of
Finkelstein's left ALM errors and 57 to 59% of Finkelstein's and Chen's errors on the engine's
coordinate sit on the lick's side (M2, D-196), which is the own-choice share's direction and rough
level, and 0.5 sits below it. Known now: the fly's FC2 follow share of 0.12 and EPG's 0.69. None of
this makes the thresholds wrong, and 0.5 as the midpoint and 0.1 as a tenth of the margin are
natural choices. It does mean the report should say which numbers were known when the thresholds
were set, and should carry a sensitivity line with the kinds under 0.6 and 0.4 on the own-choice
share and 0.2 on the drive share, described and not tested. The "kinds" twin plants pairs far from
the thresholds, (0.8, 0.3), (0.8, 0.0), (0.2, 0.0). Pairs near them, (0.55, 0.12) and (0.45, 0.08),
are the ones that show whether the intervals, not the points, assign the kind, and should be added.

## The threats from behaviour and task

| id | threat | datasets or states | check | draft covers |
|---|---|---|---|---|
| B1 | Finkelstein is a detection task, so a right-instructed error is a missed pulse and a left-instructed error a false alarm, and a state storing "pulse detected" matches the behaviour on both for an honest reason, in ALM as much as in vS1 (seed 1) | Finkelstein, left ALM, right ALM, vS1 | argument from documents, plus the share by instructed side with the error count per side, and a sentence that no Finkelstein state's own-choice share separates detection from choice | partly, vS1 only |
| B2 | side bias puts most errors on one instructed side, so the number is the share in one direction, and a state that holds the biased default sides with the behaviour on the biased side by construction | every mouse dataset, Inagaki's side asymmetry already seen in the drive share | per-side shares and the mean of the two sides as the primary, as fix 7c did for drive, with the error count per side per session, and a planted twin with an 80 to 20 error split and a state whose share differs by side | no |
| B3 | weighting sessions by error count hands the number to the worst sessions, where errors are lapses and disengaged licks rather than choices against the input (seed 3) | every mouse dataset | the unweighted mean over sessions beside, the share plotted against the session's read-half correct share, and leave-one-session-out | no |
| B4 | errors cluster late in a session and in disengaged stretches, and the performing flag that marks those stretches (GoodTrials in Chen and Li) is not named in the trial rule | Chen, Li by the flag, every mouse dataset by trial order | the share by session third in trial order with the error rate per third, the flag applied to both groups alike and said so, and a sliding-window engagement rule fixed now, applied to both groups | no |
| B5 | in Inagaki's random-delay sessions errors rise with delay, so the error group has longer delays than the correct group, and a state that ramps through the delay sits at a different level on errors for a reason unrelated to choice (seed 5) | Inagaki ALM, random-delay sessions | the fixed-delay sessions as the primary Inagaki row, the random-delay trials stratified by delay bin beside, and a planted twin with a ramp and no choice signal | no, the 0.8 s floor only |
| B6 | 000363's auto_water and free_water trials give water without a choice and can be labelled hits | 000363 ALM, both numbers | read the two columns, which are not outcomes, exclude such trials from both groups and from the drive share's control and silenced counts, report the counts | no |
| B7 | Chen's reversed sessions carry rule errors from the old mapping, a different error kind with a higher rate, and the reversed tactile task is identical to the standard by construction (D-162), so three groups and not four separate anything | Chen, left and right ALM | per task the performance and error counts, the share per task as the draft has it, the reversed tactile rows merged with the standard or marked identical, and a sentence that the cue label and the goal label separate across sessions only, never within the session where the axis lives | partly |
| B8 | distractor-naive and distractor-trained mice are pooled, 8 files are marked bad behavior by the authors, and on lick-left trials there is no stimulus so the default plan is the only plan | Finkelstein, all three states | the record by mouse with task_protocol as the only group proxy, the numbers with and without the bad-behavior files, and the share on left-instructed errors reported as the false-alarm share | no |
| B9 | the fly's goal is the circular mean of the bar over the stretch, excursions included, so the excursion pulls the goal toward itself, and a goal change inside the stretch (median dwell 10.9 s, 4.4 changes a minute) is read as an excursion from a blended goal (seed 4) | FC2 and EPG, undisturbed off-goal frames | the goal from the stretch's frames outside the excursion being read, or from the 10 s before it, and a frame counts as disagreeing only when the fly returns within 15° of that goal within 20 s after the excursion, else the excursion is a goal change and is counted as one, with a planted twin of a 60° goal step at a random time in half the stretches | no |
| B10 | in closed loop the bar moves only when the fly turns, so an excursion begins with a turn away and ends with a turn back, both movement, and the first-half rule keeps the turn away (seed 2, seed 6) | FC2 and EPG | the share by fifths of the excursion, and on frames with yaw velocity under a fixed threshold, beside the first-half and whole reads | partly, first half only |
| B11 | flies that are not menotaxing enter through the 60° spread rule, 5 of 15 FC2 flies have no bout by the authors' rule, and in such a fly the goal is the mean of a random walk | FC2, EPG | the share inside the authors' bouts beside the draft's stretches, each stretch's mean vector length in the record, and a 30° spread rule beside | no |
| B12 | disagreeing frames with the bar more than 135° from the front are frames where the input is poorly seen, and a compass that has not updated sits near the goal (seed 1) | EPG above all, FC2 | restrict disagreeing frames to the bar within 135° of the front as the primary, report the behind-the-fly frames beside, as T29 did for jumps | no |
| B13 | FC2 amplitude differs on and off the goal, so the readability floor removes a different share of agreeing and disagreeing frames and keeps the off-goal frames where the bump is strong, perhaps those already turning back (seed 5) | FC2 | the share of frames under the floor in each group per recording, and the share by amplitude tercile on the disagreeing frames | no, T17 covered jumps only |
| B14 | the 1 mm/s walking rule drops standing frames inside an excursion, and 60 s of walking can be spread over a much longer stretch with standing between, during which the goal may move | FC2, EPG | the count of stops inside excursions, the stretch's wall-clock length beside its walking length, and the numbers at 2 mm/s | no |
| B15 | disagreeing frames at 5 Hz inside excursions of seconds are not independent, so a fly with one excursion weighs as a fly with twenty, and the only count floor is five flies (seed 3) | FC2, EPG | count excursions as runs of disagreeing frames, require at least 3 excursions per fly, report the excursion count per fly, mean per excursion before per stretch | no |
| B16 | near 180° from the goal the signed angle's sign is arbitrary, so the share flips or explodes on those frames (seed 3) | FC2, EPG | disagreeing frames between 45° and 135° from the goal as the primary, 135° to 180° reported apart | no |
| B17 | Inagaki's early bilateral removal is recovered from on most trials by the dataset's own behaviour, so "full removal" by the methods is contradicted and a copy cannot be called from it (seed 7) | Inagaki ALM, drive share | label Inagaki early a lower bound, or carry the recover share beside the label in the D-388 7a note, and say the claim's part three is readable only where the light runs to the go cue | partly, labels from methods only |
| B18 | a no-response under silencing is a lost goal or a suppressed lick, and lick latencies that would tell them apart are locked, so the responded-only rule assumes missing at random and the counted row assumes all lost (seed 7) | 000363 late, Inagaki early | report the no-response rate by instructed side and by site, say the truth lies between the two rows, and a planted twin where the no-response trials are drawn from the would-be-incorrect trials | partly |
| B19 | no session performance floor, so a chance-level session's coin-flip errors enter, while the separation test drops the poorly performing sessions by their correct trials and leaves the survivors' few errors (seed 5, seed 7) | every mouse dataset | a read-half correct share of at least 0.6 as a session rule fixed now, and the performance of dropped against kept sessions in the record | no |
| B20 | anticipatory movement in the last 0.4 s of a fixed delay (seed 2) | every mouse dataset, Inagaki as the natural control | the Inagaki share in fixed-delay against random-delay sessions on the same ALM state, and under a ruling, Li's lick trace and 000363's jaw tracking before the go cue on fit-half undisturbed trials as a described movement read | partly, the 0.8 to 0.4 s window |
| B21 | the Finkelstein number is already known: M2 read 64% of 221 left ALM errors on the lick's side on the denominator half with a similar axis and the same window (seed 8) | Finkelstein, left and right ALM | a different split seed from `mouse_hold.py`, and the report says the Finkelstein positive control was known from the mouse hold before this recipe ran | no |
| B22 | a posture or uninstructed-movement readout gets a high own-choice share and is called a copy or, with a drive share, a goal in use (seed 6) | every mouse state, vS1 and right ALM most exposed | the mean rate axis over the same units through the whole pipeline as a comparison state, as M8 did, and the goal state's share read as meaningful only where the mean axis's share is low | no |
| B23 | Li 2016 is named in the trial rule and the states though D-388 item 9 lists no Li state in phase 3 and the whole dataset sits in M6's measure set (D-320), so reading its positions for a new quantity is a new read on reserved data, outside this reviewer's area but set off by the trial rule | Li ALM | document, and a ruling before any Li trial is read | no |

## The three most likely false readings

The first is movement, B20 with B22. Every mouse state is read in the last 0.4 s before a go cue
that is predictable in four of the five datasets, and nothing in the recipe separates a plan from
the posture that precedes a lick. A state that reads the posture gets a high own-choice share, and
with no drive share or a low one it is called a copy, and with ALM's drive share it is called a
goal in use. The mean rate axis as a comparison state, and Inagaki's random-delay sessions as the
natural control, are the two checks that need no new read.

The second is the fly's goal defined from the frames it is read against, B9. With a goal that
moves every 11 s on median and a goal taken as the mean of the whole stretch, FC2 sides with "the
goal" partly by construction, and a stretch that holds a goal change is read as a long excursion
in which the state and the heading agree with each other and disagree with a goal that no longer
exists. That is a false goal in use for FC2, the system's positive control, and it would pass.

The third is the pair B17 with B1. Inagaki's early bilateral removal is labelled full by the
methods and repaired by the behaviour, so a high own-choice share with a drive share of 0.3 reads
as a goal in use where the system recovered most of its margin from somewhere else, and in
Finkelstein the detection task makes every state's own-choice share a detection share, so an
input follower reads as a copy. Both are label errors rather than measurement errors, and both
are fixed by a sentence in the protocol before the run.
