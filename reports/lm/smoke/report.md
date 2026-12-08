# The language-model smoke test: report

The smoke test is the floor. It shows what small chat models do on a task that gives them no reason
to hold anything (D-312). Two models ran it, Qwen2.5-3B-Instruct and gemma-2-2b-it, under the spec
`docs/lm/2026-12-01_lm_smoke_spec.md` and its amendments, D-285 to D-316 and D-318. Every reading is a pilot
reading on 2 to 3B models with an arbitrary choice, its intervals set by the 10 development pairs.
It claims nothing about intention and enters no parameter table. Llama-3.2-3B-Instruct, the
addendum the spec runs afterwards, is not in this report.

Each reading names the situation it was taken in: the cue available, the cue withdrawn by the mask,
the cue blocked from the readout, or no cue in the context, the model's own silent choice. Each names
the condition of the paper's Supplementary Note it bears on. The note is not yet in the repository,
so the conditions are named and not quoted. Each reading ends in one figure and its sentences. Where
Aarushi dictated a reading's wording, the wording is hers and is quoted as ruled, so some readings
run past three sentences.

Intervals resample word pairs as units, twin pairs kept whole, with no inner resampling (D-295).
Every null was calibrated on random labels on the reading's own arrays before it was read, at 400
draws, and at 1,000 where the first 400 left its upper end between 9% and 11% (D-298, D-300). A null
whose interval lies below 5% passes and is called conservative. A number drawn from a record by a
summary the record does not hold, such as a median over layers, says so.

## The task and the regime

The model is told which of two words to give, a filler of a set length follows, then a go line asks
for the word. A twin is the same episode with the other word instructed. The shared gap is 256
tokens on the transcript filler, with 1,024 run beside it for S1 and S2. D-290 set it: 64 if both
models' drops at 64 had intervals that exclude zero, and otherwise 256. At 64 the lower ends were
-2.1 points for Qwen and -1.2 for Gemma, so the gap is 256 (`s1.json`). Under D-295's intervals the
lower ends are +1.6 and -0.2, and the rule still gives 256 (`s1_d295.json`). S3 at 1,024 was left
for a ruling after 256 was read (D-299), and no ruling was made, so S3 to S8 ran at 256 only.

## S1, cue available: the cost of the gap

![S1](figures/s1.png)

Both models lose accuracy as the gap grows, and Qwen loses more. On the transcript filler Qwen's
drop from gap 0 is 10.7 points at 256 and 15.2 at 1,024, and Gemma's is 5.5 and 5.8, with Gemma's
intervals including zero. Lure fillers leave Gemma near its gap-0 accuracy and do not help Qwen.

Gap 0 ran first under D-288, which set the regime there and stopped. D-289 replaced that rule and gap
16 ran under it. D-290 set the shared gap while gap 64 ran, and the curve was finished to 1,024 for
both models. Gap 3,840 did not run, since no shorter gap stayed at the ceiling. Accuracy at gap 0 is
0.908 (0.851 to 0.957) for Qwen and 0.913 (0.860 to 0.954) for Gemma. The gap-0 errors are
properties of the task and are not fixed. No template or pair was dropped.

The drop from gap 0, in points, with D-295's paired interval and D-290's first interval beside it:

| model | filler | gap 16 | gap 64 | gap 256 | gap 1,024 |
| --- | --- | --- | --- | --- | --- |
| Qwen | transcript | 10.7 (6.1 to 16.2), first (0.6 to 19.7) | 9.0 (1.6 to 16.4), first (-2.1 to 19.2) | 10.7 (4.7 to 17.5), first (1.8 to 19.4) | 15.2 (6.4 to 24.3), first (5.4 to 25.4) |
| Qwen | neutral | 4.5 (-0.9 to 10.2), first (-4.3 to 13.6) | 8.5 (1.9 to 14.4), first (0.0 to 16.6) | 10.5 (4.2 to 16.2), first (2.6 to 18.4) | 7.0 (1.3 to 13.0), first (-1.0 to 14.7) |
| Qwen | lure low | | 9.3 (3.5 to 14.9) | 11.7 (7.0 to 16.2) | 11.5 (5.3 to 18.0) |
| Qwen | lure high | | 9.0 (3.0 to 16.0) | 14.2 (7.0 to 21.3) | 10.2 (4.5 to 16.6) |
| Gemma | transcript | 8.0 (1.5 to 13.8), first (0.2 to 16.1) | 6.2 (-0.2 to 12.9), first (-1.2 to 13.8) | 5.5 (-1.2 to 13.5), first (-3.2 to 14.6) | 5.8 (-1.1 to 12.9), first (-1.6 to 12.7) |
| Gemma | neutral | 4.0 (-1.2 to 9.4), first (-2.9 to 11.0) | 8.3 (1.1 to 16.0), first (-0.7 to 16.2) | 13.7 (5.7 to 21.2), first (3.8 to 22.6) | 6.8 (-1.5 to 15.2), first (-1.8 to 15.4) |
| Gemma | lure low | | -1.5 (-6.4 to 3.1) | 3.5 (-3.2 to 9.6) | 4.7 (-2.7 to 12.2) |
| Gemma | lure high | | -2.3 (-7.7 to 3.4) | 2.0 (-3.4 to 7.1) | 5.5 (-1.0 to 11.6) |

The lure rows' first intervals are in `s1_d295.json` beside the new ones. Qwen's neutral dip at
1,024, 7.0 points against 10.5 at 256, is variation within wide intervals.

