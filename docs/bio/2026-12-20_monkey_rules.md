# Soldado-Magraner 2025: rules for the tiers and the nudge, a draft

Status: draft of 20 December 2026 under D-494 item 5, revised on 28 December 2026 to the order of
item 1 of Aarushi's queue of that day (D-506), for her ruling. Points 1, 4 and 5 were ruled on 28
December after the twin sweeps, before any data, and point 3 the same day (D-512). The halves were
declared at 1f4e3c0 before any file was opened. Until the rules were ruled, only names, shapes and
design settings were read. On Aarushi's word the rules were then run on the read half through (c)
and stopped there for her reading. Under her ruling of 1 January 2027 (D-513), (f), (d) and (e) then
ran in that order, and (e) stopped at its first check. Under D-514 (e) then ran as option 1 on
correct trials, and (g) is recorded, as the section on the read half records. Landings have been
read on the read half's correct trials without current alone, and no reaction time has been read.
Of the error files, only the event codes of the read half's trials without current have been read.
Nothing of the held-out half has been opened, binned, kept or written. The document is written for
a reader who cannot open the project's repository. Decisions are cited by their number in the
project's decision ledger. The last section lists every difference from the draft of 20 December.

## The question

A monkey sees one of four places, waits, and looks there. On some trials a short train of current
goes through the array in its prefrontal cortex during the wait, a nudge. Is the held place readable
through the wait, does it return after its own small fluctuations, does a nudge move it and come
back before the go cue, and does the eye go where the held place ends up? The project's prediction
about substrate says that a recurrent system holds through a stable set, so a push within the set's
reach is undone within the wait.

## What is already known, so the rules are not blind

The paper (DOI 10.1523/JNEUROSCI.2197-24.2025) has reported on these same trials. According to its
abstract on PubMed, the current changed the place signals of single neurons, while the animals'
performance stayed largely unaffected. In the dimensions where the place signal is stable over time
the current had little effect, and in those where it changes over time it had an effect. The line
below is close to the stable kind. So the nudge may be too small along it, and the nudge-size gate
is written to find that out before any landing is read. A pass here would be a new measurement on
known data and not a forecast.

## The data, from its README and the check of size and format

| item | what it is |
|---|---|
| sessions | 10 of Monkey W, 1 of Monkey S |
| conditions | W: none and 3 electrodes a session, 50 µA. S: none and 4 pairs of electrodes, 125 µA on each |
| targets | 45, 135, 225 and 315 degrees, shown for 100 ms (W) or 200 ms (S) |
| pulse | 150 ms at 350 Hz. It starts 500 ms into the delay in W and 500, 600 or 700 ms into it in S |
| delays | 1.25 or 1.55 s in W, so 600 or 900 ms are left after the pulse. 1.5 or 2 s in S, counted from fixation, which is 1.1 or 1.6 s from the target's end to the go cue (D-513) |
| mixing | both delays of W, and all six settings of S, occur within every session |
| neural data | spikes a millisecond for 96 electrodes in W and 192 in S, one cell a trial, from 800 ms before the pulse to the end of the trial |
| trials | correct and error trials in separate files. The paper gives about 20 to 30 a target and condition |
| removal | none |

The archive also holds the authors' computed results and figures. They stay closed. The settings of
W were read from its error files, since its files of correct trials cannot be read without loading
the eye traces.

## Trials and halves

1. Everything below uses the read half, dealt by `prereg/monkey_soldado_halves.json`.
2. Correct trials without current fit the line and the return rate. Completed trials, which are
   correct trials, missed targets and broken target fixations, enter the behaviour. Broken central
   fixations and false starts are left out, as the authors do.
3. The unit of every interval is the session, with the 95% t interval over W's 10 sessions. S has
   one session and is described beside them.
4. The electrodes the authors mark as shorted, and every electrode stimulated in a session, are left
   out of that session on all trials.
5. A condition is one electrode setting in one session: 30 in W and 4 in S.

## (a) Tier 1: the line for each pair of opposite targets, readable across the wait

1. The four targets make two pairs of opposites, 45 and 225 degrees, and 135 and 315 degrees.
2. For each pair, counts in 50 ms bins, as square roots, from the last 300 ms before the go cue on
   trials without current are fitted to the side of the pair by ridge regression. This gives one
   line in the space of the electrodes for each pair. Each trial is read by a fit that did not see
   it, and trials with current never enter a fit.
