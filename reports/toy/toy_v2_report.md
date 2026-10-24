# The v2 toy

Nothing in this report is a result about mice. It describes a simulated brain built to Chen's measured properties and tests on it the instrument v2 will use. Nothing here is fitted on Chen.

Built by `scripts/bio/build_toy_v2_report.py` from the records of `scripts/bio/run_toy_v2.py` in `reports/toy/runs/toy_v2_*.json.gz`, run at 0ab0055, 0db0aca, 1c7ac62, 1fbb4d6, 38cfb3d, 485dfdc, 498a115, 57fa405, 5bbc876, 6299a07, 749a5c5, 78c0b2a, 98ce2d1, abf270a, d358eb4, d9105d8, e57bafd (#145, #147). The decisions are D-139 to D-156 and the ledger's entries T-T18 to T-T36, T-L28, T-I30 and T-C17.

## Three toys

The first toy is the one the brief describes: v1's landscapes, v1's cue of 1, v1's cells with 30% bump cells, and each twin's own Chen sigma (D-139). Its two_wells keeps v1's shape, and two_wells_deepening does not run, since the depth input fitted to Inagaki's undisturbed selectivity landed on no deepening, which is two_wells itself (T-T20). The monotone toy is the first with every cell sigmoid or flat, the bump share given to the sigmoids, built to test whether the decoder's coordinate folding was the cause of the instrument's false win (D-147). The realistic toy keeps v1's cells and takes the flat-bottomed, steep-walled two_wells of the brief with a cue of 5 (D-149), the shape that keeps memory and a real multi-lag sigma, giving up a rising selectivity (T-T29). Stage 4 runs on the realistic toy.

## The twins

Each toy session is a twin of one Chen session: 133 of 135, 58 of them standard-task. Each twin takes from its session's rows of the nuisance table and the audit's record the median units recording, the undisturbed trials, the silenced trials by site, scaled by the share the exclusion rules leave, the split of units between the hemispheres, sigma, R and the light's onset, time at full power and ramp (`intention.bio.toy.v2.twins`). No processed file of Chen's is read. The two sessions without a twin have no sigma, since their multi-lag slope is not positive, and would have no fit under D-123: BAYLORGC12_2018_04_03 and BAYLORGC80_2019_07_11. One is a standard-task session, so the sizes are 20, 58 and 133 twins, not 20, 59 and 135, the 20 a seeded draw of the 58. R is matched per twin by one knob on the cells, which raises every baseline rate above one and lowers every tuning depth below it, by bisection to within 10% of the twin's R.

R by percentile, Chen's sessions against the twins on two_wells, with the median ratio of reached to target R, the median training trials, Chen's being 97, and the median share of undisturbed trials correct. The other landscapes reach their targets alike.

|  | 5th | 25th | median | 75th | 95th | reached / target | training | correct, median over twins |
|---|---|---|---|---|---|---|---|---|
| Chen's sessions | 0.103 | 0.314 | 0.54 | 1.11 | 3.96 |  |  |  |
| the first toy's two_wells | 0.103 | 0.307 | 0.56 | 1.16 | 3.95 | 1.01 | 78 | 74% |
| the monotone toy's two_wells | 0.109 | 0.316 | 0.578 | 1.06 | 3.9 | 1.00 | 78 | 74% |
| the realistic toy's two_wells | 0.0963 | 0.305 | 0.553 | 1.11 | 3.92 | 0.99 | 93 | 94% |

## The pull after blur, a consistency check

For a still ball the decoded positions' variance does not change from bin to bin, so k - k_blur reduces to sigma^2 / (2 Var z) whatever the landscape, and both real datasets match that at the median, Chen 0.217 against 0.154 measured and Inagaki 0.242 against 0.246 (T-T18, D-139). The check filters no landscape. Chen's middle half is -0.106 to 0.372 per second.

| toy | landscape | k - k_blur, median | sigma^2 / (2 Var z), median | inside Chen's middle half |
|---|---|---|---|---|
| first | two_wells | 0.22 | 0.257 | yes |
| first | single_well | 0.558 | 0.709 | no |
| first | cue_driven | -0.00482 | 0.127 | yes |
| first | slope_barrier | 0.16 | 0.147 | yes |
| first | line | 0.265 | 0.323 | yes |
| realistic | two_wells | 0.0524 | 0.147 | yes |
| realistic | single_well | 0.58 | 0.676 | no |
| realistic | cue_driven | 0.0383 | 0.13 | yes |
| realistic | slope_barrier | 0.178 | 0.209 | yes |
| realistic | line | 0.252 | 0.336 | yes |

single_well's pull lies outside Chen's range on both toys (T-T24).

## The push, from what the papers report

Under A the light pushes the ball, with a strength set so that the toy's two_wells reproduces the behaviour the papers state for silenced trials, each number quoted in the ledger (D-141): Li 2016's 51.4% correct on bilateral trials and 70.3% on one-sided ones (T-L28), Chen 2021's fall from 83.9% to 77.3% on one-sided trials (T-C17), and the fall at 0.3 mW in Inagaki 2019's Supplementary Table 2, a mean of 6.80 points over its 18 sessions (T-I30). Chen states no bilateral percent and no direction of bias, and Inagaki no one-sided experiment, so nothing is filled. On bilateral trials the push is a pull toward zero, since Li reports an inconsistent bias, and on one-sided trials a force toward the lick on the silenced side, the ipsilateral bias Li reports. Where a paper states a control, the fall from it is applied to the toy's own control. The Li setting and the Chen setting differ in the one-sided force.

| toy | target | toy control | toy target | fitted | reached |
|---|---|---|---|---|---|
| first | Li bilateral | 72.5% | 51.4% | g = 6.44 | 51.4% |
| first | Li one side | 72.5% | 70.3% | f = 0.78 | 70.3% |
| first | Chen one side | 72.5% | 65.9% | f = 1.42 | 65.9% |
| first | Inagaki bilateral | 68.2% | 61.4% | g = 1.82 | 61.4% |
| realistic | Li bilateral | 82.9% | 51.4% | g = 18.58 | 51.4% |
| realistic | Li one side | 82.9% | 70.3% | f = 2.78 | 70.3% |
| realistic | Chen one side | 82.9% | 76.3% | f = 2.15 | 76.3% |
| realistic | Inagaki bilateral | 79.2% | 72.4% | g = 3.62 | 72.4% |

The realistic toy's undisturbed trials are 82.9% correct, near the mice's 83.9%, where the first toy's, with v1's shallow wells and Chen's sigma, are 72.5% (T-T21).

## Each landscape's behaviour on silenced trials

Percent correct from the side the ball ends on, pooled over the 133 twins, under each setting's push fitted on two_wells. A rival that cannot reproduce the papers' numbers is itself a result (D-142): cue_driven, whose cue holds the ball's side through the delay, stays near its control on bilateral trials on both toys, where the mice fell to chance.

| toy | setting | landscape | control | bilateral | one side | ipsilateral | contralateral |
|---|---|---|---|---|---|---|---|
| first | Li | two_wells | 72.5 | 51.4 | 70.3 | 77.6 | 63 |
| first | Li | single_well | 57.4 | 49.9 | 56.6 | 65.4 | 47.8 |
| first | Li | cue_driven | 91.8 | 91.9 | 92.2 | 92.3 | 92 |
| first | Li | slope_barrier | 68.2 | 54 | 67.2 | 73.1 | 61.3 |
| first | Li | line | 69.1 | 50.5 | 66.8 | 75.8 | 57.7 |
| first | Chen | two_wells | 72.5 | 51.4 | 65.9 | 79.6 | 52.1 |
| first | Chen | single_well | 57.4 | 49.9 | 55 | 69.1 | 40.9 |
| first | Chen | cue_driven | 91.8 | 91.9 | 92.1 | 92.4 | 91.7 |
| first | Chen | slope_barrier | 68.2 | 54 | 65 | 75.6 | 54.4 |
| first | Chen | line | 69.1 | 50.5 | 62.7 | 78.5 | 46.9 |
| realistic | Li | two_wells | 82.9 | 51.4 | 70.3 | 86.3 | 54.2 |
| realistic | Li | single_well | 63.7 | 49.6 | 55 | 74.8 | 35.1 |
| realistic | Li | cue_driven | 91.9 | 91.7 | 91.9 | 92.5 | 91.4 |
| realistic | Li | slope_barrier | 78.6 | 50.1 | 62.2 | 84.4 | 40 |
| realistic | Li | line | 74.8 | 49.8 | 56.7 | 81.6 | 31.7 |
| realistic | Chen | two_wells | 82.9 | 51.4 | 76.3 | 86.1 | 66.5 |
| realistic | Chen | single_well | 63.7 | 49.6 | 57.5 | 73.9 | 41 |
| realistic | Chen | cue_driven | 91.9 | 91.7 | 92 | 92.4 | 91.6 |
| realistic | Chen | slope_barrier | 78.6 | 50.1 | 68.4 | 84.1 | 52.6 |
| realistic | Chen | line | 74.8 | 49.8 | 62.2 | 81.1 | 43.3 |

## Recovery under Inagaki's light, A against B

On the first toy's 58 standard-task twins under Inagaki's trial, every silenced trial bilateral, A with the pull fitted to Inagaki's 0.3 mW fall and B with the ball unmoved (D-140). Recovery is timed from the end of full power to the first 50 ms bin at 80% of the undisturbed trials' value, signed as the v1 results note reads it, and by magnitude, averaged and per trial (D-141). Each cell is the mean over twins, its bootstrap standard error, and in brackets the twins that never recover. The v1 results note gives 0.199 ± 0.067 s at 0.2 mW and 0.265 ± 0.054 s at 0.3 mW on the registered fit half. B alone reproduces it on two_wells, so the recovery time is a fact about the opsin and the decoder (T-T19). Magnitude comes back within a bin or two on every landscape and under B, since the decode under suppression throws positions away from zero, so it is uninformative (T-T23).

| landscape | variant | signed (s) | magnitude, averaged (s) | magnitude, per trial (s) |
|---|---|---|---|---|
| two_wells | A | 0.330 ± 0.034 (11) | 0.047 ± 0.008 (0) | 0.040 ± 0.004 (0) |
| two_wells | B | 0.196 ± 0.019 (0) | 0.041 ± 0.006 (0) | 0.038 ± 0.004 (0) |
| single_well | A | 0.468 ± 0.044 (6) | 0.033 ± 0.005 (0) | 0.029 ± 0.003 (0) |
| single_well | B | 0.171 ± 0.021 (1) | 0.032 ± 0.004 (0) | 0.028 ± 0.002 (0) |
| cue_driven | A | 0.314 ± 0.013 (0) | 0.090 ± 0.014 (0) | 0.057 ± 0.006 (0) |
| cue_driven | B | 0.248 ± 0.010 (0) | 0.070 ± 0.011 (0) | 0.054 ± 0.006 (0) |
| slope_barrier | A | 0.263 ± 0.021 (2) | 0.120 ± 0.019 (0) | 0.053 ± 0.007 (0) |
| slope_barrier | B | 0.151 ± 0.011 (1) | 0.078 ± 0.012 (0) | 0.051 ± 0.006 (0) |
| line | A | 0.435 ± 0.053 (14) | 0.061 ± 0.017 (0) | 0.036 ± 0.004 (0) |
| line | B | 0.183 ± 0.018 (1) | 0.036 ± 0.005 (0) | 0.035 ± 0.004 (0) |

v1's push of g = 4.7 on every site, re-read per trial on two_wells under Chen's light. A ball carried to the ridge falls into one well or the other, so signed selectivity often never returns while trials come back by magnitude.

| variant | signed (s) | magnitude, averaged (s) | magnitude, per trial (s) | balls ending on the wrong side |
|---|---|---|---|---|
| A | 0.339 ± 0.051 (27) | 0.201 ± 0.032 (0) | 0.103 ± 0.010 (0) | 47% |
| B | 0.110 ± 0.008 (2) | 0.070 ± 0.003 (0) | 0.074 ± 0.003 (0) | 30% |

## The realistic toy's two_wells

A realistic two_wells should give, under Inagaki's trial on the standard-task twins with their Chen sigmas, a rising undisturbed selectivity like Inagaki's, kept memory, at least 78.6% correct, Inagaki's 87.0% less one s.d., and a real multi-lag sigma, the ball's within 0.75 to 1.25 of the twin's (D-146). With each twin's Chen sigma, v1's quartic wells lose memory and their selectivity falls through the delay. Deep quartic wells keep memory but are so stiff that the ball's motion decorrelates within one bin. None of 192 flat-bottomed, steep-walled shapes gives all three, and no shape tried rises (T-T27 to T-T29). The toy gives up the rise (D-149).

| shape | cue | selectivity error | correct | sigma ratio |
|---|---|---|---|---|
| v1 two_wells | 1 | 7.38 | 68.2% | 0.831 |
| best shape, quartic | 0.3 | 0.84 | 55.0% | 0.23 |
| shape and memory, quartic | 5 | 0.791 | 85.9% | 0.107 |
| flat, memory and sigma, the v2 toy's two_wells | 5 | 8.64 | 79.2% | 0.748 |
| flat, selectivity and sigma | 2 | 6.89 | 74.5% | 0.755 |
| flat, least selectivity error | 5 | 5.49 | 72.2% | 0.416 |

## The instrument, as it changed

The instrument of D-132 fitted one spline drift across sessions on the decoded positions' pairs and scored it against single_well's -k z and cue_driven's -k (z - c side). On the first toy it beat single_well on single_well's own data and under B at every w, while on the true positions of the same twins it did not (T-T22). Entering twins from the sharpest R up did not remove it, nor did giving every model each session's blur pull.

The store over single_well, Li setting, w = 0.3, standard-task twins:

| landscape | positions | store over single_well |
|---|---|---|
| two_wells | decoded, A | 1768.7 (1172.3 to 2549.3) |
| two_wells | decoded, A, blur given to every model | 882.5 (588.8 to 1213.5) |
| two_wells | true, A | 393.4 (296.7 to 535.2) |
| two_wells | decoded, B | 2082.4 (1403.3 to 2977.0) |
| two_wells | decoded, B, blur given to every model | 1080.8 (713.1 to 1510.9) |
| two_wells | true, B | 363.3 (286.0 to 465.6) |
| single_well | decoded, A | 779.2 (530.5 to 1073.9) |
| single_well | decoded, A, blur given to every model | 238.7 (157.0 to 321.6) |
| single_well | true, A | 14.4 (-30.3 to 43.8) |
| single_well | decoded, B | 785.8 (568.7 to 1075.4) |
| single_well | decoded, B, blur given to every model | 238.8 (150.8 to 330.1) |
| single_well | true, B | 24.0 (-0.1 to 46.1) |

D-144 replaced it with a grid forward filter on the tuned decode's 401 positions, every model scored on the same emissions with each session's multi-lag sigma. Fitted on the decoded pairs, the rivals carried the blur in their parameters and failed everything. Fitted through the filter, the store still beat single_well on single_well's own data. A monotone toy failed the same way, and a check without a shape found the decoder's coordinate monotone but saturating at its edges, not folding as a cubic had suggested (T-T25, T-T26).

Drift formulas fitted through the filter, Li setting:

| toy | own data of | variant | over | store's margin |
|---|---|---|---|---|
| first | single_well | A | single_well | 351.3 (167.7 to 503.2) |
| first | single_well | B | single_well | 485.4 (380.7 to 593.7) |
| first | cue_driven | A | cue_driven | 327.5 (165.2 to 495.0) |
| first | two_wells | A | single_well | 1276.3 (1087.6 to 1464.3) |
| monotone | single_well | A | single_well | 391.8 (227.4 to 543.3) |
| monotone | single_well | B | single_well | 465.9 (362.0 to 572.9) |
| monotone | cue_driven | A | cue_driven | 198.6 (50.3 to 340.0) |
| monotone | two_wells | A | single_well | 1317.7 (1149.0 to 1479.2) |

D-148 then compared the number and kind of stable points: all three models B-splines on the same 10 coefficients, fitted through the filter, the store free, single_well falling, cue_driven falling on each cue side. A model's effective degrees of freedom are its distinct coefficient values, and the margin is reported raw and less the store's edf over the rival's. Against cue_driven that difference is negative, cue_driven's two sides holding more distinct coefficients than the store's one spline, and the comparison is not nested. Under D-152, as D-153 and D-155 complete it, the store passes only on both counts: its penalised margin clear of zero against every rival, and its fit holding two stable points with one unstable point between, inside the binned range, each stable point with binned data on both sides. The reason is in the ledger (T-T30): a monotone change of coordinate preserves first-passage times exactly and fixed points exactly for the deterministic motion, and for the diffusion up to Ito's term, largest where the coordinate bends.

The pass conditions, Li setting, the Chen setting alike: on single_well's and cue_driven's own data the store must not pass, and on two_wells under A it must (T-T31). Read against every rival (D-153) no verdict changes (T-T34).

| toy | own data of | variant | best rival | penalised margin | store's fit | slope turns | store passes |
|---|---|---|---|---|---|---|---|
| first | single_well | A | single_well | 16.2 (-18.7 to 48.8) | 1 stable, 0 unstable | 6 | no |
| first | single_well | B | cue_driven | 104.9 (64.6 to 142.2) | 1 stable, 0 unstable | 3 | no |
| first | cue_driven | A | cue_driven | -223.4 (-306.7 to -150.0) | 2 stable, 1 unstable | 5 | no |
| first | two_wells | A | cue_driven | 252.5 (161.9 to 353.2) | 2 stable, 1 unstable | 2 | yes |
| monotone | single_well | A | single_well | 5.1 (-1.8 to 12.8) | 1 stable, 0 unstable | 2 | no |
| monotone | single_well | B | single_well | 1.9 (-5.8 to 9.5) | 1 stable, 0 unstable | 2 | no |
| monotone | cue_driven | A | cue_driven | -269.1 (-361.7 to -164.7) | 2 stable, 1 unstable | 4 | no |
| monotone | two_wells | A | cue_driven | 285.4 (184.5 to 378.4) | 2 stable, 1 unstable | 2 | yes |

They hold on both toys. On the first toy's single_well data under B the margin alone was clear of zero while the store's fit held one stable point, which D-152's second count catches.

## Route B, the second instrument

Route B's fitted landscapes on the v1 toy sessions it was fitted on, read at their last epoch with no new fit, beside D-148's filter fitted on the same trials, each half's undisturbed drift trials in the last 600 ms, on Route B's own spikes, scored on the other half (D-150). Each session was rebuilt from its input's seeds with no difference from the input's true positions (T-T32).

| session | half | true stable points | Route B | filter's store |
|---|---|---|---|---|
| two_wells, 10 cells, sigma 0.15, two_wells_t400_s0.15_g0_k10 | 0 | 2 | 1 | no sigma |
| two_wells, 10 cells, sigma 0.15, two_wells_t400_s0.15_g0_k10 | 1 | 2 | 1 | no sigma |
| single_well, 10 cells, sigma 0.15, single_well_t400_s0.15_g0_k10 | 0 | 1 | 1 | 2 |
| single_well, 10 cells, sigma 0.15, single_well_t400_s0.15_g0_k10 | 1 | 1 | 1 | 2 |
| cue_driven, 10 cells, sigma 0.15, cue_driven_t400_s0.15_g0_k10 | 0 | 0 | 0 | no sigma |
| cue_driven, 10 cells, sigma 0.15, cue_driven_t400_s0.15_g0_k10 | 1 | 0 | 0 | no sigma |
| slope_barrier, 10 cells, sigma 0.15, slope_barrier_t400_s0.15_g0_k10 | 0 | 1 | 1 | 2 |
| slope_barrier, 10 cells, sigma 0.15, slope_barrier_t400_s0.15_g0_k10 | 1 | 1 | 1 | 2 |
| line, 10 cells, sigma 0.15, line_t400_s0.15_g0_k10 | 0 | 0 | 2 | no sigma |
| line, 10 cells, sigma 0.15, line_t400_s0.15_g0_k10 | 1 | 0 | 1 | no sigma |
| two_wells_deepening, 10 cells, sigma 0.15, two_wells_deepening_t400_s0.15_g0_k10 | 0 | 2 | 1 | no sigma |
| two_wells_deepening, 10 cells, sigma 0.15, two_wells_deepening_t400_s0.15_g0_k10 | 1 | 2 | 1 | no sigma |
| two_wells, 15 cells, sigma 0.15, two_wells_t400_s0.15_g0_k15 | 0 | 2 | 1 | 2 |
| two_wells, 15 cells, sigma 0.15, two_wells_t400_s0.15_g0_k15 | 1 | 2 | 1 | 2 |
| single_well, 15 cells, sigma 0.15, single_well_t400_s0.15_g0_k15 | 0 | 1 | 1 | 2 |
| single_well, 15 cells, sigma 0.15, single_well_t400_s0.15_g0_k15 | 1 | 1 | 1 | 1 |
| two_wells, 100 cells, sigma 0.15, two_wells_t400_s0.15_g0_k100_nostop | 0 | 2 | 1 | no sigma |
| two_wells, 100 cells, sigma 0.15, two_wells_t400_s0.15_g0_k100_nostop | 1 | 2 | 2 | no sigma |
| two_wells, 100 cells, sigma 0.15, two_wells_t400_s0.15_g1_k100_nostop | 0 | 2 | 2 | no sigma |
| two_wells, 100 cells, sigma 0.15, two_wells_t400_s0.15_g1_k100_nostop | 1 | 2 | 2 | no sigma |
| two_wells, 100 cells, sigma 0.15, two_wells_t400_s0.15_g2_k100_nostop | 0 | 2 | 3 | 2 |
| two_wells, 100 cells, sigma 0.15, two_wells_t400_s0.15_g2_k100_nostop | 1 | 2 | 2 | 2 |
| two_wells, 100 cells, sigma 0.3, cpu_k100_e150 | 0 | 2 | 1 | no sigma |
| two_wells, 100 cells, sigma 0.3, cpu_k100_e150 | 1 | 2 | 2 | no sigma |

On single sessions at 10 to 15 cells the two mostly disagree, and at v1's sigma of 0.15 the filter often finds no multi-lag sigma on one half. They agree on two wells only at 100 cells.

## Stage 4, the realistic toy at Chen's sizes

D-148's instrument under D-152 on the realistic toy, every landscape under A and B at 20, 58 and 133 twins, each fitted through the filter on its fitting trials and scored on its score half. B takes no push, so it ran once, in the Li setting, and serves both. Each margin is the store's over the best rival, less the store's edf over the rival's, with its 95% interval over 1,000 resamples of twins, and the raw margin over single_well beside it.

### Setting Li

| landscape | variant | twins | scored trials | best rival | penalised margin | raw over single_well | store's fit | slope turns | store passes |
|---|---|---|---|---|---|---|---|---|---|
| cue_driven | A | 20 | 1,142 | cue_driven | -49.6 (-101.4 to 1.7) | 306.5 | 2 stable, 1 unstable | 5 | no |
| cue_driven | A | 58 | 3,685 | cue_driven | -327.4 (-427.2 to -221.0) | 783.1 | 2 stable, 1 unstable | 3 | no |
| cue_driven | A | 133 | 7,896 | cue_driven | -607.2 (-802.1 to -380.3) | 3000.7 | 2 stable, 1 unstable | 2 | no |
| cue_driven | B | 20 | 1,142 | cue_driven | -57.3 (-94.1 to -23.4) | 164.3 | 2 stable, 1 unstable | 4 | no |
| cue_driven | B | 58 | 3,685 | cue_driven | -241.8 (-322.8 to -161.5) | 622.0 | 2 stable, 1 unstable | 2 | no |
| cue_driven | B | 133 | 7,896 | cue_driven | -417.7 (-537.0 to -286.6) | 733.5 | 2 stable, 1 unstable | 2 | no |
| line | A | 20 | 1,485 | single_well | 54.2 (-5.3 to 110.8) | 57.2 | 3 stable, 2 unstable | 8 | no |
| line | A | 58 | 4,096 | cue_driven | 142.2 (66.8 to 228.3) | 340.2 | 3 stable, 2 unstable | 6 | no |
| line | A | 133 | 9,171 | cue_driven | 221.5 (115.6 to 322.2) | 230.4 | 3 stable, 2 unstable | 4 | no |
| line | B | 20 | 1,485 | cue_driven | 77.3 (18.4 to 128.5) | 116.8 | 3 stable, 2 unstable | 7 | no |
| line | B | 58 | 4,096 | cue_driven | 244.4 (165.5 to 323.3) | 424.5 | 3 stable, 2 unstable | 6 | no |
| line | B | 133 | 9,171 | cue_driven | 245.6 (156.3 to 346.9) | 386.9 | 3 stable, 2 unstable | 4 | no |
| single_well | A | 20 | 1,485 | single_well | 0.9 (-29.2 to 24.8) | 2.9 | 2 stable, 1 unstable | 4 | no |
| single_well | A | 58 | 4,155 | cue_driven | 73.7 (-15.6 to 154.3) | 107.6 | 1 stable, 0 unstable | 5 | no |
| single_well | A | 133 | 9,469 | cue_driven | 31.0 (-60.4 to 110.6) | 64.4 | 2 stable, 1 unstable | 5 | no |
| single_well | B | 20 | 1,485 | cue_driven | 50.0 (15.6 to 81.5) | 73.7 | 2 stable, 1 unstable | 5 | yes |
| single_well | B | 58 | 4,155 | single_well | 19.5 (-9.7 to 47.9) | 19.5 | 1 stable, 0 unstable | 4 | no |
| single_well | B | 133 | 9,469 | single_well | 67.1 (-19.4 to 165.6) | 70.1 | 1 stable, 0 unstable | 5 | no |
| slope_barrier | A | 20 | 1,360 | single_well | 142.7 (56.2 to 235.1) | 145.7 | 2 stable, 1 unstable | 3 | yes |
| slope_barrier | A | 58 | 3,740 | cue_driven | 270.1 (180.7 to 366.7) | 276.0 | 2 stable, 1 unstable | 2 | yes |
| slope_barrier | A | 133 | 8,722 | cue_driven | 719.4 (559.9 to 882.5) | 729.4 | 2 stable, 1 unstable | 2 | yes |
| slope_barrier | B | 20 | 1,360 | cue_driven | 90.5 (38.3 to 140.2) | 162.0 | 2 stable, 1 unstable | 4 | yes |
| slope_barrier | B | 58 | 3,740 | cue_driven | 175.6 (112.9 to 238.7) | 332.6 | 2 stable, 1 unstable | 2 | yes |
| slope_barrier | B | 133 | 8,722 | cue_driven | 406.5 (307.6 to 516.4) | 1293.5 | 2 stable, 1 unstable | 4 | yes |
| two_wells | A | 20 | 1,393 | cue_driven | 169.6 (87.4 to 249.5) | 178.5 | 2 stable, 1 unstable | 4 | yes |
| two_wells | A | 58 | 3,826 | cue_driven | 347.8 (254.6 to 438.4) | 414.0 | 2 stable, 1 unstable | 3 | yes |
| two_wells | A | 133 | 8,577 | cue_driven | 746.5 (578.2 to 911.9) | 1740.6 | 2 stable, 1 unstable | 3 | yes |
| two_wells | B | 20 | 1,393 | cue_driven | 141.1 (61.6 to 220.3) | 349.1 | 2 stable, 1 unstable | 6 | yes |
| two_wells | B | 58 | 3,826 | cue_driven | 173.0 (103.4 to 235.5) | 443.0 | 2 stable, 1 unstable | 4 | yes |
| two_wells | B | 133 | 8,577 | cue_driven | 347.9 (233.8 to 466.3) | 1782.3 | 2 stable, 1 unstable | 3 | yes |

### Setting Chen

| landscape | variant | twins | scored trials | best rival | penalised margin | raw over single_well | store's fit | slope turns | store passes |
|---|---|---|---|---|---|---|---|---|---|
| cue_driven | A | 20 | 1,142 | cue_driven | -105.5 (-136.8 to -78.3) | 154.3 | 2 stable, 1 unstable | 3 | no |
| cue_driven | A | 58 | 3,685 | cue_driven | -331.7 (-414.8 to -255.5) | 518.2 | 2 stable, 1 unstable | 2 | no |
| cue_driven | A | 133 | 7,896 | cue_driven | -614.5 (-771.1 to -423.4) | 804.4 | 2 stable, 1 unstable | 2 | no |
| line | A | 20 | 1,485 | single_well | 70.1 (-0.5 to 135.2) | 74.1 | 3 stable, 2 unstable | 7 | no |
| line | A | 58 | 4,096 | cue_driven | 174.4 (108.7 to 238.7) | 215.5 | 3 stable, 2 unstable | 7 | no |
| line | A | 133 | 9,171 | cue_driven | 262.8 (167.2 to 359.7) | 1794.9 | 3 stable, 2 unstable | 4 | no |
| single_well | A | 20 | 1,485 | single_well | 6.6 (-21.6 to 28.4) | 9.6 | 2 stable, 1 unstable | 5 | no |
| single_well | A | 58 | 4,155 | single_well | 10.3 (-30.5 to 42.2) | 13.3 | 1 stable, 0 unstable | 4 | no |
| single_well | A | 133 | 9,469 | cue_driven | -0.2 (-108.3 to 99.5) | 86.9 | 2 stable, 1 unstable | 4 | no |
| slope_barrier | A | 20 | 1,360 | single_well | 137.1 (56.9 to 227.4) | 141.1 | 2 stable, 1 unstable | 5 | yes |
| slope_barrier | A | 58 | 3,740 | cue_driven | 268.8 (175.8 to 361.7) | 272.7 | 2 stable, 1 unstable | 2 | yes |
| slope_barrier | A | 133 | 8,722 | cue_driven | 638.2 (506.2 to 777.5) | 730.9 | 2 stable, 1 unstable | 2 | yes |
| two_wells | A | 20 | 1,393 | cue_driven | 157.3 (84.2 to 232.0) | 302.1 | 2 stable, 1 unstable | 6 | yes |
| two_wells | A | 58 | 3,826 | cue_driven | 431.0 (314.5 to 549.0) | 692.9 | 2 stable, 1 unstable | 4 | yes |
| two_wells | A | 133 | 8,577 | cue_driven | 583.4 (418.2 to 743.0) | 724.4 | 2 stable, 1 unstable | 2 | yes |

## The size curve

Where the controls start holding (D-154): two_wells under A and the controls, single_well's own data under A and under B and cue_driven's under A, at 20, 30 and 40 twins, nested in the 58 standard-task twins, the 30 and 40 being the 20 and a seeded order of the rest. Each cell says whether the store passes under the rule as D-153 and D-155 complete it, with the lower bound of its penalised margin over the rival nearest zero. On two_wells it must pass, and on a control it must not.

| twins | two_wells A, Li | two_wells A, Chen | single_well A, Li | single_well A, Chen | single_well B, Li | cue_driven A, Li | cue_driven A, Chen | every control holds, Li | every control holds, Chen |
|---|---|---|---|---|---|---|---|---|---|
| 20 | passes (87.4) | passes (84.2) | no (-29.2) | no (-21.6) | passes (15.6) | no (-101.4) | no (-136.8) | no | no |
| 30 | passes (167.6) | passes (144.3) | no (-44.6) | no (-39.4) | no (-12.1) | no (-194.3) | no (-210.9) | yes | yes |
| 40 | passes (168.1) | passes (119.8) | no (-18.0) | no (-11.6) | no (-23.1) | no (-265.9) | no (-266.2) | yes | yes |
| 58 | passes (254.6) | passes (314.5) | no (-20.7) | no (-30.5) | no (-9.7) | no (-427.2) | no (-414.8) | yes | yes |

## What v2 can take from this

The weight w of undisturbed pairs. With the spline fitted through the filter, w has no role and is dropped, the fitting trials' recovery phases and undisturbed bins entering the likelihood at full weight (D-145).

The reading error above which a session stays out. The entry rule on R is replaced by the measurement model, so there is no entry R (D-144). On decoded positions, entering twins from the sharpest R up did not remove the old instrument's false win, and the filter models each bin's measurement directly.

In the Li setting, the expected margin at 58 twins is 347.8 (254.6 to 438.4) over cue_driven, the best rival, on 3,826 scored trials, and 410.0 (304.8 to 515.0) over single_well.

The minimum pooled count, read as the smallest size at which the store passes on two_wells under A and fails on every control, single_well's own data under A and under B and cue_driven's: 30 twins, 2,074 scored trials on two_wells. Read on two_wells alone it would be 20 twins, 1,393 scored trials, but the store also passes on single_well under B at 20 twins.

Whether the instrument separates two_wells from single_well under Chen's nuisance properties, at 58 twins: yes. The store passes on two_wells under A, and on single_well's own data under A and under B and on cue_driven's it does not pass.

In the Chen setting, the expected margin at 58 twins is 431.0 (314.5 to 549.0) over cue_driven, the best rival, on 3,826 scored trials, and 689.9 (539.7 to 850.0) over single_well.

The minimum pooled count, read as the smallest size at which the store passes on two_wells under A and fails on every control, single_well's own data under A and under B and cue_driven's: 30 twins, 2,074 scored trials on two_wells. Read on two_wells alone it would be 20 twins, 1,393 scored trials, but the store also passes on single_well under B at 20 twins.

Whether the instrument separates two_wells from single_well under Chen's nuisance properties, at 58 twins: yes. The store passes on two_wells under A, and on single_well's own data under A and under B and on cue_driven's it does not pass.

Two landscapes beyond the pass conditions. slope_barrier's truth is one interior stable point with a ridge and a wall the drift pushes into, and the store's fit reads the wall bowl as a second well. Under D-155, which asks each stable point for binned data on both sides, slope_barrier at 58 twins still passes (Li setting, under A). The stable point at -1.16 has 7 populated bins below it and 18 above. The stable point at 1.06 has 15 populated bins below it and 10 above. The decoded positions spread past the true wall by their reading error, so the wall bowl has data on both sides in the decoded coordinate. It is a landscape the instrument cannot exclude, and it stands in v2's known limits. On line, flat between -0.8 and +0.8, the store's margin is clear but its fit holds three stable points and two unstable ones, so it fails the second count.

## Known limits

- Nothing here is a result about mice, and nothing is fitted on Chen.
- slope_barrier, one interior stable point with a ridge and a wall the drift pushes into, is a landscape the instrument cannot exclude. The store's fit reads the wall bowl as a second well, and since reading error spreads the decoded positions past the wall, the bowl has binned data on both sides (D-155, T-T36).
- There is no rising selectivity through the delay, beside v1's no ramp: no shape tried gives Inagaki's rise together with kept memory and a real multi-lag sigma (T-T29).
- The cells carry no non-selective ramp, there is no sequential activity, and spikes are independent given the ball's position, so there is no correlated noise, as in v1.
- Every toy cell records every trial, while Chen's units record spans of trials.
- The recovery number the toy is read against is Inagaki's, since Chen's has not been measured.
- The light's timing is each twin's as rule C6 read it on Chen, with no measurement noise.
- The push's one-sided strength is the same for both hemispheres, since no paper states them apart, and its direction is Li 2016's.
- The decoder's coordinate is monotone but saturates at its edges. Fixed points survive a monotone change of coordinate exactly only for the deterministic motion, and for the diffusion up to Ito's term (T-T30).
- Margin in position units depends on the coordinate, while lifetime does not (D-151).
- The store holds single_well as a special case but not cue_driven, so the comparison with cue_driven is not nested and its edf difference is negative.
- Twins whose decoded multi-lag slope is not positive have no sigma and drop out, as under D-123, more often on stiff landscapes.
