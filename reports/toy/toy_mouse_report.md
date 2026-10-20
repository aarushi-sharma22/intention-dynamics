# Toy mouse report (draft)

Nothing in this report is a result about mice. It describes a simulated brain whose landscape was chosen, run to test the fitting code against a known answer.

This draft comes from the --small run: 54 sessions, one per landscape, trial count and noise level, each scored at 6 cell counts, grid seed 0, commit dd6f1d6, config hash aab70fa2b78d259e. It covers Route A and A-plus, each with light off read at the end of full power and at the end of the ramp (D-90). Route B and the full sweep of decision candidates come later, so no decision is recommended yet. Built by `scripts/bio/build_toy_report.py` from `reports/toy/runs/`.

Route A's invented wells, its unobserved ridge and its weak switching prediction, below, are findings about the method, not bugs (T-T01 to T-T03, D-90). A-plus and Route B are the two responses to the unobserved ridge.

## Methods

Each session simulates the ball by Euler-Maruyama at 1 ms under one of six landscapes, with a quarter of each side's trials silenced under the half_delay protocol and the push strength g = 4.7 (D-84). Each session draws 400 cells, and each cell count draws its own subsample. Route A counts spikes per bin as one Poisson draw whose mean is the rate summed over the bin's 1 ms steps, which has the same distribution as summing the 1 ms counts (D-89). The training trials that build the coding direction are never reused for the drift fit, and every record lists its training split (D-89). The real-data held-out test will need the same separation.

Route A's settings here: bins of 50 ms smoothed by a Gaussian of 1 bin, a training fraction of 0.5, the last 600 ms of the delay, rescaling on its last 100 ms, 25 drift bins with at least 20 pairs each, and a cubic smoothing spline. The true points are mapped onto the projection's axis by a line fitted to the true z, used for scoring only. On two_wells_deepening the truth is the landscape at the middle of the fit's window.

A-plus adds to the drift fit the recovery phase of every silenced trial, the pairs from the first bin that starts at or after its measured light off to the go cue, from positions only. A test shows its drift estimate is unchanged when the silenced trials' simulated outcomes are shuffled. The silenced trials that A-plus scores are the same trials whose recovery phases enter its drift estimate, so its switching numbers are in sample. The real-data test will need those trials split.

The switching prediction gives each silenced trial a fake raised-cosine trace at the default noise, reads it with rule C6, takes the fitted position over the 50 ms after the measured light off, and runs 1,000 forward runs from there to the go cue under each model. A trial's predicted probability is the fraction of runs that end across the reference from its position at light onset.

## The ridge and the switching prediction on two_wells

Per variant, at the two largest cell counts: the sessions whose true ridge lies inside the fit's binned range and outside its widest empty stretch, and the summed log-likelihood of the silenced trials' outcomes under the store and both rivals.

| cells | route | light off | ridge inside the data | log-likelihood, store | log-likelihood, single_well | log-likelihood, cue_driven | store beats both |
|---|---|---|---|---|---|---|---|
| 100 | A | the end of full power | 1 of 9 | -821.8 | -690.5 | -702.4 | no |
| 100 | A | the end of the ramp | 1 of 9 | -761.9 | -653.9 | -663.0 | no |
| 100 | A-plus | the end of full power | 9 of 9 | -742.9 | -690.4 | -673.7 | no |
| 100 | A-plus | the end of the ramp | 9 of 9 | -702.3 | -655.4 | -632.4 | no |
| 400 | A | the end of full power | 1 of 9 | -799.9 | -657.0 | -673.8 | no |
| 400 | A | the end of the ramp | 1 of 9 | -755.4 | -628.9 | -650.5 | no |
| 400 | A-plus | the end of full power | 9 of 9 | -672.0 | -651.4 | -629.0 | no |
| 400 | A-plus | the end of the ramp | 9 of 9 | -614.1 | -622.8 | -584.7 | no |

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
| two_wells | 0 / 8 / 9 / 0 | 2 / 8 / 9 / 2 | 2 / 9 / 9 / 2 | 3 / 6 / 7 / 2 | 9 / 2 / 2 / 6 | 9 / 0 / 0 / 9 |
| two_wells_deepening | 0 / 9 / 9 / 0 | 1 / 7 / 9 / 1 | 3 / 9 / 9 / 1 | 4 / 9 / 9 / 2 | 9 / 6 / 6 / 8 | 9 / 1 / 1 / 9 |
| single_well | 9 / 4 / 4 / 9 | 9 / 3 / 3 / 9 | 9 / 1 / 1 / 9 | 9 / 5 / 5 / 9 | 9 / 3 / 3 / 9 | 8 / 3 / 3 / 8 |
| cue_driven | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 7 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 9 / 9 / 9 / 0 | 7 / 9 / 8 / 2 | 8 / 9 / 8 / 1 | 2 / 9 / 3 / 5 | 1 / 9 / 2 / 5 | 0 / 9 / 1 / 7 |
| line | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 7 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 |