3. A trial's position is its projection on its pair's line, scaled so that the two targets' means
   are 1 apart, the option spacing of the mouse. A noise unit is the spread of single trials about
   their target's mean along the line over the last 100 ms before the go cue.
4. Across the wait, the same line reads each 100 ms window from the end of the target to the go cue.
5. Bar: at the last 100 ms, the share of trials whose side is told right, less 0.5, has its lower
   end at or above 0.10 and lies above the line from 400 deals of the sides within a session. Across
   the wait, every window from 300 ms after the target's end lies above its own dealt line. The
   curve is reported for both pairs.

## (b) Tier 2, primary: the return rate from the state's own fluctuations

1. On trials without current, the positions along each pair's line through the wait give the spread
   across trials at each moment. k, the return rate per second, and s, the state noise in option
   spacings per root second, are fitted to the whole spread curve through the wait in the two-option
   form of the model, as for Chen 2021 (D-437, D-442). Each trial's curve runs to its own go cue, so
   both delays of W enter.
2. The twin calibration is that of Chen 2021 (D-442). Twins with no pull, built on the read half's
   own sessions, trial counts and bins, are fitted the same way at a range of noise levels. Under
   D-506 the levels are the monkey's own spread along the line across the wait on trials without
   current, swept from half to twice that value: a twin with no pull at the middle level has that
   spread. The line for k is the highest 95th percentile of the k fitted on them over that sweep,
   with the levels and their lines recorded before k is set beside them. Twins planted at the
   fitted k and s must give both back within a factor of 1.5 in at least 80 of 100.
3. k is read only where it clears its line and passes that recovery. Otherwise it is reported as not
   readable at that size, and s is reported either way. k is given per second with its interval
   over sessions by 1,000 resamples, and the half-return time ln 2 over k is labelled as derived.
4. The two pairs are fitted apart and then together. S is described.

## (c) The nudge-size gate

1. A nudge is read for each condition, target and delay. Its displacement is the mean position along
   the target's pair line from 200 to 300 ms after the pulse's start on trials with current, less
   that on trials without current at the same target and delay. The first 200 ms are left out for
   the artifact, as the authors do, so this is the first window after the pulse that can be read.
2. A condition's size is the root of the mean product of its two halves' displacements over its
   targets and delays, with each condition's trials split in two, so that noise does not count as
   a nudge. It is in noise units.
3. The bar, declared now, is 0.5 noise units. A condition passes when its size is at or above it.
4. The number of conditions passing is reported, of 30 in W and 4 in S.
5. The twin power at that number: twins with that many conditions, the read half's trial counts and
   a nudge of 0.5 noise units, planted to return at the k of (b), or at 3.38 per second where (b)
   gives no k, and planted to stay. The power is the share of 2,000 sets in which (d) calls each
   right, and the share in which it calls either wrongly. Where (b) gives no k, the twins are also
   run across Chen's interval, 1.47 to 6.10 per second, and reported beside (D-512).
6. If no condition passes, (d) is not read and is reported as "cannot be judged".

## (d) Tier 2, secondary: what is left of a nudge, on passing conditions only

1. The share of a nudge left at the go cue is the slope of the last shifts, over the last 100 ms
   before the go cue, on the early shifts over the passing conditions' cells, along the line. Each
   cell's trials are split in two, and the early shift of one half is the instrument for the other,
   because noise in the early shift would pull the slope toward zero and look like a return. The
   interval leaves out one session at a time.
2. "Returned" when the upper end is below 0.5, "carried" when the lower end is above 0.5, and
   "cannot tell" otherwise. Carried counts against the prediction about substrate.
3. W's two delays: the share left at the go cue with 600 ms left after the pulse, the 1.25 s delay,
   less the share with 900 ms left, the 1.55 s delay. A stable set leaves less with the longer wait,
   so the difference is above zero. The two delays are mixed within each session, so sessions,
   electrodes and animal are the same on both sides.

   | interval for the difference | reading |
   |---|---|
   | above zero | more is undone with the longer wait left, as a stable set predicts |
   | within 0.08 either side of zero | the same at both times. This counts against a pull only if (d) item 2 reads "carried" |
   | anything else | cannot tell |

   The margin, 0.08, is fixed by a rule set before any data: the largest margin on the swept grid
   at which twins at Chen 2021's rate wrongly call the delays the same in at most 5% of sets (the
   sweep below). On the read half the comparison is description only, because 0.08 sits just under
   Chen's predicted difference of 0.084 and power there is low. It is scored only after the
   held-out half is opened, under this rule.

   The comparison is a test on the held-out half only if (c)'s twins at 3.38 per second, at the
   nudge sizes measured on the read half and the read half's trial counts, which stand in for the
   held-out half's, give at least 40% power at each spread between sessions of 0.05, 0.09 and 0.168,
   borrowed from the drive test as for Li. This is declared before (c) runs (D-512). Below that the
   comparison is description, and tier 2 for the monkey rests on (b) and on item 2's returned or
   carried call under (c)'s gate.

