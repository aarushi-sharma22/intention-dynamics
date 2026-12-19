# Chen 2021: a joint fit of k, s and an offset for each trial

Status: written on 17 December 2026 under D-446, with the test that D-447 adds and the four regions
that D-448 fixes, committed at a780929 before the read half was opened. The check has since run. The
result is in `reports/bio/forward/fit_report.md`: an offset is present, both misses stay, and the
lick test is not settled. It is the third declared check on the same two misses, after D-444 item 3
and D-445 item 2.

## The question

The two-well model fitted to Chen 2021 misses two things in the mice. On error trials its activity
ends too near the side that was chosen, with an own-choice share of 0.82 against 0.58 to 0.64
measured. The model also makes too many errors, 70% correct against 82.0% and 80.5%.

Trials in the mice also stay different from each other for longer than the model allows. The
covariance between a trial's deviation in the first fifth of the wait and in the last is 0.242
(0.207 to 0.282), and simulated data from the fitted model give 0.124 (0.118 to 0.131). A fixed
offset for each trial would do this. D-445's check subtracted the whole covariance, which takes out
part of the model's own spread too, and k could not be read after it.

This check fits k, s and the offset's variance together, so that the model's own covariance is
counted. It asks whether an offset is there, and what k, s and the two misses are beside it.

## The model

1. The recorded coordinate is the state, plus an offset, plus the reading noise. The state follows
   the two-well form as before. The offset is one number for each trial, the same through the wait,
   with a mean of zero and a variance O. It does not depend on the state.
2. The offset is in the recording and not in the choice. The side that the trial ends on is the
   state's, so an offset does not move the action. The test that D-447 adds asks whether this holds.
3. With it, the spread in every bin is the state's spread plus O, and the covariance between the
   first and last fifths is the state's covariance plus O. The spread in the first bin is the
   state's starting variance plus O. The starting variance is therefore not a separate quantity.

## The fit

1. The trials are those of D-442: the read half, no silenced trial, and the trials that train the
   coordinate left out. The sessions, weights and reading noise are the same.
2. Two measurements enter: the spread in each bin, and the covariance between the first and the last
   fifth, taken as in D-445.
3. For each k and s, O is the value that makes the model's covariance equal the measured one. k and
   s are then the pair whose curve is nearest to the measured spread, with D-442's weights and
   search range. No weight between the curve and the covariance has to be chosen.
4. O may come out below zero. This keeps data without an offset from being pushed to one side. A
   value below zero is reported as it is and means that no offset was found. The search stops at
   minus the first bin's spread.
5. Intervals are 95% over mice, 1,000 resamples.

Where k is near zero the check cannot work. With no pull, a trial's starting point lasts through the
wait just as an offset does, and the two are the same thing. They come apart only when the pull
makes the starting point fade.

## What must hold before the read half is read this way

All of this is on simulated data with Chen 2021's sessions, trial counts and reading noise.

| test | planted | condition |
|---|---|---|
| recovery | k 3.38, s 1.12, first-bin spread 0.306, with O of 0, 0.1 and 0.2, 100 each | at each O, at least 80 of 100 give k and s within a factor of 1.5 and O within 0.05 |
| line for k | no pull, s at 0.5, 1 and 2 times 0.893, O of 0 and 0.2, 1,000 each | the highest 95th percentile of the fitted k is the new line |
| line for O | k 3.38, s 1.12, no offset, 1,000 | the 95th percentile of the fitted O is the line |

If recovery fails at any of the three offsets, the check ends there. The read half is not read this
way and the misses stand.

## What is read from the data

1. k is read if it is above its new line and if at least 80 of 100 simulated datasets at the fitted
   k, s and O give all three back.
2. An offset is called present if k is read, O is above its line and its interval is above zero.
3. The own-choice share and the correct rate at the new values are given beside the old ones and the
   mice's. Nothing is fitted to behaviour. A miss is closed by D-445's rule: the model's interval
   reaches the measured interval of all four tasks for the own-choice share, and both 82.0% and
   80.5% for the correct rate.

| result | what is recorded |
|---|---|
| k read, offset present, both misses close | the two-well form needs an offset for each trial, and its variance is a fifth fitted quantity (D-445) |
| k read, offset present, a miss stays | the offset is reported, and the miss stands as the form's limit |
| k read, no offset | the misses stand, and D-442's k and s stay as they are |
| k not read | the misses stand, and no offset is claimed |

## What Claude expects

The check can probably say whether an offset is there. It will probably not close the own-choice
miss. The offset does not enter the choice, so it can change behaviour only through a smaller
starting spread and other values of k and s. D-445's split already pushed both in that direction and
gave a correct rate of 80% and an own-choice share of 0.83.

This is also the third look at the same misses. If one closes here, that counts for less than if it
had closed on the first look.

## Where the offset sits (added on 17 December under D-447)

D-447 asks for a test on the read half: does a trial's early offset predict the lick beyond its
position at the end of the wait. Its answer decides what the offset is.

1. The trials, the weights and the trials left out are those of the fit. The early position is the
   mean over the first fifth of the wait and the end position the mean over the last fifth, each as
   the deviation from the mean of its session and instructed side.
