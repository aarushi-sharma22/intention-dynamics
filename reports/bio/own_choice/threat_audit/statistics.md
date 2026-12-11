# Threat audit, statistics: the goal test, version 2

Reviewer with fresh context, 11 December 2026, documents and code only. Nothing was run and no
data file was opened. Files read: `prereg/bio_goal_test_v2.md` (the draft), the ledger rows
D-298, D-300, D-376, D-385, D-387 and D-388, `prereg/bio_mouse_hold.md` with its threat table
and twin results, `reports/bio/mouse_hold/threat_audit/statistics.md` (its rows are cited below
as hold S1 to hold S27 and are not repeated), `prereg/bio_mouse_drive.md`,
`reports/bio/hold_drive_law/phase1_v2.md` for the trial counts, and in code
`scripts/bio/mouse_hold.py` (ratio_boot, weights, admission, permutation_null, plan_criterion),
`scripts/bio/mouse_hold_twins.py`, `scripts/bio/mouse_drive.py`,
`scripts/bio/mouse_drive_twins.py` and the wrapping and bootstrap helpers of
`scripts/bio/fly_hold_drive.py`. The code the draft names, `scripts/bio/own_choice.py`, does not
exist yet, so every remark on the estimator is on the draft's words and on the code it inherits.

The short version. The draft fixes the trial rule, the halves and the thresholds in advance,
which is the right order, and the own-choice share is a cleaner quantity than the hold share
was. Four things could still make a call for a trivial reason. One, the share's denominator is
estimated from 10 to 20 correct trials and a session enters only when that estimate clears 0.5,
so the admitted denominators are biased upward and the admitted shares are pulled toward the
middle, and the twins as written plant the truth at the estimated values, so they cannot see
this. Two, a state that carries nothing on error trials sits at the midpoint of the correct
trials and reads 0.5 exactly, so any fraction of planned errors pushes a silent state above the
threshold. Three, both thresholds sit where already read numbers place ALM: every exploratory
drive share read so far is above 0.1, and D-196's error sorting implies an ALM own-choice share
near 0.6. Four, the fly's goal is the mean of the same frames the share reads, and a slow filter
of heading sits near that mean on every excursion, so a high FC2 share is not by itself a goal.
The shuffled-label control has expectation exactly 0 by construction and cannot fail, the
intervals have no declared level, and three mice are allowed to carry a cluster interval.

## The eight seed threats

### 1. A mistake can come from misreading the input

The draft names the threat and says it cannot be told apart in Finkelstein's vS1 and that no
other dataset records a sensory area. That is the honest statement for the sensory state, but
the threat bears on ALM too, and there the draft leaves two readable handles unused. A plan
formed from a misread input looks, from the start of the delay, like a correct trial of the
other side, so its share sits near 1 in the first bin of the delay. A plan that drifts or flips
during the wait starts near 0 and rises. The time course the draft reports can carry a described
reading, the share in the first 0.2 s bin on error trials beside the last, with the sentence
that an error already at the choice when the delay begins is consistent with a misread input and
not with a change of mind during the wait. The second handle is already in the ledger. D-197 and
D-198 read Inagaki's random-delay sessions and found the error rate rising 2.72 points per
second of delay. Errors that accumulate with the delay are not misreads, so the own-choice share
on long-delay trials against short-delay trials in those sessions bounds how much of the share
can come from the input side. Neither is a test, both are arguments the data already allow, and
the draft should write them before the run so they are not found afterwards. The statistical
point is that a misread input makes the share high for an honest reason, in the same direction
as the claim, so it inflates "goal in use" and never deflates it.

### 2. States close to the movement side with the choice by construction

The draft excludes early-lick trials and reports a second window, 0.8 to 0.4 s before the go
cue, as a described check. It does not say what the state's number is when the two windows
disagree, and the twin for this threat passes when the two windows disagree, which is a check
of arithmetic and not of the call. The draft needs one sentence fixing the number as the late
window and a rule for the disagreement, for example that a share which rises by more than 0.2
between the two windows is reported as "late rising" and the kind call carries that mark. The
time course can also show the shape, since movement preparation rises steeply in the last bins
while a held plan is flat. One natural control is in the data and unused. Inagaki's fixed-delay
sessions let the mouse time the go cue and its random-delay sessions do not, so a share that is
higher before a predictable go cue than before an unpredictable one at the same delay length is
reading preparation. The draft should name that comparison as a described control before the
run. With no lick trace read, nothing here can rule the threat out, and the report should say
that a high share in the last 0.4 s is the upper bound on what the plan carries.