4. The difference can only be small. With a return rate k per second it is the exponential of minus
   0.6 k less that of minus 0.9 k, which is never above 0.15. At the rate fitted in Chen 2021, 3.38,
   it is 0.084.
5. Monkey S's pulse times, 500, 600 and 700 ms into delays of 1.5 and 2 s, are described with the
   share left at each, and enter no test.

## (e) Tier 3: the end position and the saccade

On trials without current, a trial's landing leans the way its last position leans, about its own
target's means. The last position is along its pair's line over the last 100 ms. The landing is its
component along the same pair's axis on the screen. The slope has its lower end above zero and lies
above the line from 400 deals of the landings within a target.

## (f) The off-line push, a control beside (c)

1. The same displacement as in (c), in the directions orthogonal to the pair's line: the shift of
   the population after its part along the line is taken out.
2. Its size is the root of the mean product of the two halves' shifts, in units of the spread of
   trials without current in those directions, for each condition.
3. It is reported beside (c) for every condition. A nudge that is large off the line and small along
   it is what the paper's abstract leads one to expect, and it says the current moved the
   population but not the held place.

## (g) Removal

None. The deposit holds no trial on which the state is removed, so tier 4 is not reached, and that
is recorded as such.

Recorded under D-514: no removal in the data. The removal readings come from the literature as the
combination spec sets out, and since (b)'s k is not readable, the monkey's removal cost stays on
Chen 2021's k and s, marked borrowed, in place of the replacement by the monkey's own (b) fit.

## What the test could see

Simulated for the draft of 20 December from the published design alone, with no file of the deposit
read: 10 sessions, 3 settings, 4 targets, 2,000 sets at each size. The read half has about 12
trials in a cell, and both halves together about 25. The first table stands behind the bar of (c),
the second behind W's two delays in (d). The twin power of (c) item 5 replaces them once the number
of passing conditions is known.

| trials in a cell | nudge, noise units | agreement of two halves | a return called returned | a carry called carried | half left called either |
|---|---|---|---|---|---|
| 12 | 0.25 | 0.16 | 7% | 12% | 1% |
| 12 | 0.5 | 0.43 | 96% | 100% | 4% |
| 12 | 1 | 0.75 | 100% | 100% | 5% |
| 25 | 0.25 | 0.28 | 48% | 70% | 3% |
| 25 | 0.5 | 0.61 | 100% | 100% | 4% |

| trials in a cell | nudge, noise units | k, per second | difference expected | seen above zero |
|---|---|---|---|---|
| 12 | 1 | 0.7 | 0.12 | 37% |
| 12 | 1 | 1.35 | 0.15 | 51% |
| 12 | 1 | 3.38 | 0.08 | 14% |
| 12 | 2 | 3.38 | 0.08 | 73% |
| 25 | 1 | 1.35 | 0.15 | 91% |
| 25 | 1 | 3.38 | 0.08 | 36% |

W's two delays need nudges of about 2 noise units on the read half. At 1 unit a miss says nothing.
These tables were made with every condition in. With fewer passing conditions the power falls.

## What it cannot show

1. A nudge that is gone within the first 200 ms looks like no nudge. The artifact hides that time.
2. The current also sets off a response of the tissue that dies away by itself. A shift that fades
   for that reason also reads as returned. (b) does not share this, since it uses no current.
3. The nudges are not aimed. Their size and direction along the line are found in the recording, so
   there is no curve of response against a size set by design.
4. The array sees a small patch of one area. A place held elsewhere could put the state back, and
   this data cannot tell that from a pull within the patch.
5. Both halves share sessions and electrodes, so the held-out half tests new trials only.

## Sweeps over the two chosen values

