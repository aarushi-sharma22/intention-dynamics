# Toy mouse report (draft)

Nothing in this report is a result about mice. It describes a simulated brain whose landscape was chosen, run to test the fitting code against a known answer.

On the toy, the primary test, the pooled held-out path log-likelihood, passes the rival criterion at 40 cells and 100 cells and fails at 20 cells (T-T14, D-121). Under switching, the secondary outcome, with every quantity taken from the truth, the store beats both rivals on two_wells by 21.0 to 23.1 in log-likelihood pooled over the nine sessions' 528 scored trials, the two light-off readings giving the range. At 200, 400 and 800 trials per session the margin is small: a bootstrap interval over the sessions of that size includes zero, so even with perfect information the store cannot be told from the rivals by per-session switching prediction, and the held-out test on real data must be scored pooled across sessions (decision 4, D-112). Pooled over all nine sessions the interval also includes zero, -2.9 to 62.6 and -7.0 to 59.8, so on the toy nine sessions pooled are not enough either.

## The primary test on the toy (T-T14, D-121)

The held-out path log-likelihood of D-115: for each held-out silenced trial and bin of the decision-3 window from light off, the log density of the next decoded position given the current one under each model, scored on every bin (D-120), on two_wells, single_well and cue_driven data at 400 trials per session, sigma 0.3, 50 ms bins and 5 seeds. Each cell gives the generating model's pooled margin over the best other model with its 95% interval from bootstrap resamples of sessions. The true-positions column, each model fitted on the true positions, is the ceiling, because every step true is not a ceiling for a binned likelihood (D-121). On single_well data the store's spline nests single_well, so the last column gives the store's likelihood ratio over single_well against its summed effective degrees of freedom, with every step fitted and then with true positions (D-116). Transitions are the scored pairs of consecutive bins. In 11 of the 45 sessions and cell counts the multi-lag slope was negative, so the filter had no sigma, and those sessions are left out (T-T16, D-123).

| Data | Cells | Sessions | Transitions | Every step fitted | True positions, the ceiling | Every step true | Store over single_well, against the penalty |
|---|---|---|---|---|---|---|---|
| two_wells | 20 | 2 | 1,100 | +3.5 [-6.7, 13.8] | +39.5 [35.1, 42.7] | +43.0 [37.6, 47.2] |  |
| two_wells | 40 | 4 | 2,200 | +15.7 [0.8, 34.7] | +64.9 [46.9, 81.0] | +62.5 [51.9, 71.0] |  |
| two_wells | 100 | 5 | 2,750 | +46.4 [29.1, 67.6] | +86.5 [69.3, 109.9] | +72.1 [16.6, 126.8] |  |
| single_well | 20 | 4 | 2,200 | +0.5 [-9.2, 9.9] | +1.5 [-7.0, 4.7] | +1.5 [-7.0, 10.3] | -0.5 against 19.9; -2.2 against 22.7 |
| single_well | 40 | 5 | 2,750 | +4.3 [-1.4, 10.5] | +2.4 [-7.7, 4.6] | +3.3 [-7.7, 11.7] | -4.3 against 25.1; -2.4 against 25.4 |
| single_well | 100 | 5 | 2,750 | -10.3 [-21.7, 1.1] | +2.0 [-5.3, 7.1] | +4.7 [-5.3, 12.9] | +10.3 against 27.0; -2.0 against 21.0 |
| cue_driven | 20 | 2 | 1,100 | +84.2 [60.7, 107.6] | -0.7 [-2.0, 0.6] | +26.5 [25.8, 27.2] |  |
| cue_driven | 40 | 3 | 1,650 | +182.8 [164.8, 205.9] | -0.1 [-1.5, 1.8] | +45.6 [39.4, 57.0] |  |
| cue_driven | 100 | 4 | 2,200 | +149.8 [85.1, 210.0] | -0.3 [-3.2, 2.2] | +61.5 [54.9, 72.3] |  |

Records at commit 184bb33.

## The ceiling by trials per session (D-112)

The error budget's every-step-true row is the best the store can do on the toy (T-T11): A-plus's switching prediction with every quantity taken from the truth, on the scored trials of the nine two_wells sessions, next to the rivals', which keep their own drift and noise fitted on the true positions. The ceiling uses no spike, so it is given by trials per session, and each session's log-likelihoods are the mean of its two cell counts, which differ only in the forward runs' seeds. The margin is small at a session size when the 95% percentile interval of the margin, from 1,000 bootstrap resamples of the sessions of that size, includes zero.

| Light off at | Trials per session | Sessions | Scored trials | Store | single_well | cue_driven | Margin over the best rival | 95% interval | Margin | Sessions the store wins |
|---|---|---|---|---|---|---|---|---|---|---|
| the end of full power | 200 | 3 | 78 | -38.0 | -37.0 | -36.4 | -1.5 | -5.7 to 0.9 | small | 1 of 3 |
| the end of full power | 400 | 3 | 150 | -74.1 | -78.6 | -77.3 | 3.2 | -7.2 to 5.6 | small | 2 of 3 |
| the end of full power | 800 | 3 | 300 | -158.1 | -177.6 | -188.1 | 19.6 | -2.0 to 50.8 | small | 2 of 3 |
| the end of the ramp | 200 | 3 | 78 | -25.4 | -26.0 | -27.6 | 0.6 | -2.6 to 4.3 | small | 1 of 3 |
| the end of the ramp | 400 | 3 | 150 | -57.4 | -59.9 | -64.1 | 2.5 | -11.1 to 13.2 | small | 2 of 3 |
| the end of the ramp | 800 | 3 | 300 | -123.0 | -140.9 | -165.6 | 17.9 | -3.8 to 54.9 | small | 2 of 3 |

With three sessions of a size, the interval includes zero whenever the store loses one session, because one resample in 27 draws that session three times.

This draft comes from the --small run: 54 sessions, one per landscape, trial count and noise level, each scored at 6 cell counts, grid seed 0, commit b99160b, config hash e1255a1e896c3118. It covers Route A and A-plus, each with light off read at the end of full power and at the end of the ramp (D-90). Route B and the full sweep of decision candidates come later, so no decision is recommended yet. Built by `scripts/bio/build_toy_report.py` from `reports/toy/runs/`.

Route A's invented wells, its unobserved ridge and its weak switching prediction, below, are findings about the method, not bugs (T-T01 to T-T03, D-90). A-plus and Route B are the two responses to the unobserved ridge.

## Headline

On the toy's two_wells landscape the store is the right model, the landscape fit is adequate (leaving only the drift fitted costs A-plus 4.7 to 7.5 in log-likelihood against up to 29.7 for Route A, evidence for A-plus), and the position decode from spikes is the limiting step (T-T11, D-107). With every quantity of the switching prediction taken from the truth, the store beats both rivals in every case below. With every quantity fitted it beats at least one rival in 4 of the 8 cases. Leaving only the position fitted costs more log-likelihood than leaving any other single step fitted in all 8 cases. The error-budget section gives every step, and the section Earlier versions of the read gives the costs before D-108.

| Route | Light off at | Cells | Every step fitted: store, single_well, cue_driven | Every step true: store, single_well, cue_driven | Cost of the position alone | Cost of the drift alone | Largest step alone other than the position |
|---|---|---|---|---|---|---|---|
| A-plus | the end of full power | 100 | -320.9, -309.1, -296.6 | -270.3, -293.7, -302.0 | 112.0 | 6.2 | drift, 6.2 |
| A-plus | the end of full power | 400 | -300.4, -288.8, -283.2 | -270.0, -292.6, -301.8 | 23.4 | 7.5 | drift, 7.5 |
| A-plus | the end of the ramp | 100 | -304.2, -289.9, -279.7 | -206.0, -226.5, -257.8 | 265.6 | 5.3 | light timing, 14.2 |
| A-plus | the end of the ramp | 400 | -279.6, -262.9, -261.9 | -205.7, -227.1, -256.8 | 103.6 | 4.7 | light timing, 13.7 |
| A | the end of full power | 100 | -386.5, -311.7, -607.5 | -270.3, -300.0, -587.9 | 112.0 | 29.7 | drift, 29.7 |
| A | the end of full power | 400 | -372.6, -295.6, -600.9 | -270.0, -299.9, -584.8 | 23.4 | 14.5 | drift, 14.5 |
| A | the end of the ramp | 100 | -350.3, -290.8, -585.3 | -206.0, -231.1, -531.8 | 265.6 | 11.5 | light timing, 14.2 |
| A | the end of the ramp | 400 | -336.4, -266.6, -584.1 | -205.7, -232.9, -537.9 | 103.6 | 7.0 | light timing, 13.7 |

## Methods

Each session simulates the ball by Euler-Maruyama at 1 ms under one of six landscapes, with a quarter of each side's trials silenced under the half_delay protocol and the push strength g = 4.7 (D-84). Each session draws 400 cells, and each cell count draws its own subsample. Route A counts spikes per bin as one Poisson draw whose mean is the rate summed over the bin's 1 ms steps, which has the same distribution as summing the 1 ms counts (D-89). The training trials that build the coding direction are never reused for the drift fit, and every record lists its training split (D-89). The real-data held-out test will need the same separation.

Route A's settings here: bins of 50 ms smoothed by a Gaussian of 1 bin, a training fraction of 0.5, the last 600 ms of the delay, rescaling on its last 100 ms, 25 drift bins with at least 20 pairs each, and a cubic smoothing spline. The true points are mapped onto the projection's axis by a line fitted to the true z, used for scoring only. On two_wells_deepening the truth is the landscape at the middle of the fit's window.

Each session's silenced trials split at random, equal by side, into a fit half and a score half, and every record lists the split (D-91). A-plus adds to the drift fit the recovery phase of each fit-half trial, the pairs from the first bin that starts at or after its measured light off to the go cue, from positions only. Tests show its drift estimate is unchanged when the silenced trials' simulated outcomes are shuffled, and that it reads no score-half trial. Switching is scored on the score half only, for every variant.

The switching prediction gives each silenced trial a fake raised-cosine trace at the default noise, reads it with rule C6, takes the fitted position over the 50 ms after the measured light off, and runs 1,000 forward runs from there to the go cue under each model. Each run is classified by the truth's rule in the fit's own coordinates (D-91): rewind when it ends within 0.2 of the trial's fitted position at sample onset, otherwise pause when it ends within 0.2 of zero, otherwise recover or switch by its side of the reference against the trial's side at light onset. A trial's predicted switch probability is its share of runs classified switch, and its predicted class is the class with most runs.

## The ridge and the switching prediction on two_wells

Per variant, at the two largest cell counts: the sessions whose true ridge lies inside the fit's binned range and outside its widest empty stretch, and the summed log-likelihood of the silenced trials' outcomes under the store and both rivals.

| cells | route | light off | ridge inside the data | log-likelihood, store | log-likelihood, single_well | log-likelihood, cue_driven | store beats both |
|---|---|---|---|---|---|---|---|
| 100 | A | the end of full power | 1 of 9 | -386.5 | -311.7 | -607.5 | no |
| 100 | A | the end of the ramp | 1 of 9 | -350.3 | -290.8 | -585.3 | no |
| 100 | A-plus | the end of full power | 9 of 9 | -320.9 | -309.1 | -296.6 | no |
| 100 | A-plus | the end of the ramp | 8 of 9 | -304.2 | -289.9 | -279.7 | no |
| 400 | A | the end of full power | 1 of 9 | -372.6 | -295.6 | -600.9 | no |
| 400 | A | the end of the ramp | 1 of 9 | -336.4 | -266.6 | -584.1 | no |
| 400 | A-plus | the end of full power | 9 of 9 | -300.4 | -288.8 | -283.2 | no |
| 400 | A-plus | the end of the ramp | 8 of 9 | -279.6 | -262.9 | -261.9 | no |

## Recovery

Each cell gives, over the sessions of that landscape and cell count, the fits that found the right number of stable points / invented a stable point / missed one / found every true ridge and invented none. Wall bowls and neutral stretches are not counted. The headline tolerance is 0.25.

### Route A

Match tolerance 0.25:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 4 / 6 / 7 / 1 | 7 / 2 / 3 / 4 | 5 / 1 / 4 / 4 | 8 / 2 / 2 / 7 | 9 / 0 / 0 / 8 | 9 / 0 / 0 / 9 |
| two_wells_deepening | 2 / 4 / 8 / 1 | 4 / 2 / 6 / 2 | 3 / 5 / 6 / 2 | 7 / 2 / 3 / 7 | 9 / 1 / 1 / 8 | 9 / 1 / 1 / 8 |
| single_well | 9 / 5 / 5 / 9 | 9 / 4 / 4 / 9 | 9 / 5 / 5 / 9 | 9 / 6 / 6 / 8 | 9 / 4 / 4 / 9 | 9 / 4 / 4 / 8 |
| cue_driven | 2 / 6 / 7 / 7 | 3 / 3 / 6 / 5 | 7 / 1 / 2 / 2 | 8 / 2 / 2 / 1 | 9 / 0 / 0 / 0 | 9 / 0 / 0 / 0 |
| slope_barrier | 7 / 9 / 7 / 2 | 5 / 9 / 7 / 0 | 7 / 9 / 7 / 2 | 2 / 9 / 3 / 6 | 0 / 9 / 2 / 4 | 0 / 9 / 0 / 3 |
| line | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 4 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Match tolerance 0.15:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 4 / 6 / 7 / 0 | 7 / 4 / 5 / 2 | 5 / 3 / 5 / 4 | 8 / 5 / 5 / 3 | 9 / 1 / 1 / 6 | 9 / 0 / 0 / 8 |
| two_wells_deepening | 2 / 6 / 8 / 0 | 4 / 5 / 8 / 2 | 3 / 6 / 7 / 0 | 7 / 4 / 4 / 3 | 9 / 3 / 3 / 6 | 9 / 3 / 3 / 6 |
| single_well | 9 / 6 / 6 / 9 | 9 / 5 / 5 / 9 | 9 / 6 / 6 / 9 | 9 / 7 / 7 / 8 | 9 / 5 / 5 / 9 | 9 / 5 / 5 / 8 |
| cue_driven | 2 / 7 / 8 / 7 | 3 / 5 / 7 / 5 | 7 / 3 / 4 / 2 | 8 / 3 / 3 / 1 | 9 / 3 / 3 / 0 | 9 / 1 / 1 / 0 |
| slope_barrier | 7 / 9 / 8 / 1 | 5 / 9 / 8 / 0 | 7 / 9 / 9 / 1 | 2 / 9 / 7 / 3 | 0 / 9 / 3 / 3 | 0 / 9 / 2 / 2 |
| line | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 4 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Match tolerance 0.35:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 4 / 3 / 6 / 2 | 7 / 2 / 3 / 6 | 5 / 1 / 4 / 4 | 8 / 1 / 1 / 8 | 9 / 0 / 0 / 9 | 9 / 0 / 0 / 9 |
| two_wells_deepening | 2 / 4 / 8 / 1 | 4 / 2 / 6 / 3 | 3 / 5 / 6 / 2 | 7 / 1 / 2 / 7 | 9 / 1 / 1 / 9 | 9 / 0 / 0 / 9 |
| single_well | 9 / 4 / 4 / 9 | 9 / 3 / 3 / 9 | 9 / 2 / 2 / 9 | 9 / 4 / 4 / 8 | 9 / 1 / 1 / 9 | 9 / 3 / 3 / 8 |
| cue_driven | 2 / 5 / 7 / 7 | 3 / 3 / 6 / 5 | 7 / 1 / 2 / 2 | 8 / 1 / 1 / 1 | 9 / 0 / 0 / 0 | 9 / 0 / 0 / 0 |
| slope_barrier | 7 / 9 / 7 / 2 | 5 / 9 / 6 / 2 | 7 / 9 / 7 / 2 | 2 / 9 / 2 / 6 | 0 / 9 / 1 / 5 | 0 / 9 / 0 / 5 |
| line | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 4 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Median absolute error of the found bottoms / ridges at the headline tolerance:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0.0622 / 0.204 | 0.0903 / 0.159 | 0.0371 / 0.0454 | 0.0677 / 0.153 | 0.0335 / 0.0812 | 0.0262 / 0.068 |
| two_wells_deepening | 0.149 / 0.24 | 0.142 / 0.0527 | 0.11 / 0.198 | 0.0603 / 0.185 | 0.0934 / 0.113 | 0.11 / 0.0982 |
| single_well | 0.0911 / none | 0.127 / none | 0.0864 / none | 0.141 / none | 0.0484 / none | 0.0831 / none |
| cue_driven | 0.0878 / none | 0.138 / none | 0.065 / none | 0.0883 / none | 0.0818 / none | 0.0496 / none |
| slope_barrier | 0.0978 / 0.133 | 0.187 / none | 0.194 / 0.116 | 0.156 / 0.141 | 0.119 / 0.0406 | 0.0876 / 0.0928 |
| line | none / none | none / none | none / none | none / none | none / none | none / none |

Between tolerances 0.15 and 0.35, the share of fits that invented or missed a stable point changes by up to 0.56.

Where the data reach: the median widest empty stretch of the binned range, and the fits whose mapped true ridge lies inside it.

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0.176 / 0 of 9 | 0 / 3 of 9 | 0 / 3 of 9 | 0 / 4 of 9 | 0.731 / 8 of 9 | 1.32 / 8 of 9 |
| two_wells_deepening | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 1 of 9 | 0.303 / 5 of 9 | 0.52 / 7 of 9 | 1.34 / 7 of 9 |
| single_well | 0 | 0 | 0 | 0 | 0 | 0 |
| cue_driven | 0 | 0 | 0 | 0.323 | 0.887 | 1.41 |
| slope_barrier | 0 / 1 of 9 | 0 / 1 of 9 | 0 / 1 of 9 | 0.315 / 4 of 9 | 0.77 / 5 of 9 | 1.3 / 9 of 9 |
| line | 0 | 0 | 0 | 0 | 0.415 | 0.437 |

### A-plus, light off at the end of full power

