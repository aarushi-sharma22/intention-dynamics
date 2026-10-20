# Route B: the timed fit

Draft for Aarushi. This is the toy mouse, not a result about any mouse. The run fits NeuralFlow to two_wells at 100 cells under D-92 and D-93: a grid of 16 elements, no line search on C, C out of Adam's update, the line search on D at the package example's epochs and 50 epochs, with each half's result taken by the stopping rule and feature consistency as a diagnostic (D-98). Both halves run one after the other in one process, with no other fit running.

Input: landscape=two_wells trials=400 sigma=0.3 grid_seed=0 k=100. revision=d9a3bda config_hash=aab70fa2b78d259e. Seeds: session=789687700 cells=2744794161 subsample=3943522603 split=3011236523 minibatch=[1062175658, 4013098096]. Report built at 43a1584. NeuralFlow at 508cf7b.

## (1) Loss by epoch and the stopping rule

The stopping rule, proposed for Charlie's review and not yet fixed (D-98), takes each half's result at the first epoch where its loss moved by less than 0.5% of its change since epoch 0 over the last 10 epochs, with a cap of 200 epochs. NeuralFlow's loop has no stop hook, so the fit runs to the epochs given and the rule picks the epoch.

- Half 0: epoch 50. The rule was not met by epoch 50, the last epoch run.
- Half 1: epoch 50. The rule was not met by epoch 50, the last epoch run.

Everything below is at each half's stopping epoch unless it is marked last.


NeuralFlow's training loss, the negative log-likelihood, after each epoch:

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

## (2) Feature consistency, as a diagnostic

Under D-98 the package's feature-consistency check is computed and reported but selects nothing. It compares each saved model of half 0 with the half-1 models of nearby feature complexity (stride 5) and keeps the smallest Jensen-Shannon divergence between them, smoothed over 10 models, against a threshold of 0.0015. Settings are the package example's, with terminal time 1.0. The package's smoothing leaves the last 5 values unsmoothed (fc_base.py, moving_average).

Our script decides the mirror before the comparison, from the signs of the halves' decoded maps onto the true z at their stopping epochs, and the comparison runs without the package's own mirror check (D-98, T-T09). Map slopes 1.492 and 1.484 at epochs 50 and 50, so half 1 is not flipped. The package's check, which compares where each half's p0 peaks at saved model 49, would not have flipped it. There p0's left and right peaks are 0.866 and 0.842 in half 0 and 0.894 and 0.839 in half 1.

The smoothed divergence was above the threshold at epochs 20 to 30 and at or below it at every other epoch up to 50. The package's own rule would pick epoch 19 for half 0 and 19 for half 1, which is reported and not used. The comparison pairs models of similar feature complexity, which assumes it grows through the run. Half 0's feature complexity at epochs 0: 0.307, 30: 0.167, 50: 0.178.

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
| 0 | -0.965 to 1.086 | -0.045 | yes | 0.045 | 0.000 | 0.000 | no |
| 1 | -1.130 to 1.282 | -0.017 | yes | 0.017 | 0.000 | 0.000 | no |

## Recovery of two_wells

Each half's latent is mapped onto the true z by the least-squares line from the decoded latent to the true z at the decoded times. The stable points and ridges are the interior minima and maxima of the fitted potential, mapped the same way. The truth has stable points at -1, 1 and a ridge at 0.

| Half | Epoch | Map z = a + b x | R squared | Stable points (z) | Ridges (z) | Within 0.15 | Within 0.25 | Within 0.35 |
|---|---|---|---|---|---|---|---|---|
| 0 | 50 (stop) | -0.033 + 1.492 x | 0.962 | -0.965 | -0.045 | bottoms 1 of 2, ridge 1 of 1, invented 0 | bottoms 1 of 2, ridge 1 of 1, invented 0 | bottoms 1 of 2, ridge 1 of 1, invented 0 |
| 1 | 50 (stop) | -0.017 + 1.484 x | 0.955 | -1.389, -0.944 | -1.277, -0.017 | bottoms 1 of 2, ridge 1 of 1, invented 2 | bottoms 1 of 2, ridge 1 of 1, invented 2 | bottoms 1 of 2, ridge 1 of 1, invented 2 |

## Noise

NeuralFlow's latent moves as dx = D F(x) dt + sqrt(2 D) dW, and the toy's ball as dz = drift dt + sigma dW with sigma 0.3. Through a half's map z = a + b x, the truth's noise corresponds to D = (sigma / b) squared / 2. NeuralFlow clips D at 0.01 (its settings.MINIMUM_D).

