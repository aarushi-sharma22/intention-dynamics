# Route B: the timed fit

Draft for Aarushi. This is the toy mouse, not a result about any mouse. The run fits NeuralFlow to two_wells at 100 cells under D-92 and D-93: a grid of 16 elements, no line search on C, C out of Adam's update, the line search on D at the package example's epochs, 50 epochs and the example's feature-consistency settings. Both halves run one after the other in one process, with no other fit running.

Input: landscape=two_wells trials=400 sigma=0.3 grid_seed=0 k=100. revision=d9a3bda config_hash=aab70fa2b78d259e. Seeds: session=789687700 cells=2744794161 subsample=3943522603 split=3011236523 minibatch=[1062175658, 4013098096]. Report built at b3a1725. NeuralFlow at 508cf7b.

## (1) Loss by epoch

NeuralFlow's training loss, the negative log-likelihood, after each epoch.

| Epochs done | Half 0 | Half 1 |
|---|---|---|
| 0 | -88438.5 | -86204.6 |
| 1 | -88502.6 | -86317.6 |
| 2 | -88708.2 | -86549.9 |
| 3 | -88919.3 | -86742.7 |
| 4 | -89070.4 | -86876.4 |
| 5 | -89189.4 | -86975.4 |
| 6 | -89281.3 | -87059.4 |
| 7 | -89363.2 | -87138.8 |
| 8 | -89449.0 | -87226.6 |
| 9 | -89534.2 | -87314.8 |
| 10 | -89616.7 | -87395.9 |
| 11 | -89702.0 | -87468.9 |
| 12 | -89775.8 | -87540.1 |
| 13 | -89845.0 | -87608.8 |
| 14 | -89910.3 | -87669.6 |
| 15 | -89968.7 | -87723.4 |
| 16 | -90026.5 | -87774.7 |
| 17 | -90075.5 | -87823.2 |
| 18 | -90122.0 | -87865.4 |
| 19 | -90164.7 | -87903.6 |
| 20 | -90203.0 | -87937.9 |
| 21 | -90238.5 | -87971.7 |
| 22 | -90270.1 | -88000.8 |
| 23 | -90300.8 | -88027.1 |
| 24 | -90327.5 | -88052.1 |
| 25 | -90353.5 | -88074.4 |
| 26 | -90375.4 | -88095.3 |
| 27 | -90395.6 | -88113.5 |
| 28 | -90415.5 | -88130.5 |
| 29 | -90432.5 | -88147.3 |
| 30 | -90448.6 | -88161.7 |
| 31 | -90463.3 | -88175.0 |
| 32 | -90476.8 | -88187.4 |
| 33 | -90489.4 | -88199.2 |
| 34 | -90500.6 | -88209.5 |
| 35 | -90512.6 | -88219.7 |
| 36 | -90522.6 | -88229.0 |
| 37 | -90531.4 | -88238.0 |
| 38 | -90539.9 | -88246.1 |
| 39 | -90549.1 | -88253.9 |
| 40 | -90556.5 | -88261.1 |
| 41 | -90563.6 | -88268.1 |
| 42 | -90570.7 | -88274.6 |
| 43 | -90576.8 | -88281.0 |
| 44 | -90583.3 | -88287.0 |
| 45 | -90589.2 | -88292.3 |
| 46 | -90594.9 | -88297.7 |
| 47 | -90600.2 | -88303.2 |
| 48 | -90605.2 | -88307.9 |
| 49 | -90610.1 | -88312.5 |
| 50 | -90614.6 | -88317.1 |

Half 0: the last 10 epochs moved the loss by -58.1, which is 2.7% of its whole change of -2176.1.

Half 1: the last 10 epochs moved the loss by -56.1, which is 2.7% of its whole change of -2112.6.

## (2) When the two halves' potentials agreed

The package's feature-consistency check compares each saved model of half 0 with the half-1 models of nearby feature complexity (stride 5) and keeps the smallest Jensen-Shannon divergence between them, smoothed over 10 models. The halves count as agreeing while the divergence stays at or below 0.0015. Both halves start from the same initial model, so they agree from the first comparison, and the check selects the last model before the divergence first exceeds the threshold, ignoring the first 4 epochs. Settings are the package example's, with terminal time 1.0. The package's smoothing leaves the last 5 values unsmoothed (fc_base.py, moving_average), so a crossing there rests on single models.