Match tolerance 0.25:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 7 / 9 / 0 | 2 / 5 / 7 / 1 | 1 / 5 / 8 / 1 | 4 / 4 / 6 / 3 | 9 / 1 / 1 / 7 | 8 / 1 / 0 / 8 |
| two_wells_deepening | 0 / 8 / 9 / 0 | 1 / 6 / 8 / 0 | 2 / 7 / 9 / 0 | 7 / 7 / 7 / 4 | 9 / 3 / 3 / 9 | 8 / 2 / 1 / 6 |
| single_well | 9 / 4 / 4 / 9 | 9 / 2 / 2 / 9 | 9 / 2 / 2 / 9 | 9 / 6 / 6 / 9 | 9 / 2 / 2 / 9 | 9 / 3 / 3 / 8 |
| cue_driven | 1 / 4 / 8 / 8 | 4 / 3 / 5 / 5 | 7 / 3 / 3 / 2 | 8 / 1 / 2 / 1 | 9 / 0 / 0 / 0 | 9 / 0 / 0 / 0 |
| slope_barrier | 8 / 9 / 8 / 1 | 7 / 9 / 8 / 1 | 8 / 9 / 8 / 1 | 2 / 9 / 3 / 7 | 0 / 9 / 2 / 6 | 0 / 9 / 1 / 6 |
| line | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 5 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Match tolerance 0.15:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 8 / 9 / 0 | 2 / 5 / 7 / 1 | 1 / 9 / 9 / 1 | 4 / 5 / 6 / 2 | 9 / 2 / 2 / 5 | 8 / 1 / 0 / 6 |
| two_wells_deepening | 0 / 9 / 9 / 0 | 1 / 8 / 9 / 0 | 2 / 7 / 9 / 0 | 7 / 9 / 9 / 4 | 9 / 7 / 7 / 7 | 8 / 5 / 4 / 5 |
| single_well | 9 / 4 / 4 / 9 | 9 / 4 / 4 / 9 | 9 / 4 / 4 / 9 | 9 / 7 / 7 / 9 | 9 / 3 / 3 / 9 | 9 / 4 / 4 / 8 |
| cue_driven | 1 / 6 / 9 / 8 | 4 / 6 / 6 / 5 | 7 / 4 / 4 / 2 | 8 / 2 / 3 / 1 | 9 / 1 / 1 / 0 | 9 / 0 / 0 / 0 |
| slope_barrier | 8 / 9 / 8 / 0 | 7 / 9 / 8 / 0 | 8 / 9 / 8 / 1 | 2 / 9 / 3 / 5 | 0 / 9 / 3 / 4 | 0 / 9 / 2 / 6 |
| line | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 5 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Match tolerance 0.35:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 6 / 9 / 0 | 2 / 5 / 7 / 1 | 1 / 3 / 8 / 1 | 4 / 2 / 5 / 4 | 9 / 1 / 1 / 9 | 8 / 1 / 0 / 8 |
| two_wells_deepening | 0 / 7 / 9 / 0 | 1 / 5 / 8 / 0 | 2 / 6 / 8 / 0 | 7 / 5 / 5 / 5 | 9 / 1 / 1 / 9 | 8 / 1 / 0 / 8 |
| single_well | 9 / 2 / 2 / 9 | 9 / 2 / 2 / 9 | 9 / 1 / 1 / 9 | 9 / 4 / 4 / 9 | 9 / 0 / 0 / 9 | 9 / 2 / 2 / 8 |
| cue_driven | 1 / 4 / 8 / 8 | 4 / 3 / 5 / 5 | 7 / 2 / 2 / 2 | 8 / 0 / 1 / 1 | 9 / 0 / 0 / 0 | 9 / 0 / 0 / 0 |
| slope_barrier | 8 / 9 / 8 / 1 | 7 / 9 / 8 / 2 | 8 / 9 / 8 / 1 | 2 / 9 / 2 / 7 | 0 / 9 / 1 / 7 | 0 / 9 / 0 / 7 |
| line | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 5 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Median absolute error of the found bottoms / ridges at the headline tolerance:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0.128 / none | 0.0824 / 0.0723 | 0.208 / 0.113 | 0.0568 / 0.122 | 0.0506 / 0.135 | 0.0445 / 0.139 |
| two_wells_deepening | 0.196 / none | 0.135 / none | 0.071 / none | 0.108 / 0.0473 | 0.125 / 0.0525 | 0.106 / 0.0655 |
| single_well | 0.0612 / none | 0.144 / none | 0.081 / none | 0.127 / none | 0.0205 / none | 0.0984 / none |
| cue_driven | 0.111 / none | 0.114 / none | 0.0972 / none | 0.0543 / none | 0.0552 / none | 0.0522 / none |
| slope_barrier | 0.0352 / 0.24 | 0.0673 / 0.242 | 0.132 / 0.075 | 0.0966 / 0.0882 | 0.121 / 0.0615 | 0.0848 / 0.13 |
| line | none / none | none / none | none / none | none / none | none / none | none / none |

Between tolerances 0.15 and 0.35, the share of fits that invented or missed a stable point changes by up to 0.67.

Where the data reach: the median widest empty stretch of the binned range, and the fits whose mapped true ridge lies inside it.

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 |
| two_wells_deepening | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 |
| single_well | 0 | 0 | 0 | 0 | 0 | 0 |
| cue_driven | 0 | 0 | 0 | 0 | 0.341 | 0.993 |
| slope_barrier | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 2 of 9 | 0.264 / 3 of 9 | 0.688 / 5 of 9 |
| line | 0 | 0 | 0 | 0 | 0 | 0 |

### A-plus, light off at the end of the ramp

Match tolerance 0.25:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 6 / 9 / 0 | 5 / 6 / 6 / 2 | 4 / 4 / 5 / 2 | 7 / 4 / 5 / 5 | 9 / 0 / 0 / 8 | 8 / 1 / 0 / 8 |
| two_wells_deepening | 0 / 7 / 9 / 0 | 1 / 6 / 8 / 1 | 2 / 7 / 9 / 1 | 7 / 5 / 5 / 4 | 9 / 1 / 1 / 9 | 9 / 1 / 1 / 9 |
| single_well | 9 / 4 / 4 / 9 | 9 / 3 / 3 / 9 | 9 / 1 / 1 / 9 | 9 / 6 / 6 / 9 | 9 / 1 / 1 / 9 | 9 / 4 / 4 / 8 |
| cue_driven | 2 / 4 / 7 / 7 | 6 / 5 / 6 / 3 | 7 / 2 / 2 / 2 | 9 / 3 / 3 / 0 | 9 / 0 / 0 / 0 | 9 / 0 / 0 / 0 |
| slope_barrier | 8 / 9 / 8 / 1 | 4 / 9 / 6 / 2 | 8 / 9 / 8 / 1 | 2 / 9 / 3 / 5 | 0 / 9 / 2 / 6 | 0 / 9 / 1 / 5 |
| line | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 5 | 0 / 9 / 0 / 3 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Match tolerance 0.15:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 7 / 9 / 0 | 5 / 7 / 7 / 2 | 4 / 6 / 6 / 0 | 7 / 4 / 5 / 3 | 9 / 2 / 2 / 6 | 8 / 1 / 0 / 6 |
| two_wells_deepening | 0 / 8 / 9 / 0 | 1 / 7 / 8 / 0 | 2 / 7 / 9 / 0 | 7 / 8 / 8 / 4 | 9 / 7 / 7 / 7 | 9 / 4 / 4 / 7 |
| single_well | 9 / 7 / 7 / 9 | 9 / 6 / 6 / 9 | 9 / 4 / 4 / 9 | 9 / 6 / 6 / 9 | 9 / 4 / 4 / 9 | 9 / 5 / 5 / 8 |
| cue_driven | 2 / 6 / 9 / 7 | 6 / 6 / 7 / 3 | 7 / 5 / 5 / 2 | 9 / 3 / 3 / 0 | 9 / 1 / 1 / 0 | 9 / 0 / 0 / 0 |
| slope_barrier | 8 / 9 / 8 / 1 | 4 / 9 / 6 / 0 | 8 / 9 / 9 / 1 | 2 / 9 / 4 / 4 | 0 / 9 / 4 / 3 | 0 / 9 / 3 / 5 |
| line | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 5 | 0 / 9 / 0 / 3 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Match tolerance 0.35:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 6 / 9 / 0 | 5 / 4 / 5 / 2 | 4 / 3 / 5 / 2 | 7 / 1 / 3 / 6 | 9 / 0 / 0 / 9 | 8 / 1 / 0 / 8 |
| two_wells_deepening | 0 / 7 / 9 / 0 | 1 / 6 / 8 / 1 | 2 / 5 / 7 / 1 | 7 / 2 / 2 / 6 | 9 / 0 / 0 / 9 | 9 / 0 / 0 / 9 |
| single_well | 9 / 3 / 3 / 9 | 9 / 2 / 2 / 9 | 9 / 1 / 1 / 9 | 9 / 4 / 4 / 9 | 9 / 0 / 0 / 9 | 9 / 3 / 3 / 8 |
| cue_driven | 2 / 3 / 7 / 7 | 6 / 4 / 5 / 3 | 7 / 2 / 2 / 2 | 9 / 1 / 1 / 0 | 9 / 0 / 0 / 0 | 9 / 0 / 0 / 0 |
| slope_barrier | 8 / 9 / 8 / 1 | 4 / 9 / 6 / 4 | 8 / 9 / 8 / 1 | 2 / 9 / 2 / 7 | 0 / 9 / 1 / 9 | 0 / 9 / 0 / 7 |
| line | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 5 | 0 / 9 / 0 / 3 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Median absolute error of the found bottoms / ridges at the headline tolerance:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0.0421 / none | 0.0906 / 0.0552 | 0.0826 / 0.232 | 0.0675 / 0.0976 | 0.0519 / 0.0953 | 0.0358 / 0.0905 |
| two_wells_deepening | 0.181 / none | 0.109 / 0.171 | 0.0727 / 0.244 | 0.0689 / 0.043 | 0.117 / 0.0623 | 0.12 / 0.0226 |
| single_well | 0.176 / none | 0.149 / none | 0.101 / none | 0.0168 / none | 0.0624 / none | 0.0561 / none |
| cue_driven | 0.12 / none | 0.0552 / none | 0.106 / none | 0.0479 / none | 0.0495 / none | 0.0545 / none |
| slope_barrier | 0.047 / 0.122 | 0.0766 / 0.216 | 0.209 / 0.0249 | 0.108 / 0.0891 | 0.14 / 0.161 | 0.106 / 0.107 |
| line | none / none | none / none | none / none | none / none | none / none | none / none |

Between tolerances 0.15 and 0.35, the share of fits that invented or missed a stable point changes by up to 0.78.

Where the data reach: the median widest empty stretch of the binned range, and the fits whose mapped true ridge lies inside it.

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 1 of 9 | 0 / 1 of 9 | 0 / 1 of 9 |
| two_wells_deepening | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 |
| single_well | 0 | 0 | 0 | 0 | 0 | 0 |
| cue_driven | 0 | 0 | 0 | 0 | 0.686 | 1.21 |
| slope_barrier | 0 / 0 of 9 | 0 / 1 of 9 | 0 / 0 of 9 | 0.168 / 3 of 9 | 0.637 / 4 of 9 | 1.09 / 7 of 9 |
| line | 0 | 0 | 0 | 0 | 0 | 0 |

![Fitted drift bins on two_wells at the largest cell count against the true drift, for each fit. grid seed 0, commit b99160b, config hash e1255a1e896c3118.](figures/drift_held_out_small.png)

## Silenced trials by outcome

Pause and rewind as the simple store produces them on the toy, per session (D-89).

| landscape | trials | sigma | silenced | rewind | pause | recover | switch |
|---|---|---|---|---|---|---|---|
| two_wells | 200 | 0.15 | 50 | 17 | 6 | 23 | 4 |
| two_wells | 200 | 0.3 | 50 | 8 | 1 | 26 | 15 |
| two_wells | 200 | 0.5 | 50 | 8 | 4 | 21 | 17 |
| two_wells | 400 | 0.15 | 100 | 37 | 9 | 46 | 8 |
| two_wells | 400 | 0.3 | 100 | 28 | 1 | 40 | 31 |
| two_wells | 400 | 0.5 | 100 | 15 | 6 | 38 | 41 |
| two_wells | 800 | 0.15 | 200 | 72 | 8 | 88 | 32 |
| two_wells | 800 | 0.3 | 200 | 53 | 7 | 86 | 54 |
| two_wells | 800 | 0.5 | 200 | 38 | 10 | 84 | 68 |
| two_wells_deepening | 200 | 0.15 | 50 | 18 | 1 | 25 | 6 |
| two_wells_deepening | 200 | 0.3 | 50 | 13 | 2 | 18 | 17 |
| two_wells_deepening | 200 | 0.5 | 50 | 11 | 2 | 19 | 18 |
| two_wells_deepening | 400 | 0.15 | 100 | 43 | 9 | 31 | 17 |
| two_wells_deepening | 400 | 0.3 | 100 | 33 | 4 | 38 | 25 |
| two_wells_deepening | 400 | 0.5 | 100 | 18 | 4 | 37 | 41 |
| two_wells_deepening | 800 | 0.15 | 200 | 94 | 19 | 62 | 25 |
| two_wells_deepening | 800 | 0.3 | 200 | 54 | 9 | 81 | 56 |
| two_wells_deepening | 800 | 0.5 | 200 | 37 | 10 | 81 | 72 |
| single_well | 200 | 0.15 | 50 | 44 | 6 | 0 | 0 |
| single_well | 200 | 0.3 | 50 | 27 | 8 | 7 | 8 |
| single_well | 200 | 0.5 | 50 | 17 | 6 | 18 | 9 |
| single_well | 400 | 0.15 | 100 | 85 | 11 | 1 | 3 |
| single_well | 400 | 0.3 | 100 | 67 | 10 | 6 | 17 |
| single_well | 400 | 0.5 | 100 | 46 | 9 | 23 | 22 |
| single_well | 800 | 0.15 | 200 | 167 | 24 | 3 | 6 |
| single_well | 800 | 0.3 | 200 | 129 | 32 | 18 | 21 |
| single_well | 800 | 0.5 | 200 | 80 | 10 | 58 | 52 |
| cue_driven | 200 | 0.15 | 50 | 0 | 0 | 50 | 0 |
| cue_driven | 200 | 0.3 | 50 | 0 | 0 | 50 | 0 |
| cue_driven | 200 | 0.5 | 50 | 1 | 0 | 49 | 0 |
| cue_driven | 400 | 0.15 | 100 | 0 | 0 | 100 | 0 |
| cue_driven | 400 | 0.3 | 100 | 0 | 0 | 100 | 0 |
| cue_driven | 400 | 0.5 | 100 | 0 | 0 | 100 | 0 |
| cue_driven | 800 | 0.15 | 200 | 0 | 0 | 200 | 0 |
| cue_driven | 800 | 0.3 | 200 | 0 | 0 | 200 | 0 |
| cue_driven | 800 | 0.5 | 200 | 1 | 0 | 199 | 0 |
| slope_barrier | 200 | 0.15 | 50 | 0 | 0 | 42 | 8 |
| slope_barrier | 200 | 0.3 | 50 | 1 | 0 | 37 | 12 |
| slope_barrier | 200 | 0.5 | 50 | 1 | 0 | 34 | 15 |
| slope_barrier | 400 | 0.15 | 100 | 0 | 0 | 79 | 21 |
| slope_barrier | 400 | 0.3 | 100 | 0 | 0 | 73 | 27 |
| slope_barrier | 400 | 0.5 | 100 | 1 | 0 | 75 | 24 |
| slope_barrier | 800 | 0.15 | 200 | 0 | 0 | 162 | 38 |
| slope_barrier | 800 | 0.3 | 200 | 1 | 0 | 153 | 46 |
| slope_barrier | 800 | 0.5 | 200 | 1 | 0 | 131 | 68 |
| line | 200 | 0.15 | 50 | 31 | 6 | 9 | 4 |
| line | 200 | 0.3 | 50 | 24 | 2 | 11 | 13 |
| line | 200 | 0.5 | 50 | 11 | 2 | 21 | 16 |
| line | 400 | 0.15 | 100 | 65 | 18 | 10 | 7 |
| line | 400 | 0.3 | 100 | 44 | 8 | 27 | 21 |
| line | 400 | 0.5 | 100 | 34 | 8 | 35 | 23 |
| line | 800 | 0.15 | 200 | 142 | 24 | 19 | 15 |
| line | 800 | 0.3 | 200 | 85 | 12 | 64 | 39 |
| line | 800 | 0.5 | 200 | 61 | 9 | 70 | 60 |

## Margin and lifetime

A margin is a bottom's distance to the ridge over the bottom-to-bottom distance, so the true margins of both landscapes are 0.5. Each cell gives the narrower fitted margin, median over sessions, with the number of fits that had two bottoms and a ridge between them. Lifetimes are the median first-passage time between the bottoms over 1,000 runs from each, capped at 60 s, as the median over the three trial counts with the number of fits that had two bottoms.

### Route A

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0.251 (4) | 0.332 (7) | 0.451 (5) | 0.403 (8) | 0.449 (9) | 0.476 (9) |
| two_wells_deepening | 0.28 (2) | 0.315 (4) | 0.367 (3) | 0.438 (7) | 0.431 (9) | 0.458 (9) |

| landscape | sigma | true | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|---|---|
| two_wells | 0.15 | 60 | 2.37 (1) | 3.16 (2) | 4.26 (2) | 3.01 (3) | 25.6 (3) | 60 (3) |
| two_wells | 0.3 | 60 | 1.88 (2) | 2.53 (3) | 2.08 (2) | 5.57 (2) | 13.3 (3) | 60 (3) |
| two_wells | 0.5 | 29.1 | 1.42 (1) | 2.43 (2) | 3.74 (1) | 5.58 (3) | 10.3 (3) | 48.2 (3) |
| two_wells_deepening | 0.15 | 60 | 2.72 (1) | 1.84 (2) | 6.24 (2) | 4.55 (3) | 25.4 (3) | 60 (3) |
| two_wells_deepening | 0.3 | 60 | 0.837 (1) | 3.08 (1) | none (0) | 5.8 (3) | 10.8 (3) | 60 (3) |
| two_wells_deepening | 0.5 | 22.2 | none (0) | 1.77 (1) | 3.13 (1) | 5.85 (1) | 4.48 (3) | 19.6 (3) |

### A-plus, light off at the end of full power

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | none (0) | 0.384 (2) | 0.363 (1) | 0.36 (4) | 0.428 (9) | 0.422 (8) |
| two_wells_deepening | none (0) | 0.311 (1) | 0.259 (2) | 0.396 (7) | 0.464 (9) | 0.462 (8) |

| landscape | sigma | true | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|---|---|
| two_wells | 0.15 | 60 | none (0) | 3.08 (1) | none (0) | none (0) | 9.67 (3) | 59.6 (2) |
| two_wells | 0.3 | 60 | none (0) | 3.41 (1) | 1.4 (1) | 3.25 (2) | 6.84 (3) | 39.1 (3) |
| two_wells | 0.5 | 29.1 | none (0) | none (0) | none (0) | 4.79 (2) | 6.89 (3) | 27.5 (3) |
| two_wells_deepening | 0.15 | 60 | none (0) | none (0) | 2.13 (1) | 5.08 (2) | 9.99 (3) | 60 (2) |
| two_wells_deepening | 0.3 | 60 | none (0) | none (0) | none (0) | 4.56 (3) | 7.05 (3) | 27 (3) |
| two_wells_deepening | 0.5 | 22.2 | none (0) | 1.72 (1) | 2.35 (1) | 3.08 (2) | 4.05 (3) | 18.9 (3) |