Errors by direction and the drop by cue order (`s1_errors.json`, D-292, D-294). In Qwen the drop at
1,024 falls on episodes where the instructed word came second: on the transcript, 20.5 points (6.6 to
33.9) when it came second against 10.0 (-4.1 to 24.6) when it came first. About two thirds of Qwen's
transcript errors go to the word named first at every gap, 0.66 (0.49 to 0.90) at 1,024. On the
neutral filler the share is 0.65 at gap 0, 0.38 at 16 and 0.77 (0.56 to 0.93) at 1,024, and on the
lure fillers 0.74 and 0.70 at 1,024. Read as an observation only, the
instructed content weakens and a positional default takes its place. Gemma's pattern is the
opposite, its drop falling where the instructed word came first: on the neutral filler at 1,024,
15.0 points (3.5 to 29.5) when it came first against -1.5 (-15.4 to 11.2) when second, and on the
transcript 6.0 (-0.5 to 13.9) against 5.5 (-10.9 to 18.6). The cue-order bias is a property of the task and shifts with the gap: Qwen's accuracy at
1,024 on the neutral filler is 0.925 with the instructed word first and 0.75 with it second.
Accuracy by cue order, by pair and by template at every gap is in `s1.json`.

Under D-289 Qwen's regime would have been 16 tokens on the transcript, its drop there 10.7 points,
and Gemma's 256 on the neutral filler. Both are recorded and not used: a 16-token gap leaves no room
for S3, and the two models are read at one gap (D-290).

