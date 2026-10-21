# Toy mouse report (draft)

Nothing in this report is a result about mice. It describes a simulated brain whose landscape was chosen, run to test the fitting code against a known answer.

This draft comes from the --small run: 54 sessions, one per landscape, trial count and noise level, each scored at 6 cell counts, grid seed 0, commit c068997, config hash aab70fa2b78d259e. It covers Route A and A-plus, each with light off read at the end of full power and at the end of the ramp (D-90). Route B and the full sweep of decision candidates come later, so no decision is recommended yet. Built by `scripts/bio/build_toy_report.py` from `reports/toy/runs/`.

Route A's invented wells, its unobserved ridge and its weak switching prediction, below, are findings about the method, not bugs (T-T01 to T-T03, D-90). A-plus and Route B are the two responses to the unobserved ridge.

## Headline

The store is the right model on two_wells, the landscape fit is adequate (leaving only the drift fitted costs A-plus 4.7 to 7.5 in log-likelihood against up to 29.7 for Route A, evidence for A-plus), and the position decode from spikes is the limiting step (T-T11, D-107). With every quantity of the switching prediction taken from the truth, the store beats both rivals in every case below. With every quantity fitted it beats neither. Leaving only the position fitted costs more log-likelihood than leaving any other single step fitted in seven of the eight cases. The exception is Route A at 400 cells with the light off at the end of full power, where the drift costs a little more. The error-budget section gives every step.

| Route | Light off at | Cells | Every step fitted: store, single_well, cue_driven | Every step true: store, single_well, cue_driven | Cost of the position alone | Cost of the drift alone | Largest step alone other than the position |
|---|---|---|---|---|---|---|---|
| A-plus | the end of full power | 100 | -316.8, -307.5, -307.8 | -270.3, -293.7, -300.3 | 86.7 | 6.2 | drift, 6.2 |
| A-plus | the end of full power | 400 | -298.3, -286.6, -279.2 | -270.0, -292.6, -300.9 | 12.9 | 7.5 | drift, 7.5 |
| A-plus | the end of the ramp | 100 | -289.0, -280.1, -277.3 | -206.0, -226.5, -241.1 | 225.1 | 5.3 | light timing, 14.2 |
| A-plus | the end of the ramp | 400 | -266.2, -250.2, -246.9 | -205.7, -227.1, -238.8 | 86.1 | 4.7 | light timing, 13.7 |
| A | the end of full power | 100 | -379.6, -309.3, -316.9 | -270.3, -300.0, -289.7 | 86.7 | 29.7 | drift, 29.7 |
| A | the end of full power | 400 | -364.2, -291.9, -288.7 | -270.0, -299.9, -292.0 | 12.9 | 14.5 | drift, 14.5 |
| A | the end of the ramp | 100 | -334.5, -280.2, -284.7 | -206.0, -231.1, -225.9 | 225.1 | 11.5 | light timing, 14.2 |
| A | the end of the ramp | 400 | -316.5, -253.4, -256.7 | -205.7, -232.9, -225.6 | 86.1 | 7.0 | light timing, 13.7 |

## Methods

Each session simulates the ball by Euler-Maruyama at 1 ms under one of six landscapes, with a quarter of each side's trials silenced under the half_delay protocol and the push strength g = 4.7 (D-84). Each session draws 400 cells, and each cell count draws its own subsample. Route A counts spikes per bin as one Poisson draw whose mean is the rate summed over the bin's 1 ms steps, which has the same distribution as summing the 1 ms counts (D-89). The training trials that build the coding direction are never reused for the drift fit, and every record lists its training split (D-89). The real-data held-out test will need the same separation.

Route A's settings here: bins of 50 ms smoothed by a Gaussian of 1 bin, a training fraction of 0.5, the last 600 ms of the delay, rescaling on its last 100 ms, 25 drift bins with at least 20 pairs each, and a cubic smoothing spline. The true points are mapped onto the projection's axis by a line fitted to the true z, used for scoring only. On two_wells_deepening the truth is the landscape at the middle of the fit's window.

Each session's silenced trials split at random, equal by side, into a fit half and a score half, and every record lists the split (D-91). A-plus adds to the drift fit the recovery phase of each fit-half trial, the pairs from the first bin that starts at or after its measured light off to the go cue, from positions only. Tests show its drift estimate is unchanged when the silenced trials' simulated outcomes are shuffled, and that it reads no score-half trial. Switching is scored on the score half only, for every variant.

The switching prediction gives each silenced trial a fake raised-cosine trace at the default noise, reads it with rule C6, takes the fitted position over the 50 ms after the measured light off, and runs 1,000 forward runs from there to the go cue under each model. Each run is classified by the truth's rule in the fit's own coordinates (D-91): rewind when it ends within 0.2 of the trial's fitted position at sample onset, otherwise pause when it ends within 0.2 of zero, otherwise recover or switch by its side of the reference against the trial's side at light onset. A trial's predicted switch probability is its share of runs classified switch, and its predicted class is the class with most runs.

## The ridge and the switching prediction on two_wells

Per variant, at the two largest cell counts: the sessions whose true ridge lies inside the fit's binned range and outside its widest empty stretch, and the summed log-likelihood of the silenced trials' outcomes under the store and both rivals.

| cells | route | light off | ridge inside the data | log-likelihood, store | log-likelihood, single_well | log-likelihood, cue_driven | store beats both |
|---|---|---|---|---|---|---|---|
| 100 | A | the end of full power | 1 of 9 | -379.6 | -309.3 | -316.9 | no |
| 100 | A | the end of the ramp | 1 of 9 | -334.5 | -280.2 | -284.7 | no |
| 100 | A-plus | the end of full power | 9 of 9 | -316.8 | -307.5 | -307.8 | no |
| 100 | A-plus | the end of the ramp | 8 of 9 | -289.0 | -280.1 | -277.3 | no |
| 400 | A | the end of full power | 1 of 9 | -364.2 | -291.9 | -288.7 | no |
| 400 | A | the end of the ramp | 1 of 9 | -316.5 | -253.4 | -256.7 | no |
| 400 | A-plus | the end of full power | 9 of 9 | -298.3 | -286.6 | -279.2 | no |
| 400 | A-plus | the end of the ramp | 8 of 9 | -266.2 | -250.2 | -246.9 | no |

## Recovery

Each cell gives, over the sessions of that landscape and cell count, the fits that found the right number of stable points / invented a stable point / missed one / found every true ridge and invented none. Wall bowls and neutral stretches are not counted. The headline tolerance is 0.25.

### Route A

Match tolerance 0.25:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 4 / 6 / 7 / 1 | 7 / 2 / 3 / 4 | 5 / 1 / 4 / 4 | 8 / 2 / 2 / 7 | 9 / 0 / 0 / 8 | 9 / 0 / 0 / 9 |
| two_wells_deepening | 2 / 4 / 8 / 1 | 4 / 2 / 6 / 2 | 3 / 5 / 6 / 2 | 7 / 2 / 3 / 7 | 9 / 1 / 1 / 8 | 9 / 1 / 1 / 8 |
| single_well | 9 / 5 / 5 / 9 | 9 / 4 / 4 / 9 | 9 / 5 / 5 / 9 | 9 / 6 / 6 / 8 | 9 / 4 / 4 / 9 | 9 / 4 / 4 / 8 |
| cue_driven | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 4 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 7 / 9 / 7 / 2 | 5 / 9 / 7 / 0 | 7 / 9 / 7 / 2 | 2 / 9 / 3 / 6 | 0 / 9 / 2 / 4 | 0 / 9 / 0 / 3 |
| line | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 4 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Match tolerance 0.15:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 4 / 6 / 7 / 0 | 7 / 4 / 5 / 2 | 5 / 3 / 5 / 4 | 8 / 5 / 5 / 3 | 9 / 1 / 1 / 6 | 9 / 0 / 0 / 8 |
| two_wells_deepening | 2 / 6 / 8 / 0 | 4 / 5 / 8 / 2 | 3 / 6 / 7 / 0 | 7 / 4 / 4 / 3 | 9 / 3 / 3 / 6 | 9 / 3 / 3 / 6 |
| single_well | 9 / 6 / 6 / 9 | 9 / 5 / 5 / 9 | 9 / 6 / 6 / 9 | 9 / 7 / 7 / 8 | 9 / 5 / 5 / 9 | 9 / 5 / 5 / 8 |
| cue_driven | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 4 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 7 / 9 / 8 / 1 | 5 / 9 / 8 / 0 | 7 / 9 / 9 / 1 | 2 / 9 / 7 / 3 | 0 / 9 / 3 / 3 | 0 / 9 / 2 / 2 |
| line | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 4 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Match tolerance 0.35:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 4 / 3 / 6 / 2 | 7 / 2 / 3 / 6 | 5 / 1 / 4 / 4 | 8 / 1 / 1 / 8 | 9 / 0 / 0 / 9 | 9 / 0 / 0 / 9 |
| two_wells_deepening | 2 / 4 / 8 / 1 | 4 / 2 / 6 / 3 | 3 / 5 / 6 / 2 | 7 / 1 / 2 / 7 | 9 / 1 / 1 / 9 | 9 / 0 / 0 / 9 |
| single_well | 9 / 4 / 4 / 9 | 9 / 3 / 3 / 9 | 9 / 2 / 2 / 9 | 9 / 4 / 4 / 8 | 9 / 1 / 1 / 9 | 9 / 3 / 3 / 8 |
| cue_driven | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 4 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 7 / 9 / 7 / 2 | 5 / 9 / 6 / 2 | 7 / 9 / 7 / 2 | 2 / 9 / 2 / 6 | 0 / 9 / 1 / 5 | 0 / 9 / 0 / 5 |
| line | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 4 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Median absolute error of the found bottoms / ridges at the headline tolerance:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0.0622 / 0.204 | 0.0903 / 0.159 | 0.0371 / 0.0454 | 0.0677 / 0.153 | 0.0335 / 0.0812 | 0.0262 / 0.068 |
| two_wells_deepening | 0.149 / 0.24 | 0.142 / 0.0527 | 0.11 / 0.198 | 0.0603 / 0.185 | 0.0934 / 0.113 | 0.11 / 0.0982 |
| single_well | 0.0911 / none | 0.127 / none | 0.0864 / none | 0.141 / none | 0.0484 / none | 0.0831 / none |
| cue_driven | none / none | none / none | none / none | none / none | none / none | none / none |
| slope_barrier | 0.0978 / 0.133 | 0.187 / none | 0.194 / 0.116 | 0.156 / 0.141 | 0.119 / 0.0406 | 0.0876 / 0.0928 |
| line | none / none | none / none | none / none | none / none | none / none | none / none |

Between tolerances 0.15 and 0.35, the share of fits that invented or missed a stable point changes by up to 0.56.

Where the data reach: the median widest empty stretch of the binned range, and the fits whose mapped true ridge lies inside it.

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0.176 / 0 of 9 | 0 / 3 of 9 | 0 / 3 of 9 | 0 / 4 of 9 | 0.731 / 8 of 9 | 1.32 / 8 of 9 |
| two_wells_deepening | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 1 of 9 | 0.303 / 5 of 9 | 0.52 / 7 of 9 | 1.34 / 7 of 9 |
| single_well | 0 | 0 | 0 | 0 | 0 | 0 |
| cue_driven | 0 | 0 | 0 | 0.292 | 0.757 | 1.32 |
| slope_barrier | 0 / 1 of 9 | 0 / 1 of 9 | 0 / 1 of 9 | 0.315 / 4 of 9 | 0.77 / 5 of 9 | 1.3 / 9 of 9 |
| line | 0 | 0 | 0 | 0 | 0.415 | 0.437 |

### A-plus, light off at the end of full power

Match tolerance 0.25:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 7 / 9 / 0 | 2 / 5 / 7 / 1 | 1 / 5 / 8 / 1 | 4 / 4 / 6 / 3 | 9 / 1 / 1 / 7 | 8 / 1 / 0 / 8 |
| two_wells_deepening | 0 / 8 / 9 / 0 | 1 / 6 / 8 / 0 | 2 / 7 / 9 / 0 | 7 / 7 / 7 / 4 | 9 / 3 / 3 / 9 | 8 / 2 / 1 / 6 |
| single_well | 9 / 4 / 4 / 9 | 9 / 2 / 2 / 9 | 9 / 2 / 2 / 9 | 9 / 6 / 6 / 9 | 9 / 2 / 2 / 9 | 9 / 3 / 3 / 8 |
| cue_driven | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 7 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 3 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 8 / 9 / 8 / 1 | 7 / 9 / 8 / 1 | 8 / 9 / 8 / 1 | 2 / 9 / 3 / 7 | 0 / 9 / 2 / 6 | 0 / 9 / 1 / 6 |
| line | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 5 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Match tolerance 0.15:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 8 / 9 / 0 | 2 / 5 / 7 / 1 | 1 / 9 / 9 / 1 | 4 / 5 / 6 / 2 | 9 / 2 / 2 / 5 | 8 / 1 / 0 / 6 |
| two_wells_deepening | 0 / 9 / 9 / 0 | 1 / 8 / 9 / 0 | 2 / 7 / 9 / 0 | 7 / 9 / 9 / 4 | 9 / 7 / 7 / 7 | 8 / 5 / 4 / 5 |
| single_well | 9 / 4 / 4 / 9 | 9 / 4 / 4 / 9 | 9 / 4 / 4 / 9 | 9 / 7 / 7 / 9 | 9 / 3 / 3 / 9 | 9 / 4 / 4 / 8 |
| cue_driven | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 7 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 3 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 8 / 9 / 8 / 0 | 7 / 9 / 8 / 0 | 8 / 9 / 8 / 1 | 2 / 9 / 3 / 5 | 0 / 9 / 3 / 4 | 0 / 9 / 2 / 6 |
| line | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 5 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Match tolerance 0.35:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 6 / 9 / 0 | 2 / 5 / 7 / 1 | 1 / 3 / 8 / 1 | 4 / 2 / 5 / 4 | 9 / 1 / 1 / 9 | 8 / 1 / 0 / 8 |
| two_wells_deepening | 0 / 7 / 9 / 0 | 1 / 5 / 8 / 0 | 2 / 6 / 8 / 0 | 7 / 5 / 5 / 5 | 9 / 1 / 1 / 9 | 8 / 1 / 0 / 8 |
| single_well | 9 / 2 / 2 / 9 | 9 / 2 / 2 / 9 | 9 / 1 / 1 / 9 | 9 / 4 / 4 / 9 | 9 / 0 / 0 / 9 | 9 / 2 / 2 / 8 |
| cue_driven | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 7 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 3 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 8 / 9 / 8 / 1 | 7 / 9 / 8 / 2 | 8 / 9 / 8 / 1 | 2 / 9 / 2 / 7 | 0 / 9 / 1 / 7 | 0 / 9 / 0 / 7 |
| line | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 5 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Median absolute error of the found bottoms / ridges at the headline tolerance:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0.128 / none | 0.0824 / 0.0723 | 0.208 / 0.113 | 0.0568 / 0.122 | 0.0506 / 0.135 | 0.0445 / 0.139 |
| two_wells_deepening | 0.196 / none | 0.135 / none | 0.071 / none | 0.108 / 0.0473 | 0.125 / 0.0525 | 0.106 / 0.0655 |
| single_well | 0.0612 / none | 0.144 / none | 0.081 / none | 0.127 / none | 0.0205 / none | 0.0984 / none |
| cue_driven | none / none | none / none | none / none | none / none | none / none | none / none |
| slope_barrier | 0.0352 / 0.24 | 0.0673 / 0.242 | 0.132 / 0.075 | 0.0966 / 0.0882 | 0.121 / 0.0615 | 0.0848 / 0.13 |
| line | none / none | none / none | none / none | none / none | none / none | none / none |