### A-plus, light off at the end of the ramp

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | none (0) | 0.212 (5) | 0.308 (4) | 0.352 (7) | 0.469 (9) | 0.442 (8) |
| two_wells_deepening | none (0) | 0.472 (1) | 0.403 (2) | 0.381 (7) | 0.45 (9) | 0.484 (9) |

| landscape | sigma | true | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|---|---|
| two_wells | 0.15 | 60 | none (0) | 3.27 (1) | 2.96 (2) | 2.11 (2) | 10.9 (3) | 60 (2) |
| two_wells | 0.3 | 60 | none (0) | 2.3 (2) | 1.51 (1) | 3.52 (2) | 7.67 (3) | 50 (3) |
| two_wells | 0.5 | 29.1 | none (0) | 1.59 (2) | 2.38 (1) | 4.03 (3) | 8.07 (3) | 32.2 (3) |
| two_wells_deepening | 0.15 | 60 | none (0) | none (0) | 2.47 (1) | 3.39 (3) | 12.4 (3) | 60 (3) |
| two_wells_deepening | 0.3 | 60 | none (0) | none (0) | none (0) | 4.67 (3) | 8.4 (3) | 41.8 (3) |
| two_wells_deepening | 0.5 | 22.2 | none (0) | 1.96 (1) | 2.38 (1) | 6.05 (1) | 4.54 (3) | 19 (3) |

## Switching prediction on two_wells

### A, light off at the end of full power

| cells | sessions | scored trials | switched | log-likelihood, store | log-likelihood, single_well | log-likelihood, cue_driven |
|---|---|---|---|---|---|---|
| 10 | 9 | 528 | 133 | -331.6 | -337.5 | -392.5 |
| 15 | 9 | 528 | 133 | -332.1 | -322.7 | -368.9 |
| 20 | 9 | 528 | 133 | -338.9 | -324.2 | -347.0 |
| 40 | 9 | 528 | 133 | -323.8 | -317.2 | -449.6 |
| 100 | 9 | 528 | 133 | -386.5 | -311.7 | -607.5 |
| 400 | 9 | 528 | 133 | -372.6 | -295.6 | -600.9 |

Four-class confusion, pooled per cell count. Each cell gives, for one true class, the trials predicted rewind / pause / recover / switch.

| cells | model | true rewind | true pause | true recover | true switch |
|---|---|---|---|---|---|
| 10 | store | 1 / 0 / 76 / 53 | 1 / 0 / 14 / 12 | 5 / 0 / 140 / 93 | 1 / 0 / 69 / 63 |
| 10 | single_well | 0 / 0 / 45 / 85 | 0 / 0 / 18 / 9 | 0 / 0 / 100 / 138 | 0 / 0 / 60 / 73 |
| 10 | cue_driven | 0 / 0 / 104 / 26 | 0 / 0 / 20 / 7 | 0 / 0 / 185 / 53 | 0 / 0 / 115 / 18 |
| 15 | store | 1 / 0 / 79 / 50 | 0 / 0 / 15 / 12 | 2 / 0 / 141 / 95 | 0 / 0 / 72 / 61 |
| 15 | single_well | 0 / 0 / 68 / 62 | 0 / 0 / 10 / 17 | 0 / 0 / 140 / 98 | 0 / 0 / 66 / 67 |
| 15 | cue_driven | 0 / 0 / 120 / 10 | 0 / 0 / 21 / 6 | 0 / 0 / 218 / 20 | 0 / 0 / 108 / 25 |
| 20 | store | 1 / 0 / 70 / 59 | 0 / 0 / 16 / 11 | 1 / 0 / 126 / 111 | 0 / 0 / 75 / 58 |
| 20 | single_well | 0 / 0 / 60 / 70 | 0 / 0 / 11 / 16 | 0 / 0 / 123 / 115 | 0 / 0 / 60 / 73 |
| 20 | cue_driven | 1 / 0 / 109 / 20 | 1 / 0 / 24 / 2 | 0 / 0 / 208 / 30 | 0 / 0 / 108 / 25 |
| 40 | store | 0 / 0 / 82 / 48 | 0 / 0 / 15 / 12 | 0 / 0 / 153 / 85 | 0 / 0 / 63 / 70 |
| 40 | single_well | 0 / 0 / 76 / 54 | 0 / 0 / 15 / 12 | 0 / 0 / 144 / 94 | 0 / 0 / 64 / 69 |
| 40 | cue_driven | 0 / 0 / 114 / 16 | 0 / 0 / 24 / 3 | 0 / 0 / 214 / 24 | 0 / 0 / 117 / 16 |
| 100 | store | 7 / 0 / 77 / 46 | 1 / 0 / 17 / 9 | 8 / 0 / 152 / 78 | 3 / 0 / 67 / 63 |
| 100 | single_well | 0 / 0 / 80 / 50 | 0 / 0 / 17 / 10 | 0 / 0 / 156 / 82 | 0 / 0 / 73 / 60 |
| 100 | cue_driven | 6 / 0 / 120 / 4 | 0 / 0 / 25 / 2 | 5 / 0 / 229 / 4 | 1 / 0 / 122 / 10 |
| 400 | store | 4 / 0 / 94 / 32 | 2 / 0 / 18 / 7 | 3 / 0 / 189 / 46 | 2 / 0 / 71 / 60 |
| 400 | single_well | 19 / 15 / 71 / 25 | 7 / 3 / 13 / 4 | 26 / 16 / 160 / 36 | 14 / 8 / 61 / 50 |
| 400 | cue_driven | 5 / 1 / 113 / 11 | 0 / 0 / 26 / 1 | 4 / 2 / 216 / 16 | 2 / 2 / 96 / 33 |

| model | decile | mean prediction | observed switch fraction | trials |
|---|---|---|---|---|
| store | 1 | 0.04 | 0.20 | 316 |
| store | 2 | 0.16 | 0.21 | 317 |
| store | 3 | 0.25 | 0.20 | 312 |
| store | 4 | 0.31 | 0.21 | 319 |
| store | 5 | 0.36 | 0.23 | 313 |
| store | 6 | 0.39 | 0.28 | 314 |
| store | 7 | 0.43 | 0.27 | 318 |
| store | 8 | 0.48 | 0.26 | 324 |
| store | 9 | 0.55 | 0.32 | 314 |
| store | 10 | 0.74 | 0.34 | 321 |
| single_well | 1 | 0.10 | 0.18 | 313 |
| single_well | 2 | 0.21 | 0.23 | 314 |
| single_well | 3 | 0.28 | 0.26 | 322 |
| single_well | 4 | 0.32 | 0.19 | 316 |
| single_well | 5 | 0.35 | 0.25 | 305 |
| single_well | 6 | 0.39 | 0.25 | 329 |
| single_well | 7 | 0.41 | 0.25 | 310 |
| single_well | 8 | 0.44 | 0.30 | 316 |
| single_well | 9 | 0.47 | 0.32 | 322 |
| single_well | 10 | 0.55 | 0.31 | 321 |
| cue_driven | 1 | 0.00 | 0.18 | 939 |
| cue_driven | 2 | 0.03 | 0.22 | 311 |
| cue_driven | 3 | 0.05 | 0.18 | 325 |
| cue_driven | 4 | 0.08 | 0.23 | 325 |
| cue_driven | 5 | 0.14 | 0.28 | 313 |
| cue_driven | 6 | 0.20 | 0.34 | 320 |
| cue_driven | 7 | 0.31 | 0.45 | 318 |
| cue_driven | 8 | 0.70 | 0.28 | 317 |

### A, light off at the end of the ramp

| cells | sessions | scored trials | switched | log-likelihood, store | log-likelihood, single_well | log-likelihood, cue_driven |
|---|---|---|---|---|---|---|
| 10 | 9 | 528 | 133 | -334.0 | -338.5 | -390.6 |
| 15 | 9 | 528 | 133 | -325.8 | -318.4 | -362.5 |
| 20 | 9 | 528 | 133 | -345.0 | -329.8 | -341.6 |
| 40 | 9 | 528 | 133 | -321.7 | -312.7 | -431.8 |
| 100 | 9 | 528 | 133 | -350.3 | -290.8 | -585.3 |
| 400 | 9 | 528 | 133 | -336.4 | -266.6 | -584.1 |

Four-class confusion, pooled per cell count. Each cell gives, for one true class, the trials predicted rewind / pause / recover / switch.

| cells | model | true rewind | true pause | true recover | true switch |
|---|---|---|---|---|---|
| 10 | store | 1 / 0 / 71 / 58 | 0 / 0 / 13 / 14 | 4 / 0 / 126 / 108 | 2 / 0 / 60 / 71 |
| 10 | single_well | 0 / 0 / 46 / 84 | 0 / 0 / 17 / 10 | 0 / 0 / 107 / 131 | 0 / 0 / 52 / 81 |
| 10 | cue_driven | 0 / 0 / 104 / 26 | 0 / 0 / 20 / 7 | 0 / 0 / 185 / 53 | 0 / 0 / 115 / 18 |
| 15 | store | 3 / 0 / 74 / 53 | 0 / 0 / 14 / 13 | 1 / 0 / 140 / 97 | 1 / 0 / 62 / 70 |
| 15 | single_well | 0 / 0 / 70 / 60 | 0 / 0 / 13 / 14 | 0 / 0 / 135 / 103 | 0 / 0 / 66 / 67 |
| 15 | cue_driven | 0 / 0 / 120 / 10 | 0 / 0 / 21 / 6 | 0 / 0 / 218 / 20 | 0 / 0 / 108 / 25 |
| 20 | store | 0 / 0 / 60 / 70 | 1 / 0 / 12 / 14 | 0 / 0 / 145 / 93 | 0 / 0 / 70 / 63 |
| 20 | single_well | 0 / 0 / 59 / 71 | 0 / 0 / 8 / 19 | 0 / 0 / 130 / 108 | 0 / 0 / 69 / 64 |
| 20 | cue_driven | 1 / 0 / 109 / 20 | 1 / 0 / 24 / 2 | 0 / 0 / 208 / 30 | 0 / 0 / 108 / 25 |
| 40 | store | 0 / 0 / 68 / 62 | 0 / 0 / 14 / 13 | 0 / 0 / 163 / 75 | 1 / 0 / 56 / 76 |
| 40 | single_well | 0 / 0 / 69 / 61 | 0 / 0 / 13 / 14 | 0 / 0 / 162 / 76 | 0 / 0 / 64 / 69 |
| 40 | cue_driven | 0 / 0 / 114 / 16 | 0 / 0 / 25 / 2 | 0 / 0 / 212 / 26 | 0 / 0 / 114 / 19 |
| 100 | store | 4 / 0 / 70 / 56 | 0 / 0 / 16 / 11 | 8 / 0 / 163 / 67 | 5 / 0 / 52 / 76 |
| 100 | single_well | 0 / 0 / 68 / 62 | 0 / 0 / 14 / 13 | 0 / 0 / 159 / 79 | 0 / 0 / 54 / 79 |
| 100 | cue_driven | 6 / 0 / 114 / 10 | 0 / 0 / 25 / 2 | 5 / 0 / 226 / 7 | 0 / 0 / 110 / 23 |
| 400 | store | 4 / 0 / 68 / 58 | 1 / 0 / 12 / 14 | 3 / 0 / 179 / 56 | 3 / 0 / 53 / 77 |
| 400 | single_well | 28 / 20 / 42 / 40 | 4 / 4 / 9 / 10 | 40 / 25 / 146 / 27 | 23 / 11 / 30 / 69 |
| 400 | cue_driven | 7 / 1 / 104 / 18 | 1 / 1 / 22 / 3 | 10 / 5 / 209 / 14 | 5 / 6 / 81 / 41 |

| model | decile | mean prediction | observed switch fraction | trials |
|---|---|---|---|---|
| store | 1 | 0.04 | 0.11 | 316 |
| store | 2 | 0.16 | 0.18 | 314 |
| store | 3 | 0.25 | 0.20 | 321 |
| store | 4 | 0.32 | 0.24 | 313 |
| store | 5 | 0.36 | 0.23 | 318 |
| store | 6 | 0.40 | 0.30 | 318 |
| store | 7 | 0.45 | 0.26 | 314 |
| store | 8 | 0.51 | 0.31 | 318 |
| store | 9 | 0.59 | 0.28 | 319 |
| store | 10 | 0.80 | 0.41 | 317 |
| single_well | 1 | 0.09 | 0.11 | 315 |
| single_well | 2 | 0.21 | 0.18 | 313 |
| single_well | 3 | 0.28 | 0.21 | 317 |
| single_well | 4 | 0.32 | 0.29 | 321 |
| single_well | 5 | 0.35 | 0.24 | 308 |
| single_well | 6 | 0.39 | 0.25 | 323 |
| single_well | 7 | 0.42 | 0.26 | 307 |
| single_well | 8 | 0.45 | 0.32 | 329 |
| single_well | 9 | 0.49 | 0.30 | 315 |
| single_well | 10 | 0.60 | 0.36 | 320 |
| cue_driven | 1 | 0.00 | 0.18 | 947 |
| cue_driven | 2 | 0.03 | 0.19 | 309 |
| cue_driven | 3 | 0.05 | 0.18 | 318 |
| cue_driven | 4 | 0.08 | 0.22 | 323 |
| cue_driven | 5 | 0.15 | 0.28 | 318 |
| cue_driven | 6 | 0.21 | 0.38 | 316 |
| cue_driven | 7 | 0.34 | 0.44 | 319 |
| cue_driven | 8 | 0.72 | 0.31 | 318 |

### A-plus, light off at the end of full power

| cells | sessions | scored trials | switched | log-likelihood, store | log-likelihood, single_well | log-likelihood, cue_driven |
|---|---|---|---|---|---|---|
| 10 | 9 | 528 | 133 | -323.9 | -334.3 | -327.7 |
| 15 | 9 | 528 | 133 | -323.7 | -320.4 | -290.5 |
| 20 | 9 | 528 | 133 | -325.3 | -321.5 | -294.4 |
| 40 | 9 | 528 | 133 | -318.2 | -315.4 | -303.2 |
| 100 | 9 | 528 | 133 | -320.9 | -309.1 | -296.6 |
| 400 | 9 | 528 | 133 | -300.4 | -288.8 | -283.2 |

Four-class confusion, pooled per cell count. Each cell gives, for one true class, the trials predicted rewind / pause / recover / switch.

| cells | model | true rewind | true pause | true recover | true switch |
|---|---|---|---|---|---|
| 10 | store | 0 / 0 / 74 / 56 | 0 / 0 / 11 / 16 | 0 / 0 / 139 / 99 | 0 / 0 / 70 / 63 |
| 10 | single_well | 0 / 0 / 45 / 85 | 0 / 0 / 16 / 11 | 0 / 0 / 106 / 132 | 0 / 0 / 61 / 72 |
| 10 | cue_driven | 0 / 0 / 104 / 26 | 0 / 0 / 20 / 7 | 0 / 0 / 184 / 54 | 0 / 0 / 109 / 24 |
| 15 | store | 0 / 0 / 78 / 52 | 0 / 0 / 14 / 13 | 3 / 0 / 135 / 100 | 0 / 0 / 68 / 65 |
| 15 | single_well | 0 / 0 / 65 / 65 | 0 / 0 / 10 / 17 | 0 / 0 / 134 / 104 | 0 / 0 / 67 / 66 |
| 15 | cue_driven | 0 / 0 / 120 / 10 | 0 / 0 / 21 / 6 | 0 / 0 / 216 / 22 | 0 / 0 / 105 / 28 |
| 20 | store | 0 / 0 / 60 / 70 | 1 / 0 / 14 / 12 | 0 / 0 / 135 / 103 | 0 / 0 / 65 / 68 |
| 20 | single_well | 0 / 0 / 57 / 73 | 0 / 0 / 7 / 20 | 0 / 0 / 125 / 113 | 0 / 0 / 58 / 75 |
| 20 | cue_driven | 0 / 0 / 108 / 22 | 0 / 0 / 23 / 4 | 0 / 0 / 203 / 35 | 0 / 0 / 102 / 31 |
| 40 | store | 0 / 0 / 91 / 39 | 0 / 0 / 12 / 15 | 0 / 0 / 147 / 91 | 0 / 0 / 71 / 62 |
| 40 | single_well | 0 / 0 / 75 / 55 | 0 / 0 / 15 / 12 | 0 / 0 / 140 / 98 | 0 / 0 / 64 / 69 |
| 40 | cue_driven | 0 / 0 / 113 / 17 | 0 / 0 / 24 / 3 | 0 / 0 / 210 / 28 | 0 / 0 / 109 / 24 |
| 100 | store | 1 / 0 / 84 / 45 | 0 / 0 / 19 / 8 | 2 / 0 / 159 / 77 | 0 / 0 / 71 / 62 |
| 100 | single_well | 0 / 0 / 79 / 51 | 0 / 0 / 18 / 9 | 0 / 0 / 154 / 84 | 0 / 0 / 75 / 58 |
| 100 | cue_driven | 0 / 0 / 115 / 15 | 0 / 0 / 23 / 4 | 0 / 0 / 221 / 17 | 0 / 0 / 105 / 28 |
| 400 | store | 2 / 1 / 93 / 34 | 1 / 0 / 21 / 5 | 5 / 6 / 183 / 44 | 1 / 1 / 77 / 54 |
| 400 | single_well | 11 / 9 / 81 / 29 | 4 / 2 / 17 / 4 | 11 / 8 / 174 / 45 | 6 / 4 / 66 / 57 |
| 400 | cue_driven | 9 / 5 / 87 / 29 | 4 / 0 / 19 / 4 | 15 / 6 / 179 / 38 | 11 / 4 / 61 / 57 |

