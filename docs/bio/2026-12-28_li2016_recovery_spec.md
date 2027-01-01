# Li 2016: the predicted recovery after one-sided light, a spec

Status: draft of 28 December 2026 under item 2 of Aarushi's queue of that day (D-506), for her
ruling. This is the protocol of step 4 of D-313. No trial of Li 2016 has been opened for it. The
prediction was committed at ca3364d and its 400 ms share at 66a2fbe, both before this spec was
written. The twin power check was committed at 595dd6c, rerun at 2d2f8a1, and read with a spread
between mice at 9a99781. Nothing reads a silenced trial before this spec is ruled on, and the score
half stays closed until Aarushi writes score. The document is written for a reader who cannot open
the project's repository.

Closed on 28 December 2026 (D-511): not testable at the fit half's sizes under the rule of D-510,
with no silenced trial of Li opened. The mouse's push return stays an untested prediction.

## The question

In Li et al. 2016 (DOI 10.1038/nature17643), light silences the left premotor cortex (ALM) of a
mouse for 0.8 s from the start of a 1.7 s delay, while the left side is recorded. The paper reports
that the recorded side's selectivity comes back before the go cue, and it attributes the return to
the other hemisphere. This spec asks what the project's one-state model, fitted to Chen 2021,
predicts for that return, and how the prediction is tested on the fit half of Li's silenced trials.

## The model and the light

| part | value | record |
|---|---|---|
| form | two options, drift 0.5 k x (1 minus x squared), wells at plus and minus 1 | `forward.py` |
| k | 3.375 per second (1.474 to 6.102) | D-443, `reports/bio/forward/fit_data.json` |
| s | 1.115 per root second (0.992 to 1.269) | D-443 |
| starting variance | 0.2305, the state's, from Chen's measured 0.3057 | D-444's outputs, checked equal |
| form of the reading | the trial average of D-444 item two, the mean over trials on the fit's chain | D-444 |
| the light | one side, from the delay's start for 0.8 s of 1.7 s, keeping half the state and stopping the pull while on, the noise going on | `forward.Removal`, sides 1, q 0 |
| check | the chain gives D-444's half-return of a push of 0.1 exactly, 0.636 s | `prediction.json` |

The share is the mean with light over the mean without it, both signed by the instructed side.

## The prediction, committed before this spec

| reading | at the fitted values | at the ends of the fitted intervals | commit |
|---|---|---|---|
| time from the light's end after which the share stays at or above 0.8 until the go cue (registered) | never within the wait | never at all six ends | ca3364d |
| share over the last 400 ms before the go cue | 0.62 | 0.55 to 0.67 | 66a2fbe |
| share at the go cue | 0.62 | 0.54 to 0.67 | ca3364d |
| share at the light's end | 0.80 | 0.71 to 0.89 | ca3364d |
| Li's rule, the first time the share reaches 0.8 | 0 s | 0 s at two ends, never at four | 66a2fbe |
| single-trial form, withdrawn by D-444, for comparison only | 0.27 s | 0.15 to 0.62 s | ca3364d |

The interval is the range over the six corners made by the two ends of k's interval and the value
and two ends of s's. The fit's resamples were not kept, and making them again would read Chen's
files, so this is not a resampled interval.

## Why the model predicts no recovery

The means through the wait at the fitted values, state units:

| time from the delay's start (s) | 0 | 0.4 | 0.8 | 0.9 | 1.0 | 1.2 | 1.4 | 1.7 |
|---|---|---|---|---|---|---|---|---|
| without light | 1.00 | 0.77 | 0.62 | 0.59 | 0.56 | 0.51 | 0.46 | 0.39 |
| with light | 0.50 | 0.50 | 0.50 | 0.40 | 0.37 | 0.32 | 0.28 | 0.24 |
| share | 0.50 | 0.65 | 0.80 | 0.68 | 0.65 | 0.63 | 0.62 | 0.62 |

The light halves the state and switches the pull off. With no pull the lit trials spread around
0.5 and their mean stays there, while the mean without light falls as trials cross between the
wells. So the share is 0.80 when the light ends. Then the pull returns, the lit trials sit nearer
the barrier at 0, more of them cross to the wrong well, and the share falls to 0.62 by the go cue.
The model has one state and nothing that keeps a copy of the plan while the light is on. A return
would need a second store, such as the other hemisphere Li 2016 name.

