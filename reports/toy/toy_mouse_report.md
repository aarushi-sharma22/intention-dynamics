# Toy mouse report (draft)

Nothing in this report is a result about mice. It describes a simulated brain whose landscape was chosen, run to test the fitting code against a known answer.

This draft comes from the --small run: 54 sessions, one per landscape, trial count and noise level, each scored at 6 cell counts, grid seed 0, commit aa11295, config hash aab70fa2b78d259e. Route A only. Route B and the full sweep of decision candidates come later, so no decision is recommended yet. Built by `scripts/bio/build_toy_report.py` from `reports/toy/runs/`.

## Methods

Each session simulates the ball by Euler-Maruyama at 1 ms under one of six landscapes, with a quarter of each side's trials silenced under the half_delay protocol and the push strength g = 4.7 (D-84). Each session draws 400 cells, and each cell count draws its own subsample. Route A counts spikes per bin as one Poisson draw whose mean is the rate summed over the bin's 1 ms steps, which has the same distribution as summing the 1 ms counts (D-89). The training trials that build the coding direction are never reused for the drift fit, and every record lists its training split (D-89). The real-data held-out test will need the same separation.

Route A's settings here: bins of 50 ms smoothed by a Gaussian of 1 bin, a training fraction of 0.5, the last 600 ms of the delay, rescaling on its last 100 ms, 25 drift bins with at least 20 pairs each, and a cubic smoothing spline. The true points are mapped onto the projection's axis by a line fitted to the true z, used for scoring only. On two_wells_deepening the truth is the landscape at the middle of the fit's window.

The switching prediction gives each silenced trial a fake raised-cosine trace at the default noise, reads it with rule C6, takes the fitted position over the 50 ms after the end of full power, and runs 1,000 forward runs to the go cue under each model. A trial's predicted probability is the fraction of runs that end across the reference from its position at light onset.

## Recovery

Each cell gives, over the sessions of that landscape and cell count, the fits that found the right number of stable points / invented a stable point / missed one / found every true ridge and invented none. Wall bowls and neutral stretches are not counted. The headline tolerance is 0.25.

### Match tolerance 0.25

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 4 / 6 / 7 / 1 | 7 / 2 / 3 / 4 | 5 / 1 / 4 / 4 | 8 / 2 / 2 / 7 | 9 / 0 / 0 / 8 | 9 / 0 / 0 / 9 |
| two_wells_deepening | 2 / 4 / 8 / 1 | 4 / 2 / 6 / 2 | 3 / 5 / 6 / 2 | 7 / 2 / 3 / 7 | 9 / 1 / 1 / 8 | 9 / 1 / 1 / 8 |
| single_well | 9 / 5 / 5 / 9 | 9 / 4 / 4 / 9 | 9 / 5 / 5 / 9 | 9 / 6 / 6 / 8 | 9 / 4 / 4 / 9 | 9 / 4 / 4 / 8 |
| cue_driven | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 4 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 7 / 9 / 7 / 2 | 5 / 9 / 7 / 0 | 7 / 9 / 7 / 2 | 2 / 9 / 3 / 6 | 0 / 9 / 2 / 4 | 0 / 9 / 0 / 3 |
| line | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 4 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

### Match tolerance 0.15

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 4 / 6 / 7 / 0 | 7 / 4 / 5 / 2 | 5 / 3 / 5 / 4 | 8 / 5 / 5 / 3 | 9 / 1 / 1 / 6 | 9 / 0 / 0 / 8 |
| two_wells_deepening | 2 / 6 / 8 / 0 | 4 / 5 / 8 / 2 | 3 / 6 / 7 / 0 | 7 / 4 / 4 / 3 | 9 / 3 / 3 / 6 | 9 / 3 / 3 / 6 |
| single_well | 9 / 6 / 6 / 9 | 9 / 5 / 5 / 9 | 9 / 6 / 6 / 9 | 9 / 7 / 7 / 8 | 9 / 5 / 5 / 9 | 9 / 5 / 5 / 8 |
| cue_driven | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 4 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 7 / 9 / 8 / 1 | 5 / 9 / 8 / 0 | 7 / 9 / 9 / 1 | 2 / 9 / 7 / 3 | 0 / 9 / 3 / 3 | 0 / 9 / 2 / 2 |
| line | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 4 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

