# The goal test, version 2: the own-choice share and the drive share on read data

Status: written 11 December 2026 under D-387 and D-388 as the draft for the phase 2 threat audit,
run once as drafted (phase 3), then changed once by the fixes listed in "Phase 4 changes" below and
run again. Every number it produces is exploratory, on read data only. The unseen-trials reserve,
the 11 flies, Guo's 17 mice, Chen 2021's silenced outcomes and 000363's non-ALM areas stay closed.
The thresholds below were fixed before any own-choice number, but after the drive shares and the
mouse hold's sorting shares were known (threat rows I13 and S12). The results are in
`reports/bio/own_choice/2026-12-11_phase4_report.md`.

Closed as a sorting tool on 12 December 2026 under D-391 item 6, since a planted copy is called at
most 40% of the time after the fixes of D-389 item 9. There is no registered own-choice test. The
own-choice shares stay as described exploratory results, and no animal state is labelled copy or
goal in use. The kinds and the claim's three parts below are kept as they were written, as the
design that was tested and closed, not as labels for any state.

## The claim and what breaks each part

Each recorded state falls into one of three kinds by its two numbers. An input follower fades
before the wait ends or has a low own-choice share. A copy has a high own-choice share and a low
drive share. A goal in use is high on both.

The claim has three parts. One, every system has at least one goal in use. Two, that state is the
one the task's design names as the goal. Three, copies appear where another store can stand in
for them.

What breaks each part, written before any run. Part one breaks if in a system where both numbers
are measurable no state is high on both, with intervals that place every state's own-choice share
or drive share low. Part two breaks if a state other than the task's goal is a goal in use while
the task's goal is not, by intervals that do not overlap. Part three breaks if a copy appears where
no other store exists, that is, a state high on own-choice and low on drive whose removal was
complete and unrepairable (rule 4 full removal) in a task with no other recorded or known store.
A copy under a repairable removal, a lower bound, breaks nothing, since the drive share is then
only a floor.

## How a state is called low or high, fixed now

| number | high | low | undecided |
|---|---|---|---|
| own-choice share | the primary interval's lower end above 0.5 | the primary interval's upper end below 0.5 | the interval includes 0.5 |
| drive share | the primary interval's lower end above 0.1 | the primary interval's upper end below 0.1 | the interval includes 0.1 |

A state whose alternatives are not separated at the end of the wait (the separation test below)
is called fading, an input follower, and gets no own-choice share. A drive share under a repairable
removal is a lower bound and can call a state high but never low. The primary interval is over
animals as clusters, with the interval over sessions beside (D-388, 7c). Chance for the own-choice
share is 0 by construction (the shuffled-label control below measures it), and 0.5 is the midpoint
between siding with the input and siding with the choice.

## The own-choice share, D-387's form

On the trials where the original input and the animal's later behaviour disagree, read the state
at the end of the wait along an axis fitted on separate trials where input and behaviour agree. The
share is how far the state sits from the value that matches the input toward the value that matches
the behaviour, as a share of the distance between those two values.

### Mouse