Match tolerance 0.15:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 8 / 9 / 0 | 2 / 8 / 9 / 1 | 2 / 9 / 9 / 2 | 3 / 7 / 7 / 1 | 9 / 5 / 5 / 4 | 9 / 0 / 0 / 4 |
| two_wells_deepening | 0 / 9 / 9 / 0 | 1 / 7 / 9 / 0 | 3 / 9 / 9 / 1 | 4 / 9 / 9 / 1 | 9 / 7 / 7 / 7 | 9 / 4 / 4 / 8 |
| single_well | 9 / 4 / 4 / 9 | 9 / 4 / 4 / 9 | 9 / 5 / 5 / 9 | 9 / 7 / 7 / 9 | 9 / 4 / 4 / 9 | 8 / 5 / 5 / 8 |
| cue_driven | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 7 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 9 / 9 / 9 / 0 | 7 / 9 / 8 / 2 | 8 / 9 / 8 / 1 | 2 / 9 / 4 / 2 | 1 / 9 / 4 / 4 | 0 / 9 / 2 / 4 |
| line | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 7 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 |

Match tolerance 0.35:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 6 / 9 / 0 | 2 / 6 / 7 / 2 | 2 / 8 / 9 / 2 | 3 / 4 / 6 / 3 | 9 / 2 / 2 / 9 | 9 / 0 / 0 / 9 |
| two_wells_deepening | 0 / 8 / 9 / 0 | 1 / 7 / 9 / 1 | 3 / 9 / 9 / 1 | 4 / 8 / 8 / 3 | 9 / 3 / 3 / 9 | 9 / 0 / 0 / 9 |
| single_well | 9 / 4 / 4 / 9 | 9 / 1 / 1 / 9 | 9 / 1 / 1 / 9 | 9 / 2 / 2 / 9 | 9 / 0 / 0 / 9 | 8 / 3 / 3 / 8 |
| cue_driven | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 7 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 9 / 9 / 9 / 0 | 7 / 9 / 7 / 2 | 8 / 9 / 8 / 1 | 2 / 9 / 3 / 7 | 1 / 9 / 1 / 6 | 0 / 9 / 0 / 9 |
| line | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 7 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 |

Median absolute error of the found bottoms / ridges at the headline tolerance:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0.122 / none | 0.118 / 0.17 | none / 0.0433 | 0.0729 / 0.143 | 0.0969 / 0.0298 | 0.0362 / 0.153 |
| two_wells_deepening | none / none | 0.018 / 0.213 | 0.144 / 0.0406 | 0.0518 / 0.0961 | 0.101 / 0.0735 | 0.104 / 0.0618 |
| single_well | 0.0408 / none | 0.0992 / none | 0.134 / none | 0.175 / none | 0.0247 / none | 0.102 / none |
| cue_driven | none / none | none / none | none / none | none / none | none / none | none / none |
| slope_barrier | none / none | 0.0541 / 0.0654 | 0.127 / 0.111 | 0.0462 / 0.167 | 0.122 / 0.0869 | 0.0963 / 0.137 |
| line | none / none | none / none | none / none | none / none | none / none | none / none |