On 28 December, after the five points were sent, the two values that were my choices were swept in
twins rather than kept on judgement, to see whether the call changes with them. Both sweeps work
from the published design alone, in noise units, with no file of the deposit read
(`scripts/bio/monkey_rule_sweeps.py`, 2,000 sets a row, 2 s in all). The read half has about 12
trials a target in a session and both halves about 25.

Point 1, the start of the windows that must each read the side across the wait. A trial sits at
plus or minus half the separation along the line, its noise half held through the trial and half
fresh in each window. A window passes when the share told right, pooled over W's 10 sessions, lies
above the 95th percentile with the sides dealt at random, and the call is that every window from the
start to 1.25 s passes. The code is planted stable, or settling, rising along the line from the
target's end with a time constant tau.

| separation at the go cue (noise units) | code | half | start 0.2 s | 0.3 s | 0.4 s | 0.5 s |
|---|---|---|---|---|---|---|
| none | | read | 0% | 0% | 0% | 0% |
| 0.5 | stable | read | 62% | 64% | 66% | 69% |
| 0.5 | settling, tau 0.2 s | read | 45% | 53% | 59% | 64% |
| 0.5 | settling, tau 0.4 s | read | 19% | 29% | 38% | 46% |
| 0.5 | settling, tau 0.4 s | both | 52% | 72% | 84% | 90% |
| 1 | settling, tau 0.4 s | read | 88% | 97% | 99% | 100% |
| 1, 2 and 3 | stable, or tau 0.1 or 0.2 s | read | 100% | 100% | 100% | 100% |

The call is the same at every start from 0.2 to 0.5 s once the targets' means are 1 noise unit apart
or more, apart from a slowly settling code at 1 unit read from 0.2 s. It changes with the start only
near a separation of 0.5, which gives a share of 0.60 told right at the go cue, where tier 1's own
bar of 0.10 above half already sits. There a later start reads a slowly settling code more often.
The twin knows the line. The real line is fitted on part of the trials, which lowers the
separation, and a code that turns toward the line after the target is modelled only as a rise
along it.

Point 4, the margin for calling W's two delays the same, on the push twins' comparison of the
delays. "Above zero" does not depend on the margin. The share of sets called the same:

| half | nudge (noise units) | k (per s) | difference expected | 0.03 | 0.05 | 0.08 | 0.10 | above zero |
|---|---|---|---|---|---|---|---|---|
| read | 1 | 0 | 0 | 0% | 0% | 0% | 0.2% | 1.5% |
| read | 2 | 0 | 0 | 0% | 0.8% | 29.5% | 66.0% | 1.5% |
| read | 2 | 3.38 | 0.084 | 0% | 0% | 1.2% | 6.3% | 73.7% |
| both | 1 | 0 | 0 | 0% | 0% | 0.9% | 7.3% | 1.7% |
| both | 2 | 0 | 0 | 0.3% | 23.7% | 89.8% | 98.6% | 1.9% |
| both | 2 | 3.38 | 0.084 | 0% | 0% | 1.5% | 10.2% | 97.0% |

At k of 0.7 and 1.35 the same is called in at most 0.4% of sets at any margin. The margin changes
the call. At 0.03 and 0.05 the same is out of reach on the read half, so there W's comparison can
read only above zero or cannot tell. At 0.08 it is reachable with nudges of 2 noise units and is
called wrongly in under 2% of sets where Chen's rate holds. At 0.10 it is called wrongly in 6% to
10% of those sets, since 0.10 is wider than the difference that rate gives, 0.084. The rule ruled on
28 December, before any data, sets the margin as the largest one at which twins at Chen's k call the
same in at most 5% of sets, which is 0.08 of the values swept.

## Points for the ruling

1. Ruled on 28 December: the window bar of (a) across the wait starts 300 ms after the target's
   end. The sweep above finds the call the same from 0.2 to 0.5 s except where the code is weak and
   settles slowly, near the edge of tier 1's own bar.
2. Settled by D-506: the noise levels of (b)'s flat twins are the monkey's own spread along the line
   across the wait on trials without current, swept from half to twice that value.
3. Ruled on 28 December (D-512): where (b) gives no k, (c)'s twins are planted at Chen 2021's 3.38
   per second, with the interval 1.47 to 6.10 swept and reported beside it. Declared before (c)
   runs: (d)'s two-delay comparison is a test on the held-out half only if (c)'s twins at 3.38 per
   second, at the nudge sizes measured on the read half and the read half's trial counts, which
   stand in for the held-out half's, give at least 40% power at each spread between sessions of
   0.05, 0.09 and 0.168, borrowed from the drive test as for Li. Below that the comparison is
   description, and tier 2 for the monkey rests on (b) and on (d)'s returned or carried call under
   (c)'s gate.
