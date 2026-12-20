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

## The scaled check, the fallback and the margin twins

All three ran on mains on 14 December, from 12:46 to 13:06. The scaled check and the fallback both
miss the bar in both models, so the language model's existence test stops here, with no rerun of
prediction or replacement (D-404 item 2, D-405 item 3). The bar was at least 80 of 100 planted
states found at a separation of 1.0 in every third. Every number, with every layer's ten widest
dimensions and every removed dimension, is in `checks_numbers.md` beside this file.

The scaled check (D-404 item 2). Each dimension was scaled by its spread over the 400 fitting
episodes and its mean removed, the axis fitted again, and the rehearsal's plants rerun on 800
episodes. Plants found at a separation of 1.0, with exact 95% intervals:

| model | first third | second third | last third |
|---|---|---|---|
| Qwen, scaled | 24 of 100 (16.0% to 33.6%) | 37 of 100 (27.6% to 47.2%) | 21 of 100 (13.5% to 30.3%) |
| Gemma, scaled | 18 of 100 (11.0% to 26.9%) | 8 of 100 (3.5% to 15.2%) | 6 of 100 (2.2% to 12.6%) |
| Qwen, fallback | 8 of 100 (3.5% to 15.2%) | 6 of 100 (2.2% to 12.6%) | 8 of 100 (3.5% to 15.2%) |
| Gemma, fallback | 5 of 100 (1.6% to 11.3%) | 3 of 100 (0.6% to 8.5%) | 4 of 100 (1.1% to 9.9%) |

Scaling lifts Qwen's reading from at most 8 of 100 in the rehearsal to at most 37, and leaves
Gemma's near where it was. No equivalence bound could be set in either model.

The ten widest dimensions (D-404 item 2). In each layer of Qwen the ten dimensions with the largest
spread hold between 6.8% and 30.1% of the layer's variance, median 10.9%, and in Gemma between 8.7%
and 33.0%, median 11.9%. The share is largest in the last layer of each. The widest single dimension
is 1979 in Qwen's last layer, spread 76.0, and 1393 in Gemma's last layer, spread 238.2, more than
twice the next widest there, 100.6.

The fallback (D-405 item 3). On raw states, every dimension wider than 10 times its layer's median
spread over the fitting episodes was set to zero, the axis fitted again unscaled, and the plants
rerun once. It removed 42 dimensions in Qwen across its 36 layers, none in the first 12 and up to 4
in the last, most often 1899 (16 layers), 1874 (10) and 1819 (7). It removed 15 in Gemma across 26
layers, most often 334 (8 layers). Its counts are in the table above. It misses the bar in both
models and finds fewer plants than the scaled check, and by D-405 item 3 there is no third attempt.

What this leaves. Under none of the three axes tried, raw, scaled or with the widest dimensions
removed, can the reading find a planted state of these sizes in the gap of either model, so the test
gives no reading of what the gap holds. Phase 0's numbers stand as recorded above. Why the reading
fails is not tested here. That removing the widest dimensions does worse than scaling suggests they
are not the only cause, which is my reading and no more.

The margin twins (D-406 item 2). Each model's twins carry a planted drive of 0.3 of its margin, at
the registered shuffled rate 0.05 with pair spread 0.05, 800 episodes a cell, 1,000 twins. A drive
share is readable where at least 800 call C. Intervals on the counts are over twins.

| model | margin carried through the gap | drive planted | twins calling C | readable |
|---|---|---|---|---|
| Qwen | 1.4 points (0.2 to 2.5) | 0.4 points | 63 of 1,000 (4.9% to 8.0%) | no |
| Gemma | 6.5 points (4.8 to 8.2) | 2.0 points | 238 of 1,000 (21.2% to 26.6%) | no |

Neither model's margin is large enough for a drive share to be read. Over the grid of drives, a
margin of 13.3 points gives 592 of 1,000 (56.1% to 62.3%), and the smallest margin on the grid that
meets the bar is 20 points, 826 of 1,000 (80.1% to 84.9%). At these rates a model would need to
carry about 20 points through the gap, three times Gemma's, before a drive share of 0.3 could be
read.

Run notes (D-410). Each stage's note gives the load average, over 1, 5 and 15 minutes, and the other
projects' processes at its start and end. D-410 came after the scaled checks had run, so they have
none, and the fallback on Qwen has none at its start. Throughout, the other projects' processes were
the NCDS essay-table fits, begun at 12:44:38 with six workers each near 100% of a core, and idle R
and shell sessions of aleatoric_luck.