Beside the prediction, not part of it: during the light the recorded side looks emptied in Li's
Extended Data Fig. 8 (ROC 0.54 under ipsilateral light against 0.72 in control, during the light).
If the light emptied the model's state, the share would be 0 for the rest of the wait, since a
state at 0 with no pull splits evenly between the wells. Either way the model predicts no return.

## What Li 2016 report, so the test is not blind

Quoted from the author manuscript in PubMed Central (PMC5081260). The corrigendum (Nature 537,
122, 2016, DOI 10.1038/nature18623) makes five corrections, and states that the online article has
been corrected and that the conclusions stand. The original wording of four of them is in the
author manuscript as quoted below, and the fifth, Fig. 2b's asterisks, already reads as corrected
there.

| place | original | corrected |
|---|---|---|
| Fig. 2b legend | one asterisk for P < 0.01 | two asterisks, the same threshold |
| Methods, light at several cortical locations | galvo step time under 4.8 ms | step time under 0.2 ms, dwell time over 4.8 ms |
| Extended Data Fig. 4c, bottom three panels | y axis 0 to 2 | y axis minus 1 to 1 |
| Extended Data Fig. 5a legend, Tlx_PL56-Cre mice | cites ref. 50 | cites ref. 46 |
| Extended Data Fig. 6b legend | low lick-right performance in sessions 1 and 4, trajectories near the control lick-right ones in 2, 3 and 5 | sessions 1, 3 and 4, and sessions 2 and 5 |

None touches a number quoted below or tested against: Fig. 2e, Fig. 5e, Extended Data Figs 7 and 8,
the ROC values, the 80% rule, the light's 0.8 s and 200 ms ramp, the 1.7 s delay or the 38 sessions.
The galvo correction concerns light at several spots, as in code 8, and the model has no spot
geometry, so the forecast is unchanged. Extended Data Fig. 7e's bilateral ROC, printed as 0.54 plus
or minus 0.8, is not corrected and is not tested against.

The light in these sessions: "a fixed 1.7 s delay epoch was used to allow more time for neuronal
activity to recovery after photoinhibition. We photoinhibited for 0.8 s, including a 200 ms ramp
during offset, either at the beginning of the sample epoch or at the beginning of the delay epoch."

Their rule: "we looked for the first time bin when selectivity on photoinhibition trials reached
80 % of the control selectivity".

| what | value | where |
|---|---|---|
| selectivity back to 80%, light on the recorded side | 538 plus or minus 178 ms | Fig. 2e legend |
| the same, light on the other side | 192 plus or minus 114 ms | Fig. 2e legend |
| the same, light on both sides | no recovery | Fig. 2e legend |
| ROC along the coding direction at the delay's end | control 0.76, recorded side lit 0.73, other side lit 0.74, both lit 0.58 | Results, Fig. 3c, Extended Data Fig. 8 |
| after the corpus callosum is cut, light on the recorded side | no recovery | Fig. 5e legend |

The attribution, from the abstract: "Perturbations to one hemisphere are thus corrected by
information from the other hemisphere." From the Results: "After unilateral perturbation,
information from the unperturbed side helps recover function of the perturbed side." On light
falling on the other side: "ALM activity was hardly affected by contralateral photoinhibition".

So the paper reports a return to 80% in about 0.54 s on these very trials, and the model predicts
none. The test is not blind. It checks, on our own reading of the fit half, a published result the
model contradicts. A refutation is the expected outcome, and it would be recorded as the one-state
model lacking the second store Li 2016 name. The callosotomy sessions are out of the data (S1,
D-68), so the test cannot check that cutting removes the return.

## The trials the test reads

- The fit half of D-127. Every silenced trial of Li is listed with its half in
  `prereg/bio_phase1_heldout.tsv`, split by session, instructed side and condition.
- Codes 4 (left side, one spot) and 8 (left side, four spots): the recorded side lit from the
  delay's start for 0.8 s of 1.7 s. 38 sessions of 10 mice with no session rule, about 601 trials
  in the fit half (982 and 240 in all, code 8 in 6 sessions of 3 mice).
- The undisturbed trials of the same sessions, correct and incorrect, for the mean without light.
  They are not locked, and D-389 marks them as read once for the own-choice share.
- Described beside, not called: codes 5 and 9, the same light on the right side, which is not
  recorded. The one-state model gives them the same share as codes 4 and 8, since its light does not
  know a side, while the paper reports little effect. About 573 trials in the fit half.
