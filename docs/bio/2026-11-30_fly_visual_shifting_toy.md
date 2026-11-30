# Kim 2017's visual shifting, the toy before the preregistration: its design

Read by Aarushi on 30 November 2026 under her section 6 ruling on the engine fly v1 brief, her
rulings written in below, and run the same day. No visual-shifting file has been opened, and none is opened until her "score": the
score set is the twenty files at the hashes in `reports/bio/fly_unread_subsets.md`. The pass rules
below are fixed before the grid runs, so that a claim the toy cannot power is reported as not
registrable and not loosened.

## The claim, as she set it

The compass landscape set on the light pushes, with the scene's pull of 0.69 from D-266's flies,
predicts the share of the bar's jump the compass has followed at fixed times after it, by jump size
from 60° to 150°, and its time course. The rival is the flat ring with the same scene pull and no
landscape. The basin form and the sine form are both run, since this is the test that can tell them
apart.

## Where the design comes from, with no score file read

- The published protocol, the supplementary materials of Kim, Rouault, Druckmann and Jayaraman 2017,
  "Visual stimuli for closed-loop flying experiments": "In each trial, a bar (condition 1) was
  presented in closed-loop for 5 s, before its position was suddenly changed by either -150o,
  -120o, -90o, -60o, 60o, 90o, 120o, or 150o. Closed-loop control of the bar position was then
  enabled for another 5 s (for a total of 10 s for each trial). The eight jump conditions were
  randomly permutated for each repeat, with a total of 8 repeats per fly. Condition 3 (darkness)
  was inserted after every 4 jumping conditions. In total, there were 80 trials for each of 10
  flies." The bar is 15° wide on a 330° arena, the closed-loop gain 7.63° per s for each degree of
  the wing-beat difference, and the volumes 6 planes and a fly-back frame at 7.8 Hz.
- The inventory, D-273 step 3: 10 sessions of the line ss96xop6f, 84 trials and about 51,000 frames
  of 0.018 s each, so a volume of 0.126 s. The inventory's 84 trials are 4 more than the paper's 80,
  and the twins use the paper's 64 jumps a fly.
- The authors' code, `da_02_jump_vs_flow.m` and `jump_vs_flow.m`, read as code.

A disclosure. The paper's figure 4, A to C, reports these sessions: the bump flowed at shorter shifts
and jumped at longer ones, the jump probability rising with distance, by the authors' rule of
continuity within 45° over 4 time points through the 2.5 s after the jump. I have read that text and
caption while finding the protocol, and not the figure's values. The engine has one bump that moves
continuously, so it has no jump, and at the larger sizes the real bump may reach its new place
sooner than the engine's pull predicts in the first second.

## The twins

- 10 flies, each with 64 jumps, 16 at each absolute size with the two signs balanced. Each jump
  starts from the compass at rest with the bar, and is read from 1 s before it to 5 s after.
- The engine's fly slot with the scene, in open loop at a fixed heading. The share is read on the
  compass's offset to the bar, and in closed loop the turning moves the compass, its place c and the
  bar together when the turning gain is 1 (its row), so the offset, and the share, do not depend on
  the comparator or on K. Open loop gives the same offsets at less cost.
- Read: a volume of 0.126 s, and the read error and the compass's sigma of D-273's visual-environment
  dark trials, the same line, rig and volume, read on raw F: √R 1.8° and sigma 12.0° per √s. The
  unreadable share is not recorded for those sessions, so the twins take 0.60, the median of the four
  protocols D-273 recorded, with 0.78, the largest, as the worst case. As a sensitivity, √R 7.5°,
  bump shifting's.
- The scene's pull per fly carries the spread between flies that D-267 measured: each twin fly draws
  one of the 9 EPG flies' median movements on 90° jumps, -0.6° to 106.6°, and takes the pull that
  gives that movement in the engine under the truth's landscape. A movement beyond the engine's
  reach, fly 5's 106.6° on a 90° jump, takes the largest pull searched.
- Three truths: the basin kept in the engine (w_c 150°, k_c 0.156 per s), the sine form of the
  sensitivity row (k_c 0.219 per s), and the flat ring (no landscape).

## The reading, as the score would read it

Per jump, the offset is the compass's read less the bar's angle at each readable volume. The offset
before is the circular mean over the 1 s before the jump. The share at a time t after it is 1 plus
the wrapped change of the offset from before, the offset at t being the circular mean over the
readable volumes within 0.25 s of t, divided by the jump. The times are 0.5, 1, 2 and 4 s, and the
time course is read at every volume to 5 s. Per fly, the mean share at each absolute size and time,
the two signs pooled. Per cell, the mean over flies with its 95% interval over resampled flies.

