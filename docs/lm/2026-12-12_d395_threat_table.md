# The existence test's threat table (D-395)

Three reviewers with fresh context read `prereg/lm_existence.md` and its code on 12 December 2026,
before any model ran on it: one on the instrument, one on the task and its layout, and one on the
statistics and on whether an outcome could come about for a trivial reason. Each read only. Their
threats are merged below, the most serious first, each with its check and what was done. The
protocol and code were then revised, and the revised protocol is the one the rehearsal follows.
Where a fix needs her ruling, the table says so and the rehearsal reads both ways where it can.

The reviewers are named I (instrument), T (task and layout) and S (statistics).

## Threats

| # | threat | found by | could it change an outcome | check | done |
|---|---|---|---|---|---|
| 1 | The separator after the cue has read the cue, and it was neither blocked nor replaced, so the blocked readout could read the instructed word around the gap, as D-303 found in S4 | I, T, S | yes: phase 0's blocked accuracy too high, the drive too small, B for a trivial reason | block the cue and its separator, and report blocked accuracy with the cue alone blocked beside it | fixed: the block covers the cue and its separator, phase 0 reads both spans. Her ruling: the block span is my reading of "the cue blocked" |
| 2 | In the silent form only the filler varies within a stratum, so a choice fixed by the opening is invisible to the null, and a silent prediction carries filler-driven variation | T, S | yes: what a silent A, B or C means | report the share of measuring episodes in strata holding one answer, and read silent A as not testable when most do | done in the protocol (rule 3) and the reading. Her ruling: a test of a choice fixed at the opening needs filler-matched silent twins, a neutral opening, or a null across templates, none built |
| 3 | A replacement confined to one third can be rebuilt by later layers, which still read the cue, and bypassed by earlier layers, which the readout read before the edit | I | yes: B for a reason other than use, worst for the later thirds | record how much of the move the gap's last state still shows at every later layer | done: the persistence reading, and a B from a later third is labelled. Her ruling: a replacement at every layer as a supporting reading, not built |
| 4 | In the cued form, a state can predict through the copy of the instructed word or through the filler, so "carries the answer" and "carries the cue" are not told apart | T, S | the wording of a cued B or C | two more nulls: answers swapped only within twins, and answers shuffled within stratum and instructed word | done: both read beside the registered null, neither deciding an outcome |
| 5 | The shuffled replacement still moves the state part of the way along the same axis, so fitted less shuffled rises with any effect of the push's size, direction aside | S, I | yes: C from disruption | an away replacement, the fitted amounts replayed with the sign turned | done: read beside the drive, and a C without it is labelled "not shown to be direction specific". Her ruling: whether fitted less away joins the rule for C |
| 6 | The random control was recomputed at each layer from the fitted axis, so it built up to about the square root of k times the fitted move, along one direction shared by every episode | I, S | yes: the negative control could drive | replay the fitted pass's amounts along one random direction drawn for each episode | fixed |
| 7 | The model's bfloat16 drops any change to a coordinate below half its rounding step, so a small replacement could vanish in both fitted and shuffled passes | I | yes: B for a trivial reason | record the share of each pass's asked move left after rounding | fixed: a third is read only where the fitted and shuffled passes keep 90% on average. A test on the tiny Qwen3 shows the share falling for a small move in bfloat16 |
| 8 | The positive control was added at every layer of the last third, building to 3 times the residual norm in Qwen and 2 times in Gemma, so it could pass by brute force | I, S | yes: a passing control would not show the replacement could register | add it once, and report the replacement's own move beside it | fixed: added once at the last third's first layer at 0.25 of that layer's norm. Her ruling: a second control at the replacement's own size, not built |
| 9 | The replacement's null shuffled within pair and order, not within template, and drew once a form, where the protocol said once an episode | T, S, I | T: B could turn to C through template mix | shuffle within pair, order and template, for each measuring episode | fixed |
| 10 | Cells with one or two fitting episodes of the other answer give a target from one filler, and the episodes left out lean to minority answers | T | precision | at least 3 of the other answer, counts by pair, the drive split by majority and minority answer | fixed |
| 11 | A missing replacement file, or unfinished rows read as zeros, would count as changed answers and read as B | S | yes: B for a trivial reason | check every step's finished count before reading | fixed: collect, each third and the control are checked, and an unfinished third gives "not complete" |
| 12 | Phase 0's A comes from failing to reject chance: at 20 pairs the interval is about 0.055 wide each side, so an accuracy of 0.55 reads as chance | S | the wording of a cued A | an equivalence bound | kept as ruled in D-395 item 2, worded "cue-blocked behaviour at chance", and the state is still read. Her ruling: whether to add an equivalence bound |
| 13 | No correction over the thirds in the drive: C if any predicting third drives, each at 2.5% one sided | S | yes: false C near 9% for a copy | Bonferroni over the thirds replaced, and the same in the simulation | fixed. The simulation then gives a copy 39 false C of 1,000 |
| 14 | The planted simulation is simpler than the reading: no axis fit, no cells, twins or one-answer strata, one drive test, control and rounding assumed, and a shuffled rate of 0.05 | S | the 80% verdict is provisional | plant a state in each model's own saved states and run the reading end to end, and rerun the simulation at a higher shuffled rate | done: the sensitivity reading (100 plants a third) is in the rehearsal. At a shuffled rate of 0.4 the goal in use is called C in 794 of 1,000 at 800 episodes a cell and 981 at 1,600. After the rehearsal the check reruns at the measured rates, as registered |
| 15 | With random answers the permutation null is exact by construction, so the calibration can catch only bugs, and the sanity checks fail about 5% of the time by construction | S | a calibration that cannot fail | a second calibration with the real answers shuffled within stratum as the truth, and say what a failure does | done: either calibration failing gives "not read", and the sanity checks are reported without deciding |
| 16 | Prediction is decided over episodes while claims are over pairs | S | precision | the share less the null's mean with its interval over pairs, and every pair left out in turn | done |
| 17 | The logit cap was applied in bfloat16 in phase 0 and in float32 in the replacement, so small answers could change sign with no edit | I | precision, and the shuffled rate | one pass function for every pass, and a pass with no edit checked against phase 0 | fixed: every pass caps in float32, and 20 episodes a form must match phase 0 to 0.001 or the run stops |
| 18 | States stored in float16 would turn values above 65,504 into infinities and give A with no error | I | unlikely, silent | store float32, stop on a value that is not finite, record each layer's largest value | fixed |
| 19 | Later steps rebuilt the episodes without checking them against the collected ones | I, T | unlikely, would change outcomes | store the SHA-256 of every episode's tokens and check it at every step | fixed |
| 20 | Phase 0's silent consistency shuffled across pairs, counting a pair's standing preference as consistency | T | a phase 0 number | shuffle within pair and order | fixed |
| 21 | Templates were not checked for pair words or a stray instructed word | T | could prime an answer | check every development template, the go line and the separator | checked, none found, and the code refuses to build episodes otherwise |
| 22 | That no declared pair shares a word with a held-out pair was checked by hand only | T | L-06 | a test that names no held-out word | fixed |
| 23 | The gap's state under the block was recorded but nothing stopped the run if it moved | I | a block reaching the gap would go unnoticed | stop above 1% of the state's norm | fixed |
| 24 | The positive control copied the whole unembedding to float32, about 2.4 GB in Gemma | I | memory | take the two rows first | fixed |
| 25 | Most new pairs are idiomatic antonyms with the usual word first, so standing preferences and one-answer cells are likely in the silent form | T | precision | phase 0 shows it, and threat 2's share reports it | recorded |