The smoothed divergence was above the threshold at epochs 20 to 30 and at or below it at every other epoch up to 50. The divergence first exceeded the threshold at epoch 20, so the check selects the model just before it. The divergence then fell back below the threshold, so the check selected an epoch before a transient divergence. The package's rule assumes a single divergence. For information only, the last epoch below the threshold is 50, which the rule proposed for Charlie's review would select (D-95). The package's rule is unchanged. Selected epochs: 19 for half 0 and 19 for half 1. The package's mirror check did not flip half 1.

The full curve, one row per saved epoch:

| Half 0 epoch | Matched half 1 epoch | Divergence (smoothed) |
|---|---|---|
| 0 | 0 | 0.000018 |
| 1 | 1 | 0.000020 |
| 2 | 4 | 0.000027 |
| 3 | 4 | 0.000028 |
| 4 | 4 | 0.000030 |
| 5 | 6 | 0.000033 |
| 6 | 5 | 0.000037 |
| 7 | 5 | 0.000034 |
| 8 | 8 | 0.000031 |
| 9 | 9 | 0.000029 |
| 10 | 10 | 0.000029 |
| 11 | 11 | 0.000030 |
| 12 | 12 | 0.000026 |
| 13 | 12 | 0.000028 |
| 14 | 14 | 0.000030 |
| 15 | 15 | 0.000029 |
| 16 | 16 | 0.000027 |
| 17 | 16 | 0.000028 |
| 18 | 18 | 0.000029 |
| 19 | 19 | 0.001174 |
| 20 | 20 | 0.002045 |
| 21 | 20 | 0.002748 |
| 22 | 21 | 0.003301 |
| 23 | 45 | 0.003665 |
| 24 | 43 | 0.003920 |
| 25 | 42 | 0.003920 |
| 26 | 41 | 0.003922 |
| 27 | 39 | 0.003954 |
| 28 | 38 | 0.003955 |
| 29 | 28 | 0.002810 |
| 30 | 29 | 0.001941 |
| 31 | 34 | 0.001237 |
| 32 | 31 | 0.000684 |
| 33 | 32 | 0.000322 |
| 34 | 34 | 0.000067 |
| 35 | 34 | 0.000068 |
| 36 | 35 | 0.000067 |
| 37 | 36 | 0.000066 |
| 38 | 38 | 0.000128 |
| 39 | 38 | 0.000239 |
| 40 | 39 | 0.000239 |
| 41 | 37 | 0.000242 |
| 42 | 36 | 0.000244 |
| 43 | 35 | 0.000242 |
| 44 | 43 | 0.000243 |
| 45 | 44 | 0.000244 |
| 46 | 46 | 0.000042 |
| 47 | 46 | 0.000027 |
| 48 | 48 | 0.000055 |
| 49 | 48 | 0.000033 |
| 50 | 49 | 0.000034 |

## (3) The ridge against the data

The fitted ridge is the interior maximum of the potential nearest zero, mapped onto the true z. The data range is the 1st to 99th percentile of the half's decoded positions on the same axis. The true ridge is at 0. Visits count the share of decoded positions within 0.1 of the fitted ridge, and of true positions within 0.1 of the true ridge. My reading of the ridge being off, for Aarushi to change: not within 0.25 of the truth, or outside the data range.

| Half | Data range (z) | Fitted ridge (z) | Inside | Error | Decoded visits | True visits | Off |
|---|---|---|---|---|---|---|---|
| 0 | -0.947 to 1.060 | -0.046 | yes | 0.046 | 0.000 | 0.000 | no |
| 1 | -0.931 to 1.085 | -0.015 | yes | 0.015 | 0.000 | 0.000 | no |

## Recovery of two_wells

Each half's latent is mapped onto the true z by the least-squares line from the decoded latent to the true z at the decoded times. The stable points and ridges are the interior minima and maxima of the fitted potential, mapped the same way. The truth has stable points at -1, 1 and a ridge at 0.