Between tolerances 0.15 and 0.35, the share of fits that invented or missed a stable point changes by up to 0.56.

Where the data reach: the median widest empty stretch of the binned range, and the fits whose mapped true ridge lies inside it.

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 |
| two_wells_deepening | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 |
| single_well | 0 | 0 | 0 | 0 | 0 | 0 |
| cue_driven | 0 | 0 | 0 | 0 | 0 | 0.396 |
| slope_barrier | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 1 of 9 | 0 / 1 of 9 | 0.31 / 3 of 9 |
| line | 0 | 0 | 0 | 0 | 0 | 0 |

### A-plus, light off at the end of the ramp

Match tolerance 0.25:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 6 / 9 / 0 | 3 / 5 / 6 / 1 | 2 / 6 / 8 / 2 | 5 / 4 / 6 / 4 | 9 / 1 / 1 / 6 | 9 / 0 / 0 / 9 |
| two_wells_deepening | 0 / 8 / 9 / 0 | 1 / 8 / 9 / 1 | 1 / 7 / 9 / 0 | 7 / 7 / 7 / 4 | 9 / 4 / 4 / 9 | 9 / 1 / 1 / 8 |
| single_well | 9 / 4 / 4 / 9 | 9 / 2 / 2 / 9 | 9 / 1 / 1 / 9 | 9 / 5 / 5 / 9 | 9 / 1 / 1 / 9 | 9 / 4 / 4 / 9 |
| cue_driven | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 8 / 9 / 8 / 1 | 5 / 9 / 7 / 2 | 7 / 9 / 7 / 2 | 2 / 9 / 3 / 6 | 0 / 9 / 2 / 7 | 0 / 9 / 1 / 6 |
| line | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 5 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 |

Match tolerance 0.15:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 6 / 9 / 0 | 3 / 6 / 7 / 1 | 2 / 9 / 9 / 0 | 5 / 5 / 6 / 3 | 9 / 3 / 3 / 5 | 9 / 0 / 0 / 8 |
| two_wells_deepening | 0 / 9 / 9 / 0 | 1 / 8 / 9 / 1 | 1 / 8 / 9 / 0 | 7 / 9 / 9 / 3 | 9 / 7 / 7 / 8 | 9 / 4 / 4 / 7 |
| single_well | 9 / 6 / 6 / 9 | 9 / 5 / 5 / 9 | 9 / 2 / 2 / 9 | 9 / 7 / 7 / 9 | 9 / 3 / 3 / 9 | 9 / 5 / 5 / 9 |
| cue_driven | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 8 / 9 / 8 / 0 | 5 / 9 / 7 / 1 | 7 / 9 / 9 / 2 | 2 / 9 / 4 / 3 | 0 / 9 / 3 / 5 | 0 / 9 / 3 / 5 |
| line | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 5 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 |

Match tolerance 0.35:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 4 / 9 / 0 | 3 / 5 / 6 / 2 | 2 / 6 / 8 / 2 | 5 / 2 / 5 / 5 | 9 / 1 / 1 / 9 | 9 / 0 / 0 / 9 |
| two_wells_deepening | 0 / 8 / 9 / 0 | 1 / 7 / 8 / 1 | 1 / 6 / 8 / 1 | 7 / 6 / 6 / 5 | 9 / 2 / 2 / 9 | 9 / 0 / 0 / 9 |
| single_well | 9 / 4 / 4 / 9 | 9 / 2 / 2 / 9 | 9 / 0 / 0 / 9 | 9 / 3 / 3 / 9 | 9 / 1 / 1 / 9 | 9 / 2 / 2 / 9 |
| cue_driven | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 8 / 9 / 8 / 1 | 5 / 9 / 6 / 3 | 7 / 9 / 7 / 2 | 2 / 9 / 3 / 7 | 0 / 9 / 1 / 8 | 0 / 9 / 0 / 7 |
| line | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 9 | 0 / 9 / 0 / 6 | 0 / 9 / 0 / 5 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 |