### 3. Few disagreeing trials make the share noisy, and a small denominator inflates it

The draft answers with the separation test (d at least 0.5, 10 correct trials per side), the
weighting by error counts, and two twins. Three gaps remain. First, the noise of d itself. With
n trials per side the standard error of d is near the square root of 1/n plus 1/n, about 0.45
at 10 per side and 0.32 at 20. A session at true d of 0.2 clears 0.5 about a quarter of the
time at 10 per side and a sixth at 20, so the fading twin's bar of 90% refusal will be missed at
Finkelstein's sizes by the test's own noise, and a d of 0.5 is not a floor on the denominator
but a floor on a noisy estimate of it. Second, the selection. Sessions pass when the read half's
separation came out large, so the admitted denominators are biased upward, and since x on the
error trials follows the true separation and not the inflated one, a true full own choice reads
below 1 and a true input follower reads above 0 in the admitted sessions. Both ends move toward
the middle, which is where the 0.5 threshold sits. Third, the division. The share's numerator
and denominator share v_A, and the denominator is noisy, so the ratio's expectation is not the
ratio of expectations. The squared coefficient of variation of the denominator is (1/n_L plus
1/n_R) over d squared, about 0.8 at d of 0.5 with 10 per side and 0.025 at d of 2 with 20, so
the problem lives in the sessions near the threshold and is harmless for a strong late ALM
state. The small-denominator twin plants d of 0.6 and asks for coverage, which is the right
question, but as written the twins set the error trials "to v_B" or "to v_A", the estimated
values, so the estimator reads exactly 1 or 0 and sees none of this. Twins must plant at the
population level and re-estimate v_A and v_B from fresh correct trials, as the hold twins did
at the level of positions. The few-trials twin passes "or the state is reported too thin", a
clause that cannot fail, and the draft sets no minimum of error trials per session. Rows S1 to
S5 and S8 below give the checks.

### 4. The axis is fitted on the trials it is tested on

Handled for the axis itself. The axis half fits, the read half gives v_A and v_B, the error
trials enter no fit, the standardiser comes from the axis half, and the fly's offset is fitted
on the odd stretches and read on the even. Three leaks of the same family remain. The
separation test and the two values come from the same read-half correct trials, so the trials
that decide whether a session is read also set its denominator, which is the selection bias of
seed threat 3. The shuffled-label control draws from the trials that define v_A, so its
expectation is 0 by identity and its spread is understated (S6). In the fly the goal is the
circular mean of every walking frame in the stretch, including the disagreeing frames the share
is read on, so the behaviour-matching value is fitted on the frames it is tested on (S17).

### 5. Trial groups are selected by different rules

Handled as far as the experimenter's rule goes. Correct and incorrect trials pass the same
filter, no group is selected on a column the other keeps, and the mouse hold's M5 lesson is
cited. What the rule cannot equalise is where the errors come from. Errors cluster in sessions
and periods of low performance, and the draft weights sessions by their error counts, so the
sessions of the worst-performing mice carry the number, and those are the sessions where
lapses are common and the state's separation is likely weakest. The check is cheap, the share
by session performance tertile and the unweighted mean beside the weighted one (S14). In the
fly the agreeing and disagreeing frames are selected by distance from the goal within the same
stretches, which is one rule, but the readability floor is a second rule that can fall
differently on the two groups (S21).

### 6. A state that carries the choice only through posture or uninstructed movements

No statistical fix exists without a movement trace, and the draft says the video is not read.
Two things can be said. A postural correlate of the choice is present from early in the trial,
so a share that is already high in the first delay bin on error trials is consistent with
posture as well as with a misread input, the same signature as seed threat 1, and the report
must not read that signature as evidence for a plan. The second window of seed threat 2 does
not help here since posture is held through the delay. The drive share is the one number that
posture cannot produce, since silencing ALM does not silence the body, so the kind call "goal in
use" rests on the drive share for this threat and the report should say so. A "copy" call,
high own choice and low drive, is exactly what a postural correlate in a non-driving area would
produce, which is a false copy of the kind the claim's part three looks for.