| model | decile | mean prediction | observed switch fraction | trials |
|---|---|---|---|---|
| store | 1 | 0.10 | 0.17 | 317 |
| store | 2 | 0.21 | 0.23 | 312 |
| store | 3 | 0.28 | 0.22 | 314 |
| store | 4 | 0.32 | 0.21 | 311 |
| store | 5 | 0.35 | 0.22 | 326 |
| store | 6 | 0.38 | 0.29 | 313 |
| store | 7 | 0.41 | 0.23 | 324 |
| store | 8 | 0.44 | 0.26 | 311 |
| store | 9 | 0.49 | 0.30 | 320 |
| store | 10 | 0.62 | 0.38 | 320 |
| single_well | 1 | 0.11 | 0.18 | 316 |
| single_well | 2 | 0.21 | 0.23 | 317 |
| single_well | 3 | 0.28 | 0.26 | 318 |
| single_well | 4 | 0.32 | 0.20 | 305 |
| single_well | 5 | 0.35 | 0.24 | 324 |
| single_well | 6 | 0.38 | 0.24 | 310 |
| single_well | 7 | 0.41 | 0.23 | 319 |
| single_well | 8 | 0.44 | 0.29 | 319 |
| single_well | 9 | 0.47 | 0.34 | 322 |
| single_well | 10 | 0.53 | 0.31 | 318 |
| cue_driven | 1 | 0.05 | 0.10 | 309 |
| cue_driven | 2 | 0.11 | 0.16 | 318 |
| cue_driven | 3 | 0.15 | 0.15 | 313 |
| cue_driven | 4 | 0.18 | 0.22 | 327 |
| cue_driven | 5 | 0.20 | 0.26 | 309 |
| cue_driven | 6 | 0.23 | 0.27 | 323 |
| cue_driven | 7 | 0.26 | 0.30 | 318 |
| cue_driven | 8 | 0.31 | 0.33 | 313 |
| cue_driven | 9 | 0.39 | 0.43 | 321 |
| cue_driven | 10 | 0.59 | 0.30 | 317 |

### A-plus, light off at the end of the ramp

| cells | sessions | scored trials | switched | log-likelihood, store | log-likelihood, single_well | log-likelihood, cue_driven |
|---|---|---|---|---|---|---|
| 10 | 9 | 528 | 133 | -326.7 | -335.6 | -329.0 |
| 15 | 9 | 528 | 133 | -318.4 | -316.7 | -289.3 |
| 20 | 9 | 528 | 133 | -333.3 | -326.9 | -296.0 |
| 40 | 9 | 528 | 133 | -313.4 | -311.3 | -299.3 |
| 100 | 9 | 528 | 133 | -304.2 | -289.9 | -279.7 |
| 400 | 9 | 528 | 133 | -279.6 | -262.9 | -261.9 |

Four-class confusion, pooled per cell count. Each cell gives, for one true class, the trials predicted rewind / pause / recover / switch.

| cells | model | true rewind | true pause | true recover | true switch |
|---|---|---|---|---|---|
| 10 | store | 1 / 0 / 62 / 67 | 0 / 0 / 12 / 15 | 2 / 0 / 128 / 108 | 1 / 0 / 63 / 69 |
| 10 | single_well | 0 / 0 / 45 / 85 | 0 / 0 / 17 / 10 | 0 / 0 / 112 / 126 | 0 / 0 / 54 / 79 |
| 10 | cue_driven | 0 / 0 / 104 / 26 | 0 / 0 / 20 / 7 | 0 / 0 / 185 / 53 | 0 / 0 / 109 / 24 |
| 15 | store | 2 / 0 / 75 / 53 | 0 / 0 / 15 / 12 | 2 / 0 / 142 / 94 | 1 / 0 / 63 / 69 |
| 15 | single_well | 0 / 0 / 68 / 62 | 0 / 0 / 12 / 15 | 0 / 0 / 140 / 98 | 0 / 0 / 65 / 68 |
| 15 | cue_driven | 0 / 0 / 120 / 10 | 0 / 0 / 21 / 6 | 0 / 0 / 216 / 22 | 0 / 0 / 105 / 28 |
| 20 | store | 0 / 0 / 56 / 74 | 1 / 0 / 11 / 15 | 0 / 0 / 138 / 100 | 0 / 0 / 70 / 63 |
| 20 | single_well | 0 / 0 / 59 / 71 | 0 / 0 / 8 / 19 | 0 / 0 / 125 / 113 | 0 / 0 / 65 / 68 |
| 20 | cue_driven | 0 / 0 / 107 / 23 | 0 / 0 / 22 / 5 | 0 / 0 / 204 / 34 | 0 / 0 / 101 / 32 |
| 40 | store | 0 / 0 / 69 / 61 | 0 / 0 / 15 / 12 | 0 / 0 / 160 / 78 | 1 / 0 / 57 / 75 |
| 40 | single_well | 0 / 0 / 71 / 59 | 0 / 0 / 13 / 14 | 0 / 0 / 158 / 80 | 0 / 0 / 66 / 67 |
| 40 | cue_driven | 0 / 0 / 109 / 21 | 0 / 0 / 24 / 3 | 0 / 0 / 207 / 31 | 0 / 0 / 101 / 32 |
| 100 | store | 2 / 0 / 69 / 59 | 0 / 0 / 15 / 12 | 2 / 0 / 163 / 73 | 2 / 0 / 49 / 82 |
| 100 | single_well | 0 / 0 / 67 / 63 | 0 / 0 / 14 / 13 | 0 / 0 / 156 / 82 | 0 / 0 / 55 / 78 |
| 100 | cue_driven | 1 / 0 / 109 / 20 | 0 / 0 / 22 / 5 | 0 / 0 / 219 / 19 | 0 / 0 / 87 / 46 |
| 400 | store | 3 / 1 / 66 / 60 | 2 / 0 / 14 / 11 | 7 / 7 / 183 / 41 | 3 / 2 / 42 / 86 |
| 400 | single_well | 25 / 14 / 48 / 43 | 4 / 2 / 10 / 11 | 26 / 18 / 161 / 33 | 16 / 8 / 32 / 77 |
| 400 | cue_driven | 21 / 17 / 61 / 31 | 2 / 1 / 16 / 8 | 28 / 8 / 175 / 27 | 17 / 12 / 36 / 68 |

| model | decile | mean prediction | observed switch fraction | trials |
|---|---|---|---|---|
| store | 1 | 0.08 | 0.10 | 316 |
| store | 2 | 0.20 | 0.18 | 316 |
| store | 3 | 0.27 | 0.19 | 312 |
| store | 4 | 0.32 | 0.23 | 320 |
| store | 5 | 0.36 | 0.28 | 314 |
| store | 6 | 0.40 | 0.24 | 319 |
| store | 7 | 0.43 | 0.26 | 317 |
| store | 8 | 0.47 | 0.31 | 320 |
| store | 9 | 0.53 | 0.27 | 317 |
| store | 10 | 0.70 | 0.45 | 317 |
| single_well | 1 | 0.09 | 0.10 | 316 |
| single_well | 2 | 0.21 | 0.17 | 317 |
| single_well | 3 | 0.28 | 0.23 | 315 |
| single_well | 4 | 0.32 | 0.29 | 316 |
| single_well | 5 | 0.35 | 0.23 | 320 |
| single_well | 6 | 0.39 | 0.23 | 315 |
| single_well | 7 | 0.41 | 0.28 | 313 |
| single_well | 8 | 0.45 | 0.32 | 321 |
| single_well | 9 | 0.49 | 0.27 | 311 |
| single_well | 10 | 0.59 | 0.38 | 324 |
| cue_driven | 1 | 0.04 | 0.07 | 314 |
| cue_driven | 2 | 0.10 | 0.13 | 315 |
| cue_driven | 3 | 0.13 | 0.16 | 322 |
| cue_driven | 4 | 0.17 | 0.21 | 308 |
| cue_driven | 5 | 0.19 | 0.24 | 323 |
| cue_driven | 6 | 0.22 | 0.26 | 310 |
| cue_driven | 7 | 0.26 | 0.32 | 323 |
| cue_driven | 8 | 0.31 | 0.36 | 319 |
| cue_driven | 9 | 0.41 | 0.44 | 315 |
| cue_driven | 10 | 0.62 | 0.34 | 319 |

![Calibration of the predicted switch probability on two_wells, store and both rivals, per variant. grid seed 0, commit b99160b, config hash e1255a1e896c3118.](figures/calibration_matched_small.png)

## Laser threshold sweep

Rule C6 on 100 noisy fake traces per kind and noise level. At its default thresholds (10%, 90%, 0.1 mW, 2 ms):

| noise | kind | no whole light | onset_s error | full_end_s error | off_s error | peak_mw error | rises error |
|---|---|---|---|---|---|---|---|
| default | sinusoid | 0 | 0.0026 | 0.0375 | 0.0579 | 0.03772 | 0 |
| default | step | 0 | 0 | 0.03665 | 0.0405 | 0.1609 | 0 |
| stress | sinusoid | 0 | 0.0027 | 0.014 | 0.0581 | 0.1739 | 0 |
| stress | step | 0 | 0 | 0.0299 | 0.0416 | 0.6927 | 0 |

The rise count's median absolute error against the rise wait:

| noise | kind | 0 ms | 1 ms | 2 ms | 4 ms | 6 ms | 8 ms | 10 ms | 12 ms |
|---|---|---|---|---|---|---|---|---|---|
| default | step | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| default | sinusoid | 0 | 0 | 0 | 0 | 27 | 32 | 35 | 36 |
| stress | step | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| stress | sinusoid | 1 | 0 | 0 | 0 | 27 | 32 | 35 | 36 |

The rise-wait grid, 0, 1, 2, 4, 6, 8, 10 and 12 ms, brackets the toy's 5.1 ms and Li's 9.4 ms below the 10% line per cycle (D-86).

The stress level applies Li's plateau 95th percentile in the same way as the default: the noise grows with power and reaches it at the 12 mW peak (D-87).

## Observations on this draft

### Route A

- At the headline tolerance, Route A found every bottom of two_wells and invented none in 2 of 9, 6 of 9, 5 of 9, 7 of 9, 9 of 9, 9 of 9 sessions at 10, 15, 20, 40, 100, 400 cells.
- On cue_driven, Route A invented at least one stable point in 12 of 54 fits across all cell counts.
- On line, Route A invented at least one stable point in 54 of 54 fits across all cell counts.
- On slope_barrier, Route A invented at least one stable point in 54 of 54 fits across all cell counts.
- A proposal: the rescaled projection of the rivals' undisturbed trials ends in two clusters, one per side, and the binned drift reads each cluster as a well, while a wall the ball rests against looks the same as an interior stable point.
- At 100 cells, the true ridge of two_wells lies in the widest empty stretch of the binned range in 8 of 9 sessions, so the fitted ridge and the drift around it are the spline's interpolation.
- At 400 cells, the true ridge of two_wells lies in the widest empty stretch of the binned range in 8 of 9 sessions, so the fitted ridge and the drift around it are the spline's interpolation.
- On two_wells the store's switching log-likelihood is below both rivals' at no cell counts and above both at 10 cell counts.
- The rates move a lot across the match tolerances: 40 of 72 landscape, cell count and measure combinations change by 0.2 or more between 0.15 and 0.35.
- A proposal: the fit often places a point between 0.15 and 0.35 from the truth, so how sharply it locates points is itself a result of this stage.
- On the fake sinusoid at the default noise, the rise count is exact for rise waits of 0, 1, 2, 4 ms and merges cycles from 6 ms.

### A-plus, light off at the end of full power

- At the headline tolerance, A-plus, light off at the end of full power found every bottom of two_wells and invented none in 0 of 9, 2 of 9, 1 of 9, 3 of 9, 8 of 9, 8 of 9 sessions at 10, 15, 20, 40, 100, 400 cells.
- On cue_driven, A-plus, light off at the end of full power invented at least one stable point in 11 of 54 fits across all cell counts.
- On line, A-plus, light off at the end of full power invented at least one stable point in 54 of 54 fits across all cell counts.
- On slope_barrier, A-plus, light off at the end of full power invented at least one stable point in 54 of 54 fits across all cell counts.
- At 100 cells, the true ridge of two_wells lies in no empty stretch of the binned range in any of 9 sessions.
- At 400 cells, the true ridge of two_wells lies in no empty stretch of the binned range in any of 9 sessions.
- On two_wells the store's switching log-likelihood is below both rivals' at 15, 20, 40, 100, 400 cell counts and above both at 10 cell counts.
- The rates move a lot across the match tolerances: 31 of 72 landscape, cell count and measure combinations change by 0.2 or more between 0.15 and 0.35.

### A-plus, light off at the end of the ramp

- At the headline tolerance, A-plus, light off at the end of the ramp found every bottom of two_wells and invented none in 0 of 9, 3 of 9, 4 of 9, 4 of 9, 9 of 9, 8 of 9 sessions at 10, 15, 20, 40, 100, 400 cells.
- On cue_driven, A-plus, light off at the end of the ramp invented at least one stable point in 14 of 54 fits across all cell counts.
- On line, A-plus, light off at the end of the ramp invented at least one stable point in 54 of 54 fits across all cell counts.
- On slope_barrier, A-plus, light off at the end of the ramp invented at least one stable point in 54 of 54 fits across all cell counts.
- At 100 cells, the true ridge of two_wells lies in the widest empty stretch of the binned range in 1 of 9 sessions, so the fitted ridge and the drift around it are the spline's interpolation.
- At 400 cells, the true ridge of two_wells lies in the widest empty stretch of the binned range in 1 of 9 sessions, so the fitted ridge and the drift around it are the spline's interpolation.
- On two_wells the store's switching log-likelihood is below both rivals' at 15, 20, 40, 100, 400 cell counts and above both at 10 cell counts.
- The rates move a lot across the match tolerances: 38 of 72 landscape, cell count and measure combinations change by 0.2 or more between 0.15 and 0.35.

Between the fits: A-plus puts the ridge of two_wells inside the data, but at 10 to 40 cells it finds both bottoms in fewer sessions than Route A, and it still invents wells on the rivals. On switching, the cue_driven rival is refitted on the same pooled pairs as the store, and the silenced trials' recovery phases drift towards their cued side, which a drift by side describes. Both are proposals.

With the runs classified like the truth, the mean predicted switch probability on two_wells lies between 0.15 and 0.39 across models and variants, against an observed switch fraction of 0.25 on the scored trials. In the run at dd6f1d6, before D-91, every run that ended across the reference counted as a switch, and the predictions lay between 0.44 and 0.49 against 0.26.

The models rarely name rewind or pause as a trial's most likely class: across variants and cell counts, they predict it for 1% to 5% of the scored trials, while 30% of them truly ended so. A proposal: runs that start near the middle spread out over the second before the go cue, so few of them stay within 0.2 of the start or of zero.

## Decision recommendations

| decision | what | recommended value | criterion | support |
|---|---|---|---|---|
| 1 | time bin width | pending the full grid |  |  |
| 2 | training and projection fractions | pending the full grid |  |  |
| 3 | late-delay window | pending the full grid |  |  |
| 4 | the score and the rule for beating both rivals | not the toy's to settle |  |  |
| 5 | minimum units recording a trial | pending the full grid |  |  |
| 6 | which moment counts as light off | pending the full grid |  |  |
| 7 | the 0.1 mW trials | not the toy's to settle |  |  |
| 8 | read window after light off | pending the full grid |  |  |
| 9 | the four thresholds of rule C6 | pending the full grid |  |  |
| 10 | cell types in the store's variable | pending the full grid |  |  |

## Four-class confusion of the store per grid cell

Each cell gives, for one true class, the scored trials the store predicted rewind / pause / recover / switch. The rivals' confusions per grid cell are in the records.

### A, light off at the end of full power

