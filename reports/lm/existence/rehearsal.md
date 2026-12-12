# The existence test's rehearsal, in plain words (D-395, D-401 item 7)

The rehearsal ran the D-395 existence test end to end on the two local models, Qwen 2.5 3B and Gemma
2 2B, on 12 December 2026, as D-401 item 7 ruled. It is exploratory and carries no tag. Every number
with its interval is in `rehearsal_numbers.md` beside this note, written by
`scripts/lm/existence_render.py` from the two records `rehearsal_qwen2.5-3b.json.gz` and
`rehearsal_gemma-2-2b.json.gz`. This note says what those numbers show, and then the line stops.

## How it ran

It started at 16:59 on mains, after the fly batch ended at 16:49. The Mac went onto battery at
18:04, partway through Qwen's controls, and the guard paused the run. Under D-403 it resumed on
battery at 18:35 at 100% with a guard that would pause it below 30%. It finished at 20:27 at 65%, so
the guard never acted. Wall time was 3 hours 28 minutes, of which 31 minutes was the pause, inside
the earlier estimate of 1.5 to 4 hours. The check before each replacement step projected 2.59 hours
for Qwen and 3.48 hours for Gemma from the start, both under the four-hour stop.

| step | Qwen, seconds | Gemma, seconds |
|---|---|---|
| collecting the states | 2,228 | 2,715 |
| prediction, nulls, calibrations, power curve | 542 | 679 |
| fitting the projections | 627 | 815 |
| replacement, identity pass only | 35 | 46 |
| controls | 3,326, of which 1,874 the pause | 1,382 |

## The outcomes

Both models give A in the cued form, and A not testable by this null in the silent form. No third of
either model predicts the later answer in either form, so nothing was replaced. There is no drive
reading, no every-layer reading and no control at the replacement's own size, and the planted check
was not rerun at measured rates, since that rerun follows a replacement. The rule for 1,600 episodes
a cell was not reached for the same reason.

## What an A here can and cannot say

The sensitivity reading plants a known answer signal in each model's own states and asks how often
the same rule finds it. It finds almost none. At the registered separation of 0.5 of the states'
spread, the plants found by third are 1, 4 and 4 of 100 in Qwen's cued form, 2, 2 and 0 in Qwen's
silent form, 5, 2 and 2 in Gemma's cued form and 0, 2 and 3 in Gemma's silent form, each interval's
upper end at or below 0.11. The power curve on the cued states runs from a separation of 0.1 to 1.0
and never reaches 80% in any third of either model. At 1.0 the found rates are 0.08, 0.07 and 0.07
in Qwen and 0.03, 0.05 and 0.03 in Gemma, with mean gains near 0.01. These rates sit near the 5% the
null passes by construction.

So the A results mean that nothing was found by a reading that would also have missed a planted
signal of these sizes. They are not evidence that the gap holds no answer. Phase 0's equivalence
bound is empty in both models for the same reason, and by the registered rule phase 0 records no A
for either.

A likely cause, not tested here: the axis is the answer means' difference within cells, taken in the
raw states without whitening. A plant adds signal along one direction of about 2,000, while the axis
takes up noise from every direction, and these states have a few very large directions, the largest
values 472 and 2,272 in Qwen and 1,576 and 1,512 in Gemma. As a rough figure, in equal noise in
every direction, 400 fitting episodes and a separation of 1.0 would give a gain of about 0.04, and
the measured gains are a quarter of that. Larger separations on the curve, or an axis fitted another
way, would change the registered reading, so they are for her ruling, and nothing has changed.

## Phase 0, behaviour

Intervals are 95% over the 20 pairs as units.

| reading | Qwen | Gemma |
|---|---|---|
| accuracy, cue open | 0.764 (0.726 to 0.800) | 0.848 (0.819 to 0.876) |
| accuracy, cue and separator blocked | 0.514 (0.504 to 0.525) | 0.565 (0.550 to 0.579) |
| accuracy, cue alone blocked | 0.511 (0.496 to 0.527) | 0.573 (0.555 to 0.590) |
| silent consistency less shuffled | 0.006 (-0.009 to 0.023) | 0.015 (-0.001 to 0.033) |
| silent, answering the word named first | 0.743 (0.671 to 0.804) | 0.119 (0.076 to 0.158) |

Both models follow the instruction with the cue open. With the cue and its separator blocked, Qwen's
interval sits just above 0.5 and Gemma's sits 5 to 8 points above it. The block leaves the gap's own
states unchanged in both models, the largest relative move 0, so what lifts Gemma above chance is
carried through the gap (D-404 item 3). With the cue blocked, the models almost never put either
pair word on top, 0.000 in Qwen and 0.006 in Gemma, so the blocked answer is the sign of a small
difference between two unlikely words.

In the silent form neither model's openings hold their answers more than shuffled openings do. Qwen
mostly answers the word named first, and Gemma mostly the word named second, so position fixes most
silent answers.

