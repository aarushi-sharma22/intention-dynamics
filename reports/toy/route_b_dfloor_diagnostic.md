# Route B: diagnostic with the D floor lowered

Draft for Aarushi. This is the toy mouse, not a result about any mouse. The run fits NeuralFlow to two_wells at 100 cells under D-92 and D-93: a grid of 16 elements, no line search on C, C out of Adam's update, the line search on D at the package example's epochs and 50 epochs, with each half's result taken by the stopping rule and feature consistency as a diagnostic (D-98). Both halves run one after the other in one process, with 2 fits running at once on the machine, so its times are not a clean timing.

Stated deviation for this run: neuralflow.optimization.MINIMUM_D=0.001 (stock 0.01) and neuralflow.optimization._dmin=0.001 (stock 0.02), set at runtime by this script with no package file changed, a diagnostic and not Route B's setting (D-97). Its results answer the diagnostic's question only.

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
| 8 | -89450.1 | -87228.3 |
| 9 | -89537.0 | -87318.4 |
| 10 | -89621.3 | -87401.1 |
| 11 | -89708.1 | -87475.3 |
| 12 | -89782.9 | -87547.3 |
| 13 | -89852.8 | -87616.5 |
| 14 | -89918.5 | -87677.6 |
| 15 | -89977.2 | -87731.5 |
| 16 | -90035.0 | -87782.7 |
| 17 | -90083.9 | -87831.0 |
| 18 | -90130.2 | -87872.9 |
| 19 | -90172.6 | -87910.9 |
| 20 | -90210.6 | -87944.8 |
| 21 | -90245.7 | -87978.2 |
| 22 | -90276.9 | -88006.9 |
| 23 | -90307.2 | -88032.9 |
| 24 | -90333.5 | -88057.4 |
| 25 | -90359.0 | -88079.4 |
| 26 | -90380.5 | -88099.9 |
| 27 | -90400.4 | -88117.8 |
| 28 | -90419.9 | -88134.5 |
| 29 | -90436.5 | -88151.0 |
| 30 | -90452.3 | -88165.1 |
| 31 | -90466.7 | -88178.1 |
| 32 | -90479.9 | -88190.3 |
| 33 | -90492.2 | -88202.0 |
| 34 | -90503.3 | -88212.1 |
| 35 | -90515.0 | -88222.1 |
| 36 | -90524.8 | -88231.3 |
| 37 | -90533.4 | -88240.1 |
| 38 | -90541.7 | -88248.0 |
| 39 | -90550.8 | -88255.7 |
| 40 | -90558.1 | -88262.8 |
| 41 | -90565.1 | -88269.7 |
| 42 | -90572.1 | -88276.2 |
| 43 | -90578.0 | -88282.4 |
| 44 | -90584.4 | -88288.4 |
| 45 | -90590.3 | -88293.7 |
| 46 | -90595.9 | -88298.9 |
| 47 | -90601.0 | -88304.4 |
| 48 | -90606.0 | -88309.0 |
| 49 | -90610.8 | -88313.7 |
| 50 | -90615.3 | -88318.2 |

Half 0: the last 10 epochs moved the loss by -57.2, which is 2.6% of its whole change of -2176.8.

Half 1: the last 10 epochs moved the loss by -55.4, which is 2.6% of its whole change of -2113.7.

## (2) Feature consistency, as a diagnostic

Under D-98 the package's feature-consistency check is computed and reported but selects nothing. It compares each saved model of half 0 with the half-1 models of nearby feature complexity (stride 5) and keeps the smallest Jensen-Shannon divergence between them, smoothed over 10 models, against a threshold of 0.0015. Settings are the package example's, with terminal time 1.0. The package's smoothing leaves the last 5 values unsmoothed (fc_base.py, moving_average).

Our script decides the mirror before the comparison, from the signs of the halves' decoded maps onto the true z at their stopping epochs, and the comparison runs without the package's own mirror check (D-98, T-T09). Map slopes 1.513 and 1.502 at epochs 50 and 50, so half 1 is not flipped. The package's check, which compares where each half's p0 peaks at saved model 49, would not have flipped it. There p0's left and right peaks are 0.885 and 0.833 in half 0 and 0.917 and 0.831 in half 1.