| Half | Epoch | Map z = a + b x | R squared | Stable points (z) | Ridges (z) | Within 0.15 | Within 0.25 | Within 0.35 |
|---|---|---|---|---|---|---|---|---|
| 0 | 19 (selected) | -0.035 + 1.460 x | 0.967 | -1.350 | -0.046 | bottoms 0 of 2, ridge 1 of 1, invented 1 | bottoms 0 of 2, ridge 1 of 1, invented 1 | bottoms 1 of 2, ridge 1 of 1, invented 0 |
| 0 | 50 (last) | -0.033 + 1.492 x | 0.962 | -0.965 | -0.045 | bottoms 1 of 2, ridge 1 of 1, invented 0 | bottoms 1 of 2, ridge 1 of 1, invented 0 | bottoms 1 of 2, ridge 1 of 1, invented 0 |
| 1 | 19 (selected) | -0.015 + 1.466 x | 0.966 | -1.370 | -0.015 | bottoms 0 of 2, ridge 1 of 1, invented 1 | bottoms 0 of 2, ridge 1 of 1, invented 1 | bottoms 0 of 2, ridge 1 of 1, invented 1 |
| 1 | 50 (last) | -0.017 + 1.484 x | 0.955 | -1.389, -0.944 | -1.277, -0.017 | bottoms 1 of 2, ridge 1 of 1, invented 2 | bottoms 1 of 2, ridge 1 of 1, invented 2 | bottoms 1 of 2, ridge 1 of 1, invented 2 |

## Noise

NeuralFlow's latent moves as dx = D F(x) dt + sqrt(2 D) dW, and the toy's ball as dz = drift dt + sigma dW with sigma 0.3. Through a half's map z = a + b x, the truth's noise corresponds to D = (sigma / b) squared / 2. NeuralFlow clips D at 0.01 (its settings.MINIMUM_D).

| Half | D at the selected epoch | First epoch at the floor | Truth's equivalent D |
|---|---|---|---|
| 0 | 0.0100 | 8 | 0.0211 |
| 1 | 0.0100 | 8 | 0.0209 |

D's path, after each epoch:

- Half 0: epoch 0 1.0000, epoch 1 0.4309, epoch 2 0.2989, epoch 3 0.2783, epoch 4 0.2522, epoch 5 0.1469, epoch 6 0.2184, epoch 7 0.1857, epoch 8 0.0100, epoch 9 0.0100, epoch 10 0.0100, epoch 20 0.0100, epoch 30 0.0100, epoch 40 0.0100, epoch 50 0.0100.
- Half 1: epoch 0 1.0000, epoch 1 0.3882, epoch 2 0.2621, epoch 3 0.2148, epoch 4 0.2333, epoch 5 0.2144, epoch 6 0.1394, epoch 7 0.0381, epoch 8 0.0100, epoch 9 0.0100, epoch 10 0.0100, epoch 20 0.0100, epoch 30 0.0100, epoch 40 0.0100, epoch 50 0.0100.

## The cost of freezing C

D-93 keeps each cell's rate at the left edge of the latent (x = -1) at its data-based start. Each cell's fitted rate curve is compared with its true tuning function on the stretch of z the half's trials visit (1st to 99th percentile of the true z at the decoded times). The relative error is the root mean square of the difference divided by the cell's mean true rate there. Which side of a sigmoid lies at the frozen edge depends on the sign of each half's map.

| Group | Half 0 cells | Half 0 relative error, median (quartiles) | Half 1 cells | Half 1 relative error, median (quartiles) |
|---|---|---|---|---|
| sigmoid, low side at frozen edge | 25 | 0.292 (0.204 to 0.452) | 25 | 0.311 (0.209 to 0.401) |
| sigmoid, high side at frozen edge | 13 | 0.461 (0.340 to 0.507) | 13 | 0.405 (0.304 to 0.451) |
| bump | 30 | 0.378 (0.298 to 0.682) | 30 | 0.367 (0.249 to 0.545) |
| flat | 32 | 0.074 (0.041 to 0.149) | 32 | 0.066 (0.051 to 0.121) |

Ratio of the median relative error of sigmoids with their low side at the frozen edge to the median of each comparison group, half 0 then half 1:

- other sigmoids: 0.63, 0.77
- all other tuned cells: 0.75, 0.81