- Out: codes 1 to 3 (another experiment, 0.5 s of light in a 1.3 s delay), codes 6 and 7 (both
  sides, M6's), and the score half, closed until Aarushi writes score.

The plan coordinate is the project's standard read, as in the forward model's fit on Chen (D-443):
the axis is set on half of each session's correct undisturbed trials, which then leave the curves,
and every other trial is projected on it in 50 ms bins. A session's scale for pooling is the mean of
its remaining undisturbed reads over the whole wait. The scale from the last 100 ms that the fit
uses was tried in the twin pilot and blows up at Li's unit counts, 4 to 38 a session.

## The reading and the call

The registered reading of D-506 is the time to recover to 80%, as committed. At the fit half's
sizes it cannot carry a call. In 100 ms windows it calls a return in 18.0% of twin sets with no
restoration planted, far over the 5% bar. Li's own rule does worse, at 71.5%.

Amended after the twin check, accepted by Aarushi on 28 December 2026 with the interval ruled the
same day (D-507): the call is on the share over the last 400 ms before the go cue, the length of
Li's own windows. Each mouse's share is its lit trials' reads over those 400 ms over its undisturbed
reads, pooled over its sessions with each session weighted by its lit trials. The point is the mean
of the mice's shares. The 95% interval is that mean plus or minus Student's t on mice less one
degrees of freedom, 9 for the fit half's 10 mice, times the standard deviation of the mice's shares
over the root of their number. The mouse is the unit of replication, since sessions from one mouse
are not independent.

- The forecast is refuted, more return than predicted, when the interval lies wholly above 0.67,
  the top of the forecast's interval (0.670 as committed).
- The forecast holds when the interval overlaps 0.55 to 0.67.
- It is refuted the other way when the interval lies wholly below 0.55, the bottom of the
  forecast's interval (0.545 as committed).
- The share pooled over sessions with a 95% interval from 500 resamples of the sessions is
  reported as description only.
- The time to 80% in 100 ms windows, Li's rule and the share at the go cue are reported as
  description, with the curve through the wait.

The call is on code 4 alone, one spot on the recorded side (D-509). Its power with full restoration
is about 55%, 49.2% to 54.4% at the realistic spreads between mice of 0.05 to 0.168 and 55.2% with
none, and its false calls are 1 to 2% counting both sides (Code 4 alone, below). A result matching
the forecast is reported as not distinguished from the forecast at about 55% power, and a result not
matching it is reported as a miss of the forecast at a false-call rate of 1 to 2%, as D-507 set
down. The spreads are borrowed from the drive test (D-389) and are not Li's own. Codes 4 and 8
pooled, whose power is 66% to 72% at those spreads (65.7% to 71.6% in the twins below), and code 8
alone are described beside it and decide nothing. The reason is Li 2016 Extended Data Fig. 7e: with
four spots on the recorded side, as in code 8, the ROC along the coding direction at the delay's end
is 0.64 ± 0.10 against 0.80 ± 0.08 in control, in 3 mice.

## Amendment after the twin check

What was registered under D-506 item 2 is the time for the share to recover to 80% of the no-light
value, the measure Li 2016 report. The prediction for it was committed at ca3364d. The twin power
check, run at the fit half's sizes at 595dd6c and again at 2d2f8a1, found that this reading calls a
return in 18.0% of sets with no restoration planted, against a bar of 5%. The call therefore moved
to the share over the last 400 ms, whose forecast was committed at 66a2fbe before this spec, with a
t interval over mice. That call refutes the forecast in 72.5% of sets with full restoration and,
counting both sides, in 1.3% with none. With a spread between mice of 0.168 planted (9a99781) it
refutes in 65.7% and 1.6%. Its power is under the 80% bar, and it was chosen over the interval over
sessions because sessions from one mouse are not independent. The change was made after the twin
check and before any trial of Li was opened, and it is reported as an amendment wherever the result
is reported, the paper included. The time to 80% stays as a reading and is reported as description.

## The twin power check

Run at 2d2f8a1, `scripts/bio/li2016_recovery_twins.py`, 1,000 sets in 76 s on battery, no trial of
Li opened. The sizes are the fit half's from the counts on the data card: 38 sessions, 10 mice, 601
lit trials and 3,321 undisturbed trials. Each session's read noise is Chen's median r, 0.62 option
spacings a 50 ms bin, times the root of 128 over the session's median units, 1.14 to 3.53 with a
median of 1.76. Trials follow the model at Chen's values in 2 ms steps.

Restoration is planted after the light (D-322) by mixing each lit trial with the path the same
trial takes without light, under the same noise, with the weight c (1 minus exp(-a t)) from the
light's end. Full is c 1 at a = k, partial c 0.5 at a = k, none c 0. Slow full, c 1 at a = k / 2,
is run beside.

| reading and call | full | partial | none | slow full |
|---|---|---|---|---|
| share over the last 400 ms, median over sets | 0.99 | 0.82 | 0.64 | 0.91 |
| 400 ms share, mouse t interval wholly above 0.67 (the call) | 72.5% (69.7 to 75.2) | 20.5% | 1.0% (0.5 to 1.8) | 49.4% |
| 400 ms share, session interval wholly above 0.67 (description) | 85.2% (82.9 to 87.3) | 28.5% | 0.8% (0.4 to 1.6) | 63.4% |
| session interval covers the forecast 0.62 | 7.1% | 53.0% | 93.6% | 21.3% |
| registered time to 80%, 100 ms windows, finite | 86.8% (84.6 to 88.8) | 52.5% | 18.0% (15.7 to 20.5) | 75.0% |
| Li's rule, first window at 80% | 100% | 97.0% | 71.5% | 99.4% |

Intervals are Wilson's at 95%. With no spread between mice, the session interval reaches the bars,
80% power and at most 5% false calls, for full restoration at the model's own rate, and the t
interval over mice, the call, holds the false-call bar at 72.5% power. Neither reaches 80% for slow
full. With no restoration the twins' median share is 0.64 against the forecast's 0.62, a small
upward pull from pooling a ratio of noisy means.

### A spread between mice

The twins above hold no variation between mice. Every session runs at the same k, s, light and
restoration, so sessions and mice differ only in trial counts, read noise and trial-level noise,
and the mice are labels that group sessions for the t interval. The rerun at 9a99781 plants one:
each twin mouse draws a shift of its true share once, normal with a standard deviation of 0.05,
0.09, 0.168 or 0.388, and keeps it in all its sessions, as D-389 did for the drive test. The values
are D-389's spreads of the drive share between mice from read cells, 0.090 on Inagaki and 0.168
weighted and 0.388 unweighted on 000363's late light. They are borrowed from another measure, since
Li's silenced trials are closed. The same 1,000 sets and the same resamples are read at every
spread, the shifts drawn from their own random stream, so the reading with no spread reproduces the
table above exactly. False calls here count both sides, the interval wholly above 0.670 or wholly
below 0.545. The run took 40 s on mains, and no trial of Li was opened.

| spread between mice | 0 | 0.05 | 0.09 | 0.168 | 0.388 |
|---|---|---|---|---|---|
| mouse t interval, false calls with none | 1.3% (0.8 to 2.2) | 1.2% | 1.1% | 1.6% (1.0 to 2.6) | 1.9% (1.2 to 2.9) |
| mouse t interval, covers the forecast with none | 95.2% | 95.0% | 95.3% | 95.3% | 95.5% |
| mouse t interval, refutes with full | 72.5% (69.7 to 75.2) | 71.6% | 70.2% | 65.7% (62.7 to 68.6) | 41.1% (38.1 to 44.2) |
| mouse t interval, refutes with partial | 20.5% | 20.5% | 19.5% | 17.4% | 11.8% |
| mouse t interval, refutes with slow full | 49.4% | 48.1% | 46.2% | 40.9% | 24.8% |
| session interval, false calls with none | 1.1% (0.6 to 2.0) | 1.3% | 1.7% | 2.8% (1.9 to 4.0) | 8.1% (6.6 to 10.0) |
| session interval, covers the forecast with none | 93.6% | 93.8% | 93.1% | 91.5% | 83.6% |
| session interval, refutes with full | 85.2% | 84.6% | 83.9% | 80.6% | 68.8% |

The session interval's low false-call rate holds only while mice do not differ. It rises with the
spread, to 2.8% at the weighted value and 8.1% at the stress value, over the 5% bar, and its cover
of the forecast falls to 84%, because resampling sessions treats a mouse's sessions as independent.
The t interval over mice keeps its false calls between 1.1% and 1.9% and its cover near 95% at
every spread. Its cost is power, under the 80% bar at every spread, so a result that holds the
forecast is weak evidence against full restoration.

### Code 4 alone

Under Aarushi's ruling on point 3, code 4 alone, one spot on the recorded side, decides if its own
twin power check reaches the bar. The check reads the same model at code 4's sizes: 32 sessions of
10 mice and 482 lit trials (`twins_1000_mice_code4.json`, 33 s on mains, no trial of Li opened).

| spread between mice | 0 | 0.05 | 0.09 | 0.168 | 0.388 |
|---|---|---|---|---|---|
| mouse t interval, refutes with full | 55.2% (52.1 to 58.3) | 54.4% | 52.8% | 49.2% (46.1 to 52.3) | 33.5% |
| mouse t interval, false calls with none | 1.0% (0.5 to 1.8) | 1.1% | 1.6% | 1.8% | 2.2% (1.5 to 3.3) |
| mouse t interval, refutes with partial | 13.6% | 14.6% | 14.2% | 13.3% | 10.2% |
| mouse t interval, refutes with slow full | 32.3% | 32.4% | 31.7% | 29.9% | 21.3% |
| session interval, refutes with full (description) | 75.9% | 74.9% | 75.3% | 71.5% | 61.3% |

The false-call bar holds, and power with full restoration, 49% to 55% at the realistic spreads, is
well under the 80% bar. The condition of the ruling was not met, so the point went back to Aarushi
before any trial opened. She then ruled that code 4 decides at this power, with the power and the
false-call rate written beside the result (D-509).

## What it cannot show

- Why the state returns, if it does. The test says only whether the one-state model's forecast
  holds on these trials.
- The spread between mice in the twins is borrowed from the drive share and is not Li's own, and
  the twins plant no spread between sessions of one mouse beyond the read noise.
- The read noise is derived from Chen's by unit counts, on the assumption that a linear read's
  variance falls as one over the units.
- The model's light ends at once, and Li's ramps down over its last 200 ms.
- Planted restoration has a chosen shape. Li's own time, 0.54 s from a recorded side nearly
  emptied, is not planted, since the model's light leaves half.

## Points for the ruling

1. The call. Ruled on 28 December (D-507): the 400 ms share replaces the time to 80% as the call,
   the time being described, recorded as an amendment made after the twin check.
2. The interval. Ruled on 28 December (D-507): the t interval over mice, since sessions from the
   same mouse are not independent and the mouse is the unit of replication. The interval over
   sessions is reported as description only. The twin arm with a spread between mice was run at
   9a99781.
3. Ruled on 28 December (D-509): code 4 alone decides at its measured power of about 55%, with that
   power and the false-call rate of 1 to 2% written beside the result. A result matching the
   forecast is reported as not distinguished from the forecast at about 55% power, and a result not
   matching it as a miss of the forecast at a false-call rate of 1 to 2%, as D-507 set down. Codes 4
   and 8 pooled, and code 8 alone, are described and decide nothing, the reason being Li's ROC of
   0.64 against 0.80 under four spots on the recorded side (Extended Data Fig. 7e).
4. Ruled on 28 December (D-509): codes 5 and 9 are described only, not called.
5. The corrigendum (Nature 537, 122, 2016, DOI 10.1038/nature18623), read on 28 December. None of
   its five corrections changes the 0.54 s recovery or any number tested against (the table under
   What Li 2016 report). Opening Li's trials stays with point 6.
6. Ruled on 28 December (D-509): score. The fit half's silenced trials of codes 4, 8, 5 and 9 open
   for this test, read by `scripts/bio/li2016_recovery_read.py` as committed at 4918a08 before any
   trial opened. D-389 kept them closed until then. The score half of Li is not opened by this
   ruling.

## Time

The test reads the fit half with `scripts/bio/li2016_recovery_read.py`, committed before any trial
of Li opens. Its plan step opens no file and gives the twins' sizes: 38 sessions of 10 mice, 601 lit
trials of codes 4 and 8 (482 of code 4 in 32 sessions), 573 of codes 5 and 9, and 3,321 undisturbed
trials. Its read step refuses to start without a ledger row from D-509 on that names Li 2016 and
score, and it never selects a trial of the score half. It bins the undisturbed trials first and
stops with no silenced trial binned if a session has no axis or a unit not above zero. Its tests
read no data file: on a twin set it gives the twin script's numbers, and on synthetic spikes it
recovers a planted share of 0.6 and leaves the score half out. The 91 processed files of Li hold
38 MB in all, so the read should take about a minute and at most three, under the 5 minute line.

## The first read, stopped at its guard

Run on 28 December under D-509 with the script at d04fbcd, 3 s on battery. The first pass read the
undisturbed trials of all 38 sessions and dropped none. In 6 sessions of 4 mice, 5 of them among
code 4's 32 sessions with 69 of its 482 lit trials on the card, the unit, the mean of the remaining
undisturbed reads over the whole delay, is not above zero. The share is not defined there, so the
read stopped with no silenced trial binned (`reports/bio/li2016_recovery/read_fit_half.json`).

The remaining undisturbed trials sit at a median of 0.46 over the last 400 ms, against 1 for the
training trials by construction, and at or below zero in 5 sessions. Each mouse's mean over the last
400 ms, weighted by its code 4 trials, is above zero in all 10 mice, from 0.16 to 0.64. The point is
back with Aarushi before any silenced trial opens.

Corrected after the matched twins below: this section first said the twins sat near 1 over the last
400 ms and so did not carry the loss of separation off the axis. The model's undisturbed mean over
those 400 ms is 0.435, close to the real median, so that sentence was wrong. D-510's basis repeats
it. What the twins did not carry is the real variance and the sessions near or below zero.

## The matched twins (D-510)

Set down before they run. `scripts/bio/li2016_recovery_twins_matched.py` first reads the undisturbed
trials of code 4's 32 sessions with the reading script's first pass, which bins no silenced trial.
For each session it keeps the count, mean and variance of the reads over the last 400 ms of the
undisturbed trials the axis was not set on. The twins then read each model trial over those 400 ms
as the session's gain times the model's mean state, plus noise. The gain is the session's real mean
over the model's, negative where the real mean is, and the noise brings the variance to the real
one, floored at zero. The lit counts are the card's, as before.

Each mouse's share is the sum of its lit trials' reads over the sum, across its sessions, of each
session's lit trials times its undisturbed mean. No session has a scale of its own. The interval
over mice and the refutation are D-507's.

Power is refutation with full restoration. Under D-510 it is read at D-509's realistic spreads
between mice, 0.05, 0.09 and 0.168, and the rule is taken as met when power at each of them is at or
above 40%. Power with no spread and at 0.388, false calls with no restoration counting both sides,
and the partial and slow arms are reported beside it.

### Result

Run at 37d5f1d on battery. The calibration read the undisturbed trials of 32 sessions in 1.2 s and
no silenced trial. The twins ran 1,000 sets in 57 s: 32 sessions, 10 mice, 482 lit trials and 2,506
undisturbed trials, 3 sessions with a negative gain and 3 with the noise floored at zero
(`reports/bio/li2016_recovery/twins_1000_matched_code4.json`).

| spread between mice | 0 | 0.05 | 0.09 | 0.168 | 0.388 |
|---|---|---|---|---|---|
| refutes with full (power) | 5.2% | 5.1% (3.9 to 6.6) | 5.0% | 5.1% (3.9 to 6.6) | 5.3% |
| false calls with none, both sides | 1.2% | 1.1% | 1.2% | 1.4% | 1.5% |
| refutes with partial | 2.1% | 1.7% | 1.7% | 1.7% | 1.7% |
| refutes with slow full | 3.1% | 3.3% | 3.3% | 3.4% | 3.8% |
| median width of the mouse interval, full | 2.16 | 2.16 | 2.16 | 2.16 | 2.23 |

The gains sit near 1, median 1.03, since the model's undisturbed mean over the last 400 ms, 0.435,
is close to the real median, 0.446. The real variance, median 1.98, is about twice the 0.98 the
earlier twins carried at the median. The sessions whose mean is near or below zero leave two mice,
ANM255201 and ANM257636, with a weighted undisturbed mean of 0.16 and 0.20, and their shares then
carry a standard error near 2. The interval over mice has a median width of about 2.2, against a
forecast interval 0.125 wide, so it can seldom lie wholly outside it. Power with full restoration is
5.0% to 5.1% at the realistic spreads, under D-510's 40%. Under D-510 the Li test closes as not
testable at the fit half's sizes, with no silenced trial opened.

## Closed

Aarushi closed the test on 28 December under D-510 (D-511). Recalibrated power on code 4 is about 5%
at every realistic spread between mice, under the floor of 40% set before the matched twins ran, and
no silenced trial was opened. D-511 also corrects D-510's basis: the earlier twins' undisturbed mean
over the last 400 ms was 0.435, not near 1, and the six sessions with a unit at or below zero stand
as the reason for the scale set per mouse. Paper row 7 records the test as closed and the mouse's
push return as an untested prediction.