Median absolute error of the found bottoms / ridges at the headline tolerance:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0.0805 / none | 0.0891 / 0.064 | 0.16 / 0.218 | 0.0716 / 0.0579 | 0.0459 / 0.0965 | 0.0395 / 0.0946 |
| two_wells_deepening | 0.192 / none | 0.0916 / 0.0205 | 0.132 / none | 0.199 / 0.125 | 0.104 / 0.0835 | 0.11 / 0.0461 |
| single_well | 0.0446 / none | 0.142 / none | 0.0694 / none | 0.186 / none | 0.0353 / none | 0.125 / none |
| cue_driven | none / none | none / none | none / none | none / none | none / none | none / none |
| slope_barrier | 0.00243 / 0.22 | 0.0725 / 0.126 | 0.209 / 0.0834 | 0.098 / 0.138 | 0.115 / 0.136 | 0.102 / 0.0843 |
| line | none / none | none / none | none / none | none / none | none / none | none / none |

Between tolerances 0.15 and 0.35, the share of fits that invented or missed a stable point changes by up to 0.56.

Where the data reach: the median widest empty stretch of the binned range, and the fits whose mapped true ridge lies inside it.

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 |
| two_wells_deepening | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 |
| single_well | 0 | 0 | 0 | 0 | 0 | 0 |
| cue_driven | 0 | 0 | 0 | 0 | 0 | 0.839 |
| slope_barrier | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 2 of 9 | 0.492 / 4 of 9 | 1.02 / 7 of 9 |
| line | 0 | 0 | 0 | 0 | 0 | 0 |

![Fitted drift bins on two_wells at the largest cell count against the true drift, for each fit. grid seed 0, commit dd6f1d6, config hash aab70fa2b78d259e.](figures/drift_variants_small.png)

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
| two_wells | none (0) | 0.367 (2) | 0.468 (2) | 0.453 (3) | 0.462 (9) | 0.42 (9) |
| two_wells_deepening | none (0) | 0.474 (1) | 0.383 (3) | 0.395 (4) | 0.452 (9) | 0.465 (9) |

| landscape | sigma | true | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|---|---|
| two_wells | 0.15 | 60 | none (0) | 2.21 (1) | none (0) | none (0) | 7.1 (3) | 44.6 (3) |
| two_wells | 0.3 | 60 | none (0) | 2.81 (1) | 0.959 (1) | 1.96 (1) | 5.86 (3) | 35 (3) |
| two_wells | 0.5 | 29.1 | none (0) | none (0) | 0.706 (1) | 4.44 (2) | 6.9 (3) | 27.2 (3) |
| two_wells_deepening | 0.15 | 60 | none (0) | none (0) | 0.851 (1) | 5.82 (1) | 8.32 (3) | 60 (3) |
| two_wells_deepening | 0.3 | 60 | none (0) | none (0) | 0.782 (1) | 4.18 (2) | 5.85 (3) | 26.2 (3) |
| two_wells_deepening | 0.5 | 22.2 | none (0) | 1.56 (1) | 1.81 (1) | 5.11 (1) | 4.12 (3) | 18.8 (3) |

### A-plus, light off at the end of the ramp

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | none (0) | 0.283 (3) | 0.315 (2) | 0.382 (5) | 0.455 (9) | 0.444 (9) |
| two_wells_deepening | none (0) | 0.419 (1) | 0.46 (1) | 0.384 (7) | 0.43 (9) | 0.476 (9) |