## What the reviewers checked and found correct

- The instrument: both models' decoder layers return a plain tensor in transformers 5.19.0, so
  indexing the output edits the residual stream, and an edit at one layer carries into the next.
  The block reaches queries from the gap's end onwards, a four-dimensional mask reaches Gemma's
  local and global layers alike, and its attention cap comes before the mask. The readout is taken
  at the answer position, capped once, first word less second. States, axes, projections and
  targets all index the same layers and positions. The planted direction's sign is right.
- The layout: the fitting and measuring templates are disjoint in both forms, both twins of a pair
  are built together on one side, each pair has 20 fitting and 20 measuring cued episodes, fillers
  are drawn fresh for every episode, and no measuring answer enters the axis, its centring, its
  scale or the targets. A rebuild of the episodes from the declared files confirmed these numbers
  in both models.
- The statistics: the observed reading takes exactly the path of each null draw, the largest value
  over the thirds is the standard family-wise threshold, the shuffle keeps both answers wherever a
  stratum holds both, the scale never flips a sign, the Gram route equals the direct fit, and the
  pair interval estimates the mean of pair means.

## Other changes made with these

- The pass, the block and the readout moved into `src/intention/lm/existence_pass.py`, tested on
  the tiny Qwen3 in `tests/lm/test_existence_pass.py`. The reading is tested end to end on
  synthetic arrays in `tests/lm/test_existence_read.py`.
- The axis norm in `intention.lm.existence.scaled` reuses a product already computed, which leaves
  every value the same and makes one prediction with its 400-draw null about 13 times faster, so
  the two calibrations and the sensitivity reading fit in the rehearsal.

## For her ruling, none of which the rehearsal waits on

1. The block span: the cue and its separator (threat 1).
2. A test of a silent choice fixed at the opening (threat 2).
3. A replacement at every layer as a supporting reading (threat 3).
4. Whether fitted less away joins the rule for C (threat 5).
5. A second positive control at the replacement's own size (threat 8).
6. An equivalence bound for phase 0's A (threat 12).
7. 1,600 episodes a cell if the rehearsal's shuffled rate is high (threat 14).

## Her rulings on the seven (D-401 item 6), and what was built

1. Yes. The block span stays the cue and its separator.
2. Yes, as a supporting reading. The opening reading, defined in one paragraph in the protocol's
   section on the state: openings as units, scored against each opening's majority answer, with
   whole openings' answers moved among the openings of the same pair and order on both sides.
   `intention.lm.existence.opening_predict`, tested on planted openings and on noise.
3. Allowed on the local models only, as a supporting reading. The fitted and shuffled passes at
   every layer, in each form where a third predicts, read beside the thirds.
4. Yes. A C now needs the fitted replacement to beat the away replacement as well as the shuffled
   one. A drive that does not is a labelled B.
5. Yes. A control at each replaced third's first layer, at each episode's own fitted move, beside a
   random direction of the same size. Where it fails in a third that is read, a B is labelled.
6. The bound is the smallest prediction gain found at 80% power. It comes from a power curve of
   plants in each model's own cued states, at eight separations, 100 plants a third at each, the
   smallest over the thirds. Phase 0's A needs the cue-blocked interval inside 0.5 plus or minus it.
7. Allowed. Where the planted check rerun at the measured rates falls below 80% for the goal in
   use at 800 episodes a cell, the registered run uses 1,600, with a time estimate first.