### Match tolerance 0.35

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 4 / 3 / 6 / 2 | 7 / 2 / 3 / 6 | 5 / 1 / 4 / 4 | 8 / 1 / 1 / 8 | 9 / 0 / 0 / 9 | 9 / 0 / 0 / 9 |
| two_wells_deepening | 2 / 4 / 8 / 1 | 4 / 2 / 6 / 3 | 3 / 5 / 6 / 2 | 7 / 1 / 2 / 7 | 9 / 1 / 1 / 9 | 9 / 0 / 0 / 9 |
| single_well | 9 / 4 / 4 / 9 | 9 / 3 / 3 / 9 | 9 / 2 / 2 / 9 | 9 / 4 / 4 / 8 | 9 / 1 / 1 / 9 | 9 / 3 / 3 / 8 |
| cue_driven | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 4 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 2 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |
| slope_barrier | 7 / 9 / 7 / 2 | 5 / 9 / 6 / 2 | 7 / 9 / 7 / 2 | 2 / 9 / 2 / 6 | 0 / 9 / 1 / 5 | 0 / 9 / 0 / 5 |
| line | 0 / 9 / 0 / 8 | 0 / 9 / 0 / 4 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 1 | 0 / 9 / 0 / 0 | 0 / 9 / 0 / 0 |

Median absolute error of the found bottoms / ridges, on the projection's axis, at the headline tolerance:

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0.0622 / 0.204 | 0.0903 / 0.159 | 0.0371 / 0.0454 | 0.0677 / 0.153 | 0.0335 / 0.0812 | 0.0262 / 0.068 |
| two_wells_deepening | 0.149 / 0.24 | 0.142 / 0.0527 | 0.11 / 0.198 | 0.0603 / 0.185 | 0.0934 / 0.113 | 0.11 / 0.0982 |
| single_well | 0.0911 / none | 0.127 / none | 0.0864 / none | 0.141 / none | 0.0484 / none | 0.0831 / none |
| cue_driven | none / none | none / none | none / none | none / none | none / none | none / none |
| slope_barrier | 0.0978 / 0.133 | 0.187 / none | 0.194 / 0.116 | 0.156 / 0.141 | 0.119 / 0.0406 | 0.0876 / 0.0928 |
| line | none / none | none / none | none / none | none / none | none / none | none / none |

Between tolerances 0.15 and 0.35, the share of fits that invented or missed a stable point changes by up to 0.56. The observations below say where.

### Where the undisturbed data reach

Drift is estimated only where undisturbed trials in the late-delay window put the projection. Each cell gives the median, over sessions, of the widest stretch inside a fit's binned range that holds no kept bin, in projection units, and then the fits whose mapped true ridge lies inside that stretch, where the spline's drift is interpolation.

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0.176 / 0 of 9 | 0 / 3 of 9 | 0 / 3 of 9 | 0 / 4 of 9 | 0.731 / 8 of 9 | 1.32 / 8 of 9 |
| two_wells_deepening | 0 / 0 of 9 | 0 / 0 of 9 | 0 / 1 of 9 | 0.303 / 5 of 9 | 0.52 / 7 of 9 | 1.34 / 7 of 9 |
| single_well | 0 | 0 | 0 | 0 | 0 | 0 |
| cue_driven | 0 | 0 | 0 | 0.292 | 0.757 | 1.32 |
| slope_barrier | 0 / 1 of 9 | 0 / 1 of 9 | 0 / 1 of 9 | 0.315 / 4 of 9 | 0.77 / 5 of 9 | 1.3 / 9 of 9 |
| line | 0 | 0 | 0 | 0 | 0.415 | 0.437 |