| Half | D at the selected epoch | First epoch at the floor | Truth's equivalent D |
|---|---|---|---|
| 0 | 0.0100 | 8 | 0.0202 |
| 1 | 0.0100 | 8 | 0.0204 |

D's path, after each epoch:

- Half 0: epoch 0 1.0000, epoch 1 0.4309, epoch 2 0.2989, epoch 3 0.2783, epoch 4 0.2522, epoch 5 0.1469, epoch 6 0.2184, epoch 7 0.1857, epoch 8 0.0100, epoch 9 0.0100, epoch 10 0.0100, epoch 20 0.0100, epoch 30 0.0100, epoch 40 0.0100, epoch 50 0.0100.
- Half 1: epoch 0 1.0000, epoch 1 0.3882, epoch 2 0.2621, epoch 3 0.2148, epoch 4 0.2333, epoch 5 0.2144, epoch 6 0.1394, epoch 7 0.0381, epoch 8 0.0100, epoch 9 0.0100, epoch 10 0.0100, epoch 20 0.0100, epoch 30 0.0100, epoch 40 0.0100, epoch 50 0.0100.

## The cost of freezing C

D-93 keeps each cell's rate at the left edge of the latent (x = -1) at its data-based start. Each cell's fitted rate curve is compared with its true tuning function on the stretch of z the half's trials visit (1st to 99th percentile of the true z at the decoded times). The relative error is the root mean square of the difference divided by the cell's mean true rate there. Which side of a sigmoid lies at the frozen edge depends on the sign of each half's map.

| Group | Half 0 cells | Half 0 relative error, median (quartiles) | Half 1 cells | Half 1 relative error, median (quartiles) |
|---|---|---|---|---|
| sigmoid, low side at frozen edge | 25 | 0.271 (0.150 to 0.365) | 25 | 0.249 (0.146 to 0.386) |
| sigmoid, high side at frozen edge | 13 | 0.306 (0.233 to 0.338) | 13 | 0.216 (0.200 to 0.310) |
| bump | 30 | 0.331 (0.233 to 0.627) | 30 | 0.320 (0.203 to 0.498) |
| flat | 32 | 0.085 (0.040 to 0.156) | 32 | 0.077 (0.059 to 0.148) |

Ratio of the median relative error of sigmoids with their low side at the frozen edge to the median of each comparison group, half 0 then half 1:

- other sigmoids: 0.89, 1.15
- all other tuned cells: 0.85, 0.89

Working criterion for markedly worse, for Aarushi to change: a ratio of 1.5 or more in either half. Not flagged by that criterion.

### Per cell

Relative error, the correlation of the fitted with the true curve (none for flat cells), and the rate at the frozen edge, fitted against true.