| landscape | sigma | true | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|---|---|
| two_wells | 0.15 | 60 | none (0) | 2.77 (1) | none (0) | none (0) | 8.2 (3) | 60 (3) |
| two_wells | 0.3 | 60 | none (0) | 2.84 (1) | 1.27 (1) | 3.17 (2) | 7.1 (3) | 47.8 (3) |
| two_wells | 0.5 | 29.1 | none (0) | 2.67 (1) | 1.36 (1) | 4.22 (3) | 7.72 (3) | 32.2 (3) |
| two_wells_deepening | 0.15 | 60 | none (0) | none (0) | none (0) | 2.63 (3) | 9.59 (3) | 60 (3) |
| two_wells_deepening | 0.3 | 60 | none (0) | none (0) | none (0) | 4.49 (3) | 6.87 (3) | 37.5 (3) |
| two_wells_deepening | 0.5 | 22.2 | none (0) | 1.78 (1) | 2.34 (1) | 5.6 (1) | 4.41 (3) | 21.9 (3) |

## Switching prediction on two_wells

### A, light off at the end of full power

| cells | sessions | silenced trials | switched | log-likelihood, store | log-likelihood, single_well | log-likelihood, cue_driven |
|---|---|---|---|---|---|---|
| 10 | 9 | 1050 | 270 | -731.3 | -747.2 | -759.8 |
| 15 | 9 | 1050 | 270 | -724.0 | -723.5 | -730.4 |
| 20 | 9 | 1050 | 270 | -722.6 | -723.1 | -732.6 |
| 40 | 9 | 1050 | 270 | -715.7 | -704.8 | -702.8 |
| 100 | 9 | 1050 | 270 | -821.8 | -690.5 | -702.4 |
| 400 | 9 | 1050 | 270 | -799.9 | -657.0 | -673.8 |

| model | decile | mean prediction | observed switch fraction | trials |
|---|---|---|---|---|
| store | 1 | 0.06 | 0.18 | 626 |
| store | 2 | 0.21 | 0.21 | 633 |
| store | 3 | 0.33 | 0.23 | 630 |
| store | 4 | 0.40 | 0.23 | 623 |
| store | 5 | 0.44 | 0.24 | 626 |
| store | 6 | 0.48 | 0.27 | 641 |
| store | 7 | 0.52 | 0.27 | 630 |
| store | 8 | 0.56 | 0.29 | 626 |
| store | 9 | 0.62 | 0.29 | 633 |
| store | 10 | 0.80 | 0.36 | 632 |
| single_well | 1 | 0.23 | 0.20 | 628 |
| single_well | 2 | 0.37 | 0.20 | 620 |
| single_well | 3 | 0.42 | 0.21 | 630 |
| single_well | 4 | 0.45 | 0.22 | 614 |
| single_well | 5 | 0.47 | 0.28 | 644 |
| single_well | 6 | 0.49 | 0.29 | 642 |
| single_well | 7 | 0.51 | 0.28 | 632 |
| single_well | 8 | 0.54 | 0.29 | 629 |
| single_well | 9 | 0.57 | 0.26 | 625 |
| single_well | 10 | 0.65 | 0.33 | 636 |
| cue_driven | 1 | 0.23 | 0.18 | 623 |
| cue_driven | 2 | 0.34 | 0.21 | 635 |
| cue_driven | 3 | 0.39 | 0.23 | 618 |
| cue_driven | 4 | 0.43 | 0.24 | 639 |
| cue_driven | 5 | 0.47 | 0.27 | 621 |
| cue_driven | 6 | 0.50 | 0.24 | 629 |
| cue_driven | 7 | 0.53 | 0.27 | 637 |
| cue_driven | 8 | 0.57 | 0.28 | 630 |
| cue_driven | 9 | 0.61 | 0.31 | 636 |
| cue_driven | 10 | 0.70 | 0.35 | 632 |

### A, light off at the end of the ramp

| cells | sessions | silenced trials | switched | log-likelihood, store | log-likelihood, single_well | log-likelihood, cue_driven |
|---|---|---|---|---|---|---|
| 10 | 9 | 1050 | 270 | -737.2 | -747.1 | -755.7 |
| 15 | 9 | 1050 | 270 | -713.7 | -712.6 | -718.8 |
| 20 | 9 | 1050 | 270 | -718.5 | -720.5 | -724.5 |
| 40 | 9 | 1050 | 270 | -688.4 | -681.4 | -679.8 |
| 100 | 9 | 1050 | 270 | -761.9 | -653.9 | -663.0 |
| 400 | 9 | 1050 | 270 | -755.4 | -628.9 | -650.5 |

