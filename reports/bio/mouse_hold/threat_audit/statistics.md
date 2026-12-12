# Threat audit, statistics: the hold share in the mouse

Reviewer with fresh context, 11 December 2026, documents, code and the draft summary only.
Nothing was run and no data file was opened. Files read: `prereg/bio_mouse_hold.md`,
`scripts/bio/mouse_hold.py`, `prereg/bio_fly_hold_drive.md` (the law section and the threat
table), `docs/bio/scouting_finkelstein2021.md`, `reports/bio/mouse_hold/draft/summary.json`, and
for the lock's shape `src/intention/bio/data/lock.py`. The ten seed threats T1 to T10 of the fly
table are applied here, and the two cautions from the ledger, D-196 and D-218.

The short version. The ordering the protocol predicts, ALM holding above vS1, is what the site
of the light predicts before any plan exists: vS1 is the tissue the laser excites, so its follow
share is one evoked response over another of the same cortex, near 1 by construction, and any
downstream area attenuates. The admission test admits a sensory transient as a goal state, and
D-196 already said the choice axis reads the instruction more than the plan here. The verdict
depends on which denominator is used (the late ALM hold is 0.26 under the same lag and 0.52 under
the same time), on which estimator (right ALM's follow is 0.93 by the ratio of means and 0.27 by
the mean of ratios), and on one or two large sessions. No ordering rule with an interval is
written, and the intervals the draft gives are 0.6 to 0.9 wide, so the gap of 0.1 to 0.2 the
draft shows cannot be resolved. The positive control is the prediction itself and fails in the
draft, and the protocol does not say what follows from that.

## Threats

S1. The ordering is anatomy, not holding (T8). The distractor and the instruction are the same
pulse into left vS1. The vS1 sensory axis is fitted on the pulse window itself, and its follow
share is the second pulse's evoked response over the first's, 0.91 early and 0.86 late in the
draft, near 1 as ChR2 excitation of the same tissue must be. ALM receives the pulse through
synapses, so attenuation, saturation or a ceiling places its follow below vS1's whatever the plan
does. The prediction "ALM above vS1 on hold" therefore follows from where the light enters.
Check, document: the law section must say, as the fly's T8 fix does, that the mouse tests the
ordering on hold alone and that this ordering is what the site of excitation predicts, so a pass
is not evidence for the law beyond that. Check, on the read data: a non-goal ALM axis the light
also moves (the mean-rate axis of S8) must sit below vS1 as well if attenuation alone explains
the ordering, and the report must show where it sits.

S2. The admission test admits a sensory transient as a goal state. Admission needs the
instruction's change above 0 and the distractor's change above the shuffled labels. A feedforward
evoked response on any axis correlated with vS1 input passes both, and nothing in the test asks
whether the axis reads a plan. The ledger's own caution says the plan coordinate read 57.2% of
plain errors on the lick's side against 84.5% of correct trials (D-196), so on this dataset the
axis is mostly instruction, and an error trial, where plan and instruction part, sits near chance.
Check, on the read data: a plan criterion per session, read on denominator-half plain trials
whose outcomes are open (D-194): the position in the late delay window must sit on the lick's
side on error trials with an interval above chance, or at least the lick side must separate
positions beyond what the instructed side does. A session failing it has no goal state and is
described, not placed. Check, twin: a planted population with a sensory transient and no plan
must fail admission at the 80% level.

S3. The axis is fitted on the instructed side with errors included, so it is a blend. Plain
responded trials carry both outcomes, and the undisturbed lick-left error rate in S5 was 19 of 51
(scout, section 5), so about a third of the lick-left axis group planned a right lick. An axis fit
on these labels mixes the instruction's trace with the plan's, and the denominator, right less
left by instruction, is the instruction's effect on that blend. The actual lick side of a plain
trial is open, and the authors read the plan from choice, not instruction, which is what D-376's
rule 2 names. Check, on the read data: fit the axis on the actual lick side of the axis half and
report every number under both labelings, declaring in the protocol which one is the goal state
and why. Report per session the share of error trials the axis places on the lick's side at the
late window, the D-196 number, so the reader sees how much plan the axis carries.