Trials. Undisturbed trials only (no silencing, no distractor), whose outcome is correct or
incorrect, no early lick, and whose delay is within 0.05 s of the session's design delay, or at
least 0.8 s where the delay varies (Inagaki's random-delay sessions). The same rule selects the
agreeing (correct) and the disagreeing (incorrect) trials, and no group is selected on anything
the other group keeps (D-388 seed threat 5, and the mouse hold's lesson, M1 to M24 in
`prereg/bio_mouse_hold.md`). In 000363 the fit half's undisturbed trials only, whose outcomes are
open under D-204. In Chen 2021 each task mapping is its own group, the standard task first and the
three reversed tasks apart (D-388, 3). In Finkelstein 2021 the plain trials. In Inagaki 2019 every
undisturbed trial. The draft named Li 2016 here, which D-388 item 9 does not list. Phase 3's first
run read it by mistake, disclosed in the exposure note, and Li is out (threat row B23).

States. Units grouped by hemisphere where the units table gives one: left ALM and right ALM in
Chen 2021 and 000363, left ALM in Li 2016, ALM of unknown hemisphere in Inagaki 2019, and the
session's one area in Finkelstein 2021 (left ALM, right ALM or left vS1). The units kept are
those recorded over at least 95% of the used trials by the span rule, and a state needs at least
5 kept units. Beside each state, the random axis through the same units.

Read window. The last 0.4 s of the delay before the go cue, the end of the wait. Rates per unit in
that window, standardised per unit by the mean and standard deviation over the axis half's trials
with a 1 Hz floor on the standard deviation.

The axis and its halves. The correct trials of a session are split in two by a seeded rule per
session and instructed side: the axis half and the read half. The axis is the difference of the
axis half's mean standardised rates, lick-right correct less lick-left correct, normalised to unit
length over the kept units. Nothing read for a number touches the axis half (D-376, rule 1). The
incorrect trials are never used in fitting.

The two values. On the read half, v_L is the mean projection of the correct lick-left trials and
v_R that of the correct lick-right trials. On an incorrect trial whose instruction was side A and
whose lick went to side B, the input-matching value is v_A and the behaviour-matching value is
v_B.

The share. Per incorrect trial, s = (x less v_A) over (v_B less v_A), with x the trial's projection.
Per session, the mean of s over its incorrect trials. The number is the mean over sessions weighted
by their incorrect-trial counts, with the interval from 1,000 resamples of mice as clusters
(primary) and of sessions (beside). A share of 0 means the state looks like what the input said, 1
like what the animal went on to do. Shares are not clamped.

The separation test, fixed now. A state is present at the end of the wait in a session when, on
the read half's correct trials, v_R less v_L has the sign the axis half gave it and the
standardised separation d = (v_R less v_L) over the pooled standard deviation of the projections
is at least 0.5, with at least 10 correct trials on each side in the read half. Sessions that fail
are dropped from the state's number by this rule alone, before any incorrect trial is read, and
the count dropped is reported. A state present in fewer than 5 sessions of 3 mice gets no number
and is reported as fading or too thin, with the reason. The same test on the random axis is the
negative control for the test: it must refuse the random axis in at least 90% of sessions.

Time course, reported. The share in 0.2 s bins from the delay's start to the go cue, with the
separation d in each bin, so that a state that fades or that forms only near the go cue is seen.

Movement. A state read in the last 0.4 s before the go cue can side with the choice because the
movement has begun (seed threat 2). Early-lick trials are out by the trial rule. Beside the
0.4 s read, the share is reported on a window ending 0.4 s before the go cue (0.8 to 0.4 s before
it), as a described check of how much the number depends on the last moments. Datasets with a
lick trace or jaw video (000363 has video tracking, never read) are named and not read here.

Misreading the input (seed threat 1). A sensory state that sides with the choice on error trials
may do so because the input was misread. Finkelstein's vS1 is the one sensory state here, and the
instruction is a light pulse into vS1 itself, so a misread cannot be told from a choice-sided
state in that deposit, and the report says so. In the other datasets no sensory area is
recorded.

### Fly

Data. Mussells Pires 2024's read recordings, FC2 goal cells (27 recordings, 15 flies) and EPG
compass cells (16 recordings, 9 flies), the same loaders as `scripts/bio/fly_hold_drive.py`. The
state is the bump's phase (the authors' Fourier phase for EPG, the population vector for FC2), with
its amplitude and the readability floor as there.

The input and the behaviour. In closed loop the bar's position on the screen is the input the
compass tracks. The goal angle is defined from behaviour alone: the circular mean of the bar's
position over the walking frames of an undisturbed closed-loop stretch, a stretch being the
closed-loop time between jumps or lights, trimmed of 12 s after each jump or light. A stretch
enters when it holds at least 60 s of walking and its heading spread (circular standard
deviation) is under 60°, so that a goal exists to be off from.

Agreeing and disagreeing moments. A frame agrees when the bar is within 15° of the stretch's goal
and the fly is walking. A frame disagrees when the bar is more than 45° from the goal and the fly
is walking, in an undisturbed stretch. The bar-jump moments are kept apart (D-388, 8): the
follow shares of D-381 repeat there and are reported as the extra check, and the undisturbed
disagreeing frames are the new evidence.