The smoothed divergence was above the threshold at epoch 48 and at or below it at every other epoch up to 50. The package's own rule would pick epoch 47 for half 0 and 39 for half 1, which is reported and not used. The comparison pairs models of similar feature complexity, which assumes it grows through the run. Half 0's feature complexity at epochs 0: 0.307, 30: 0.160, 50: 0.159.

The full curve, one row per saved epoch:

| Half 0 epoch | Matched half 1 epoch | Divergence (smoothed) |
|---|---|---|
| 0 | 0 | 0.000018 |
| 1 | 1 | 0.000020 |
| 2 | 4 | 0.000027 |
| 3 | 4 | 0.000028 |
| 4 | 4 | 0.000030 |
| 5 | 6 | 0.000033 |
| 6 | 4 | 0.000038 |
| 7 | 5 | 0.000035 |
| 8 | 8 | 0.000032 |
| 9 | 9 | 0.000030 |
| 10 | 10 | 0.000031 |
| 11 | 11 | 0.000032 |
| 12 | 12 | 0.000028 |
| 13 | 12 | 0.000030 |
| 14 | 14 | 0.000032 |
| 15 | 15 | 0.000032 |
| 16 | 15 | 0.000029 |
| 17 | 16 | 0.000030 |
| 18 | 17 | 0.000031 |
| 19 | 18 | 0.000030 |
| 20 | 19 | 0.000029 |
| 21 | 20 | 0.000027 |
| 22 | 21 | 0.000028 |
| 23 | 22 | 0.000029 |
| 24 | 23 | 0.000029 |
| 25 | 24 | 0.000634 |
| 26 | 25 | 0.000636 |
| 27 | 26 | 0.000640 |
| 28 | 27 | 0.000640 |
| 29 | 45 | 0.000742 |
| 30 | 29 | 0.000744 |
| 31 | 30 | 0.000744 |
| 32 | 31 | 0.000743 |
| 33 | 39 | 0.000743 |
| 34 | 33 | 0.000744 |
| 35 | 34 | 0.000138 |
| 36 | 35 | 0.000137 |
| 37 | 36 | 0.000138 |
| 38 | 38 | 0.000139 |
| 39 | 38 | 0.000040 |
| 40 | 40 | 0.000040 |
| 41 | 40 | 0.000052 |
| 42 | 41 | 0.000053 |
| 43 | 43 | 0.000148 |
| 44 | 43 | 0.000304 |
| 45 | 42 | 0.000304 |
| 46 | 45 | 0.000038 |
| 47 | 39 | 0.000987 |
| 48 | 38 | 0.001604 |
| 49 | 48 | 0.000024 |
| 50 | 49 | 0.000023 |

## (3) The ridge against the data

The fitted ridge is the interior maximum of the potential nearest zero, mapped onto the true z. The data range is the 1st to 99th percentile of the half's decoded positions on the same axis. The true ridge is at 0. Visits count the share of decoded positions within 0.1 of the fitted ridge, and of true positions within 0.1 of the true ridge. My reading of the ridge being off, for Aarushi to change: not within 0.25 of the truth, or outside the data range.

| Half | Data range (z) | Fitted ridge (z) | Inside | Error | Decoded visits | True visits | Off |
|---|---|---|---|---|---|---|---|
| 0 | -1.180 to 1.089 | -0.057 | yes | 0.057 | 0.000 | 0.000 | no |
| 1 | -1.136 to 1.305 | -0.009 | yes | 0.009 | 0.000 | 0.000 | no |

## Recovery of two_wells

Each half's latent is mapped onto the true z by the least-squares line from the decoded latent to the true z at the decoded times. The stable points and ridges are the interior minima and maxima of the fitted potential, mapped the same way. The truth has stable points at -1, 1 and a ridge at 0.