S4. The verdict depends on the denominator (T2). The matched strength holds at the input, not at
the state. ALM's choice signal ramps through the delay, so the instruction's change read 0.4 to
0.8 s after a pulse at the start of the delay is small against the separation at the late read
window, 1.74 against 2.68 in left ALM and 1.25 against 2.34 in right ALM. Under the same-time
denominator the late ALM hold is 0.52 on the left and 0.63 on the right instead of 0.26 and 0.31,
and vS1's same-time separation is below 0 (1.6 the other way), so vS1 has no reading there. The
ordering and its size move with the choice. Check, document: both denominators for every state in
one table with the law's verdict under each, the tested one declared before the rerun with the
reason, and a sentence that the two inputs hit a population in different epochs and states, so
"the same strength" is a statement about the laser, not about the drive the state received.

S5. The lag is set by the go cue, not by settling (T4, T5). The read window 0.4 to 0.8 s after
the pulse is where the go cue permits a read for the late distractor. A transient the network
repairs within a second reads as following at 0.4 s and as holding at 1.2 s. The authors' own
result is that late distractors leave the lick unchanged, which the draft's late follow of 0.7
does not show, so the window may be reading the transient. The settle curve is for the
instruction, on the axis half, in-sample, and in a different epoch. Check, on the read data: the
early distractor's follow as a curve of lag from 0.1 to 1.6 s in 0.1 s bins, the instruction's
the same, both held-out, so the reader sees whether 0.4 to 0.8 s is on a plateau or on a slope.
Check, twin: a planted response that decays with time constants of 0.2, 0.5 and 1 s, reporting
how the estimator moves with the lag. Document: the number is the follow at a 0.4 to 0.8 s lag,
and a hold read while the response still decays is a lower bound on hold and must be said to be.

S6. The two groups differ before the distractor arrives. The pre-window difference sits away from
0 in several cells of the draft: right ALM early 0.35 the other way (0.67 to 0.02 the other way),
right ALM late 0.48 (0.21 to 0.73), vS1 early 0.99 (0.36 to 1.67), and on the random axis in left
ALM late 0.28 (0.05 to 0.52). This is built in: distractor trials keep no-response trials because
their outcome is locked, while plain trials must have a response, and no-response trials were 184
of 391 and 214 of 648 in the two scouted sessions. The groups differ in engagement, and the plan
may be absent in a no-response trial, where a hold share has no meaning. A displacement read from
a different starting level on a ramping axis is biased by regression toward the ramp. Check, on
the read data: define the plain groups by instruction alone with outcomes unread, matching the
distractor group, and report every number under both definitions. Report each session's share of
no-response trials among its plain trials as the proxy for the distractor group's share. Make the
pre-window difference a gate: a cell whose pre-window interval excludes 0 is not placed. Check,
twin: two planted groups with a level offset on a ramp and no distractor effect must read follow
0 within the interval.

S7. The shuffled-labels sham is a single draw of a mismatched null. The sham splits the n plain
lick-left trials into halves, variance about 4 s² / n, while the real change has variance about
s² (1 / n_d + 1 / n_p), and the code draws one permutation per session, so each session's sham is
one noisy number and the admission's real less sham carries that noise. The sham's mean is 0 by
construction, so the admission is the distractor's change above 0 with added noise, and the
sham's follow "near 0" is a control that cannot fail (T12). Check, in the code: a permutation null
with matched group sizes, the distractor and plain labels permuted across the pooled trials 1,000
times per session, the real change tested against it, and the null's spread over sessions
reported as the floor below which two hold shares cannot be told apart. The sham follow leaves the
list of controls and becomes that floor.

