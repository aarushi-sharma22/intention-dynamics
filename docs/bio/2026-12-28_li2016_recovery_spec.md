# Li 2016: the predicted recovery after one-sided light, a spec

Status: draft of 28 December 2026 under item 2 of Aarushi's queue of that day (D-506), for her
ruling. This is the protocol of step 4 of D-313. No trial of Li 2016 has been opened for it. The
prediction was committed at ca3364d and its 400 ms share at 66a2fbe, both before this spec was
written. The twin power check was committed at 595dd6c and rerun at 2d2f8a1. Nothing reads a
silenced trial before this spec is ruled on, and the score half stays closed until Aarushi writes
score. The document is written for a reader who cannot open the project's repository.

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

Quoted from the author manuscript in PubMed Central (PMC5081260). A corrigendum exists
(DOI 10.1038/nature18623) and has not been read. PubMed holds no abstract for it and the publisher's
page did not load, so these numbers are to be checked against it before the test runs.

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

Amended after the twin check, accepted by Aarushi on 28 December 2026: the call is on the share
over the last 400 ms before the go cue, the length of Li's own windows, pooled over sessions with
each session weighted by its lit trials, with a 95% interval from 500 resamples of the sessions.

- The forecast is refuted, more return than predicted, when the interval lies wholly above 0.67,
  the top of the forecast's interval.
- The forecast holds when the interval overlaps 0.55 to 0.67.
- It is refuted the other way when the interval lies wholly below 0.55.
- The time to 80% in 100 ms windows, Li's rule and the share at the go cue are reported as
  description, with the curve through the wait.

## Amendment after the twin check

What was registered under D-506 item 2 is the time for the share to recover to 80% of the no-light
value, the measure Li 2016 report. The prediction for it was committed at ca3364d. The twin power
check, run at the fit half's sizes at 595dd6c and again at 2d2f8a1, found that this reading calls a
return in 18.0% of sets with no restoration planted, against a bar of 5%. The call therefore moved
to the share over the last 400 ms, whose forecast was committed at 66a2fbe before this spec. That
call refutes the forecast in 85.2% of sets with full restoration and 0.8% with none. The change was
made after the twin check and before any trial of Li was opened, and it is reported as an amendment
wherever the result is reported, the paper included. The time to 80% stays as a reading and is
reported as description.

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
| 400 ms share, session interval wholly above 0.67 (proposed) | 85.2% (82.9 to 87.3) | 28.5% | 0.8% (0.4 to 1.6) | 63.4% |
| 400 ms share, mouse t interval wholly above 0.67 | 72.5% (69.7 to 75.2) | 20.5% | 1.0% (0.5 to 1.8) | 49.4% |
| session interval covers the forecast 0.62 | 7.1% | 53.0% | 93.6% | 21.3% |
| registered time to 80%, 100 ms windows, finite | 86.8% (84.6 to 88.8) | 52.5% | 18.0% (15.7 to 20.5) | 75.0% |
| Li's rule, first window at 80% | 100% | 97.0% | 71.5% | 99.4% |

Intervals are Wilson's at 95%. The proposed call reaches the bars, 80% power and at most 5% false
calls, for full restoration at the model's own rate. It does not for slow full, at 63.4%. With no
restoration the twins' median share is 0.64 against the forecast's 0.62, a small upward pull from
pooling a ratio of noisy means.

## What it cannot show

- Why the state returns, if it does. The test says only whether the one-state model's forecast
  holds on these trials.
- The twins have no spread between mice or sessions beyond the read noise, so the session interval
  may cover less than 95% on real data. The mouse interval is the safer one there, with less power.
- The read noise is derived from Chen's by unit counts, on the assumption that a linear read's
  variance falls as one over the units.
- The model's light ends at once, and Li's ramps down over its last 200 ms.
- Planted restoration has a chosen shape. Li's own time, 0.54 s from a recorded side nearly
  emptied, is not planted, since the model's light leaves half.

## Points for the ruling

1. The call. Accepted on 28 December: the 400 ms share replaces the time to 80% as the call, the
   time being described, recorded as an amendment made after the twin check. Its ledger row waits
   on Aarushi's confirmation of the wording.
2. The interval. Over sessions, which reaches the bars in the twins, or over mice with a t interval
   as D-389 used for the drive test, at 72.5% power. A twin arm with spread between mice could be
   run before the test, about 2 minutes.
3. Codes 4 and 8 pooled, or code 4 alone with code 8 described, since the paper reports less return
   with four spots (Extended Data Fig. 7e). Code 4 alone was not twinned.
4. Codes 5 and 9 described only, not called.
5. The corrigendum read before the test runs. It needs a fetch from the publisher or a copy from
   Aarushi.
6. The fit half's silenced trials of codes 4 and 8 (and 5 and 9 for description) open for this test
   on her ruling. D-389 has kept them closed until now.

## Time

The test reads the fit half of 38 sessions with the project's reader. A time estimate comes before
it runs, after the ruling.