Between tolerances 0.15 and 0.35, the share of fits that invented or missed a stable point changes by up to 0.67.

Where the data reach: the median widest empty stretch of the binned range, and the fits whose mapped true ridge lies inside it.

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 |
| two_wells_deepening | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 |
| single_well | 0 | 0 | 0 | 0 | 0 | 0 |
| cue_driven | 0 | 0 | 0 | 0 | 0 | 0.612 |
| slope_barrier | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 2 of 9 | 0.264 / 3 of 9 | 0.688 / 5 of 9 |
| line | 0 | 0 | 0 | 0 | 0 | 0 |

### A-plus, light off at the end of the ramp

Match tolerance 0.25:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 6 / 9 / 0 | 5 / 6 / 6 / 2 | 4 / 4 / 5 / 2 | 7 / 4 / 5 / 5 | 9 / 0 / 0 / 8 | 8 / 1 / 0 / 8 |
| two_wells_deepening | 0 / 7 / 9 / 0 | 1 / 6 / 8 / 1 | 2 / 7 / 9 / 1 | 7 / 5 / 5 / 4 | 9 / 1 / 1 / 9 | 9 / 1 / 1 / 9 |
| single_well | 9 / 4 / 4 / 9 | 9 / 3 / 3 / 9 | 9 / 1 / 1 / 9 | 9 / 6 / 6 / 9 | 9 / 1 / 1 / 9 | 9 / 4 / 4 / 8 |
| cue_driven | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 8 / 9 / 8 / 1 | 4 / 9 / 6 / 2 | 8 / 9 / 8 / 1 | 2 / 9 / 3 / 5 | 0 / 9 / 2 / 6 | 0 / 9 / 1 / 5 |
| line | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 5 | 0 / 9 / 0 / 3 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Match tolerance 0.15:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 7 / 9 / 0 | 5 / 7 / 7 / 2 | 4 / 6 / 6 / 0 | 7 / 4 / 5 / 3 | 9 / 2 / 2 / 6 | 8 / 1 / 0 / 6 |
| two_wells_deepening | 0 / 8 / 9 / 0 | 1 / 7 / 8 / 0 | 2 / 7 / 9 / 0 | 7 / 8 / 8 / 4 | 9 / 7 / 7 / 7 | 9 / 4 / 4 / 7 |
| single_well | 9 / 7 / 7 / 9 | 9 / 6 / 6 / 9 | 9 / 4 / 4 / 9 | 9 / 6 / 6 / 9 | 9 / 4 / 4 / 9 | 9 / 5 / 5 / 8 |
| cue_driven | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 8 / 9 / 8 / 1 | 4 / 9 / 6 / 0 | 8 / 9 / 9 / 1 | 2 / 9 / 4 / 4 | 0 / 9 / 4 / 3 | 0 / 9 / 3 / 5 |
| line | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 5 | 0 / 9 / 0 / 3 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Match tolerance 0.35:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 6 / 9 / 0 | 5 / 4 / 5 / 2 | 4 / 3 / 5 / 2 | 7 / 1 / 3 / 6 | 9 / 0 / 0 / 9 | 8 / 1 / 0 / 8 |
| two_wells_deepening | 0 / 7 / 9 / 0 | 1 / 6 / 8 / 1 | 2 / 5 / 7 / 1 | 7 / 2 / 2 / 6 | 9 / 0 / 0 / 9 | 9 / 0 / 0 / 9 |
| single_well | 9 / 3 / 3 / 9 | 9 / 2 / 2 / 9 | 9 / 1 / 1 / 9 | 9 / 4 / 4 / 9 | 9 / 0 / 0 / 9 | 9 / 3 / 3 / 8 |
| cue_driven | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 8 / 9 / 8 / 1 | 4 / 9 / 6 / 4 | 8 / 9 / 8 / 1 | 2 / 9 / 2 / 7 | 0 / 9 / 1 / 9 | 0 / 9 / 0 / 7 |
| line | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 5 | 0 / 9 / 0 / 3 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Median absolute error of the found bottoms / ridges at the headline tolerance:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0.0421 / none | 0.0906 / 0.0552 | 0.0826 / 0.232 | 0.0675 / 0.0976 | 0.0519 / 0.0953 | 0.0358 / 0.0905 |
| two_wells_deepening | 0.181 / none | 0.109 / 0.171 | 0.0727 / 0.244 | 0.0689 / 0.043 | 0.117 / 0.0623 | 0.12 / 0.0226 |
| single_well | 0.176 / none | 0.149 / none | 0.101 / none | 0.0168 / none | 0.0624 / none | 0.0561 / none |
| cue_driven | none / none | none / none | none / none | none / none | none / none | none / none |
| slope_barrier | 0.047 / 0.122 | 0.0766 / 0.216 | 0.209 / 0.0249 | 0.108 / 0.0891 | 0.14 / 0.161 | 0.106 / 0.107 |
| line | none / none | none / none | none / none | none / none | none / none | none / none |

Between tolerances 0.15 and 0.35, the share of fits that invented or missed a stable point changes by up to 0.78.

Where the data reach: the median widest empty stretch of the binned range, and the fits whose mapped true ridge lies inside it.

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 1 of 9 | 0 / 1 of 9 | 0 / 1 of 9 |
| two_wells_deepening | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 |
| single_well | 0 | 0 | 0 | 0 | 0 | 0 |
| cue_driven | 0 | 0 | 0 | 0 | 0.131 | 1.05 |
| slope_barrier | 0 / 0 of 9 | 0 / 1 of 9 | 0 / 0 of 9 | 0.168 / 3 of 9 | 0.637 / 4 of 9 | 1.09 / 7 of 9 |
| line | 0 | 0 | 0 | 0 | 0 | 0 |

![Fitted drift bins on two_wells at the largest cell count against the true drift, for each fit. grid seed 0, commit c068997, config hash aab70fa2b78d259e.](figures/drift_held_out_small.png)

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
| cue_driven | 200 | 0.5 | 50 | 1 | 0 | 47 | 2 |
| cue_driven | 400 | 0.15 | 100 | 0 | 0 | 100 | 0 |
| cue_driven | 400 | 0.3 | 100 | 0 | 0 | 100 | 0 |
| cue_driven | 400 | 0.5 | 100 | 0 | 0 | 100 | 0 |
| cue_driven | 800 | 0.15 | 200 | 0 | 0 | 200 | 0 |
| cue_driven | 800 | 0.3 | 200 | 0 | 0 | 200 | 0 |
| cue_driven | 800 | 0.5 | 200 | 4 | 1 | 188 | 7 |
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
| 10 | 9 | 528 | 133 | -325.0 | -337.2 | -349.5 |
| 15 | 9 | 528 | 133 | -331.2 | -322.7 | -335.0 |
| 20 | 9 | 528 | 133 | -338.0 | -326.0 | -333.3 |
| 40 | 9 | 528 | 133 | -320.3 | -314.8 | -320.3 |
| 100 | 9 | 528 | 133 | -379.6 | -309.3 | -316.9 |
| 400 | 9 | 528 | 133 | -364.2 | -291.9 | -288.7 |

Four-class confusion, pooled per cell count. Each cell gives, for one true class, the trials predicted rewind / pause / recover / switch.

| cells | model | true rewind | true pause | true recover | true switch |
|---|---|---|---|---|---|
| 10 | store | 1 / 0 / 78 / 51 | 0 / 0 / 14 / 13 | 2 / 0 / 138 / 98 | 1 / 0 / 74 / 58 |
| 10 | single_well | 0 / 0 / 51 / 79 | 0 / 0 / 12 / 15 | 0 / 0 / 106 / 132 | 0 / 0 / 61 / 72 |
| 10 | cue_driven | 0 / 0 / 51 / 79 | 0 / 0 / 13 / 14 | 0 / 0 / 113 / 125 | 0 / 0 / 63 / 70 |
| 15 | store | 3 / 0 / 70 / 57 | 1 / 0 / 11 / 15 | 3 / 0 / 135 / 100 | 0 / 0 / 68 / 65 |
| 15 | single_well | 0 / 0 / 66 / 64 | 0 / 0 / 8 / 19 | 0 / 0 / 117 / 121 | 0 / 0 / 64 / 69 |
| 15 | cue_driven | 0 / 0 / 57 / 73 | 0 / 0 / 12 / 15 | 0 / 0 / 119 / 119 | 0 / 0 / 62 / 71 |
| 20 | store | 0 / 0 / 65 / 65 | 0 / 0 / 21 / 6 | 3 / 0 / 130 / 105 | 0 / 0 / 74 / 59 |
| 20 | single_well | 0 / 0 / 61 / 69 | 0 / 0 / 12 / 15 | 0 / 0 / 125 / 113 | 0 / 0 / 59 / 74 |
| 20 | cue_driven | 0 / 0 / 67 / 63 | 0 / 0 / 13 / 14 | 0 / 0 / 111 / 127 | 0 / 0 / 57 / 76 |
| 40 | store | 0 / 0 / 82 / 48 | 0 / 0 / 15 / 12 | 0 / 0 / 162 / 76 | 0 / 0 / 63 / 70 |
| 40 | single_well | 0 / 0 / 79 / 51 | 0 / 0 / 14 / 13 | 0 / 0 / 147 / 91 | 0 / 0 / 66 / 67 |
| 40 | cue_driven | 0 / 0 / 73 / 57 | 0 / 0 / 14 / 13 | 0 / 0 / 145 / 93 | 0 / 0 / 61 / 72 |
| 100 | store | 3 / 0 / 83 / 44 | 2 / 0 / 16 / 9 | 6 / 0 / 150 / 82 | 1 / 0 / 68 / 64 |
| 100 | single_well | 0 / 0 / 82 / 48 | 0 / 0 / 18 / 9 | 0 / 0 / 147 / 91 | 0 / 0 / 73 / 60 |
| 100 | cue_driven | 0 / 0 / 73 / 57 | 0 / 0 / 16 / 11 | 0 / 0 / 144 / 94 | 0 / 0 / 62 / 71 |
| 400 | store | 5 / 0 / 93 / 32 | 1 / 0 / 19 / 7 | 2 / 0 / 186 / 50 | 2 / 0 / 69 / 62 |
| 400 | single_well | 23 / 12 / 73 / 22 | 7 / 2 / 15 / 3 | 20 / 12 / 169 / 37 | 11 / 9 / 55 / 58 |
| 400 | cue_driven | 20 / 11 / 73 / 26 | 6 / 2 / 14 / 5 | 16 / 10 / 165 / 47 | 8 / 7 / 54 / 64 |

| model | decile | mean prediction | observed switch fraction | trials |
|---|---|---|---|---|
| store | 1 | 0.05 | 0.15 | 316 |
| store | 2 | 0.17 | 0.23 | 315 |
| store | 3 | 0.26 | 0.21 | 311 |
| store | 4 | 0.31 | 0.24 | 317 |
| store | 5 | 0.35 | 0.20 | 323 |
| store | 6 | 0.39 | 0.31 | 318 |
| store | 7 | 0.43 | 0.25 | 317 |
| store | 8 | 0.48 | 0.28 | 316 |
| store | 9 | 0.54 | 0.30 | 318 |
| store | 10 | 0.73 | 0.35 | 317 |
| single_well | 1 | 0.11 | 0.18 | 316 |
| single_well | 2 | 0.22 | 0.20 | 317 |
| single_well | 3 | 0.28 | 0.25 | 314 |
| single_well | 4 | 0.32 | 0.24 | 314 |
| single_well | 5 | 0.35 | 0.23 | 318 |
| single_well | 6 | 0.38 | 0.26 | 320 |
| single_well | 7 | 0.41 | 0.27 | 309 |
| single_well | 8 | 0.44 | 0.26 | 325 |
| single_well | 9 | 0.47 | 0.34 | 318 |
| single_well | 10 | 0.54 | 0.29 | 317 |
| cue_driven | 1 | 0.12 | 0.19 | 316 |
| cue_driven | 2 | 0.22 | 0.21 | 316 |
| cue_driven | 3 | 0.28 | 0.23 | 316 |
| cue_driven | 4 | 0.32 | 0.26 | 315 |
| cue_driven | 5 | 0.36 | 0.21 | 311 |
| cue_driven | 6 | 0.39 | 0.25 | 319 |
| cue_driven | 7 | 0.43 | 0.26 | 324 |
| cue_driven | 8 | 0.47 | 0.30 | 316 |
| cue_driven | 9 | 0.52 | 0.26 | 317 |
| cue_driven | 10 | 0.61 | 0.35 | 318 |

