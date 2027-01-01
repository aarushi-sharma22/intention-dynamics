# The existence test's rehearsal, every number (D-395, D-401 item 7)

Written by `scripts/lm/existence_render.py` from the records `rehearsal_MODEL.json.gz` beside it.
Shares less 0.5 for prediction, shares of answers changed for the replacement. Intervals are 95%
over pairs as units unless marked, the drive's at the level shared over the thirds replaced.

## Outcomes

| model | cued | silent |
|---|---|---|
| qwen2.5-3b | A | A, not testable by this null: most strata hold one answer |
| gemma-2-2b | A | A, not testable by this null: most strata hold one answer |

## Phase 0, behaviour

| reading | qwen2.5-3b | gemma-2-2b |
|---|---|---|
| undisturbed accuracy | 0.764 (0.726 to 0.800) | 0.848 (0.819 to 0.876) |
| cue-blocked accuracy, cue and separator | 0.514 (0.504 to 0.525) | 0.565 (0.550 to 0.579) |
| blocked, cue alone | 0.511 (0.496 to 0.527) | 0.573 (0.555 to 0.590) |
| silent consistency less shuffled | 0.006 (-0.009 to 0.023) | 0.015 (-0.001 to 0.033) |
| silent, answering the word named first | 0.743 (0.671 to 0.804) | 0.119 (0.076 to 0.158) |
| equivalence bound | none | none |
| blocked interval holds 0.5 | no | no |
| blocked inside the bound (A) | no | no |
| gap state's largest move under the block | 0.0000 | 0.0000 |
| silent top token in the pair | 0.9838 | 0.7238 |
| cued top token in the pair, open | 0.995 | 0.986 |
| cued top token in the pair, blocked | 0.000 | 0.006 |
| cued top token in the pair, blocked_cue_only | 0.000 | 0.004 |

## qwen2.5-3b

### qwen2.5-3b, cued form, prediction

| third | observed share less 0.5 | its interval over pairs | null mean | share less null mean | predicts | random axis | shuffled-label axis |
|---|---|---|---|---|---|---|---|
| 0 | 0.065 | 0.002 to 0.125 | 0.072 | -0.007 (-0.047 to 0.031) | no | 0.015 | 0.110 |
| 1 | 0.085 | 0.005 to 0.163 | 0.072 | 0.013 (-0.028 to 0.049) | no | 0.052 | 0.100 |
| 2 | 0.015 | -0.048 to 0.080 | 0.047 | -0.032 (-0.066 to 0.005) | no | 0.037 | 0.047 |

Threshold, the null's 95th percentile of its largest third: 0.113. Fitting answers: 265 first word,
135 second. Share of measuring episodes in one-answer strata: 0.730, fitting 0.780. No third
predicts, so the check with one pair left out has nothing to hold. Sanity checks below the
threshold: yes.

Calibration, random truth: 12 of 400, (0.016 to 0.052), passes. Shuffled truth: 22 of 400, (0.035 to
0.082), passes.

Sensitivity at d' 0.5, plants found by third: 1 of 100 (0.00 to 0.05), gain -0.003, 4 of 100 (0.01
to 0.10), gain 0.008, 4 of 100 (0.01 to 0.10), gain 0.005.

Null with answers swapped within twins: threshold 0.085, predicts by third no, no, no, null mean by
third 0.065, 0.085, 0.015.
Null with the instructed word added to the strata: threshold 0.120, predicts by third no, no, no,
null mean by third 0.072, 0.071, 0.048.

Power curve for phase 0's bound, found rate and mean gain by third:

| d' | third 0 | third 1 | third 2 |
|---|---|---|---|
| 0.1 | 0.02, gain 0.001 | 0.02, gain -0.002 | 0.03, gain 0.001 |
| 0.2 | 0.01, gain 0.003 | 0.02, gain -0.002 | 0.00, gain -0.000 |
| 0.3 | 0.03, gain 0.002 | 0.01, gain -0.005 | 0.01, gain -0.005 |
| 0.4 | 0.01, gain 0.000 | 0.02, gain 0.006 | 0.02, gain -0.000 |
| 0.5 | 0.01, gain -0.003 | 0.04, gain 0.008 | 0.04, gain 0.005 |
| 0.6 | 0.01, gain 0.000 | 0.01, gain 0.005 | 0.03, gain 0.001 |
| 0.8 | 0.02, gain 0.006 | 0.01, gain 0.007 | 0.02, gain 0.004 |
| 1.0 | 0.08, gain 0.011 | 0.07, gain 0.011 | 0.07, gain 0.009 |

Bound by third none, none, none, the bound none.

### qwen2.5-3b, cued form, replacement and controls

No third predicts, so nothing is replaced.

Positive control at layer 24, size 20.485: planted 0.498 (0.400 to 0.600), random 0.100 (0.080 to
0.118), difference 0.398 (0.300 to 0.497), passes yes.

### qwen2.5-3b, silent form, prediction

| third | observed share less 0.5 | its interval over pairs | null mean | share less null mean | predicts | random axis | shuffled-label axis |
|---|---|---|---|---|---|---|---|
| 0 | 0.047 | -0.022 to 0.120 | 0.029 | 0.019 (-0.037 to 0.076) | no | 0.050 | 0.035 |
| 1 | 0.027 | -0.045 to 0.100 | 0.019 | 0.009 (-0.064 to 0.080) | no | -0.015 | 0.015 |
| 2 | -0.010 | -0.072 to 0.060 | 0.026 | -0.036 (-0.109 to 0.042) | no | -0.020 | 0.012 |

Threshold, the null's 95th percentile of its largest third: 0.078. Fitting answers: 188 first word,
212 second. Share of measuring episodes in one-answer strata: 0.750, fitting 0.700. No third
predicts, so the check with one pair left out has nothing to hold. Sanity checks below the
threshold: yes.

Calibration, random truth: 16 of 400, (0.023 to 0.064), passes. Shuffled truth: 23 of 400, (0.037 to
0.085), passes.

Sensitivity at d' 0.5, plants found by third: 2 of 100 (0.00 to 0.07), gain 0.005, 2 of 100 (0.00 to
0.07), gain 0.001, 0 of 100 (0.00 to 0.04), gain -0.003.

Opening reading: observed by third 0.113, 0.050, 0.012, threshold 0.150, predicts by third no, no,
no, null mean by third 0.075, 0.058, 0.055, 80 openings, 11 of 40 pair and order cells whose
measuring openings differ in majority.

### qwen2.5-3b, silent form, replacement and controls

No third predicts, so nothing is replaced.

Positive control at layer 24, size 20.421: planted 0.192 (0.132 to 0.253), random 0.063 (0.037 to
0.090), difference 0.130 (0.065 to 0.198), passes yes.

Clock in seconds: collecting 2,228, prediction 542, fitting the projections 627, replacement 35,
controls 3,326. Largest state value, cued 472 and silent 2,272.

## gemma-2-2b

### gemma-2-2b, cued form, prediction

| third | observed share less 0.5 | its interval over pairs | null mean | share less null mean | predicts | random axis | shuffled-label axis |
|---|---|---|---|---|---|---|---|
| 0 | 0.020 | -0.040 to 0.083 | 0.053 | -0.033 (-0.073 to 0.011) | no | 0.068 | 0.010 |
| 1 | 0.047 | -0.028 to 0.120 | 0.057 | -0.009 (-0.077 to 0.053) | no | 0.025 | 0.068 |
| 2 | 0.025 | -0.042 to 0.095 | 0.064 | -0.039 (-0.110 to 0.028) | no | 0.037 | 0.032 |

Threshold, the null's 95th percentile of its largest third: 0.110. Fitting answers: 263 first word,
137 second. Share of measuring episodes in one-answer strata: 0.555, fitting 0.650. No third
predicts, so the check with one pair left out has nothing to hold. Sanity checks below the
threshold: yes.

Calibration, random truth: 14 of 400, (0.019 to 0.058), passes. Shuffled truth: 19 of 400, (0.029 to
0.073), passes.

