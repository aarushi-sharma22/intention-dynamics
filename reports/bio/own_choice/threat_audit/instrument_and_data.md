# Threat audit of the goal test, version 2: the instrument and the data

Written on 11 December 2026 by a reviewer with fresh context under D-387 phase 2 and D-388. Read:
`prereg/bio_goal_test_v2.md`, the ledger rows D-204, D-376, D-381, D-385, D-387 and D-388,
`prereg/bio_mouse_hold.md` with its threat table M1 to M24 and the earlier instrument audit I1 to
I22, `prereg/bio_mouse_drive.md`, `scripts/bio/mouse_hold.py`, `scripts/bio/fly_hold_drive.py`,
`scripts/bio/scout_mussellspires2024_step4.py` lines 141 to 227 and the helpers it calls, the
loaders and `format.py` under `src/intention/bio/data/`, the data cards' header and summary
lines, `reports/bio/hold_drive_law/phase1/mouse.md`, `phase1_v2.md`, and the finished sibling
review `reports/bio/own_choice/threat_audit/behaviour_and_task.md` (B1 to B23). No file under
`data/`, no `.npz`, `.h5`, `.mat`, `.json.gz`, `.csv` or `.tsv` was opened, and no script that
reads data was run. Every number quoted is a count from a card, a ledger row or an earlier report.

The mouse hold's lessons M1 to M24 are not repeated, and the sibling review's rows B1 to B23 are
not repeated either. Where one of them meets the instrument it is cited by id and extended from
the instrument's side. The eight seed threats come first, each with what can be told apart in each
dataset and what cannot. Then the table of this reviewer's own threats, I1 to I19, and a closing
paragraph on the three most likely to produce a false call.

The states under audit are those D-388 item 9 names for phase 3: ALM in DANDI 000363 (left and
right), ALM of unknown hemisphere in Inagaki 2019, left and right ALM in Chen 2021 in four task
groups, left ALM, right ALM and left vS1 in Finkelstein 2021, and FC2 and EPG in Mussells Pires
2024. Li 2016 is not in item 9 and is out of scope here (B23), though the draft's trial rule still
names it. Where a Li fact illustrates an instrument threat it is named as an illustration only.

## 1. A mistake can come from misreading the input

A misread trial is one where the state never carried the instruction, so it sides with the choice
from the first moment of the wait for an honest reason. A changed plan sides with the input early
and with the choice late. The two differ in their time course and nowhere else in these deposits.

Mouse ALM, every dataset. No sensory area is recorded in the same session as ALM in any of them,
so a misread cannot be told from a changed plan trial by trial. The draft's time course in 0.2 s
bins carries the information at the session level but does not use it. Proposed rule, written
now: the share is reported in the first 0.4 s of the delay beside the last 0.4 s. A state whose
share on incorrect trials is already high in the first bin is marked as deciding before the wait,
and a goal in use call on it is qualified in the report, since the own-choice share then measures
what the sample epoch did, not what the wait held. Where the first bin is low and the last high,
the plan changed during the wait, and a misread is excluded for those sessions. Chen reads a pole
with the whiskers, 000363 and Inagaki a tone, and a missed touch or a missed tone is a plausible
misread in all three. Inagaki's files do not state the sample stimulus (the card infers a sound),
so the input there is known only through the trial type.

Finkelstein. B1 makes the task point, that detection and plan are one quantity at the end of the
delay in all three states, and the share by instructed side is its check. From the instrument's
side one thing is added: the state is read 2.1 s after the pulse ends, and ALM carries the light
along an axis with cosine 0.17 to 0.33 to the choice axis (M1), so even the first-bin rule above
cannot separate a missed pulse from an early decision in Finkelstein. The report says so.

Fly. The bar is on the screen throughout, so a misread of the input is implausible while the bar
is in front. B12 covers the frames with the bar behind the fly, where the input is absent rather
than misread, and the fix is the authors' bar-in-front rule that `fly_hold_drive.jumps` already
applies to jumps. Nothing is added here.

## 2. States close to the movement side with the choice by construction