### A, light off at the end of the ramp

| cells | sessions | scored trials | switched | log-likelihood, store | log-likelihood, single_well | log-likelihood, cue_driven |
|---|---|---|---|---|---|---|
| 10 | 9 | 528 | 133 | -326.9 | -335.7 | -348.0 |
| 15 | 9 | 528 | 133 | -324.4 | -318.5 | -326.8 |
| 20 | 9 | 528 | 133 | -340.5 | -325.9 | -331.6 |
| 40 | 9 | 528 | 133 | -312.5 | -307.3 | -311.1 |
| 100 | 9 | 528 | 133 | -334.5 | -280.2 | -284.7 |
| 400 | 9 | 528 | 133 | -316.5 | -253.4 | -256.7 |

Four-class confusion, pooled per cell count. Each cell gives, for one true class, the trials predicted rewind / pause / recover / switch.

| cells | model | true rewind | true pause | true recover | true switch |
|---|---|---|---|---|---|
| 10 | store | 1 / 0 / 75 / 54 | 0 / 0 / 18 / 9 | 4 / 0 / 136 / 98 | 0 / 0 / 66 / 67 |
| 10 | single_well | 0 / 0 / 52 / 78 | 0 / 0 / 12 / 15 | 0 / 0 / 112 / 126 | 0 / 0 / 58 / 75 |
| 10 | cue_driven | 0 / 0 / 52 / 78 | 0 / 0 / 11 / 16 | 0 / 0 / 117 / 121 | 0 / 0 / 62 / 71 |
| 15 | store | 2 / 0 / 71 / 57 | 0 / 0 / 14 / 13 | 1 / 0 / 141 / 96 | 0 / 0 / 63 / 70 |
| 15 | single_well | 0 / 0 / 65 / 65 | 0 / 0 / 10 / 17 | 0 / 0 / 136 / 102 | 0 / 0 / 55 / 78 |
| 15 | cue_driven | 0 / 0 / 59 / 71 | 0 / 0 / 10 / 17 | 0 / 0 / 142 / 96 | 0 / 0 / 59 / 74 |
| 20 | store | 0 / 0 / 59 / 71 | 0 / 0 / 15 / 12 | 1 / 0 / 143 / 94 | 0 / 0 / 69 / 64 |
| 20 | single_well | 0 / 0 / 60 / 70 | 0 / 0 / 10 / 17 | 0 / 0 / 125 / 113 | 0 / 0 / 63 / 70 |
| 20 | cue_driven | 0 / 0 / 67 / 63 | 0 / 0 / 10 / 17 | 0 / 0 / 127 / 111 | 0 / 0 / 57 / 76 |
| 40 | store | 0 / 0 / 67 / 63 | 0 / 0 / 14 / 13 | 0 / 0 / 168 / 70 | 0 / 0 / 56 / 77 |
| 40 | single_well | 0 / 0 / 64 / 66 | 0 / 0 / 12 / 15 | 0 / 0 / 158 / 80 | 0 / 0 / 57 / 76 |
| 40 | cue_driven | 0 / 0 / 67 / 63 | 0 / 0 / 15 / 12 | 0 / 0 / 159 / 79 | 0 / 0 / 56 / 77 |
| 100 | store | 3 / 0 / 63 / 64 | 0 / 0 / 16 / 11 | 8 / 0 / 160 / 70 | 2 / 0 / 46 / 85 |
| 100 | single_well | 0 / 0 / 68 / 62 | 0 / 0 / 13 / 14 | 0 / 0 / 168 / 70 | 0 / 0 / 50 / 83 |
| 100 | cue_driven | 0 / 0 / 63 / 67 | 0 / 0 / 12 / 15 | 0 / 0 / 168 / 70 | 0 / 0 / 43 / 90 |
| 400 | store | 5 / 0 / 66 / 59 | 1 / 0 / 13 / 13 | 1 / 0 / 188 / 49 | 2 / 0 / 51 / 80 |
| 400 | single_well | 38 / 16 / 35 / 41 | 6 / 3 / 8 / 10 | 38 / 23 / 152 / 25 | 18 / 14 / 25 / 76 |
| 400 | cue_driven | 34 / 14 / 38 / 44 | 5 / 3 / 8 / 11 | 38 / 18 / 149 / 33 | 19 / 13 / 22 / 79 |

| model | decile | mean prediction | observed switch fraction | trials |
|---|---|---|---|---|
| store | 1 | 0.04 | 0.08 | 314 |
| store | 2 | 0.16 | 0.17 | 320 |
| store | 3 | 0.26 | 0.20 | 315 |
| store | 4 | 0.32 | 0.27 | 315 |
| store | 5 | 0.36 | 0.24 | 313 |
| store | 6 | 0.40 | 0.25 | 324 |
| store | 7 | 0.45 | 0.22 | 307 |
| store | 8 | 0.50 | 0.31 | 326 |
| store | 9 | 0.59 | 0.32 | 317 |
| store | 10 | 0.80 | 0.44 | 317 |
| single_well | 1 | 0.09 | 0.08 | 316 |
| single_well | 2 | 0.21 | 0.18 | 315 |
| single_well | 3 | 0.28 | 0.24 | 319 |
| single_well | 4 | 0.32 | 0.25 | 314 |
| single_well | 5 | 0.35 | 0.24 | 316 |
| single_well | 6 | 0.39 | 0.23 | 320 |
| single_well | 7 | 0.42 | 0.28 | 302 |
| single_well | 8 | 0.45 | 0.31 | 331 |
| single_well | 9 | 0.49 | 0.29 | 313 |
| single_well | 10 | 0.60 | 0.41 | 322 |
| cue_driven | 1 | 0.10 | 0.09 | 315 |
| cue_driven | 2 | 0.21 | 0.20 | 315 |
| cue_driven | 3 | 0.27 | 0.22 | 318 |
| cue_driven | 4 | 0.32 | 0.22 | 317 |
| cue_driven | 5 | 0.36 | 0.25 | 311 |
| cue_driven | 6 | 0.40 | 0.20 | 322 |
| cue_driven | 7 | 0.44 | 0.28 | 318 |
| cue_driven | 8 | 0.49 | 0.27 | 317 |
| cue_driven | 9 | 0.54 | 0.32 | 315 |
| cue_driven | 10 | 0.66 | 0.48 | 320 |

### A-plus, light off at the end of full power

| cells | sessions | scored trials | switched | log-likelihood, store | log-likelihood, single_well | log-likelihood, cue_driven |
|---|---|---|---|---|---|---|
| 10 | 9 | 528 | 133 | -325.3 | -334.8 | -353.5 |
| 15 | 9 | 528 | 133 | -322.3 | -320.4 | -328.6 |
| 20 | 9 | 528 | 133 | -325.9 | -322.9 | -330.5 |
| 40 | 9 | 528 | 133 | -313.2 | -313.8 | -318.4 |
| 100 | 9 | 528 | 133 | -316.8 | -307.5 | -307.8 |
| 400 | 9 | 528 | 133 | -298.3 | -286.6 | -279.2 |

Four-class confusion, pooled per cell count. Each cell gives, for one true class, the trials predicted rewind / pause / recover / switch.

| cells | model | true rewind | true pause | true recover | true switch |
|---|---|---|---|---|---|
| 10 | store | 0 / 0 / 68 / 62 | 0 / 0 / 16 / 11 | 0 / 0 / 127 / 111 | 1 / 0 / 73 / 59 |
| 10 | single_well | 0 / 0 / 48 / 82 | 0 / 0 / 12 / 15 | 0 / 0 / 109 / 129 | 0 / 0 / 60 / 73 |
| 10 | cue_driven | 0 / 0 / 47 / 83 | 0 / 0 / 15 / 12 | 0 / 0 / 107 / 131 | 0 / 0 / 65 / 68 |
| 15 | store | 1 / 0 / 78 / 51 | 1 / 0 / 13 / 13 | 3 / 0 / 131 / 104 | 1 / 0 / 63 / 69 |
| 15 | single_well | 0 / 0 / 67 / 63 | 0 / 0 / 8 / 19 | 0 / 0 / 117 / 121 | 0 / 0 / 65 / 68 |
| 15 | cue_driven | 0 / 0 / 70 / 60 | 0 / 0 / 10 / 17 | 0 / 0 / 125 / 113 | 0 / 0 / 64 / 69 |
| 20 | store | 0 / 0 / 57 / 73 | 0 / 0 / 14 / 13 | 1 / 0 / 129 / 108 | 0 / 0 / 69 / 64 |
| 20 | single_well | 0 / 0 / 55 / 75 | 0 / 0 / 10 / 17 | 0 / 0 / 128 / 110 | 0 / 0 / 57 / 76 |
| 20 | cue_driven | 0 / 0 / 67 / 63 | 0 / 0 / 12 / 15 | 0 / 0 / 125 / 113 | 0 / 0 / 58 / 75 |
| 40 | store | 0 / 0 / 82 / 48 | 0 / 0 / 13 / 14 | 0 / 0 / 144 / 94 | 0 / 0 / 69 / 64 |
| 40 | single_well | 0 / 0 / 77 / 53 | 0 / 0 / 12 / 15 | 0 / 0 / 142 / 96 | 0 / 0 / 65 / 68 |
| 40 | cue_driven | 0 / 0 / 80 / 50 | 0 / 0 / 18 / 9 | 0 / 0 / 139 / 99 | 0 / 0 / 62 / 71 |
| 100 | store | 1 / 0 / 86 / 43 | 0 / 0 / 17 / 10 | 4 / 0 / 150 / 84 | 0 / 0 / 71 / 62 |
| 100 | single_well | 0 / 0 / 83 / 47 | 0 / 0 / 17 / 10 | 0 / 0 / 146 / 92 | 0 / 0 / 69 / 64 |
| 100 | cue_driven | 0 / 0 / 87 / 43 | 0 / 0 / 17 / 10 | 0 / 0 / 156 / 82 | 0 / 0 / 68 / 65 |
| 400 | store | 3 / 1 / 90 / 36 | 1 / 0 / 19 / 7 | 4 / 6 / 187 / 41 | 2 / 1 / 77 / 53 |
| 400 | single_well | 16 / 9 / 81 / 24 | 5 / 2 / 16 / 4 | 13 / 8 / 174 / 43 | 6 / 5 / 61 / 61 |
| 400 | cue_driven | 10 / 6 / 85 / 29 | 5 / 0 / 18 / 4 | 14 / 4 / 174 / 46 | 5 / 4 / 57 / 67 |

| model | decile | mean prediction | observed switch fraction | trials |
|---|---|---|---|---|
| store | 1 | 0.11 | 0.16 | 313 |
| store | 2 | 0.22 | 0.23 | 320 |
| store | 3 | 0.28 | 0.24 | 307 |
| store | 4 | 0.32 | 0.20 | 327 |
| store | 5 | 0.36 | 0.24 | 311 |
| store | 6 | 0.38 | 0.28 | 319 |
| store | 7 | 0.41 | 0.23 | 315 |
| store | 8 | 0.44 | 0.26 | 320 |
| store | 9 | 0.49 | 0.27 | 319 |
| store | 10 | 0.61 | 0.40 | 317 |
| single_well | 1 | 0.12 | 0.18 | 316 |
| single_well | 2 | 0.22 | 0.22 | 312 |
| single_well | 3 | 0.28 | 0.23 | 322 |
| single_well | 4 | 0.32 | 0.26 | 311 |
| single_well | 5 | 0.35 | 0.22 | 316 |
| single_well | 6 | 0.38 | 0.22 | 313 |
| single_well | 7 | 0.41 | 0.28 | 323 |
| single_well | 8 | 0.43 | 0.28 | 319 |
| single_well | 9 | 0.46 | 0.34 | 313 |
| single_well | 10 | 0.53 | 0.30 | 323 |
| cue_driven | 1 | 0.12 | 0.16 | 316 |
| cue_driven | 2 | 0.22 | 0.20 | 312 |
| cue_driven | 3 | 0.27 | 0.24 | 318 |
| cue_driven | 4 | 0.32 | 0.25 | 312 |
| cue_driven | 5 | 0.35 | 0.22 | 322 |
| cue_driven | 6 | 0.39 | 0.25 | 319 |
| cue_driven | 7 | 0.43 | 0.28 | 316 |
| cue_driven | 8 | 0.47 | 0.30 | 314 |
| cue_driven | 9 | 0.52 | 0.29 | 321 |
| cue_driven | 10 | 0.60 | 0.33 | 318 |

### A-plus, light off at the end of the ramp

| cells | sessions | scored trials | switched | log-likelihood, store | log-likelihood, single_well | log-likelihood, cue_driven |
|---|---|---|---|---|---|---|
| 10 | 9 | 528 | 133 | -325.6 | -333.7 | -352.6 |
| 15 | 9 | 528 | 133 | -321.2 | -315.9 | -319.6 |
| 20 | 9 | 528 | 133 | -327.5 | -323.1 | -328.5 |
| 40 | 9 | 528 | 133 | -307.5 | -305.9 | -308.5 |
| 100 | 9 | 528 | 133 | -289.0 | -280.1 | -277.3 |
| 400 | 9 | 528 | 133 | -266.2 | -250.2 | -246.9 |

Four-class confusion, pooled per cell count. Each cell gives, for one true class, the trials predicted rewind / pause / recover / switch.