S8. The random axis is unreadable, so it is not a negative control (T9, T12). Its instruction
change is near 0, its follow runs from 5 the other way to 8, and it is rejected by the admission
test, which shows the admission test works and nothing about the recipe. Check, on the read data:
a readable non-goal axis, the mean-rate axis of the kept units (equal weights), which the pulse
moves in both areas, and the first principal component of delay activity orthogonal to the choice
axis. Their hold shares bound what a non-plan axis of the same area does under the same pulse,
and the goal state's hold must sit above them to mean anything.

S9. The positive control is the prediction (T13). "vS1 follows the distractor more than ALM late
in the delay" is the same number as "ALM holds above vS1", read once. In the draft it fails, 0.13
with an interval from 0.06 the other way to 0.34, and the protocol says nothing about what a
failed positive control does to the test. Check, on the read data: an instrument check with a
known answer, the vS1 response during the pulse itself, 0 to 0.4 s after onset, which must give a
follow of 1 within its interval for a pulse of the same power. Check, twin: twin_full_follow, a
planted step of equal size at both inputs, which the pipeline must read as follow 1 within 0.05.
Document: when the positive control fails the test is not run, and the report says so.

S10. There is no ordering rule with an interval, and none for "more so late than early". What
breaks the prediction is "an ALM hold share at or below vS1's", a comparison of points, and the
late against early clause has no breaking condition at all. In the draft every difference the
code computes includes 0: vS1 less ALM early 0.00 (0.36 the other way to 0.27), late 0.13 (0.06
the other way to 0.34), left ALM late less early 0.17 the other way (0.56 the other way to 0.12),
right ALM 0.24 the other way (1.04 the other way to 0.40). Check, document: the rule, as the fly's
T14 fix, the difference of follow shares vS1 less ALM per hemisphere and late less early per
hemisphere, each resampled jointly, ordered when the lower end lies above 0, and a declared logic
for how many of the four must hold for a pass, written before the rerun.

S11. The test has no power to pass. The ALM hold intervals are 0.6 to 0.9 wide (right ALM late
0.24 the other way to 0.70) and the gap to vS1 the draft shows is 0.1 to 0.2. Per-session follow
runs from 3.3 the other way to 5.05. At 8 to 20 sessions with this spread no difference of 0.2 is
resolvable, so a point comparison can go either way by noise and an interval rule cannot pass.
Check, twin: planted follow 0.7 in ALM against 0.9 in vS1 at 13 and 14 sessions with the draft's
per-session spread, 1,000 datasets, reporting the power of the ordering rule and the minimum
detectable difference. Document: the minimum detectable difference in the protocol, and if the
power is under 50% a sentence that the mouse cannot test the ordering and is a rehearsal.

S12. The protocol names mice as the unit, the code resamples sessions. Left ALM has 20 sessions
in 6 mice, up to 6 from one mouse, and sessions of a mouse share the animal, its training and the
probe's location, so the session bootstrap understates the variance. The by-mouse ratio needs 5
mice and the early onset has 3 to 4 in every area, so no early number exists by mouse. Check, in
the code: a cluster bootstrap over mice that keeps every session of a drawn mouse, not a mean of
mouse means, declared as the test's interval. Check, twin: coverage of a 90% percentile interval
at 5, 6 and 8 clusters, since at 5 units a percentile interval has few distinct resamples and
poor coverage. Document: at the early onset the prediction is described, not tested.

S13. The percentile bootstrap of a ratio at n of 8 to 20 with 1,000 resamples. The sampling
distribution of a ratio of means is skewed and heavy-tailed when the denominator can shrink in a
resample, which it does here (S16), and the percentile interval undercovers in that case. The 5th
and 95th quantiles from 1,000 draws carry Monte Carlo error of the order the fly's T14 found.
Check, in the code: 10,000 resamples at several seeds, the basic and BCa intervals reported beside
the percentile one. Check, twin: coverage at the observed n and heterogeneity. Document: "the
lower end above 0" of a 90% interval is a one-sided test at 5%, and the protocol must say so.