The axis. Each state's phase has a fixed offset to the bar in a given recording. The offset is
fitted on the agreeing frames of the fit stretches (alternate stretches by order, the odd ones)
and read on the even stretches, so no frame fits and is read at once.

The two values and the share. At a disagreeing frame, the input-matching phase is bar plus offset
and the behaviour-matching phase is goal plus offset. The share is the signed angle from the
input-matching phase to the state's phase, divided by the signed angle from the input-matching
to the behaviour-matching phase, both wrapped to plus or minus 180°. Per stretch the mean over
its disagreeing frames, per fly the mean over its stretches, the number the mean over flies with
the interval over 1,000 resamples of flies.

Separation. The two values differ by at least 45° by the disagreeing rule, so the test is the
state's readability: a frame enters only when the amplitude is above the floor. A state whose
readable disagreeing frames cover fewer than 5 flies gets no number.

Movement. The fly acts throughout, so a state siding with the goal could be the turn back toward
it already under way. The share is reported on the first half of each off-goal excursion (before
the fly's heading has turned back by half its excursion) beside the whole excursion.

## The drive share

As in D-376 and `prereg/bio_mouse_drive.md`, with D-388's three fixes: the goal-matching share is
the mean over the two instructed sides, the interval over mice is primary, the registered rule is
the responded-only share with the no-response rate as its own line, and each silencing is labelled
full removal or lower bound from the paper's methods, recorded in the same note. Mouse: ALM in
000363 (late, read) and Inagaki 2019 (early, read). Fly: FC2 under light, from
`scripts/bio/fly_hold_drive.py`, not measurable in D-381's record (took 0 of 17 readable landings),
carried as it stands. EPG, Finkelstein's three states, Chen's two hemispheres and Li's ALM have no
drive share here.

## Controls

Positive controls. The mouse plan signal, ALM at the end of the delay, and the fly goal signal,
FC2, come out high on the own-choice share. If ALM in every mouse dataset is low or fading, or FC2
is low, the recipe is reported as not finding its positive control and the law is not read.

Negative controls. One, the random axis through the same units or columns: it must fail the
separation test in at least 90% of sessions and, where admitted, its share's interval must include
0 and its separation d must sit below the state's. Two, shuffled disagreeing-trial labels: in each
session, as many read-half correct trials as there are incorrect trials are drawn at random and
read as if their lick had gone to the other side, which gives the share at chance, expected 0.
Calibrated on each reading's own arrays at 400 draws, judged under D-298 and D-300: the null fails
if its interval's upper end is above 0.1 in share units.

## The planted twins, run in one batch with one time estimate

| twin | planted | passes when |
|---|---|---|
| full own choice | the state's value on incorrect trials set to v_B | share within 0.05 of 1 |
| input follower | the state's value on incorrect trials set to v_A | share within 0.05 of 0 |
| half way | set to the midpoint | share within 0.05 of 0.5, and the interval includes 0.5 |
| fading | the state's late-window separation scaled to d = 0.2 | the separation test refuses it in at least 90% of sessions |
| few trials | incorrect trials cut to 3 per session | the interval widens and the point stays within 0.1 of the planted value in at least 85% of twins, or the state is reported too thin |
| small denominator | v_R less v_L scaled to d = 0.6 with the same noise | the share's interval covers the planted value in at least 85% of twins |
| shuffled labels | the negative control on a planted full-own-choice twin | share interval includes 0 |
| random axis | on every twin | refused in at least 90% of sessions |
| movement | the state's last 0.4 s set to the choice while 0.8 to 0.4 s before go stays at the input | the two windows disagree, and the report says so |
| kinds | planted pairs (own-choice 0.8, drive 0.3), (0.8, 0.0), (0.2, 0.0) | called goal in use, copy, input follower by the fixed thresholds in at least 85% of twins |

Twins are planted on the real sessions' trial counts and noise, as the mouse hold twins were.

## Records, code and order

Code `scripts/bio/own_choice.py` (mouse and fly), `scripts/bio/own_choice_twins.py`, tests
`tests/bio/test_own_choice.py`. Records under `reports/bio/own_choice/`. Phase 2's three reviews
under `reports/bio/own_choice/threat_audit/`, merged into one threat table in this file with each
row's check. Phase 3 runs the numbers, the controls and the twins in one batch after a time
estimate. One plot per system, the own-choice share across and the drive share up, for her look.
Phase 4: one round of fixes, one rerun, one report readable without the repository, then stop.

## Phase 4 changes, after phase 3

Phase 3 ran the recipe as drafted above on 11 December 2026 (records in
`reports/bio/own_choice/run1/`), with the planted twins and states built from the fly's bar. Phase
4 made the changes below once, at one time, and ran everything again (`run2/`). Each change names
the threat row it answers. The changes that move a rule after its phase 3 number was seen are marked
"moved after seeing".

Mouse trials. Li 2016 is out (B23). The authors' performing flag, Chen's GoodTrials, drops a trial
from both groups (B4). A session enters only when its kept trials are at least 60% correct (B19,
on the kept trials rather than the read half, so that both groups set it). A session gives a share
only with at least 5 incorrect trials (S5, I15). Inagaki's fixed-delay and random-delay sessions are
separate groups, fixed delay the primary row (B5, I6, S16). 000363's early-light and late-light
sessions are separate groups (I10). Chen's four tasks are separate groups, the reversed tactile
task marked as the standard mapping (B7, D-162).

Mouse number. The number is the mean over the two instructed sides of each side's pooled share,
with each side and the draft's error-weighted share beside (B2, S14). It needs at least 5 sessions
of at least 5 mice (S10), and the median d over every read session of the state at or above 0.5, so
that a state whose sessions pass the separation test by chance stays fading (S8, moved after
seeing: phase 3's fading twin called a state of true d 0.2 "high" in 29% to 50% of twins). The
interval over mice is the point plus or minus Student's t on mice less one degrees of freedom times
the resampled spread, times the root of mice over mice less one, at 95% (S9, I14, moved after
seeing: the percentile interval covered 0.86 to 0.95 in phase 3's twins). The percentile interval
over mice and the interval over sessions are beside. The calls at 0.6 and 0.4 are beside (I13,
S12). A state whose share rises by more than 0.2 from the early window to the late one is marked
"late rising" (S16). The share on incorrect trials that follow a light trial is reported apart
(I10).

Mouse controls. The random axis is drawn orthogonal to the state's axis, and its rule is now that
it gives no "high" call, in place of 90% refusal (S7, moved after seeing: phase 3's random axis
refused in 74% to 92% of sessions, which S7 showed depends on unit counts and not on the test).
The mean rate of the same units is a comparison state through the whole pipeline (B22). The
shuffled-label draw is a noise floor and not a pass rule (S6, I9).

Fly. Each off-goal excursion takes its own goal from the bar over the walking frames in the 10 s
before it, and is read only when the bar comes back within 15° of that goal within 20 s, else it
counts as a goal change and is not read (B9, S17). The numerator is wrapped about half the
denominator, so that a goal-matching phase reads 1 at any excursion size (S19, B16). A held read
skips the first 1 s of each excursion (I16, B10). The readable share of frames on and off the goal
is reported (B13, S21). The built states, a follower of the bar, the bar lagged by 0.3 and 1 s, and
the bar smoothed with time constants of 2, 10 and 30 s, run through the same recipe (I16, S18).

Twins. Every twin now draws fresh correct trials about the true values and re-estimates the input
and behaviour values, with a mouse effect of 0.15 on the true share (S4, S10). Added: a true share
of 0.5 at d of 0.4, 0.6 and 2.0 in 3, 5 and 7 mice (S9), and the kinds pairs at the thresholds
(S24). The few-trials twin sits at the 5-error floor and is judged on its point alone (S5).

Drive share (`prereg/bio_mouse_drive.md`). The reserve's 000363 cells take VGAT-ChR2 mice alone
(I11). Dropped resamples are counted (S22). The early less late difference resamples mice. Chen's
silenced trials join the registered test (D-388 item 3).

## After D-389

Her ruling of 11 December 2026 on the phase 4 stop (D-389) settles the items below. No reserve
outcome has been read, so none of them moves a rule after a reserve result.

The positive control (S23). An undecided positive control counts as not passed, and the recipe
then makes no claim in that system. In the fly, FC2 is undecided, so the recipe makes no claim in
the fly, and the report gives that as a finding. The fly's own-choice share on undisturbed moments
is closed as not testable, and the bar jumps of D-381 stand as the fly's evidence. In the mouse,
ALM is high in 10 of the 15 rows with a share and low in none, so the mouse's positive control is
passed. Read dataset by dataset, which the ruling does not say, Finkelstein's ALM is undecided on
both sides, and the recipe would make no claim on Finkelstein's states, vS1 among them. That
reading is mine and waits on her.

Li 2016 (B23). Its undisturbed trials are marked as read once for the own-choice share. The number
stays in the disclosure and enters no results table and no figure. Li's silenced trials stay
closed. No script keeps a default list of datasets: each run names its own, and a test fails on any
dataset its ruling did not name.

Inagaki's hemisphere (I6). The published paper puts the recordings in left ALM, and the data card
now says so. The state keeps the name the units table gives, ALM, and is read as left ALM.

000363's water columns (B6). Not read now. The two sentences the ruling asks for are in the D-389
report (`reports/bio/hold_drive_law/2026-12-12_d389_report.md`).

The drive share (`prereg/bio_mouse_drive.md`). The t interval over mice is the registered
interval, each difference has its own t interval and twins, and SC043's light trials form a
described sham cell inside the registered drive test, opened only at "score". The ruling's text
was received cut off inside its item on SC043.

## The threat table

The three phase 2 reviews, `reports/bio/own_choice/threat_audit/behaviour_and_task.md` (B1 to B23),
`instrument_and_data.md` (I1 to I19) and `statistics.md` (S1 to S25), give 67 rows. Each row's
full text and the review's proposed check are in its file. "Fixed" means phase 4 changed the
recipe, "checked" means a run answers it, "reported" means the report states it and nothing in the
recipe can remove it, "open" means nothing was done and the row stands against the numbers.

| row | threat, in short | where it stands |
|---|---|---|
| B1 | Finkelstein is a detection task, so a miss or false alarm matches the behaviour in ALM as in vS1 | reported: no Finkelstein share separates detection from choice, each side given |
| B2 | side bias puts most errors on one side | fixed: mean of the two sides primary, each side beside |
| B3 | error weighting favours the worst sessions | partly: error-weighted share beside, sessions under 60% correct out, no leave-one-out |
| B4 | the performing flag not in the trial rule | fixed: applied to both groups. Session thirds not run |
| B5 | Inagaki random-delay errors have longer delays | fixed: fixed-delay sessions primary, random-delay apart. Ramp twin not run |
| B6 | 000363 auto and free water trials | open: the columns are not in the processed files, and reading them is a new stream read. D-389: not now |
| B7 | Chen reversed tactile is the standard mapping | fixed: four tasks apart, reversed tactile marked |
| B8 | Finkelstein naive and trained mice, 8 bad-behaviour files | open |
| B9 | fly goal from the frames it is read on, goal changes | fixed: local goal and the return rule |
| B10 | closed loop, turns away and back are movement | partly: held read past the first 1 s. Fifths and yaw not run |
| B11 | flies that are not menotaxing | open: the authors' bouts not used |
| B12 | bar behind the fly poorly seen | open: no front restriction |
| B13 | FC2 readability differs on and off goal | reported: readable share on and off goal |
| B14 | standing frames in excursions | open |
| B15 | frames autocorrelated, one excursion weighs as many | partly: excursions counted. No floor of 3 a fly |
| B16 | sign arbitrary near 180° | fixed: the wrap about half the denominator (S19) |
| B17 | Inagaki's early removal is repaired | reported: Inagaki labelled a lower bound in the removal table |
| B18 | no response is a lost goal or a suppressed lick | reported: the no-response rate is its own line |
| B19 | no session performance floor | fixed: 60% correct on kept trials |
| B20 | movement in the last 0.4 s of a fixed delay | partly: fixed against random delay reported. Lick and video need a ruling |
| B21 | Finkelstein number known from the mouse hold's M2 | met: the split's seed tag differs from the mouse hold's. Disclosed in the report |
| B22 | posture or movement read as a goal | fixed: the mean-rate axis as a comparison state |
| B23 | Li named though out of scope | fixed: Li out. The first run's read disclosed |
| I1 | axis window not stated | reported: axis and read on the last 0.4 s. The other window not run |
| I2 | 0.4 s standardiser quantises sparse units | open |
| I3 | span rule and late-session errors | open |
| I4 | a global rate shift on errors reads as one-sided own choice | partly: the mean of the two sides cancels a shift common to both sides. Twin not run |
| I5 | Chen and 000363 hemispheres share trials | open: no paired difference |
| I6 | Inagaki random delays in one axis, hemisphere unknown | partly: fixed delay primary. Hemisphere left ALM by the published paper (D-389), the files state none |
| I7 | a thin state is called fading by instrument | partly: fading now needs the median d below 0.5 over read sessions |
| I8 | Finkelstein plain rule, halves | partly: plain rule as the hold's, own seed tag. S2 and S5 not flagged |
| I9 | the shuffled-label control cannot fail | fixed: a floor, and the false-call rates come from the twins |
| I10 | 000363 protocols pooled, rebound after light | fixed: protocols apart, after-light errors apart |
| I11 | 000363 non-VGAT mice in the drive cells | fixed: the reserve cells take VGAT mice alone. The read numbers were VGAT only. SC043's sham not used (D-329) |
| I12 | Inagaki's drive and own-choice sit on different epochs | reported: kinds read only where the epochs meet, Inagaki's pair marked mismatched |
| I13 | drive threshold set after the drive numbers | reported: disclosed, and calls at 0.2 beside |
| I14 | interval level unstated, coverage | fixed: 95%, the t interval, coverage from the twins |
| I15 | small denominators, ratio form | partly: 5-error floor. The ratio of sums in d units not run |
| I16 | compass lag reads as goal-siding | checked: built lagged followers through the recipe, and the held read |
| I17 | offset absorbs no sign flip or gain | open |
| I18 | FC2 drive not measurable | reported: the fly tests parts one and two on the own-choice share only |
| I19 | loaders define go and delay start differently | open |
| S1 | ratio bias from a noisy denominator | checked at the real counts: bias at most 0.01 in the twins. Low-d grid not run |
| S2 | selection on d pulls admitted shares | checked: fading and small-denominator twins |
| S3 | weighted mean of ratios, not the hold's ratio of means | open: the form is declared, the other not reported |
| S4 | twins passed by identity | fixed: twins re-estimate from fresh trials |
| S5 | few errors, the few-trials twin cannot fail | fixed: 5-error floor, twin at the floor judged on its point |
| S6 | shuffled labels read 0 by construction | fixed: reported as a floor |
| S7 | random axis pass rate depends on units | fixed: orthogonal random axis, rule "no high call", moved after seeing |
| S8 | the separation test admits weak states | fixed: the median-d rule, moved after seeing |
| S9 | level undeclared, false "high" at 0.5 | fixed: 95% declared, the 0.5 twin run |
| S10 | three mice give ten resamples | fixed: 5 mice, t interval |
| S11 | many states, one law | reported: one declared goal state per system, ALM at the end of the delay and FC2 |
| S12 | thresholds sit where read numbers place ALM | reported: disclosed, calls at 0.6 and 0.4 beside |
| S13 | a state silent on errors reads 0.5 | checked: the mean-rate axis is such a state, its share reported |
| S14 | worst sessions weigh most | partly: sides apart, the performance floor. Tertiles not run |
| S15 | time course on the late axis | reported: the course carries no call |
| S16 | movement check has no rule | fixed: "late rising" mark, fixed against random delay |
| S17 | fly goal includes the excursion | fixed: local goal (B9) |
| S18 | a slow integrator of heading reads as a goal | checked: smoothed bars through the recipe. The share against excursion length not run |
| S19 | wrap near the antipode | fixed |
| S20 | few flies and excursions | partly: counts reported, no floor |
| S21 | readability floor selects frames | reported: readable share on and off goal |
| S22 | drive resamples dropped at chance | fixed: counted and reported |
| S23 | no rule for an undecided positive control | settled by D-389: an undecided positive control counts as not passed, and the recipe makes no claim in that system. FC2 is undecided, so no claim in the fly |
| S24 | kinds twin far from thresholds | fixed: pairs at the thresholds |
| S25 | the fly's two states read their construction | reported |
