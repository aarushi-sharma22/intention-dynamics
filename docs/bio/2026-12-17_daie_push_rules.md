# Daie 2021: does a small push leave the lick alone, and does a large one move it

Status: written on 17 December 2026 and dropped the same day under D-453. The test does not run, and
D-265's closing of the dataset stands. No lick in this dataset has been set against a position or a
push. The licks in every table here are simulated. Trial counts and push sizes come from the record
of the D-265 scout. The text below is the proposal as it was read.

## Recommendation

Do not run this test on this dataset. The rules are written as asked, and they stop at the first
gate, for two reasons.

1. The pushes cannot be measured well enough. Two independent readings of the same push agree with a
   correlation of 0.25 (0.09 to 0.39). The test needs close to 1.
2. At Chen 2021's fitted values the model itself has no flat region and no step. Its curve is nearly
   a straight line. A system with no stable set gives almost the same line.

The dataset is also closed. D-265 ends with "no further runs on these data", so a ruling to run
would have to reopen it.

## The question

Statement 3 of the law says that a push smaller than the set's reach returns the state to the set.
Statement 4 says that a larger push moves the state to another part of the set or to another set,
and that the behaviour follows. On a curve of licks against push size, the two together would give a
flat region and then a step.

## The rules

### Trials

1. The read half is the 82 sessions of D-265, with 213 groups of stimulated cells in 8 mice.
   Sessions 15 and 57 stay closed in the unseen-trials reserve.
2. Stimulated trials are compared with control trials of the same session and instructed side. The
   control trials that train the axis are left out.

### Push size

1. The coordinate is D-265's, from control trials alone and without any cell within 30 micrometres
   of a stimulated one.
2. The options sit at 1 and minus 1 on control trials that did not train the axis, at the go cue. On
   D-265's own scale those trials sit at only about a third of that. So a push of 0.2 there is about
   0.6 here.
3. The ruling asks for the displacement at the end of the stimulation. The frames under the light
   carry an artifact across the whole field, so the first readable moment is 0.2 s after the light
   ends. The size is the mean over the 0.2 s that follow. The model's size is read at the same
   moment.
4. A group's size is the mean of its stimulated trials less the mean of the control trials. It has a
   sign, toward the right or the left option.
5. The size used for the licks of one instructed side is read from the trials of the other side. If
   both came from the same trials, a chance drift of the state would move both, and a curve would
   appear with no push at all.

### Readout

The share of trials whose lick goes to the side the push points to, less the same share on control
trials. The file does not say whether a trial without a lick counts as incorrect, so such trials may
be among the wrong licks.

### Bins, fixed now

| bin | push size, in option units | use |
|---|---|---|
| none | below 0.25 | reported |
| small | 0.25 to 0.75 | tests statement 3 |
| at the ridge | 0.75 to 1.25 | reported |
| large | 1.25 and above | tests statement 4 |

The ridge between the options lies one unit away from each of them.

### Bars

R is the change in the lick share per unit of push in the small bin, divided by the same in the
large bin. A straight line gives 1. A flat region and a step give about 0.4. Intervals are 95%,
leaving out one mouse at a time.

| large bin | R | reading |
|---|---|---|
| interval above 0 | wholly below 0.6 | a flat region and a step |
| interval above 0 | wholly above 0.6 | a graded curve |
| interval above 0 | across 0.6 | not settled |
| interval reaches 0 | anything | the pushes do not move the lick measurably |

### What must hold first

1. The size of the pushes is read from positions alone, before any lick. The simulation below is
   repeated with the precision found. A planted step and a planted graded curve must each be read
   right in at least 80% of runs, and wrongly in at most 5%. If not, the test stops and no lick is
   read.
2. At least 10 group sides must fall in the large bin.

## The model's curve, as the comparison

The change in the share of licks that follow the push, in points, averaged over both instructed
sides. The push ends 1.4 s into a wait of 3 s, as for 138 of the 213 groups. Sizes are at the end of
the push.

| form | 0.25 | 0.5 | 0.75 | 1 | 1.5 | 2 |
|---|---|---|---|---|---|---|
| two wells, Chen 2021's record, k 3.38, s 1.12 | 4 | 8 | 12 | 16 | 22 | 26 |
| the low end of k, 1.47 | 4 | 8 | 12 | 16 | 22 | 27 |
| the high end of k, 6.10 | 4 | 8 | 13 | 18 | 25 | 28 |
| the joint fit, k 8.52, s 1.14, offset variance 0.194 | 4 | 8 | 13 | 19 | 28 | 31 |
| no pull at all, s 1.12 | 4 | 9 | 13 | 17 | 24 | 31 |
| two wells with little noise, k 3.38, s 0.45 | 1 | 5 | 14 | 28 | 47 | 50 |

1. Only the last row has a flat region and a step. At Chen 2021's noise, many trials cross the ridge
   by themselves during the wait. That smears the step into a slope, although every single trial
   still returns to one of the two wells.
2. A graded curve would therefore agree with the model and would not support statements 3 and 4. A
   flat region and a step would support both statements and count against the fitted noise.
3. Chen 2021's wait is 1.7 s and its mice are others. Here the wait is 3 s and the recording is
   calcium imaging in the upper layers of left ALM. The fitted k and s are carried over as they are.

## What the simulation says about the test

The groups, trials, mice and push times are Daie's. Push sizes are drawn with the spread shown, in
option units. D-265's record gives a spread of about 0.6, with a range of 0.3 to 0.8. Each case has
200 runs at perfect precision and 300 below it.

| precision of a size, as the correlation of two readings | spread | planted step read as a step | planted model curve read as graded |
|---|---|---|---|
| perfect | 0.75 | 97% | 82% |
| perfect | 1 | 88% | 84% |
| 0.98 | 0.75 | 78% | 74% |
| 0.95 | 0.75 | 53% | 67% |
| 0.9 | 0.75 | 26% | 60% |
| 0.25, as in D-265's record | 0.75 | 0% | 3% |

A push read wrongly lands in the wrong bin. This flattens a step until it looks like a line. To get
from 0.25 to 0.98, the variance of the reading error would have to fall about 150 times. Averaging
over 0.2 s instead of one frame cannot give that.

## What the test cannot show, even if it ran

1. A graded curve cannot tell the model from a system with no stable set. The two rows of the table
   differ by about 1 point up to a size of 1.
2. They do differ when the push comes earlier, since the model then has more time to undo it. A push
   of 1 that ends 2.6 s before the go cue gives 9 points in the model and 17 without a pull. Daie
   cannot show this, since one mouse holds 48 of the 59 early groups.
3. It cannot show the return itself. D-265 found every push within one trial's spread of a resting
   place at the first readable frame.
4. It says nothing about parts of a push that lie off the coordinate.
5. Finding that licks follow the pushes at all would not be new. The paper reports behavioural
   biases from the stimulation, and 22 and 35 of 215 groups that shift the behaviour.

## What could test statements 3 and 4

The test needs pushes whose size is set by design, and some of them well past the ridge. No mouse
dataset in the census offers that. Gao 2018 has pushes, but its files give no power for a trial and
its outcomes are locked. In the language models the size of a push is set exactly. Step 3 of the
rhyme work could carry this test, if step 7 leaves a place to push.

## Time

The first gate reads positions from the file on disk and would take about 5 minutes. The rest would
take about 10.

## For Aarushi to rule on

1. Whether the test is dropped for this dataset, as recommended. The census row and section 5 of the
   model spec would then say that Daie 2021 gives no resistance curve.
2. If it is not dropped, whether D-265's closing is lifted for the first gate alone.