| model | decile | mean prediction | observed switch fraction | trials |
|---|---|---|---|---|
| store | 1 | 0.05 | 0.08 | 630 |
| store | 2 | 0.21 | 0.18 | 620 |
| store | 3 | 0.33 | 0.20 | 636 |
| store | 4 | 0.40 | 0.23 | 623 |
| store | 5 | 0.45 | 0.25 | 638 |
| store | 6 | 0.49 | 0.25 | 627 |
| store | 7 | 0.54 | 0.27 | 628 |
| store | 8 | 0.59 | 0.27 | 634 |
| store | 9 | 0.68 | 0.36 | 631 |
| store | 10 | 0.87 | 0.47 | 633 |
| single_well | 1 | 0.19 | 0.09 | 625 |
| single_well | 2 | 0.35 | 0.16 | 629 |
| single_well | 3 | 0.41 | 0.20 | 619 |
| single_well | 4 | 0.45 | 0.24 | 627 |
| single_well | 5 | 0.47 | 0.23 | 627 |
| single_well | 6 | 0.50 | 0.30 | 633 |
| single_well | 7 | 0.53 | 0.28 | 647 |
| single_well | 8 | 0.56 | 0.29 | 607 |
| single_well | 9 | 0.60 | 0.30 | 654 |
| single_well | 10 | 0.74 | 0.47 | 632 |
| cue_driven | 1 | 0.19 | 0.09 | 621 |
| cue_driven | 2 | 0.33 | 0.18 | 624 |
| cue_driven | 3 | 0.38 | 0.21 | 641 |
| cue_driven | 4 | 0.43 | 0.21 | 618 |
| cue_driven | 5 | 0.47 | 0.22 | 642 |
| cue_driven | 6 | 0.51 | 0.26 | 633 |
| cue_driven | 7 | 0.55 | 0.26 | 619 |
| cue_driven | 8 | 0.59 | 0.30 | 641 |
| cue_driven | 9 | 0.65 | 0.36 | 631 |
| cue_driven | 10 | 0.78 | 0.48 | 630 |

### A-plus, light off at the end of full power

| cells | sessions | silenced trials | switched | log-likelihood, store | log-likelihood, single_well | log-likelihood, cue_driven |
|---|---|---|---|---|---|---|
| 10 | 9 | 1050 | 270 | -725.7 | -743.4 | -769.3 |
| 15 | 9 | 1050 | 270 | -734.2 | -723.7 | -711.5 |
| 20 | 9 | 1050 | 270 | -723.5 | -723.2 | -721.4 |
| 40 | 9 | 1050 | 270 | -734.2 | -707.2 | -700.9 |
| 100 | 9 | 1050 | 270 | -742.9 | -690.4 | -673.7 |
| 400 | 9 | 1050 | 270 | -672.0 | -651.4 | -629.0 |