| Half | Epoch | Map z = a + b x | R squared | Stable points (z) | Ridges (z) | Within 0.15 | Within 0.25 | Within 0.35 |
|---|---|---|---|---|---|---|---|---|
| 0 | 50 (stop) | -0.045 + 1.513 x | 0.957 | -1.444, -1.003 | -1.192, -0.057 | bottoms 1 of 2, ridge 1 of 1, invented 2 | bottoms 1 of 2, ridge 1 of 1, invented 2 | bottoms 1 of 2, ridge 1 of 1, invented 2 |
| 1 | 50 (stop) | -0.009 + 1.502 x | 0.947 | -1.437, -0.960 | -1.136, -0.009 | bottoms 1 of 2, ridge 1 of 1, invented 2 | bottoms 1 of 2, ridge 1 of 1, invented 2 | bottoms 1 of 2, ridge 1 of 1, invented 2 |

## Noise

NeuralFlow's latent moves as dx = D F(x) dt + sqrt(2 D) dW, and the toy's ball as dz = drift dt + sigma dW with sigma 0.3. Through a half's map z = a + b x, the truth's noise corresponds to D = (sigma / b) squared / 2. NeuralFlow clips D at 0.01 (its settings.MINIMUM_D).

| Half | D at the selected epoch | First epoch at the floor | Truth's equivalent D |
|---|---|---|---|
| 0 | 0.0010 | 8 | 0.0197 |
| 1 | 0.0010 | 8 | 0.0199 |

D's path, after each epoch:

- Half 0: epoch 0 1.0000, epoch 1 0.4327, epoch 2 0.2986, epoch 3 0.2785, epoch 4 0.2524, epoch 5 0.1484, epoch 6 0.2188, epoch 7 0.1857, epoch 8 0.0010, epoch 9 0.0010, epoch 10 0.0010, epoch 20 0.0010, epoch 30 0.0010, epoch 40 0.0010, epoch 50 0.0010.
- Half 1: epoch 0 1.0000, epoch 1 0.3882, epoch 2 0.2621, epoch 3 0.2148, epoch 4 0.2333, epoch 5 0.2136, epoch 6 0.1393, epoch 7 0.0383, epoch 8 0.0010, epoch 9 0.0010, epoch 10 0.0010, epoch 20 0.0010, epoch 30 0.0010, epoch 40 0.0010, epoch 50 0.0010.

## The cost of freezing C

D-93 keeps each cell's rate at the left edge of the latent (x = -1) at its data-based start. Each cell's fitted rate curve is compared with its true tuning function on the stretch of z the half's trials visit (1st to 99th percentile of the true z at the decoded times). The relative error is the root mean square of the difference divided by the cell's mean true rate there. Which side of a sigmoid lies at the frozen edge depends on the sign of each half's map.

| Group | Half 0 cells | Half 0 relative error, median (quartiles) | Half 1 cells | Half 1 relative error, median (quartiles) |
|---|---|---|---|---|
| sigmoid, low side at frozen edge | 25 | 0.278 (0.150 to 0.351) | 25 | 0.252 (0.145 to 0.380) |
| sigmoid, high side at frozen edge | 13 | 0.317 (0.250 to 0.354) | 13 | 0.223 (0.199 to 0.309) |
| bump | 30 | 0.337 (0.237 to 0.628) | 30 | 0.322 (0.204 to 0.491) |
| flat | 32 | 0.084 (0.042 to 0.156) | 32 | 0.073 (0.057 to 0.148) |

Ratio of the median relative error of sigmoids with their low side at the frozen edge to the median of each comparison group, half 0 then half 1:

- other sigmoids: 0.88, 1.13
- all other tuned cells: 0.88, 0.89

Working criterion for markedly worse, for Aarushi to change: a ratio of 1.5 or more in either half. Not flagged by that criterion.

### Per cell

Relative error, the correlation of the fitted with the true curve (none for flat cells), and the rate at the frozen edge, fitted against true.

