# Spec: the engine predicts Finkelstein's flip shares by onset on the score half (D-215)

A spec only, sent to Aarushi for approval before anything runs. No number in it was computed for
it. On approval it is registered as D-215, the engine's first registered cross-dataset prediction
on data never scored. Finkelstein's score half is the unread half D-199 named for registered v3
tests, and no fit has read it (D-188).

## What it predicts

On Finkelstein's score half, the share of lick-left distractor trials that end in a right lick, at
the early-delay onset and at the late-delay onset, Full and Mini pooled with each trial run under
its own pulse. The observed share counts the score half's lick-left trials at each onset with a
response and no early lick that end in a right lick, as S5's table counts them, read once through
the lock's scoring path (`finkelstein2021._unblinded_outcomes` through `lock.listed_outcomes`) after
Aarushi writes "score". Full and Mini apart, and the fall from early to late, are reported beside
it with no rule.

## The engine

| input | value | source |
|---|---|---|
| landscape | Chen's fitted store, its range -5.18 to 4.04, reflecting at the ends | `reports/bio/chen_fit/runs/chen_fit.json.gz` at 650ea8e |
| noise | Chen's: each run takes the sigma of one of Chen's 58 sessions, the same number of runs for each, as the cross-lab prediction ran one engine per Chen session | the same record, D-169 |
| gain | the input channel's schedule as the toy located it: linear through the delay, end to start 1/10, mean 1, read at each pulse's middle | D-185, D-179's gate form |
| push | a constant force F on a Full pulse over its 0.4 s, a Mini pulse at its session's measured share of a Full one, F set below | D-206's rule, D-189 |
| starts | 200 per trial, drawn from the filter's posterior at the pulse's onset, the filter under Chen's store with the Finkelstein session's own read sigma over the delay's 50 ms bins, the first conditioned on, reading positions and no outcome | decision 13 of the Finkelstein draft, D-169, D-188 |
| run | Euler at 1 ms from the onset to the go cue plus the session's median first-lick latency on its plain trials | D-174 |
| side | right of the store's unstable point at -0.257 is a right lick, the third well at 3.51 included | the cross-lab spec's rulings |

## The push, under D-206's rule

On the fit half, positions only. Each fit-half distractor trial's decoded position in the bin
100 ms after its pulse ends, against the mean of the plain drift trials of the same instructed side
in the same bin, pooled over sessions by onset, pulse and instructed side, eight displacements. F
is the one constant force on a Full pulse, its sign free, whose engine displacement fits those
eight by least squares, the engine run from the same trials' posterior starts at onset with and
without the pulse under the same noise draws. Its uncertainty is carried into the prediction's
interval by refitting F on resamples of the fit-half trials, as D-169 carried g's.

## The order, and what each step reads

1. On approval, D-215 is recorded with this spec's commit.
2. The fit half, positions only: the eight displacements and F.
3. The width condition, on the toy (D-201). The Finkelstein toy twins' gate truth on Chen's store
   (D-185), its push set to the real F, run through every step below at this dataset's size, each
   twin's score half its target with its outcomes known. W, at each onset, is twice the distance
   between this engine's predicted share and the same engine's with the gain held at its mean,
   neither, so that an interval narrower than W about the prediction excludes neither's. The toy
   also shows whether the gate holds on the twins and whether the twins' observed shares fall
   inside their intervals. W is written into the table before step 5.
4. The light-off gate, first and a gate (D-169, D-200). On the plain lick-left drift trials, whose
   outcomes are not locked (D-188, D-194), starts at each onset's time, the engine run with no
   pulse. Each correct drift trial is weighted as D-213 weighted it, since the decode trains on
   half the plain correct trials. The predicted right-lick share at each onset's time must hold the
   plain lick-left trials' observed share, among those with a response and no early lick, inside
   its 95% interval. If either fails, the row is reported as not a prediction, with the reason, and
   step 5 does not run.
5. The score half, positions only: the spikes of its lick-left distractor trials left by the
   draft's section 4, which applies no outcome rule to a distractor trial, decoded and filtered for
   the starts, and the prediction with its interval. Written into the table and committed, its
   commit in the ledger. No outcome field is read.
6. On "score": the outcomes read once, the observed shares, and hit or miss into the table.

## The interval, and hit or miss

The prediction's interval is the 95% percentile interval over 1,000 joint resamples, of
Finkelstein's score-half sessions, which carry the starts, of Chen's sessions, which carry the
noise, and of the fit-half trials F is refitted on.

A hit when, at both onsets, the observed share lies inside the prediction's interval and the
interval is narrower than W. A miss when an observed share lies outside its interval, its side
named. An observed share inside an interval wider than W is reported as inside but too wide to
count, and is not a hit (D-201).

## Limits

- Chen's store is in Chen's coordinate and the starts and push in Finkelstein's, joined only by the
  rescaling, where training trials end at -1 and +1 (T-T30).
- The coordinate reads the plan weakly on Finkelstein, 57.2% of plain errors on the lick's side
  against 84.5% of correct trials (D-196), and both the starts and the displacement are read
  through it.
- The engine runs every listed trial, and the observed share counts those with a response and no
  early lick, so the prediction assumes neither depends on where the ball is.
- Chen's noise on Finkelstein's trials departs from D-184's convention that each dataset's read
  sigma is its model's sigma. Finkelstein's own sigma enters only the filter that draws the starts.
- The gain schedule was located on the toy to give S5's fall (`docs/bio/engine_predictions.md`,
  row 3), and S5 is in the fit half by rule (D-172).
- A Mini pulse's share of a Full one is set by measured power, an assumption (T-F03).

## What to expect, stated before approval

At the push Finkelstein's fit half gave the gate form, 0.0341 times the cue, the toy's gate truth
falls 0.6 points, 18.5% to 17.9% (D-190). If D-206's rule gives a push of that order, the engine
will predict almost no fall, against the published pattern and S5's 24 points, and W will be small.

Posterior starts held 37% to 42% of their mass on the wrong side at the delay's start on Chen and
Inagaki (`reports/bio/engine/production.md`), and the cross-lab gate failed under posterior starts
(row 2 of the table). Finkelstein's coordinate is weaker than either, so the gate in step 4 may
fail, and the row would then read not a prediction.

## Compute

About 1 to 2 hours on three workers under caffeinate, on battery as the standing rule allows. Step
2 decodes the 49 sessions' plain and fit-half distractor trials and fits F on a grid, about 20
minutes. Step 3 builds and decodes the toy twins, the least certain part, 30 to 90 minutes. Steps 4
and 5 and the resamples take about 20 minutes. A timed pilot on three sessions and three twins
runs first, and if it projects more than two hours a revised estimate comes before the full run.

## For Aarushi's ruling

1. The starts. Each score-half trial's own posterior, as D-188 set the secondary, which reads the
   score half's spikes and no outcome before scoring, or draws from the fit half's posteriors at
   the same onset, which leaves the score half unread until "score" and loses the per-trial match.
   The first is the spec as written.
2. The noise. Chen's sessions' sigma, as the brief states and the spec is written, or each
   Finkelstein session's own read sigma, as D-184 sets for every dataset.
3. The width condition. W as step 3 defines it, twice the gate engine's distance from neither's on
   the toy at this dataset's size and push, or another definition.