| cells | trials | sigma | scored | true rewind | true pause | true recover | true switch |
|---|---|---|---|---|---|---|---|
| 10 | 200 | 0.15 | 26 | 0 / 0 / 8 / 2 | 0 / 0 / 1 / 1 | 0 / 0 / 12 / 1 | 0 / 0 / 1 / 0 |
| 10 | 200 | 0.3 | 26 | 1 / 0 / 2 / 1 | 0 / 0 / 0 / 1 | 2 / 0 / 8 / 5 | 0 / 0 / 2 / 4 |
| 10 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 0 / 0 / 2 / 0 | 0 / 0 / 9 / 2 | 0 / 0 / 7 / 3 |
| 10 | 400 | 0.15 | 50 | 0 / 0 / 12 / 5 | 1 / 0 / 2 / 4 | 0 / 0 / 11 / 12 | 1 / 0 / 0 / 2 |
| 10 | 400 | 0.3 | 50 | 0 / 0 / 6 / 3 | 0 / 0 / 1 / 0 | 0 / 0 / 13 / 10 | 0 / 0 / 10 / 7 |
| 10 | 400 | 0.5 | 50 | 0 / 0 / 3 / 3 | 0 / 0 / 1 / 3 | 0 / 0 / 16 / 5 | 0 / 0 / 7 / 12 |
| 10 | 800 | 0.15 | 100 | 0 / 0 / 21 / 12 | 0 / 0 / 0 / 2 | 0 / 0 / 26 / 21 | 0 / 0 / 10 / 8 |
| 10 | 800 | 0.3 | 100 | 0 / 0 / 10 / 16 | 0 / 0 / 4 / 1 | 3 / 0 / 22 / 22 | 0 / 0 / 13 / 9 |
| 10 | 800 | 0.5 | 100 | 0 / 0 / 13 / 9 | 0 / 0 / 3 / 0 | 0 / 0 / 23 / 15 | 0 / 0 / 19 / 18 |
| 15 | 200 | 0.15 | 26 | 0 / 0 / 6 / 4 | 0 / 0 / 1 / 1 | 0 / 0 / 10 / 3 | 0 / 0 / 1 / 0 |
| 15 | 200 | 0.3 | 26 | 0 / 0 / 3 / 1 | 0 / 0 / 1 / 0 | 1 / 0 / 10 / 4 | 0 / 0 / 3 / 3 |
| 15 | 200 | 0.5 | 26 | 1 / 0 / 2 / 0 | 0 / 0 / 1 / 1 | 1 / 0 / 6 / 4 | 0 / 0 / 6 / 4 |
| 15 | 400 | 0.15 | 50 | 0 / 0 / 10 / 7 | 0 / 0 / 2 / 5 | 0 / 0 / 12 / 11 | 0 / 0 / 1 / 2 |
| 15 | 400 | 0.3 | 50 | 0 / 0 / 5 / 4 | 0 / 0 / 1 / 0 | 0 / 0 / 14 / 9 | 0 / 0 / 10 / 7 |
| 15 | 400 | 0.5 | 50 | 0 / 0 / 4 / 2 | 0 / 0 / 3 / 1 | 0 / 0 / 8 / 13 | 0 / 0 / 9 / 10 |
| 15 | 800 | 0.15 | 100 | 0 / 0 / 20 / 13 | 0 / 0 / 1 / 1 | 0 / 0 / 32 / 15 | 0 / 0 / 11 / 7 |
| 15 | 800 | 0.3 | 100 | 0 / 0 / 14 / 12 | 0 / 0 / 2 / 3 | 0 / 0 / 29 / 18 | 0 / 0 / 12 / 10 |
| 15 | 800 | 0.5 | 100 | 0 / 0 / 15 / 7 | 0 / 0 / 3 / 0 | 0 / 0 / 20 / 18 | 0 / 0 / 19 / 18 |
| 20 | 200 | 0.15 | 26 | 1 / 0 / 8 / 1 | 0 / 0 / 1 / 1 | 1 / 0 / 7 / 5 | 0 / 0 / 0 / 1 |
| 20 | 200 | 0.3 | 26 | 0 / 0 / 2 / 2 | 0 / 0 / 1 / 0 | 0 / 0 / 7 / 8 | 0 / 0 / 4 / 2 |
| 20 | 200 | 0.5 | 26 | 0 / 0 / 2 / 1 | 0 / 0 / 2 / 0 | 0 / 0 / 7 / 4 | 0 / 0 / 6 / 4 |
| 20 | 400 | 0.15 | 50 | 0 / 0 / 6 / 11 | 0 / 0 / 5 / 2 | 0 / 0 / 13 / 10 | 0 / 0 / 2 / 1 |
| 20 | 400 | 0.3 | 50 | 0 / 0 / 3 / 6 | 0 / 0 / 1 / 0 | 0 / 0 / 16 / 7 | 0 / 0 / 10 / 7 |
| 20 | 400 | 0.5 | 50 | 0 / 0 / 3 / 3 | 0 / 0 / 1 / 3 | 0 / 0 / 9 / 12 | 0 / 0 / 10 / 9 |
| 20 | 800 | 0.15 | 100 | 0 / 0 / 18 / 15 | 0 / 0 / 1 / 1 | 0 / 0 / 22 / 25 | 0 / 0 / 10 / 8 |
| 20 | 800 | 0.3 | 100 | 0 / 0 / 14 / 12 | 0 / 0 / 2 / 3 | 0 / 0 / 25 / 22 | 0 / 0 / 10 / 12 |
| 20 | 800 | 0.5 | 100 | 0 / 0 / 14 / 8 | 0 / 0 / 2 / 1 | 0 / 0 / 20 / 18 | 0 / 0 / 23 / 14 |
| 40 | 200 | 0.15 | 26 | 0 / 0 / 7 / 3 | 0 / 0 / 1 / 1 | 0 / 0 / 10 / 3 | 0 / 0 / 1 / 0 |
| 40 | 200 | 0.3 | 26 | 0 / 0 / 1 / 3 | 0 / 0 / 0 / 1 | 0 / 0 / 10 / 5 | 0 / 0 / 3 / 3 |
| 40 | 200 | 0.5 | 26 | 0 / 0 / 3 / 0 | 0 / 0 / 2 / 0 | 0 / 0 / 5 / 6 | 0 / 0 / 6 / 4 |
| 40 | 400 | 0.15 | 50 | 0 / 0 / 7 / 10 | 0 / 0 / 4 / 3 | 0 / 0 / 14 / 9 | 0 / 0 / 1 / 2 |
| 40 | 400 | 0.3 | 50 | 0 / 0 / 5 / 4 | 0 / 0 / 1 / 0 | 0 / 0 / 16 / 7 | 0 / 0 / 8 / 9 |
| 40 | 400 | 0.5 | 50 | 0 / 0 / 5 / 1 | 0 / 0 / 2 / 2 | 0 / 0 / 19 / 2 | 0 / 0 / 11 / 8 |
| 40 | 800 | 0.15 | 100 | 0 / 0 / 23 / 10 | 0 / 0 / 2 / 0 | 0 / 0 / 26 / 21 | 0 / 0 / 7 / 11 |
| 40 | 800 | 0.3 | 100 | 0 / 0 / 16 / 10 | 0 / 0 / 1 / 4 | 0 / 0 / 32 / 15 | 0 / 0 / 11 / 11 |
| 40 | 800 | 0.5 | 100 | 0 / 0 / 15 / 7 | 0 / 0 / 2 / 1 | 0 / 0 / 21 / 17 | 0 / 0 / 15 / 22 |
| 100 | 200 | 0.15 | 26 | 1 / 0 / 6 / 3 | 0 / 0 / 1 / 1 | 0 / 0 / 8 / 5 | 0 / 0 / 1 / 0 |
| 100 | 200 | 0.3 | 26 | 0 / 0 / 3 / 1 | 0 / 0 / 1 / 0 | 0 / 0 / 12 / 3 | 0 / 0 / 4 / 2 |
| 100 | 200 | 0.5 | 26 | 0 / 0 / 2 / 1 | 1 / 0 / 1 / 0 | 0 / 0 / 7 / 4 | 1 / 0 / 3 / 6 |
| 100 | 400 | 0.15 | 50 | 0 / 0 / 11 / 6 | 0 / 0 / 5 / 2 | 0 / 0 / 16 / 7 | 0 / 0 / 1 / 2 |
| 100 | 400 | 0.3 | 50 | 0 / 0 / 7 / 2 | 0 / 0 / 1 / 0 | 0 / 0 / 18 / 5 | 0 / 0 / 10 / 7 |
| 100 | 400 | 0.5 | 50 | 0 / 0 / 3 / 3 | 0 / 0 / 2 / 2 | 2 / 0 / 16 / 3 | 0 / 0 / 10 / 9 |
| 100 | 800 | 0.15 | 100 | 4 / 0 / 16 / 13 | 0 / 0 / 1 / 1 | 5 / 0 / 22 / 20 | 2 / 0 / 10 / 6 |
| 100 | 800 | 0.3 | 100 | 1 / 0 / 16 / 9 | 0 / 0 / 3 / 2 | 1 / 0 / 28 / 18 | 0 / 0 / 9 / 13 |
| 100 | 800 | 0.5 | 100 | 1 / 0 / 13 / 8 | 0 / 0 / 2 / 1 | 0 / 0 / 25 / 13 | 0 / 0 / 19 / 18 |
| 400 | 200 | 0.15 | 26 | 0 / 0 / 7 / 3 | 0 / 0 / 2 / 0 | 0 / 0 / 11 / 2 | 0 / 0 / 1 / 0 |
| 400 | 200 | 0.3 | 26 | 0 / 0 / 2 / 2 | 0 / 0 / 1 / 0 | 1 / 0 / 10 / 4 | 0 / 0 / 3 / 3 |
| 400 | 200 | 0.5 | 26 | 0 / 0 / 2 / 1 | 1 / 0 / 1 / 0 | 0 / 0 / 7 / 4 | 0 / 0 / 7 / 3 |
| 400 | 400 | 0.15 | 50 | 0 / 0 / 14 / 3 | 0 / 0 / 3 / 4 | 0 / 0 / 20 / 3 | 0 / 0 / 1 / 2 |
| 400 | 400 | 0.3 | 50 | 1 / 0 / 4 / 4 | 1 / 0 / 0 / 0 | 0 / 0 / 20 / 3 | 1 / 0 / 10 / 6 |
| 400 | 400 | 0.5 | 50 | 0 / 0 / 3 / 3 | 0 / 0 / 3 / 1 | 2 / 0 / 11 / 8 | 0 / 0 / 9 / 10 |
| 400 | 800 | 0.15 | 100 | 1 / 0 / 29 / 3 | 0 / 0 / 2 / 0 | 0 / 0 / 38 / 9 | 0 / 0 / 13 / 5 |
| 400 | 800 | 0.3 | 100 | 1 / 0 / 17 / 8 | 0 / 0 / 3 / 2 | 0 / 0 / 41 / 6 | 0 / 0 / 10 / 12 |
| 400 | 800 | 0.5 | 100 | 1 / 0 / 16 / 5 | 0 / 0 / 3 / 0 | 0 / 0 / 31 / 7 | 1 / 0 / 17 / 19 |

### A, light off at the end of the ramp

| cells | trials | sigma | scored | true rewind | true pause | true recover | true switch |
|---|---|---|---|---|---|---|---|
| 10 | 200 | 0.15 | 26 | 0 / 0 / 8 / 2 | 0 / 0 / 1 / 1 | 0 / 0 / 12 / 1 | 0 / 0 / 1 / 0 |
| 10 | 200 | 0.3 | 26 | 0 / 0 / 1 / 3 | 0 / 0 / 0 / 1 | 0 / 0 / 10 / 5 | 1 / 0 / 2 / 3 |
| 10 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 0 / 0 / 2 / 0 | 0 / 0 / 8 / 3 | 0 / 0 / 5 / 5 |
| 10 | 400 | 0.15 | 50 | 0 / 0 / 10 / 7 | 0 / 0 / 3 / 4 | 1 / 0 / 9 / 13 | 0 / 0 / 2 / 1 |
| 10 | 400 | 0.3 | 50 | 0 / 0 / 5 / 4 | 0 / 0 / 1 / 0 | 0 / 0 / 9 / 14 | 0 / 0 / 9 / 8 |
| 10 | 400 | 0.5 | 50 | 0 / 0 / 2 / 4 | 0 / 0 / 2 / 2 | 0 / 0 / 11 / 10 | 0 / 0 / 4 / 15 |
| 10 | 800 | 0.15 | 100 | 0 / 0 / 18 / 15 | 0 / 0 / 0 / 2 | 0 / 0 / 27 / 20 | 0 / 0 / 10 / 8 |
| 10 | 800 | 0.3 | 100 | 1 / 0 / 15 / 10 | 0 / 0 / 1 / 4 | 3 / 0 / 25 / 19 | 1 / 0 / 9 / 12 |
| 10 | 800 | 0.5 | 100 | 0 / 0 / 11 / 11 | 0 / 0 / 3 / 0 | 0 / 0 / 15 / 23 | 0 / 0 / 18 / 19 |
| 15 | 200 | 0.15 | 26 | 0 / 0 / 6 / 4 | 0 / 0 / 1 / 1 | 0 / 0 / 8 / 5 | 0 / 0 / 0 / 1 |
| 15 | 200 | 0.3 | 26 | 0 / 0 / 3 / 1 | 0 / 0 / 1 / 0 | 1 / 0 / 8 / 6 | 1 / 0 / 2 / 3 |
| 15 | 200 | 0.5 | 26 | 2 / 0 / 1 / 0 | 0 / 0 / 2 / 0 | 0 / 0 / 7 / 4 | 0 / 0 / 3 / 7 |
| 15 | 400 | 0.15 | 50 | 0 / 0 / 11 / 6 | 0 / 0 / 4 / 3 | 0 / 0 / 13 / 10 | 0 / 0 / 3 / 0 |
| 15 | 400 | 0.3 | 50 | 1 / 0 / 2 / 6 | 0 / 0 / 1 / 0 | 0 / 0 / 17 / 6 | 0 / 0 / 9 / 8 |
| 15 | 400 | 0.5 | 50 | 0 / 0 / 4 / 2 | 0 / 0 / 3 / 1 | 0 / 0 / 8 / 13 | 0 / 0 / 9 / 10 |
| 15 | 800 | 0.15 | 100 | 0 / 0 / 17 / 16 | 0 / 0 / 1 / 1 | 0 / 0 / 32 / 15 | 0 / 0 / 11 / 7 |
| 15 | 800 | 0.3 | 100 | 0 / 0 / 14 / 12 | 0 / 0 / 1 / 4 | 0 / 0 / 29 / 18 | 0 / 0 / 11 / 11 |
| 15 | 800 | 0.5 | 100 | 0 / 0 / 16 / 6 | 0 / 0 / 0 / 3 | 0 / 0 / 18 / 20 | 0 / 0 / 14 / 23 |
| 20 | 200 | 0.15 | 26 | 0 / 0 / 4 / 6 | 1 / 0 / 1 / 0 | 0 / 0 / 5 / 8 | 0 / 0 / 1 / 0 |
| 20 | 200 | 0.3 | 26 | 0 / 0 / 3 / 1 | 0 / 0 / 0 / 1 | 0 / 0 / 7 / 8 | 0 / 0 / 5 / 1 |
| 20 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 0 / 0 / 2 / 0 | 0 / 0 / 9 / 2 | 0 / 0 / 5 / 5 |
| 20 | 400 | 0.15 | 50 | 0 / 0 / 8 / 9 | 0 / 0 / 2 / 5 | 0 / 0 / 17 / 6 | 0 / 0 / 1 / 2 |
| 20 | 400 | 0.3 | 50 | 0 / 0 / 3 / 6 | 0 / 0 / 1 / 0 | 0 / 0 / 16 / 7 | 0 / 0 / 10 / 7 |
| 20 | 400 | 0.5 | 50 | 0 / 0 / 3 / 3 | 0 / 0 / 2 / 2 | 0 / 0 / 12 / 9 | 0 / 0 / 9 / 10 |
| 20 | 800 | 0.15 | 100 | 0 / 0 / 12 / 21 | 0 / 0 / 1 / 1 | 0 / 0 / 25 / 22 | 0 / 0 / 9 / 9 |
| 20 | 800 | 0.3 | 100 | 0 / 0 / 15 / 11 | 0 / 0 / 3 / 2 | 0 / 0 / 28 / 19 | 0 / 0 / 11 / 11 |
| 20 | 800 | 0.5 | 100 | 0 / 0 / 11 / 11 | 0 / 0 / 0 / 3 | 0 / 0 / 26 / 12 | 0 / 0 / 19 / 18 |
| 40 | 200 | 0.15 | 26 | 0 / 0 / 5 / 5 | 0 / 0 / 1 / 1 | 0 / 0 / 8 / 5 | 0 / 0 / 0 / 1 |
| 40 | 200 | 0.3 | 26 | 0 / 0 / 0 / 4 | 0 / 0 / 0 / 1 | 0 / 0 / 10 / 5 | 0 / 0 / 3 / 3 |
| 40 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 0 / 0 / 2 / 0 | 0 / 0 / 7 / 4 | 0 / 0 / 4 / 6 |
| 40 | 400 | 0.15 | 50 | 0 / 0 / 9 / 8 | 0 / 0 / 4 / 3 | 0 / 0 / 15 / 8 | 0 / 0 / 1 / 2 |
| 40 | 400 | 0.3 | 50 | 0 / 0 / 6 / 3 | 0 / 0 / 1 / 0 | 0 / 0 / 18 / 5 | 1 / 0 / 9 / 7 |
| 40 | 400 | 0.5 | 50 | 0 / 0 / 1 / 5 | 0 / 0 / 2 / 2 | 0 / 0 / 15 / 6 | 0 / 0 / 4 / 15 |
| 40 | 800 | 0.15 | 100 | 0 / 0 / 16 / 17 | 0 / 0 / 2 / 0 | 0 / 0 / 32 / 15 | 0 / 0 / 11 / 7 |
| 40 | 800 | 0.3 | 100 | 0 / 0 / 17 / 9 | 0 / 0 / 1 / 4 | 0 / 0 / 31 / 16 | 0 / 0 / 11 / 11 |
| 40 | 800 | 0.5 | 100 | 0 / 0 / 13 / 9 | 0 / 0 / 1 / 2 | 0 / 0 / 27 / 11 | 0 / 0 / 13 / 24 |
| 100 | 200 | 0.15 | 26 | 0 / 0 / 5 / 5 | 0 / 0 / 1 / 1 | 0 / 0 / 10 / 3 | 0 / 0 / 0 / 1 |
| 100 | 200 | 0.3 | 26 | 0 / 0 / 2 / 2 | 0 / 0 / 0 / 1 | 1 / 0 / 11 / 3 | 0 / 0 / 2 / 4 |
| 100 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 0 / 0 / 1 / 1 | 0 / 0 / 7 / 4 | 0 / 0 / 4 / 6 |
| 100 | 400 | 0.15 | 50 | 0 / 0 / 9 / 8 | 0 / 0 / 3 / 4 | 1 / 0 / 18 / 4 | 0 / 0 / 3 / 0 |
| 100 | 400 | 0.3 | 50 | 0 / 0 / 5 / 4 | 0 / 0 / 1 / 0 | 0 / 0 / 15 / 8 | 1 / 0 / 8 / 8 |
| 100 | 400 | 0.5 | 50 | 0 / 0 / 2 / 4 | 0 / 0 / 3 / 1 | 2 / 0 / 16 / 3 | 2 / 0 / 2 / 15 |
| 100 | 800 | 0.15 | 100 | 3 / 0 / 20 / 10 | 0 / 0 / 1 / 1 | 2 / 0 / 26 / 19 | 1 / 0 / 9 / 8 |
| 100 | 800 | 0.3 | 100 | 1 / 0 / 15 / 10 | 0 / 0 / 4 / 1 | 2 / 0 / 32 / 13 | 1 / 0 / 10 / 11 |
| 100 | 800 | 0.5 | 100 | 0 / 0 / 11 / 11 | 0 / 0 / 2 / 1 | 0 / 0 / 28 / 10 | 0 / 0 / 14 / 23 |
| 400 | 200 | 0.15 | 26 | 0 / 0 / 4 / 6 | 0 / 0 / 2 / 0 | 0 / 0 / 7 / 6 | 0 / 0 / 0 / 1 |
| 400 | 200 | 0.3 | 26 | 0 / 0 / 2 / 2 | 0 / 0 / 0 / 1 | 1 / 0 / 10 / 4 | 0 / 0 / 2 / 4 |
| 400 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 1 / 0 / 1 / 0 | 0 / 0 / 8 / 3 | 0 / 0 / 4 / 6 |
| 400 | 400 | 0.15 | 50 | 0 / 0 / 12 / 5 | 0 / 0 / 3 / 4 | 0 / 0 / 17 / 6 | 0 / 0 / 2 / 1 |
| 400 | 400 | 0.3 | 50 | 1 / 0 / 4 / 4 | 0 / 0 / 1 / 0 | 0 / 0 / 20 / 3 | 1 / 0 / 9 / 7 |
| 400 | 400 | 0.5 | 50 | 0 / 0 / 2 / 4 | 0 / 0 / 2 / 2 | 2 / 0 / 12 / 7 | 0 / 0 / 5 / 14 |
| 400 | 800 | 0.15 | 100 | 1 / 0 / 20 / 12 | 0 / 0 / 2 / 0 | 0 / 0 / 38 / 9 | 0 / 0 / 9 / 9 |
| 400 | 800 | 0.3 | 100 | 1 / 0 / 15 / 10 | 0 / 0 / 1 / 4 | 0 / 0 / 38 / 9 | 1 / 0 / 8 / 13 |
| 400 | 800 | 0.5 | 100 | 1 / 0 / 8 / 13 | 0 / 0 / 0 / 3 | 0 / 0 / 29 / 9 | 1 / 0 / 14 / 22 |

### A-plus, light off at the end of full power