| cells | model | true rewind | true pause | true recover | true switch |
|---|---|---|---|---|---|
| 10 | store | 1 / 0 / 69 / 60 | 0 / 0 / 15 / 12 | 2 / 0 / 124 / 112 | 0 / 0 / 68 / 65 |
| 10 | single_well | 0 / 0 / 48 / 82 | 0 / 0 / 13 / 14 | 0 / 0 / 107 / 131 | 0 / 0 / 59 / 74 |
| 10 | cue_driven | 0 / 0 / 47 / 83 | 0 / 0 / 14 / 13 | 0 / 0 / 107 / 131 | 0 / 0 / 63 / 70 |
| 15 | store | 0 / 0 / 69 / 61 | 1 / 0 / 13 / 13 | 1 / 0 / 134 / 103 | 1 / 0 / 64 / 68 |
| 15 | single_well | 0 / 0 / 66 / 64 | 0 / 0 / 12 / 15 | 0 / 0 / 136 / 102 | 0 / 0 / 56 / 77 |
| 15 | cue_driven | 0 / 0 / 62 / 68 | 0 / 0 / 15 / 12 | 0 / 0 / 152 / 86 | 0 / 0 / 61 / 72 |
| 20 | store | 0 / 0 / 58 / 72 | 0 / 0 / 14 / 13 | 0 / 0 / 136 / 102 | 0 / 0 / 67 / 66 |
| 20 | single_well | 0 / 0 / 61 / 69 | 0 / 0 / 9 / 18 | 0 / 0 / 122 / 116 | 0 / 0 / 60 / 73 |
| 20 | cue_driven | 0 / 0 / 66 / 64 | 0 / 0 / 10 / 17 | 0 / 0 / 127 / 111 | 0 / 0 / 57 / 76 |
| 40 | store | 0 / 0 / 62 / 68 | 0 / 0 / 16 / 11 | 0 / 0 / 159 / 79 | 0 / 0 / 60 / 73 |
| 40 | single_well | 0 / 0 / 59 / 71 | 0 / 0 / 13 / 14 | 0 / 0 / 157 / 81 | 0 / 0 / 56 / 77 |
| 40 | cue_driven | 0 / 0 / 66 / 64 | 0 / 0 / 14 / 13 | 0 / 0 / 164 / 74 | 0 / 0 / 53 / 80 |
| 100 | store | 1 / 0 / 68 / 61 | 0 / 0 / 13 / 14 | 5 / 0 / 160 / 73 | 1 / 0 / 43 / 89 |
| 100 | single_well | 0 / 0 / 67 / 63 | 0 / 0 / 13 / 14 | 0 / 0 / 166 / 72 | 0 / 0 / 50 / 83 |
| 100 | cue_driven | 0 / 0 / 68 / 62 | 0 / 0 / 12 / 15 | 0 / 0 / 180 / 58 | 0 / 0 / 49 / 84 |
| 400 | store | 4 / 0 / 60 / 66 | 1 / 0 / 13 / 13 | 6 / 3 / 195 / 34 | 3 / 1 / 43 / 86 |
| 400 | single_well | 31 / 9 / 44 / 46 | 4 / 0 / 10 / 13 | 25 / 17 / 167 / 29 | 14 / 11 / 30 / 78 |
| 400 | cue_driven | 26 / 10 / 50 / 44 | 6 / 0 / 9 / 12 | 28 / 15 / 165 / 30 | 12 / 13 / 30 / 78 |

| model | decile | mean prediction | observed switch fraction | trials |
|---|---|---|---|---|
| store | 1 | 0.09 | 0.08 | 315 |
| store | 2 | 0.21 | 0.18 | 318 |
| store | 3 | 0.28 | 0.20 | 315 |
| store | 4 | 0.32 | 0.21 | 315 |
| store | 5 | 0.36 | 0.26 | 317 |
| store | 6 | 0.40 | 0.27 | 315 |
| store | 7 | 0.43 | 0.23 | 315 |
| store | 8 | 0.47 | 0.28 | 323 |
| store | 9 | 0.53 | 0.31 | 317 |
| store | 10 | 0.70 | 0.49 | 318 |
| single_well | 1 | 0.10 | 0.08 | 317 |
| single_well | 2 | 0.22 | 0.18 | 314 |
| single_well | 3 | 0.28 | 0.23 | 318 |
| single_well | 4 | 0.32 | 0.24 | 318 |
| single_well | 5 | 0.35 | 0.25 | 308 |
| single_well | 6 | 0.38 | 0.24 | 319 |
| single_well | 7 | 0.41 | 0.25 | 319 |
| single_well | 8 | 0.44 | 0.33 | 315 |
| single_well | 9 | 0.48 | 0.29 | 317 |
| single_well | 10 | 0.59 | 0.42 | 323 |
| cue_driven | 1 | 0.10 | 0.07 | 317 |
| cue_driven | 2 | 0.21 | 0.19 | 317 |
| cue_driven | 3 | 0.26 | 0.23 | 311 |
| cue_driven | 4 | 0.31 | 0.25 | 318 |
| cue_driven | 5 | 0.35 | 0.21 | 321 |
| cue_driven | 6 | 0.39 | 0.25 | 317 |
| cue_driven | 7 | 0.43 | 0.26 | 314 |
| cue_driven | 8 | 0.48 | 0.26 | 317 |
| cue_driven | 9 | 0.54 | 0.33 | 319 |
| cue_driven | 10 | 0.65 | 0.47 | 317 |

![Calibration of the predicted switch probability on two_wells, store and both rivals, per variant. grid seed 0, commit c068997, config hash aab70fa2b78d259e.](figures/calibration_matched_small.png)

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
- On cue_driven, Route A invented at least one stable point in 54 of 54 fits across all cell counts.
- On line, Route A invented at least one stable point in 54 of 54 fits across all cell counts.
- On slope_barrier, Route A invented at least one stable point in 54 of 54 fits across all cell counts.
- A proposal: the rescaled projection of the rivals' undisturbed trials ends in two clusters, one per side, and the binned drift reads each cluster as a well, while a wall the ball rests against looks the same as an interior stable point.
- At 100 cells, the true ridge of two_wells lies in the widest empty stretch of the binned range in 8 of 9 sessions, so the fitted ridge and the drift around it are the spline's interpolation.
- At 400 cells, the true ridge of two_wells lies in the widest empty stretch of the binned range in 8 of 9 sessions, so the fitted ridge and the drift around it are the spline's interpolation.
- On two_wells the store's switching log-likelihood is below both rivals' at 20, 40, 100, 400 cell counts and above both at 10 cell counts.
- A proposal: this is consistent with the empty stretch around the ridge, where the switch is decided, and with reading light off at the end of full power while the toy's push goes on through the ramp.
- The rates move a lot across the match tolerances: 32 of 72 landscape, cell count and measure combinations change by 0.2 or more between 0.15 and 0.35.
- A proposal: the fit often places a point between 0.15 and 0.35 from the truth, so how sharply it locates points is itself a result of this stage.
- On the fake sinusoid at the default noise, the rise count is exact for rise waits of 0, 1, 2, 4 ms and merges cycles from 6 ms.

### A-plus, light off at the end of full power

- At the headline tolerance, A-plus, light off at the end of full power found every bottom of two_wells and invented none in 0 of 9, 2 of 9, 1 of 9, 3 of 9, 8 of 9, 8 of 9 sessions at 10, 15, 20, 40, 100, 400 cells.
- On cue_driven, A-plus, light off at the end of full power invented at least one stable point in 54 of 54 fits across all cell counts.
- On line, A-plus, light off at the end of full power invented at least one stable point in 54 of 54 fits across all cell counts.
- On slope_barrier, A-plus, light off at the end of full power invented at least one stable point in 54 of 54 fits across all cell counts.
- At 100 cells, the true ridge of two_wells lies in no empty stretch of the binned range in any of 9 sessions.
- At 400 cells, the true ridge of two_wells lies in no empty stretch of the binned range in any of 9 sessions.
- On two_wells the store's switching log-likelihood is below both rivals' at 100, 400 cell counts and above both at 10, 40 cell counts.
- The rates move a lot across the match tolerances: 25 of 72 landscape, cell count and measure combinations change by 0.2 or more between 0.15 and 0.35.

### A-plus, light off at the end of the ramp

- At the headline tolerance, A-plus, light off at the end of the ramp found every bottom of two_wells and invented none in 0 of 9, 3 of 9, 4 of 9, 4 of 9, 9 of 9, 8 of 9 sessions at 10, 15, 20, 40, 100, 400 cells.
- On cue_driven, A-plus, light off at the end of the ramp invented at least one stable point in 54 of 54 fits across all cell counts.
- On line, A-plus, light off at the end of the ramp invented at least one stable point in 54 of 54 fits across all cell counts.
- On slope_barrier, A-plus, light off at the end of the ramp invented at least one stable point in 54 of 54 fits across all cell counts.
- At 100 cells, the true ridge of two_wells lies in the widest empty stretch of the binned range in 1 of 9 sessions, so the fitted ridge and the drift around it are the spline's interpolation.
- At 400 cells, the true ridge of two_wells lies in the widest empty stretch of the binned range in 1 of 9 sessions, so the fitted ridge and the drift around it are the spline's interpolation.
- On two_wells the store's switching log-likelihood is below both rivals' at 15, 100, 400 cell counts and above both at 10 cell counts.
- The rates move a lot across the match tolerances: 30 of 72 landscape, cell count and measure combinations change by 0.2 or more between 0.15 and 0.35.

Between the fits: A-plus puts the ridge of two_wells inside the data, but at 10 to 40 cells it finds both bottoms in fewer sessions than Route A, and it still invents wells on the rivals. On switching, the cue_driven rival is refitted on the same pooled pairs as the store, and the silenced trials' recovery phases drift towards their cued side, which a drift by side describes. Both are proposals.