## The pass rules, proposed

Each truth's prediction in each cell is the engine's mean at the twins' design from 20,000 runs.
The distance of the data from a prediction is the sum over the rule's cells of the squared
difference over the cell's standard error from the resampled flies.

1. The landscape against the flat ring. It passes when the distance from the basin's prediction is
   below the flat ring's, and below the 95th percentile of its own distance on datasets drawn under
   the basin, which the toy sets and the preregistration fixes. The rule's cells are the four sizes
   at 2 s and 4 s, where flows and jumps have both settled, with 0.5 s and 1 s predicted and reported
   beside it (question 3).
2. The form, basin against sine: the form whose prediction is nearer by the same distance.

Power: claim 1 must pass on at least 80% of 1,000 datasets drawn under the basin and on at most 5%
of 1,000 drawn under the flat ring, with its rate under the sine reported. Claim 2 must pick the
form that drew the data on at least 80% of datasets under each form. A claim that falls short is
not registrable at the subset's size.

## The cost

A dataset is 640 jumps over 6 s at the engine's 1 ms step. Run 50 datasets at a time, 1,000
datasets under each of the three truths, with the per-fly pulls and the predictions, the grid is an
estimated 20 to 25 minutes, under caffeinate on battery.

## Questions for her reading

1. "The same scene pull" for the rival and the sine: the same 0.69 share of D-266's 90° jumps, each
   truth's pull solved to it under its own landscape, as proposed, or the same rate, 0.935 per s?
   The other is run beside as a sensitivity either way.
2. Carry D-267's spread of the pull between flies into the twins, as proposed, or one pull for every
   fly? Without the spread the power is overstated.
3. The early cells: keep 0.5 s and 1 s out of the pass rule because of the published jumps, as
   proposed, or in it as she set the claim, at the risk of a miss the engine's single bump cannot
   avoid?
4. The unreadable share: 0.60 with 0.78 as the worst case, as proposed?
5. The pass rules as written, the goodness of fit and the comparison together for claim 1?

## Her rulings at the reading, 30 November 2026

1. Each truth's scene pull is solved so that it reproduces 0.69 on D-266's 90° jumps at D-266's
   read time. The measured quantity is the share, not the rate, and the test is then about jump
   size and time course beyond that.
2. D-267's spread of the pull between flies is carried into the twins, and power is reported at
   that spread.
3. The 0.5 s and 1 s cells stay out of the landscape's pass rule and are reported beside. The reason
   the preregistration gives is v1's scope, a single bump that flows and never jumps, a claim apart
   from the landscape's. The published figure 4 is disclosed there as read in text and caption only,
   on 30 November 2026.
4. The unreadable share 0.60, with 0.78 run as the worst case, both reported.
5. The rule stands: the basin nearer the data than the flat ring and within its own 95% distance, at
   least 80% under the basin and at most 5% under the flat ring. The sine runs as a third truth, and
   whether the basin and the sine separate is reported and is no pass condition.

## The result

The grid ran in 10 minutes, 1,000 datasets under each truth and 1,000 more under the basin to set
its 95% distance, each truth's jump trials drawn from a pool of 4,000 runs for each fly's pull and
signed jump. Each truth's pull reproduces D-266's movement, 61.6°, 63.2° and 60.4° under the basin,
the sine and the flat ring against 61.8°.

| setting | unreadable | √R | claim 1 passes under the basin | under the flat ring | under the sine | the basin nearest under the basin | the sine nearest under the sine |
|---|---|---|---|---|---|---|---|
| main | 0.60 | 1.8° | 62% | 33% | 55% | 55% | 22% |
| worst unreadable | 0.78 | 1.8° | 61% | 30% | 50% | 51% | 21% |
| read error beside | 0.60 | 7.5° | 66% | 30% | 56% | 61% | 15% |

Claim 1 is not registrable at the subset's size: it passes on 62% of datasets under the basin
against the 80% required, and on 33% under the flat ring against the 5% allowed, with the same
reading at the worst unreadable share and at the larger read error. The rule is not loosened. The
predictions at 2 s and 4 s are 0.66 and 0.73 under the basin against 0.68 and 0.80 under the flat
ring at 90°, a difference of about 0.07 at 4 s against a standard error of 0.087 for each cell over
resampled flies, which the spread of the pull between flies sets: one of D-267's nine flies follows
a jump not at all and one beyond the engine's reach. The basin and the sine do not separate, the
basin nearest on 55% of datasets under the basin and the sine on 22% under the sine. No
preregistration is drafted for claim 1. The record is
`reports/bio/fly_visual_shifting_toy/toy.json`, and figure `toy_predictions.png` shows each truth's
prediction at the four times.
