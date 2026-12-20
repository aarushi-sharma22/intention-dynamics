# Soldado-Magraner 2025: rules for the four tiers and the push, a draft

Status: draft of 20 December 2026 under D-494 item 5, for Aarushi's ruling. The halves were declared
at 1f4e3c0 before any file was opened. Only names, shapes and design settings have been read since.
No landing, reaction time, error field or neural value has been loaded, and nothing is scored before
these rules are ruled on. The document is written for a reader who cannot open the project's
repository. Decisions are cited by their number in the project's decision ledger.

## The question

A monkey sees one of four places, waits, and looks there. On some trials a short train of current
goes through the array in its prefrontal cortex during the wait. Does the held place move, does it
come back before the go cue, and does the eye go where the held place ends up? The project's
prediction about substrate says that a recurrent system holds through a stable set, so a push within
the set's reach is undone within the wait.

## What is already known, so the rules are not blind

The paper (DOI 10.1523/JNEUROSCI.2197-24.2025) has reported on these same trials. According to its
abstract on PubMed, the current changed the place signals of single neurons, while the animals'
performance stayed largely unaffected. In the dimensions where the place signal is stable over time
the current had little effect, and in those where it changes over time it had an effect. The plan
coordinate below is close to the stable kind. So the push may be too small along it to test a
return, and gate 3 is written to find that out before any landing is read. A pass here would be a
new measurement on known data and not a forecast.

## The data, from its README and the check of size and format

| item | what it is |
|---|---|
| sessions | 10 of Monkey W, 1 of Monkey S |
| conditions | W: none and 3 electrodes a session, 50 µA. S: none and 4 pairs of electrodes, 125 µA on each |
| targets | 45, 135, 225 and 315 degrees, shown for 100 ms (W) or 200 ms (S) |
| pulse | 150 ms at 350 Hz. It starts 500 ms into the delay in W and 500, 600 or 700 ms into it in S |
| left after the pulse | 600 or 900 ms in W. In S 650 to 1,350 ms, from delays of 1.5 and 2 s |
| mixing | both delays of W, and all six settings of S, occur within every session |
| neural data | spikes a millisecond for 96 electrodes in W and 192 in S, one cell a trial, from 800 ms before the pulse to the end of the trial |
| trials | correct and error trials in separate files. The paper gives about 20 to 30 a target and condition |
| removal | none |

The archive also holds the authors' computed results and figures. They stay closed. The settings of
W were read from its error files, since its files of correct trials cannot be read without loading
the eye traces.

## Trials and halves

1. Everything below uses the read half, dealt by `prereg/monkey_soldado_halves.json`.
2. Correct trials without current fit the coordinate. Completed trials, which are correct trials,
   missed targets and broken target fixations, enter the behaviour. Broken central fixations and
   false starts are left out, as the authors do.
3. The unit of every interval is the session, with the 95% t interval over W's 10 sessions. S has
   one session and is described beside them.
4. The electrodes the authors mark as shorted, and every electrode stimulated in a session, are left
   out of that session on all trials.

## The coordinate

1. Counts in 50 ms bins, as square roots, from the last 300 ms before the go cue are fitted to the
   cosine and the sine of the target's angle by ridge regression. This gives two axes. A trial's
   position is a point in their plane, with an angle and a radius.
2. Each trial without current is read by a fit that did not see it. Trials with current never enter
   a fit.
3. The four targets' means are scaled to radius 1. This is the four-point form of the model spec. A
   noise unit is the spread of single trials about their target's mean, along the ring, over the
   last 100 ms before the go cue.
4. Early is the mean position from 200 to 300 ms after the pulse's start. The first 200 ms are left
   out for the artifact, as the authors do. Last is the mean over the last 100 ms before the go cue.
5. A push is read in a cell, one session with one electrode setting and one target. It is the mean
   position of its trials with current less that of the trials without, at the same target and
   delay. It has a part along the ring, toward a neighbouring target, and a part across it.

## Gates, in order

| gate | what is read | bar |
|---|---|---|
| 1. the task | trials without current: the share whose landing is nearest to the instructed target | lower end at or above 0.90 |
| 2. the coordinate | trials without current: the target told from the last 100 ms | above the line from 400 deals of the targets within a session, at or above the planted bound, with neighbouring targets at least 1 noise unit apart |
| 3. the push | positions alone, no landing | the size of a push is at least 0.5 noise units. With the size, spread and trial counts found, a planted return and a planted carry are each called right in at least 80% of 2,000 simulated sets and wrongly in at most 5% |

1. The size of a push is the root of the mean product of its two halves' early shifts, so that noise
   does not count as a push.
2. If gate 1 or 2 fails, the work stops. If gate 3 fails, tier 1 and the first part of tier 3 are
   read, and everything that needs a push is reported as "cannot be judged".

## The four tiers and their bars

