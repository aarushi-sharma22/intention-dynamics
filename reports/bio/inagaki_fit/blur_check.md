# Inagaki fit: the blur check before scoring

Run on 2026-10-22 at commit bcfcb5f by `scripts/bio/run_blur_check.py`, through `intention.bio.fit.blur`, under section 10 of the preregistration as Amendment 2 amends it (D-130, #133). Every session is refitted as the stage 7 note's run fitted it, and each fitted single_well k equals that run's. Positions only. The held-out scoring function was not called (D-127).

R is the reading error, half the multi-lag intercept, in position units squared. Var(z) is the across-pair variance of the decoded start positions of the pairs the drift is fitted on, the undisturbed drift trials' consecutive bins in the decision-3 window and the fit half's recovery pairs from light off to the go cue. k_blur = R / (Var(z) dt), with dt = 0.05 s, is the pull to the centre that reading blur alone gives, and k is single_well's fitted k, both per second. A ratio near 1 means the fitted drift is what blur alone would produce, and a ratio well above 1 means it holds pull that blur does not account for (section 10).

## Inagaki, the sessions with a sigma

| session | R | Var(z) | pairs | k_blur | k | k / k_blur |
|---|---|---|---|---|---|---|
| HI129_040417 | 1.61 | 6.47 | 2,321 | 4.98 | 5.11 | 1.03 |
| HI129_040517 | 0.435 | 1.56 | 2,736 | 5.57 | 5.6 | 1 |
| HI129_040617 | 0.489 | 1.33 | 2,136 | 7.33 | 7.46 | 1.02 |
| HI129_040717 | 1.79 | 3.6 | 1,660 | 9.95 | 9.89 | 0.994 |
| HI130_050817 | 0.466 | 1.55 | 2,356 | 6.03 | 6.46 | 1.07 |
| HI147_051518 | 5.73 | 9.36 | 867 | 12.2 | 12.9 | 1.05 |
| HI147_051618 | 3.2 | 5.25 | 884 | 12.2 | 12.9 | 1.06 |
| HI147_051718 | 5.27 | 9.52 | 377 | 11.1 | 5.76 | 0.521 |
| HI147_051818 | 3.63 | 8.41 | 1,107 | 8.63 | 7.1 | 0.823 |
| HI147_051918 | 3.32 | 6.12 | 1,152 | 10.9 | 11 | 1.01 |
| HI147_052118 | 4.79 | 10.8 | 877 | 8.91 | 8.66 | 0.973 |
| HI148_051718 | 2.46 | 9.36 | 460 | 5.26 | 7.79 | 1.48 |
| HI149_050818 | 3.87 | 5.34 | 797 | 14.5 | 12.3 | 0.85 |
| HI151_061518 | 3.93 | 6.04 | 868 | 13 | 12.6 | 0.968 |
| HI151_061618 | 1.31 | 3.48 | 939 | 7.51 | 8.41 | 1.12 |
| HI152_060318 | 0.172 | 1.05 | 1,259 | 3.26 | 3.55 | 1.09 |
| HI152_060518 | 0.533 | 1.86 | 1,192 | 5.73 | 6.05 | 1.06 |
| HI152_060718 | 0.395 | 1.26 | 1,344 | 6.26 | 5.51 | 0.881 |
| HI152_060818 | 0.384 | 1.59 | 1,179 | 4.84 | 4.45 | 0.919 |

Over the 19 sessions, the ratio runs from 0.521 to 1.48, median 1.01, and the Pearson correlation between k and k_blur is 0.880.

## The toy at 40 cells

The toy's small-grid records at 40 cells on two_wells and single_well, 36 of them over both light-off readings, record R in 0. They predate the multi-lag noise and keep only the one-bin noise, so the computation cannot run on them, and no toy is rerun (Amendment 2). The path test's records at 40 cells record R but neither single_well's k nor the start positions' variance, so they cannot complete it either.