4. Ruled on 28 December: the margin for calling W's two delays the same is set by the rule fixed
   now, the largest margin on the swept grid at which twins at Chen's rate wrongly call the delays
   the same in at most 5% of sets, which is 0.08. The first draft's 0.05 is replaced, since the
   sweep above found that the margin changes the call.
5. Ruled on 28 December: W's delay comparison is description only on the read half, because 0.08
   sits just under Chen's predicted difference of 0.084 and power is low. It is scored only after
   the held-out half is opened, under the rule of point 4.

## The read half

Run on the read half from 28 December 2026 to 1 January 2027 on Aarushi's word, and stopped after
(c) for her reading. Under D-513, (f), (d) and (e) then ran in that order on 1 January. (e) stopped
at its first check, because no error trial carries the code its landing is read after. Under D-514
(e) then ran as option 1, on the correct trials without current, and (g) was recorded. The read
half holds 1,527 correct trials of Monkey W
and 329 of Monkey S.

| step | script | record |
|---|---|---|
| the deal and the bins | `scripts/bio/monkey_read_half.py` | `reports/bio/monkey_soldado/read_half.json` |
| (a) | `scripts/bio/monkey_tier1.py` | `reports/bio/monkey_soldado/tier1.json` |
| (b) | `scripts/bio/monkey_tier2.py` | `reports/bio/monkey_soldado/tier2.json` |
| (c) | `scripts/bio/monkey_nudge.py` | `reports/bio/monkey_soldado/nudge.json` |
| (f) | `scripts/bio/monkey_offline.py` | `reports/bio/monkey_soldado/offline.json` |
| (d) | `scripts/bio/monkey_share.py` | `reports/bio/monkey_soldado/share_left.json` |
| (e), the check of the error codes | `scripts/bio/monkey_landing.py` | `reports/bio/monkey_soldado/error_codes.json` |
| (e), option 1 | `scripts/bio/monkey_tier3.py` | `reports/bio/monkey_soldado/tier3.json` |

### Readings the rules leave open, fixed in each script before its step ran

1. The halves rule sorts cells by target and then by electrode numbers, read as numbers, so the
   control comes first within each target. Monkey S stores its control last.
2. Counts are summed from the spike trains. Monkey W's stored rates stop at 255 a second, which cut
   31 bins short in its first session alone.
3. The go cue is the design's. The first code 3 follows it by about 19 ms. In one W trial it falls
   a bin later, and that trial is counted in its design wait.
4. Monkey S waits 1.1 or 1.6 s from the target's end to the go cue. The data table's 1.5 and 2 s
   count from fixation, which takes in the 400 ms before the target ends.
5. Monkey S's shorted masks cover its two arrays, the recording array on rows 1 to 96 and the
   stimulating array on rows 97 to 192, with 1 for shorted, as the authors' code reads them. S keeps
   86 of its 192 electrodes, and W keeps 65 to 73 of 96 in a session.
6. The ridge penalty is chosen inside each fit by five folds of its training trials.
7. A trial is told right when its reading lies on its own side of the midpoint of the other trials'
   two means. With the sides dealt at random, a read that leaves each trial out falls below one
   half, so the dealt lines sit at 0.23 to 0.34. The floor of 0.10 on the interval is the part of
   the bar that binds.
8. (b) fits one curve through the longer wait, each bin taking every trial whose wait covers it,
   with the unit at the shorter wait, which about four trials in five have. A target enters a bin
   with 2 trials. The files hold correct trials only, so the twins keep only the trials whose state
   ends on the right side.
9. In (c) the trials with current are read on the mean of the session's fitted lines. The trials
   without current are split in two for each target and wait, and every condition of the session
   shares that split.
10. (c)'s twins take the spread of single trials in the window of (c), 0.91 noise units, and its
    correlation with the last 100 ms, 0.04, from the read half's trials without current.
11. (f) works in square-root counts in the window of (c). The line is the unit direction of the
    mean of the session's fitted lines, and the part along it is (c)'s displacement turned back into
    counts. The spread per direction is the trace of the spread of trials without current off the
    line, over the number of electrodes less one.
12. (d)'s late shift uses (c)'s cells and its two halves of each cell, in the same noise unit, with
    the trials without current on the lines that left them out, as in (c).