| Cell | Shape | Half 0 group | Half 0 error | Half 0 r | Half 0 edge Hz, fitted / true | Half 1 group | Half 1 error | Half 1 r | Half 1 edge Hz, fitted / true |
|---|---|---|---|---|---|---|---|---|---|
| 0 | bump | bump | 0.038 | -0.50 | 79.76 / 69.66 | bump | 0.021 | -0.28 | 78.65 / 69.78 |
| 3 | flat | flat | 0.117 | none | 0.35 / 0.38 | flat | 0.068 | none | 0.40 / 0.38 |
| 8 | sigmoid | sigmoid, high side at frozen edge | 0.191 | 0.96 | 5.21 / 8.74 | sigmoid, high side at frozen edge | 0.177 | 0.97 | 5.26 / 8.74 |
| 9 | flat | flat | 0.382 | none | 0.96 / 1.55 | flat | 0.184 | none | 1.80 / 1.55 |
| 11 | flat | flat | 0.034 | none | 2.19 / 2.25 | flat | 0.018 | none | 2.20 / 2.25 |
| 12 | bump | bump | 0.107 | 0.86 | 8.12 / 6.47 | bump | 0.126 | 0.89 | 7.44 / 6.52 |
| 14 | flat | flat | 0.016 | none | 17.35 / 17.51 | flat | 0.013 | none | 17.47 / 17.51 |
| 19 | flat | flat | 0.627 | none | 1.13 / 0.70 | flat | 0.356 | none | 0.44 / 0.70 |
| 25 | bump | bump | 0.607 | 0.11 | 1.50 / 1.57 | bump | 0.566 | -0.37 | 1.80 / 1.57 |
| 26 | sigmoid | sigmoid, low side at frozen edge | 0.423 | 0.76 | 4.23 / 0.54 | sigmoid, low side at frozen edge | 0.397 | 0.74 | 4.55 / 0.54 |
| 28 | flat | flat | 0.461 | none | 0.30 / 0.21 | flat | 0.080 | none | 0.20 / 0.21 |
| 31 | flat | flat | 0.068 | none | 3.73 / 3.97 | flat | 0.067 | none | 3.76 / 3.97 |
| 48 | sigmoid | sigmoid, high side at frozen edge | 0.338 | 0.87 | 12.74 / 21.27 | sigmoid, high side at frozen edge | 0.370 | 0.87 | 12.19 / 21.27 |
| 57 | bump | bump | 0.181 | 0.77 | 2.93 / 2.34 | bump | 0.097 | 0.89 | 3.12 / 2.34 |
| 58 | sigmoid | sigmoid, low side at frozen edge | 0.073 | 0.27 | 74.55 / 64.98 | sigmoid, low side at frozen edge | 0.042 | 0.49 | 75.66 / 65.03 |
| 59 | sigmoid | sigmoid, high side at frozen edge | 0.367 | 0.97 | 1.30 / 2.88 | sigmoid, high side at frozen edge | 0.314 | 0.97 | 1.36 / 2.88 |
| 60 | bump | bump | 0.812 | 0.54 | 0.67 / 0.46 | bump | 0.730 | 0.58 | 0.81 / 0.46 |
| 65 | bump | bump | 0.235 | 0.87 | 0.50 / 0.35 | bump | 0.382 | 0.57 | 0.53 / 0.35 |
| 70 | flat | flat | 0.051 | none | 2.93 / 2.82 | flat | 0.106 | none | 2.64 / 2.82 |
| 72 | bump | bump | 0.233 | 0.81 | 5.67 / 3.83 | bump | 0.199 | 0.85 | 5.26 / 3.83 |
| 75 | flat | flat | 0.033 | none | 23.84 / 24.36 | flat | 0.035 | none | 24.71 / 24.36 |
| 76 | flat | flat | 0.036 | none | 26.68 / 27.82 | flat | 0.051 | none | 26.31 / 27.82 |
| 91 | flat | flat | 0.051 | none | 1.26 / 1.28 | flat | 0.175 | none | 1.34 / 1.28 |
| 94 | flat | flat | 0.107 | none | 3.30 / 3.04 | flat | 0.061 | none | 2.82 / 3.04 |
| 97 | sigmoid | sigmoid, low side at frozen edge | 0.077 | 0.95 | 4.43 / 3.02 | sigmoid, low side at frozen edge | 0.067 | 0.94 | 4.25 / 3.02 |
| 102 | bump | bump | 0.050 | 0.95 | 69.47 / 59.27 | bump | 0.066 | 0.92 | 67.10 / 59.27 |
| 104 | sigmoid | sigmoid, low side at frozen edge | 0.150 | 0.90 | 53.89 / 35.83 | sigmoid, low side at frozen edge | 0.146 | 0.90 | 54.25 / 35.83 |
| 106 | flat | flat | 0.077 | none | 0.20 / 0.18 | flat | 0.894 | none | 0.31 / 0.18 |
| 107 | bump | bump | 0.187 | 0.98 | 1.52 / 1.58 | bump | 0.188 | 0.99 | 1.50 / 1.64 |
| 108 | sigmoid | sigmoid, low side at frozen edge | 0.303 | 0.78 | 3.56 / 1.20 | sigmoid, low side at frozen edge | 0.354 | 0.78 | 3.10 / 1.20 |
| 111 | flat | flat | 0.069 | none | 2.39 / 2.41 | flat | 0.112 | none | 2.40 / 2.41 |
| 113 | sigmoid | sigmoid, low side at frozen edge | 0.382 | 0.91 | 2.54 / 0.49 | sigmoid, low side at frozen edge | 0.307 | 0.93 | 2.95 / 0.49 |
| 114 | flat | flat | 0.085 | none | 16.41 / 15.50 | flat | 0.082 | none | 14.34 / 15.50 |
| 116 | flat | flat | 0.102 | none | 4.21 / 4.71 | flat | 0.070 | none | 4.40 / 4.71 |
| 121 | sigmoid | sigmoid, low side at frozen edge | 0.138 | 0.84 | 1.78 / 1.07 | sigmoid, low side at frozen edge | 0.114 | 0.92 | 1.76 / 1.07 |
| 122 | sigmoid | sigmoid, high side at frozen edge | 0.252 | 0.90 | 4.93 / 7.70 | sigmoid, high side at frozen edge | 0.213 | 0.93 | 5.04 / 7.70 |
| 130 | flat | flat | 0.203 | none | 0.52 / 0.48 | flat | 0.118 | none | 0.53 / 0.48 |
| 131 | flat | flat | 0.220 | none | 0.09 / 0.12 | flat | 0.864 | none | 0.02 / 0.12 |
| 134 | flat | flat | 0.140 | none | 3.89 / 3.44 | flat | 0.105 | none | 3.50 / 3.44 |
| 137 | flat | flat | 0.140 | none | 3.91 / 4.16 | flat | 0.065 | none | 3.94 / 4.16 |
| 139 | sigmoid | sigmoid, high side at frozen edge | 0.248 | 0.99 | 3.30 / 7.55 | sigmoid, high side at frozen edge | 0.200 | 0.99 | 3.52 / 7.54 |
| 142 | sigmoid | sigmoid, low side at frozen edge | 0.365 | 0.75 | 35.13 / 12.27 | sigmoid, low side at frozen edge | 0.386 | 0.74 | 34.03 / 12.27 |
| 143 | flat | flat | 0.102 | none | 5.54 / 5.30 | flat | 0.065 | none | 4.95 / 5.30 |
| 144 | sigmoid | sigmoid, high side at frozen edge | 0.389 | 0.91 | 0.78 / 1.48 | sigmoid, high side at frozen edge | 0.250 | 0.94 | 0.97 / 1.48 |
| 145 | bump | bump | 0.029 | none | 78.18 / 80.00 | bump | 0.027 | none | 76.91 / 80.00 |
| 146 | sigmoid | sigmoid, high side at frozen edge | 0.233 | 0.95 | 17.15 / 29.56 | sigmoid, high side at frozen edge | 0.216 | 0.96 | 17.62 / 29.56 |
| 148 | sigmoid | sigmoid, low side at frozen edge | 0.313 | 0.86 | 0.89 / 0.42 | sigmoid, low side at frozen edge | 0.333 | 0.91 | 0.84 / 0.42 |
| 152 | bump | bump | 0.283 | 0.97 | 4.82 / 1.56 | bump | 0.278 | 0.97 | 5.04 / 1.56 |
| 155 | sigmoid | sigmoid, low side at frozen edge | 0.554 | 0.95 | 1.35 / 0.43 | sigmoid, low side at frozen edge | 0.513 | 0.94 | 0.95 / 0.43 |
| 157 | flat | flat | 0.042 | none | 2.19 / 2.27 | flat | 0.139 | none | 2.55 / 2.27 |
| 173 | flat | flat | 0.210 | none | 0.78 / 1.01 | flat | 0.054 | none | 0.97 / 1.01 |
| 175 | sigmoid | sigmoid, high side at frozen edge | 0.306 | 0.98 | 1.02 / 2.05 | sigmoid, high side at frozen edge | 0.310 | 0.98 | 1.32 / 2.05 |
| 178 | sigmoid | sigmoid, high side at frozen edge | 0.331 | 0.97 | 0.67 / 1.26 | sigmoid, high side at frozen edge | 0.748 | 0.96 | 0.37 / 1.26 |
| 185 | sigmoid | sigmoid, low side at frozen edge | 0.143 | 0.93 | 23.38 / 15.37 | sigmoid, low side at frozen edge | 0.122 | 0.96 | 23.52 / 15.37 |
| 192 | flat | flat | 0.036 | none | 28.77 / 28.11 | flat | 0.052 | none | 28.95 / 28.11 |
| 193 | flat | flat | 0.084 | none | 5.21 / 5.74 | flat | 0.072 | none | 5.32 / 5.74 |
| 208 | flat | flat | 0.054 | none | 9.12 / 8.73 | flat | 0.043 | none | 8.25 / 8.73 |
| 210 | sigmoid | sigmoid, low side at frozen edge | 0.155 | 0.88 | 0.83 / 0.41 | sigmoid, low side at frozen edge | 0.500 | 0.71 | 0.48 / 0.41 |
| 212 | bump | bump | 0.695 | 0.26 | 0.13 / 0.22 | bump | 0.405 | 0.31 | 0.26 / 0.22 |
| 218 | bump | bump | 0.208 | 0.24 | 5.02 / 5.06 | bump | 0.215 | -0.81 | 6.16 / 5.06 |
| 224 | flat | flat | 0.019 | none | 0.54 / 0.54 | flat | 0.319 | none | 0.70 / 0.54 |
| 226 | bump | bump | 0.239 | 0.94 | 1.54 / 0.97 | bump | 0.220 | 0.93 | 1.43 / 0.97 |
| 229 | bump | bump | 0.887 | 0.43 | 1.48 / 0.64 | bump | 0.821 | 0.52 | 1.69 / 0.65 |
| 231 | flat | flat | 0.032 | none | 4.71 / 4.64 | flat | 0.074 | none | 4.29 / 4.64 |
| 233 | sigmoid | sigmoid, low side at frozen edge | 0.560 | 0.96 | 0.24 / 0.08 | sigmoid, low side at frozen edge | 0.651 | 0.95 | 0.26 / 0.08 |
| 235 | sigmoid | sigmoid, low side at frozen edge | 0.671 | 0.97 | 0.15 / 0.02 | sigmoid, low side at frozen edge | 1.104 | 0.97 | 0.02 / 0.02 |
| 241 | bump | bump | 0.805 | -0.13 | 2.21 / 0.87 | bump | 0.801 | -0.62 | 2.29 / 0.88 |
| 243 | flat | flat | 0.116 | none | 2.76 / 2.60 | flat | 0.079 | none | 2.57 / 2.60 |
| 247 | bump | bump | 0.293 | 0.79 | 0.89 / 0.66 | bump | 0.333 | 0.62 | 0.92 / 0.66 |
| 256 | sigmoid | sigmoid, low side at frozen edge | 0.201 | 0.95 | 1.95 / 1.34 | sigmoid, low side at frozen edge | 0.234 | 0.95 | 2.82 / 1.34 |
| 268 | bump | bump | 0.274 | 0.84 | 2.82 / 1.74 | bump | 0.498 | 0.85 | 3.61 / 1.76 |
| 271 | sigmoid | sigmoid, high side at frozen edge | 0.209 | 0.95 | 1.58 / 2.46 | sigmoid, high side at frozen edge | 0.173 | 0.95 | 1.69 / 2.46 |
| 275 | bump | bump | 0.373 | -0.22 | 3.65 / 3.39 | bump | 0.356 | -0.46 | 3.98 / 3.39 |
| 289 | bump | bump | 0.582 | 0.79 | 1.09 / 0.49 | bump | 0.407 | 0.81 | 0.79 / 0.49 |
| 292 | bump | bump | 0.318 | -0.40 | 7.60 / 7.80 | bump | 0.251 | 0.52 | 8.27 / 7.80 |
| 307 | sigmoid | sigmoid, low side at frozen edge | 0.328 | 0.85 | 0.76 / 0.17 | sigmoid, low side at frozen edge | 0.301 | 0.90 | 0.59 / 0.17 |
| 309 | flat | flat | 0.315 | none | 0.35 / 0.49 | flat | 0.229 | none | 0.59 / 0.49 |
| 315 | bump | bump | 0.633 | 0.95 | 0.07 / 0.15 | bump | 0.166 | 0.94 | 0.15 / 0.15 |
| 320 | sigmoid | sigmoid, low side at frozen edge | 0.190 | 0.89 | 1.37 / 1.03 | sigmoid, low side at frozen edge | 0.051 | 0.97 | 1.17 / 1.03 |
| 323 | bump | bump | 0.836 | 0.64 | 3.30 / 1.25 | bump | 0.840 | 0.59 | 3.39 / 1.25 |
| 325 | sigmoid | sigmoid, low side at frozen edge | 0.219 | 0.86 | 4.65 / 1.74 | sigmoid, low side at frozen edge | 0.213 | 0.86 | 4.58 / 1.74 |
| 326 | bump | bump | 0.779 | 0.43 | 1.56 / 1.40 | bump | 0.766 | 0.43 | 1.76 / 1.40 |
| 330 | sigmoid | sigmoid, low side at frozen edge | 0.327 | 0.99 | 2.91 / 0.85 | sigmoid, low side at frozen edge | 0.258 | 0.98 | 2.93 / 0.85 |
| 335 | sigmoid | sigmoid, low side at frozen edge | 0.098 | 1.00 | 12.29 / 3.36 | sigmoid, low side at frozen edge | 0.097 | 1.00 | 12.43 / 3.38 |
| 338 | sigmoid | sigmoid, low side at frozen edge | 0.148 | 0.96 | 49.70 / 24.16 | sigmoid, low side at frozen edge | 0.164 | 0.95 | 47.94 / 24.16 |
| 340 | sigmoid | sigmoid, low side at frozen edge | 0.219 | 0.91 | 1.65 / 0.88 | sigmoid, low side at frozen edge | 0.149 | 0.90 | 1.65 / 0.88 |
| 348 | bump | bump | 0.258 | 0.81 | 3.02 / 2.63 | bump | 0.222 | 0.81 | 3.50 / 2.64 |
| 349 | sigmoid | sigmoid, high side at frozen edge | 0.080 | 0.97 | 15.59 / 23.13 | sigmoid, high side at frozen edge | 0.121 | 0.95 | 16.17 / 23.10 |
| 351 | bump | bump | 0.343 | 0.73 | 3.65 / 2.83 | bump | 0.306 | 0.77 | 3.87 / 2.86 |
| 353 | flat | flat | 0.029 | none | 23.79 / 24.18 | flat | 0.018 | none | 24.13 / 24.18 |
| 355 | sigmoid | sigmoid, high side at frozen edge | 0.429 | 0.97 | 1.00 / 1.42 | sigmoid, high side at frozen edge | 0.201 | 0.98 | 0.79 / 1.42 |
| 366 | bump | bump | 0.470 | 0.95 | 0.98 / 0.40 | bump | 0.496 | 0.94 | 0.92 / 0.43 |
| 374 | sigmoid | sigmoid, high side at frozen edge | 0.334 | 0.97 | 1.45 / 2.90 | sigmoid, high side at frozen edge | 0.302 | 0.97 | 1.69 / 2.90 |
| 375 | flat | flat | 0.229 | none | 0.26 / 0.34 | flat | 0.389 | none | 0.44 / 0.34 |
| 377 | bump | bump | 0.362 | -0.22 | 1.41 / 1.10 | bump | 0.268 | -0.46 | 1.89 / 1.11 |
| 387 | sigmoid | sigmoid, low side at frozen edge | 0.287 | 0.96 | 2.39 / 1.32 | sigmoid, low side at frozen edge | 0.184 | 0.95 | 2.18 / 1.32 |
| 390 | bump | bump | 0.848 | 0.82 | 0.54 / 0.15 | bump | 0.688 | 0.74 | 0.40 / 0.15 |
| 392 | bump | bump | 0.473 | 0.40 | 15.26 / 11.94 | bump | 0.491 | -0.36 | 15.42 / 11.96 |
| 396 | sigmoid | sigmoid, low side at frozen edge | 0.367 | 0.98 | 1.39 / 0.42 | sigmoid, low side at frozen edge | 0.429 | 0.99 | 1.52 / 0.42 |
| 398 | sigmoid | sigmoid, low side at frozen edge | 0.271 | 0.96 | 8.86 / 2.92 | sigmoid, low side at frozen edge | 0.249 | 0.95 | 8.07 / 2.92 |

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
- Route B supplies the landscape only. D is not identifiable at these sizes with NeuralFlow at commit 508cf7b, which clips D at 0.01 after every gradient step (settings.MINIMUM_D, applied in neuralflow/optimization.py lines 635 to 639), and no option sets that floor. In Route B's timed fit D reached it by epoch 8 in both halves, against about 0.021 for the truth. With the floor lowered to 0.001 at runtime, D fell to that floor at the same epoch (D-97), and over 150 epochs D wandered between 0.010 and 0.133 without settling. Noise and lifetime come from Route A's estimate, which the toy validates (T-T07, D-98).
- NeuralFlow's feature-consistency check gave no usable stopping epoch for two_wells at 100 cells. At 50 epochs it selected epoch 19, just before a transient divergence at epochs 20 to 30. At 150 epochs its mirror check flipped half 1 on p0's two nearly equal peaks (T-T09), and feature complexity fell and then rose again through the run, so models from different stages were compared. Route B therefore takes each half's result by a loss-convergence rule with a cap of 200 epochs, proposed for Charlie's review and not yet fixed, and reports feature consistency as a diagnostic (D-98). On the toy the rule stopped two_wells at 100 cells at epochs 82 and 105.