### 7. Silencing that spreads or is repaired, and behaviour at ceiling or chance

The drive share's three fixes of D-388 are carried and the lower-bound labelling is right. The
statistics have one weak point in the code the draft inherits. `drive` returns None when the
control share is at or below chance, `interval` drops those draws and gives up only when more
than 10% are dropped, so a cluster resample that draws the worst mice is silently removed from
the bootstrap, which truncates the interval away from the extreme values the small denominator
produces. The denominator c less 0.5 is about 0.3 in the pooled cells, but one mouse at 0.6
has a denominator of 0.1, and the cluster bootstrap over 7 mice draws such a mouse three times
in some resamples. Ceiling compresses the fall rather than the denominator, and a control share
near 1 with a one-sided removal gives a lower bound that is low for the wrong reason. The
checks are in S22. The threshold of 0.1 for "high" is addressed under seed threat 8.

### 8. The three kinds are assigned by thresholds chosen after seeing the numbers

The draft fixes 0.5 and 0.1 before phase 3 and says so. The record shows that numbers mapping
onto both thresholds were read before the draft was written on the same day. Every exploratory
drive share in `prereg/bio_mouse_drive.md`, read on 11 December, lies between 0.14 and 0.30,
so a threshold of 0.1 makes ALM's drive call "high" before phase 3 runs. For the own-choice
share no s has been computed, but D-196 read 57.2% of Finkelstein's plain errors on the lick's
side against 84.5% of the correct trials, D-196 read 59.1% against 81.0% on Chen, and the hold's
M2 read 64% against 86% in left ALM and 51% in right ALM. If positions are roughly normal with
one spread, 84.5% correct sorting puts the two means about 2 standard deviations apart and
57.2% error sorting puts the error mean 0.18 standard deviations past the midpoint, which is a
share near 0.59, and the other cells give about 0.63, 0.67 and 0.50. So the 0.5 threshold sits
where the already read numbers place ALM, within one interval width, and the call between
"high" and "undecided" for the positive control will be decided by the interval's width and
coverage (S9, S10) rather than by the state. This is not a charge of tuning, since 0.5 is the
natural midpoint and 0.1 is a plausible floor, but the draft's sentence "fixed before any
number" is not true as it stands. The fix is to write into the protocol the calls those read
numbers predict, ALM high on drive and near the threshold on own choice, and to justify 0.1 on
grounds that do not mention the drive results, for example the false-alarm range of the drive
twins at a planted 0. The kinds twin plants values far from both thresholds (0.8, 0.3, 0.2,
0.0) and will pass whatever the thresholds do. The informative twins sit at the thresholds
(S24). A three-outcome call on an interval also needs its error rates stated, which the draft
does not do and which S9 gives.

## Further threats