With the runs classified like the truth, the mean predicted switch probability on two_wells lies between 0.35 and 0.39 across models and variants, against an observed switch fraction of 0.25 on the scored trials. In the run at dd6f1d6, before D-91, every run that ended across the reference counted as a switch, and the predictions lay between 0.44 and 0.49 against 0.26.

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
| 10 | 200 | 0.15 | 26 | 0 / 0 / 8 / 2 | 0 / 0 / 2 / 0 | 0 / 0 / 13 / 0 | 0 / 0 / 1 / 0 |
| 10 | 200 | 0.3 | 26 | 0 / 0 / 3 / 1 | 0 / 0 / 0 / 1 | 0 / 0 / 11 / 4 | 0 / 0 / 3 / 3 |
| 10 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 0 / 0 / 1 / 1 | 0 / 0 / 7 / 4 | 0 / 0 / 8 / 2 |
| 10 | 400 | 0.15 | 50 | 1 / 0 / 12 / 4 | 0 / 0 / 2 / 5 | 0 / 0 / 11 / 12 | 0 / 0 / 1 / 2 |
| 10 | 400 | 0.3 | 50 | 0 / 0 / 7 / 2 | 0 / 0 / 0 / 1 | 0 / 0 / 11 / 12 | 0 / 0 / 11 / 6 |
| 10 | 400 | 0.5 | 50 | 0 / 0 / 4 / 2 | 0 / 0 / 1 / 3 | 0 / 0 / 14 / 7 | 0 / 0 / 7 / 12 |
| 10 | 800 | 0.15 | 100 | 0 / 0 / 19 / 14 | 0 / 0 / 1 / 1 | 0 / 0 / 24 / 23 | 0 / 0 / 9 / 9 |
| 10 | 800 | 0.3 | 100 | 0 / 0 / 11 / 15 | 0 / 0 / 4 / 1 | 2 / 0 / 24 / 21 | 1 / 0 / 12 / 9 |
| 10 | 800 | 0.5 | 100 | 0 / 0 / 13 / 9 | 0 / 0 / 3 / 0 | 0 / 0 / 23 / 15 | 0 / 0 / 22 / 15 |
| 15 | 200 | 0.15 | 26 | 0 / 0 / 7 / 3 | 0 / 0 / 1 / 1 | 0 / 0 / 9 / 4 | 0 / 0 / 1 / 0 |
| 15 | 200 | 0.3 | 26 | 1 / 0 / 2 / 1 | 1 / 0 / 0 / 0 | 2 / 0 / 7 / 6 | 0 / 0 / 3 / 3 |
| 15 | 200 | 0.5 | 26 | 1 / 0 / 1 / 1 | 0 / 0 / 1 / 1 | 0 / 0 / 7 / 4 | 0 / 0 / 6 / 4 |
| 15 | 400 | 0.15 | 50 | 0 / 0 / 8 / 9 | 0 / 0 / 1 / 6 | 0 / 0 / 15 / 8 | 0 / 0 / 2 / 1 |
| 15 | 400 | 0.3 | 50 | 1 / 0 / 4 / 4 | 0 / 0 / 0 / 1 | 1 / 0 / 14 / 8 | 0 / 0 / 12 / 5 |
| 15 | 400 | 0.5 | 50 | 0 / 0 / 4 / 2 | 0 / 0 / 2 / 2 | 0 / 0 / 9 / 12 | 0 / 0 / 8 / 11 |
| 15 | 800 | 0.15 | 100 | 0 / 0 / 13 / 20 | 0 / 0 / 2 / 0 | 0 / 0 / 28 / 19 | 0 / 0 / 9 / 9 |
| 15 | 800 | 0.3 | 100 | 0 / 0 / 18 / 8 | 0 / 0 / 2 / 3 | 0 / 0 / 25 / 22 | 0 / 0 / 8 / 14 |
| 15 | 800 | 0.5 | 100 | 0 / 0 / 13 / 9 | 0 / 0 / 2 / 1 | 0 / 0 / 21 / 17 | 0 / 0 / 19 / 18 |
| 20 | 200 | 0.15 | 26 | 0 / 0 / 6 / 4 | 0 / 0 / 2 / 0 | 3 / 0 / 5 / 5 | 0 / 0 / 1 / 0 |
| 20 | 200 | 0.3 | 26 | 0 / 0 / 3 / 1 | 0 / 0 / 1 / 0 | 0 / 0 / 9 / 6 | 0 / 0 / 5 / 1 |
| 20 | 200 | 0.5 | 26 | 0 / 0 / 2 / 1 | 0 / 0 / 2 / 0 | 0 / 0 / 6 / 5 | 0 / 0 / 6 / 4 |
| 20 | 400 | 0.15 | 50 | 0 / 0 / 6 / 11 | 0 / 0 / 6 / 1 | 0 / 0 / 15 / 8 | 0 / 0 / 1 / 2 |
| 20 | 400 | 0.3 | 50 | 0 / 0 / 4 / 5 | 0 / 0 / 1 / 0 | 0 / 0 / 14 / 9 | 0 / 0 / 11 / 6 |
| 20 | 400 | 0.5 | 50 | 0 / 0 / 2 / 4 | 0 / 0 / 2 / 2 | 0 / 0 / 10 / 11 | 0 / 0 / 9 / 10 |
| 20 | 800 | 0.15 | 100 | 0 / 0 / 14 / 19 | 0 / 0 / 2 / 0 | 0 / 0 / 28 / 19 | 0 / 0 / 10 / 8 |
| 20 | 800 | 0.3 | 100 | 0 / 0 / 15 / 11 | 0 / 0 / 4 / 1 | 0 / 0 / 24 / 23 | 0 / 0 / 11 / 11 |
| 20 | 800 | 0.5 | 100 | 0 / 0 / 13 / 9 | 0 / 0 / 1 / 2 | 0 / 0 / 19 / 19 | 0 / 0 / 20 / 17 |
| 40 | 200 | 0.15 | 26 | 0 / 0 / 6 / 4 | 0 / 0 / 1 / 1 | 0 / 0 / 11 / 2 | 0 / 0 / 1 / 0 |
| 40 | 200 | 0.3 | 26 | 0 / 0 / 2 / 2 | 0 / 0 / 0 / 1 | 0 / 0 / 9 / 6 | 0 / 0 / 5 / 1 |
| 40 | 200 | 0.5 | 26 | 0 / 0 / 3 / 0 | 0 / 0 / 2 / 0 | 0 / 0 / 6 / 5 | 0 / 0 / 4 / 6 |
| 40 | 400 | 0.15 | 50 | 0 / 0 / 8 / 9 | 0 / 0 / 4 / 3 | 0 / 0 / 15 / 8 | 0 / 0 / 1 / 2 |
| 40 | 400 | 0.3 | 50 | 0 / 0 / 6 / 3 | 0 / 0 / 1 / 0 | 0 / 0 / 15 / 8 | 0 / 0 / 8 / 9 |
| 40 | 400 | 0.5 | 50 | 0 / 0 / 5 / 1 | 0 / 0 / 2 / 2 | 0 / 0 / 20 / 1 | 0 / 0 / 9 / 10 |
| 40 | 800 | 0.15 | 100 | 0 / 0 / 22 / 11 | 0 / 0 / 2 / 0 | 0 / 0 / 30 / 17 | 0 / 0 / 7 / 11 |
| 40 | 800 | 0.3 | 100 | 0 / 0 / 17 / 9 | 0 / 0 / 1 / 4 | 0 / 0 / 30 / 17 | 0 / 0 / 11 / 11 |
| 40 | 800 | 0.5 | 100 | 0 / 0 / 13 / 9 | 0 / 0 / 2 / 1 | 0 / 0 / 26 / 12 | 0 / 0 / 17 / 20 |
| 100 | 200 | 0.15 | 26 | 0 / 0 / 8 / 2 | 0 / 0 / 1 / 1 | 0 / 0 / 7 / 6 | 0 / 0 / 1 / 0 |
| 100 | 200 | 0.3 | 26 | 0 / 0 / 3 / 1 | 0 / 0 / 0 / 1 | 0 / 0 / 11 / 4 | 0 / 0 / 4 / 2 |
| 100 | 200 | 0.5 | 26 | 0 / 0 / 2 / 1 | 1 / 0 / 1 / 0 | 0 / 0 / 7 / 4 | 0 / 0 / 4 / 6 |
| 100 | 400 | 0.15 | 50 | 0 / 0 / 11 / 6 | 1 / 0 / 5 / 1 | 0 / 0 / 18 / 5 | 0 / 0 / 1 / 2 |
| 100 | 400 | 0.3 | 50 | 0 / 0 / 8 / 1 | 0 / 0 / 1 / 0 | 0 / 0 / 17 / 6 | 0 / 0 / 9 / 8 |
| 100 | 400 | 0.5 | 50 | 0 / 0 / 4 / 2 | 0 / 0 / 2 / 2 | 4 / 0 / 13 / 4 | 0 / 0 / 11 / 8 |
| 100 | 800 | 0.15 | 100 | 0 / 0 / 20 / 13 | 0 / 0 / 1 / 1 | 1 / 0 / 22 / 24 | 1 / 0 / 10 / 7 |
| 100 | 800 | 0.3 | 100 | 2 / 0 / 15 / 9 | 0 / 0 / 3 / 2 | 1 / 0 / 30 / 16 | 0 / 0 / 12 / 10 |
| 100 | 800 | 0.5 | 100 | 1 / 0 / 12 / 9 | 0 / 0 / 2 / 1 | 0 / 0 / 25 / 13 | 0 / 0 / 16 / 21 |
| 400 | 200 | 0.15 | 26 | 0 / 0 / 7 / 3 | 0 / 0 / 2 / 0 | 0 / 0 / 11 / 2 | 0 / 0 / 1 / 0 |
| 400 | 200 | 0.3 | 26 | 0 / 0 / 2 / 2 | 0 / 0 / 1 / 0 | 0 / 0 / 11 / 4 | 0 / 0 / 4 / 2 |
| 400 | 200 | 0.5 | 26 | 0 / 0 / 2 / 1 | 1 / 0 / 1 / 0 | 1 / 0 / 6 / 4 | 0 / 0 / 5 / 5 |
| 400 | 400 | 0.15 | 50 | 0 / 0 / 15 / 2 | 0 / 0 / 3 / 4 | 0 / 0 / 18 / 5 | 0 / 0 / 1 / 2 |
| 400 | 400 | 0.3 | 50 | 0 / 0 / 5 / 4 | 0 / 0 / 1 / 0 | 0 / 0 / 17 / 6 | 1 / 0 / 10 / 6 |
| 400 | 400 | 0.5 | 50 | 0 / 0 / 4 / 2 | 0 / 0 / 3 / 1 | 1 / 0 / 12 / 8 | 0 / 0 / 9 / 10 |
| 400 | 800 | 0.15 | 100 | 2 / 0 / 26 / 5 | 0 / 0 / 2 / 0 | 0 / 0 / 39 / 8 | 0 / 0 / 12 / 6 |
| 400 | 800 | 0.3 | 100 | 2 / 0 / 19 / 5 | 0 / 0 / 3 / 2 | 0 / 0 / 42 / 5 | 0 / 0 / 10 / 12 |
| 400 | 800 | 0.5 | 100 | 1 / 0 / 13 / 8 | 0 / 0 / 3 / 0 | 0 / 0 / 30 / 8 | 1 / 0 / 17 / 19 |

### A, light off at the end of the ramp

| cells | trials | sigma | scored | true rewind | true pause | true recover | true switch |
|---|---|---|---|---|---|---|---|
| 10 | 200 | 0.15 | 26 | 0 / 0 / 8 / 2 | 0 / 0 / 2 / 0 | 0 / 0 / 13 / 0 | 0 / 0 / 1 / 0 |
| 10 | 200 | 0.3 | 26 | 0 / 0 / 1 / 3 | 0 / 0 / 0 / 1 | 0 / 0 / 11 / 4 | 0 / 0 / 2 / 4 |
| 10 | 200 | 0.5 | 26 | 0 / 0 / 2 / 1 | 0 / 0 / 1 / 1 | 0 / 0 / 7 / 4 | 0 / 0 / 6 / 4 |
| 10 | 400 | 0.15 | 50 | 0 / 0 / 12 / 5 | 0 / 0 / 3 / 4 | 1 / 0 / 7 / 15 | 0 / 0 / 1 / 2 |
| 10 | 400 | 0.3 | 50 | 0 / 0 / 5 / 4 | 0 / 0 / 1 / 0 | 0 / 0 / 10 / 13 | 0 / 0 / 8 / 9 |
| 10 | 400 | 0.5 | 50 | 0 / 0 / 4 / 2 | 0 / 0 / 3 / 1 | 0 / 0 / 12 / 9 | 0 / 0 / 5 / 14 |
| 10 | 800 | 0.15 | 100 | 0 / 0 / 17 / 16 | 0 / 0 / 1 / 1 | 0 / 0 / 29 / 18 | 0 / 0 / 10 / 8 |
| 10 | 800 | 0.3 | 100 | 1 / 0 / 13 / 12 | 0 / 0 / 4 / 1 | 3 / 0 / 26 / 18 | 0 / 0 / 12 / 10 |
| 10 | 800 | 0.5 | 100 | 0 / 0 / 13 / 9 | 0 / 0 / 3 / 0 | 0 / 0 / 21 / 17 | 0 / 0 / 21 / 16 |
| 15 | 200 | 0.15 | 26 | 0 / 0 / 7 / 3 | 0 / 0 / 1 / 1 | 0 / 0 / 9 / 4 | 0 / 0 / 0 / 1 |
| 15 | 200 | 0.3 | 26 | 1 / 0 / 2 / 1 | 0 / 0 / 1 / 0 | 1 / 0 / 7 / 7 | 0 / 0 / 2 / 4 |
| 15 | 200 | 0.5 | 26 | 1 / 0 / 0 / 2 | 0 / 0 / 2 / 0 | 0 / 0 / 8 / 3 | 0 / 0 / 3 / 7 |
| 15 | 400 | 0.15 | 50 | 0 / 0 / 9 / 8 | 0 / 0 / 3 / 4 | 0 / 0 / 12 / 11 | 0 / 0 / 3 / 0 |
| 15 | 400 | 0.3 | 50 | 0 / 0 / 4 / 5 | 0 / 0 / 1 / 0 | 0 / 0 / 17 / 6 | 0 / 0 / 9 / 8 |
| 15 | 400 | 0.5 | 50 | 0 / 0 / 4 / 2 | 0 / 0 / 2 / 2 | 0 / 0 / 9 / 12 | 0 / 0 / 8 / 11 |
| 15 | 800 | 0.15 | 100 | 0 / 0 / 18 / 15 | 0 / 0 / 1 / 1 | 0 / 0 / 29 / 18 | 0 / 0 / 7 / 11 |
| 15 | 800 | 0.3 | 100 | 0 / 0 / 12 / 14 | 0 / 0 / 2 / 3 | 0 / 0 / 32 / 15 | 0 / 0 / 13 / 9 |
| 15 | 800 | 0.5 | 100 | 0 / 0 / 15 / 7 | 0 / 0 / 1 / 2 | 0 / 0 / 18 / 20 | 0 / 0 / 18 / 19 |
| 20 | 200 | 0.15 | 26 | 0 / 0 / 4 / 6 | 0 / 0 / 2 / 0 | 1 / 0 / 6 / 6 | 0 / 0 / 1 / 0 |
| 20 | 200 | 0.3 | 26 | 0 / 0 / 2 / 2 | 0 / 0 / 0 / 1 | 0 / 0 / 9 / 6 | 0 / 0 / 5 / 1 |
| 20 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 0 / 0 / 2 / 0 | 0 / 0 / 9 / 2 | 0 / 0 / 4 / 6 |
| 20 | 400 | 0.15 | 50 | 0 / 0 / 7 / 10 | 0 / 0 / 2 / 5 | 0 / 0 / 15 / 8 | 0 / 0 / 2 / 1 |
| 20 | 400 | 0.3 | 50 | 0 / 0 / 4 / 5 | 0 / 0 / 1 / 0 | 0 / 0 / 14 / 9 | 0 / 0 / 11 / 6 |
| 20 | 400 | 0.5 | 50 | 0 / 0 / 3 / 3 | 0 / 0 / 2 / 2 | 0 / 0 / 13 / 8 | 0 / 0 / 8 / 11 |
| 20 | 800 | 0.15 | 100 | 0 / 0 / 12 / 21 | 0 / 0 / 2 / 0 | 0 / 0 / 25 / 22 | 0 / 0 / 11 / 7 |
| 20 | 800 | 0.3 | 100 | 0 / 0 / 14 / 12 | 0 / 0 / 3 / 2 | 0 / 0 / 28 / 19 | 0 / 0 / 12 / 10 |
| 20 | 800 | 0.5 | 100 | 0 / 0 / 12 / 10 | 0 / 0 / 1 / 2 | 0 / 0 / 24 / 14 | 0 / 0 / 15 / 22 |
| 40 | 200 | 0.15 | 26 | 0 / 0 / 6 / 4 | 0 / 0 / 1 / 1 | 0 / 0 / 8 / 5 | 0 / 0 / 0 / 1 |
| 40 | 200 | 0.3 | 26 | 0 / 0 / 2 / 2 | 0 / 0 / 0 / 1 | 0 / 0 / 10 / 5 | 0 / 0 / 5 / 1 |
| 40 | 200 | 0.5 | 26 | 0 / 0 / 0 / 3 | 0 / 0 / 2 / 0 | 0 / 0 / 7 / 4 | 0 / 0 / 3 / 7 |
| 40 | 400 | 0.15 | 50 | 0 / 0 / 8 / 9 | 0 / 0 / 4 / 3 | 0 / 0 / 17 / 6 | 0 / 0 / 1 / 2 |
| 40 | 400 | 0.3 | 50 | 0 / 0 / 5 / 4 | 0 / 0 / 1 / 0 | 0 / 0 / 17 / 6 | 0 / 0 / 9 / 8 |
| 40 | 400 | 0.5 | 50 | 0 / 0 / 2 / 4 | 0 / 0 / 2 / 2 | 0 / 0 / 17 / 4 | 0 / 0 / 4 / 15 |
| 40 | 800 | 0.15 | 100 | 0 / 0 / 17 / 16 | 0 / 0 / 2 / 0 | 0 / 0 / 31 / 16 | 0 / 0 / 10 / 8 |
| 40 | 800 | 0.3 | 100 | 0 / 0 / 16 / 10 | 0 / 0 / 1 / 4 | 0 / 0 / 33 / 14 | 0 / 0 / 10 / 12 |
| 40 | 800 | 0.5 | 100 | 0 / 0 / 11 / 11 | 0 / 0 / 1 / 2 | 0 / 0 / 28 / 10 | 0 / 0 / 14 / 23 |
| 100 | 200 | 0.15 | 26 | 0 / 0 / 5 / 5 | 0 / 0 / 2 / 0 | 0 / 0 / 9 / 4 | 0 / 0 / 0 / 1 |
| 100 | 200 | 0.3 | 26 | 0 / 0 / 3 / 1 | 0 / 0 / 1 / 0 | 2 / 0 / 9 / 4 | 0 / 0 / 2 / 4 |
| 100 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 0 / 0 / 1 / 1 | 0 / 0 / 7 / 4 | 0 / 0 / 3 / 7 |
| 100 | 400 | 0.15 | 50 | 0 / 0 / 6 / 11 | 0 / 0 / 2 / 5 | 0 / 0 / 17 / 6 | 1 / 0 / 2 / 0 |
| 100 | 400 | 0.3 | 50 | 0 / 0 / 5 / 4 | 0 / 0 / 1 / 0 | 0 / 0 / 17 / 6 | 0 / 0 / 7 / 10 |
| 100 | 400 | 0.5 | 50 | 0 / 0 / 3 / 3 | 0 / 0 / 2 / 2 | 4 / 0 / 12 / 5 | 0 / 0 / 1 / 18 |
| 100 | 800 | 0.15 | 100 | 0 / 0 / 20 / 13 | 0 / 0 / 1 / 1 | 0 / 0 / 27 / 20 | 1 / 0 / 9 / 8 |
| 100 | 800 | 0.3 | 100 | 2 / 0 / 13 / 11 | 0 / 0 / 4 / 1 | 2 / 0 / 34 / 11 | 0 / 0 / 11 / 11 |
| 100 | 800 | 0.5 | 100 | 1 / 0 / 7 / 14 | 0 / 0 / 2 / 1 | 0 / 0 / 28 / 10 | 0 / 0 / 11 / 26 |
| 400 | 200 | 0.15 | 26 | 0 / 0 / 5 / 5 | 0 / 0 / 2 / 0 | 0 / 0 / 8 / 5 | 0 / 0 / 0 / 1 |
| 400 | 200 | 0.3 | 26 | 0 / 0 / 2 / 2 | 0 / 0 / 0 / 1 | 0 / 0 / 12 / 3 | 0 / 0 / 2 / 4 |
| 400 | 200 | 0.5 | 26 | 0 / 0 / 0 / 3 | 1 / 0 / 1 / 0 | 0 / 0 / 8 / 3 | 0 / 0 / 4 / 6 |
| 400 | 400 | 0.15 | 50 | 0 / 0 / 11 / 6 | 0 / 0 / 3 / 4 | 0 / 0 / 17 / 6 | 0 / 0 / 2 / 1 |
| 400 | 400 | 0.3 | 50 | 0 / 0 / 4 / 5 | 0 / 0 / 1 / 0 | 0 / 0 / 20 / 3 | 1 / 0 / 9 / 7 |
| 400 | 400 | 0.5 | 50 | 0 / 0 / 3 / 3 | 0 / 0 / 3 / 1 | 1 / 0 / 14 / 6 | 0 / 0 / 5 / 14 |
| 400 | 800 | 0.15 | 100 | 2 / 0 / 18 / 13 | 0 / 0 / 1 / 1 | 0 / 0 / 40 / 7 | 0 / 0 / 9 / 9 |
| 400 | 800 | 0.3 | 100 | 2 / 0 / 15 / 9 | 0 / 0 / 2 / 3 | 0 / 0 / 40 / 7 | 0 / 0 / 8 / 14 |
| 400 | 800 | 0.5 | 100 | 1 / 0 / 8 / 13 | 0 / 0 / 0 / 3 | 0 / 0 / 29 / 9 | 1 / 0 / 12 / 24 |