Working criterion for markedly worse, for Aarushi to change: a ratio of 1.5 or more in either half. Not flagged by that criterion.

### Per cell

Relative error, the correlation of the fitted with the true curve (none for flat cells), and the rate at the frozen edge, fitted against true.

| Cell | Shape | Half 0 group | Half 0 error | Half 0 r | Half 0 edge Hz, fitted / true | Half 1 group | Half 1 error | Half 1 r | Half 1 edge Hz, fitted / true |
|---|---|---|---|---|---|---|---|---|---|
| 0 | bump | bump | 0.033 | -0.34 | 79.76 / 69.82 | bump | 0.027 | -0.35 | 78.65 / 69.90 |
| 3 | flat | flat | 0.074 | none | 0.35 / 0.38 | flat | 0.033 | none | 0.40 / 0.38 |
| 8 | sigmoid | sigmoid, high side at frozen edge | 0.358 | 0.97 | 5.21 / 8.74 | sigmoid, high side at frozen edge | 0.331 | 0.97 | 5.26 / 8.74 |
| 9 | flat | flat | 0.382 | none | 0.96 / 1.55 | flat | 0.161 | none | 1.80 / 1.55 |
| 11 | flat | flat | 0.021 | none | 2.19 / 2.25 | flat | 0.013 | none | 2.20 / 2.25 |
| 12 | bump | bump | 0.120 | 0.84 | 8.12 / 6.53 | bump | 0.155 | 0.87 | 7.44 / 6.56 |
| 14 | flat | flat | 0.007 | none | 17.35 / 17.51 | flat | 0.007 | none | 17.47 / 17.51 |
| 19 | flat | flat | 0.572 | none | 1.13 / 0.70 | flat | 0.362 | none | 0.44 / 0.70 |
| 25 | bump | bump | 0.599 | 0.07 | 1.50 / 1.57 | bump | 0.560 | -0.20 | 1.80 / 1.57 |
| 26 | sigmoid | sigmoid, low side at frozen edge | 0.382 | 0.82 | 4.23 / 0.54 | sigmoid, low side at frozen edge | 0.337 | 0.81 | 4.55 / 0.54 |
| 28 | flat | flat | 0.465 | none | 0.30 / 0.21 | flat | 0.060 | none | 0.20 / 0.21 |
| 31 | flat | flat | 0.049 | none | 3.73 / 3.97 | flat | 0.066 | none | 3.76 / 3.97 |
| 48 | sigmoid | sigmoid, high side at frozen edge | 0.390 | 0.90 | 12.74 / 21.27 | sigmoid, high side at frozen edge | 0.417 | 0.90 | 12.19 / 21.27 |
| 57 | bump | bump | 0.129 | 0.81 | 2.93 / 2.34 | bump | 0.124 | 0.86 | 3.12 / 2.34 |
| 58 | sigmoid | sigmoid, low side at frozen edge | 0.065 | 0.34 | 74.55 / 65.05 | sigmoid, low side at frozen edge | 0.046 | 0.46 | 75.66 / 65.08 |
| 59 | sigmoid | sigmoid, high side at frozen edge | 0.630 | 0.95 | 1.30 / 2.88 | sigmoid, high side at frozen edge | 0.597 | 0.95 | 1.36 / 2.88 |
| 60 | bump | bump | 0.859 | 0.51 | 0.67 / 0.46 | bump | 0.794 | 0.54 | 0.81 / 0.46 |
| 65 | bump | bump | 0.319 | 0.85 | 0.50 / 0.35 | bump | 0.385 | 0.78 | 0.53 / 0.35 |
| 70 | flat | flat | 0.069 | none | 2.93 / 2.82 | flat | 0.114 | none | 2.64 / 2.82 |
| 72 | bump | bump | 0.290 | 0.81 | 5.67 / 3.83 | bump | 0.259 | 0.82 | 5.26 / 3.83 |
| 75 | flat | flat | 0.042 | none | 23.84 / 24.36 | flat | 0.029 | none | 24.71 / 24.36 |
| 76 | flat | flat | 0.034 | none | 26.68 / 27.82 | flat | 0.049 | none | 26.31 / 27.82 |
| 91 | flat | flat | 0.041 | none | 1.26 / 1.28 | flat | 0.112 | none | 1.34 / 1.28 |
| 94 | flat | flat | 0.117 | none | 3.30 / 3.04 | flat | 0.058 | none | 2.82 / 3.04 |
| 97 | sigmoid | sigmoid, low side at frozen edge | 0.124 | 0.96 | 4.43 / 3.02 | sigmoid, low side at frozen edge | 0.087 | 0.96 | 4.25 / 3.03 |
| 102 | bump | bump | 0.055 | 0.94 | 69.47 / 59.27 | bump | 0.062 | 0.93 | 67.10 / 59.27 |
| 104 | sigmoid | sigmoid, low side at frozen edge | 0.139 | 0.90 | 53.89 / 35.83 | sigmoid, low side at frozen edge | 0.146 | 0.90 | 54.25 / 35.84 |
| 106 | flat | flat | 0.074 | none | 0.20 / 0.18 | flat | 0.900 | none | 0.31 / 0.18 |
| 107 | bump | bump | 0.440 | 0.98 | 1.52 / 1.66 | bump | 0.441 | 0.99 | 1.50 / 1.69 |
| 108 | sigmoid | sigmoid, low side at frozen edge | 0.274 | 0.84 | 3.56 / 1.20 | sigmoid, low side at frozen edge | 0.307 | 0.83 | 3.10 / 1.20 |
| 111 | flat | flat | 0.056 | none | 2.39 / 2.41 | flat | 0.080 | none | 2.40 / 2.41 |
| 113 | sigmoid | sigmoid, low side at frozen edge | 0.452 | 0.94 | 2.54 / 0.49 | sigmoid, low side at frozen edge | 0.459 | 0.95 | 2.95 / 0.49 |
| 114 | flat | flat | 0.064 | none | 16.41 / 15.50 | flat | 0.079 | none | 14.34 / 15.50 |
| 116 | flat | flat | 0.110 | none | 4.21 / 4.71 | flat | 0.052 | none | 4.40 / 4.71 |
| 121 | sigmoid | sigmoid, low side at frozen edge | 0.169 | 0.90 | 1.78 / 1.07 | sigmoid, low side at frozen edge | 0.160 | 0.93 | 1.76 / 1.07 |
| 122 | sigmoid | sigmoid, high side at frozen edge | 0.307 | 0.91 | 4.93 / 7.70 | sigmoid, high side at frozen edge | 0.292 | 0.92 | 5.04 / 7.70 |
| 130 | flat | flat | 0.189 | none | 0.52 / 0.48 | flat | 0.088 | none | 0.53 / 0.48 |
| 131 | flat | flat | 0.210 | none | 0.09 / 0.12 | flat | 0.852 | none | 0.02 / 0.12 |
| 134 | flat | flat | 0.137 | none | 3.89 / 3.44 | flat | 0.072 | none | 3.50 / 3.44 |
| 137 | flat | flat | 0.114 | none | 3.91 / 4.16 | flat | 0.047 | none | 3.94 / 4.16 |
| 139 | sigmoid | sigmoid, high side at frozen edge | 0.503 | 0.99 | 3.30 / 7.54 | sigmoid, high side at frozen edge | 0.451 | 0.99 | 3.52 / 7.53 |
| 142 | sigmoid | sigmoid, low side at frozen edge | 0.293 | 0.79 | 35.13 / 12.27 | sigmoid, low side at frozen edge | 0.311 | 0.78 | 34.03 / 12.27 |
| 143 | flat | flat | 0.088 | none | 5.54 / 5.30 | flat | 0.065 | none | 4.95 / 5.30 |
| 144 | sigmoid | sigmoid, high side at frozen edge | 0.507 | 0.94 | 0.78 / 1.48 | sigmoid, high side at frozen edge | 0.380 | 0.95 | 0.97 / 1.48 |
| 145 | bump | bump | 0.022 | none | 78.18 / 80.00 | bump | 0.023 | none | 76.91 / 80.00 |
| 146 | sigmoid | sigmoid, high side at frozen edge | 0.340 | 0.96 | 17.15 / 29.56 | sigmoid, high side at frozen edge | 0.304 | 0.96 | 17.62 / 29.56 |
| 148 | sigmoid | sigmoid, low side at frozen edge | 0.292 | 0.90 | 0.89 / 0.42 | sigmoid, low side at frozen edge | 0.338 | 0.92 | 0.84 / 0.42 |
| 152 | bump | bump | 0.495 | 0.96 | 4.82 / 1.56 | bump | 0.500 | 0.96 | 5.04 / 1.56 |
| 155 | sigmoid | sigmoid, low side at frozen edge | 0.746 | 0.93 | 1.35 / 0.43 | sigmoid, low side at frozen edge | 0.576 | 0.93 | 0.95 / 0.43 |
| 157 | flat | flat | 0.043 | none | 2.19 / 2.27 | flat | 0.139 | none | 2.55 / 2.27 |
| 173 | flat | flat | 0.213 | none | 0.78 / 1.01 | flat | 0.058 | none | 0.97 / 1.01 |
| 175 | sigmoid | sigmoid, high side at frozen edge | 0.477 | 0.98 | 1.02 / 2.05 | sigmoid, high side at frozen edge | 0.405 | 0.98 | 1.32 / 2.05 |
| 178 | sigmoid | sigmoid, high side at frozen edge | 0.515 | 0.96 | 0.67 / 1.26 | sigmoid, high side at frozen edge | 0.823 | 0.96 | 0.37 / 1.26 |
| 185 | sigmoid | sigmoid, low side at frozen edge | 0.127 | 0.95 | 23.38 / 15.38 | sigmoid, low side at frozen edge | 0.123 | 0.95 | 23.52 / 15.38 |
| 192 | flat | flat | 0.041 | none | 28.77 / 28.11 | flat | 0.057 | none | 28.95 / 28.11 |
| 193 | flat | flat | 0.084 | none | 5.21 / 5.74 | flat | 0.069 | none | 5.32 / 5.74 |
| 208 | flat | flat | 0.058 | none | 9.12 / 8.73 | flat | 0.045 | none | 8.25 / 8.73 |
| 210 | sigmoid | sigmoid, low side at frozen edge | 0.204 | 0.89 | 0.83 / 0.41 | sigmoid, low side at frozen edge | 0.493 | 0.86 | 0.48 / 0.41 |
| 212 | bump | bump | 0.697 | 0.22 | 0.13 / 0.22 | bump | 0.418 | 0.28 | 0.26 / 0.22 |
| 218 | bump | bump | 0.199 | 0.42 | 5.02 / 5.06 | bump | 0.205 | -0.82 | 6.16 / 5.06 |
| 224 | flat | flat | 0.010 | none | 0.54 / 0.54 | flat | 0.294 | none | 0.70 / 0.54 |
| 226 | bump | bump | 0.354 | 0.92 | 1.54 / 0.97 | bump | 0.292 | 0.91 | 1.43 / 0.97 |
| 229 | bump | bump | 0.930 | 0.43 | 1.48 / 0.65 | bump | 0.861 | 0.50 | 1.69 / 0.65 |
| 231 | flat | flat | 0.024 | none | 4.71 / 4.64 | flat | 0.066 | none | 4.29 / 4.64 |
| 233 | sigmoid | sigmoid, low side at frozen edge | 0.655 | 0.95 | 0.24 / 0.08 | sigmoid, low side at frozen edge | 0.753 | 0.95 | 0.26 / 0.08 |
| 235 | sigmoid | sigmoid, low side at frozen edge | 0.812 | 0.97 | 0.15 / 0.02 | sigmoid, low side at frozen edge | 1.134 | 0.98 | 0.02 / 0.02 |
| 241 | bump | bump | 0.797 | -0.00 | 2.21 / 0.88 | bump | 0.792 | -0.56 | 2.29 / 0.88 |
| 243 | flat | flat | 0.108 | none | 2.76 / 2.60 | flat | 0.065 | none | 2.57 / 2.60 |
| 247 | bump | bump | 0.307 | 0.76 | 0.89 / 0.66 | bump | 0.329 | 0.67 | 0.92 / 0.66 |
| 256 | sigmoid | sigmoid, low side at frozen edge | 0.203 | 0.97 | 1.95 / 1.34 | sigmoid, low side at frozen edge | 0.361 | 0.97 | 2.82 / 1.34 |
| 268 | bump | bump | 0.304 | 0.81 | 2.82 / 1.76 | bump | 0.429 | 0.83 | 3.61 / 1.77 |
| 271 | sigmoid | sigmoid, high side at frozen edge | 0.322 | 0.95 | 1.58 / 2.46 | sigmoid, high side at frozen edge | 0.276 | 0.95 | 1.69 / 2.46 |
| 275 | bump | bump | 0.368 | -0.13 | 3.65 / 3.39 | bump | 0.343 | -0.38 | 3.98 / 3.39 |
| 289 | bump | bump | 0.738 | 0.78 | 1.09 / 0.49 | bump | 0.490 | 0.79 | 0.79 / 0.49 |
| 292 | bump | bump | 0.303 | -0.30 | 7.60 / 7.80 | bump | 0.262 | 0.32 | 8.27 / 7.80 |
| 307 | sigmoid | sigmoid, low side at frozen edge | 0.438 | 0.91 | 0.76 / 0.17 | sigmoid, low side at frozen edge | 0.350 | 0.93 | 0.59 / 0.17 |
| 309 | flat | flat | 0.311 | none | 0.35 / 0.49 | flat | 0.236 | none | 0.59 / 0.49 |
| 315 | bump | bump | 0.638 | 0.95 | 0.07 / 0.15 | bump | 0.234 | 0.94 | 0.15 / 0.16 |
| 320 | sigmoid | sigmoid, low side at frozen edge | 0.212 | 0.90 | 1.37 / 1.03 | sigmoid, low side at frozen edge | 0.088 | 0.96 | 1.17 / 1.03 |
| 323 | bump | bump | 0.852 | 0.65 | 3.30 / 1.25 | bump | 0.839 | 0.64 | 3.39 / 1.25 |
| 325 | sigmoid | sigmoid, low side at frozen edge | 0.238 | 0.89 | 4.65 / 1.74 | sigmoid, low side at frozen edge | 0.235 | 0.88 | 4.58 / 1.74 |
| 326 | bump | bump | 0.767 | 0.44 | 1.56 / 1.40 | bump | 0.758 | 0.49 | 1.76 / 1.40 |
| 330 | sigmoid | sigmoid, low side at frozen edge | 0.472 | 0.99 | 2.91 / 0.85 | sigmoid, low side at frozen edge | 0.401 | 0.99 | 2.93 / 0.85 |
| 335 | sigmoid | sigmoid, low side at frozen edge | 0.301 | 1.00 | 12.29 / 3.38 | sigmoid, low side at frozen edge | 0.302 | 1.00 | 12.43 / 3.39 |
| 338 | sigmoid | sigmoid, low side at frozen edge | 0.225 | 0.96 | 49.70 / 24.16 | sigmoid, low side at frozen edge | 0.212 | 0.95 | 47.94 / 24.16 |
| 340 | sigmoid | sigmoid, low side at frozen edge | 0.254 | 0.94 | 1.65 / 0.88 | sigmoid, low side at frozen edge | 0.209 | 0.93 | 1.65 / 0.88 |
| 348 | bump | bump | 0.296 | 0.78 | 3.02 / 2.64 | bump | 0.247 | 0.80 | 3.50 / 2.64 |
| 349 | sigmoid | sigmoid, high side at frozen edge | 0.103 | 0.96 | 15.59 / 23.10 | sigmoid, high side at frozen edge | 0.092 | 0.96 | 16.17 / 23.08 |
| 351 | bump | bump | 0.387 | 0.73 | 3.65 / 2.87 | bump | 0.349 | 0.77 | 3.87 / 2.90 |
| 353 | flat | flat | 0.021 | none | 23.79 / 24.18 | flat | 0.014 | none | 24.13 / 24.18 |
| 355 | sigmoid | sigmoid, high side at frozen edge | 0.461 | 0.97 | 1.00 / 1.42 | sigmoid, high side at frozen edge | 0.413 | 0.97 | 0.79 / 1.42 |
| 366 | bump | bump | 0.625 | 0.91 | 0.98 / 0.44 | bump | 0.642 | 0.91 | 0.92 / 0.47 |
| 374 | sigmoid | sigmoid, high side at frozen edge | 0.630 | 0.96 | 1.45 / 2.90 | sigmoid, high side at frozen edge | 0.566 | 0.96 | 1.69 / 2.90 |
| 375 | flat | flat | 0.184 | none | 0.26 / 0.34 | flat | 0.214 | none | 0.44 / 0.34 |
| 377 | bump | bump | 0.349 | -0.14 | 1.41 / 1.11 | bump | 0.253 | -0.14 | 1.89 / 1.12 |
| 387 | sigmoid | sigmoid, low side at frozen edge | 0.385 | 0.95 | 2.39 / 1.32 | sigmoid, low side at frozen edge | 0.282 | 0.95 | 2.18 / 1.32 |
| 390 | bump | bump | 1.013 | 0.79 | 0.54 / 0.15 | bump | 0.736 | 0.77 | 0.40 / 0.15 |
| 392 | bump | bump | 0.484 | 0.32 | 15.26 / 11.97 | bump | 0.488 | -0.25 | 15.42 / 11.99 |
| 396 | sigmoid | sigmoid, low side at frozen edge | 0.580 | 0.98 | 1.39 / 0.42 | sigmoid, low side at frozen edge | 0.671 | 0.98 | 1.52 / 0.42 |
| 398 | sigmoid | sigmoid, low side at frozen edge | 0.455 | 0.96 | 8.86 / 2.92 | sigmoid, low side at frozen edge | 0.391 | 0.96 | 8.07 / 2.92 |