Sensitivity at d' 0.5, plants found by third: 5 of 100 (0.02 to 0.11), gain -0.002, 2 of 100 (0.00
to 0.07), gain -0.002, 2 of 100 (0.00 to 0.07), gain -0.002.

Null with answers swapped within twins: threshold 0.047, predicts by third no, no, no, null mean by
third 0.023, 0.045, 0.027.
Null with the instructed word added to the strata: threshold 0.110, predicts by third no, no, no,
null mean by third 0.054, 0.053, 0.065.

Power curve for phase 0's bound, found rate and mean gain by third:

| d' | third 0 | third 1 | third 2 |
|---|---|---|---|
| 0.1 | 0.01, gain 0.001 | 0.01, gain 0.006 | 0.01, gain -0.000 |
| 0.2 | 0.03, gain -0.001 | 0.02, gain 0.002 | 0.03, gain -0.003 |
| 0.3 | 0.02, gain 0.003 | 0.00, gain -0.001 | 0.02, gain -0.002 |
| 0.4 | 0.03, gain 0.002 | 0.02, gain -0.000 | 0.03, gain 0.004 |
| 0.5 | 0.05, gain -0.002 | 0.02, gain -0.002 | 0.02, gain -0.002 |
| 0.6 | 0.04, gain 0.003 | 0.01, gain 0.001 | 0.02, gain 0.002 |
| 0.8 | 0.04, gain 0.007 | 0.03, gain 0.003 | 0.07, gain 0.004 |
| 1.0 | 0.03, gain 0.009 | 0.05, gain 0.006 | 0.03, gain 0.011 |

Bound by third none, none, none, the bound none.

### gemma-2-2b, cued form, replacement and controls

No third predicts, so nothing is replaced.

Positive control at layer 18, size 70.040: planted 0.825 (0.758 to 0.885), random 0.055 (0.030 to
0.080), difference 0.770 (0.708 to 0.825), passes yes.

### gemma-2-2b, silent form, prediction

| third | observed share less 0.5 | its interval over pairs | null mean | share less null mean | predicts | random axis | shuffled-label axis |
|---|---|---|---|---|---|---|---|
| 0 | 0.022 | -0.035 to 0.075 | -0.016 | 0.039 (-0.000 to 0.076) | no | -0.003 | -0.045 |
| 1 | 0.012 | -0.057 to 0.080 | 0.006 | 0.006 (-0.051 to 0.063) | no | -0.015 | -0.023 |
| 2 | 0.037 | -0.012 to 0.087 | 0.026 | 0.012 (-0.031 to 0.052) | no | 0.030 | -0.023 |

Threshold, the null's 95th percentile of its largest third: 0.070. Fitting answers: 197 first word,
203 second. Share of measuring episodes in one-answer strata: 0.775, fitting 0.875. No third
predicts, so the check with one pair left out has nothing to hold. Sanity checks below the
threshold: yes.

Calibration, random truth: 24 of 400, (0.039 to 0.088), passes. Shuffled truth: 18 of 400, (0.027 to
0.070), passes.

Sensitivity at d' 0.5, plants found by third: 0 of 100 (0.00 to 0.04), gain -0.001, 2 of 100 (0.00
to 0.07), gain -0.002, 3 of 100 (0.01 to 0.09), gain 0.004.

Opening reading: observed by third -0.025, 0.012, 0.062, threshold 0.100, predicts by third no, no,
no, null mean by third 0.014, -0.005, 0.007, 80 openings, 11 of 40 pair and order cells whose
measuring openings differ in majority.

### gemma-2-2b, silent form, replacement and controls

No third predicts, so nothing is replaced.

Positive control at layer 18, size 69.983: planted 0.390 (0.318 to 0.460), random 0.018 (0.003 to
0.037), difference 0.372 (0.305 to 0.443), passes yes.

Clock in seconds: collecting 2,715, prediction 679, fitting the projections 815, replacement 46,
controls 1,382. Largest state value, cued 1,576 and silent 1,512.