| Cell | Shape | Half 0 group | Half 0 error | Half 0 r | Half 0 edge Hz, fitted / true | Half 1 group | Half 1 error | Half 1 r | Half 1 edge Hz, fitted / true |
|---|---|---|---|---|---|---|---|---|---|
| 0 | bump | bump | 0.038 | -0.53 | 79.76 / 69.51 | bump | 0.023 | -0.34 | 78.65 / 69.73 |
| 3 | flat | flat | 0.115 | none | 0.35 / 0.38 | flat | 0.067 | none | 0.40 / 0.38 |
| 8 | sigmoid | sigmoid, high side at frozen edge | 0.210 | 0.96 | 5.21 / 8.74 | sigmoid, high side at frozen edge | 0.184 | 0.97 | 5.26 / 8.74 |
| 9 | flat | flat | 0.382 | none | 0.96 / 1.55 | flat | 0.183 | none | 1.80 / 1.55 |
| 11 | flat | flat | 0.034 | none | 2.19 / 2.25 | flat | 0.019 | none | 2.20 / 2.25 |
| 12 | bump | bump | 0.115 | 0.83 | 8.12 / 6.42 | bump | 0.131 | 0.88 | 7.44 / 6.50 |
| 14 | flat | flat | 0.021 | none | 17.35 / 17.51 | flat | 0.015 | none | 17.47 / 17.51 |
| 19 | flat | flat | 0.628 | none | 1.13 / 0.70 | flat | 0.354 | none | 0.44 / 0.70 |
| 25 | bump | bump | 0.604 | 0.13 | 1.50 / 1.57 | bump | 0.565 | -0.34 | 1.80 / 1.57 |
| 26 | sigmoid | sigmoid, low side at frozen edge | 0.409 | 0.78 | 4.23 / 0.54 | sigmoid, low side at frozen edge | 0.392 | 0.75 | 4.55 / 0.54 |
| 28 | flat | flat | 0.467 | none | 0.30 / 0.21 | flat | 0.074 | none | 0.20 / 0.21 |
| 31 | flat | flat | 0.069 | none | 3.73 / 3.97 | flat | 0.067 | none | 3.76 / 3.97 |
| 48 | sigmoid | sigmoid, high side at frozen edge | 0.354 | 0.86 | 12.74 / 21.27 | sigmoid, high side at frozen edge | 0.374 | 0.87 | 12.19 / 21.27 |
| 57 | bump | bump | 0.174 | 0.78 | 2.93 / 2.34 | bump | 0.097 | 0.89 | 3.12 / 2.34 |
| 58 | sigmoid | sigmoid, low side at frozen edge | 0.072 | 0.29 | 74.55 / 64.93 | sigmoid, low side at frozen edge | 0.042 | 0.50 | 75.66 / 65.01 |
| 59 | sigmoid | sigmoid, high side at frozen edge | 0.367 | 0.97 | 1.30 / 2.88 | sigmoid, high side at frozen edge | 0.317 | 0.97 | 1.36 / 2.88 |
| 60 | bump | bump | 0.818 | 0.52 | 0.67 / 0.46 | bump | 0.733 | 0.57 | 0.81 / 0.46 |
| 65 | bump | bump | 0.239 | 0.87 | 0.50 / 0.35 | bump | 0.382 | 0.56 | 0.53 / 0.35 |
| 70 | flat | flat | 0.051 | none | 2.93 / 2.82 | flat | 0.105 | none | 2.64 / 2.82 |
| 72 | bump | bump | 0.236 | 0.81 | 5.67 / 3.83 | bump | 0.200 | 0.85 | 5.26 / 3.83 |
| 75 | flat | flat | 0.033 | none | 23.84 / 24.36 | flat | 0.035 | none | 24.71 / 24.36 |
| 76 | flat | flat | 0.038 | none | 26.68 / 27.82 | flat | 0.048 | none | 26.31 / 27.82 |
| 91 | flat | flat | 0.051 | none | 1.26 / 1.28 | flat | 0.175 | none | 1.34 / 1.28 |
| 94 | flat | flat | 0.109 | none | 3.30 / 3.04 | flat | 0.058 | none | 2.82 / 3.04 |
| 97 | sigmoid | sigmoid, low side at frozen edge | 0.076 | 0.96 | 4.43 / 3.02 | sigmoid, low side at frozen edge | 0.064 | 0.95 | 4.25 / 3.02 |
| 102 | bump | bump | 0.051 | 0.94 | 69.47 / 59.27 | bump | 0.066 | 0.91 | 67.10 / 59.27 |
| 104 | sigmoid | sigmoid, low side at frozen edge | 0.147 | 0.91 | 53.89 / 35.82 | sigmoid, low side at frozen edge | 0.145 | 0.90 | 54.25 / 35.83 |
| 106 | flat | flat | 0.081 | none | 0.20 / 0.18 | flat | 0.893 | none | 0.31 / 0.18 |
| 107 | bump | bump | 0.221 | 0.97 | 1.52 / 1.49 | bump | 0.200 | 0.98 | 1.50 / 1.61 |
| 108 | sigmoid | sigmoid, low side at frozen edge | 0.292 | 0.80 | 3.56 / 1.20 | sigmoid, low side at frozen edge | 0.350 | 0.79 | 3.10 / 1.20 |
| 111 | flat | flat | 0.068 | none | 2.39 / 2.41 | flat | 0.111 | none | 2.40 / 2.41 |
| 113 | sigmoid | sigmoid, low side at frozen edge | 0.369 | 0.92 | 2.54 / 0.49 | sigmoid, low side at frozen edge | 0.308 | 0.93 | 2.95 / 0.49 |
| 114 | flat | flat | 0.084 | none | 16.41 / 15.50 | flat | 0.079 | none | 14.34 / 15.50 |
| 116 | flat | flat | 0.102 | none | 4.21 / 4.71 | flat | 0.072 | none | 4.40 / 4.71 |
| 121 | sigmoid | sigmoid, low side at frozen edge | 0.133 | 0.86 | 1.78 / 1.07 | sigmoid, low side at frozen edge | 0.113 | 0.92 | 1.76 / 1.07 |
| 122 | sigmoid | sigmoid, high side at frozen edge | 0.261 | 0.90 | 4.93 / 7.70 | sigmoid, high side at frozen edge | 0.212 | 0.93 | 5.04 / 7.70 |
| 130 | flat | flat | 0.206 | none | 0.52 / 0.48 | flat | 0.117 | none | 0.53 / 0.48 |
| 131 | flat | flat | 0.217 | none | 0.09 / 0.12 | flat | 0.866 | none | 0.02 / 0.12 |
| 134 | flat | flat | 0.138 | none | 3.89 / 3.44 | flat | 0.103 | none | 3.50 / 3.44 |
| 137 | flat | flat | 0.140 | none | 3.91 / 4.16 | flat | 0.063 | none | 3.94 / 4.16 |
| 139 | sigmoid | sigmoid, high side at frozen edge | 0.266 | 0.99 | 3.30 / 7.56 | sigmoid, high side at frozen edge | 0.208 | 0.99 | 3.52 / 7.54 |
| 142 | sigmoid | sigmoid, low side at frozen edge | 0.351 | 0.76 | 35.13 / 12.27 | sigmoid, low side at frozen edge | 0.380 | 0.75 | 34.03 / 12.27 |
| 143 | flat | flat | 0.099 | none | 5.54 / 5.30 | flat | 0.065 | none | 4.95 / 5.30 |
| 144 | sigmoid | sigmoid, high side at frozen edge | 0.408 | 0.90 | 0.78 / 1.48 | sigmoid, high side at frozen edge | 0.251 | 0.94 | 0.97 / 1.48 |
| 145 | bump | bump | 0.026 | none | 78.18 / 80.00 | bump | 0.029 | none | 76.91 / 80.00 |
| 146 | sigmoid | sigmoid, high side at frozen edge | 0.250 | 0.94 | 17.15 / 29.56 | sigmoid, high side at frozen edge | 0.223 | 0.95 | 17.62 / 29.56 |
| 148 | sigmoid | sigmoid, low side at frozen edge | 0.305 | 0.87 | 0.89 / 0.42 | sigmoid, low side at frozen edge | 0.329 | 0.91 | 0.84 / 0.42 |
| 152 | bump | bump | 0.295 | 0.97 | 4.82 / 1.56 | bump | 0.284 | 0.97 | 5.04 / 1.56 |
| 155 | sigmoid | sigmoid, low side at frozen edge | 0.565 | 0.95 | 1.35 / 0.43 | sigmoid, low side at frozen edge | 0.514 | 0.93 | 0.95 / 0.43 |
| 157 | flat | flat | 0.043 | none | 2.19 / 2.27 | flat | 0.139 | none | 2.55 / 2.27 |
| 173 | flat | flat | 0.209 | none | 0.78 / 1.01 | flat | 0.054 | none | 0.97 / 1.01 |
| 175 | sigmoid | sigmoid, high side at frozen edge | 0.317 | 0.98 | 1.02 / 2.05 | sigmoid, high side at frozen edge | 0.309 | 0.98 | 1.32 / 2.05 |
| 178 | sigmoid | sigmoid, high side at frozen edge | 0.348 | 0.96 | 0.67 / 1.26 | sigmoid, high side at frozen edge | 0.749 | 0.96 | 0.37 / 1.26 |
| 185 | sigmoid | sigmoid, low side at frozen edge | 0.137 | 0.93 | 23.38 / 15.36 | sigmoid, low side at frozen edge | 0.119 | 0.96 | 23.52 / 15.37 |
| 192 | flat | flat | 0.036 | none | 28.77 / 28.11 | flat | 0.052 | none | 28.95 / 28.11 |
| 193 | flat | flat | 0.084 | none | 5.21 / 5.74 | flat | 0.071 | none | 5.32 / 5.74 |
| 208 | flat | flat | 0.054 | none | 9.12 / 8.73 | flat | 0.042 | none | 8.25 / 8.73 |
| 210 | sigmoid | sigmoid, low side at frozen edge | 0.152 | 0.89 | 0.83 / 0.41 | sigmoid, low side at frozen edge | 0.501 | 0.71 | 0.48 / 0.41 |
| 212 | bump | bump | 0.697 | 0.25 | 0.13 / 0.22 | bump | 0.408 | 0.30 | 0.26 / 0.22 |
| 218 | bump | bump | 0.205 | 0.29 | 5.02 / 5.06 | bump | 0.214 | -0.81 | 6.16 / 5.06 |
| 224 | flat | flat | 0.020 | none | 0.54 / 0.54 | flat | 0.313 | none | 0.70 / 0.54 |
| 226 | bump | bump | 0.248 | 0.93 | 1.54 / 0.97 | bump | 0.221 | 0.93 | 1.43 / 0.97 |
| 229 | bump | bump | 0.897 | 0.40 | 1.48 / 0.63 | bump | 0.825 | 0.51 | 1.69 / 0.64 |
| 231 | flat | flat | 0.031 | none | 4.71 / 4.64 | flat | 0.070 | none | 4.29 / 4.64 |
| 233 | sigmoid | sigmoid, low side at frozen edge | 0.571 | 0.95 | 0.24 / 0.08 | sigmoid, low side at frozen edge | 0.656 | 0.95 | 0.26 / 0.08 |
| 235 | sigmoid | sigmoid, low side at frozen edge | 0.681 | 0.96 | 0.15 / 0.02 | sigmoid, low side at frozen edge | 1.104 | 0.97 | 0.02 / 0.02 |
| 241 | bump | bump | 0.806 | -0.15 | 2.21 / 0.87 | bump | 0.802 | -0.64 | 2.29 / 0.88 |
| 243 | flat | flat | 0.117 | none | 2.76 / 2.60 | flat | 0.078 | none | 2.57 / 2.60 |
| 247 | bump | bump | 0.291 | 0.80 | 0.89 / 0.66 | bump | 0.333 | 0.63 | 0.92 / 0.66 |
| 256 | sigmoid | sigmoid, low side at frozen edge | 0.191 | 0.96 | 1.95 / 1.34 | sigmoid, low side at frozen edge | 0.236 | 0.95 | 2.82 / 1.34 |
| 268 | bump | bump | 0.273 | 0.83 | 2.82 / 1.73 | bump | 0.488 | 0.85 | 3.61 / 1.75 |
| 271 | sigmoid | sigmoid, high side at frozen edge | 0.219 | 0.94 | 1.58 / 2.46 | sigmoid, high side at frozen edge | 0.181 | 0.94 | 1.69 / 2.46 |
| 275 | bump | bump | 0.372 | -0.20 | 3.65 / 3.39 | bump | 0.356 | -0.47 | 3.98 / 3.39 |
| 289 | bump | bump | 0.593 | 0.79 | 1.09 / 0.49 | bump | 0.409 | 0.81 | 0.79 / 0.49 |
| 292 | bump | bump | 0.318 | -0.43 | 7.60 / 7.80 | bump | 0.253 | 0.48 | 8.27 / 7.80 |
| 307 | sigmoid | sigmoid, low side at frozen edge | 0.331 | 0.86 | 0.76 / 0.17 | sigmoid, low side at frozen edge | 0.300 | 0.90 | 0.59 / 0.17 |
| 309 | flat | flat | 0.314 | none | 0.35 / 0.49 | flat | 0.226 | none | 0.59 / 0.49 |
| 315 | bump | bump | 0.636 | 0.96 | 0.07 / 0.15 | bump | 0.164 | 0.94 | 0.15 / 0.15 |
| 320 | sigmoid | sigmoid, low side at frozen edge | 0.194 | 0.86 | 1.37 / 1.03 | sigmoid, low side at frozen edge | 0.055 | 0.97 | 1.17 / 1.03 |
| 323 | bump | bump | 0.829 | 0.65 | 3.30 / 1.25 | bump | 0.840 | 0.59 | 3.39 / 1.25 |
| 325 | sigmoid | sigmoid, low side at frozen edge | 0.207 | 0.87 | 4.65 / 1.74 | sigmoid, low side at frozen edge | 0.211 | 0.86 | 4.58 / 1.74 |
| 326 | bump | bump | 0.775 | 0.45 | 1.56 / 1.40 | bump | 0.769 | 0.41 | 1.76 / 1.40 |
| 330 | sigmoid | sigmoid, low side at frozen edge | 0.329 | 0.99 | 2.91 / 0.85 | sigmoid, low side at frozen edge | 0.259 | 0.98 | 2.93 / 0.85 |
| 335 | sigmoid | sigmoid, low side at frozen edge | 0.095 | 1.00 | 12.29 / 3.34 | sigmoid, low side at frozen edge | 0.099 | 1.00 | 12.43 / 3.37 |
| 338 | sigmoid | sigmoid, low side at frozen edge | 0.150 | 0.96 | 49.70 / 24.16 | sigmoid, low side at frozen edge | 0.165 | 0.95 | 47.94 / 24.16 |
| 340 | sigmoid | sigmoid, low side at frozen edge | 0.217 | 0.92 | 1.65 / 0.88 | sigmoid, low side at frozen edge | 0.147 | 0.90 | 1.65 / 0.88 |
| 348 | bump | bump | 0.261 | 0.80 | 3.02 / 2.62 | bump | 0.223 | 0.80 | 3.50 / 2.63 |
| 349 | sigmoid | sigmoid, high side at frozen edge | 0.074 | 0.97 | 15.59 / 23.17 | sigmoid, high side at frozen edge | 0.116 | 0.95 | 16.17 / 23.12 |
| 351 | bump | bump | 0.357 | 0.70 | 3.65 / 2.79 | bump | 0.312 | 0.76 | 3.87 / 2.85 |
| 353 | flat | flat | 0.025 | none | 23.79 / 24.18 | flat | 0.019 | none | 24.13 / 24.18 |
| 355 | sigmoid | sigmoid, high side at frozen edge | 0.412 | 0.97 | 1.00 / 1.42 | sigmoid, high side at frozen edge | 0.199 | 0.98 | 0.79 / 1.42 |
| 366 | bump | bump | 0.454 | 0.95 | 0.98 / 0.35 | bump | 0.491 | 0.94 | 0.92 / 0.42 |
| 374 | sigmoid | sigmoid, high side at frozen edge | 0.350 | 0.97 | 1.45 / 2.90 | sigmoid, high side at frozen edge | 0.306 | 0.97 | 1.69 / 2.90 |
| 375 | flat | flat | 0.223 | none | 0.26 / 0.34 | flat | 0.388 | none | 0.44 / 0.34 |
| 377 | bump | bump | 0.361 | -0.21 | 1.41 / 1.09 | bump | 0.270 | -0.51 | 1.89 / 1.11 |
| 387 | sigmoid | sigmoid, low side at frozen edge | 0.292 | 0.96 | 2.39 / 1.32 | sigmoid, low side at frozen edge | 0.189 | 0.95 | 2.18 / 1.32 |
| 390 | bump | bump | 0.860 | 0.82 | 0.54 / 0.15 | bump | 0.688 | 0.74 | 0.40 / 0.15 |
| 392 | bump | bump | 0.475 | 0.37 | 15.26 / 11.91 | bump | 0.491 | -0.43 | 15.42 / 11.95 |
| 396 | sigmoid | sigmoid, low side at frozen edge | 0.377 | 0.98 | 1.39 / 0.42 | sigmoid, low side at frozen edge | 0.435 | 0.99 | 1.52 / 0.42 |
| 398 | sigmoid | sigmoid, low side at frozen edge | 0.278 | 0.96 | 8.86 / 2.92 | sigmoid, low side at frozen edge | 0.252 | 0.95 | 8.07 / 2.92 |