## Time per fit

| Device | Half 0 | Half 1 | Both halves |
|---|---|---|---|
| CPU | 988 s (76 trials, 40100 spikes) | 977 s (75 trials, 39392 spikes) | 1965 s (32.7 min) |

Seconds per epoch on the CPU, from NeuralFlow's own timestamps. The line search on D runs at the start of the epochs it is scheduled for.

| Half | Epochs timed | Median | Slowest three |
|---|---|---|---|
| 0 | 49 | 13.9 s | 136.4, 125.4, 54.8 s |
| 1 | 49 | 13.4 s | 149.6, 131.1, 53.6 s |

## Known limits

- Route B fits the store only. NeuralFlow cannot fit the constrained rivals without a change to its code, so Route B is compared with Route A's single_well and cue_driven fits on the same trials (D-91).
- NeuralFlow at commit 508cf7b cannot save a fit to disk. In neuralflow/optimization.py, Optimization._save_results (lines 472 to 533) creates save_res['results'] at line 508 and writes to save_res['result'] at lines 513 to 526, so the first save raises a KeyError, and lines 520 and 524 read the saved parameters from the dict being built. Route B passes no save path and logs each epoch itself (T-T05, issue #117).
- NeuralFlow at commit 508cf7b takes no seed for its minibatch order. In neuralflow/optimization.py, Optimization.run_optimization (lines 303 to 314) shuffles the trials with NumPy's global generator. Route B seeds that generator once per half-fit from the grid seed and records the seed (T-T06, issue #117).
- NeuralFlow at commit 508cf7b clips the noise D at 0.01 after every gradient step (settings.MINIMUM_D, applied in neuralflow/optimization.py lines 635 to 639), and no option sets that floor. In Route B's timed fit D reached it by epoch 8 in both halves, against about 0.021 for the truth, so Route B cannot measure the noise or the lifetime at these settings, and lifetimes come from Route A's noise estimate (T-T07). In a diagnostic with the floor lowered to 0.001 at runtime, D fell to that floor at the same epoch, so the floor is not what keeps the fit from the truth (D-97). Over 150 epochs D left the floor after about epoch 60 and wandered between 0.010 and 0.133 without settling near the truth.
- NeuralFlow's feature-consistency check, at its example's settings, gave no usable stopping epoch for two_wells at 100 cells (D-95). At 50 epochs it selected epoch 19, just before the divergence between the halves rose above its threshold at epochs 20 to 30 and fell back. At 150 epochs its mirror check flipped half 1, because it compares where each half's p0 peaks and p0 had two nearly equal peaks, although both halves' decoded maps had the same sign. The curve then compared half 0 with a flipped half 1, and the check selected epoch 3. The loss was still falling slowly at 150 epochs, by 0.4% of its total change over the last 10.