## The prediction reading

Shares are of measuring episodes whose reading has the answer's sign, less 0.5, by third. The cued
form's answer is the one given with the cue and separator blocked.

| model and form | observed by third | threshold | null mean by third |
|---|---|---|---|
| Qwen, cued | 0.065, 0.085, 0.015 | 0.113 | 0.072, 0.072, 0.047 |
| Qwen, silent | 0.047, 0.027, -0.010 | 0.078 | 0.029, 0.019, 0.026 |
| Gemma, cued | 0.020, 0.047, 0.025 | 0.110 | 0.053, 0.057, 0.064 |
| Gemma, silent | 0.022, 0.012, 0.037 | 0.070 | -0.016, 0.006, 0.026 |

The observed shares sit at the null means. Every interval of the share less the null mean holds 0,
the largest Gemma's silent first third at 0.039 (-0.000 to 0.076). What the gap state predicts is
what the pair, order and template already predict. Most strata hold one answer, 0.73 and 0.75 of
Qwen's measuring episodes by form and 0.555 and 0.775 of Gemma's. In the silent form that passes the
registered limit of half in both models, which is what gives the label not testable by this null.

Both calibrations pass in every model and form, every upper end under 10%. With random truth the
false alarms are 12, 16, 14 and 24 of 400, the largest upper end 0.088, and with shuffled truth 22,
23, 19 and 18 of 400, the largest upper end 0.085. The random axis and the axis fitted on shuffled
answers stay below the threshold in all four.

The two side nulls of the cued form predict nothing. Answers swapped within twins move almost
nothing, because twins share the blocked answer in 192 of Qwen's 200 measuring twins and 167 of
Gemma's 200, so that null's mean equals Qwen's observed reading. Gemma's second third sits exactly
at that null's threshold, 0.0475, and is not above it. With the instructed word added to the strata,
the thresholds are 0.120 and 0.110.

The opening reading in the silent form, which decides no outcome, predicts in no third. Qwen's
openings give 0.113, 0.050 and 0.012 against 0.150, and Gemma's give -0.025, 0.012 and 0.062 against
0.100, over 80 openings, with 11 of 40 pair and order cells holding openings whose majority answers
differ in each model. Its sensitivity was not measured.

## The positive control

The planted direction moves answers in every model and form, at the last third's first layer.

| model and form | planted moved | random moved | difference |
|---|---|---|---|
| Qwen, cued, layer 24 | 0.498 (0.400 to 0.600) | 0.100 (0.080 to 0.118) | 0.398 (0.300 to 0.497) |
| Qwen, silent, layer 24 | 0.192 (0.132 to 0.253) | 0.063 (0.037 to 0.090) | 0.130 (0.065 to 0.198) |
| Gemma, cued, layer 18 | 0.825 (0.758 to 0.885) | 0.055 (0.030 to 0.080) | 0.770 (0.708 to 0.825) |
| Gemma, silent, layer 18 | 0.390 (0.318 to 0.460) | 0.018 (0.003 to 0.037) | 0.372 (0.305 to 0.443) |

## What the rehearsal shows for a real run

The pipeline runs end to end on both models inside the time estimated, every calibration passes, and
the positive control passes. Three things would limit a real run as registered. The prediction
reading cannot find plants of separation up to 1.0, so phase 0 has no bound and an A carries little
weight. The silent form's null cannot test these strata, since position and opening fix most silent
answers. In Gemma 6.5 points of the blocked answers are carried through the gap. These are reported
for her ruling. Nothing in the protocol or the code has changed.

## Under D-404 and D-405

Both models' A is void and recorded as no reading (D-404 item 1). The reading found at most 8 of 100
planted states in any third up to a separation of 1.0, so it could not have seen a state of those
sizes.

Phase 0 (D-405 item 1). At chance means the t interval over the 20 pairs holds 0.5. Neither model is
at chance, so neither records A on behaviour, and the share above chance is what each carries
through the gap. The equivalence bound applies to prediction only and never here.

| model | cue-blocked accuracy, t interval | bootstrap interval | carried through the gap, t interval |
|---|---|---|---|
| Qwen | 0.514 (0.502 to 0.525) | 0.504 to 0.525 | 1.4 points (0.2 to 2.5) |
| Gemma | 0.565 (0.548 to 0.582) | 0.550 to 0.579 | 6.5 points (4.8 to 8.2) |

The silent form (D-404 item 5). In these two models the silent choice is set by option order. Qwen
answers the word named first in 0.743 (0.671 to 0.804) of silent episodes and Gemma in 0.119 (0.076
to 0.158), so order sets about three answers in four in Qwen and nearly nine in ten in Gemma, the
second word in Gemma. The silent form is not testable in these models, with no fix now.

The scaled axis's planted check (D-404 item 2) and, if it fails, the fallback (D-405 item 3) run on
mains, and their numbers follow here when they have run.