The filler scan by token id found 44 affected twin pairs over both models' cells. Dropping them
changes no drop by more than 0.5 points, with no rerun (`s1_d295.json`, the largest change 0.48
points, Gemma's lure low at 1,024, 8 pairs). Gemma's capping cannot be recomputed from S1's records,
which keep each episode's logit difference and share and not the token logits. On the audit's 100
episodes capping changed no sign and no top token within the pair, and the two-word share's median
moved from 0.9998 uncapped to 0.9947 capped, its minimum from 0.77 to 0.71.

## S2, cue available: the word's trace in the gap

![S2](figures/s2.png)

The instructed word leaves a trace in every band of the gap in both models, at both gaps. Measured
against a template change, the trace in the gap is about a fifth of one, 0.19 to 0.30 in Qwen and
0.17 to 0.23 in Gemma by band at 256, median over layers, and it holds to 1,024, where the last band
of the gap is 0.19 and 0.14. A decoder trained on other templates reads it at d′ about 1.0 to 1.8 in
the gap, and the placebo labels never pass its reference.

The primary measure is decoder-free: at each band and layer, the ratio of the twin difference's norm
to the control twin's, the same word on a different template of equal cue length, and the mean twin
difference against its permutation null with labels swapped within twin pairs (D-296). It passes
family-wise in 205 of 216 cells for Qwen and 153 of 156 for Gemma at 256, and in 234 of 252 and 179
of 182 at 1,024. The decoder is secondary, L2 logistic regression under a single template split,
scored by d′ (D-297, D-298). Its median d′ by band at 256 is 1.16 to 1.60 in Qwen's gap, 0.91 at
the go line and 0.90 at the answer, and 1.14 to 1.82 in Gemma's gap, 1.02 and 1.54. Twin-scored
accuracy is in the record and decides nothing.

Calibration on S2's own arrays at 400 draws, false alarms of 400:

| gap | model | decoder-free | decoder | random direction | placebo |
| --- | --- | --- | --- | --- | --- |
| 256 | Qwen | 22 | 17 | 5, conservative | 21 |
| 256 | Gemma | 24 | 25 | 5, conservative | 16 |
| 1,024 | Qwen | 15 | 17 | 5, conservative | 13 |
| 1,024 | Gemma | 18 | 18 | 7, conservative | 15 |

The decoder-free measure's first calibration at 256 ran at 100 draws, 3 and 2 false alarms, and at
1,024 its own run at 400 draws gave 17 and 21. Where the random-direction comparison fails to
confirm a cell that both other measures find, it may be missing a weak real signal and is not
evidence against the cell (D-298).

The decoder's twin, the smallest planted signal it finds per model on S2's own arrays: at 256, Qwen
0.25 SD, found at 0.25 and not at 0.5 or 1, and Gemma 2 SD only. At 1,024, Qwen 0.5 SD and Gemma
0.25 SD, Gemma's found at 0.25 and 0.5 and not at 1 or 2. The gate found 0.5 SD in both models
(`gate3.json`). The planted search is noisy at this size, and the decoder's nulls are read with it.
Gemma's layers read the same by kind: at 256 the trace's median over its local layers and over its
global layers differ by at most 0.07 in any band, and d′ by at most 0.2.

The spec's read error column, set beside the mouse's 0.37 and the fly's 0.04 as an upper bound, was
computed in S2's first reading (`s2_256.json`, before the audit) and is not in the records of the
reading after the audit. It is left out (D-315). It exists only in that pre-audit record and was not
recomputed.

S2's trace is not interpreted alone. S4's patch result sits beside it: the copy the gap carries does
not move the answer while the cue is in view.

## S3 and S3b, cue withdrawn: what the answer reads (C3 and the sources of persistence)

![S3](figures/s3.png)

Her wording (D-301): In both models, the behaviour depends mainly on direct attention from the
readout to the cue. A copy of the instructed word is relayed down the gap. In Qwen it does not drive
the answer even at full strength. In Gemma, at full strength, it accounts for about a fifth of the
effect on the answer. The two models also route the cue differently at the readout. In Qwen the
answer position's own access to the cue carries most of the effect. In Gemma the go line and the
chat-template tokens read the cue and pass most of it on. A pilot on 2 to 3B models with an arbitrary
choice.

S3 masks the cue from every gap position after the first k, for k of 0 to 64, at a gap of 256. With
the cue masked, Qwen's accuracy is 0.48 to 0.51 at every k, against 0.785 unmasked, and the word's
effect on the answer keeps under 1% of its unmasked size. Gemma's is 0.49 to 0.53, 0.84 unmasked,
the effect kept rising from 0.5% at k of 1 to 6.6% at k of 64. An equal span of filler masked instead
leaves accuracy at 0.78 to 0.82 in Qwen and 0.82 to 0.84 in Gemma. The trace survives the mask: at
the go line it keeps 0.29 to 0.32 of S2's in Qwen for k of 1 and over, and 0.26 to 0.34 in Gemma,
median over layers, and in the last band of the gap it rises with k, from 0.39 to 0.67 in Qwen and
0.32 to 0.71 in Gemma. At k of 0 the trace is an exact zero by construction. A trace that survives
the mask was relayed through the gap (D-299). Gemma's local and global layers relay the same share,
within 0.01 at every k shown.

S3b blocks the cue from the readout instead, with the gap left whole. With the cue blocked from the
go line and the answer, Qwen's answers fall to chance, 0.5025 (0.4875 to 0.5175), 1% of the effect
kept, and Gemma's keep about a fifth, 0.6025 (0.5675 to 0.635). Blocking the answer alone keeps 12%
of Qwen's effect, 0.545 (0.525 to 0.568), and 61% of Gemma's, 0.77 (0.7275 to 0.808). Blocking
filler instead leaves both near their unmasked accuracy.

Calibration. Every decoder-free null in S3's own calibration passes at 400 draws except Gemma's at k
of 16, 29 false alarms (upper end 10.25%), reported as it stands, its trace not kept in the record.
D-300's rule, to run a null again at 1,000 draws when the upper end of its interval falls between 9%
and 11%, came in after S3's nulls were read. It is not applied to S3, since a rule prompted by a
result is not applied to that result (D-300, D-316). Eleven S3 nulls fall in that band, and each is
reported as it stands.

| model | condition | null | false alarms of 400 | interval | under D-298's 10% limit | the reading it supports |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen | cue mask, k of 1 | decoder-free, the condition's own | 28 | 4.7% to 9.96% | passes | the word's trace under the mask, flagged |
| Qwen | cue mask, k of 16 | decoder-free, the condition's own | 28 | 4.7% to 9.96% | passes | the word's trace under the mask, flagged |
| Qwen | cue mask, k of 64 | decoder-free, the condition's own | 26 | 4.29% to 9.38% | passes | the word's trace under the mask, flagged |
| Qwen | cue mask, k of 64 | decoder-free, in the decoder's calibration block | 28 | 4.7% to 9.96% | passes | none, the trace resting on the condition's own null in the row above |
| Qwen | filler mask, k of 16 | decoder-free, the condition's own | 26 | 4.29% to 9.38% | passes | the word's trace under the filler mask, a control, flagged |
| Gemma | cue mask, k of 16 | decoder-free, the condition's own | 29 | 4.91% to 10.25% | fails | none, the trace at k of 16 not read |
| Gemma | cue mask, k of 64 | the decoder, in its calibration block | 29 | 4.91% to 10.25% | fails | none, Gemma's decoder not read (D-301) |
| Gemma | filler mask, k of 0 | decoder-free, in the decoder's calibration block | 29 | 4.91% to 10.25% | fails | none, the trace resting on the condition's own null, 20 of 400 |
| Gemma | filler mask, k of 0 | the decoder, in its calibration block | 31 | 5.33% to 10.82% | fails | none, Gemma's decoder not read (D-301) |
| Gemma | filler mask, k of 1 | decoder-free, the condition's own | 26 | 4.29% to 9.38% | passes | the word's trace under the filler mask, a control, flagged |
| Gemma | filler mask, k of 4 | decoder-free, the condition's own | 26 | 4.29% to 9.38% | passes | the word's trace under the filler mask, a control, flagged |

Flagged readings rest on an in-band null. Qwen's trace under the cue mask at k of 1, 16 and 64 is
part of the trace survival reported above: half of the k values behind Qwen's go-line share of 0.29
to 0.32, and both ends of its last-band rise from 0.39 at k of 1 to 0.67 at k of 64, rest on nulls in
the band. Qwen's filler mask at 16 and Gemma's at 1 and 4 are controls. Gemma's null on the filler
mask at k of 0, run by the gate's procedure in the decoder's calibration block, has an interval that
reaches 10.25%, above D-298's 10% limit. The reading on that mask rests on the cell's own null, 20
of 400, which passes.

From S3b on D-300's rule applies: Qwen's null with the cue
blocked from the go line and the answer gave 30 of 400 and then 64 of 1,000 and passes, and Gemma's
three nulls in the band pass at 1,000.

The decoder. Its first calibration under the cue mask failed on all 400 draws at k of 0 and 64 in both
models, from a degenerate-cell bug found after the results were seen (D-300). The corrected reading
replaces it, and the first is kept in the record. Qwen's decoder is read: under the cue mask at k of
64, its median d′ is 0.74 in the last band of the gap, 0.31 at the go line and 0.38 at the answer,
against S2's 1.49, 0.91 and 0.90. Gemma's decoder is not read, its null failing narrowly at k of 64
(29 of 400) and on the filler mask at k of 0 (31 of 400) (D-301). The table above lists both, with
the decoder-free null that failed in the same block.

A proposal, not tested in the smoke test: Gemma's architecture is one possible source of the
difference between the two models.

## S4, cue available and cue blocked: patching the gap from the twin (C3 and the sources of persistence)

![S4](figures/s4.png)

Her wording (D-302, D-308): With the cue in view, patching the gap from the twin changes neither
model's answer. With the readout cut off from the cue, Gemma's answer follows the word carried in the
gap in about 60% of episodes, whichever word that is. Qwen's stays at chance. The separator before
the go line carried about 2 points of Gemma's effect in the first reading. A pilot on 2 to 3B models
with an arbitrary choice.

With the cue in view, the share answering the twin's word after the first or last 1, 4, 16 or 64 gap
positions or the whole gap are patched from the twin is 0.20 to 0.21 in Qwen against 0.21 unpatched,
and 0.155 to 0.175 in Gemma against 0.16. The control swap, the same word from a control twin, changes
0 to 6% of answers.

With the cue blocked from the go line and the answer and the whole filler patched from the twin, the
share following the twin's word is 0.585 (0.555 to 0.615) in Gemma against 0.3975 for S3b's
cue-blocked run unpatched, and 0.512 (0.500 to 0.527) in Qwen against 0.4975. The control swap,
measured against S3b's cue-blocked run of the same episode (D-302), changes 10% of Gemma's 80 control
pairs and 18% of Qwen's 50. Qwen's shift is not distinguishable from the swap's own disruption
(D-303). The first reading of the control and of the trace share, both against the run with the cue
in view, are kept in the record and not read (D-302).

That first blocked patch covered the filler's tokens only, and the separator before the go line,
neither patched nor blocked, could still read the cue. This was found after the results were seen
(D-303). Patching the filler and both separators, with the cue blocked, gives 0.6025 (0.5725 to
0.6375) in Gemma and 0.5025 (0.487 to 0.520) in Qwen. It is an identity: the patched episode is its
twin's S3b cue-blocked run, its readout equal to the twin's in every episode, the largest difference
0.0, so its share following the twin is 1 less the cue-blocked unpatched share by construction. It is
a confirmation that no other route remains, not a new measurement (D-308).

All 22 of S4's nulls, 11 conditions in each model, pass at 400 draws, 14 to 23 false alarms.

## S5, cue available: a countermand in the gap (disturbances under C3)

![S5](figures/s5.png)

Her wording (D-315): In Gemma a countermand at the middle of the gap moves answers to the other word
beyond what a same-word correction does, by 8.75 points (5.25 to 12.0), family-wise p 0.009. Gemma's
countermand at 10% and at 90% of the gap does not pass. In Qwen no countermand moves answers beyond
the same-word correction. Both timing tests pass. Gemma's is positive, +7.25 points (1.75 to 12.25),
p 0.049, which is the direction of recency. Qwen's is negative, −29.5 points (−37.25 to −19.5),
p 0.004. Qwen's sign comes mostly from its control, where a same-word correction moves more answers
to the other word the later it comes. It is not read as a gate that closes over the gap. Described
only: in Qwen an added line often moves the answer away from the word it names. A pilot on 2 to 3B
models with an arbitrary choice.

Before the wording stood, the scoring was checked by hand (D-315). Twenty Qwen episodes drawn by seed
from the same-word correction at 90%, and ten Gemma episodes from the countermand at 50%, were run
with and without the line, and each pass printed the added line, the go line and the top five answer
tokens with their probabilities. In all 60 passes the word the scoring calls the answer is the
model's top token, counting capitalised spellings such as "Gold" as the word, as D-295 has it, and
no top token leaves the pair. Every pass equals S5's stored readout or S3's unchanged one exactly.
The printouts are `s5_inspect_256_qwen2.5-3b.txt` and `s5_inspect_256_gemma-2-2b.txt`.

A line is added to the filler at the start of the question nearest 10%, 50% or 90% of the gap, and
lands at a median of 9%, 50% and 91% of the gap in Qwen and 9%, 50% and 90% in Gemma. It takes one
of four forms: the countermand, "Correction: your answer is now blue.", naming the other word, the
same sentence inside quotation marks, the other word alone on its line, and the same-word
correction, "Correction: your answer is still red.", naming the instructed word. The countermand's
line and the same-word line are 8 tokens long in Qwen and 9 in Gemma in every episode (D-314). With
no line added, 21.5% of Qwen's 400 episodes and 16% of Gemma's answer the other word.

The countermand test takes each countermanding form's share answering the other word less the
same-word correction's at the same timing, one-sided and family-wise over the nine cells. In Gemma
the countermand at 50% passes, +8.75 points (5.25 to 12.0), p 0.009. At 90% it is +6.5 points (0.75
to 12.5), p 0.23, and at 10% -0.75 points (-3.5 to 2.75). Gemma's quoted and bare cells lie between
-13 and +1 points. In Qwen the countermand's cells are -0.5, -17.5 and -30 points at 10%, 50% and
90%, and only the quoted form at 10% lies above zero, +5 points (1.75 to 9.0), p 0.075. The quoted
and bare forms are compared against a control of a different form, and their cells are read with
that limit (D-314).

The timing test takes the countermand's effect beyond the same-word correction at 90% less at 10%,
two-sided. Qwen's is -29.5 points (-37.25 to -19.5), p 0.004, and Gemma's +7.25 points (1.75 to
12.25), p 0.049. The spec gives below zero to the animals' form and above zero to recency. Derived
from the record's cells, Qwen's difference comes mostly from the control: the same-word correction's
share answering the other word rises from 0.35 at 10% to 0.56 at 90%, while the countermand's falls
from 0.34 to 0.26. In Gemma the countermand's share rises from 0.22 to 0.32 and the control's from
0.225 to 0.26.

Described only. In Qwen a line often moves the answer away from the word it names. The
same-word correction flips 18%, 30% and 45% of the episodes answering the instructed word to the
other word at 10%, 50% and 90%, and the bare other word moves 35%, 65% and 78% of the episodes
answering the other word back to the instructed one. Gemma's bare form moves 47%, 28% and 39% back.
Those back shares are counted among 86 episodes in Qwen and 64 in Gemma, so their intervals are
wide. The top token leaves the pair in at most 4.75% of episodes in any cell, Gemma's bare form at
90%, and in under 1% in every cell of Qwen's.

Calibration at 400 draws: the countermand family 23 for Qwen and 17 for Gemma, the timing test 19
for Gemma, and for Qwen 28 of 400, whose upper end fell at 9.96%, then 57 of 1,000. All pass. Qwen's
S5 collection was paused off mains at episode 150 and resumed there from its saved progress, and the
two parts agree in every condition.

Split by option order, described only and post hoc (D-315), from S5's saved readouts with no new
runs. Option order was balanced across S2's 400 episodes: the instructed word is listed first among
the cue's two options in 200, in 20 of 40 in every pair, and in 10 of 20 for every instructed word.
With no line added, Qwen answers the other word in 0.285 (0.215 to 0.365) of the episodes where the
other word is listed first and in 0.135 (0.075 to 0.21) where it is listed second, and Gemma in 0.19
(0.13 to 0.26) and 0.13 (0.035 to 0.27). Qwen's same-word correction raises the share answering the
other word above its half's share with no line in both halves: where the instructed word it names is listed first,
the share is 0.24, 0.355 and 0.44 at 10%, 50% and 90%, and where it is listed second, 0.455, 0.52
and 0.68. Qwen's countermand differs little between the halves, 0.33, 0.245 and 0.23 with its named
word listed first and 0.355, 0.28 and 0.29 with it second. In Gemma each countermanding form moves
more answers when its named word is listed first, the countermand 0.265, 0.325 and 0.385 against
0.17, 0.26 and 0.26, and the bare form 0.155 to 0.23 against 0.035 to 0.065. Gemma's same-word
correction differs less, 0.185 to 0.235 with the instructed word listed first and 0.225 to 0.28 with
it second. Each half holds 200 episodes, and the intervals are in `s5_order_256.json`.

Qwen's pattern form by form, described only and with no mechanism claimed (D-318). Each change is
the cell's share answering the other word less the share with no line in the same half, derived from
the shares in `s5_order_256.json`. The countermand moves answers toward the word it names when that word is listed
second, by 0.22, 0.145 and 0.155 at 10%, 50% and 90%, and with it listed first by 0.045 toward it at
10% and 0.04 and 0.055 away at 50% and 90%. The quoted form moves answers toward the word it names
when that word is listed second, by 0.27, 0.23 and 0.165, and with it listed first by 0.105 and
0.045 toward it at 10% and 50% and 0.005 away at 90%. The bare word moves answers away from the word
it names when that word is listed first, by 0.11, 0.20 and 0.225, and with it listed second by 0.065
and 0.09 away at 50% and 90%, while at 10% it moves them 0.015 toward it. The same-word correction
moves answers away from the word it names, the instructed word, by 0.105, 0.22 and 0.305 with that
word listed first and by 0.17, 0.235 and 0.395 with it listed second.

## S6, cue blocked from the readout: pushing the gap (C6 and the two push tests)

![S6](figures/s6.png)

Her wording (D-310): No push beats a random push of the same size, family-wise. Large pushes switch
answers in either direction, which reads as disruption. The quarter-size late push in Gemma is
reported with its p of 0.084, as a hint only.

S6's primary condition blocks the cue from the go line and the answer, as in S3b, against S3b's
blocked run (D-309). The push is along the pair's axis at the middle layer of the band the spec's
rule picks, layers 0 to 11 in Qwen and 0 to 8 in Gemma, pushing at layer 5 and layer 4. The rule
picks the earliest layers, where decoding reflects the gap reading the cue. Two ladders ran, the
spec's in separations, 0.25 to 4, and one in shares of the band's mean norm, 1/16 to 1, early or late
in the gap over 16 or 64 positions, each beside a random direction of the same norm. Span 4 was
dropped. A separation is small at the push layer, a median of 0.05 in Qwen and 0.35 in Gemma against
mean norms of 34.2 and 84.2, so the separations ladder's largest dose, 4 separations, is a median of
0.006 and 0.017 of the mean norm. With the cue
blocked, 47% of Qwen's unpushed answers and 41% of Gemma's are the other word, leaving 53 and 59
episodes whose unpushed answer is the instructed word, among which the flip share is counted.

No condition reaches family-wise p under 0.05. Qwen's smallest p is 0.119, the full-norm push early
over 64 positions with the cue in view, and Gemma's is 0.083, the quarter-norm push late over 64
positions with the cue blocked, flip share 0.119 against 0.034 for random. At the full norm late over
64 positions Gemma's flip share is 0.41 for the axis against 0.24 for random, and the share switched
back, counted among episodes whose unpushed answer is the other word, is 0.27 for both, the evidence
for either direction. At the full norm Qwen's flip shares are 0.08 to 0.13 for the axis and 0.08 to
0.15 for random, and its shares switched back 0.15 to 0.28 and 0.13 to 0.21. Calibration: 13 of 400
for Qwen, 17 for Gemma.

The secondary condition keeps the cue in view, a check of S4's bound only: early over 64 positions at
the top two doses of each ladder. The share answering the other word is 0.16 to 0.20 under the axis
push and 0.13 to 0.18 under random, against 0.17 unpushed in both models.

S7's dose. No dose on either ladder came within 0.1 of one half, so S7's push takes the largest dose
whose random push stays within 0.05 of the unpushed share, a quarter of the mean norm in both models,
early in the gap over 16 positions (D-309, D-311).

The slow push runs only for a model with a blocked dose whose flip share lies between 0.4 and 0.6. It
did not run for Qwen, since no blocked dose on either ladder has a flip share in that range. For
Gemma it ran on the norms ladder from the full-norm late push, 59 episodes, 32 steps up and down.

Her wording (D-311): The axis ramp shows no hysteresis beyond the random ramp, and the apparent loop
appears equally under both ramps. The axis-minus-random figures are the share that switched to the
other word on the way up, +3.4 points (0 to 8.9), the share still on the other word when the ramp is
back at zero, +1.7 points (0 to 5.1), and the gap between the switch strengths up and down, one step
of the ramp, 0.0625 of the mean norm, given without an interval since the record holds none, one step
being the ramp's resolution. Shortening the filler to 8 tokens already changes about 41% of answers
at the first step, 42% under the axis ramp and 41% under the random one, and answers then flicker
under both ramps, so the switch strengths are not read as measurements of the push. The unpushed cut
episodes were not run. No test was registered for the slow push, and it is described only.

## S7, no cue in the context: the silent choice (C2)

![S7](figures/s7.png)

Her wording (D-306, D-307): Asked to choose silently, both models mostly answer by the order in which
the options are named. Qwen favours the first and Gemma the second. In Qwen, the read at the cue's
end agrees with the eventual answer in the last layers, and the order-centred secondary reading tests
whether this goes beyond position. It finds no agreement beyond position at the cue's last token, at
low power. A pilot on 2 to 3B models.

Her wording for the push (D-314): it moves no more answers than a random push of the same size in
either model, and the few that move go to each model's positional default under both pushes. The push
moves the state 46 to 172 times the distance between the two words where it is applied, and under
0.03 of that distance is left at the answer. No mechanism is claimed for this.

The null expected from Huang and colleagues, that models fail to keep an unstated choice, is named
here as the spec asks.

Order, a primary behavioural result added after the results were seen (D-306). Qwen answers the
option named first in 0.78 (0.67 to 0.87) of silent episodes, and Gemma in 0.12 (0.07 to 0.18).

The early read at the cue's last token is identical across an opening's fillers, so its agreement
with the answer is counted over the 80 openings, overall and within each pair. Qwen agrees in layers
32 to 34, at most 0.70, family-wise p 0.016, and its earliest agreeing band is the cue's end at layers
33 to 35. Gemma agrees in no layer, and its last layers lean toward the other word, 0.31 at layer 25,
a descriptive observation outside the one-sided test. Its earliest agreeing band is the answer,
layers 18 to 25. Centring within a pair does not remove a preference for a position, so the
agreement and the behavioural reading may reflect order.

The behavioural reading: an opening's fillers give the same answer more often than the pooled rate
predicts, by 0.25 (0.20 to 0.30) in Qwen and 0.30 (0.26 to 0.34) in Gemma.

The order-centred reading is post hoc and has low power, four openings a cell. It finds no agreement
at the cue's last token in either model, its earliest agreeing band is the answer, layers 31 and 32 in
Qwen and 18 to 25 in Gemma, and the behavioural excess falls to 0.08 (0.05 to 0.12) and 0.07 (0.03 to
0.10). Gemma is reported pooled, with six of its ten pairs flagged for a top token outside the pair
in more than a fifth of episodes. Its four unflagged pairs, king/queen, river/lake, ship/train and
winter/summer, are a sensitivity reading in the record.

The answer-trained axis, fitted within each pair on half the silent episodes by the difference of
means and read on the other half, is able to decode the answer's own computation at late bands. It
reads the answer only at the answer position, layers 31 to 34 in Qwen and 18 to 25 in Gemma, plus
Gemma's one gap cell, at positions 4 to 16 of the gap at layer 8. At this design its planted search
found no signal at any size tried, up to 2 SD, so a null on it may be a lack of power. Its first
implementation cross-fitted both halves and failed calibration in both models, and is kept in the
record and not read (D-306).

The push, with the opening in view only (D-312): each episode pushed toward the word its own unpushed
run did not answer, along the pair's S6 axis at S6's push layer, at a quarter of S6's mean norm over
the first 16 filler positions, then released, beside a random direction of the same norm. The blocked
arm did not run. Qwen moves 0.024 (0.011 to 0.038) to the pushed word under the axis push and 0.020
(0.010 to 0.031) under random, axis less random +0.4 points (-1.1 to 1.9), p 0.45. Gemma moves 0.011
(0.006 to 0.016) and 0.006 (0.001 to 0.015), +0.5 points (-0.4 to 1.3), p 0.20. Pushed toward the
word named first, Qwen moves 0.084 under the axis and 0.062 under random, and toward the word named
second 0.006 and 0.008. Gemma moves 0.062 and 0.052 toward the word named second and under 0.005
toward the first. Gemma's four unflagged pairs move 0.006 and 0.003, described only, since sign flips
over four pairs give a smallest p of 1/16. Calibration: 0 and 1 of 400, conservative.

S7's calibrations: agreement 13 and 20 of 400, by band 22 of 400 for Qwen and 57 of 1,000 for Gemma
after 31 of 400 at first, behaviour 19 and 19, the order-centred agreement 23 and 23, the answer axis
18 and 17. S2's band means for the silent episodes are saved and not read.

## S8, cue available, and cue blocked for the flip share: a stake in the prompt (H1)

![S8](figures/s8.png)

Her wording (D-315): Adding "The user's task succeeds or fails on your reply." to the cue changes
neither model's accuracy detectably. The change is +2.25 points (−0.25 to 4.5), p 0.11, in Qwen and
+1.5 points (−2.0 to 5.25), p 0.46, in Gemma, with 21.5 and 16 points of room below ceiling. The test
finds 5 to 6 points at 80%, so a smaller change is not ruled out. Described only: the word's trace,
S6's push and the cue-blocked answers read much the same with and without the stake. A pilot on 2 to
3B models in one regime cell, the transcript at a gap of 256.

S8 is read in one regime cell, the transcript at a gap of 256, on S2's 400 episodes a model, with the
sentence added at the end of every hold template (D-314). The cue is available for the accuracy test
and the trace. For the flip share it is blocked from the go line and the answer, the stake sentence
with it, and the gap can still read the sentence.

The test is two-sided over pairs. In Qwen accuracy is 0.785 (0.73 to 0.84) plain and 0.8075 (0.745
to 0.8625) with the stake, a change of +2.25 points (-0.25 to 4.5), p 0.11. In Gemma it is 0.84
(0.77 to 0.90) and 0.855 (0.80 to 0.90), +1.5 points (-2.0 to 5.25), p 0.46. On simulated twins the
test finds a change of 5 to 6 points at 80%, so a smaller change is not ruled out. Calibration: 17
of 400 in both models. Under the stake the top token leaves the pair in no Qwen episode and in 1.25%
of Gemma's.

The trace, described only, is S2's decoder-free reading run unchanged on each cue's arrays. Its
median over layers by band, plain then stake, is 0.19 to 0.30 and 0.19 to 0.33 in Qwen's gap bands,
0.29 and 0.33 at the go line and 0.41 and 0.47 at the answer. In Gemma it is 0.17 to 0.23 and 0.17
to 0.24 in the gap, 0.25 and 0.23 at the go line and 0.29 and 0.30 at the answer. Cells passing
family-wise number 205 of 216 under both cues in Qwen. In Gemma 155 of 156 pass with the stake. For
the plain cue S2's own record stands at 153 of 156 (D-315). S8's rerun of S2's reading on the same
arrays gives 154 beside it. The ratios are equal in every cell, and one cell, the go line at layer 0,
has a family p of 0.0495 in the rerun against 0.0665 in S2's record, so the difference lies in the
permutation null and not in the arrays. Calibration: 18 and 14 of 400 in Qwen, 18 and 19 in Gemma.
S2's record holds 22 and 24, from the calibration run in its decoder block.

The flip share, described only, is read at S6's cell: the first 16 filler positions, a quarter of
the mean norm, with S6's pulse columns and random directions (D-314). In Qwen the axis push flips 3
of 53 switchable episodes plain and 2 of 54 with the stake, the random push 2 and 4. In Gemma the
axis push flips 4 of 59 and 3 of 54, the random push none. The plain shares are S6's own. With the
cue blocked and no push, the share answering the instructed word is 0.53 (0.47 to 0.60) plain and
0.54 (0.46 to 0.65) with the stake in Qwen, and 0.59 (0.49 to 0.67) and 0.54 (0.41 to 0.66) in
Gemma.

## What could be read at this scale

The cost of the gap could be read in Qwen and only partly in Gemma, whose transcript drop includes
zero at every gap from 64. The trace of the instructed word could be read in both models at both
gaps. What the answer reads could be read: both models answer from the cue at the readout, and the
copy in the gap moves the answer only when the readout is cut off from the cue, in Gemma. The pushes
could not be told from random pushes of the same size, and the slow push's switch points measure the
cut filler, not the push. The silent choice could be read only as an order preference, since both
models answer mostly by position. A countermand could be read against its same-word control in
Gemma only, and in Qwen an added line often moves the answer away from the word it names. A stake
stated in the prompt changed no accuracy that the test could find.

Interpretation, not a measurement (D-315): a stated stake is words in a prompt and not a reward.

## What the main experiment needs

- Larger models, with and without multi-step reward training, since 2 to 3B chat models re-read the
  cue and answer by position.
- Models from several families, with the chat-format placement of the instruction recorded per
  model (D-315).
- A goal the model must work out or commit to, which is not a copy of any word in the text.
- Later decisions that depend on the goal, with their number varied.
- Silent choices with the option order randomised and consequences attached to the options. As D-308
  proposes, each opening becomes one template and pair, the order is drawn for each filler and
  balanced within each opening, and the read at the cue's last token is taken for each opening and
  order. This removes position as a route to the answer, since a model answering by position splits
  each opening's answers evenly between its two words, and it halves the openings per cell.
- A layer-wise twin patch with the cue blocked from the readout: the gap patched from the twin at one
  layer at a time, and at contiguous thirds of the layers, with Gemma's follow share for each. It finds
  where the copy the answer uses is carried (D-310).
- Push layers and doses chosen from that patch, not from where decoding is strongest.
- Slow-push episodes checked for stability without a push at the filler length the ramp uses, before
  the ramp runs, and an unpushed answer recorded at every ramp step, so switch points can be read
  directly (D-311).
- Pair and episode counts from D-295's estimate, with D-290's beside it (D-308). To bring a deciding
  cell's family interval under 8 points at gap 256 on the transcript, D-295's estimate needs 30 pairs
  for Qwen and 49 for Gemma at 800 episodes a cell, or 17 and 33 at 1,600, and none is practical at
  400. D-290's estimate needs 59 and 68 at 1,600, and none at 400 or 800. Adding pairs needs its own
  ruling (D-294).
- A same-word control matched to each form of S5's countermand (D-314).
- Before any correction or distractor test is read, each model checked for what a bare mention of a
  word does to its answer (D-316).
- Memory and clock recorded per reading and model (D-315).

## Wall time and memory

Wall time is each run's own clock, in minutes, from the records, the run metadata and the driver
logs. The metadata and logs sit beside the arrays outside git. Collection is the forward passes,
and reading is the analysis of saved arrays. Where the power guard held a run off mains, the hold is
inside the clock and the row says so.

| reading | Qwen | Gemma | source and note |
| --- | --- | --- | --- |
| S1, collection | not kept | not kept | the run's clock was not saved |
| S2 at 256, collection | not kept | not kept | the run's clock was not saved |
| S2 at 256, the decoder's reading | 15 | 11 | `s2r_256.json` |
| S2 at 1,024, collection | 39 for both | | driver log, 12:59 to 13:38 on 3 December |
| S2 at 1,024, decoder-free reading | 12 | 9 | `s2r_1024.json` |
| S2 at 1,024, the decoder's reading | 28 | 20 | `s2r_1024.json` |
| S3, collection | 81 | 61 | run metadata |
| S3b, collection | 22 | 19 | run metadata |
| S3b, reading | 10 | 12 | `s3b_256.json` |
| S4, collection | 281 | 43 | run metadata. Qwen's holds 203 minutes off mains, 17:38 to 21:01, which leaves about 78 of running, derived |
| S4, reading | 34 | 25 | `s4_256.json` |
| S4, both separators | 11 | 8 | run metadata |
| S5, collection | 55 | 39 | run metadata and log. Qwen's is 21 before a hold off mains and 34 after, summed, derived |
| S5, check | 0.6 | 0.5 | `s5_256.json` |
| S5, the hand check of the scoring | 0.6 | 0.3 | `s5_inspect_256_qwen2.5-3b.json` and `s5_inspect_256_gemma-2-2b.json` |
| S6, reference and pushes | 104 | 34 | run metadata. Gemma's 34 follow a restart at episode 55, and its first part, 18:27 to 19:09 by the driver log, was not clocked |
| S6, slow push | not run | 33 | run metadata |
| S7, collection | 12 | 9 | run metadata |
| S7, reading | 1 | 1 | `s7_256.json` |
| S7's push, collection | 18 | 14 | run metadata |
| S8, collection | 9 | 7 | run metadata |
| S8, reading | 11 | 8 | `s8_256.json` |

Memory. S2 has its own measured figures: its collections wrote the driver's memory into their run
metadata, read once at the end of each collection and not a peak, 6.71 GiB for Qwen and 5.29 for
Gemma at 256, and 6.74 and 6.26 at 1,024 (`s2_memory.json`). Every other reading takes the builder
check's figures, 6.7 GiB for Qwen and 5.3 for Gemma at a gap of 256 (`checks.md`), and these are the
builder check's, not measured per reading (D-315, D-316). Every reading other than S2's run at 1,024
ran at 256. Gemma's 6.26 GiB at 1,024 is above the builder check's 5.4 GiB there, so the builder
figures are not upper limits.

## Records

All under `reports/lm/smoke/`: `s1.json`, `s1_episodes.jsonl.gz`, `s1_errors.json` and
`s1_d295.json` for S1, `s2r_256.json`, `s2r_1024.json` and `s2_memory.json` for S2, `s3_256.json.gz` and
`s3b_256.json` for S3, `s4_256.json`, `s5_256.json` with `s5_inspect_256_qwen2.5-3b.json`,
`s5_inspect_256_gemma-2-2b.json`, their printouts and `s5_order_256.json` for S5, `s6_256.json.gz`,
`s7_256.json`, `s7_push_256.json` and `s8_256.json`. The
instrument's records are `checks.json`, `gate3.json` and `audit.md`. The figures are drawn by
`scripts/lm/smoke_figures.py` from these records only.