2. A logistic regression gives the chance that the lick goes to the instructed side from both
   positions and the side's own rate of correct licks. The weight on the early position is the
   reading. Its interval is over mice, 1,000 resamples.
3. The same regression is run on 100 simulated datasets for each form below, so that the reading
   noise and the weights act on them as they do on the data.

The ruling names two outcomes. If the early position adds nothing, the offset is a read-out term
for each trial beside r, its variance is reported and the own-choice miss stays open. If it predicts
the lick, the offset is part of the state, and the model's valley is recorded as having extent
rather than a point.

Simulated data say that the first of these would be recorded against the wrong form. The position at
the end holds the offset too. If the offset is only in the recording, the lick does not depend on
it, and the early position helps by taking it out again, so it gets a negative weight. D-448 accepts
reading the sign instead. The numbers are from 100 simulated datasets each, with Chen 2021's
sessions and reading noise, at k 3.38 and a first-bin spread of 0.306. No data were read. The code
is `scripts/bio/forward_chen_joint.py`.

| form | weight on the early position beside the end position, middle and middle 95% |
|---|---|
| two wells, no offset | 0.08 (-0.05 to 0.18) |
| offset in the recording, O of 0.05 | -0.47 (-0.59 to -0.38) |
| offset in the recording, O of 0.1 | -0.93 (-1.02 to -0.82) |
| offset in the recording, O of 0.2 | -1.69 (-1.78 to -1.60) |
| offset in the state, both stable points moved by it, O of 0.1 | -0.06 (-0.18 to 0.03) |
| offset in the state, both stable points moved by it, O of 0.2 | -0.06 (-0.14 to 0.02) |
| a flat valley reaching 0.3 to each side of the stable point | 0.27 (0.16 to 0.36) |
| a flat valley reaching 0.5 to each side | 0.56 (0.46 to 0.66) |

The table that D-448 saw had 20 datasets a form and started each from a spread of 0.306 in the
state's own unit, which is 0.23 to 0.41 in the measured one. The start is now matched to the
measured first bin. The order of the forms is the same. The range of the moved stable points went
from -0.12 to 0.08 to -0.18 to 0.03, and the top of the range with no offset from 0.23 to 0.18.

The four regions, fixed by these intervals on 17 December before the read half was opened. They are
read on the 95% interval of the weight in the mice.

| region | the interval | recorded as |
|---|---|---|
| clearly negative | wholly below -0.18 and reaching -0.38 or lower | the offset is a read-out term beside r, its variance is reported, and the own-choice miss stays open |
| above the range with no offset | wholly above 0.18 | the offset is part of the state, and the valley has extent |
| about zero | meets -0.18 to 0.03, stays above -0.38 and does not pass 0.18 | the offset is part of the state, and no extent is shown |
| anything else | | not settled |

1. The bounds are the ends of the simulated ranges: -0.18 and 0.03 for the moved stable points,
   -0.38 for the smallest offset in the recording, and 0.18 for no offset.
2. A valley reaching only 0.3 to each side gives 0.16 to 0.36. Its interval in the mice would often
   reach below 0.18 and be recorded as not settled.
3. The ranges at the fitted k, s and O are given beside the result. They do not move the regions.

The fit above puts the offset in the recording. If the test puts it in the state, the spread and the
covariance are fitted again with the stable points moved, and the own-choice share and the correct
rate follow from that form. A valley with extent has a width, which this check does not fit. It
would be recorded as the form to write next.

## The simulated stage, run on 17 December

All three conditions hold, so the check can go on to the read half. The run took 7.1 minutes and its
numbers are in `reports/bio/forward/chen_joint.json`.

| planted offset | k, s and O all back, of 100 | fitted k, middle 95% | fitted O, middle 95% |
|---|---|---|---|
| 0 | 100 | 3.38 to 4.49 | 0.00 to 0.03 |
| 0.1 | 99 | 3.38 to 4.59 | 0.10 to 0.13 |
| 0.2 | 97 | 3.20 to 6.50 | 0.19 to 0.23 |

1. The line for an offset is 0.022. Above it, 5 in 100 datasets with no offset would show one.
2. The line for k is 0.042 per s, the highest of the six. It was 1.042 without the covariance. With
   no pull the covariance keeps growing with the spread, so a pull that is not there is seldom
   found.
3. The fit returns k a little high, with a middle of about 4.0 for a planted 3.38, and O about 0.01
   high.

The data stage has been tried on simulated sessions only, one set with the offset in the recording
and one with it in the state. It put the weight on the early position at -0.89 (-1.04 to -0.74) in
the first and -0.03 (-0.10 to 0.05) in the second.

## What was Aarushi's to settle

1. The reading of the sign was accepted under D-448.
2. The numbers that are Claude's stand as written: the 0.05 for O, the three planted offsets, the
   levels of the lines, and the way the four regions are read on an interval.
3. This was the last declared check on the two misses, under D-449. Both stand as limits of the
   two-well form read from ALM alone.

## Time

About 6 to 10 minutes for the 7,300 simulated datasets, from a few timed first, and a few minutes
for the read half.