Mouse. Every mouse task here has a fixed delay in most sessions (2 s Inagaki fixed, 1.7 s Chen,
2 s Finkelstein, 1.2 s 000363), so the go cue is predictable and ALM ramps toward the movement in
the last part of the wait. Early-lick trials are out by the trial rule, and that rule is the same
for both groups. B20 lists the movement channels each deposit holds and does not read, and B22
asks for the mean rate axis as the comparison state. From the instrument's side: the draft's
window 0.8 to 0.4 s before the go cue opens 0.4 s into 000363's 1.2 s delay, so it is early delay
there and not a second late read, and in every dataset an axis fitted on the last 0.4 s (I1) is
fitted on the ramp itself, so the axis and the read window must be named apart. Inagaki's
random-delay sessions as the natural control are B20's and B5's point and are not repeated.

Fly. The fly acts throughout. B10 asks for the share by fifths of the excursion and on low-yaw
frames. The instrument adds a second route to a false goal-siding that behaviour cannot see: EPG
tracks the bar with a lag (D-381's settling time), so on the outgoing leg of an excursion the EPG
phase sits behind the bar, between the bar and the goal, and reads as siding with the goal when it
is only late. On the return leg it overshoots the other way. A planted lagged follower, the bar
delayed by 0.3 to 1 s and read through the recipe, must come out near 0 on the undisturbed
disagreeing frames, and a read of the bar lagged by the fitted closed-loop lag is the control on
the real arrays (I16).

## 3. Few disagreeing trials and small denominators

Counts from the cards, per session on average: Chen about 46 incorrect trials, Inagaki 49, 000363
about 29 in the fit half, Finkelstein 15 plain errors, and these halve per instructed side and
again where the span rule trims. B3 and B19 cover the behaviour behind the weighting by error
count. The instrument's point is the denominator. v_B less v_A is estimated on the read half's
correct trials with at least 10 per side. At the admission threshold d of 0.5 each mean has a
standard error near 0.32 standard deviations, so the denominator's own error is close to its
size, and a per-session share can be off by a factor of 2 in either direction. Weighting by
incorrect-trial count ignores d. The mouse hold met the same problem with a ratio of means (M11).
Proposed: the pooled form, the sum over a session's incorrect trials of the signed distance from
v_A divided by the sum of the matching denominators, and over sessions the same ratio of sums, so a
session with a small denominator cannot inflate the number, with the mean of session ratios beside
as a description, and a floor of 5 incorrect trials per session. The small denominator twin plants
d of 0.6 only, and should add d of 0.5 with 10 trials a side, the admission's own corner (I15).

Fly. The denominator is at least 45° by rule, so a small one does not arise. B16 covers the frames
near 180° and B15 the frames' dependence within an excursion. Nothing is added.

## 4. The axis is fitted on the trials it is tested on

Mouse. The draft splits each session's correct trials into an axis half and a read half, never
fits on an incorrect trial, and takes v_L and v_R from the read half. That meets D-376 rule 1 for
the share. What remains: the axis window is not stated anywhere in the draft, neither for ALM nor
for vS1 (I1). The standardiser comes from the axis half, which is right. The separation test is
decided on the read half's correct trials, the same trials that give v_L and v_R, so admitted
sessions have a denominator biased upward by the selection and their shares biased toward 0. That
is conservative for a goal in use call and said here so that it is not mistaken for fading. In
000363 the lock's fit half and the draft's axis half are two different splits with similar names,
and a test should assert that no read-half or incorrect trial id reaches the axis or the
standardiser. The span rule reads the existence of spikes on every used trial, as M20 recorded,
and that stays harmless. B21's point that the Finkelstein number is already known from M2 under
the mouse hold's seed is a split-seed matter and is not repeated.

Fly. The offset is fitted on the odd stretches and read on the even ones, which is right. B9
covers the goal, which is fitted on the very frames read against it, and its fix. The instrument
adds one code fact: `scout_mussellspires2024_step4.recording` returns an `offset` fitted on the
whole recording with the authors' rule, and `fly_hold_drive.load` carries it into every record.
The new script must fit its own offset on the odd stretches and never read `r["offset"]`, and a
test should say so (I17).

## 5. Trial groups selected by different rules

The draft selects agreeing and disagreeing trials by one rule, trial type, outcome in the two
responded classes, no early lick, and a delay filter, which is the mouse hold's lesson applied.
B4, B5, B6 and B19 cover the behavioural residue, the late errors, the random delays, the water
columns and the performance floor. Two instrument residues remain.

First, the span rule and the axis under late errors. A unit that stops firing in the last 5% of
used trials passes the 95% span rule and is read as silent there, and those trials are the ones
B4 says hold the errors (I3). A global rate drop on late trials projects onto an axis whose weights
do not sum to 0 as a constant shift toward one lick side, which reads as own choice on one
instructed side and the opposite on the other (I4). B2's per-side report and B22's mean rate axis
catch the symptom. The instrument check is a planted twin with a rate drop on the incorrect trials
alone and nothing else changed, which must read 0.

Second, the delay rule. In Inagaki's random-delay sessions "at least 0.8 s" admits delays from
0.9 to 5 s into one axis half and one read window, where the end of a 5 s wait and the end of a
0.9 s wait are different states of preparation, and the axis is one vector for both (I6). B5
covers the error rate's rise with delay. The "session's design delay" also needs a rule, the
modal delay over the session's responded trials, since a dataset can run two delays across its
sessions (Li ran 1.3 s in 20 and 1.7 s in 70, as an illustration) and the card's delay column can
be empty (I19).

Early-lick classes differ across loaders and that is fine within a dataset: Finkelstein keeps a
trial whose early lick was in the presample only, 000363 replays the epochs after an early lick
and the loader takes the last delay start before the go cue, Inagaki marks EL_ classes, Chen a
LickEarly row. The same class rule applies to both groups in every dataset.

Datasets apart. 000363: the fit half only, balanced by instructed side and site by the lock's
rule, and the SC026 scout session whole in the fit half by rule, so no selection on outcome. Chen:
each session has one task, so the four groups are session groups (B7). Finkelstein: the plain
trials are about 30% of a session's trials interleaved with distractor trials, both groups come
from them alone, and the vS1 halves are unlisted and unhashed as the earlier I17 recorded (I8).
Fly: a frame agrees within 15° and disagrees beyond 45°, so the frames between are read on neither
side, which is a rule and stated. B11, B13 and B14 cover the stretch rule, the floor and the
walking rule.

## 6. A state that carries the choice through posture or uninstructed movement

B22 states the threat and the mean rate axis check, and B20 the channels that could be read under
a ruling. The instrument adds one argument from the design. Posture is bilateral and the plan is
lateralised, so in Chen and 000363, where both hemispheres sit in one session, a share that
differs between left and right ALM on the same trials is not posture, while a share identical in
both says nothing either way. That comparison must be paired within sessions, since the two states
share every trial (I5). In Inagaki and Finkelstein one hemisphere is recorded per session and the
argument is unavailable. By the kinds table a posture-carried state is a copy, not a goal in use,
unless silencing ALM also removes the posture, so the drive share is the number that separates
it, and the report should say that the own-choice share measures a correlate of the choice however
carried.

Fly. In closed loop the bar moves because the fly turns, so the input's change and the fly's own
yaw are one signal, and the EPG moves with the fly's turning on its own (T28 of the fly table).
B10 has the check. FC2's drive share, the number that would separate a motor command from a goal,
is not measurable in the read record (0 took of 17 readable landings), so the fly's goal in use
call cannot be made here at all, and the draft carries it as it stands (I18).

## 7. Silencing that spreads or is repaired, and behaviour at ceiling or chance

Drive shares exist for ALM in 000363 (late, 5.5 mW, bilateral, 0.5 s before the go cue to the go
cue) and Inagaki (early, 0.1 to 0.3 mW, 8 spots, 0.6 s plus a 0.4 s ramp from the delay's start).

Spread. 5.5 mW through a clear skull reaches cortex beside ALM, and 8 spots a hemisphere in
Inagaki cover a wide field by design. D-388 7a asks for the paper's methods on area covered, and
that is the right check from documents. Nothing in the processed files measures spread.

Repair. B17 makes the behavioural case that Inagaki's early removal is recovered from and so is a
lower bound whatever the methods say. The instrument adds the epoch. The own-choice share is read
at the end of the wait and Inagaki's drive share removes the state at its start, so the two
numbers that make Inagaki's ALM a copy or a goal in use sit on different epochs of the same state,
and a copy call there (high late, low early) could mean only that the state is used late. 000363
has both epochs and its late light runs to the go cue. Proposed: the kinds are assigned where the
drive share's epoch covers the read window, that is 000363 late, and Inagaki's pair is labelled
epoch mismatched and described (I12).

The opsin. 000363 has SC043 with no opsin and 634 light trials, SC045 with GtACR1 and SC013 with
Sst-Cre x Ai32 (the scouting note, Table 1), among 25 VGAT-ChR2-EYFP mice. The drive share should
take the VGAT-ChR2 mice alone, and SC043's light trials are a sham-light control the deposit
offers for free, light without silencing, that measures the cue and heat of the light on
behaviour (I11). D-388 7a records methods but does not filter by genotype.

Ceiling and chance. Control performance is 0.79 to 0.82 in the two drive datasets, neither at
ceiling nor at chance. B18 covers the no-response trials and B19 the session floor. For the fly,
B11 covers the flies that are not menotaxing. Nothing is added.

Trials after a light. Silenced trials are out, but the trial after a light trial is seconds later
and rebound after photoinhibition lasts hundreds of milliseconds, so the share on trials that
follow a light trial against the rest is a cheap control on the real arrays (I10).

## 8. The three kinds are assigned by thresholds chosen after seeing the numbers

The sibling review's section 8 lists what was known when the thresholds were set. The instrument
adds the record. The own-choice threshold 0.5 is the midpoint between the two values and is fixed
before any own-choice number exists. The drive threshold 0.1 is not. `prereg/bio_mouse_drive.md`
ran on 11 December 2026, before this draft, and read 000363 late both ALM at 0.303 (0.168 to 0.444
over sessions, 0.189 to 0.458 over mice) and Inagaki early pooled at 0.264 (0.168 to 0.387, 0.210
to 0.378). Any threshold up to 0.16 calls both high, and 0.1 was written with both known. The
draft's claim that thresholds are fixed before any number holds for the own-choice share and not
for the drive share. Proposed: the draft says so, and gives 0.1 a reason that does not rest on
those two numbers, from the twins' false-call rate under a planted drive of 0 at the real cell
sizes, or takes the threshold from that rate (I13). FC2's drive share, not measurable, was also
known, and a lower bound can call high but never low, so no fly state can be a copy by rule.

The interval's level is not stated in the draft. The mouse hold used the 5th to 95th percentiles,
and its twins showed 77 to 80% coverage at 5 mice for that nominal 90% (M10). "Lower end above
0.5" means a different thing at 90% and at 95%, and the level must be written now, with the
coverage twin run at the real mouse counts per dataset (I14). The boundary pairs the sibling asks
for belong in the same batch. The separation threshold d of 0.5 and the 90% refusal rate are fixed
now and no separation number has been read, which is as it should be.

## The reviewer's own threats

| id | threat | datasets or states | check proposed | draft covers it |
|---|---|---|---|---|
| I1 | the axis window is not stated: the last 0.4 s, the whole delay, or the pulse for vS1. An axis fitted on the read window reads the ramp toward the movement, one fitted on the whole delay reads the held choice, and vS1 fitted on the pulse and read late inverts its sign (M19) and is then called fading by the separation test, which is the law's expected result produced by an instrument choice | every mouse state, vS1 most | state the window per state, run the other window as a sensitivity row, and report vS1 under both | no |
| I2 | standardising on a 0.4 s window with a 1 Hz floor: a 0.4 s count is quantised at 2.5 Hz, a unit with 0 or 1 spike takes standardised values of 0 or 2.5, and sparse units then carry the axis. Finkelstein vS1 (829 units over 26 sessions) and the 000363 sessions with few ALM units are most exposed | every mouse state, vS1 and thin 000363 sessions most | the standardiser from the axis half's whole delay (as `mouse_hold.standardiser` does), floors at 0.5 and 2 Hz as sensitivity rows, a twin with sparse units | partly, the floor is stated and the window is not |
| I3 | the 95% span rule reads a unit as silent on the up to 5% of used trials it was not recorded on, and incorrect trials pile up late in a session (B4) where units drift out | every mouse state | report correct and incorrect trials dropped by the span rule separately per session, and the share on trials inside every kept unit's true span beside | no |
| I4 | a global rate shift on incorrect trials projects on an axis whose weights do not sum to 0 as a constant shift toward one lick side, read as own choice on one instructed side and its opposite on the other, which B2's per-side report and B22's mean rate axis show but do not measure | every mouse state | a planted twin with a rate drop on the incorrect trials alone and no choice signal, which must read 0 at the real unit counts and weights | no |
| I5 | Chen and 000363 hold both hemispheres in one session: the two states share the trials and the incorrect trials, so their shares are correlated and a left against right comparison must be paired. 000363's medial and lateral ALM groups are pooled by the first word of the target, and some sessions have 0 units in one hemisphere | Chen left and right ALM, 000363 left and right ALM | the paired difference within sessions over mice, the unit count per hemisphere per session in the record, the pooled ALM state beside the two | partly, the grouping is stated |
| I6 | Inagaki's random-delay sessions put delays 0.9 to 5 s into one axis vector and one read window, and the hemisphere is unknown for every Inagaki session (card T-I13) | Inagaki ALM | the axis fitted and the share read per delay bin in the random sessions, fixed sessions as the primary row (B5), the hemisphere stated as unknown from the files with the preprint's left ALM quoted and not used | partly, the 0.8 s rule only |
| I7 | a failed separation for want of units is called fading, an input follower, by the kinds table, so a thin session or a thin state becomes an input follower by instrument | Finkelstein vS1, 000363 sessions with few ALM units, any state near the 5 unit floor | a state is called fading only when some earlier bin of its time course separated at d of 0.5 and the last did not, otherwise it is called unreadable with the unit count, and d is reported against kept units | no, fading and too thin are joined at the state level only |
| I8 | Finkelstein's own-choice trials are the plain trials alone, 30% of a session interleaved with distractor trials, the vS1 halves are unlisted and unhashed, and S2 and S5 were scout-read | Finkelstein's three states | the plain rule as `mouse_hold.plain_mask` writes it, a split seed different from the mouse hold's (B21), the axis-half ids in the record, and S2 and S5 flagged | partly |
| I9 | the shuffled-label control reads 0 by construction, as the mouse hold's sham did (M7): a correct trial read as if the lick went the other way sits at v_A, so the control cannot fail and checks the estimator and not the hypothesis | every state | keep it as an estimator check, and add the false-call rate at the real cell sizes under a planted input follower (share 0) and a planted midpoint (0.5), with the undecided band's width, as the control that can fail | partly |
| I10 | 000363's own-choice share pools the early-protocol sessions (46 of 9 mice) and the late-protocol sessions (122 of 19 mice), which D-203 registered as never pooled for the drive share, and trials after a light trial may carry rebound | 000363 ALM | report the two protocols apart, and the share on trials that follow a light trial against the rest | no |
| I11 | 000363's drive share includes SC043 with no opsin (634 light trials), SC045 with GtACR1 and SC013 with Sst-Cre x Ai32 among the VGAT-ChR2 mice | 000363 ALM drive share | the drive share on VGAT-ChR2 mice alone, and SC043's light trials as the sham-light control, light without silencing, reported beside | no |
| I12 | the own-choice share is read at the end of the wait and Inagaki's drive share removes the state at its start, so the two numbers that assign Inagaki's kind sit on different epochs, and a copy call there can mean only that the state is used late (beside B17's repair point) | Inagaki ALM | kinds assigned where the drive epoch covers the read window (000363 late), Inagaki's pair labelled epoch mismatched and described | no |
| I13 | the drive threshold 0.1 was written after 000363's 0.303 (lower ends 0.168 and 0.189) and Inagaki's 0.264 (0.168 and 0.210) were read on 11 December, and any threshold up to 0.16 calls both high | the drive share, 000363 and Inagaki | the draft says the threshold was set with those numbers known, and justifies 0.1 from the twins' false-call rate under a planted drive of 0 at the real cell sizes, or takes it from that rate | no, the draft claims the thresholds precede every number |
| I14 | the interval's level is unstated, and its coverage at 5 mice was 77 to 80% for a nominal 90% (M10) | every state | state 90% or 95%, run the coverage twin at the real mouse counts per dataset (28, 15, 39 split by task, 9 split by area, 15 and 9 flies), and report the level the twins reach | partly |
| I15 | a denominator at d of 0.5 from 10 trials a side carries an error near its own size, the per-session share is a ratio taken there, and weighting by incorrect-trial count ignores d (the behavioural side is B3 and B19) | every mouse state | a floor of 5 incorrect trials per session, the ratio of sums over trials and sessions as the registered form with the mean of session ratios beside (M11), the small denominator twin at d of 0.5 with 10 a side | partly, the few trials and small denominator twins exist |
| I16 | the compass lags the bar, so on the outgoing leg of an excursion the EPG phase sits between the bar and the goal and reads as siding with the goal, and on the return leg it overshoots, a route B10's yaw rule does not close | EPG, FC2 if it lags | a planted lagged follower, the bar delayed by 0.3 to 1 s read through the recipe, must read near 0, and a read of the bar lagged by the fitted closed-loop lag (`fly_hold_drive.closed_loop_gain` at GAIN_LAG_S) as the control on the real arrays | no |
| I17 | the phase-to-bar offset absorbs a constant and not a sign flip or a gain away from 1, FC2's offset is not a constant (T34 of the fly table), and `recording` returns an offset fitted on the whole recording that `load` carries into every record | FC2, EPG | the closed-loop gain's sign and size per recording on the fit stretches reported and required positive, a twin with the sign inverted, and a test that the new script fits its own offset on the odd stretches and never reads `r["offset"]` | no |
| I18 | FC2's drive share is not measurable (0 took of 17) and a lower bound can call high but never low, so FC2 can be neither a goal in use nor a copy by the kinds table, and the fly's positive control rests on the own-choice share alone | FC2 | document: the fly tests part one and part two of the claim on the own-choice share only, and no fly state can break part three | yes, carried as it stands |
| I19 | the time alignment differs by loader: Chen's go is CueTime and its delay start PoleOutTime, Inagaki's Cue_start and Delay_start, Finkelstein's go_start_times, 000363's the last go start before the response after a replay, and the design delay has no rule when a dataset runs two delays or the card's delay column is empty | every mouse state | each loader's go cue and delay start definition written into the record per dataset, the modal delay over responded trials as the design delay with the count the filter drops, and the time course's first bin anchored to the same trial's delay start | no |

## The three threats most likely to produce a false call

A false goal in use in the mouse most likely comes from I4 with I1: a late global rate shift on
incorrect trials, or the ramp toward a movement locked to a predictable go cue, read along an axis
fitted on the same last 0.4 s, gives ALM a high own-choice share in 000363 where the drive share
is already known to be high, and nothing in the recipe as drafted names the axis window or plants
a rate shift to measure what the per-side report (B2) and the mean rate axis (B22) would show. A
false copy most likely comes from I12 with B17: Inagaki's ALM read late and removed early, where a
low early drive share (0.196 at 0.2 mW with an interval that covers 0) beside a high late
own-choice share would be called a copy when the state is simply used late. In the fly the false
call most likely comes from I16 with B9: a goal pulled toward the excursions and a compass that
lags the bar both make EPG side with the goal on undisturbed excursions, which would make the
compass a goal in use beside FC2 and break part two of the claim by instrument rather than by
biology.