| id | threat | which numbers it touches | the check | covered by the draft |
|---|---|---|---|---|
| S1 | The share divides by a noisy denominator that shares v_A with the numerator. The ratio's expectation departs from the ratio of expectations by about the denominator's squared coefficient of variation, (1/n_L plus 1/n_R) over d squared, 0.8 at d of 0.5 with 10 per side, 0.1 at d of 1 with 20, 0.025 at d of 2 with 20. A true input follower reads below 0 by about var(v_A) over D squared. The error is confined to sessions near the separation threshold. | every per-session s, the pooled share, the kind call for weak states (Finkelstein's three, EPG) | A trial-level twin that plants x at the population values with the read half's per-trial spread, re-estimates v_A and v_B from fresh correct trials of 10, 20 and 50 per side at d of 0.5, 1 and 2, and reports the mean read share for planted 0, 0.5 and 1. Pass when the bias is under 0.05 at every cell the real data have, else the cells with larger bias are named and their sessions reported as described. | no, the small-denominator twin plants at the estimated values |
| S2 | Selection on the read half's d at 0.5 biases the admitted denominators upward and pulls the admitted sessions' shares toward the middle, since x on error trials follows the true separation and not the inflated estimate. The sign rule on the read half adds the same selection. | the share in every state whose sessions sit near d of 0.5, the fading or present call | Twin: true d of 0.4 and 0.6 with true share 1.0 and 0.0, the admitted sessions' mean read share against the planted value, pass when within 0.05. Control on the real arrays: each session's d with its standard error, the share plotted against d, and the pooled share at thresholds 0.5, 1.0 and with no threshold but the sign, in one table. | no |
| S3 | The pooled share is a weighted mean of session ratios, the opposite estimator to the one the hold protocol declared, and no reason is written. The weights are error counts, which couple to the denominators since error-rich sessions tend to have weak separation, so the weights and the denominators are not independent (hold S14, S17). | the pooled share and its interval in every state | Report the ratio of means in d units, sum over sessions of n_s times (mean x_s less v_A,s) over sigma_s, over sum of n_s times d_s, beside the weighted mean of ratios and the unweighted mean, declare one before the run, and plant a dominant session twin (one session with four times the errors and a different share) to show how far the three estimators move. | no |
| S4 | The twins "full own choice", "input follower" and "half way" set the error trials to v_B, v_A or the midpoint, which are the estimated values, so the estimator returns exactly 1, 0 and 0.5 with no noise and every twin passes by identity. | every twin verdict in the table | Plant every twin at the population level with the read half's trial counts and per-trial spread, as `mouse_hold_twins.py` does at the level of positions, and let the estimator re-estimate v_A, v_B, d and the admission. The pass rules stay. | no |
| S5 | The few-trials twin passes "or the state is reported too thin", which cannot fail, and the draft sets no minimum error count per session, so a session with one error enters with weight one and a per-trial s whose standard error is 1 over d times root n_err, about 0.9 at d of 0.5 with 5 errors. | per-session s, the pooled share's spread, the interval | Declare a minimum of 5 error trials per session for the registered share and report the sessions dropped. Judge the few-trials twin on coverage and bias alone at 3, 5 and 10 errors per session. Report the pooled share with the minimum at 1, 5 and 10 as a sensitivity row. | partly, the twin exists but its rule cannot fail |
| S6 | The shuffled-label control draws correct trials from the set that defines v_A and reads them with the same v_A and v_B, so its expectation is exactly 0 by identity, its spread is below that of an equal number of independent trials, and it shares the denominator with the real share, so it says nothing about denominator noise. The hold's S7 and M7 made the same finding about the sham. The D-298 and D-300 rule is about a false-alarm rate's interval and is borrowed here with the unit changed to share units, which has no calibration meaning. | the negative control, the "chance is 0 by construction" sentence, the null's pass or fail | Drop the control's pass rule. Keep the draw as a noise floor: draw the trials, remove them from the v_A estimate for that draw, read them, and report the spread of the null share over 400 draws per state as the width below which two shares cannot be told apart, in the same place the hold's null floor was reported. Write that its mean is 0 by construction and cannot fail. | no |
| S7 | The random axis's pass rate on the separation test depends on session size and on the kept unit count, not on the test. At true d of 0 it clears 0.5 about 13% of the time at 10 per side and 6% at 20, so the 90% bar is marginal for small sessions and trivial for large ones. A random unit vector over k units has an expected cosine with the choice axis near 0.8 over root k, 0.36 at 5 units and 0.18 at 20, so in a session whose choice axis has d of 2 the random axis's expected d is 0.7 at 5 units and 0.36 at 20, and it passes for an honest reason. Where admitted, its share is the choice share diluted, so "its interval must include 0" can fail honestly too (hold S8). | the negative control for the separation test, the random axis's share | Compute the expected pass rate from each session's n and k before the run and judge the random axis against that, not against 90%. Add a random axis drawn in the complement of the choice axis and the mean-rate axis as the readable non-plan axis, both read with the full recipe. Report the random axis's admission by unit count tertile. | partly |
| S8 | The separation test's power. A state at true d of 0.2 is admitted about 25% of the time at 10 per side and 17% at 20, so the fading twin as written will miss its 90% bar at Finkelstein's and Inagaki's session sizes through noise in d, and the test admits weak states at a rate the draft has not stated. | the fading or present call, the count of sessions dropped, the fading twin | Report the expected refusal rate of d of 0.2 and 0.0 at the real sessions' n per side, judge the fading twin against that curve, and report every session's d with its standard error. Consider a rule on the interval of d (its lower end above 0) beside the point at 0.5, and declare one. | the twin exists, its bar is wrong |
| S9 | No interval level is declared anywhere in the draft, the hold used 90% and the drive used 95%. A three-outcome call reads "high" from the lower end, a one-sided test at half the interval's complement, 5% at 90% or 2.5% at 95% nominal, and with coverage at 77 to 84% (hold M10) the real one-sided error at a true share of 0.5 is nearer 10%. | every kind call, the positive control's pass, parts one to three of the claim | Declare the level. Twin at the threshold: planted own-choice share of exactly 0.5 at the real cluster counts, the false "high" rate and the false "low" rate each with a Wilson interval whose upper end must be at or below 10% under D-298's rule, and the same at a planted drive share of 0.1. | no |
| S10 | The cluster bootstrap over few clusters. The draft gives a number to a state present in 5 sessions of 3 mice. Three clusters give 10 distinct resamples, so a percentile interval from them is not an interval. The hold's coverage twin found 77 to 84% at 5 to 6 mice for a ratio with a mouse effect of 0.15, and the share is a ratio of the same kind. Finkelstein's right ALM and vS1, EPG after stretch filtering and FC2 after it sit in this range. | every interval over mice or flies, every call in a small state | Raise the floor for a call to 5 clusters as the hold did, describe 3 to 4 cluster states with the interval over sessions and no call. Coverage twin at 3, 5, 7 and 10 clusters with a cluster effect of 0.1 and 0.2 on the share, reporting coverage of the declared interval, pass at 85% as before. Report the number of distinct resamples beside each interval. | no, 3 mice allowed |
| S11 | Many states against one law with no correction. The scope under D-388 item 9 is about 10 states (ALM in 000363 and Inagaki, Chen's two hemispheres, Finkelstein's three, FC2, EPG, Li 2016 being out of scope), each with one or two numbers and three outcomes. Part one of the claim, "at least one goal in use per system", is a disjunction over states, so its false pass rate is the sum of the states' false "high on both" rates. | parts one and two of the claim, the overall verdict | Declare, per system, the one goal state (ALM at the end of the delay, FC2) that tests part one, with the others described only. Report the family-wise false "goal in use" rate from the S9 twin multiplied over the declared states. For part two, the pairwise non-overlap rule is already conservative and needs no correction, but say so. | no |
| S12 | Both thresholds sit where read numbers already place ALM. Every exploratory drive share read on 11 December is 0.14 to 0.30, above 0.1, and D-196's and M2's sorting shares imply an ALM own-choice share near 0.5 to 0.67 under a normal approximation. The draft's "fixed before any number" is not true for the drive threshold and only partly true for the own-choice one. | the drive call for ALM in 000363 and Inagaki, the own-choice call for ALM in Finkelstein and Chen | Argument and document: write the predicted calls from the read numbers into the protocol before phase 3, justify 0.1 without reference to the drive results (for example as the top of the drive twins' false-alarm range at a planted 0), and report phase 3's calls beside the predictions so the reader sees what the run added. | no |
| S13 | A state that carries nothing on error trials sits at the mean of the correct trials, which is the midpoint of v_A and v_B when the two sides are balanced, so it reads 0.5 exactly. A mixture of silent errors (lapses, disengagement) and planned errors then reads above 0.5, and "high" means "errors are not instruction-following states" rather than "the state carries the choice". The threshold cannot separate half following from half silence. | the own-choice share and the "high" call in every mouse state | Twin: a mixture with a fraction p of error trials at v_B and the rest at the midpoint with the correct trials' spread, for p of 0.3, 0.5 and 0.7, reporting the read share and the call. Control on the real arrays: the distribution of per-trial s per state (two modes against one), the spread of x on error trials against correct trials, and the sorting share of D-196 reported beside s. Document the alternative reading of 0.5. | no |
| S14 | Weighting by error counts gives the number to the worst-performing sessions, where lapses are common and separation is weakest, and sessions of a disengaged mouse can carry a dataset. The draft's imbalance of sides within a session also moves the correct-trial mean off the midpoint. | the pooled share per state, its interval over mice | Report the share by session performance tertile and the unweighted mean of session shares beside the weighted one. Report left and right error trials' shares separately per state (the hold's M15 two-sided lesson), since a bias block gives errors on one side only. | no |
| S15 | The time course applies the late-window axis to every bin, so a choice signal that rotates through the delay reads as "fading early" or "forming late" when the information is present along another direction. With 6 to 10 bins per state and no correction the course invites a reading it was not built for. | the time course, the "forms only near the go cue" sentence, any kind call that leans on it | Document that the course is on the late axis only and carries no call. Report beside it the per-bin separation with an axis fitted per bin on the axis half, as a shape check. No bin is tested. | partly, reported only |
| S16 | The movement check has no decision rule. The number when the 0.4 s window and the 0.8 to 0.4 s window disagree is not fixed, and the movement twin tests arithmetic. | the own-choice share in every mouse state, the kind call | Declare the late window as the number and a mark "late rising" when the share rises by more than 0.2 between the windows. Add Inagaki's fixed-delay against random-delay sessions at matched delay length as a described control, since preparation rises before a predictable go cue only. | partly |
| S17 | Fly, the goal is the circular mean of every walking frame of the stretch, including the excursion frames the share reads. An excursion of length T_e in a stretch of length T pulls the goal toward itself by about T_e over T times its size, which shrinks the denominator wrap(goal less bar) and inflates every non-zero share, for a goal state above 1. The behaviour-matching value is fitted on the frames it is tested on. | the fly share for FC2 and EPG, the "separation" sentence | Define the goal from the stretch's frames outside the excursion being read, with a 5 s margin on each side, or from the fit stretches alone where the goal is stable across them, and report both. Twin: a planted goal state with excursions of 5, 15 and 30 s in 60 s stretches, the read share against 1. | no |
| S18 | Fly, a slow integrator of heading is a goal for free. A low-pass filter of the bar with a time constant longer than the excursion sits near the stretch mean during every excursion, so a copy of the compass smoothed over tens of seconds reads a high share with no goal in it. This is the main route to a false "copy" or "goal in use" for FC2 and for any filtered compass. | the FC2 share, the positive control, the fly's kind call | Twin: the bar low-pass filtered at 2, 5 and 20 s with FC2's read noise, the share read as a function of excursion duration, pass when the recipe reports the filter's share falling with duration while a planted goal's does not. Control on the real arrays: the share by excursion duration tertile and the first-half window the draft already names, with the sentence that a share that falls with duration is a filter. | partly, the first-half window exists, no twin |
| S19 | Fly, wrapping near the antipode. The denominator wrap(goal less bar) runs to 180° and the numerator is wrapped about 0, so at excursions beyond about 150° a goal state's phase noise flips the numerator's sign and a frame reads near minus 1 instead of near 1, giving heavy tails per frame. `fly_hold_drive.py` wraps about half the jump for this reason (signed_displacement) and the draft does not reuse it. | per-frame s in the fly, per-stretch means, the fly share | Wrap the numerator about half the denominator as signed_displacement does, or cap the disagreeing rule at 135° and report the share of frames beyond it. Twin: a planted goal state at excursions of 60°, 120° and 170° read both ways. | no |
| S20 | Fly, frames within a stretch are autocorrelated and a stretch with spread under 60° has its frames beyond 45° in one or two excursions, so a per-stretch mean rests on one event and a fly on a handful. After the 60 s walking rule, the spread rule and the odd and even split, the flies with readable disagreeing frames may be 5 to 8 for FC2 and fewer for EPG, where S10 applies. | the fly share's interval, the 5 fly floor | Count excursions per fly before the run and require 3 for a fly to enter. Report the number of flies and excursions beside every fly number. Coverage twin at 5, 8 and 12 flies with the real excursion counts. | partly, a 5 fly floor exists |
| S21 | Fly, the amplitude floor selects frames, and bump amplitude can differ when the fly is off its goal, so the readable disagreeing frames are a selected subset of excursions and the selection can correlate with the share. | the fly share, the "readability" separation sentence | Report the share of disagreeing frames below the floor against agreeing frames per recording, and the fly share with the floor halved and doubled as a sensitivity row. | no |
| S22 | Drive share, the denominator near chance in resamples. `drive` returns None at a control share at or below 0.5 and `interval` drops such draws up to 10%, so cluster resamples that draw the weakest mice leave the bootstrap silently and the interval is truncated. A mouse at 0.6 has a denominator of 0.1 and enters a 7 mouse resample three times in some draws. Ceiling compresses the fall for a control share near 1. | the drive share's intervals over mice, the "high" call at 0.1 | Report the number of dropped draws per cell. Twin: cells with the real session counts at a control share of 0.6, 0.8 and 0.95 with a planted drive of 0.1, reporting coverage, the dropped draws and the false "high" rate at a planted 0.1 under the lower-end rule. Declare in advance what a cell with more than 2% dropped draws is reported as. | partly, D-388's fixes, nothing on near-chance draws |
| S23 | The positive control has no rule for "undecided". The draft reads the law only if ALM is not low or fading in every dataset, but the likely outcome under S12 is an interval that includes 0.5, which is neither low nor high, and the draft does not say whether the law is then read. | the positive control, whether phase 3 reads the law | Declare before the run: the law is read when the positive control is high in at least one mouse dataset and FC2 is high, is described without a call when either is undecided, and is not read when either is low or fading. | no |
| S24 | The kinds twin plants pairs far from both thresholds (0.8 and 0.3, 0.8 and 0.0, 0.2 and 0.0) and so passes under any threshold. It says nothing about the error of the call near 0.5 and 0.1, which is where ALM will sit. | the kind calls | Plant pairs at the thresholds: own-choice 0.5 with drive 0.3, own-choice 0.8 with drive 0.1, and 0.6 with 0.2, each at the real cluster counts, reporting the rate of each of the three calls. Pass when a planted threshold value is called "high" or "low" in at most 10% of twins and 0.6 with 0.2 is called goal in use in at least 80%. | no |
| S25 | The fly's two states read their construction. The compass is defined as the population that tracks the bar, so EPG at the input-matching value is the definition of the state and not a finding, and FC2's offset is fitted on frames where bar and goal agree, so a state that sits at the goal reads 1 by the way its offset was set. As hold S1 and S8 said of the mouse, a pass here reproduces the authors' own description. | the fly's positive control and input follower, the fly's contribution to parts one and three | Document: the fly section must say that EPG near 0 and FC2 near 1 are the authors' own readings of the two populations and that the new evidence is the share's value between them and its behaviour under S17 to S19, with the drive share as a lower bound only. | no |

## The three most likely false calls and the one twin

The first false "goal in use" comes from S12, S13 and S9 together. ALM's drive share is already
above 0.1 from read numbers, so its kind rests on the own-choice call alone, the read sorting
shares place that share near 0.6, a silent-on-errors state reads 0.5 by construction, and an
interval that covers 77 to 84% instead of its nominal level turns an undecided state into a
"high" one about one time in ten. The second is S18 with S17, a false "copy" or "goal in use" in
the fly: any slow filter of heading sits near a goal defined as the mean of the same frames, and
the current wrapping and goal definition both push the share up. The third is S2 with S1, in the
other direction: the separation threshold pulls weak states toward the middle, so a true copy in
Finkelstein's or Chen's hemispheres reads undecided and part three is never tested, a false
"nothing found" that looks like caution.

The one twin I would insist on is a trial-level twin, planted at the population level with the
read half's real trial counts and spread per session, re-estimating v_A, v_B and d from fresh
correct trials, with the own-choice share planted at exactly 0.5 and the true d at 0.4, 0.6 and
2.0, in 3, 5 and 7 clusters with a cluster effect of 0.15. It must report the read share's bias,
the coverage of the declared interval, and the rate at which 0.5 is called "high", whose Wilson
upper end must be at or below 10%. Until that twin passes, every "high" call in the mouse is a
reading of the interval's width and of the admission rule, not of the state.
