# The engine's predictions

Every prediction the engine has made on data it was not built from, one row each: what was
predicted, from which parts and which dataset, the target and its source, the result with
intervals, hit or miss, and the reason for a miss. The engine is judged by these rows (D-212). Each
row names the rule it was read by. The exploratory rows were read by the rule their own spec or
note set, and D-201's width condition applies to registered rows only.

| # | predicted | from | target and source | result | hit or miss | reason, or note |
|---|---|---|---|---|---|---|
| 1 | the rise of the undisturbed error rate with delay, within session | the engine, Chen's store at each Chen session's sigma in turn, read at the ridge at each delay (D-221) | Inagaki 2019's 34 random-delay sessions, thirteen delays from 0.3 to 5.0 s, `reports/bio/exploratory_delay_errors.md` (D-197, D-198) | predicted 5.46 points per second (4.56 to 6.30 over resamples of Chen's sessions), observed 1.83 (0.88 to 2.75) within session | a miss, the prediction above | Exploratory, relabelled by D-221 by the computation the engine runs (`reports/bio/engine/row1_reconcile.md`). From the mean lifetime, 27.7 s, the same slope is 2.38 (1.85 to 3.31), which lay inside the observed interval and was recorded as a hit (D-198), and from each session's lifetime pooled as the engine pools them 6.90 (5.39 to 8.61). The mean lifetime understates the pooled error rate, since the fast sessions' lifetimes have a harmonic mean of 6.5 s, and the engine sits below the per-session lifetimes because a ball that crossed can come back. The level is offset too, 16.8% at 0.3 s against 3.8% from the engine. By D-253 the delay curve is a calibration and not a prediction, since the behavioural sigma the engine now runs at is set from it (D-247) |
| 2 | the wrong side share under bilateral silencing at 0.3 mW | Chen's store and sigma (650ea8e) with a push g fitted on Inagaki's fit-half positions, Chen 2021 and Inagaki 2019 | Inagaki 2019 Supplementary Table 2, 20.62% (16.38 to 24.66) at 0.3 mW, 13.82% unperturbed, `reports/bio/crosslab/exploratory_prediction_v2.md` (D-169) | posterior starts: light off 44.46% (43.66 to 45.16) against 13.82%, the gate failed. Stable point starts: light off 16.25% (12.23 to 19.88), the gate held, light on 34.46% (28.44 to 40.60) | posterior starts: not a prediction. Stable point starts: a miss, the target below | Exploratory, read by its spec's rule, the target inside the store's interval. Recorded with the spec: Chen's landscape is in Chen's coordinate and the starts and push in Inagaki's, joined only by the rescaling (T-T30), and the decoder reads the silenced cells, so g may overstate the push. Proposed here and not recorded with the result: the store's wells are shallow where the plan sits, depth 0.325 and 0.600 (`docs/bio/engine_parameters.md`), so a push carries more runs over the hill. Beside it, cue_driven under stable point starts held the gate, 11.77%, and hit, 22.58% (18.45 to 26.42), and single_well failed the gate |
| 3 | the early-over-late fall of the flip share under a distractor | Chen's store with an input gain falling to 1/10 through the delay at 1 times the cue, on the Finkelstein toy twins | S5's 24-point fall, 64% to 40% (`docs/bio/scouting_finkelstein2021.md`) | 22.8 points, 66.5% to 43.7% (`reports/toy/toy_finkelstein_store_sweep.md`, D-185) | reproduced on the toy, not a held-out prediction | The gain ratio and push were chosen from a sweep to give a fall of S5's order, and S5 is one fit-half session. At the push Finkelstein's own fit half gave the gate form, 0.0341 times the cue, the same truth falls 0.6 points, 18.5% to 17.9% (D-190) |
| 4 | the undisturbed error rate | Chen's lifetime and each session's sigma, Chen 2021 (#182, #183) | Chen 2021's 13,846 undisturbed trials in 58 sessions, `reports/bio/chen_fit/exploratory_undisturbed_error.md` | predicted 14.82% (10.95 to 19.41) from the lifetime and 14.80% (11.20 to 18.56) from sigma, observed 17.79% (15.97 to 19.73) | hit pooled: the observed share inside the predicted interval, the difference 2.97 points (-1.04 to 6.71). Not per session | Exploratory. The outcomes were not used in the fit, which read positions only. Per session the predicted share runs from 0.20% to 64.41% with a rank correlation of 0.39 with the observed, following each session's sigma (T-T21) |
| 5 | Finkelstein's early-delay and late-delay flip shares on the score half | Chen's store for the landscape's shape, each Finkelstein session's own read sigma, the input channel's gain falling to 1/10 (D-185), and a push per pulse from Finkelstein's fit-half displacement under D-206's rule, F = -0.681 per second (-0.917 to -0.465) | Finkelstein 2021's score half, which no fit has touched, `reports/bio/d215/prediction.md` (D-215) | the light-off gate on 1,727 plain lick-left trials in 49 sessions: predicted 33.4% (27.8 to 39.2) from starts at the early onset's time and 28.2% (23.2 to 33.5) at the late, against the mice's 15.7%. W on the toy twins, 1.4 points early and 1.2 late, against intervals about 10 points wide | not a prediction: the gate failed | Registered. The gate failed at both onsets, the engine ending about twice the mice's share of plain lick-left runs on the right with no pulse, so the score half was not decoded and its outcomes were not read. On the toy twins at this size and push the same gate held, 21.9% observed inside 18.5% (13.6 to 24.1), so the failure sits in the real starts, read through a coordinate that holds the plan weakly on Finkelstein, 57.2% of plain errors on the lick's side against 84.5% of correct trials (D-196), as the cross-lab gate failed under posterior starts (row 2). The fit half's displacement pulls both sides toward the middle, which one signed force cannot fit, and F came out toward the left lick, against the push toward the lick-right well that D-189 states for the Finkelstein forms. Had the gate held, W of about 1 point against 10-point intervals would have left any observed share inside its interval too wide to count (D-201) |

## The engine at the behavioural sigma with the measured lapses (D-253)

The engine changed in two parameters, every session's read sigma times 0.453 (D-247) and the
comparator's measured lapses, 0.122 and 0.127 on Chen and 0.124 and 0.109 on Inagaki (D-214), with
Finkelstein borrowing Chen's, so no hit below is credited to sigma alone. Each row is read by its
own recorded rule, before at the read sigma with no lapse and after, with the same random numbers,
and every before reproduces its record (`reports/bio/engine/behavioural_sigma_d253.md`).

| # | before | after | before read | after read |
|---|---|---|---|---|
| 1 | a calibration from D-253 on, not run | | | |
| 2, posterior starts | light off 44.46% (43.66 to 45.16), light on 45.14% | light off 43.43% (42.96 to 43.88), light on 43.93% | not a prediction, the gate failed | not a prediction, the gate failed |
| 2, stable point starts | light off 16.25% (12.23 to 19.88), light on 34.46% (28.44 to 40.60) | light off 14.87% (13.46 to 16.30), light on 28.61% (22.25 to 37.04) | a miss, the target below | a miss, the target below |
| 2, the light's change, stable point starts | 18.21 points (12.68 to 24.10) | 13.74 points (7.79 to 21.88) | a miss against the mice's 6.80 (4.27 to 9.37) | a miss, the mice's change below |
| 4 | 14.80% (11.39 to 18.57) | 15.20% (14.04 to 16.60) | a hit, the observed 17.79% inside | a miss, the observed above |
| 5, the gate | 33.42% early and 28.20% late | 31.46% (26.17 to 37.51) early and 29.22% (25.42 to 33.62) late | the gate failed against 15.69% | the gate failed |
| 000363, displacement 100 ms after light off | 5 of 6 inside the record's interval | 6 of 6 inside | | |

Row 2's targets are not independent of the sigma's calibration, which used Inagaki's undisturbed
trials. Its posterior starts carry the wrong side at the light's onset, so their light-off share
stays near 44% whatever the sigma, and the gate fails as before. Under stable point starts the gate
holds, and the light-on share and the light's change both come nearer the mice's without reaching
them. Row 4's hit is lost: with the lapses the engine's error rate rests on them and on few switches,
and its interval narrows below the mice's 17.79%. Row 5's gate fails as before, from the real
starts and not from the sigma, and the score half stays unread. 000363's intervals at 100 ms,
computed from D-206's run file, are wide. The inagaki_0.3 preset, at Inagaki's own read sigmas and
stable point starts, fails its gate before and after, 24.68% and 20.00% with no light against
13.82%.