13. (d)'s common and differential shares are not defined where either sum of products is below
    zero. This was added after the first run printed S's shares as minus 3.38 and 4.38. It touches
    description only, and both sums are in the record.
14. (e)'s error files are dealt before any trial in them is opened. A cell's trials are counted from
    which entries of the file hold a trial, the cell index starts from 0 within each file, and only
    the read half's trials without current are opened, for their event codes alone (D-513).
15. (e) option 1 takes each trial's eye voltages to screen pixels by the authors' regression, pixel
    x and pixel y each fitted on both voltages and a constant over the trial's calibration points.
    Their last step to degrees is left out, since it is nearly linear over the target window and the
    axis is scaled. The pair's axis runs through its two targets' mean landings in the session,
    scaled so the means are 1 apart. Landings and last positions are both taken about their own
    target's means in the session, and a session's slope is the landings' on the last positions
    through the origin over its trials of both pairs.
16. Monkey S's files carry no saccade length, so the target's distance on the screen is recorded for
    W alone. S's target window is 70 pixels and W's is 60.

### (a): tier 1 passes on both pairs

| pair | W's share told right, last 100 ms | share less 0.5, 95% t interval | dealt line | every window from 300 ms above its line | tier 1 |
|---|---|---|---|---|---|
| 45 and 225 | 0.849 | 0.349 (0.287 to 0.412) | 0.264 | yes, the lowest share 0.66 | passes |
| 135 and 315 | 0.816 | 0.316 (0.277 to 0.355) | 0.266 | yes, the lowest share 0.77 | passes |

The two targets' means sit 0.86 to 2.92 noise units apart over W's sessions and pairs, with a
median of 1.95. S, described: 0.76 and 0.84 told right at the last 100 ms, against dealt lines of
0.53.

### (b): k is not readable at the read half's size

| fit | k per second, 95% over sessions | s per root second, options at plus and minus 1 | s in option spacings | middle level of the flat twins | line for k | recovery of 100 |
|---|---|---|---|---|---|---|
| W, both pairs | 0.98 (0 to 5.12) | 0.69 (0.08 to 0.97) | 0.34 | 0.46 | 16 | 9 |
| W, 45 and 225 | 0.05 (0.004 to 16) | 0.29 (0.08 to 0.98) | 0.15 | 0.24 | 16 | 0 |
| W, 135 and 315 | 1.59 (0 to 5.06) | 0.76 (0.08 to 1.27) | 0.38 | 0.51 | 16 | 3 |

At every level from 0.5 to 2 times the middle level, the 95th percentile of the flat twins' k sits
at 16 per second, the top of the fit's grid, so no k can clear its line. Twins planted at the fitted
values give both back within a factor of 1.5 in 9, 0 and 3 of 100. Under item 3, k is reported as
not readable at this size and its half-return time is not given. s is as above, and its lower end,
0.08, is the bottom of the grid. The spread curve is dominated by the reading noise of single 50 ms
bins. S, described: every fit sits at the grid's lowest s, with k of 2.56 for both pairs, 7.22 and
3.15 apart, and its first bin's variance, 0.89, sits far above the rest of its curve.

### (c): the gate passes in 24 of 30 conditions of W and 2 of 4 of S

W's sizes run from 0.62 to 1.89 noise units among the passing conditions, with a median of 0.84
over all 30. The six that fail are at 0, 0, 0, 0.44, 0.46 and 0.497. S's cells are split by its six
settings of pulse time and wait (D-513), and its four sizes are 0.52, 0.79, 0.00 and 0.39, from 8
to 17 of each condition's 24 cells, the rest too small to split. With the pulse times pooled within
each wait, as first reported at 2759da5, they are 0.80, 1.03, 0.98 and 0.33, and 3 of 4 pass. The
two halves' displacements agree with a correlation of 0.64 over W's 173 cells, and over S's cells
with 0.12 by setting and 0.56 with the pulse times pooled. The displacements are not all toward a
target: in many conditions both targets of a pair move the same way along the line. A cell, one
condition, target and wait, holds a median of 4 trials with current and 5 without in W's read half,
since the longer wait has about a fifth of the trials.

Item 5, the twin power at 24 conditions with a nudge of 0.5 noise units. (b) gives no k, so the
return is planted across Chen 2021's interval (D-512).