S14. The ratio of means weights sessions by their denominators, and the denominators scale with
the number of kept units. A position is a sum of standardised rates with unit-norm weights, so its
scale grows with the kept units, 5 to 114 here, and sessions with many units dominate both sums.
In left ALM early, sub-353936_ses-20170610 (114 units) contributes 5.9 of a numerator sum near 21
and 5.5 of a denominator sum near 24. In right ALM, sub-353936_ses-20170617 (100 units)
contributes 1.8 and 1.9 to the numerators against its own instruction change of 0.98, a session
follow of 1.8 and 1.9. Check, on the read data: a leave-one-session-out table of the follow share
and the ordering, each session's share of the two sums, and the ratio of means on changes scaled
by the session's instruction change standard error. Check, twin: one dominant session with a
different follow from the rest, at 13 and 20 sessions.

S15. The dominant right ALM session is the one whose outcomes are known. sub-353936_ses-20170617
is S5 of the scout and the lock's fit-only session, so all its distractor trials enter, 92 early
and 94 late, 31% and 23% of right ALM's trials, and its flip shares are in the scouting note (64%
early, 40% late). Prior knowledge and influence sit in one session (T7). Check, on the read data:
right ALM with and without S5. Document: that S5's behaviour is known and how much of right ALM it
carries.

S16. Sessions whose axis did not generalise enter with their signs. Seven of 47 used sessions
have an instruction change below 0 on the denominator half, among them sub-365938_ses-20171019
at 2.98 the other way with 23 kept units, so the axis fitted on the axis half points the wrong way
on held-out trials, or reads nothing. Their changes subtract from both sums. Dropping them by the
denominator's sign would select noisy denominators upward and bias the follow downward, in the
law's favour, so the choice cuts both ways. Check, in the record: each session's instruction
change with its standard error, the numbers with and without sessions whose change is under 2
standard errors, and no per-session follow quoted anywhere for such a session (T1). Check, twin:
a share of null-axis sessions of 0, 20 and 40% among sessions with a true follow of 0.7, showing
the bias of the ratio of means under each treatment.

S17. The estimators disagree by up to 0.65 (T15). Right ALM's follow is 0.93 early and 0.69 late
by the ratio of means, 0.27 and 0.23 by the mean of session ratios. Left ALM late is 0.74 against
0.80 and by mouse 0.72. A quantity this estimator-dependent is not stable. The protocol does fix
the estimator in advance, which is right, but the report must show the disagreement beside the
verdict and must not quote the estimator that gives the ordering after the fact. Check, twin: the
bias of each estimator at the draft's spread of denominators. Document: a sentence that where the
estimators disagree by more than the null's floor (S7) the number is described, not placed.

S18. The hold share leaves 0 to 1 (T22). Follow can be below 0 or above 1 and the draft's hold
intervals cross both, left ALM early 0.28 the other way to 0.32, right ALM late 0.24 the other
way to 0.70. Clipping on the plot while testing raw is right, but a hold interval that contains 0
or 1 is not a reading. Check, document: the test runs on follow shares and their differences, hold
is a display transform, and a state whose follow interval contains 0 or 1 is marked as not
distinguishable from no follow or full follow and placed with that mark.

S19. Forking paths across cells and the fixes after the draft (T7). Three areas, two onsets, two
axes, four estimators and two denominators give about 96 numbers, plus four controls, and the one
round of fixes comes after the draft was seen. Any change to windows, floors, thresholds or the
denominator now is post hoc. Check, document: every constant's draft value beside its fixed value
with the reason and the date, the draft verdict beside the rerun verdict, and the test's cells
declared: which hemisphere, onset, denominator, unit and estimator carry the test.

S20. The early onset cannot be read in right ALM: 8 sessions, 3 mice, 300 trials, hold 0.07 with
an interval from 0.60 the other way to 0.39. "In both hemispheres" is then untestable at the
early onset, and "more so late than early" rests on this cell. Check, document: the prediction is
tested at the late onset, and the early onset is described.