### A-plus, light off at the end of full power

| cells | trials | sigma | scored | true rewind | true pause | true recover | true switch |
|---|---|---|---|---|---|---|---|
| 10 | 200 | 0.15 | 26 | 0 / 0 / 4 / 6 | 0 / 0 / 1 / 1 | 0 / 0 / 4 / 9 | 0 / 0 / 0 / 1 |
| 10 | 200 | 0.3 | 26 | 0 / 0 / 1 / 3 | 0 / 0 / 0 / 1 | 0 / 0 / 10 / 5 | 0 / 0 / 2 / 4 |
| 10 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 0 / 0 / 2 / 0 | 0 / 0 / 4 / 7 | 0 / 0 / 7 / 3 |
| 10 | 400 | 0.15 | 50 | 0 / 0 / 11 / 6 | 0 / 0 / 3 / 4 | 0 / 0 / 9 / 14 | 0 / 0 / 0 / 3 |
| 10 | 400 | 0.3 | 50 | 0 / 0 / 6 / 3 | 0 / 0 / 1 / 0 | 0 / 0 / 14 / 9 | 0 / 0 / 11 / 6 |
| 10 | 400 | 0.5 | 50 | 0 / 0 / 4 / 2 | 0 / 0 / 2 / 2 | 0 / 0 / 14 / 7 | 0 / 0 / 9 / 10 |
| 10 | 800 | 0.15 | 100 | 0 / 0 / 14 / 19 | 0 / 0 / 0 / 2 | 0 / 0 / 23 / 24 | 0 / 0 / 11 / 7 |
| 10 | 800 | 0.3 | 100 | 0 / 0 / 14 / 12 | 0 / 0 / 4 / 1 | 0 / 0 / 26 / 21 | 1 / 0 / 13 / 8 |
| 10 | 800 | 0.5 | 100 | 0 / 0 / 13 / 9 | 0 / 0 / 3 / 0 | 0 / 0 / 23 / 15 | 0 / 0 / 20 / 17 |
| 15 | 200 | 0.15 | 26 | 0 / 0 / 5 / 5 | 0 / 0 / 1 / 1 | 0 / 0 / 9 / 4 | 0 / 0 / 1 / 0 |
| 15 | 200 | 0.3 | 26 | 1 / 0 / 2 / 1 | 1 / 0 / 0 / 0 | 3 / 0 / 7 / 5 | 1 / 0 / 3 / 2 |
| 15 | 200 | 0.5 | 26 | 0 / 0 / 3 / 0 | 0 / 0 / 1 / 1 | 0 / 0 / 7 / 4 | 0 / 0 / 6 / 4 |
| 15 | 400 | 0.15 | 50 | 0 / 0 / 12 / 5 | 0 / 0 / 3 / 4 | 0 / 0 / 11 / 12 | 0 / 0 / 1 / 2 |
| 15 | 400 | 0.3 | 50 | 0 / 0 / 5 / 4 | 0 / 0 / 1 / 0 | 0 / 0 / 15 / 8 | 0 / 0 / 8 / 9 |
| 15 | 400 | 0.5 | 50 | 0 / 0 / 4 / 2 | 0 / 0 / 2 / 2 | 0 / 0 / 9 / 12 | 0 / 0 / 8 / 11 |
| 15 | 800 | 0.15 | 100 | 0 / 0 / 17 / 16 | 0 / 0 / 1 / 1 | 0 / 0 / 27 / 20 | 0 / 0 / 8 / 10 |
| 15 | 800 | 0.3 | 100 | 0 / 0 / 17 / 9 | 0 / 0 / 1 / 4 | 0 / 0 / 25 / 22 | 0 / 0 / 9 / 13 |
| 15 | 800 | 0.5 | 100 | 0 / 0 / 13 / 9 | 0 / 0 / 3 / 0 | 0 / 0 / 21 / 17 | 0 / 0 / 19 / 18 |
| 20 | 200 | 0.15 | 26 | 0 / 0 / 4 / 6 | 0 / 0 / 2 / 0 | 1 / 0 / 6 / 6 | 0 / 0 / 1 / 0 |
| 20 | 200 | 0.3 | 26 | 0 / 0 / 3 / 1 | 0 / 0 / 1 / 0 | 0 / 0 / 8 / 7 | 0 / 0 / 5 / 1 |
| 20 | 200 | 0.5 | 26 | 0 / 0 / 2 / 1 | 0 / 0 / 2 / 0 | 0 / 0 / 6 / 5 | 0 / 0 / 5 / 5 |
| 20 | 400 | 0.15 | 50 | 0 / 0 / 5 / 12 | 0 / 0 / 1 / 6 | 0 / 0 / 12 / 11 | 0 / 0 / 2 / 1 |
| 20 | 400 | 0.3 | 50 | 0 / 0 / 4 / 5 | 0 / 0 / 1 / 0 | 0 / 0 / 15 / 8 | 0 / 0 / 12 / 5 |
| 20 | 400 | 0.5 | 50 | 0 / 0 / 0 / 6 | 0 / 0 / 2 / 2 | 0 / 0 / 9 / 12 | 0 / 0 / 9 / 10 |
| 20 | 800 | 0.15 | 100 | 0 / 0 / 13 / 20 | 0 / 0 / 2 / 0 | 0 / 0 / 28 / 19 | 0 / 0 / 7 / 11 |
| 20 | 800 | 0.3 | 100 | 0 / 0 / 11 / 15 | 0 / 0 / 2 / 3 | 0 / 0 / 26 / 21 | 0 / 0 / 12 / 10 |
| 20 | 800 | 0.5 | 100 | 0 / 0 / 15 / 7 | 0 / 0 / 1 / 2 | 0 / 0 / 19 / 19 | 0 / 0 / 16 / 21 |
| 40 | 200 | 0.15 | 26 | 0 / 0 / 7 / 3 | 0 / 0 / 0 / 2 | 0 / 0 / 9 / 4 | 0 / 0 / 1 / 0 |
| 40 | 200 | 0.3 | 26 | 0 / 0 / 0 / 4 | 0 / 0 / 0 / 1 | 0 / 0 / 7 / 8 | 0 / 0 / 5 / 1 |
| 40 | 200 | 0.5 | 26 | 0 / 0 / 2 / 1 | 0 / 0 / 2 / 0 | 0 / 0 / 6 / 5 | 0 / 0 / 4 / 6 |
| 40 | 400 | 0.15 | 50 | 0 / 0 / 10 / 7 | 0 / 0 / 3 / 4 | 0 / 0 / 11 / 12 | 0 / 0 / 1 / 2 |
| 40 | 400 | 0.3 | 50 | 0 / 0 / 7 / 2 | 0 / 0 / 1 / 0 | 0 / 0 / 15 / 8 | 0 / 0 / 9 / 8 |
| 40 | 400 | 0.5 | 50 | 0 / 0 / 5 / 1 | 0 / 0 / 3 / 1 | 0 / 0 / 17 / 4 | 0 / 0 / 8 / 11 |
| 40 | 800 | 0.15 | 100 | 0 / 0 / 17 / 16 | 0 / 0 / 1 / 1 | 0 / 0 / 29 / 18 | 0 / 0 / 10 / 8 |
| 40 | 800 | 0.3 | 100 | 0 / 0 / 17 / 9 | 0 / 0 / 1 / 4 | 0 / 0 / 29 / 18 | 0 / 0 / 10 / 12 |
| 40 | 800 | 0.5 | 100 | 0 / 0 / 17 / 5 | 0 / 0 / 2 / 1 | 0 / 0 / 21 / 17 | 0 / 0 / 21 / 16 |
| 100 | 200 | 0.15 | 26 | 0 / 0 / 8 / 2 | 0 / 0 / 1 / 1 | 0 / 0 / 7 / 6 | 0 / 0 / 1 / 0 |
| 100 | 200 | 0.3 | 26 | 0 / 0 / 3 / 1 | 0 / 0 / 0 / 1 | 0 / 0 / 11 / 4 | 0 / 0 / 5 / 1 |
| 100 | 200 | 0.5 | 26 | 0 / 0 / 2 / 1 | 0 / 0 / 2 / 0 | 0 / 0 / 7 / 4 | 0 / 0 / 3 / 7 |
| 100 | 400 | 0.15 | 50 | 0 / 0 / 10 / 7 | 0 / 0 / 3 / 4 | 0 / 0 / 16 / 7 | 0 / 0 / 1 / 2 |
| 100 | 400 | 0.3 | 50 | 0 / 0 / 7 / 2 | 0 / 0 / 1 / 0 | 0 / 0 / 16 / 7 | 0 / 0 / 10 / 7 |
| 100 | 400 | 0.5 | 50 | 0 / 0 / 3 / 3 | 0 / 0 / 3 / 1 | 4 / 0 / 13 / 4 | 0 / 0 / 11 / 8 |
| 100 | 800 | 0.15 | 100 | 0 / 0 / 20 / 13 | 0 / 0 / 1 / 1 | 0 / 0 / 23 / 24 | 0 / 0 / 10 / 8 |
| 100 | 800 | 0.3 | 100 | 0 / 0 / 17 / 9 | 0 / 0 / 3 / 2 | 0 / 0 / 31 / 16 | 0 / 0 / 9 / 13 |
| 100 | 800 | 0.5 | 100 | 1 / 0 / 16 / 5 | 0 / 0 / 3 / 0 | 0 / 0 / 26 / 12 | 0 / 0 / 21 / 16 |
| 400 | 200 | 0.15 | 26 | 0 / 0 / 7 / 3 | 0 / 0 / 2 / 0 | 0 / 0 / 11 / 2 | 0 / 0 / 1 / 0 |
| 400 | 200 | 0.3 | 26 | 0 / 0 / 2 / 2 | 0 / 0 / 0 / 1 | 0 / 0 / 11 / 4 | 0 / 0 / 4 / 2 |
| 400 | 200 | 0.5 | 26 | 0 / 0 / 2 / 1 | 1 / 0 / 1 / 0 | 1 / 0 / 6 / 4 | 0 / 0 / 7 / 3 |
| 400 | 400 | 0.15 | 50 | 0 / 0 / 15 / 2 | 0 / 0 / 3 / 4 | 0 / 0 / 19 / 4 | 0 / 0 / 1 / 2 |
| 400 | 400 | 0.3 | 50 | 0 / 0 / 6 / 3 | 0 / 0 / 1 / 0 | 0 / 0 / 22 / 1 | 0 / 0 / 14 / 3 |
| 400 | 400 | 0.5 | 50 | 0 / 0 / 3 / 3 | 0 / 0 / 3 / 1 | 1 / 0 / 14 / 6 | 0 / 0 / 11 / 8 |
| 400 | 800 | 0.15 | 100 | 1 / 1 / 21 / 10 | 0 / 0 / 2 / 0 | 2 / 6 / 33 / 6 | 1 / 1 / 10 / 6 |
| 400 | 800 | 0.3 | 100 | 1 / 0 / 19 / 6 | 0 / 0 / 4 / 1 | 0 / 0 / 40 / 7 | 0 / 0 / 13 / 9 |
| 400 | 800 | 0.5 | 100 | 1 / 0 / 15 / 6 | 0 / 0 / 3 / 0 | 0 / 0 / 31 / 7 | 1 / 0 / 16 / 20 |