| k planted, per second | a return called returned | a stay called carried | either called wrongly |
|---|---|---|---|
| 1.47 | 7.4% | 6.9% | 0.2% |
| 2.2 | 16.4% | 6.3% | 0.1% |
| 3.38 | 26.0% | 6.3% | 0.0% |
| 4.5 | 29.4% | 5.9% | 0.1% |
| 6.10 | 31.6% | 5.5% | 0.0% |

The 40% check of D-512, at 3.38 per second, the measured nudge sizes of the 24 conditions and the
read half's counts, as the share of 2,000 sets in which W's two-delay difference lies above zero:

| spread between sessions | draws apart for the two waits | one draw for both waits | planted over the windows' own gaps |
|---|---|---|---|
| 0 | 3.8% | 3.8% | 6.7% |
| 0.05 | 3.1% | 3.7% | 6.8% |
| 0.09 | 4.0% | 3.2% | 6.6% |
| 0.168 | 3.2% | 2.4% | 5.9% |

The power is below 40% at every spread. Under D-512, W's two-delay comparison in (d) is description
on the held-out half as well, and tier 2 for the monkey rests on (b), whose k is not readable, and
on (d) item 2's returned or carried call, which at these counts calls a return at 3.38 per second in
26% of sets and a stay in 6%. (d) item 4 times the share left over 0.6 and 0.9 s, from the pulse's
end to the go cue. The window of (c) and the last 100 ms are 0.45 and 0.75 s apart, centre to
centre, and twins planted over those gaps give 6% to 7%, which does not change the call.

### (f): off the line the shift is about five times its part along the line

| monkey | size off the line, spreads per direction | the same, spread along its own direction | off the line over along it, in counts | the same, conditions passing (c) |
|---|---|---|---|---|
| W, 30 conditions | 5.36 (2.48 to 7.82) | 4.36 | 4.83 (2.65 to 28.0) | 4.68 |
| S, 4 conditions | 5.12 (3.51 to 6.22) | 4.86 | 8.41 (6.89 to 14.3) | 7.65 |

Medians, with the range over conditions. The ratio is not defined in one condition of each monkey,
whose size in (c) is 0. Where it is defined, the current moved the population more off the pair's
line than along it in every condition, by a factor of at least 2.65. On the mean line itself the
trials without current lean 0.23 noise units toward their own target, 86% of them, which is why (c)
reads them on lines that left them out. A reading on the mean line differs from (c)'s by up to 1.26
noise units, with a median of 0.56, and is kept in the record as a check.

### (d): the share left at the go cue is called returned

| reading | cells | share left | 95% t interval over sessions | call |
|---|---|---|---|---|
| W, the 24 passing conditions, registered | 137 | 0.089 | -0.088 to 0.266 | returned |
| W, the 1.25 s delay, description | 96 | 0.016 | -0.168 to 0.200 | returned |
| W, the 1.55 s delay, description | 41 | 0.245 | -0.141 to 0.631 | cannot tell |
| W, the common shift, description | 53 pairs of cells | 0.112 | -0.168 to 0.391 | returned |
| W, the differential shift, description | 53 pairs of cells | -0.088 | -0.337 to 0.162 | returned |

The registered call is returned, read beside item 5's power: at these counts a return at 3.38 per
second is called returned in 26% of sets, a stay is called carried in 6%, and either is called
wrongly in under 0.3%. About a tenth of the nudge measured 0.2 to 0.3 s after the pulse's start is
left at the go cue, with an upper end of 0.27. W's two delays, description on both halves (D-513):
the share left at the shorter delay less the longer is minus 0.23, interval minus 0.66 to 0.20,
which reads cannot tell.

The common shift, both targets of a pair moved the same way, carries 0.79 of the measured
displacement over W's 53 pairs of cells, and the differential shift, the two moved apart, 0.21. The
differential averages minus 0.11 noise units, so the two targets moved slightly toward each other.
Over the 16 conditions where both sums are above zero, the common share has a median of 0.73 and
runs from 0.16 to 0.99. Both parts read as returned.

S, described: one session, so no interval. The share left is 0.62 over 28 cells. At pulse times of
0.5, 0.6 and 0.7 s it is minus 4.21, 0.95 and 0.01, from 8, 11 and 9 cells, and at these counts it
does not hold still. S's sum of products for the common shift is below zero, minus 0.82 against
1.06 for the differential, so its shares are not defined.

### (e), option 1: the landing does not lean with the last position