| model | decile | mean prediction | observed switch fraction | trials |
|---|---|---|---|---|
| store | 1 | 0.16 | 0.18 | 628 |
| store | 2 | 0.29 | 0.24 | 629 |
| store | 3 | 0.38 | 0.20 | 620 |
| store | 4 | 0.43 | 0.29 | 641 |
| store | 5 | 0.46 | 0.27 | 608 |
| store | 6 | 0.49 | 0.26 | 643 |
| store | 7 | 0.52 | 0.27 | 625 |
| store | 8 | 0.55 | 0.24 | 645 |
| store | 9 | 0.59 | 0.28 | 631 |
| store | 10 | 0.73 | 0.32 | 630 |
| single_well | 1 | 0.25 | 0.20 | 627 |
| single_well | 2 | 0.38 | 0.20 | 629 |
| single_well | 3 | 0.43 | 0.20 | 632 |
| single_well | 4 | 0.46 | 0.26 | 629 |
| single_well | 5 | 0.48 | 0.27 | 619 |
| single_well | 6 | 0.49 | 0.27 | 617 |
| single_well | 7 | 0.51 | 0.28 | 635 |
| single_well | 8 | 0.53 | 0.26 | 635 |
| single_well | 9 | 0.56 | 0.27 | 634 |
| single_well | 10 | 0.63 | 0.35 | 643 |
| cue_driven | 1 | 0.24 | 0.16 | 618 |
| cue_driven | 2 | 0.34 | 0.19 | 635 |
| cue_driven | 3 | 0.38 | 0.22 | 633 |
| cue_driven | 4 | 0.42 | 0.23 | 623 |
| cue_driven | 5 | 0.46 | 0.25 | 638 |
| cue_driven | 6 | 0.49 | 0.26 | 628 |
| cue_driven | 7 | 0.52 | 0.31 | 633 |
| cue_driven | 8 | 0.56 | 0.30 | 625 |
| cue_driven | 9 | 0.60 | 0.30 | 633 |
| cue_driven | 10 | 0.68 | 0.35 | 634 |

### A-plus, light off at the end of the ramp

| cells | sessions | silenced trials | switched | log-likelihood, store | log-likelihood, single_well | log-likelihood, cue_driven |
|---|---|---|---|---|---|---|
| 10 | 9 | 1050 | 270 | -724.4 | -744.5 | -760.8 |
| 15 | 9 | 1050 | 270 | -722.6 | -713.5 | -699.0 |
| 20 | 9 | 1050 | 270 | -713.2 | -719.2 | -711.9 |
| 40 | 9 | 1050 | 270 | -695.7 | -681.9 | -671.5 |
| 100 | 9 | 1050 | 270 | -702.3 | -655.4 | -632.4 |
| 400 | 9 | 1050 | 270 | -614.1 | -622.8 | -584.7 |

| model | decile | mean prediction | observed switch fraction | trials |
|---|---|---|---|---|
| store | 1 | 0.13 | 0.10 | 630 |
| store | 2 | 0.29 | 0.18 | 624 |
| store | 3 | 0.38 | 0.20 | 635 |
| store | 4 | 0.43 | 0.24 | 629 |
| store | 5 | 0.47 | 0.22 | 607 |
| store | 6 | 0.50 | 0.24 | 637 |
| store | 7 | 0.53 | 0.24 | 637 |
| store | 8 | 0.56 | 0.33 | 631 |
| store | 9 | 0.63 | 0.33 | 638 |
| store | 10 | 0.81 | 0.48 | 632 |
| single_well | 1 | 0.20 | 0.09 | 629 |
| single_well | 2 | 0.36 | 0.17 | 628 |
| single_well | 3 | 0.42 | 0.21 | 629 |
| single_well | 4 | 0.45 | 0.23 | 625 |
| single_well | 5 | 0.48 | 0.25 | 614 |
| single_well | 6 | 0.50 | 0.30 | 648 |
| single_well | 7 | 0.53 | 0.28 | 616 |
| single_well | 8 | 0.55 | 0.26 | 640 |
| single_well | 9 | 0.59 | 0.32 | 638 |
| single_well | 10 | 0.73 | 0.48 | 633 |
| cue_driven | 1 | 0.18 | 0.08 | 628 |
| cue_driven | 2 | 0.31 | 0.16 | 624 |
| cue_driven | 3 | 0.37 | 0.20 | 636 |
| cue_driven | 4 | 0.41 | 0.22 | 619 |
| cue_driven | 5 | 0.45 | 0.24 | 626 |
| cue_driven | 6 | 0.50 | 0.25 | 646 |
| cue_driven | 7 | 0.54 | 0.28 | 621 |
| cue_driven | 8 | 0.58 | 0.32 | 636 |
| cue_driven | 9 | 0.63 | 0.32 | 634 |
| cue_driven | 10 | 0.75 | 0.50 | 630 |