### A-plus, light off at the end of the ramp

| cells | trials | sigma | scored | true rewind | true pause | true recover | true switch |
|---|---|---|---|---|---|---|---|
| 10 | 200 | 0.15 | 26 | 0 / 0 / 4 / 6 | 0 / 0 / 1 / 1 | 0 / 0 / 5 / 8 | 0 / 0 / 0 / 1 |
| 10 | 200 | 0.3 | 26 | 0 / 0 / 1 / 3 | 0 / 0 / 0 / 1 | 0 / 0 / 10 / 5 | 0 / 0 / 3 / 3 |
| 10 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 0 / 0 / 2 / 0 | 0 / 0 / 4 / 7 | 0 / 0 / 7 / 3 |
| 10 | 400 | 0.15 | 50 | 0 / 0 / 10 / 7 | 0 / 0 / 3 / 4 | 0 / 0 / 8 / 15 | 0 / 0 / 2 / 1 |
| 10 | 400 | 0.3 | 50 | 0 / 0 / 6 / 3 | 0 / 0 / 1 / 0 | 0 / 0 / 13 / 10 | 0 / 0 / 6 / 11 |
| 10 | 400 | 0.5 | 50 | 0 / 0 / 4 / 2 | 0 / 0 / 2 / 2 | 0 / 0 / 12 / 9 | 0 / 0 / 5 / 14 |
| 10 | 800 | 0.15 | 100 | 0 / 0 / 17 / 16 | 0 / 0 / 1 / 1 | 0 / 0 / 24 / 23 | 0 / 0 / 10 / 8 |
| 10 | 800 | 0.3 | 100 | 1 / 0 / 12 / 13 | 0 / 0 / 2 / 3 | 2 / 0 / 26 / 19 | 0 / 0 / 14 / 8 |
| 10 | 800 | 0.5 | 100 | 0 / 0 / 14 / 8 | 0 / 0 / 3 / 0 | 0 / 0 / 22 / 16 | 0 / 0 / 21 / 16 |
| 15 | 200 | 0.15 | 26 | 0 / 0 / 5 / 5 | 0 / 0 / 1 / 1 | 0 / 0 / 10 / 3 | 0 / 0 / 0 / 1 |
| 15 | 200 | 0.3 | 26 | 0 / 0 / 3 / 1 | 1 / 0 / 0 / 0 | 1 / 0 / 7 / 7 | 1 / 0 / 2 / 3 |
| 15 | 200 | 0.5 | 26 | 0 / 0 / 0 / 3 | 0 / 0 / 2 / 0 | 0 / 0 / 6 / 5 | 0 / 0 / 4 / 6 |
| 15 | 400 | 0.15 | 50 | 0 / 0 / 11 / 6 | 0 / 0 / 4 / 3 | 0 / 0 / 10 / 13 | 0 / 0 / 2 / 1 |
| 15 | 400 | 0.3 | 50 | 0 / 0 / 3 / 6 | 0 / 0 / 1 / 0 | 0 / 0 / 15 / 8 | 0 / 0 / 12 / 5 |
| 15 | 400 | 0.5 | 50 | 0 / 0 / 4 / 2 | 0 / 0 / 2 / 2 | 0 / 0 / 9 / 12 | 0 / 0 / 8 / 11 |
| 15 | 800 | 0.15 | 100 | 0 / 0 / 17 / 16 | 0 / 0 / 1 / 1 | 0 / 0 / 28 / 19 | 0 / 0 / 9 / 9 |
| 15 | 800 | 0.3 | 100 | 0 / 0 / 12 / 14 | 0 / 0 / 1 / 4 | 0 / 0 / 29 / 18 | 0 / 0 / 10 / 12 |
| 15 | 800 | 0.5 | 100 | 0 / 0 / 14 / 8 | 0 / 0 / 1 / 2 | 0 / 0 / 20 / 18 | 0 / 0 / 17 / 20 |
| 20 | 200 | 0.15 | 26 | 0 / 0 / 5 / 5 | 0 / 0 / 2 / 0 | 0 / 0 / 7 / 6 | 0 / 0 / 1 / 0 |
| 20 | 200 | 0.3 | 26 | 0 / 0 / 2 / 2 | 0 / 0 / 0 / 1 | 0 / 0 / 9 / 6 | 0 / 0 / 5 / 1 |
| 20 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 0 / 0 / 2 / 0 | 0 / 0 / 8 / 3 | 0 / 0 / 3 / 7 |
| 20 | 400 | 0.15 | 50 | 0 / 0 / 5 / 12 | 0 / 0 / 2 / 5 | 0 / 0 / 17 / 6 | 0 / 0 / 2 / 1 |
| 20 | 400 | 0.3 | 50 | 0 / 0 / 4 / 5 | 0 / 0 / 1 / 0 | 0 / 0 / 11 / 12 | 0 / 0 / 13 / 4 |
| 20 | 400 | 0.5 | 50 | 0 / 0 / 3 / 3 | 0 / 0 / 3 / 1 | 0 / 0 / 12 / 9 | 0 / 0 / 9 / 10 |
| 20 | 800 | 0.15 | 100 | 0 / 0 / 11 / 22 | 0 / 0 / 2 / 0 | 0 / 0 / 24 / 23 | 0 / 0 / 7 / 11 |
| 20 | 800 | 0.3 | 100 | 0 / 0 / 14 / 12 | 0 / 0 / 2 / 3 | 0 / 0 / 26 / 21 | 0 / 0 / 13 / 9 |
| 20 | 800 | 0.5 | 100 | 0 / 0 / 13 / 9 | 0 / 0 / 0 / 3 | 0 / 0 / 22 / 16 | 0 / 0 / 14 / 23 |
| 40 | 200 | 0.15 | 26 | 0 / 0 / 7 / 3 | 0 / 0 / 2 / 0 | 0 / 0 / 6 / 7 | 0 / 0 / 0 / 1 |
| 40 | 200 | 0.3 | 26 | 0 / 0 / 0 / 4 | 0 / 0 / 0 / 1 | 0 / 0 / 8 / 7 | 0 / 0 / 5 / 1 |
| 40 | 200 | 0.5 | 26 | 0 / 0 / 0 / 3 | 0 / 0 / 2 / 0 | 0 / 0 / 7 / 4 | 0 / 0 / 3 / 7 |
| 40 | 400 | 0.15 | 50 | 0 / 0 / 7 / 10 | 0 / 0 / 4 / 3 | 0 / 0 / 17 / 6 | 0 / 0 / 1 / 2 |
| 40 | 400 | 0.3 | 50 | 0 / 0 / 3 / 6 | 0 / 0 / 1 / 0 | 0 / 0 / 16 / 7 | 0 / 0 / 9 / 8 |
| 40 | 400 | 0.5 | 50 | 0 / 0 / 1 / 5 | 0 / 0 / 4 / 0 | 0 / 0 / 15 / 6 | 0 / 0 / 5 / 14 |
| 40 | 800 | 0.15 | 100 | 0 / 0 / 15 / 18 | 0 / 0 / 1 / 1 | 0 / 0 / 32 / 15 | 0 / 0 / 9 / 9 |
| 40 | 800 | 0.3 | 100 | 0 / 0 / 16 / 10 | 0 / 0 / 1 / 4 | 0 / 0 / 33 / 14 | 0 / 0 / 10 / 12 |
| 40 | 800 | 0.5 | 100 | 0 / 0 / 13 / 9 | 0 / 0 / 1 / 2 | 0 / 0 / 25 / 13 | 0 / 0 / 18 / 19 |
| 100 | 200 | 0.15 | 26 | 0 / 0 / 5 / 5 | 0 / 0 / 1 / 1 | 0 / 0 / 9 / 4 | 0 / 0 / 0 / 1 |
| 100 | 200 | 0.3 | 26 | 0 / 0 / 3 / 1 | 0 / 0 / 0 / 1 | 0 / 0 / 12 / 3 | 0 / 0 / 2 / 4 |
| 100 | 200 | 0.5 | 26 | 0 / 0 / 1 / 2 | 0 / 0 / 1 / 1 | 0 / 0 / 7 / 4 | 0 / 0 / 3 / 7 |
| 100 | 400 | 0.15 | 50 | 0 / 0 / 9 / 8 | 0 / 0 / 2 / 5 | 0 / 0 / 15 / 8 | 1 / 0 / 1 / 1 |
| 100 | 400 | 0.3 | 50 | 0 / 0 / 5 / 4 | 0 / 0 / 1 / 0 | 0 / 0 / 16 / 7 | 0 / 0 / 7 / 10 |
| 100 | 400 | 0.5 | 50 | 0 / 0 / 2 / 4 | 0 / 0 / 3 / 1 | 4 / 0 / 12 / 5 | 0 / 0 / 1 / 18 |
| 100 | 800 | 0.15 | 100 | 0 / 0 / 19 / 14 | 0 / 0 / 1 / 1 | 0 / 0 / 27 / 20 | 0 / 0 / 9 / 9 |
| 100 | 800 | 0.3 | 100 | 0 / 0 / 16 / 10 | 0 / 0 / 2 / 3 | 1 / 0 / 34 / 12 | 0 / 0 / 8 / 14 |
| 100 | 800 | 0.5 | 100 | 1 / 0 / 8 / 13 | 0 / 0 / 2 / 1 | 0 / 0 / 28 / 10 | 0 / 0 / 12 / 25 |
| 400 | 200 | 0.15 | 26 | 0 / 0 / 7 / 3 | 0 / 0 / 2 / 0 | 0 / 0 / 10 / 3 | 0 / 0 / 0 / 1 |
| 400 | 200 | 0.3 | 26 | 0 / 0 / 1 / 3 | 0 / 0 / 0 / 1 | 0 / 0 / 14 / 1 | 0 / 0 / 2 / 4 |
| 400 | 200 | 0.5 | 26 | 0 / 0 / 0 / 3 | 1 / 0 / 1 / 0 | 0 / 0 / 8 / 3 | 0 / 0 / 4 / 6 |
| 400 | 400 | 0.15 | 50 | 0 / 0 / 12 / 5 | 0 / 0 / 3 / 4 | 0 / 0 / 18 / 5 | 0 / 0 / 2 / 1 |
| 400 | 400 | 0.3 | 50 | 0 / 0 / 3 / 6 | 0 / 0 / 1 / 0 | 0 / 0 / 22 / 1 | 1 / 0 / 5 / 11 |
| 400 | 400 | 0.5 | 50 | 0 / 0 / 1 / 5 | 0 / 0 / 2 / 2 | 1 / 0 / 17 / 3 | 0 / 0 / 2 / 17 |
| 400 | 800 | 0.15 | 100 | 1 / 0 / 17 / 15 | 0 / 0 / 1 / 1 | 5 / 3 / 36 / 3 | 1 / 1 / 7 / 9 |
| 400 | 800 | 0.3 | 100 | 2 / 0 / 11 / 13 | 0 / 0 / 2 / 3 | 0 / 0 / 42 / 5 | 0 / 0 / 8 / 14 |
| 400 | 800 | 0.5 | 100 | 1 / 0 / 8 / 13 | 0 / 0 / 1 / 2 | 0 / 0 / 28 / 10 | 1 / 0 / 13 / 23 |

## Error budget of the switching prediction (T-T11)

The switching prediction rests on seven estimated quantities: the position from spikes, the scaling to +1 and -1, the drift, the noise, the light timing, the ridge reference and the forward simulation. Each run takes the truth at steps 1 to k and the fitted quantity after, so the gain from k - 1 to k is what fitting step k costs once the steps before it are true. A second set takes the truth everywhere except one fitted step. True quantities are expressed in the coordinates the position steps produce, and the rivals share every step except their own drift and noise (`intention.bio.toy.ablation`). Every scored silenced trial of the two_wells sessions is pooled.