| tier | claim | bar |
|---|---|---|
| 1 | a persistent state exists | with the target gone, the share of trials whose target is told right at the last 100 ms, less 0.25, has its lower end at or above 0.10 and lies above the dealt line |
| 2 | it sits in a stable set | the share of a push left at the last 100 ms has its upper end below 0.5, along the ring and across it. The gap between neighbouring targets keeps more than half from the pulse's end to the go cue, lower end above 0.5 |
| 3, left alone | the position sets the response | on trials without current, a trial's landing leans the way its last position leans, about its own target's means. The slope has its lower end above zero and lies above the line from 400 deals of the landings within a target |
| 3, pushed | the response follows a push | the landing moves by at least 0.20 of the state's own shift at the last 100 ms, both in target spacings, with the lower end above zero and above the same slope with the electrode settings dealt again |
| 4 | removing it costs the response | not reached. The deposit has no removal |

1. The share left is the slope of the last shifts on the early shifts over the cells. Each cell's
   trials are split in two, and the early shift of one half is the instrument for the other, because
   noise in the early shift would pull the slope toward zero and look like a return. The interval
   leaves out one session at a time.
2. Tier 2 reads "returned" with the upper end below 0.5, "carried" with the lower end above 0.5, and
   "cannot tell" otherwise. Carried counts against the prediction about substrate.
3. If the pushes have returned by the go cue, no shift is left for the landing to follow, and the
   pushed part of tier 3 cannot be judged.

## An earlier push is undone more

This is the prediction that D-453 carries to these rules. Where something pulls the state back, less
of a push is left the more time it has had. Where nothing pulls, the same share is left at any time.

1. The number is the share of a push left at the go cue when the pulse ended 600 ms before it, less
   the share when it ended 900 ms before it, over W's sessions. The two delays are mixed within each
   session, so sessions, electrodes and animal are the same on both sides. S has six settings in
   one session and is described.
2. The same difference is read on the landings, as the shift along the push's own early direction.
   The errors of this task are near misses, so a landing is read as an angle and not as a choice
   among four.

| interval for the difference | reading |
|---|---|
| above zero | an earlier push is undone more, as a stable set predicts |
| within 0.05 either side of zero | the same at both times. This counts against a pull only if tier 2 reads "carried" |
| anything else | cannot tell |

The difference can only be small. With a return rate k per second it is the exponential of minus
0.6 k less that of minus 0.9 k, which is never above 0.15. At the rate fitted in the mouse, 3.38, it
is 0.08.

## What the test could see

Simulated from the published design alone, with no file of the deposit read: 10 sessions, 3
settings, 4 targets, 2,000 sets at each size. The read half has about 12 trials in a cell. Both
halves together would have about 25.

| trials in a cell | push, noise units | agreement of two halves | a return called returned | a carry called carried | half left called either |
|---|---|---|---|---|---|
| 12 | 0.25 | 0.16 | 7% | 12% | 1% |
| 12 | 0.5 | 0.43 | 96% | 100% | 4% |
| 12 | 1 | 0.75 | 100% | 100% | 5% |
| 25 | 0.25 | 0.28 | 48% | 70% | 3% |
| 25 | 0.5 | 0.61 | 100% | 100% | 4% |

So tier 2 can be judged on the read half from a push of about half a noise unit, which is gate 3's
bar.

| trials in a cell | push, noise units | k, per second | difference expected | seen above zero |
|---|---|---|---|---|
| 12 | 1 | 0.7 | 0.12 | 37% |
| 12 | 1 | 1.35 | 0.15 | 51% |
| 12 | 1 | 3.38 | 0.08 | 14% |
| 12 | 2 | 3.38 | 0.08 | 73% |
| 25 | 1 | 1.35 | 0.15 | 91% |
| 25 | 1 | 3.38 | 0.08 | 36% |

The earlier-push prediction therefore needs pushes of about 2 noise units on the read half. At 1
unit a miss would say nothing.

## What it cannot show

1. A push that is gone within the first 200 ms looks like no push. The artifact hides that time.
2. The current also sets off a response of the tissue that dies away by itself. A shift that fades
   for that reason also reads as returned. The lasting gap between targets shows that the place
   itself does not fade. It does not show that the pull on the place is what undid the push.
3. The pushes are not aimed. Their size and direction along the plan are found in the recording, so
   there is no curve of response against a size set by design.
4. The array sees a small patch of one area. A place held elsewhere could put the state back, and
   this data cannot tell that from a pull within the patch.
5. Both halves share sessions and electrodes, so the held-out half tests new trials only.

## Points for the ruling

1. Gate 1 counts a landing as right when it is nearest to the instructed target. The paper counts a
   landing outside a small window as an error, although the monkey looked the right way. The strict
   share is reported beside it. If the strict share is to be the gate, the bar of 0.90 may fail for
   want of aim and not of memory.
2. The 0.20 in the pushed part of tier 3 takes the place of Part 1's 20 points, since landings are
   continuous here.
3. The margin of 0.05 for calling the two delays the same is my choice.
4. Gate 3 may well fail, given what the paper reports. If it does, I propose that the monkey data
   gives tier 1 and the unpushed part of tier 3 and nothing on the prediction about substrate.
5. Whether the earlier-push prediction is scored on the read half at all, given its low power there,
   or only described until the held-out half is opened.

## Time

Nothing has been timed on the real files. The first step after a ruling is to read one session and
report a time for the rest. Every run is on mains.