| cells | trials | sigma | scored | true rewind | true pause | true recover | true switch |
|---|---|---|---|---|---|---|---|
| 10 | 200 | 0.15 | 26 | 0 / 0 / 4 / 6 | 0 / 0 / 1 / 1 | 0 / 0 / 5 / 8 | 0 / 0 / 1 / 0 |
| 10 | 200 | 0.3 | 26 | 0 / 0 / 1 / 3 | 0 / 0 / 0 / 1 | 0 / 0 / 11 / 4 | 0 / 0 / 2 / 4 |
| 10 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 0 / 0 / 2 / 0 | 0 / 0 / 7 / 4 | 0 / 0 / 5 / 5 |
| 10 | 400 | 0.15 | 50 | 0 / 0 / 11 / 6 | 0 / 0 / 2 / 5 | 0 / 0 / 9 / 14 | 0 / 0 / 1 / 2 |
| 10 | 400 | 0.3 | 50 | 0 / 0 / 5 / 4 | 0 / 0 / 1 / 0 | 0 / 0 / 16 / 7 | 0 / 0 / 10 / 7 |
| 10 | 400 | 0.5 | 50 | 0 / 0 / 4 / 2 | 0 / 0 / 1 / 3 | 0 / 0 / 14 / 7 | 0 / 0 / 9 / 10 |
| 10 | 800 | 0.15 | 100 | 0 / 0 / 20 / 13 | 0 / 0 / 1 / 1 | 0 / 0 / 26 / 21 | 0 / 0 / 9 / 9 |
| 10 | 800 | 0.3 | 100 | 0 / 0 / 16 / 10 | 0 / 0 / 0 / 5 | 0 / 0 / 30 / 17 | 0 / 0 / 12 / 10 |
| 10 | 800 | 0.5 | 100 | 0 / 0 / 12 / 10 | 0 / 0 / 3 / 0 | 0 / 0 / 21 / 17 | 0 / 0 / 21 / 16 |
| 15 | 200 | 0.15 | 26 | 0 / 0 / 6 / 4 | 0 / 0 / 1 / 1 | 0 / 0 / 10 / 3 | 0 / 0 / 1 / 0 |
| 15 | 200 | 0.3 | 26 | 0 / 0 / 2 / 2 | 0 / 0 / 1 / 0 | 2 / 0 / 9 / 4 | 0 / 0 / 3 / 3 |
| 15 | 200 | 0.5 | 26 | 0 / 0 / 3 / 0 | 0 / 0 / 1 / 1 | 1 / 0 / 5 / 5 | 0 / 0 / 6 / 4 |
| 15 | 400 | 0.15 | 50 | 0 / 0 / 12 / 5 | 0 / 0 / 3 / 4 | 0 / 0 / 10 / 13 | 0 / 0 / 1 / 2 |
| 15 | 400 | 0.3 | 50 | 0 / 0 / 6 / 3 | 0 / 0 / 0 / 1 | 0 / 0 / 14 / 9 | 0 / 0 / 9 / 8 |
| 15 | 400 | 0.5 | 50 | 0 / 0 / 4 / 2 | 0 / 0 / 3 / 1 | 0 / 0 / 8 / 13 | 0 / 0 / 9 / 10 |
| 15 | 800 | 0.15 | 100 | 0 / 0 / 17 / 16 | 0 / 0 / 1 / 1 | 0 / 0 / 32 / 15 | 0 / 0 / 10 / 8 |
| 15 | 800 | 0.3 | 100 | 0 / 0 / 14 / 12 | 0 / 0 / 2 / 3 | 0 / 0 / 27 / 20 | 0 / 0 / 11 / 11 |
| 15 | 800 | 0.5 | 100 | 0 / 0 / 14 / 8 | 0 / 0 / 2 / 1 | 0 / 0 / 20 / 18 | 0 / 0 / 18 / 19 |
| 20 | 200 | 0.15 | 26 | 0 / 0 / 5 / 5 | 1 / 0 / 1 / 0 | 0 / 0 / 7 / 6 | 0 / 0 / 1 / 0 |
| 20 | 200 | 0.3 | 26 | 0 / 0 / 2 / 2 | 0 / 0 / 1 / 0 | 0 / 0 / 6 / 9 | 0 / 0 / 3 / 3 |
| 20 | 200 | 0.5 | 26 | 0 / 0 / 2 / 1 | 0 / 0 / 2 / 0 | 0 / 0 / 7 / 4 | 0 / 0 / 6 / 4 |
| 20 | 400 | 0.15 | 50 | 0 / 0 / 3 / 14 | 0 / 0 / 2 / 5 | 0 / 0 / 14 / 9 | 0 / 0 / 1 / 2 |
| 20 | 400 | 0.3 | 50 | 0 / 0 / 3 / 6 | 0 / 0 / 1 / 0 | 0 / 0 / 18 / 5 | 0 / 0 / 10 / 7 |
| 20 | 400 | 0.5 | 50 | 0 / 0 / 2 / 4 | 0 / 0 / 1 / 3 | 0 / 0 / 9 / 12 | 0 / 0 / 10 / 9 |
| 20 | 800 | 0.15 | 100 | 0 / 0 / 16 / 17 | 0 / 0 / 2 / 0 | 0 / 0 / 29 / 18 | 0 / 0 / 8 / 10 |
| 20 | 800 | 0.3 | 100 | 0 / 0 / 14 / 12 | 0 / 0 / 2 / 3 | 0 / 0 / 26 / 21 | 0 / 0 / 10 / 12 |
| 20 | 800 | 0.5 | 100 | 0 / 0 / 13 / 9 | 0 / 0 / 2 / 1 | 0 / 0 / 19 / 19 | 0 / 0 / 16 / 21 |
| 40 | 200 | 0.15 | 26 | 0 / 0 / 7 / 3 | 0 / 0 / 0 / 2 | 0 / 0 / 10 / 3 | 0 / 0 / 1 / 0 |
| 40 | 200 | 0.3 | 26 | 0 / 0 / 3 / 1 | 0 / 0 / 0 / 1 | 0 / 0 / 8 / 7 | 0 / 0 / 5 / 1 |
| 40 | 200 | 0.5 | 26 | 0 / 0 / 3 / 0 | 0 / 0 / 2 / 0 | 0 / 0 / 6 / 5 | 0 / 0 / 5 / 5 |
| 40 | 400 | 0.15 | 50 | 0 / 0 / 9 / 8 | 0 / 0 / 3 / 4 | 0 / 0 / 13 / 10 | 0 / 0 / 0 / 3 |
| 40 | 400 | 0.3 | 50 | 0 / 0 / 6 / 3 | 0 / 0 / 1 / 0 | 0 / 0 / 17 / 6 | 0 / 0 / 8 / 9 |
| 40 | 400 | 0.5 | 50 | 0 / 0 / 5 / 1 | 0 / 0 / 2 / 2 | 0 / 0 / 18 / 3 | 0 / 0 / 12 / 7 |
| 40 | 800 | 0.15 | 100 | 0 / 0 / 22 / 11 | 0 / 0 / 1 / 1 | 0 / 0 / 24 / 23 | 0 / 0 / 8 / 10 |
| 40 | 800 | 0.3 | 100 | 0 / 0 / 19 / 7 | 0 / 0 / 1 / 4 | 0 / 0 / 31 / 16 | 0 / 0 / 12 / 10 |
| 40 | 800 | 0.5 | 100 | 0 / 0 / 17 / 5 | 0 / 0 / 2 / 1 | 0 / 0 / 20 / 18 | 0 / 0 / 20 / 17 |
| 100 | 200 | 0.15 | 26 | 0 / 0 / 7 / 3 | 0 / 0 / 1 / 1 | 0 / 0 / 7 / 6 | 0 / 0 / 1 / 0 |
| 100 | 200 | 0.3 | 26 | 0 / 0 / 3 / 1 | 0 / 0 / 1 / 0 | 0 / 0 / 12 / 3 | 0 / 0 / 4 / 2 |
| 100 | 200 | 0.5 | 26 | 0 / 0 / 2 / 1 | 0 / 0 / 2 / 0 | 0 / 0 / 7 / 4 | 0 / 0 / 2 / 8 |
| 100 | 400 | 0.15 | 50 | 0 / 0 / 12 / 5 | 0 / 0 / 5 / 2 | 0 / 0 / 16 / 7 | 0 / 0 / 1 / 2 |
| 100 | 400 | 0.3 | 50 | 0 / 0 / 6 / 3 | 0 / 0 / 1 / 0 | 0 / 0 / 19 / 4 | 0 / 0 / 10 / 7 |
| 100 | 400 | 0.5 | 50 | 0 / 0 / 3 / 3 | 0 / 0 / 2 / 2 | 2 / 0 / 15 / 4 | 0 / 0 / 10 / 9 |
| 100 | 800 | 0.15 | 100 | 0 / 0 / 20 / 13 | 0 / 0 / 1 / 1 | 0 / 0 / 24 / 23 | 0 / 0 / 11 / 7 |
| 100 | 800 | 0.3 | 100 | 0 / 0 / 16 / 10 | 0 / 0 / 3 / 2 | 0 / 0 / 30 / 17 | 0 / 0 / 10 / 12 |
| 100 | 800 | 0.5 | 100 | 1 / 0 / 15 / 6 | 0 / 0 / 3 / 0 | 0 / 0 / 29 / 9 | 0 / 0 / 22 / 15 |
| 400 | 200 | 0.15 | 26 | 0 / 0 / 8 / 2 | 0 / 0 / 2 / 0 | 0 / 0 / 12 / 1 | 0 / 0 / 1 / 0 |
| 400 | 200 | 0.3 | 26 | 0 / 0 / 3 / 1 | 0 / 0 / 1 / 0 | 0 / 0 / 11 / 4 | 0 / 0 / 3 / 3 |
| 400 | 200 | 0.5 | 26 | 0 / 0 / 2 / 1 | 1 / 0 / 1 / 0 | 0 / 0 / 7 / 4 | 0 / 0 / 5 / 5 |
| 400 | 400 | 0.15 | 50 | 0 / 0 / 14 / 3 | 0 / 0 / 4 / 3 | 0 / 0 / 19 / 4 | 0 / 0 / 1 / 2 |
| 400 | 400 | 0.3 | 50 | 1 / 0 / 6 / 2 | 0 / 0 / 1 / 0 | 0 / 0 / 22 / 1 | 0 / 0 / 13 / 4 |
| 400 | 400 | 0.5 | 50 | 0 / 0 / 3 / 3 | 0 / 0 / 3 / 1 | 2 / 0 / 14 / 5 | 0 / 0 / 12 / 7 |
| 400 | 800 | 0.15 | 100 | 0 / 1 / 23 / 9 | 0 / 0 / 2 / 0 | 1 / 6 / 31 / 9 | 0 / 1 / 11 / 6 |
| 400 | 800 | 0.3 | 100 | 0 / 0 / 19 / 7 | 0 / 0 / 4 / 1 | 2 / 0 / 37 / 8 | 0 / 0 / 14 / 8 |
| 400 | 800 | 0.5 | 100 | 1 / 0 / 15 / 6 | 0 / 0 / 3 / 0 | 0 / 0 / 30 / 8 | 1 / 0 / 17 / 19 |

### A-plus, light off at the end of the ramp

| cells | trials | sigma | scored | true rewind | true pause | true recover | true switch |
|---|---|---|---|---|---|---|---|
| 10 | 200 | 0.15 | 26 | 0 / 0 / 3 / 7 | 0 / 0 / 1 / 1 | 0 / 0 / 7 / 6 | 0 / 0 / 1 / 0 |
| 10 | 200 | 0.3 | 26 | 0 / 0 / 1 / 3 | 0 / 0 / 0 / 1 | 0 / 0 / 10 / 5 | 1 / 0 / 2 / 3 |
| 10 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 0 / 0 / 2 / 0 | 0 / 0 / 7 / 4 | 0 / 0 / 5 / 5 |
| 10 | 400 | 0.15 | 50 | 0 / 0 / 6 / 11 | 0 / 0 / 3 / 4 | 0 / 0 / 10 / 13 | 0 / 0 / 2 / 1 |
| 10 | 400 | 0.3 | 50 | 0 / 0 / 5 / 4 | 0 / 0 / 1 / 0 | 0 / 0 / 11 / 12 | 0 / 0 / 5 / 12 |
| 10 | 400 | 0.5 | 50 | 0 / 0 / 4 / 2 | 0 / 0 / 1 / 3 | 0 / 0 / 14 / 7 | 0 / 0 / 5 / 14 |
| 10 | 800 | 0.15 | 100 | 0 / 0 / 18 / 15 | 0 / 0 / 0 / 2 | 0 / 0 / 23 / 24 | 0 / 0 / 12 / 6 |
| 10 | 800 | 0.3 | 100 | 1 / 0 / 14 / 11 | 0 / 0 / 1 / 4 | 2 / 0 / 30 / 15 | 0 / 0 / 13 / 9 |
| 10 | 800 | 0.5 | 100 | 0 / 0 / 10 / 12 | 0 / 0 / 3 / 0 | 0 / 0 / 16 / 22 | 0 / 0 / 18 / 19 |
| 15 | 200 | 0.15 | 26 | 0 / 0 / 7 / 3 | 0 / 0 / 1 / 1 | 0 / 0 / 9 / 4 | 0 / 0 / 0 / 1 |
| 15 | 200 | 0.3 | 26 | 0 / 0 / 3 / 1 | 0 / 0 / 1 / 0 | 2 / 0 / 8 / 5 | 1 / 0 / 2 / 3 |
| 15 | 200 | 0.5 | 26 | 2 / 0 / 1 / 0 | 0 / 0 / 2 / 0 | 0 / 0 / 7 / 4 | 0 / 0 / 5 / 5 |
| 15 | 400 | 0.15 | 50 | 0 / 0 / 11 / 6 | 0 / 0 / 4 / 3 | 0 / 0 / 12 / 11 | 0 / 0 / 2 / 1 |
| 15 | 400 | 0.3 | 50 | 0 / 0 / 2 / 7 | 0 / 0 / 1 / 0 | 0 / 0 / 16 / 7 | 0 / 0 / 9 / 8 |
| 15 | 400 | 0.5 | 50 | 0 / 0 / 4 / 2 | 0 / 0 / 3 / 1 | 0 / 0 / 8 / 13 | 0 / 0 / 9 / 10 |
| 15 | 800 | 0.15 | 100 | 0 / 0 / 18 / 15 | 0 / 0 / 1 / 1 | 0 / 0 / 32 / 15 | 0 / 0 / 11 / 7 |
| 15 | 800 | 0.3 | 100 | 0 / 0 / 14 / 12 | 0 / 0 / 2 / 3 | 0 / 0 / 30 / 17 | 0 / 0 / 12 / 10 |
| 15 | 800 | 0.5 | 100 | 0 / 0 / 15 / 7 | 0 / 0 / 0 / 3 | 0 / 0 / 20 / 18 | 0 / 0 / 13 / 24 |
| 20 | 200 | 0.15 | 26 | 0 / 0 / 5 / 5 | 1 / 0 / 1 / 0 | 0 / 0 / 5 / 8 | 0 / 0 / 1 / 0 |
| 20 | 200 | 0.3 | 26 | 0 / 0 / 3 / 1 | 0 / 0 / 0 / 1 | 0 / 0 / 8 / 7 | 0 / 0 / 4 / 2 |
| 20 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 0 / 0 / 2 / 0 | 0 / 0 / 8 / 3 | 0 / 0 / 6 / 4 |
| 20 | 400 | 0.15 | 50 | 0 / 0 / 6 / 11 | 0 / 0 / 1 / 6 | 0 / 0 / 14 / 9 | 0 / 0 / 2 / 1 |
| 20 | 400 | 0.3 | 50 | 0 / 0 / 4 / 5 | 0 / 0 / 1 / 0 | 0 / 0 / 14 / 9 | 0 / 0 / 11 / 6 |
| 20 | 400 | 0.5 | 50 | 0 / 0 / 3 / 3 | 0 / 0 / 2 / 2 | 0 / 0 / 11 / 10 | 0 / 0 / 9 / 10 |
| 20 | 800 | 0.15 | 100 | 0 / 0 / 10 / 23 | 0 / 0 / 1 / 1 | 0 / 0 / 23 / 24 | 0 / 0 / 9 / 9 |
| 20 | 800 | 0.3 | 100 | 0 / 0 / 13 / 13 | 0 / 0 / 2 / 3 | 0 / 0 / 32 / 15 | 0 / 0 / 10 / 12 |
| 20 | 800 | 0.5 | 100 | 0 / 0 / 11 / 11 | 0 / 0 / 1 / 2 | 0 / 0 / 23 / 15 | 0 / 0 / 18 / 19 |
| 40 | 200 | 0.15 | 26 | 0 / 0 / 6 / 4 | 0 / 0 / 1 / 1 | 0 / 0 / 8 / 5 | 0 / 0 / 0 / 1 |
| 40 | 200 | 0.3 | 26 | 0 / 0 / 1 / 3 | 0 / 0 / 0 / 1 | 0 / 0 / 10 / 5 | 0 / 0 / 5 / 1 |
| 40 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 0 / 0 / 2 / 0 | 0 / 0 / 7 / 4 | 0 / 0 / 4 / 6 |
| 40 | 400 | 0.15 | 50 | 0 / 0 / 9 / 8 | 0 / 0 / 4 / 3 | 0 / 0 / 16 / 7 | 0 / 0 / 1 / 2 |
| 40 | 400 | 0.3 | 50 | 0 / 0 / 4 / 5 | 0 / 0 / 1 / 0 | 0 / 0 / 19 / 4 | 1 / 0 / 7 / 9 |
| 40 | 400 | 0.5 | 50 | 0 / 0 / 1 / 5 | 0 / 0 / 4 / 0 | 0 / 0 / 15 / 6 | 0 / 0 / 6 / 13 |
| 40 | 800 | 0.15 | 100 | 0 / 0 / 18 / 15 | 0 / 0 / 1 / 1 | 0 / 0 / 28 / 19 | 0 / 0 / 10 / 8 |
| 40 | 800 | 0.3 | 100 | 0 / 0 / 18 / 8 | 0 / 0 / 1 / 4 | 0 / 0 / 31 / 16 | 0 / 0 / 11 / 11 |
| 40 | 800 | 0.5 | 100 | 0 / 0 / 11 / 11 | 0 / 0 / 1 / 2 | 0 / 0 / 26 / 12 | 0 / 0 / 13 / 24 |
| 100 | 200 | 0.15 | 26 | 0 / 0 / 5 / 5 | 0 / 0 / 1 / 1 | 0 / 0 / 10 / 3 | 0 / 0 / 0 / 1 |
| 100 | 200 | 0.3 | 26 | 1 / 0 / 3 / 0 | 0 / 0 / 0 / 1 | 0 / 0 / 12 / 3 | 0 / 0 / 2 / 4 |
| 100 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 0 / 0 / 1 / 1 | 0 / 0 / 7 / 4 | 0 / 0 / 4 / 6 |
| 100 | 400 | 0.15 | 50 | 0 / 0 / 8 / 9 | 0 / 0 / 2 / 5 | 0 / 0 / 15 / 8 | 0 / 0 / 2 / 1 |
| 100 | 400 | 0.3 | 50 | 0 / 0 / 5 / 4 | 0 / 0 / 1 / 0 | 0 / 0 / 15 / 8 | 1 / 0 / 10 / 6 |
| 100 | 400 | 0.5 | 50 | 0 / 0 / 3 / 3 | 0 / 0 / 3 / 1 | 2 / 0 / 14 / 5 | 1 / 0 / 2 / 16 |
| 100 | 800 | 0.15 | 100 | 0 / 0 / 22 / 11 | 0 / 0 / 1 / 1 | 0 / 0 / 26 / 21 | 0 / 0 / 9 / 9 |
| 100 | 800 | 0.3 | 100 | 1 / 0 / 14 / 11 | 0 / 0 / 4 / 1 | 0 / 0 / 36 / 11 | 0 / 0 / 8 / 14 |
| 100 | 800 | 0.5 | 100 | 0 / 0 / 8 / 14 | 0 / 0 / 2 / 1 | 0 / 0 / 28 / 10 | 0 / 0 / 12 / 25 |
| 400 | 200 | 0.15 | 26 | 0 / 0 / 7 / 3 | 0 / 0 / 2 / 0 | 0 / 0 / 9 / 4 | 0 / 0 / 0 / 1 |
| 400 | 200 | 0.3 | 26 | 0 / 0 / 1 / 3 | 0 / 0 / 0 / 1 | 1 / 0 / 13 / 1 | 0 / 0 / 3 / 3 |
| 400 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 1 / 0 / 1 / 0 | 0 / 0 / 8 / 3 | 0 / 0 / 4 / 6 |
| 400 | 400 | 0.15 | 50 | 0 / 0 / 12 / 5 | 0 / 0 / 3 / 4 | 0 / 0 / 18 / 5 | 0 / 0 / 2 / 1 |
| 400 | 400 | 0.3 | 50 | 1 / 0 / 3 / 5 | 0 / 0 / 1 / 0 | 0 / 0 / 21 / 2 | 1 / 0 / 4 / 12 |
| 400 | 400 | 0.5 | 50 | 0 / 0 / 1 / 5 | 0 / 0 / 2 / 2 | 2 / 0 / 14 / 5 | 0 / 0 / 3 / 16 |
| 400 | 800 | 0.15 | 100 | 0 / 1 / 18 / 14 | 1 / 0 / 1 / 0 | 2 / 7 / 32 / 6 | 0 / 2 / 5 / 11 |
| 400 | 800 | 0.3 | 100 | 1 / 0 / 15 / 10 | 0 / 0 / 3 / 2 | 2 / 0 / 39 / 6 | 1 / 0 / 8 / 13 |
| 400 | 800 | 0.5 | 100 | 1 / 0 / 8 / 13 | 0 / 0 / 1 / 2 | 0 / 0 / 29 / 9 | 1 / 0 / 13 / 23 |