![Error budget of A-plus's switching prediction. grid seed 0, commit bccfee5, config hash aab70fa2b78d259e](figures/error_budget_small.png)

### A-plus, 100 cells, light off at the end of full power

| Run | Store log-likelihood | Gain from this step | Calibration slope | single_well | cue_driven |
|---|---|---|---|---|---|
| every step fitted | -316.8 |  | 0.39 | -307.5 | -307.8 |
| true to step 1 (position) | -285.1 | +31.7 | 0.57 | -296.6 | -308.6 |
| true to step 2 (scaling) | -286.3 | -1.2 | 0.56 | -299.1 | -310.6 |
| true to step 3 (drift) | -279.8 | +6.6 | 0.60 | -299.1 | -310.6 |
| true to step 4 (noise) | -267.8 | +11.9 | 0.78 | -299.1 | -310.6 |
| true to step 5 (light timing) | -272.4 | -4.6 | 0.72 | -304.0 | -310.8 |
| true to step 6 (ridge reference) | -273.1 | -0.7 | 0.72 | -304.0 | -310.8 |
| true to step 7 (forward) | -270.3 | +2.8 | 1.30 | -293.7 | -300.3 |

| Only this step fitted | Store log-likelihood | Cost against every step true | Calibration slope |
|---|---|---|---|
| 1, position | -357.0 | 86.7 | 0.19 |
| 2, scaling | -270.3 | 0.0 | 1.30 |
| 3, drift | -276.5 | 6.2 | 1.04 |
| 4, noise | -269.3 | -0.9 | 1.01 |
| 5, light timing | -266.7 | -3.6 | 1.33 |
| 6, ridge reference | -269.9 | -0.4 | 1.31 |
| 7, forward | -273.1 | 2.8 | 0.72 |

Four-class confusion of the store over 528 scored trials, rows the true class and columns the predicted, each in the order rewind, pause, recover, switch: every step fitted [[1, 0, 86, 43], [0, 0, 17, 10], [4, 0, 150, 84], [0, 0, 71, 62]], every step true [[39, 0, 75, 16], [7, 0, 17, 3], [38, 0, 174, 26], [17, 0, 70, 46]].

### A-plus, 400 cells, light off at the end of full power

| Run | Store log-likelihood | Gain from this step | Calibration slope | single_well | cue_driven |
|---|---|---|---|---|---|
| every step fitted | -298.3 |  | 0.48 | -286.6 | -279.2 |
| true to step 1 (position) | -286.9 | +11.4 | 0.55 | -299.5 | -306.5 |
| true to step 2 (scaling) | -286.9 | -0.0 | 0.56 | -300.6 | -306.9 |
| true to step 3 (drift) | -279.1 | +7.8 | 0.60 | -300.6 | -306.9 |
| true to step 4 (noise) | -267.8 | +11.3 | 0.78 | -300.6 | -306.9 |
| true to step 5 (light timing) | -272.1 | -4.3 | 0.73 | -305.4 | -312.2 |
| true to step 6 (ridge reference) | -272.0 | +0.1 | 0.74 | -305.4 | -312.2 |
| true to step 7 (forward) | -270.0 | +1.9 | 1.33 | -292.6 | -300.9 |

| Only this step fitted | Store log-likelihood | Cost against every step true | Calibration slope |
|---|---|---|---|
| 1, position | -282.9 | 12.9 | 0.58 |
| 2, scaling | -270.0 | 0.0 | 1.33 |
| 3, drift | -277.6 | 7.5 | 0.99 |
| 4, noise | -268.8 | -1.2 | 1.03 |
| 5, light timing | -267.1 | -2.9 | 1.32 |
| 6, ridge reference | -270.2 | 0.2 | 1.32 |
| 7, forward | -272.0 | 1.9 | 0.74 |

Four-class confusion of the store over 528 scored trials, rows the true class and columns the predicted, each in the order rewind, pause, recover, switch: every step fitted [[3, 1, 90, 36], [1, 0, 19, 7], [4, 6, 187, 41], [2, 1, 77, 53]], every step true [[39, 0, 74, 17], [7, 0, 17, 3], [41, 0, 171, 26], [16, 0, 72, 45]].

### A-plus, 100 cells, light off at the end of the ramp

| Run | Store log-likelihood | Gain from this step | Calibration slope | single_well | cue_driven |
|---|---|---|---|---|---|
| every step fitted | -289.0 |  | 0.78 | -280.1 | -277.3 |
| true to step 1 (position) | -229.1 | +59.9 | 0.85 | -244.1 | -260.9 |
| true to step 2 (scaling) | -229.3 | -0.2 | 0.85 | -243.0 | -259.5 |
| true to step 3 (drift) | -223.6 | +5.7 | 0.87 | -243.0 | -259.5 |
| true to step 4 (noise) | -223.9 | -0.3 | 1.10 | -243.0 | -259.5 |
| true to step 5 (light timing) | -211.0 | +12.9 | 1.07 | -226.5 | -241.1 |
| true to step 6 (ridge reference) | -206.0 | +5.0 | 1.12 | -226.5 | -241.1 |
| true to step 7 (forward) | -206.0 | +0.0 | 1.12 | -226.5 | -241.1 |

| Only this step fitted | Store log-likelihood | Cost against every step true | Calibration slope |
|---|---|---|---|
| 1, position | -431.1 | 225.1 | 0.23 |
| 2, scaling | -206.0 | 0.0 | 1.12 |
| 3, drift | -211.3 | 5.3 | 1.10 |
| 4, noise | -205.3 | -0.7 | 0.88 |
| 5, light timing | -220.2 | 14.2 | 1.17 |
| 6, ridge reference | -211.0 | 5.0 | 1.07 |
| 7, forward | -206.0 | 0.0 | 1.12 |

Four-class confusion of the store over 528 scored trials, rows the true class and columns the predicted, each in the order rewind, pause, recover, switch: every step fitted [[1, 0, 68, 61], [0, 0, 13, 14], [5, 0, 160, 73], [1, 0, 43, 89]], every step true [[47, 1, 38, 44], [9, 0, 12, 6], [26, 0, 188, 24], [16, 0, 22, 95]].

### A-plus, 400 cells, light off at the end of the ramp

| Run | Store log-likelihood | Gain from this step | Calibration slope | single_well | cue_driven |
|---|---|---|---|---|---|
| every step fitted | -266.2 |  | 0.68 | -250.2 | -246.9 |
| true to step 1 (position) | -224.8 | +41.4 | 0.88 | -246.9 | -262.1 |
| true to step 2 (scaling) | -224.2 | +0.6 | 0.89 | -244.1 | -259.2 |
| true to step 3 (drift) | -219.5 | +4.7 | 0.90 | -244.1 | -259.2 |
| true to step 4 (noise) | -219.7 | -0.2 | 1.15 | -244.1 | -259.2 |
| true to step 5 (light timing) | -210.0 | +9.7 | 1.08 | -227.1 | -238.8 |
| true to step 6 (ridge reference) | -205.7 | +4.3 | 1.13 | -227.1 | -238.8 |
| true to step 7 (forward) | -205.7 | +0.0 | 1.13 | -227.1 | -238.8 |

| Only this step fitted | Store log-likelihood | Cost against every step true | Calibration slope |
|---|---|---|---|
| 1, position | -291.8 | 86.1 | 0.41 |
| 2, scaling | -205.7 | 0.0 | 1.13 |
| 3, drift | -210.4 | 4.7 | 1.11 |
| 4, noise | -205.2 | -0.5 | 0.89 |
| 5, light timing | -219.4 | 13.7 | 1.17 |
| 6, ridge reference | -210.0 | 4.3 | 1.08 |
| 7, forward | -205.7 | 0.0 | 1.13 |

Four-class confusion of the store over 528 scored trials, rows the true class and columns the predicted, each in the order rewind, pause, recover, switch: every step fitted [[4, 0, 60, 66], [1, 0, 13, 13], [6, 3, 195, 34], [3, 1, 43, 86]], every step true [[44, 1, 41, 44], [10, 0, 12, 5], [25, 0, 191, 22], [18, 0, 23, 92]].

### A, 100 cells, light off at the end of full power

| Run | Store log-likelihood | Gain from this step | Calibration slope | single_well | cue_driven |
|---|---|---|---|---|---|
| every step fitted | -379.6 |  | 0.17 | -309.3 | -316.9 |
| true to step 1 (position) | -314.8 | +64.8 | 0.35 | -303.7 | -294.6 |
| true to step 2 (scaling) | -315.8 | -1.0 | 0.35 | -306.9 | -296.1 |
| true to step 3 (drift) | -285.7 | +30.2 | 0.56 | -306.9 | -296.1 |
| true to step 4 (noise) | -269.8 | +15.9 | 0.77 | -306.9 | -296.1 |
| true to step 5 (light timing) | -275.9 | -6.2 | 0.69 | -311.1 | -300.2 |
| true to step 6 (ridge reference) | -273.1 | +2.9 | 0.72 | -311.1 | -300.2 |
| true to step 7 (forward) | -270.3 | +2.8 | 1.30 | -300.0 | -289.7 |

| Only this step fitted | Store log-likelihood | Cost against every step true | Calibration slope |
|---|---|---|---|
| 1, position | -357.0 | 86.7 | 0.19 |
| 2, scaling | -270.3 | 0.0 | 1.30 |
| 3, drift | -300.0 | 29.7 | 0.42 |
| 4, noise | -268.5 | -1.8 | 0.97 |
| 5, light timing | -266.7 | -3.6 | 1.33 |
| 6, ridge reference | -272.1 | 1.8 | 1.24 |
| 7, forward | -273.1 | 2.8 | 0.72 |

Four-class confusion of the store over 528 scored trials, rows the true class and columns the predicted, each in the order rewind, pause, recover, switch: every step fitted [[3, 0, 83, 44], [2, 0, 16, 9], [6, 0, 150, 82], [1, 0, 68, 64]], every step true [[39, 0, 75, 16], [7, 0, 17, 3], [38, 0, 174, 26], [17, 0, 70, 46]].

### A, 400 cells, light off at the end of full power

| Run | Store log-likelihood | Gain from this step | Calibration slope | single_well | cue_driven |
|---|---|---|---|---|---|
| every step fitted | -364.2 |  | 0.22 | -291.9 | -288.7 |
| true to step 1 (position) | -296.1 | +68.1 | 0.47 | -307.0 | -295.7 |
| true to step 2 (scaling) | -296.9 | -0.8 | 0.48 | -309.6 | -296.8 |
| true to step 3 (drift) | -282.6 | +14.3 | 0.58 | -309.6 | -296.8 |
| true to step 4 (noise) | -268.9 | +13.8 | 0.77 | -309.6 | -296.8 |
| true to step 5 (light timing) | -273.6 | -4.8 | 0.71 | -312.7 | -301.9 |
| true to step 6 (ridge reference) | -272.0 | +1.7 | 0.74 | -312.7 | -301.9 |
| true to step 7 (forward) | -270.0 | +1.9 | 1.33 | -299.9 | -292.0 |

| Only this step fitted | Store log-likelihood | Cost against every step true | Calibration slope |
|---|---|---|---|
| 1, position | -282.9 | 12.9 | 0.58 |
| 2, scaling | -270.0 | 0.0 | 1.33 |
| 3, drift | -284.5 | 14.5 | 0.66 |
| 4, noise | -267.4 | -2.6 | 1.02 |
| 5, light timing | -267.1 | -2.9 | 1.32 |
| 6, ridge reference | -270.7 | 0.7 | 1.30 |
| 7, forward | -272.0 | 1.9 | 0.74 |

Four-class confusion of the store over 528 scored trials, rows the true class and columns the predicted, each in the order rewind, pause, recover, switch: every step fitted [[5, 0, 93, 32], [1, 0, 19, 7], [2, 0, 186, 50], [2, 0, 69, 62]], every step true [[39, 0, 74, 17], [7, 0, 17, 3], [41, 0, 171, 26], [16, 0, 72, 45]].

### A, 100 cells, light off at the end of the ramp

| Run | Store log-likelihood | Gain from this step | Calibration slope | single_well | cue_driven |
|---|---|---|---|---|---|
| every step fitted | -334.5 |  | 0.43 | -280.2 | -284.7 |
| true to step 1 (position) | -245.3 | +89.3 | 0.68 | -249.5 | -244.6 |
| true to step 2 (scaling) | -246.2 | -0.9 | 0.68 | -248.7 | -241.6 |
| true to step 3 (drift) | -223.8 | +22.4 | 0.84 | -248.7 | -241.6 |
| true to step 4 (noise) | -223.6 | +0.2 | 1.12 | -248.7 | -241.6 |
| true to step 5 (light timing) | -209.6 | +13.9 | 1.10 | -231.1 | -225.9 |
| true to step 6 (ridge reference) | -206.0 | +3.6 | 1.12 | -231.1 | -225.9 |
| true to step 7 (forward) | -206.0 | +0.0 | 1.12 | -231.1 | -225.9 |

| Only this step fitted | Store log-likelihood | Cost against every step true | Calibration slope |
|---|---|---|---|
| 1, position | -431.1 | 225.1 | 0.23 |
| 2, scaling | -206.0 | 0.0 | 1.12 |
| 3, drift | -217.5 | 11.5 | 1.03 |
| 4, noise | -206.1 | 0.0 | 0.83 |
| 5, light timing | -220.2 | 14.2 | 1.17 |
| 6, ridge reference | -209.6 | 3.6 | 1.10 |
| 7, forward | -206.0 | 0.0 | 1.12 |

Four-class confusion of the store over 528 scored trials, rows the true class and columns the predicted, each in the order rewind, pause, recover, switch: every step fitted [[3, 0, 63, 64], [0, 0, 16, 11], [8, 0, 160, 70], [2, 0, 46, 85]], every step true [[47, 1, 38, 44], [9, 0, 12, 6], [26, 0, 188, 24], [16, 0, 22, 95]].

### A, 400 cells, light off at the end of the ramp

| Run | Store log-likelihood | Gain from this step | Calibration slope | single_well | cue_driven |
|---|---|---|---|---|---|
| every step fitted | -316.5 |  | 0.44 | -253.4 | -256.7 |
| true to step 1 (position) | -232.6 | +83.9 | 0.78 | -253.3 | -248.0 |
| true to step 2 (scaling) | -233.2 | -0.6 | 0.78 | -251.3 | -244.7 |
| true to step 3 (drift) | -218.6 | +14.6 | 0.88 | -251.3 | -244.7 |
| true to step 4 (noise) | -218.8 | -0.2 | 1.16 | -251.3 | -244.7 |
| true to step 5 (light timing) | -205.3 | +13.4 | 1.13 | -232.9 | -225.6 |
| true to step 6 (ridge reference) | -205.7 | -0.3 | 1.13 | -232.9 | -225.6 |
| true to step 7 (forward) | -205.7 | +0.0 | 1.13 | -232.9 | -225.6 |

| Only this step fitted | Store log-likelihood | Cost against every step true | Calibration slope |
|---|---|---|---|
| 1, position | -291.8 | 86.1 | 0.41 |
| 2, scaling | -205.7 | 0.0 | 1.13 |
| 3, drift | -212.6 | 7.0 | 1.08 |
| 4, noise | -205.2 | -0.5 | 0.86 |
| 5, light timing | -219.4 | 13.7 | 1.17 |
| 6, ridge reference | -205.3 | -0.3 | 1.13 |
| 7, forward | -205.7 | 0.0 | 1.13 |

Four-class confusion of the store over 528 scored trials, rows the true class and columns the predicted, each in the order rewind, pause, recover, switch: every step fitted [[5, 0, 66, 59], [1, 0, 13, 13], [1, 0, 188, 49], [2, 0, 51, 80]], every step true [[44, 1, 41, 44], [10, 0, 12, 5], [25, 0, 191, 22], [18, 0, 23, 92]].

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
