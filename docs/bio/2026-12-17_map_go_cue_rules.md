# DANDI 000363: is the lick tied more strongly to the state after the go cue

Status: rules written on 17 December 2026 and approved as written at de04029 under D-454. Since then
only this status has changed. When they were approved, no spike after the go cue and no frame of
video had been read for the test. The numbers in every table come from simulated units and simulated
licks.

The gates ran on 17 December. Gate 3 failed, with 6 mice left where 15 are needed, and D-455 closed
the test there. No spike after the cue was read (`reports/bio/go_cue/report.md`). None of the looser
movement rules described in the report is adopted.

Two notes on the text below. The files do say what the three tracking columns are, in each series'
description, so the first point under "What must hold first" is wrong on that. And one check was
added before any tracked position was read, and stands as part of the rules under D-455. A trial is
used only when its frames begin at its start and end within 10 ms of its trial-end event. It left
out 1,133 trials, all but 11 of them in six sessions:

| session | mouse | trials left out | what is wrong |
|---|---|---|---|
| `sub-440959_ses-20190224T133648` | SC011 | 145 of 145 | filmed at half the rate |
| `sub-440959_ses-20190225T142613` | SC011 | 169 of 169 | filmed at half the rate |
| `sub-442571_ses-20190227T134351` | SC022 | 154 of 154 | filmed at half the rate |
| `sub-442571_ses-20190228T140832` | SC022 | 149 of 149 | filmed at half the rate |
| `sub-455219_ses-20190807T134913` | SC026 | 342 of 364 | frames do not fit the trials' lengths |
| `sub-484676_ses-20210413T112028` | SC066 | 163 of 165 | frames for 7 trials only |

## The question

Statement 5 of the law says that the place the state sits at the end of the wait determines the
behaviour. In DANDI 000363 the end position in ALM is tied to the lick only weakly, with a slope of
0.21 (0.15 to 0.28). D-452 asks whether the missing part lies in time, after the go cue.

The test reads the same coordinate just before the cue and just after it, before any movement, and
asks whether the later reading says something about the lick that the earlier one does not.

## What is known already