Under D-514 item 2, on the read half's correct trials without current, 28 to 46 a session in W and
66 in S.

| reading | slope | 95% t interval over W's 10 sessions | dealt line | bar |
|---|---|---|---|---|
| W, registered | -0.004 | -0.017 to 0.009 | 0.008 | not met |
| W, means and deals within each target and wait, a check | -0.005 | -0.018 to 0.009 | 0.010 | not met |
| W, on the raw voltages, a check | -0.004 | -0.017 to 0.009 | 0.008 | not met |
| S, described, 66 trials | 0.035 | | 0.028 | |

S sits above its line as registered and below it in both checks, 0.022 against 0.025 and 0.021
against 0.026. Even the upper end of W's interval means about a pixel of landing for a typical
spread of the last position. The target window's radius is about 0.2 target spacings, 0.18 to 0.21
over the pairs and monkeys, while the correct landings spread 0.04 to 0.07 about their means, so the
window sits well outside the spread. The selection is still heavy: correct trials are 31% of W's
completed trials without current in the read half, beside 514 target breaks and 341 misses. A target
break reached the window and then left it, so it has a landing that the code 150 rule cannot read.

### (e): stopped at its first check, no error trial carries code 150

| monkey | error trials in the files | read half | without current | target breaks, code 154 | with code 150 | target misses, code 157 | with code 150 |
|---|---|---|---|---|---|---|---|
| W | 5,697 | 2,852 | 871 | 514 | 0 | 341 | 0 |
| S | 620 | 309 | 41 | 39 | 0 | 2 | 0 |

The rest of W's 871 are 16 false starts, which the rules leave out. Neither error type carries a
code 150, so (e) stops and reports, as D-513 provides. No eye trace has been read, of a correct
trial or of an error trial. The authors' code reads a landing on correct trials only, at the first
eye sample after code 150 (`code/behavior/saccadeprecision.m` in their repository), and counts the
target breaks and misses from their codes alone, without their eye traces
(`code/behavior/errors.m`).

## Time

The deal and the bins took 18 s for the 11 sessions, (a) 6.4 minutes, most of it the 400 deals with
every fit made again, (b) about 2 minutes, (c) and (d) seconds, (e)'s check of the 11 error files
16 s, and (e) option 1 about 15 s over the 11 sessions. Every run over 30 minutes is on mains.

## Differences from the draft of 20 December

| item | the draft of 20 December | this draft |
|---|---|---|
| the read-out | one ring from all four targets, two axes from the cosine and sine of the angle | one line for each pair of opposite targets, chance 0.5 in each |
| gate 1, the task | landing nearest the instructed target, lower end at or above 0.90 | not in the list, so dropped. Its point on the strict share goes with it |
| gate 2, the coordinate | the target told from the last 100 ms above its dealt line and the planted bound, neighbours 1 noise unit apart | folded into (a), with no planted bound and no spacing bar |
| tier 1 | four-way share less 0.25 at the last 100 ms only | each pair's share less 0.5, at the last 100 ms and in every window across the wait |
| tier 2 | the share of a push left at the last 100 ms, the only reading | (b) primary, the return rate from fluctuations on trials without current, with Chen 2021's twin calibration. The push share moves to (d) |
| the gap between targets | tier 2 also asked the gap between neighbours to keep more than half to the go cue | dropped |
| gate 3, the push | one size over all cells, 0.5 noise units, with a fixed power table | (c), a size for each condition, 0.5 noise units, the count passing reported, and the power at that count |
| along and across | the push had a part along the ring and one across it, both read for tier 2 | only the part along the line is read. The rest becomes (f), a control reported beside (c) |
| which cells tier 2 reads | all cells | passing conditions only |
| W's two delays | read on the states and also on the landings | read on the states only, inside (d) |
| W's margin for the same | 0.05 | 0.08 by a rule fixed before any data, description only on the read half (ruled 28 December) |
| W's two delays as a test | read in (d) | a test on the held-out half only at 40% power or more in (c)'s twins at each spread between sessions of 0.05 to 0.168, else description (D-512) |
| S | described beside W | its pulse times described in (d) |
| tier 3 | a part left alone and a part pushed, the landing to follow at least 0.20 of the shift | (e), the part left alone only. The pushed part and its 0.20 are dropped |
| tier 4 | not reached | (g), the same |
| power | the tables were the whole of it | the tables stay as background, and (b)'s calibration and (c)'s twin power replace them when run |