## Error budget of the switching prediction (T-T11)

The switching prediction rests on seven estimated quantities: the position from spikes, the scaling to +1 and -1, the drift, the noise, the light timing, the ridge reference and the forward simulation. Each run takes the truth at steps 1 to k and the fitted quantity after, so the gain from k - 1 to k is what fitting step k costs once the steps before it are true. A second set takes the truth everywhere except one fitted step. True quantities are expressed in the coordinates the position steps produce, and the rivals share every step except their own drift and noise (`intention.bio.toy.ablation`). Every scored silenced trial of the two_wells sessions is pooled.

![Error budget of A-plus's switching prediction. grid seed 0, commit d000ae9, config hash e1255a1e896c3118](figures/error_budget_small.png)

### A-plus, 100 cells, light off at the end of full power

| Run | Store log-likelihood | Gain from this step | Calibration slope | single_well | cue_driven |
|---|---|---|---|---|---|
| every step fitted | -320.9 |  | 0.34 | -309.1 | -296.6 |
| true to step 1 (position) | -285.1 | +35.7 | 0.57 | -296.6 | -311.0 |
| true to step 2 (scaling) | -286.3 | -1.2 | 0.56 | -299.1 | -312.4 |
| true to step 3 (drift) | -279.8 | +6.6 | 0.60 | -299.1 | -312.4 |
| true to step 4 (noise) | -267.8 | +11.9 | 0.78 | -299.1 | -312.4 |
| true to step 5 (light timing) | -272.4 | -4.6 | 0.72 | -304.0 | -311.8 |
| true to step 6 (ridge reference) | -273.1 | -0.7 | 0.72 | -304.0 | -311.8 |
| true to step 7 (forward) | -270.3 | +2.8 | 1.30 | -293.7 | -302.0 |

| Only this step fitted | Store log-likelihood | Cost against every step true | Calibration slope |
|---|---|---|---|
| 1, position | -382.3 | 112.0 | 0.15 |
| 2, scaling | -270.3 | 0.0 | 1.30 |
| 3, drift | -276.5 | 6.2 | 1.04 |
| 4, noise | -269.3 | -0.9 | 1.01 |
| 5, light timing | -266.7 | -3.6 | 1.33 |
| 6, ridge reference | -269.9 | -0.4 | 1.31 |
| 7, forward | -273.1 | 2.8 | 0.72 |

Four-class confusion of the store over 528 scored trials, rows the true class and columns the predicted, each in the order rewind, pause, recover, switch: every step fitted [[1, 0, 84, 45], [0, 0, 19, 8], [2, 0, 159, 77], [0, 0, 71, 62]], every step true [[39, 0, 75, 16], [7, 0, 17, 3], [38, 0, 174, 26], [17, 0, 70, 46]].

### A-plus, 400 cells, light off at the end of full power

| Run | Store log-likelihood | Gain from this step | Calibration slope | single_well | cue_driven |
|---|---|---|---|---|---|
| every step fitted | -300.4 |  | 0.46 | -288.8 | -283.2 |
| true to step 1 (position) | -286.9 | +13.5 | 0.55 | -299.5 | -308.5 |
| true to step 2 (scaling) | -286.9 | -0.0 | 0.56 | -300.6 | -308.7 |
| true to step 3 (drift) | -279.1 | +7.8 | 0.60 | -300.6 | -308.7 |
| true to step 4 (noise) | -267.8 | +11.3 | 0.78 | -300.6 | -308.7 |
| true to step 5 (light timing) | -272.1 | -4.3 | 0.73 | -305.4 | -311.4 |
| true to step 6 (ridge reference) | -272.0 | +0.1 | 0.74 | -305.4 | -311.4 |
| true to step 7 (forward) | -270.0 | +1.9 | 1.33 | -292.6 | -301.8 |

| Only this step fitted | Store log-likelihood | Cost against every step true | Calibration slope |
|---|---|---|---|
| 1, position | -293.4 | 23.4 | 0.48 |
| 2, scaling | -270.0 | 0.0 | 1.33 |
| 3, drift | -277.6 | 7.5 | 0.99 |
| 4, noise | -268.8 | -1.2 | 1.03 |
| 5, light timing | -267.1 | -2.9 | 1.32 |
| 6, ridge reference | -270.2 | 0.2 | 1.32 |
| 7, forward | -272.0 | 1.9 | 0.74 |

Four-class confusion of the store over 528 scored trials, rows the true class and columns the predicted, each in the order rewind, pause, recover, switch: every step fitted [[2, 1, 93, 34], [1, 0, 21, 5], [5, 6, 183, 44], [1, 1, 77, 54]], every step true [[39, 0, 74, 17], [7, 0, 17, 3], [41, 0, 171, 26], [16, 0, 72, 45]].

### A-plus, 100 cells, light off at the end of the ramp

| Run | Store log-likelihood | Gain from this step | Calibration slope | single_well | cue_driven |
|---|---|---|---|---|---|
| every step fitted | -304.2 |  | 0.59 | -289.9 | -279.7 |
| true to step 1 (position) | -229.1 | +75.1 | 0.85 | -244.1 | -279.5 |
| true to step 2 (scaling) | -229.3 | -0.2 | 0.85 | -243.0 | -278.2 |
| true to step 3 (drift) | -223.6 | +5.7 | 0.87 | -243.0 | -278.2 |
| true to step 4 (noise) | -223.9 | -0.3 | 1.10 | -243.0 | -278.2 |
| true to step 5 (light timing) | -211.0 | +12.9 | 1.07 | -226.5 | -257.8 |
| true to step 6 (ridge reference) | -206.0 | +5.0 | 1.12 | -226.5 | -257.8 |
| true to step 7 (forward) | -206.0 | +0.0 | 1.12 | -226.5 | -257.8 |

| Only this step fitted | Store log-likelihood | Cost against every step true | Calibration slope |
|---|---|---|---|
| 1, position | -471.7 | 265.6 | 0.19 |
| 2, scaling | -206.0 | 0.0 | 1.12 |
| 3, drift | -211.3 | 5.3 | 1.10 |
| 4, noise | -205.3 | -0.7 | 0.88 |
| 5, light timing | -220.2 | 14.2 | 1.17 |
| 6, ridge reference | -211.0 | 5.0 | 1.07 |
| 7, forward | -206.0 | 0.0 | 1.12 |

Four-class confusion of the store over 528 scored trials, rows the true class and columns the predicted, each in the order rewind, pause, recover, switch: every step fitted [[2, 0, 69, 59], [0, 0, 15, 12], [2, 0, 163, 73], [2, 0, 49, 82]], every step true [[47, 1, 38, 44], [9, 0, 12, 6], [26, 0, 188, 24], [16, 0, 22, 95]].

### A-plus, 400 cells, light off at the end of the ramp

| Run | Store log-likelihood | Gain from this step | Calibration slope | single_well | cue_driven |
|---|---|---|---|---|---|
| every step fitted | -279.6 |  | 0.59 | -262.9 | -261.9 |
| true to step 1 (position) | -224.8 | +54.8 | 0.88 | -246.9 | -282.7 |
| true to step 2 (scaling) | -224.2 | +0.6 | 0.89 | -244.1 | -278.2 |
| true to step 3 (drift) | -219.5 | +4.7 | 0.90 | -244.1 | -278.2 |
| true to step 4 (noise) | -219.7 | -0.2 | 1.15 | -244.1 | -278.2 |
| true to step 5 (light timing) | -210.0 | +9.7 | 1.08 | -227.1 | -256.8 |
| true to step 6 (ridge reference) | -205.7 | +4.3 | 1.13 | -227.1 | -256.8 |
| true to step 7 (forward) | -205.7 | +0.0 | 1.13 | -227.1 | -256.8 |

| Only this step fitted | Store log-likelihood | Cost against every step true | Calibration slope |
|---|---|---|---|
| 1, position | -309.2 | 103.6 | 0.38 |
| 2, scaling | -205.7 | 0.0 | 1.13 |
| 3, drift | -210.4 | 4.7 | 1.11 |
| 4, noise | -205.2 | -0.5 | 0.89 |
| 5, light timing | -219.4 | 13.7 | 1.17 |
| 6, ridge reference | -210.0 | 4.3 | 1.08 |
| 7, forward | -205.7 | 0.0 | 1.13 |

Four-class confusion of the store over 528 scored trials, rows the true class and columns the predicted, each in the order rewind, pause, recover, switch: every step fitted [[3, 1, 66, 60], [2, 0, 14, 11], [7, 7, 183, 41], [3, 2, 42, 86]], every step true [[44, 1, 41, 44], [10, 0, 12, 5], [25, 0, 191, 22], [18, 0, 23, 92]].

### A, 100 cells, light off at the end of full power

| Run | Store log-likelihood | Gain from this step | Calibration slope | single_well | cue_driven |
|---|---|---|---|---|---|
| every step fitted | -386.5 |  | 0.15 | -311.7 | -607.5 |
| true to step 1 (position) | -314.8 | +71.6 | 0.35 | -303.7 | -585.1 |
| true to step 2 (scaling) | -315.8 | -1.0 | 0.35 | -306.9 | -587.0 |
| true to step 3 (drift) | -285.7 | +30.2 | 0.56 | -306.9 | -587.0 |
| true to step 4 (noise) | -269.8 | +15.9 | 0.77 | -306.9 | -587.0 |
| true to step 5 (light timing) | -275.9 | -6.2 | 0.69 | -311.1 | -588.9 |
| true to step 6 (ridge reference) | -273.1 | +2.9 | 0.72 | -311.1 | -588.9 |
| true to step 7 (forward) | -270.3 | +2.8 | 1.30 | -300.0 | -587.9 |

| Only this step fitted | Store log-likelihood | Cost against every step true | Calibration slope |
|---|---|---|---|
| 1, position | -382.3 | 112.0 | 0.15 |
| 2, scaling | -270.3 | 0.0 | 1.30 |
| 3, drift | -300.0 | 29.7 | 0.42 |
| 4, noise | -268.5 | -1.8 | 0.97 |
| 5, light timing | -266.7 | -3.6 | 1.33 |
| 6, ridge reference | -272.1 | 1.8 | 1.24 |
| 7, forward | -273.1 | 2.8 | 0.72 |

Four-class confusion of the store over 528 scored trials, rows the true class and columns the predicted, each in the order rewind, pause, recover, switch: every step fitted [[7, 0, 77, 46], [1, 0, 17, 9], [8, 0, 152, 78], [3, 0, 67, 63]], every step true [[39, 0, 75, 16], [7, 0, 17, 3], [38, 0, 174, 26], [17, 0, 70, 46]].

### A, 400 cells, light off at the end of full power

| Run | Store log-likelihood | Gain from this step | Calibration slope | single_well | cue_driven |
|---|---|---|---|---|---|
| every step fitted | -372.6 |  | 0.21 | -295.6 | -600.9 |
| true to step 1 (position) | -296.1 | +76.5 | 0.47 | -307.0 | -584.8 |
| true to step 2 (scaling) | -296.9 | -0.8 | 0.48 | -309.6 | -585.9 |
| true to step 3 (drift) | -282.6 | +14.3 | 0.58 | -309.6 | -585.9 |
| true to step 4 (noise) | -268.9 | +13.8 | 0.77 | -309.6 | -585.9 |
| true to step 5 (light timing) | -273.6 | -4.8 | 0.71 | -312.7 | -586.7 |
| true to step 6 (ridge reference) | -272.0 | +1.7 | 0.74 | -312.7 | -586.7 |
| true to step 7 (forward) | -270.0 | +1.9 | 1.33 | -299.9 | -584.8 |

| Only this step fitted | Store log-likelihood | Cost against every step true | Calibration slope |
|---|---|---|---|
| 1, position | -293.4 | 23.4 | 0.48 |
| 2, scaling | -270.0 | 0.0 | 1.33 |
| 3, drift | -284.5 | 14.5 | 0.66 |
| 4, noise | -267.4 | -2.6 | 1.02 |
| 5, light timing | -267.1 | -2.9 | 1.32 |
| 6, ridge reference | -270.7 | 0.7 | 1.30 |
| 7, forward | -272.0 | 1.9 | 0.74 |

Four-class confusion of the store over 528 scored trials, rows the true class and columns the predicted, each in the order rewind, pause, recover, switch: every step fitted [[4, 0, 94, 32], [2, 0, 18, 7], [3, 0, 189, 46], [2, 0, 71, 60]], every step true [[39, 0, 74, 17], [7, 0, 17, 3], [41, 0, 171, 26], [16, 0, 72, 45]].

### A, 100 cells, light off at the end of the ramp

| Run | Store log-likelihood | Gain from this step | Calibration slope | single_well | cue_driven |
|---|---|---|---|---|---|
| every step fitted | -350.3 |  | 0.34 | -290.8 | -585.3 |
| true to step 1 (position) | -245.3 | +105.0 | 0.68 | -249.5 | -553.7 |
| true to step 2 (scaling) | -246.2 | -0.9 | 0.68 | -248.7 | -553.0 |
| true to step 3 (drift) | -223.8 | +22.4 | 0.84 | -248.7 | -553.0 |
| true to step 4 (noise) | -223.6 | +0.2 | 1.12 | -248.7 | -553.0 |
| true to step 5 (light timing) | -209.6 | +13.9 | 1.10 | -231.1 | -531.8 |
| true to step 6 (ridge reference) | -206.0 | +3.6 | 1.12 | -231.1 | -531.8 |
| true to step 7 (forward) | -206.0 | +0.0 | 1.12 | -231.1 | -531.8 |

| Only this step fitted | Store log-likelihood | Cost against every step true | Calibration slope |
|---|---|---|---|
| 1, position | -471.7 | 265.6 | 0.19 |
| 2, scaling | -206.0 | 0.0 | 1.12 |
| 3, drift | -217.5 | 11.5 | 1.03 |
| 4, noise | -206.1 | 0.0 | 0.83 |
| 5, light timing | -220.2 | 14.2 | 1.17 |
| 6, ridge reference | -209.6 | 3.6 | 1.10 |
| 7, forward | -206.0 | 0.0 | 1.12 |

Four-class confusion of the store over 528 scored trials, rows the true class and columns the predicted, each in the order rewind, pause, recover, switch: every step fitted [[4, 0, 70, 56], [0, 0, 16, 11], [8, 0, 163, 67], [5, 0, 52, 76]], every step true [[47, 1, 38, 44], [9, 0, 12, 6], [26, 0, 188, 24], [16, 0, 22, 95]].

### A, 400 cells, light off at the end of the ramp

| Run | Store log-likelihood | Gain from this step | Calibration slope | single_well | cue_driven |
|---|---|---|---|---|---|
| every step fitted | -336.4 |  | 0.37 | -266.6 | -584.1 |
| true to step 1 (position) | -232.6 | +103.9 | 0.78 | -253.3 | -559.3 |
| true to step 2 (scaling) | -233.2 | -0.6 | 0.78 | -251.3 | -556.9 |
| true to step 3 (drift) | -218.6 | +14.6 | 0.88 | -251.3 | -556.9 |
| true to step 4 (noise) | -218.8 | -0.2 | 1.16 | -251.3 | -556.9 |
| true to step 5 (light timing) | -205.3 | +13.4 | 1.13 | -232.9 | -537.9 |
| true to step 6 (ridge reference) | -205.7 | -0.3 | 1.13 | -232.9 | -537.9 |
| true to step 7 (forward) | -205.7 | +0.0 | 1.13 | -232.9 | -537.9 |

| Only this step fitted | Store log-likelihood | Cost against every step true | Calibration slope |
|---|---|---|---|
| 1, position | -309.2 | 103.6 | 0.38 |
| 2, scaling | -205.7 | 0.0 | 1.13 |
| 3, drift | -212.6 | 7.0 | 1.08 |
| 4, noise | -205.2 | -0.5 | 0.86 |
| 5, light timing | -219.4 | 13.7 | 1.17 |
| 6, ridge reference | -205.3 | -0.3 | 1.13 |
| 7, forward | -205.7 | 0.0 | 1.13 |

Four-class confusion of the store over 528 scored trials, rows the true class and columns the predicted, each in the order rewind, pause, recover, switch: every step fitted [[4, 0, 68, 58], [1, 0, 12, 14], [3, 0, 179, 56], [3, 0, 53, 77]], every step true [[44, 1, 41, 44], [10, 0, 12, 5], [25, 0, 191, 22], [18, 0, 23, 92]].

### A second position decoder for A-plus (T-T12)

The tuned decode keeps Route A's linear projection as its initial estimate. Per cell, the tuning curve is the mean rate in a bin against the bin's projected position over every bin of the training trials from sample onset to the go cue, smoothed in position by a Gaussian kernel of standard deviation 0.1 in the projection's units, where the training trials' ends sit at +1 and -1, and floored at 0.1 Hz. Each bin's position is the value on a grid of 401 positions, spanning the 0.5th to 99.5th percentile of the training bins' projected positions, that maximises the Poisson likelihood of the bin's raw counts under the curves. The filtered decode adds the temporal smoother: the same likelihoods filtered forward in time, so that each bin's position uses that bin and earlier ones and never a later bin, which would carry the trial's outcome into the read after light off. Its step from one bin to the next is Gaussian with the drift and noise of A-plus fitted on the unsmoothed tuned decode, the first bin's prior is flat, and the position is the posterior mean (`intention.bio.toy.routes.tuned`). The filter serves only the read: under both tuned decodes the dynamics are fitted on the unsmoothed decode, so they are never fitted on positions the filter has shaped (D-108). The fitted scaling applies Route A's rescaling rule to the decoded positions. The linear projection is read under D-108 as well, from the one-sided version of its smoothing (T-T13), so all three columns obey the same read rule.

The cost of step 1 is the store's summed log-likelihood with every step true less its log-likelihood with only the position fitted, on A-plus's scored trials of the nine two_wells sessions.

| Light off at | Cells | linear projection | tuned decode | tuned decode, filtered |
|---|---|---|---|---|
| the end of full power | 100 | 112.0 | 54.8 | 26.9 |
| the end of full power | 400 | 23.4 | 24.9 | 14.1 |
| the end of the ramp | 100 | 265.6 | 174.7 | 109.0 |
| the end of the ramp | 400 | 103.6 | 116.9 | 66.9 |

With every step fitted, the store's summed log-likelihood next to single_well's and cue_driven's under each decoder, and whether the store beats both:

| Light off at | Cells | linear projection | tuned decode | tuned decode, filtered |
|---|---|---|---|---|
| the end of full power | 100 | -320.9, -309.1, -296.6 (no) | -319.9, -312.0, -319.0 (no) | -320.9, -315.1, -318.7 (no) |
| the end of full power | 400 | -300.4, -288.8, -283.2 (no) | -309.7, -303.8, -315.4 (no) | -311.2, -305.2, -313.8 (no) |
| the end of the ramp | 100 | -304.2, -289.9, -279.7 (no) | -317.2, -311.7, -327.7 (no) | -317.5, -314.7, -326.9 (no) |
| the end of the ramp | 400 | -279.6, -262.9, -261.9 (no) | -295.5, -295.1, -320.9 (no) | -296.7, -296.7, -320.2 (no) |

Position error of each decoder after step 2's least-squares map onto the true position, as the mean over the nine sessions of each session's root mean square error, first at the scored trials' reads after the measured light off and then over the drift trials' late-delay bins. The late-delay error is that of the positions the dynamics are fitted on, which for the filtered decode are the unsmoothed tuned decode's. The third number is A-plus's pooled noise fitted on those positions, in the true position's units, as the mean over the nine sessions, whose true sigma averages 0.32:

| Light off at | Cells | linear projection | tuned decode | tuned decode, filtered |
|---|---|---|---|---|
| the end of full power | 100 | 0.341, 0.307, 0.752 | 0.209, 0.361, 1.890 | 0.167, 0.361, 1.890 |
| the end of full power | 400 | 0.215, 0.212, 0.438 | 0.163, 0.230, 1.129 | 0.139, 0.230, 1.129 |
| the end of the ramp | 100 | 0.338, 0.307, 0.752 | 0.208, 0.361, 1.918 | 0.157, 0.361, 1.918 |
| the end of the ramp | 400 | 0.213, 0.212, 0.432 | 0.161, 0.230, 1.131 | 0.137, 0.230, 1.131 |

Records at commit 26372b5, bf0cd35, d000ae9.

### The noise estimate (D-110)

The multi-lag estimate replaces row 4's one-bin noise only if it recovers the truth. For lags of 1 to 8 bins (D-125), the variance of the position change is pooled over A-plus's fitting bins in the decision-3 window, the drift trials' window and the window from each fit-half silenced trial's measured light off, and a line is fitted through variance against lag. Under the toy's convention, dz = f dt + sigma dW, its slope is sigma^2 dt and its intercept absorbs the decoder's per-bin error (`projection.multi_lag_noise`). Positions are first mapped onto the true position by step 2's least-squares line. The tolerance, set before looking, is 25% of the true sigma in at least 7 of the 9 sessions at each cell count, on the unsmoothed tuned decode that A-plus's dynamics are fitted on under D-108. Each row gives the multi-lag sigma over the true sigma per session, ordered by trial count and then noise, the sessions within tolerance, for the linear decode also under a line through lags 1 to 4, and the one-bin estimate's range over the truth:

| Cells | Light off at | Positions | Multi-lag sigma over true sigma | Within 25% | Within 25%, lags 1 to 4 | One-bin sigma over true sigma |
|---|---|---|---|---|---|---|
| 100 | the end of full power | true positions | 0.99, 1.06, 0.90, 1.10, 0.85, 0.96, 1.03, 1.00, 0.95 | 9 of 9 |  | 0.81 to 0.84 |
| 100 | the end of full power | linear decode | 2.79, 1.96, 1.30, 3.58, 2.28, 1.24, 3.12, 1.68, 1.23 | 2 of 9 | 0 of 9 | 1.39 to 5.16 |
| 100 | the end of full power | tuned decode | 0.63, 1.12, 0.64, 1.11, 0.96, 0.85, 0.68, 0.76, 0.74 | 5 of 9 |  | 3.59 to 12.71 |
| 100 | the end of full power | filtered read | 1.46, 1.13, 0.70, 1.43, 0.89, 0.86, 1.05, 0.82, 0.81 | 6 of 9 |  | 1.97 to 6.43 |
| 100 | the end of the ramp | true positions | 0.99, 1.06, 0.90, 1.10, 0.85, 0.96, 1.03, 1.00, 0.95 | 9 of 9 |  | 0.80 to 0.84 |
| 100 | the end of the ramp | linear decode | 2.79, 1.96, 1.30, 3.58, 2.28, 1.24, 3.12, 1.68, 1.23 | 2 of 9 | 0 of 9 | 1.40 to 5.19 |
| 100 | the end of the ramp | tuned decode | 0.63, 1.12, 0.64, 1.11, 0.96, 0.85, 0.68, 0.76, 0.74 | 5 of 9 |  | 3.62 to 13.12 |
| 100 | the end of the ramp | filtered read | 1.47, 1.12, 0.70, 1.42, 0.88, 0.86, 1.05, 0.82, 0.81 | 6 of 9 |  | 1.97 to 6.66 |
| 400 | the end of full power | true positions | 0.97, 1.08, 0.91, 1.07, 0.91, 1.00, 1.03, 0.99, 0.94 | 9 of 9 |  | 0.81 to 0.84 |
| 400 | the end of full power | linear decode | 1.94, 1.48, 0.85, 2.35, 1.29, 1.13, 2.05, 1.27, 1.04 | 3 of 9 | 3 of 9 | 0.86 to 2.75 |
| 400 | the end of full power | tuned decode | 0.29, 0.96, 0.64, 0.89, 0.82, 0.95, 0.83, 0.95, 0.85 | 7 of 9 |  | 2.06 to 7.66 |
| 400 | the end of full power | filtered read | 0.79, 1.03, 0.65, 1.07, 0.78, 0.95, 0.85, 0.92, 0.86 | 8 of 9 |  | 1.32 to 4.14 |
| 400 | the end of the ramp | true positions | 0.97, 1.08, 0.91, 1.07, 0.91, 1.00, 1.03, 0.99, 0.94 | 9 of 9 |  | 0.81 to 0.84 |
| 400 | the end of the ramp | linear decode | 1.94, 1.48, 0.85, 2.35, 1.29, 1.13, 2.05, 1.27, 1.04 | 3 of 9 | 3 of 9 | 0.83 to 2.76 |
| 400 | the end of the ramp | tuned decode | 0.29, 0.96, 0.64, 0.89, 0.82, 0.95, 0.83, 0.95, 0.85 | 7 of 9 |  | 2.06 to 7.73 |
| 400 | the end of the ramp | filtered read | 0.79, 1.03, 0.65, 1.07, 0.78, 0.95, 0.85, 0.92, 0.87 | 8 of 9 |  | 1.28 to 3.93 |

The multi-lag sigma is not recovered: on the tuned decode it lies within 25% of the truth in fewer than 7 of the 9 sessions at 100 cells. D-113 closes D-110: from the true positions the estimate is within 25% in every session, so the method is sound and the tuned decode's per-bin error at 100 cells is the limit. The multi-lag sigma becomes A-plus's noise estimator, reported with each session's intercept-to-slope ratio, and the error budget under it follows.

![Lag-variance curves of the noise check. two_wells, grid seed 0, commit bf0cd35](figures/noise_lags_small.png)

The dotted line marks the last lag of the fit: 8 for the estimator, and 4 for the linear decode's second fit. The unsmoothed tuned decode is the column the preregistration estimates sigma from. The filtered read is shown because it is the column the light-off read uses. Its better sigma recovery cannot be used for the estimator, since the filter steps with sigma and the measurement would be partly circular (D-108). The linear decode is reported under both fits because its correlated error makes neither reliable, which is one reason it is not the estimator (D-125).

## The error budget under the current instrument (D-113)

Ceiling: with every step true the store beats both rivals by 21.0 to 23.1 pooled over the nine sessions, a margin whose bootstrap interval includes zero at every session size and pooled (D-112, D-113).

The instrument, by the rows it changes (D-111): row 1 is the tuned decode with its forward-filtered read, whose filter now steps with the multi-lag sigma, and row 4 is the multi-lag sigma, constant in position, for the store and both rivals (D-110, D-113). Every number below is pooled over the nine sessions' scored trials, since per session cannot show the difference at these sizes. At 100 cells the store beats both rivals with every step fitted under neither light-off reading. At 400 cells the store beats both rivals with every step fitted under neither light-off reading.

With every step fitted, each model's summed log-likelihood:

| Light off at | Cells | Store | single_well | cue_driven | Store over the best rival | Store beats both |
|---|---|---|---|---|---|---|
| the end of full power | 100 | -650.7 | -534.2 | -919.1 | -116.5 | no |
| the end of full power | 400 | -678.5 | -388.3 | -753.1 | -290.2 | no |
| the end of the ramp | 100 | -614.6 | -523.0 | -910.1 | -91.6 | no |
| the end of the ramp | 400 | -589.5 | -351.2 | -734.7 | -238.3 | no |

Calibration slopes with every step fitted, for each model, and the store's with every step true:

| Light off at | Cells | Store | single_well | cue_driven | Store, every step true |
|---|---|---|---|---|---|
| the end of full power | 100 | 0.14 | 0.21 | 0.05 | 1.30 |
| the end of full power | 400 | 0.14 | 0.33 | 0.21 | 1.33 |
| the end of the ramp | 100 | 0.16 | 0.22 | 0.08 | 1.12 |
| the end of the ramp | 400 | 0.21 | 0.43 | 0.26 | 1.13 |

The cost of each step, the store's log-likelihood with every step true less its log-likelihood with only that step fitted:

| Light off at | Cells | 1 position | 2 scaling | 3 drift | 4 noise | 5 light timing | 6 ridge reference | 7 forward |
|---|---|---|---|---|---|---|---|---|
| the end of full power | 100 | 63.1 | 0.0 | 6.2 | 1.3 | -3.6 | -0.4 | 2.8 |
| the end of full power | 400 | 4.9 | 0.0 | 7.5 | 0.8 | -2.9 | 0.2 | 1.9 |
| the end of the ramp | 100 | 100.0 | 0.0 | 5.3 | 0.8 | 14.2 | 5.0 | 0.0 |
| the end of the ramp | 400 | 50.7 | 0.0 | 4.7 | 0.5 | 13.7 | 4.3 | 0.0 |

The intercept-to-slope ratio of each session's multi-lag fit, in bins, with every step fitted, per cell count, ordered by trial count and then noise. 3 of 18 exceed the proposed threshold of 200 bins, which is not yet fixed:

| Cells | Ratio per session |
|---|---|
| 100 | 379.4, 41.2, 43.4, 152.3, 59.7, 18.0, 304.9, 58.4, 23.0 |
| 400 | 644.9, 15.7, 10.1, 74.1, 21.3, 4.6, 76.4, 16.4, 6.5 |

Records at commit 172ef6e.

## D-114's pooled test at 20 ms

Decision 1's evidence. D-114 ran one pooled test of the instrument on two_wells at 800 trials, sigma 0.3, 100 cells and 5 seeds, at 20 ms bins, with the tuned filtered read, the multi-lag sigma and the light off at the end of the ramp, scored by switching. The table copies the committed records (7f4b3bd for the instrument, c6db226 for the ceiling over all five seeds) and nothing is rerun. The slope is the multi-lag line's on the tuned decode the dynamics are fitted on, in the true position's units squared per bin, and sigma its noise against the truth's 0.3. A seed whose slope is negative has no sigma, so its filter has no dynamics and the instrument makes no prediction.

| Seed | Multi-lag slope | Sigma | Every step fitted: store, single_well, cue_driven | Every step true: store, single_well, cue_driven |
|---|---|---|---|---|
| 0 | 0.001263 | 0.251 | -288.8, -150.7, -54.2 | -38.6, -38.2, -39.6 |
| 1 | 0.000113 | 0.075 | -218.8, -186.6, -142.8 | -36.5, -41.2, -40.6 |
| 2 | -0.000806 | none | no prediction | -44.2, -46.1, -48.7 |
| 3 | 0.000258 | 0.114 | -294.5, -179.7, -187.6 | -38.7, -38.6, -38.0 |
| 4 | 0.000195 | 0.099 | -209.8, -200.4, -182.2 | -48.7, -49.3, -50.5 |

The slope was negative in 1 of 5 sessions, seed 2. Summed over the 4 seeds with a prediction, the switching log-likelihoods with every step fitted were -1011.9, -717.4, -566.8 for the store, single_well and cue_driven, and with every step true, summed over all 5, -206.8, -213.3, -217.5. Records at commit 9b962fc, a95ddef (T-T17).

## Route comparison

Route B is not built yet. It comes next, after its boundary conditions are recorded in the ledger.

## Known limits

- The cells carry no non-selective ramp. A cell's rate depends on the ball's position and on nothing that grows through the delay on its own.
- There is no sequential activity. Every cell's rate depends on the ball's position at the same moment, so no cell fires in a sequence tied to time in the trial.
- Spikes are independent given the ball's position, so there is no correlated noise across cells.
- The store is a single variable, z.
- The fake sinusoid is a raised cosine, which stays below the 10% line about 5.1 ms per cycle. Li's real waveform stays below it about 9.4 ms per cycle (T-L25, D-84).
- The true rise count is a definition: the number of cycles whose noiseless crest reaches the 10% line. Near the end of the ramp the crests fade through that line, so a measured count that differs there is a property of the definition, not an error of rule C6 (D-88).
- The laser noise grows linearly with power, from Li's median before light onset to its plateau median at the 12 mW peak (D-87). Li's noise was measured only before onset and on constant-light plateaus, so the line between them is assumed.
- Rates are capped at 80 Hz. Of the 21,600 cells drawn in these sessions, 356 (1.6%) have a baseline above the cap and 588 (2.7%) reach it somewhere on [-1.5, 1.5], where the cap flattens their tuning.
- Switching is scored on half the silenced trials of each session, so its counts are half what the whole set would give (D-91).
- Li's recordings sit below the instrument's working range. The path test failed at 20 cells (T-T14), and over Li's 58 analysable sessions the median of each session's median units recording is 15.5. Decision 5 applies to Li, and at 40 units recording it leaves 101 of Li's trials, all in one session, so no position-based outcome runs on Li under the preregistration (section 9, D-129). This is a limit of the recordings, not of the model. Li's part in Phase 1 is the reproductions, the silencing-trace work and the cross-dataset checks, and Chen 2021 is the second dataset for the position-based outcomes.

## Earlier versions of the read

The first error budget read the position at light off from bins after the read window. The leak is T-T13 in `docs/bio/traps.md`, the rule that closed it D-108, and the fix and the rerun D-109. The earlier run's records are in `reports/toy/runs/pre_d108/`.

The error budget's numbers were recomputed under D-108, which reads the start position from bins up to the end of the read window only. The earlier run read it from the projection smoothed on both sides, which also weighed the bins after the read (T-T13). Leaving only the position fitted cost 12.9 to 225.1 then and costs 23.4 to 265.6 now, row by row in the table. Before D-108 the position was the largest single cost in 7 of the 8 cases, the exception being Route A at 400 cells with the light off at the end of full power, where the drift costs 14.5 and the position 12.9.

| Route | Light off at | Cells | Cost of the position alone before D-108 | Cost of the position alone now |
|---|---|---|---|---|
| A-plus | the end of full power | 100 | 86.7 | 112.0 |
| A-plus | the end of full power | 400 | 12.9 | 23.4 |
| A-plus | the end of the ramp | 100 | 225.1 | 265.6 |
| A-plus | the end of the ramp | 400 | 86.1 | 103.6 |
| A | the end of full power | 100 | 86.7 | 112.0 |
| A | the end of full power | 400 | 12.9 | 23.4 |
| A | the end of the ramp | 100 | 225.1 | 265.6 |
| A | the end of the ramp | 400 | 86.1 | 103.6 |

The earlier figure, [error_budget_small_pre_d108.png](figures/error_budget_small_pre_d108.png), predates D-108: its linear reads came from the projection smoothed on both sides, which weighed the bins after the read window (T-T13). It is kept in the records and not redrawn.