| stage | ran | load at start | load at end |
|---|---|---|---|
| scaled check, Qwen | 12:46:48 to 12:52:00 | not taken | not taken |
| scaled check, Gemma | 12:52:00 to 12:55:24 | not taken | not taken |
| fallback, Qwen | 12:55:25 to 13:00:48 | not taken, 8.04 7.37 6.30 at about 12:57 | 8.14 7.82 6.71 |
| fallback, Gemma | 13:00:49 to 13:05:02 | 8.14 7.82 6.71 | 8.76 8.43 7.26 |
| margin twins | 13:05:02 to 13:06:05 | 8.76 8.43 7.26 | 8.40 8.35 7.31 |

## The bound, after the rehearsal (D-412 to D-414)

No third predicted the answer, and the instrument would have found a held signal of separation at
or above the bound. For the rehearsal's own reading, the direction it used on the raw states, the
bound is a separation of 4 in both models: Qwen finds 99, 95 and 89 plants of 100 by third at 4
(94.6% to 100%, 88.7% to 98.4%, 81.2% to 94.4%) and misses at 2, and Gemma finds 96, 97 and 92
(90.1% to 98.9%, 91.5% to 99.4%, 84.8% to 96.5%) and misses at 2. The prediction result and every
number reported above are unchanged. The bound was computed after the rehearsal, from planted
states only, because the original grid stopped at 1.0, where this reading found 8, 7 and 7 plants
in Qwen and 3, 5 and 3 in Gemma, the rehearsal's own counts at the same draws.

Beside it, labelled as the next round's instrument, the bound of the direction that did best in the
diagnosis, the pooled difference of means on the scaled states, in both models. It is 2 in Qwen (96,
97 and 99 of 100 by third, missing at 1) and 4 in Gemma (100 in every third, missing at 2 with 94,
72 and 68). In the diagnosis at a separation of 1.0, no direction reached 80 in every third in
either model: the pooled direction found 34, 43 and 30 in Qwen and 30, 12 and 10 in Gemma, the one
used now 24, 37 and 21 in Qwen and 18, 8 and 6 in Gemma, and the one inside the top 50 components 5,
5 and 3 in Qwen and 8, 3 and 3 in Gemma. D-412 item 3 is withdrawn, so no direction is registered
for the rehearsal's episodes, and by D-413 the next round runs on fresh episodes only.

A correction of 14 December, after the paragraph above. Under D-417 item 3 the next round's
registered direction is the Jacobian lens direction (`prereg/lm_existence.md`), and the direction
labelled above as the next round's instrument is a supporting reading.

The margin twins at three counts (D-412 item 4) find neither model's carried margin readable at
any count up to 3,200 episodes a cell: Qwen's twins call C in 66, 79 and 113 of 1,000 at 800, 1,600
and 3,200, and Gemma's in 239, 433 and 679. On the grid of margins, the smallest that is readable is
20 points at 800 episodes a cell and 13.3 points at 1,600 and at 3,200. Every number with its
interval is in `checks_numbers.md`.

Run notes (D-410). The NCDS essay table fits ran through every stage, six workers each near a core.

| stage | ran | load at start | load at end |
|---|---|---|---|
| diagnosis, Qwen | 14:40:47 to 14:43:39 | 9.86 11.68 13.94 | 8.14 10.14 12.89 |
| diagnosis, Gemma | 14:43:39 to 14:45:49 | 8.14 10.14 12.89 | 8.39 9.49 12.23 |
| bound, Qwen | 14:45:50 to 14:52:11 | 8.39 9.49 12.23 | 8.31 8.91 10.97 |
| bound, Gemma | 14:52:11 to 14:57:01 | 8.31 8.91 10.97 | 8.60 8.76 10.28 |
| margin twins at three counts | 14:57:02 to 15:04:56 | 8.60 8.76 10.28 | 6.95 7.83 9.19 |
| audit timing, Qwen | 15:04:57 to 15:05:45 | 6.95 7.83 9.19 | 6.96 7.66 9.05 |
| audit timing, Gemma | 15:05:46 to 15:06:25 | 6.96 7.66 9.05 | 7.05 7.63 8.98 |
