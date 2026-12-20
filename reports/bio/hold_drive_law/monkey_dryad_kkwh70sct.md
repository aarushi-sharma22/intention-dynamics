# The monkey lead, Dryad 10.5061/dryad.kkwh70sct: its per-trial fields, documents only

Written on 12 December 2026 for Aarushi, under item 11a of her ruling D-389 (the part of D-389 she
resent on 12 December). Nothing was downloaded, no account was made and no terms were accepted.
Two documents were read as pages: the deposit's Dryad record with its README, and the paper's
Methods and Figure 1 legend in Europe PMC (PMC11634780). The README asks every user to tell two
of the authors before using the data, and she will write to them first, so their contact details
are not copied here.

## What the deposit is

The data behind Panichello et al. 2024 (Nature): three rhesus monkeys, called A, H and J, doing a
spatial working-memory task. A 50 ms cue appears at one of eight places around the fixation
point, a delay of 1.4 to 1.6 s follows, and the monkey answers either by a saccade to the
remembered place (the memory-guided saccade task) or by matching it among targets (the
match-to-sample task), the two kinds of trial interleaved. Units are from lateral prefrontal
cortex, areas 8 and 9/46, recorded with Neuropixels probes.

The deposit is at version 8, dated 23 November 2026. Its change log reads "Nov 19, 2026: Added
detailed stop condition". It holds 25 session files, one MATLAB file a session named by its date,
and the README: 151,817,822 bytes in all. Monkey A has 10 sessions, H has 8 and J has 7. The
licence is CC0 1.0. The README asks users to inform two named authors before use and to cite the
paper and the deposit's DOI.

## Every per-trial field the README names

| field | what the README says it holds |
|---|---|
| spks | spikes, one entry per trial, per 1 ms time bin and per unit, true or false, from 500 ms before the cue to 1,450 ms after it |
| tc | the centre of each time bin, in ms from the cue |
| cueAng | the cue's angle in radians, from the horizontal meridian, counter-clockwise |
| cueAngIdx | the cue's place as a number from 1 to 8 |
| isCorr | "1 if the animal responded correctly and received reward, 0 otherwise" |
| stopCondition | how the trial ended, one of five values, listed below |

The five values of stopCondition, with the README's words where they were recorded:

| value | the README's words |
|---|---|
| correct | "saccaded to the cued location and received reward" |
| incorrect | "did not saccade to the cued location" |
| fix_break | named, its wording not recorded when the page was read |
| target_break | "gaze passed through the cued location" |
| terminated | named, its wording not recorded when the page was read |

Not named anywhere in the README: the reaction time, the saccade's end point, the place the
monkey answered to, the target it chose, which of the two tasks a trial belongs to, the trial's
order in the session, and the times of the go signal or the response.

## Is the answer's place on error trials among them

No. No field the README names holds where the monkey looked or which target it chose on a trial it
got wrong. An incorrect trial says only that the saccade did not land on the cued place. So the
own-choice share, which needs the place the animal chose on each disagreeing trial, cannot be
computed from the named fields. A file could still hold a variable the README does not name, and
that can only be settled by opening a file, which waits on her word.

The README also does not say which task each trial belongs to, so the memory-guided saccade trials,
where the answer is a free saccade, cannot be told from the match trials, where it is a choice
among shown targets, from the named fields alone.

## How many incorrect trials

No page states a count. The README gives none. The paper's Methods say "Incorrect trials were rare
(Fig. 1b) and were excluded from subsequent analysis", and Figure 1b plots the proportion correct
for each task without a count of errors.

## The other monkey candidates, as ruled

- Zenodo 10.5281/zenodo.15640851 stays closed. Its intervention is a push, not a removal, and its
  errors are near misses (item 11b).
- CRCNS pfc-3 and pfc-4 need an account and terms, and those are hers to do, not now (item 11c).
- Every other candidate in the D-388 document is not taken up now (item 11d).

## What happens next

Nothing is downloaded until her word. She writes to the authors first, as the README asks. If the
files are opened later, the first check is whether any variable holds the answer's place on error
trials, and whether the trials can be split by task.