![Calibration of the predicted switch probability on two_wells, store and both rivals, per variant. grid seed 0, commit dd6f1d6, config hash aab70fa2b78d259e.](figures/calibration_variants_small.png)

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
- On two_wells the store's switching log-likelihood is below both rivals' at 40, 100, 400 cell counts and above both at 10, 20 cell counts.
- A proposal: this is consistent with the empty stretch around the ridge, where the switch is decided, and with reading light off at the end of full power while the toy's push goes on through the ramp.
- The rates move a lot across the match tolerances: 32 of 72 landscape, cell count and measure combinations change by 0.2 or more between 0.15 and 0.35.
- A proposal: the fit often places a point between 0.15 and 0.35 from the truth, so how sharply it locates points is itself a result of this stage.
- On the fake sinusoid at the default noise, the rise count is exact for rise waits of 0, 1, 2, 4 ms and merges cycles from 6 ms.

### A-plus, light off at the end of full power

- At the headline tolerance, A-plus, light off at the end of full power found every bottom of two_wells and invented none in 0 of 9, 0 of 9, 0 of 9, 2 of 9, 7 of 9, 9 of 9 sessions at 10, 15, 20, 40, 100, 400 cells.
- On cue_driven, A-plus, light off at the end of full power invented at least one stable point in 54 of 54 fits across all cell counts.
- On line, A-plus, light off at the end of full power invented at least one stable point in 54 of 54 fits across all cell counts.
- On slope_barrier, A-plus, light off at the end of full power invented at least one stable point in 54 of 54 fits across all cell counts.
- At 100 cells, the true ridge of two_wells lies in no empty stretch of the binned range in any of 9 sessions.
- At 400 cells, the true ridge of two_wells lies in no empty stretch of the binned range in any of 9 sessions.
- On two_wells the store's switching log-likelihood is below both rivals' at 15, 20, 40, 100, 400 cell counts and above both at 10 cell counts.
- The rates move a lot across the match tolerances: 22 of 72 landscape, cell count and measure combinations change by 0.2 or more between 0.15 and 0.35.

### A-plus, light off at the end of the ramp

- At the headline tolerance, A-plus, light off at the end of the ramp found every bottom of two_wells and invented none in 0 of 9, 3 of 9, 1 of 9, 3 of 9, 8 of 9, 9 of 9 sessions at 10, 15, 20, 40, 100, 400 cells.
- On cue_driven, A-plus, light off at the end of the ramp invented at least one stable point in 54 of 54 fits across all cell counts.
- On line, A-plus, light off at the end of the ramp invented at least one stable point in 54 of 54 fits across all cell counts.
- On slope_barrier, A-plus, light off at the end of the ramp invented at least one stable point in 54 of 54 fits across all cell counts.
- At 100 cells, the true ridge of two_wells lies in no empty stretch of the binned range in any of 9 sessions.
- At 400 cells, the true ridge of two_wells lies in no empty stretch of the binned range in any of 9 sessions.
- On two_wells the store's switching log-likelihood is below both rivals' at 15, 40, 100 cell counts and above both at 10 cell counts.
- The rates move a lot across the match tolerances: 27 of 72 landscape, cell count and measure combinations change by 0.2 or more between 0.15 and 0.35.

Between the fits: A-plus puts the ridge of two_wells inside the data, but at 10 to 40 cells it finds both bottoms in fewer sessions than Route A, and it still invents wells on the rivals. On switching, the cue_driven rival is refitted on the same pooled pairs as the store, and the silenced trials' recovery phases drift towards their cued side, which a drift by side describes. Both are proposals.

Every model over-predicts switching on two_wells. Over the silenced trials, the mean predicted probability lies between 0.44 and 0.49 across models and variants, against an observed switch fraction of 0.26. A proposal: a forward run counts as a switch whenever it ends across the reference, while the true class excludes the trials that end within 0.2 of their start or of zero, the rewind and pause trials, which are 31% of the silenced trials here.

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
- A-plus's switching numbers are in sample, because the silenced trials it scores also feed its drift estimate.
