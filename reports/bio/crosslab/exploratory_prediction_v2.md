# Exploratory: the cross-lab prediction under the spec's version 2

Exploratory, not registered, and run once under version 2 of its spec ([2026-10-24_crosslab_prediction_spec.md](../../../docs/bio/2026-10-24_crosslab_prediction_spec.md)), dated 26 October and recorded as D-169, which was written after version 1's run (#185) failed its light-off control (#186). It bears on no registered outcome. No trial of the v2 held-out list was read, and no Inagaki outcome entered any input. Built by `scripts/bio/crosslab_prediction_v2_exploratory.py` at 4a8d74d from Chen's fit record of 650ea8e, in 302 s. The rivals' rows with their own g come from `scripts/bio/crosslab_rival_g_exploratory.py` at ff4c787, in 431 s (#190, D-170), and the note was rebuilt at 55057dd.

## The table

The target is Supplementary Table 2's wrong side share, 20.62% (16.38 to 24.66) at 0.3 mW and 13.82% (10.12 to 17.53) unperturbed, over its 18 sessions with a value. The light-off control comes first and is a gate: a model's light-on share is a prediction only if its light-off interval holds 13.82%. Each interval is the 95% percentile interval over 1,000 resamples of Chen's 58 sessions, and the light-on interval pairs each resample with a g refitted on a resample of Inagaki's trials, so it carries the uncertainty in g. Widths are in percentage points.

| starts | model | light off, the gate | holds the control | light on | width | reported as |
|---|---|---|---|---|---|---|
| posterior | store | 44.46% (43.66 to 45.16) | no | 45.14% (44.26 to 46.04) | 1.77 | not a prediction, the gate failed |
| posterior | single_well, store's g | 45.57% (44.87 to 46.17) | no | 46.43% (45.68 to 47.27) | 1.59 | not a prediction, the gate failed |
| posterior | cue_driven, store's g | 28.89% (26.93 to 30.70) | no | 28.39% (26.24 to 30.29) | 4.06 | not a prediction, the gate failed |
| stable points | store | 16.25% (12.23 to 19.88) | yes | 34.46% (28.44 to 40.60) | 12.17 | prediction, a miss, target below |
| stable points | single_well, store's g | 19.98% (16.48 to 23.25) | no | 40.92% (36.02 to 44.83) | 8.81 | not a prediction, the gate failed |
| stable points | cue_driven, store's g | 11.77% (8.52 to 14.84) | yes | 22.58% (18.45 to 26.42) | 7.97 | holds the target under the store's g, read with its own g below |
| stable points | single_well, own g | 19.98% (16.48 to 23.25) | no | 39.27% (34.37 to 43.53) | 9.16 | not a prediction, the gate failed |
| stable points | cue_driven, own g | 11.77% (8.52 to 14.84) | yes | 22.74% (18.92 to 26.66) | 7.74 | prediction, a hit |

The rivals' rows marked store's g take the store's starts and push, so within a variant those rows differ only in the landscape. The rows marked own g refit g with the rival's own drift, cue_driven's on each trial's instructed side, through the same filter from the same stable point states, and run the engine on the same draws, whose light-off shares they reproduce exactly.

## The push

| starts | g (per second) | 95% interval over resampled trials | log-likelihood gain over no push |
|---|---|---|---|
| posterior | 0.414 | 0.172 to 0.678 | 12.2 |
| stable points | 1.997 | 1.433 to 2.824 | 251.9 |
| stable points, single_well's own | 1.779 | 1.284 to 2.441 | 210.1 |
| stable points, cue_driven's own | 2.036 | 1.503 to 2.761 | 263.6 |

Fitted on 278 fit-half 0.3 mW trials in 18 Inagaki sessions with a sigma, 5,560 transitions under the light, on a grid of 301 values of g from 0 to 200 refined by a parabola. No fit reached the grid's bound.

## The starts

The posteriors at the light's onset hold on average 39.54% of their mass on the wrong side of -0.257, against version 1's 39.21% of single-bin starts, with a mean posterior standard deviation of 0.466 in the rescaled units. The stable point variant starts each run at -1.509 or 1.491, with a share of right sides from 42.1% to 64.3% over Chen's sessions.

## Without the ratio-flagged session, a sensitivity

Outside the gate and the hit, as D-119 reports a flagged session's figures. The ratio flag marks BAYLORGC12_2018_04_05.

| starts | model | light off | light on |
|---|---|---|---|
| posterior | store | 44.56% (43.83 to 45.27) | 45.28% (44.46 to 46.13) |
| posterior | single_well, store's g | 45.71% (45.10 to 46.30) | 46.56% (45.81 to 47.40) |
| posterior | cue_driven, store's g | 29.06% (27.19 to 30.85) | 28.60% (26.52 to 30.55) |
| stable points | store | 16.54% (12.79 to 20.27) | 34.99% (28.86 to 41.03) |
| stable points | single_well, store's g | 20.33% (17.02 to 23.68) | 41.14% (36.29 to 44.92) |
| stable points | cue_driven, store's g | 11.98% (8.79 to 15.33) | 22.97% (18.74 to 26.81) |
| stable points | single_well, own g | 20.33% (17.02 to 23.68) | 39.52% (34.94 to 43.42) |
| stable points | cue_driven, own g | 11.98% (8.79 to 15.33) | 23.14% (19.28 to 27.03) |

## Proposals, not findings

Two proposals of Aarushi's, recorded on 26 October (D-170) and not tested here.

1. The posterior starts show the plan is not in its well at Inagaki's light onset: the posteriors hold 39.54% of their mass on the wrong side of -0.257 there. That is consistent with T-T20, where Inagaki's undisturbed selectivity at the delay's start is 0.74 of its late mean and rises to it over the delay.
2. The store's miss is consistent with Chen's landscape being read at a shallower depth than Inagaki's push meets, which Finkelstein's data can test. The cue-set landscape hits this target, and in Chen's reversed-task secondary, which is descriptive, its cue-indexed version trails the lick-indexed one by 958, and the two results are set beside each other without a verdict.