S21. The positive control pools the hemispheres the prediction separates. The code's
sensory_above_choice pools left and right ALM (24 and 33 sessions) while the prediction is per
hemisphere, and left and right ALM stand in different relations to left vS1. Check, in the code:
the difference per hemisphere, with S10's rule.

S22. The onset tolerance selects distractor trials against early licks, and plain trials get no
such filter. A trial whose delay restarted after the distractor is dropped by the 0.05 s rule, and
a restart is an early lick, the strongest following there is. Plain trials with a restarted delay
stay in with windows set from a moved go cue, so their instruction window reads no instruction.
Both are small by the scout (7 trials with a long delay and 10 early licks in S5) but the
asymmetry leans toward hold. Check, in the record: the count dropped by the tolerance per session
and the count of plain trials whose delay departs from the median by over 0.05 s, the same filter
applied to plain trials, and a sentence on the direction of the bias.

S23. The 1 Hz floor decides which units weigh in. The standard deviation is over a 2 s delay
window on the axis half, where a Poisson unit at 2 Hz has a standard deviation near 1 Hz, so units
under about 2 Hz are floored and compressed, and ALM holds many such units. The reads are over
0.4 s windows, whose variance is about five times the 2 s window's, so positions sit inflated by
about the square root of 5, consistently, which does not bias the ratio. Check, on the read data:
the hold shares at floors of 0, 0.5, 1 and 2 Hz and with the standard deviation taken over 0.4 s
windows, as a stability table.

S24. Selection and the two kinds of mice. 51 of 98 sessions are dropped, 48 for having no Full
delay distractor trials or too few trials, 3 for units, so the used sessions are those with the
Full delay distractor in the task, a selection by design, not by result. The scout says the mice
split into distractor-naive and distractor-trained, with naive mice also given strong distractors
in some sessions, and the authors' point was that training changes the gating. The used sessions
pool two populations with two holds, and no file states which mouse is which. Check, document:
the pooling stated, the per-mouse follow shares listed, and if any source names the trained mice
the numbers by group. A session enters with 10 distractor trials after the halving, so some
per-session changes have standard errors of 0.3 to 0.5 against changes of 0.2 to 2, which the
record must show per cell.

S25. The halves rest on one seed, and the settle curve is in-sample (T3). The plain split is one
seeded permutation per session, so one other seed is a cheap stability control for every number.
The standardiser and the axis come from the same half, and the settle curve is read on that half,
so it overstates the response's size and serves only as a shape. Check, on the read data: the
numbers under a second seed. Document: the settle curve is in-sample and a shape check only.

S26. Numbers from documents (T10). The onsets 1.6 and 0.8 s and the instruction's 2.5 s come from
the preprint and the two scouted files and are checked against the stored pulse times by the
tolerance, and the delay's start comes from the stored events, so no number from a figure enters
the test. The flip shares of S5 in the scouting note enter nothing but are known (S15). No fix.

S27. D-218 again. The previous run on this dataset closed as not a prediction, and the protocol
as written can repeat that: its pass is what anatomy predicts (S1, S2) and its fail is what noise
predicts (S11). Check, document: before the rerun, one paragraph stating which reading, with which
interval, would count for the law and which against, under the declared denominator, unit and
estimator. If no reading could count for it, the status line's word "rehearsal" is the result.

## Can the protocol fail its own prediction

As written, hardly. It fails only if a point estimate of ALM's hold sits at or below vS1's, which
the site of excitation makes unlikely, or if the admission test rejects ALM, which a feedforward
transient passes. It cannot pass either, since the one difference it computes with an interval
contains 0 and the intervals are wider than the gap it looks for. The one change that matters
most is the admission test: a goal state must be shown to read the plan before its hold share is
placed, by fitting the axis on the actual lick side and requiring error trials to sit on the
lick's side above chance, because without that the number is the attenuation of a light-evoked
transient between two cortical areas, and D-196 says that is what this axis reads here. Second to
it is an ordering rule with a jointly resampled difference interval per hemisphere and a power
twin at the draft's spread, so that a pass or a fail means what it says.