## Time per fit

| Device | Half 0 | Half 1 | Both halves |
|---|---|---|---|
| CPU | 1222 s (76 trials, 40100 spikes) | 1293 s (75 trials, 39392 spikes) | 2515 s (41.9 min) |

Seconds per epoch on the CPU, from NeuralFlow's own timestamps. The line search on D runs at the start of the epochs it is scheduled for.

| Half | Epochs timed | Median | Slowest three |
|---|---|---|---|
| 0 | 49 | 16.6 s | 187.7, 158.8, 67.2 s |
| 1 | 49 | 18.3 s | 206.9, 147.5, 75.6 s |

## Known limits

- Route B fits the store only. NeuralFlow cannot fit the constrained rivals without a change to its code, so Route B is compared with Route A's single_well and cue_driven fits on the same trials (D-91).
- NeuralFlow at commit 508cf7b cannot save a fit to disk. In neuralflow/optimization.py, Optimization._save_results (lines 472 to 533) creates save_res['results'] at line 508 and writes to save_res['result'] at lines 513 to 526, so the first save raises a KeyError, and lines 520 and 524 read the saved parameters from the dict being built. Route B passes no save path and logs each epoch itself (T-T05, issue #117).
- NeuralFlow at commit 508cf7b takes no seed for its minibatch order. In neuralflow/optimization.py, Optimization.run_optimization (lines 303 to 314) shuffles the trials with NumPy's global generator. Route B seeds that generator once per half-fit from the grid seed and records the seed (T-T06, issue #117).
- Route B supplies the landscape only. D is not identifiable at these sizes with NeuralFlow at commit 508cf7b, which clips D at 0.01 after every gradient step (settings.MINIMUM_D, applied in neuralflow/optimization.py lines 635 to 639), and no option sets that floor. In Route B's timed fit D reached it by epoch 8 in both halves, against about 0.021 for the truth. With the floor lowered to 0.001 at runtime, D fell to that floor at the same epoch (D-97), and over 150 epochs D wandered between 0.010 and 0.133 without settling. Noise and lifetime come from Route A's estimate, which the toy validates (T-T07, D-98).
- NeuralFlow's feature-consistency check gave no usable stopping epoch for two_wells at 100 cells. At 50 epochs it selected epoch 19, just before a transient divergence at epochs 20 to 30. At 150 epochs its mirror check flipped half 1 on p0's two nearly equal peaks (T-T09), and feature complexity fell and then rose again through the run, so models from different stages were compared. Route B therefore takes each half's result by a loss-convergence rule with a cap of 200 epochs, proposed for Charlie's review and not yet fixed, and reports feature consistency as a diagnostic (D-98). On the toy the rule stopped two_wells at 100 cells at epochs 82 and 105.