Chen et al. 2024, the paper of this dataset, finds that choice selectivity "reached a maximum at the
beginning of the response epoch" and that at movement onset choice activity collapses across the
brain ([10.1016/j.cell.2023.12.035](https://doi.org/10.1016/j.cell.2023.12.035)). It also describes
"anticipatory rhythmic jaw movements during the delay epoch". Its decoding of choice follows the
sample and the delay. A comparison on single trials of the moments before and after the cue, with
movement left out, was not found in its text.

## Why comparing the two slopes is not enough

The ruling asks for the slope after the cue beside the slope at the end of the delay. Both are
reported, but the comparison cannot decide, for two reasons seen in the simulation.

1. It can miss a real addition. When a missing part as large as the state itself arrives after the
   cue, the slope stays at 0.98 of its old value. The new part raises the link with the lick and the
   spread of the coordinate together.
2. It can show one that is not there. When the activity only shrinks to half after the cue, the
   slope rises 1.9 times with nothing new in it.

The decision therefore uses S from D-451. Here S is what the window after the cue adds about the
lick, once the slope at the end of the delay has been taken out, as a share of that slope. With
nothing new it stays near 0 in both cases. In the first case it is 0.63.

## The rules

### Trials

1. The trials are those of the areas test: the fit half, no light, no early lick, a correct or an
   incorrect lick. That is 12,419 trials in 80 sessions of 25 mice. Trials that train the axis are
   not used for the result.
2. The score half and every silenced trial stay closed, in spikes and in video. A video frame of
   such a trial would show the lick. Where a stored block holds frames of an open and a closed trial
   together, the closed frames are dropped unread, as was done for spikes.
3. The stored lick times are never read.

### Windows

| window | time from the go cue | use |
|---|---|---|
| A | -200 to -100 ms | control |
| B | -100 to 0 ms | the end of the delay |
| C | 0 to 100 ms | after the cue |

1. The minimum window is 100 ms, and it is also the only one. Every trial gives the same 100 ms, and
   trials that move too early are dropped. A window that ran to each trial's own first movement
   would be longer on slow trials, and the slope would then mix the state with the reaction time.
2. All three windows have the same length, so the noise of the units is the same in each. The slope
   in B is therefore not the 0.21 of the areas test, which used the last 200 ms.
3. Spikes are counted inside each window with no smoothing, since smoothing would carry spikes
   across the cue.

### How movement is excluded

1. The side camera's tracking of the tongue and the jaw is used, at 300 frames per second.
2. The tongue moves when the tracker sees it, with a confidence above 0.9. The jaw moves when it is
   more than 5 times the tracker's jitter away from its resting place. The resting place is the
   median over the 200 ms before the cue, and the jitter is the median change from one frame to the
   next in the session. Either has to last two frames.
3. A trial is dropped if either moves between 200 ms before the cue and 120 ms after it. The last
   20 ms are a margin for the frame rate and for slow starts.
4. The video must not give the lick away. A coordinate built from the jaw and the nose in window C,
   by the same steps as for units, must itself add less than a quarter of the slope at the end of
   the delay. If it adds more, some movement got through and the result is not read.

### Coordinate

1. The axis comes from the last 600 ms of the delay on the training trials, as now. It is not built
   again after the cue, so the test asks about the same coordinate.
2. The training trials without movement set the two sides at 1 and minus 1 in window B. The same
   scale is used in all three windows. Setting it again after the cue made the result less certain
   in the simulation.
3. The units are dealt into two random halves, 20 times. Noise that belongs to single units is taken
   out by multiplying one half by the other, also between windows.

### Readings

P is the same share S for windows A and B, both before the cue. It is the control with a known
answer. Any two looks at a moving state tell a little more than one, and P says how much. Intervals
are 95% over mice, leaving out one mouse at a time.

| S | S less P | reading |
|---|---|---|
| wholly below 0.25 | anything | the window after the cue adds nothing that the end of the delay lacks |
| wholly above 0, not wholly below 0.25 | wholly above 0 | the window after the cue adds to the link with the lick |
| anything else | anything | not settled |

This is one test. Whatever it gives is reported, and no second version follows it.

### What each reading says about statement 5

1. Adds nothing: statement 5 is not contradicted, and the missing part does not lie in the first
   100 ms. The weak link stays unexplained.
2. Adds to the link: the place read from ALM at the end of the wait does not settle the lick alone.
   Statement 5 then fails for the state as read from ALM.

### What must hold first

1. The files do not say what the three columns of the tracking are. They are settled on one
   session's open trials before anything else, from the authors' public code and the ranges of the
   values.
2. The tongue must be seen within 1.5 s of the cue on at least 95% of the open trials, since all of
   them have a lick.
3. After dropping trials with movement, at least 15 mice must remain. The simulation below needs
   somewhat more than a quarter of the trials. This count uses video alone.
4. The simulation is repeated with the sessions, units and trials that remain. "Nothing new" must be
   read right in at least 80% of runs, and so must an addition half as large as the state. Wrong
   readings may reach 5% at most.
5. The slope in window B must have an interval above zero on the trials that remain.

## What the simulation says

Units are simulated and coordinates are built from them, with the 80 sessions' trials, ALM unit
counts and reading noise. The state follows the two-well form at Chen 2021's values. The licks are
set so that 83% are correct and the slope before the cue is 0.21, as in the mice. Each case has 80
runs.

| planted case | slope after over before | S, with half its interval | right reading, all trials kept | half kept | a quarter kept |
|---|---|---|---|---|---|
| nothing new | 0.97 | 0.04, 0.07 | 100% | 98% | 78% |
| nothing new, the sides move apart | 0.98 | 0.05, 0.07 | 100% | 98% | 75% |
| nothing new, activity grows 1.5 times | 0.66 | 0.04, 0.04 | 100% | 100% | 100% |
| nothing new, activity shrinks to half | 1.94 | 0.06, 0.18 | 60% | 35% | 29% |
| nothing new, fast noise shared by the units | 0.99 | 0.26, 0.08 | 1% | 2% | 9% |
| a missing part arrives, as large as the state | 0.98 | 0.63, 0.08 | 100% | 100% | 91% |
| a missing part arrives, half as large | 1.25 | 0.61, 0.10 | 100% | 100% | 90% |
| a missing part arrives, a quarter as large | 1.25 | 0.42, 0.08 | 100% | 82% | 51% |

The slopes and S are those with all trials kept. The right reading is "adds nothing" for the first
five rows and "adds to the link" for the last three.

1. A wrong reading came up in at most 1% of runs in any case. Where the right one is missed, the
   result is "not settled".
2. Fast noise that the units share raises S to 0.26 with nothing new. The control P rises to 0.36 in
   that case, so the rule on S less P keeps it from being read as an addition.
3. With half of the trials the test works. With a quarter it falls just short of 80%, and with 15%
   it settles little. The mice's reaction times decide this, and they are not known yet. In other
   mice of this kind, the first lick comes at a median of 0.23 to 0.28 s after the cue, and the jaw
   moves earlier than that.

## What it cannot show

1. It covers the first 100 ms. The cue needs part of that time to reach ALM. A part of the link that
   arrives later, with the movement or just before it, is missed.
2. If the state simply goes on moving for 100 ms after the cue and the lick is set only then, the
   test mostly says that nothing is added. The state changes too little in that time.
3. If the window adds something, two causes fit. The decision may be completed after the cue. Or it
   was complete before, held where ALM does not show it, and only its command reaches ALM after the
   cue. The test cannot tell these apart.
4. The command to move comes before the movement, so the video cannot exclude it.
5. It speaks only for trials in which the mouse waits at least 120 ms. The slope in window B is also
   given for the dropped trials, so a difference between the two kinds can be seen.
6. Small movements that the side camera does not track, such as those of the whiskers or the body,
   are not excluded.
7. A result here does not settle the weak link in Chen 2021. Its mice and its wait differ, and its
   files hold no video of the tongue.

## Time, transfer and disk

| step | reads | time |
|---|---|---|
| column meanings, on one session | video of open trials, under 0.1 GB | about 5 minutes |
| which of the 80 sessions have tracking, and which trials move | 0.2 to 4.4 GB streamed | 5 to 25 minutes |
| the simulation at the real counts | no data | about 15 minutes |
| the test | the stored ALM spikes, already on disk | about 5 minutes |

The range for the video depends on how the files are blocked, which the first step shows. The larger
number is all frames of three body parts in 80 sessions. No file is saved, and what is kept is each
trial's first movement and the tracked points around the cue, less than 0.05 GB. Free space on
17 December is 8.7 GB.

D-436 asks that the smoke test's arrays leave the Mac before new data is taken. They are still on
the Mac. D-450 allowed streaming for the areas test alone, so this test needs the same permission.
The data card gets a section on the tracking before any value is read. Tracking is known to be
present in the 46 early-light sessions. The others have not been checked.

## For Aarushi to rule on

1. S as the number that decides, with the two slopes beside it.
2. The fixed window of 100 ms, and the drop of every trial that moves before 120 ms.
3. The movement thresholds in "How movement is excluded".
4. Streaming of the video with no file saved, while the smoke test's arrays are on the Mac.