![Fitted drift bins on two_wells at the largest cell count, one marker per session, against the true drift mapped onto the projection's axis. grid seed 0, commit aa11295, config hash aab70fa2b78d259e.](figures/drift_two_wells_small.png)

### Silenced trials by outcome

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

A margin is a bottom's distance to the ridge over the bottom-to-bottom distance, so the true margins of both landscapes are 0.5. Each cell gives the narrower fitted margin, median over sessions, with the number of fits that had two bottoms and a ridge between them.

| landscape | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|
| two_wells | 0.251 (4) | 0.332 (7) | 0.451 (5) | 0.403 (8) | 0.449 (9) | 0.476 (9) |
| two_wells_deepening | 0.28 (2) | 0.315 (4) | 0.367 (3) | 0.438 (7) | 0.431 (9) | 0.458 (9) |

Lifetimes are the median first-passage time between the bottoms over 1,000 runs from each, capped at 60 s. Each cell gives the fitted lifetime, median over the three trial counts, with the number of fits that had two bottoms.

| landscape | sigma | true | 10 cells | 15 cells | 20 cells | 40 cells | 100 cells | 400 cells |
|---|---|---|---|---|---|---|---|---|
| two_wells | 0.15 | 60 | 2.37 (1) | 3.16 (2) | 4.26 (2) | 3.01 (3) | 25.6 (3) | 60 (3) |
| two_wells | 0.3 | 60 | 1.88 (2) | 2.53 (3) | 2.08 (2) | 5.57 (2) | 13.3 (3) | 60 (3) |
| two_wells | 0.5 | 29.1 | 1.42 (1) | 2.43 (2) | 3.74 (1) | 5.58 (3) | 10.3 (3) | 48.2 (3) |
| two_wells_deepening | 0.15 | 60 | 2.72 (1) | 1.84 (2) | 6.24 (2) | 4.55 (3) | 25.4 (3) | 60 (3) |
| two_wells_deepening | 0.3 | 60 | 0.837 (1) | 3.08 (1) | none (0) | 5.8 (3) | 10.8 (3) | 60 (3) |
| two_wells_deepening | 0.5 | 22.2 | none (0) | 1.77 (1) | 3.13 (1) | 5.85 (1) | 4.48 (3) | 19.6 (3) |

## Switching prediction on two_wells

| cells | sessions | silenced trials | switched | log-likelihood, store | log-likelihood, single_well | log-likelihood, cue_driven |
|---|---|---|---|---|---|---|
| 10 | 9 | 1050 | 270 | -731.3 | -747.2 | -759.8 |
| 15 | 9 | 1050 | 270 | -724.0 | -723.5 | -730.4 |
| 20 | 9 | 1050 | 270 | -722.6 | -723.1 | -732.6 |
| 40 | 9 | 1050 | 270 | -715.7 | -704.8 | -702.8 |
| 100 | 9 | 1050 | 270 | -821.8 | -690.5 | -702.4 |
| 400 | 9 | 1050 | 270 | -799.9 | -657.0 | -673.8 |

![Calibration of the predicted switch probability on two_wells, store and both rivals. grid seed 0, commit aa11295, config hash aab70fa2b78d259e.](figures/calibration_small.png)

The same calibration as a table:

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

- At the headline tolerance, Route A found every bottom of two_wells and invented none in 2 of 9, 6 of 9, 5 of 9, 7 of 9, 9 of 9, 9 of 9 sessions at 10, 15, 20, 40, 100, 400 cells.
- On cue_driven, Route A invented at least one stable point in 54 of 54 fits across all cell counts.
- On line, Route A invented at least one stable point in 54 of 54 fits across all cell counts.
- On slope_barrier, Route A invented at least one stable point in 54 of 54 fits across all cell counts.
- A proposal: the rescaled projection of the rivals' undisturbed trials ends in two clusters, one per side, and the binned drift reads each cluster as a well, while a wall the ball rests against looks the same as an interior stable point.
- At 100 cells, the true ridge of two_wells lies in the widest empty stretch of the binned range in 8 of 9 sessions, so the fitted ridge and the drift around it are the spline's interpolation.
- At 400 cells, the true ridge of two_wells lies in the widest empty stretch of the binned range in 8 of 9 sessions, so the fitted ridge and the drift around it are the spline's interpolation.
- On two_wells the store's switching log-likelihood is below both rivals' at 40, 100, 400 cells. A proposal: this is consistent with the empty stretch around the ridge, where the switch is decided, and with reading light off at the end of full power while the toy's push goes on through the ramp. The full grid compares the end of the ramp (decision 6).
- The rates move a lot across the match tolerances: 32 of 72 landscape, cell count and measure combinations change by 0.2 or more between 0.15 and 0.35. A proposal: the fit often places a point between 0.15 and 0.35 from the truth, so how sharply it locates points is itself a result of this stage.
- On the fake sinusoid at the default noise, the rise count is exact for rise waits of 0, 1, 2, 4 ms and merges cycles from 6 ms.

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

Route B is not built yet. It comes in the third pull request, after its boundary conditions are recorded in the ledger.

## Known limits

- The cells carry no non-selective ramp. A cell's rate depends on the ball's position and on nothing that grows through the delay on its own.
- There is no sequential activity. Every cell's rate depends on the ball's position at the same moment, so no cell fires in a sequence tied to time in the trial.
- Spikes are independent given the ball's position, so there is no correlated noise across cells.
- The store is a single variable, z.
- The fake sinusoid is a raised cosine, which stays below the 10% line about 5.1 ms per cycle. Li's real waveform stays below it about 9.4 ms per cycle (T-L25, D-84).
- The true rise count is a definition: the number of cycles whose noiseless crest reaches the 10% line. Near the end of the ramp the crests fade through that line, so a measured count that differs there is a property of the definition, not an error of rule C6 (D-88).
- The laser noise grows linearly with power, from Li's median before light onset to its plateau median at the 12 mW peak (D-87). Li's noise was measured only before onset and on constant-light plateaus, so the line between them is assumed.
- Rates are capped at 80 Hz. Of the 21,600 cells drawn in these sessions, 356 (1.6%) have a baseline above the cap and 588 (2.7%) reach it somewhere on [-1.5, 1.5], where the cap flattens their tuning.
