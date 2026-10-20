# Route B: 150 epochs

Draft for Aarushi. This is the toy mouse, not a result about any mouse. The run fits NeuralFlow to two_wells at 100 cells under D-92 and D-93: a grid of 16 elements, no line search on C, C out of Adam's update, the line search on D at the package example's epochs, 150 epochs and the example's feature-consistency settings. Both halves run one after the other in one process, with 2 fits running at once on the machine, so its times are not a clean timing.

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
| 51 | -90619.0 | -88321.3 |
| 52 | -90623.1 | -88325.3 |
| 53 | -90627.2 | -88329.6 |
| 54 | -90630.7 | -88333.2 |
| 55 | -90634.6 | -88337.0 |
| 56 | -90638.2 | -88340.8 |
| 57 | -90641.6 | -88343.7 |
| 58 | -90645.0 | -88346.8 |
| 59 | -90648.2 | -88350.1 |
| 60 | -90651.1 | -88353.5 |
| 61 | -90654.2 | -88356.0 |
| 62 | -90657.1 | -88358.8 |
| 63 | -90659.8 | -88361.5 |
| 64 | -90662.0 | -88364.1 |
| 65 | -90663.1 | -88367.1 |
| 66 | -90667.8 | -88369.3 |
| 67 | -90669.8 | -88371.9 |
| 68 | -90672.2 | -88373.1 |
| 69 | -90673.4 | -88376.7 |
| 70 | -90676.3 | -88377.7 |
| 71 | -90679.3 | -88381.1 |
| 72 | -90681.6 | -88383.2 |
| 73 | -90683.3 | -88384.0 |
| 74 | -90684.7 | -88387.2 |
| 75 | -90685.0 | -88389.5 |
| 76 | -90688.6 | -88391.2 |
| 77 | -90691.3 | -88393.1 |
| 78 | -90690.8 | -88395.0 |
| 79 | -90692.2 | -88396.3 |
| 80 | -90696.4 | -88397.5 |
| 81 | -90696.8 | -88400.3 |
| 82 | -90691.5 | -88401.9 |
| 83 | -90700.8 | -88403.6 |
| 84 | -90702.2 | -88405.5 |
| 85 | -90702.2 | -88406.7 |
| 86 | -90706.3 | -88408.5 |
| 87 | -90707.0 | -88409.9 |
| 88 | -90707.1 | -88408.5 |
| 89 | -90709.4 | -88412.7 |
| 90 | -90710.1 | -88411.1 |
| 91 | -90712.6 | -88415.9 |
| 92 | -90710.3 | -88413.9 |
| 93 | -90715.5 | -88415.5 |
| 94 | -90716.1 | -88419.4 |
| 95 | -90715.0 | -88421.2 |
| 96 | -90718.5 | -88422.5 |
| 97 | -90719.8 | -88423.9 |
| 98 | -90717.6 | -88424.8 |
| 99 | -90723.3 | -88424.8 |
| 100 | -90721.9 | -88427.2 |
| 101 | -90725.0 | -88428.9 |
| 102 | -90726.5 | -88430.2 |
| 103 | -90727.8 | -88429.3 |
| 104 | -90726.5 | -88432.8 |
| 105 | -90729.8 | -88430.7 |
| 106 | -90724.1 | -88433.6 |
| 107 | -90731.5 | -88435.1 |
| 108 | -90731.9 | -88437.2 |
| 109 | -90731.2 | -88438.4 |
| 110 | -90734.8 | -88439.4 |
| 111 | -90735.9 | -88440.6 |
| 112 | -90731.5 | -88441.7 |
| 113 | -90735.6 | -88443.0 |
| 114 | -90737.2 | -88443.9 |
| 115 | -90738.8 | -88445.2 |
| 116 | -90739.5 | -88446.1 |
| 117 | -90733.9 | -88446.7 |
| 118 | -90742.1 | -88447.9 |
| 119 | -90740.7 | -88448.6 |
| 120 | -90742.9 | -88450.2 |
| 121 | -90744.9 | -88450.8 |
| 122 | -90745.2 | -88451.4 |
| 123 | -90743.9 | -88449.3 |
| 124 | -90742.5 | -88454.1 |
| 125 | -90747.3 | -88454.5 |
| 126 | -90745.0 | -88453.8 |
| 127 | -90747.3 | -88456.6 |
| 128 | -90749.5 | -88456.6 |
| 129 | -90750.4 | -88458.9 |
| 130 | -90743.8 | -88459.8 |
| 131 | -90751.9 | -88459.8 |
| 132 | -90750.4 | -88461.3 |
| 133 | -90754.4 | -88459.5 |
| 134 | -90747.4 | -88463.2 |
| 135 | -90755.4 | -88463.0 |
| 136 | -90756.5 | -88464.4 |
| 137 | -90755.5 | -88465.2 |
| 138 | -90757.1 | -88466.8 |
| 139 | -90755.1 | -88465.4 |
| 140 | -90755.4 | -88468.7 |
| 141 | -90752.8 | -88469.4 |
| 142 | -90760.1 | -88470.5 |
| 143 | -90761.2 | -88470.7 |
| 144 | -90755.3 | -88471.2 |
| 145 | -90755.8 | -88472.7 |
| 146 | -90761.2 | -88473.7 |
| 147 | -90757.6 | -88466.9 |
| 148 | -90763.3 | -88474.8 |
| 149 | -90763.5 | -88472.3 |
| 150 | -90765.3 | -88476.8 |

Half 0: the last 10 epochs moved the loss by -9.8, which is 0.4% of its whole change of -2326.8.

Half 1: the last 10 epochs moved the loss by -8.1, which is 0.4% of its whole change of -2272.3.

## (2) When the two halves' potentials agreed

The package's feature-consistency check compares each saved model of half 0 with the half-1 models of nearby feature complexity (stride 5) and keeps the smallest Jensen-Shannon divergence between them, smoothed over 10 models. The halves count as agreeing while the divergence stays at or below 0.0015. Both halves start from the same initial model, so they agree from the first comparison, and the check selects the last model before the divergence first exceeds the threshold, ignoring the first 4 epochs. Settings are the package example's, with terminal time 1.0. The package's smoothing leaves the last 5 values unsmoothed (fc_base.py, moving_average), so a crossing there rests on single models.

The smoothed divergence was above the threshold at epochs 0 to 31, 42 to 150 and at or below it at every other epoch up to 150. The divergence first exceeded the threshold at epoch 4, so the check selects the model just before it. The package's mirror check flipped half 1 before comparing. It compares where each half's p0 peaks at saved model 149. There p0 has two peaks, left and right, of 1.240 and 1.259 in half 0 and 1.292 and 1.219 in half 1, so the taller one lies on opposite sides by a small margin. The decoded maps of both halves have the same sign at the last epoch (slopes 1.437 and 1.479), so by their decoded paths the halves are not mirror images. The curve therefore compares half 0 with a flipped half 1, and neither its crossings nor the selected epochs test the halves' agreement, so the transient reading does not apply. Selected epochs: 3 for half 0 and 88 for half 1. The package's mirror check flipped half 1.

The full curve, one row per saved epoch:

| Half 0 epoch | Matched half 1 epoch | Divergence (smoothed) |
|---|---|---|
| 0 | 0 | 0.009329 |
| 1 | 1 | 0.014217 |
| 2 | 88 | 0.018348 |
| 3 | 88 | 0.021560 |
| 4 | 4 | 0.021587 |
| 5 | 80 | 0.028370 |
| 6 | 80 | 0.034579 |
| 7 | 68 | 0.040110 |
| 8 | 8 | 0.040433 |
| 9 | 69 | 0.040489 |
| 10 | 67 | 0.044659 |
| 11 | 64 | 0.043486 |
| 12 | 62 | 0.042624 |
| 13 | 61 | 0.042384 |
| 14 | 59 | 0.044921 |
| 15 | 57 | 0.040434 |
| 16 | 55 | 0.036158 |
| 17 | 54 | 0.032319 |
| 18 | 52 | 0.028672 |
| 19 | 51 | 0.025189 |
| 20 | 49 | 0.021915 |
| 21 | 48 | 0.018948 |
| 22 | 46 | 0.016279 |
| 23 | 45 | 0.013722 |
| 24 | 43 | 0.011468 |
| 25 | 42 | 0.009212 |
| 26 | 41 | 0.007320 |
| 27 | 39 | 0.005708 |
| 28 | 38 | 0.004382 |
| 29 | 28 | 0.003261 |
| 30 | 28 | 0.002416 |
| 31 | 34 | 0.001742 |
| 32 | 31 | 0.001224 |
| 33 | 32 | 0.000898 |
| 34 | 32 | 0.000687 |
| 35 | 34 | 0.000759 |
| 36 | 34 | 0.000840 |
| 37 | 35 | 0.000892 |
| 38 | 36 | 0.001012 |
| 39 | 37 | 0.001174 |
| 40 | 38 | 0.001287 |
| 41 | 37 | 0.001405 |
| 42 | 36 | 0.001531 |
| 43 | 35 | 0.001665 |
| 44 | 41 | 0.001808 |
| 45 | 42 | 0.001957 |
| 46 | 43 | 0.002112 |
| 47 | 43 | 0.002270 |
| 48 | 44 | 0.002414 |
| 49 | 45 | 0.002534 |
| 50 | 45 | 0.002716 |
| 51 | 47 | 0.002906 |
| 52 | 47 | 0.003105 |
| 53 | 49 | 0.003309 |
| 54 | 49 | 0.003518 |
| 55 | 50 | 0.003737 |
| 56 | 50 | 0.004066 |
| 57 | 52 | 0.004302 |
| 58 | 53 | 0.004550 |
| 59 | 53 | 0.004936 |
| 60 | 57 | 0.005190 |
| 61 | 55 | 0.006760 |
| 62 | 56 | 0.007023 |
| 63 | 61 | 0.009889 |
| 64 | 57 | 0.010590 |
| 65 | 84 | 0.011795 |
| 66 | 60 | 0.013874 |
| 67 | 5 | 0.014155 |
| 68 | 72 | 0.014448 |
| 69 | 80 | 0.017818 |
| 70 | 0 | 0.019346 |
| 71 | 64 | 0.020886 |
| 72 | 67 | 0.022925 |
| 73 | 5 | 0.020648 |
| 74 | 94 | 0.023335 |
| 75 | 125 | 0.024710 |
| 76 | 108 | 0.023141 |
| 77 | 71 | 0.025941 |
| 78 | 137 | 0.030089 |
| 79 | 103 | 0.028672 |
| 80 | 74 | 0.029880 |
| 81 | 134 | 0.030224 |
| 82 | 149 | 0.029675 |
| 83 | 111 | 0.031838 |
| 84 | 127 | 0.031325 |
| 85 | 125 | 0.030956 |
| 86 | 101 | 0.033078 |
| 87 | 127 | 0.030920 |
| 88 | 100 | 0.030832 |
| 89 | 88 | 0.031756 |
| 90 | 100 | 0.033432 |
| 91 | 84 | 0.034188 |
| 92 | 144 | 0.033579 |
| 93 | 141 | 0.034248 |
| 94 | 0 | 0.035894 |
| 95 | 144 | 0.036358 |
| 96 | 78 | 0.037677 |
| 97 | 122 | 0.039844 |
| 98 | 143 | 0.037796 |
| 99 | 117 | 0.036705 |
| 100 | 144 | 0.036401 |
| 101 | 124 | 0.034511 |
| 102 | 101 | 0.038693 |
| 103 | 115 | 0.038413 |
| 104 | 144 | 0.037456 |
| 105 | 87 | 0.039284 |
| 106 | 143 | 0.038502 |
| 107 | 138 | 0.038173 |
| 108 | 134 | 0.040955 |
| 109 | 143 | 0.043359 |
| 110 | 121 | 0.043234 |
| 111 | 141 | 0.045092 |
| 112 | 143 | 0.041576 |
| 113 | 143 | 0.044194 |
| 114 | 144 | 0.043506 |
| 115 | 144 | 0.043682 |
| 116 | 109 | 0.042194 |
| 117 | 143 | 0.042275 |
| 118 | 101 | 0.040960 |
| 119 | 143 | 0.041396 |
| 120 | 104 | 0.042701 |
| 121 | 101 | 0.042654 |
| 122 | 145 | 0.046161 |
| 123 | 143 | 0.045049 |
| 124 | 143 | 0.044393 |
| 125 | 144 | 0.043953 |
| 126 | 143 | 0.048348 |
| 127 | 143 | 0.047813 |
| 128 | 127 | 0.049051 |
| 129 | 142 | 0.047611 |
| 130 | 143 | 0.048182 |
| 131 | 91 | 0.047236 |
| 132 | 143 | 0.045497 |
| 133 | 129 | 0.045550 |
| 134 | 143 | 0.045538 |
| 135 | 121 | 0.046542 |
| 136 | 129 | 0.045683 |
| 137 | 142 | 0.049448 |
| 138 | 97 | 0.048466 |
| 139 | 143 | 0.047915 |
| 140 | 143 | 0.047973 |
| 141 | 143 | 0.050955 |
| 142 | 145 | 0.049606 |
| 143 | 101 | 0.050978 |
| 144 | 143 | 0.051367 |
| 145 | 143 | 0.050968 |
| 146 | 91 | 0.026341 |
| 147 | 143 | 0.064987 |
| 148 | 145 | 0.030494 |
| 149 | 142 | 0.053239 |
| 150 | 127 | 0.031698 |

## (3) The ridge against the data

The fitted ridge is the interior maximum of the potential nearest zero, mapped onto the true z. The data range is the 1st to 99th percentile of the half's decoded positions on the same axis. The true ridge is at 0. Visits count the share of decoded positions within 0.1 of the fitted ridge, and of true positions within 0.1 of the true ridge. My reading of the ridge being off, for Aarushi to change: not within 0.25 of the truth, or outside the data range.

| Half | Data range (z) | Fitted ridge (z) | Inside | Error | Decoded visits | True visits | Off |
|---|---|---|---|---|---|---|---|
| 0 | -0.961 to 1.073 | 0.067 | yes | 0.067 | 0.000 | 0.000 | no |
| 1 | -1.134 to 1.292 | -0.014 | yes | 0.014 | 0.000 | 0.000 | no |

## Recovery of two_wells

Each half's latent is mapped onto the true z by the least-squares line from the decoded latent to the true z at the decoded times. The stable points and ridges are the interior minima and maxima of the fitted potential, mapped the same way. The truth has stable points at -1, 1 and a ridge at 0.

| Half | Epoch | Map z = a + b x | R squared | Stable points (z) | Ridges (z) | Within 0.15 | Within 0.25 | Within 0.35 |
|---|---|---|---|---|---|---|---|---|
| 0 | 3 (selected) | 0.056 + 1.356 x | 0.972 | none | 0.067 | bottoms 0 of 2, ridge 1 of 1, invented 0 | bottoms 0 of 2, ridge 1 of 1, invented 0 | bottoms 0 of 2, ridge 1 of 1, invented 0 |
| 0 | 150 (last) | -0.060 + 1.437 x | 0.929 | -0.921 | -0.023 | bottoms 1 of 2, ridge 1 of 1, invented 0 | bottoms 1 of 2, ridge 1 of 1, invented 0 | bottoms 1 of 2, ridge 1 of 1, invented 0 |
| 1 | 88 (selected) | -0.014 + 1.493 x | 0.942 | -0.935 | -0.014 | bottoms 1 of 2, ridge 1 of 1, invented 0 | bottoms 1 of 2, ridge 1 of 1, invented 0 | bottoms 1 of 2, ridge 1 of 1, invented 0 |
| 1 | 150 (last) | -0.034 + 1.479 x | 0.923 | -0.921, 0.852 | -0.023, 0.963 | bottoms 2 of 2, ridge 1 of 1, invented 1 | bottoms 2 of 2, ridge 1 of 1, invented 1 | bottoms 2 of 2, ridge 1 of 1, invented 1 |

## Noise

NeuralFlow's latent moves as dx = D F(x) dt + sqrt(2 D) dW, and the toy's ball as dz = drift dt + sigma dW with sigma 0.3. Through a half's map z = a + b x, the truth's noise corresponds to D = (sigma / b) squared / 2. NeuralFlow clips D at 0.01 (its settings.MINIMUM_D).

| Half | D at the selected epoch | First epoch at the floor | Truth's equivalent D |
|---|---|---|---|
| 0 | 0.2783 | 8 | 0.0245 |
| 1 | 0.0341 | 8 | 0.0202 |

D's path, after each epoch:

- Half 0: epoch 0 1.0000, epoch 1 0.4309, epoch 2 0.2989, epoch 3 0.2783, epoch 4 0.2522, epoch 5 0.1469, epoch 6 0.2184, epoch 7 0.1857, epoch 8 0.0100, epoch 9 0.0100, epoch 10 0.0100, epoch 20 0.0100, epoch 30 0.0100, epoch 40 0.0100, epoch 50 0.0100, epoch 60 0.0138, epoch 70 0.0261, epoch 80 0.0100, epoch 90 0.0507, epoch 100 0.0587, epoch 110 0.0392, epoch 120 0.0111, epoch 130 0.1329, epoch 140 0.0784, epoch 150 0.0155.
- Half 1: epoch 0 1.0000, epoch 1 0.3882, epoch 2 0.2621, epoch 3 0.2148, epoch 4 0.2333, epoch 5 0.2144, epoch 6 0.1394, epoch 7 0.0381, epoch 8 0.0100, epoch 9 0.0100, epoch 10 0.0100, epoch 20 0.0100, epoch 30 0.0100, epoch 40 0.0100, epoch 50 0.0100, epoch 60 0.0100, epoch 70 0.0201, epoch 80 0.0189, epoch 90 0.0386, epoch 100 0.0189, epoch 110 0.0100, epoch 120 0.0100, epoch 130 0.0100, epoch 140 0.0116, epoch 150 0.0100.

## The cost of freezing C

D-93 keeps each cell's rate at the left edge of the latent (x = -1) at its data-based start. Each cell's fitted rate curve is compared with its true tuning function on the stretch of z the half's trials visit (1st to 99th percentile of the true z at the decoded times). The relative error is the root mean square of the difference divided by the cell's mean true rate there. Which side of a sigmoid lies at the frozen edge depends on the sign of each half's map.

| Group | Half 0 cells | Half 0 relative error, median (quartiles) | Half 1 cells | Half 1 relative error, median (quartiles) |
|---|---|---|---|---|
| sigmoid, low side at frozen edge | 25 | 0.405 (0.258 to 0.621) | 25 | 0.236 (0.132 to 0.394) |
| sigmoid, high side at frozen edge | 13 | 0.581 (0.511 to 0.722) | 13 | 0.207 (0.166 to 0.273) |
| bump | 30 | 0.419 (0.336 to 0.710) | 30 | 0.322 (0.177 to 0.517) |
| flat | 32 | 0.076 (0.032 to 0.123) | 32 | 0.097 (0.069 to 0.148) |

Ratio of the median relative error of sigmoids with their low side at the frozen edge to the median of each comparison group, half 0 then half 1:

- other sigmoids: 0.70, 1.14
- all other tuned cells: 0.78, 0.95

Working criterion for markedly worse, for Aarushi to change: a ratio of 1.5 or more in either half. Not flagged by that criterion.

### Per cell

Relative error, the correlation of the fitted with the true curve (none for flat cells), and the rate at the frozen edge, fitted against true.

| Cell | Shape | Half 0 group | Half 0 error | Half 0 r | Half 0 edge Hz, fitted / true | Half 1 group | Half 1 error | Half 1 r | Half 1 edge Hz, fitted / true |
|---|---|---|---|---|---|---|---|---|---|
| 0 | bump | bump | 0.024 | -0.28 | 79.76 / 71.74 | bump | 0.030 | -0.41 | 78.65 / 69.75 |
| 3 | flat | flat | 0.078 | none | 0.35 / 0.38 | flat | 0.104 | none | 0.40 / 0.38 |
| 8 | sigmoid | sigmoid, high side at frozen edge | 0.594 | 0.97 | 5.21 / 8.74 | sigmoid, high side at frozen edge | 0.152 | 0.98 | 5.26 / 8.74 |
| 9 | flat | flat | 0.376 | none | 0.96 / 1.55 | flat | 0.199 | none | 1.80 / 1.55 |
| 11 | flat | flat | 0.013 | none | 2.19 / 2.25 | flat | 0.036 | none | 2.20 / 2.25 |
| 12 | bump | bump | 0.177 | 0.84 | 8.12 / 7.08 | bump | 0.105 | 0.91 | 7.44 / 6.50 |
| 14 | flat | flat | 0.005 | none | 17.35 / 17.51 | flat | 0.008 | none | 17.47 / 17.51 |
| 19 | flat | flat | 0.592 | none | 1.13 / 0.70 | flat | 0.345 | none | 0.44 / 0.70 |
| 25 | bump | bump | 0.614 | 0.02 | 1.50 / 1.57 | bump | 0.572 | -0.39 | 1.80 / 1.57 |
| 26 | sigmoid | sigmoid, low side at frozen edge | 0.512 | 0.85 | 4.23 / 0.55 | sigmoid, low side at frozen edge | 0.468 | 0.70 | 4.55 / 0.54 |
| 28 | flat | flat | 0.439 | none | 0.30 / 0.21 | flat | 0.102 | none | 0.20 / 0.21 |
| 31 | flat | flat | 0.046 | none | 3.73 / 3.97 | flat | 0.069 | none | 3.76 / 3.97 |
| 48 | sigmoid | sigmoid, high side at frozen edge | 0.511 | 0.95 | 12.74 / 21.26 | sigmoid, high side at frozen edge | 0.373 | 0.86 | 12.19 / 21.27 |
| 57 | bump | bump | 0.165 | 0.84 | 2.93 / 2.35 | bump | 0.084 | 0.92 | 3.12 / 2.34 |
| 58 | sigmoid | sigmoid, low side at frozen edge | 0.056 | 0.36 | 74.55 / 65.99 | sigmoid, low side at frozen edge | 0.041 | 0.53 | 75.66 / 65.02 |
| 59 | sigmoid | sigmoid, high side at frozen edge | 0.873 | 0.89 | 1.30 / 2.87 | sigmoid, high side at frozen edge | 0.226 | 0.98 | 1.36 / 2.88 |
| 60 | bump | bump | 0.858 | 0.58 | 0.67 / 0.46 | bump | 0.696 | 0.61 | 0.81 / 0.46 |
| 65 | bump | bump | 0.362 | 0.83 | 0.50 / 0.35 | bump | 0.380 | 0.35 | 0.53 / 0.35 |
| 70 | flat | flat | 0.062 | none | 2.93 / 2.82 | flat | 0.122 | none | 2.64 / 2.82 |
| 72 | bump | bump | 0.357 | 0.80 | 5.67 / 3.83 | bump | 0.177 | 0.88 | 5.26 / 3.83 |
| 75 | flat | flat | 0.020 | none | 23.84 / 24.36 | flat | 0.031 | none | 24.71 / 24.36 |
| 76 | flat | flat | 0.039 | none | 26.68 / 27.82 | flat | 0.068 | none | 26.31 / 27.82 |
| 91 | flat | flat | 0.031 | none | 1.26 / 1.28 | flat | 0.207 | none | 1.34 / 1.28 |
| 94 | flat | flat | 0.118 | none | 3.30 / 3.04 | flat | 0.071 | none | 2.82 / 3.04 |
| 97 | sigmoid | sigmoid, low side at frozen edge | 0.178 | 0.96 | 4.43 / 3.04 | sigmoid, low side at frozen edge | 0.082 | 0.94 | 4.25 / 3.02 |
| 102 | bump | bump | 0.112 | 0.94 | 69.47 / 59.27 | bump | 0.077 | 0.89 | 67.10 / 59.27 |
| 104 | sigmoid | sigmoid, low side at frozen edge | 0.192 | 0.92 | 53.89 / 35.93 | sigmoid, low side at frozen edge | 0.132 | 0.92 | 54.25 / 35.83 |
| 106 | flat | flat | 0.108 | none | 0.20 / 0.18 | flat | 0.846 | none | 0.31 / 0.18 |
| 107 | bump | bump | 0.679 | 0.98 | 1.52 / 2.15 | bump | 0.158 | 0.98 | 1.50 / 1.62 |
| 108 | sigmoid | sigmoid, low side at frozen edge | 0.377 | 0.86 | 3.56 / 1.20 | sigmoid, low side at frozen edge | 0.412 | 0.75 | 3.10 / 1.20 |
| 111 | flat | flat | 0.029 | none | 2.39 / 2.41 | flat | 0.128 | none | 2.40 / 2.41 |
| 113 | sigmoid | sigmoid, low side at frozen edge | 0.633 | 0.96 | 2.54 / 0.49 | sigmoid, low side at frozen edge | 0.287 | 0.91 | 2.95 / 0.49 |
| 114 | flat | flat | 0.058 | none | 16.41 / 15.50 | flat | 0.098 | none | 14.34 / 15.50 |
| 116 | flat | flat | 0.103 | none | 4.21 / 4.71 | flat | 0.068 | none | 4.40 / 4.71 |
| 121 | sigmoid | sigmoid, low side at frozen edge | 0.228 | 0.90 | 1.78 / 1.07 | sigmoid, low side at frozen edge | 0.112 | 0.90 | 1.76 / 1.07 |
| 122 | sigmoid | sigmoid, high side at frozen edge | 0.400 | 0.94 | 4.93 / 7.70 | sigmoid, high side at frozen edge | 0.183 | 0.94 | 5.04 / 7.70 |
| 130 | flat | flat | 0.099 | none | 0.52 / 0.48 | flat | 0.132 | none | 0.53 / 0.48 |
| 131 | flat | flat | 0.285 | none | 0.09 / 0.12 | flat | 0.866 | none | 0.02 / 0.12 |
| 134 | flat | flat | 0.138 | none | 3.89 / 3.44 | flat | 0.117 | none | 3.50 / 3.44 |
| 137 | flat | flat | 0.088 | none | 3.91 / 4.16 | flat | 0.079 | none | 3.94 / 4.16 |
| 139 | sigmoid | sigmoid, high side at frozen edge | 0.722 | 0.98 | 3.30 / 7.42 | sigmoid, high side at frozen edge | 0.157 | 0.99 | 3.52 / 7.54 |
| 142 | sigmoid | sigmoid, low side at frozen edge | 0.363 | 0.82 | 35.13 / 12.30 | sigmoid, low side at frozen edge | 0.394 | 0.75 | 34.03 / 12.27 |
| 143 | flat | flat | 0.075 | none | 5.54 / 5.30 | flat | 0.069 | none | 4.95 / 5.30 |
| 144 | sigmoid | sigmoid, high side at frozen edge | 0.565 | 0.98 | 0.78 / 1.48 | sigmoid, high side at frozen edge | 0.229 | 0.93 | 0.97 / 1.48 |
| 145 | bump | bump | 0.017 | none | 78.18 / 80.00 | bump | 0.030 | none | 76.91 / 80.00 |
| 146 | sigmoid | sigmoid, high side at frozen edge | 0.522 | 0.98 | 17.15 / 29.56 | sigmoid, high side at frozen edge | 0.207 | 0.96 | 17.62 / 29.56 |
| 148 | sigmoid | sigmoid, low side at frozen edge | 0.405 | 0.92 | 0.89 / 0.43 | sigmoid, low side at frozen edge | 0.333 | 0.91 | 0.84 / 0.42 |
| 152 | bump | bump | 0.657 | 0.95 | 4.82 / 1.56 | bump | 0.196 | 0.98 | 5.04 / 1.56 |
| 155 | sigmoid | sigmoid, low side at frozen edge | 0.795 | 0.92 | 1.35 / 0.43 | sigmoid, low side at frozen edge | 0.461 | 0.93 | 0.95 / 0.43 |
| 157 | flat | flat | 0.038 | none | 2.19 / 2.27 | flat | 0.130 | none | 2.55 / 2.27 |
| 173 | flat | flat | 0.218 | none | 0.78 / 1.01 | flat | 0.062 | none | 0.97 / 1.01 |
| 175 | sigmoid | sigmoid, high side at frozen edge | 0.581 | 0.97 | 1.02 / 2.05 | sigmoid, high side at frozen edge | 0.273 | 0.98 | 1.32 / 2.05 |
| 178 | sigmoid | sigmoid, high side at frozen edge | 0.671 | 0.94 | 0.67 / 1.26 | sigmoid, high side at frozen edge | 0.705 | 0.96 | 0.37 / 1.26 |
| 185 | sigmoid | sigmoid, low side at frozen edge | 0.200 | 0.96 | 23.38 / 15.47 | sigmoid, low side at frozen edge | 0.099 | 0.97 | 23.52 / 15.37 |
| 192 | flat | flat | 0.033 | none | 28.77 / 28.11 | flat | 0.075 | none | 28.95 / 28.11 |
| 193 | flat | flat | 0.089 | none | 5.21 / 5.74 | flat | 0.070 | none | 5.32 / 5.74 |
| 208 | flat | flat | 0.043 | none | 9.12 / 8.73 | flat | 0.045 | none | 8.25 / 8.73 |
| 210 | sigmoid | sigmoid, low side at frozen edge | 0.258 | 0.88 | 0.83 / 0.41 | sigmoid, low side at frozen edge | 0.519 | 0.52 | 0.48 / 0.41 |
| 212 | bump | bump | 0.676 | 0.21 | 0.13 / 0.22 | bump | 0.403 | 0.33 | 0.26 / 0.22 |
| 218 | bump | bump | 0.204 | 0.49 | 5.02 / 5.06 | bump | 0.231 | -0.76 | 6.16 / 5.06 |
| 224 | flat | flat | 0.024 | none | 0.54 / 0.54 | flat | 0.330 | none | 0.70 / 0.54 |
| 226 | bump | bump | 0.377 | 0.90 | 1.54 / 0.97 | bump | 0.179 | 0.94 | 1.43 / 0.97 |
| 229 | bump | bump | 0.922 | 0.51 | 1.48 / 0.81 | bump | 0.797 | 0.56 | 1.69 / 0.64 |
| 231 | flat | flat | 0.027 | none | 4.71 / 4.64 | flat | 0.080 | none | 4.29 / 4.64 |
| 233 | sigmoid | sigmoid, low side at frozen edge | 0.682 | 0.96 | 0.24 / 0.08 | sigmoid, low side at frozen edge | 0.515 | 0.95 | 0.26 / 0.08 |
| 235 | sigmoid | sigmoid, low side at frozen edge | 0.841 | 0.97 | 0.15 / 0.02 | sigmoid, low side at frozen edge | 1.083 | 0.96 | 0.02 / 0.02 |
| 241 | bump | bump | 0.802 | -0.03 | 2.21 / 0.94 | bump | 0.810 | -0.61 | 2.29 / 0.88 |
| 243 | flat | flat | 0.097 | none | 2.76 / 2.60 | flat | 0.096 | none | 2.57 / 2.60 |
| 247 | bump | bump | 0.355 | 0.71 | 0.89 / 0.66 | bump | 0.337 | 0.55 | 0.92 / 0.66 |
| 256 | sigmoid | sigmoid, low side at frozen edge | 0.329 | 0.97 | 1.95 / 1.34 | sigmoid, low side at frozen edge | 0.204 | 0.94 | 2.82 / 1.34 |
| 268 | bump | bump | 0.411 | 0.77 | 2.82 / 2.10 | bump | 0.525 | 0.85 | 3.61 / 1.75 |
| 271 | sigmoid | sigmoid, high side at frozen edge | 0.389 | 0.96 | 1.58 / 2.46 | sigmoid, high side at frozen edge | 0.167 | 0.93 | 1.69 / 2.46 |
| 275 | bump | bump | 0.369 | -0.05 | 3.65 / 3.39 | bump | 0.371 | -0.55 | 3.98 / 3.39 |
| 289 | bump | bump | 0.720 | 0.77 | 1.09 / 0.49 | bump | 0.371 | 0.82 | 0.79 / 0.49 |
| 292 | bump | bump | 0.302 | 0.01 | 7.60 / 7.80 | bump | 0.248 | 0.58 | 8.27 / 7.80 |
| 307 | sigmoid | sigmoid, low side at frozen edge | 0.498 | 0.94 | 0.76 / 0.17 | sigmoid, low side at frozen edge | 0.320 | 0.87 | 0.59 / 0.17 |
| 309 | flat | flat | 0.288 | none | 0.35 / 0.49 | flat | 0.226 | none | 0.59 / 0.49 |
| 315 | bump | bump | 0.616 | 0.98 | 0.07 / 0.18 | bump | 0.135 | 0.94 | 0.15 / 0.15 |
| 320 | sigmoid | sigmoid, low side at frozen edge | 0.219 | 0.92 | 1.37 / 1.03 | sigmoid, low side at frozen edge | 0.086 | 0.98 | 1.17 / 1.03 |
| 323 | bump | bump | 0.933 | 0.66 | 3.30 / 1.25 | bump | 0.863 | 0.53 | 3.39 / 1.25 |
| 325 | sigmoid | sigmoid, low side at frozen edge | 0.349 | 0.91 | 4.65 / 1.74 | sigmoid, low side at frozen edge | 0.236 | 0.84 | 4.58 / 1.74 |
| 326 | bump | bump | 0.810 | 0.43 | 1.56 / 1.40 | bump | 0.777 | 0.34 | 1.76 / 1.40 |
| 330 | sigmoid | sigmoid, low side at frozen edge | 0.621 | 0.99 | 2.91 / 0.85 | sigmoid, low side at frozen edge | 0.241 | 0.97 | 2.93 / 0.85 |
| 335 | sigmoid | sigmoid, low side at frozen edge | 0.525 | 0.99 | 12.29 / 3.56 | sigmoid, low side at frozen edge | 0.093 | 0.99 | 12.43 / 3.37 |
| 338 | sigmoid | sigmoid, low side at frozen edge | 0.433 | 0.96 | 49.70 / 24.16 | sigmoid, low side at frozen edge | 0.150 | 0.96 | 47.94 / 24.16 |
| 340 | sigmoid | sigmoid, low side at frozen edge | 0.300 | 0.95 | 1.65 / 0.89 | sigmoid, low side at frozen edge | 0.177 | 0.87 | 1.65 / 0.88 |
| 348 | bump | bump | 0.331 | 0.75 | 3.02 / 2.82 | bump | 0.219 | 0.80 | 3.50 / 2.63 |
| 349 | sigmoid | sigmoid, high side at frozen edge | 0.224 | 0.94 | 15.59 / 22.75 | sigmoid, high side at frozen edge | 0.166 | 0.91 | 16.17 / 23.11 |
| 351 | bump | bump | 0.427 | 0.76 | 3.65 / 3.35 | bump | 0.306 | 0.76 | 3.87 / 2.86 |
| 353 | flat | flat | 0.008 | none | 23.79 / 24.18 | flat | 0.012 | none | 24.13 / 24.18 |
| 355 | sigmoid | sigmoid, high side at frozen edge | 0.765 | 0.94 | 1.00 / 1.41 | sigmoid, high side at frozen edge | 0.156 | 0.98 | 0.79 / 1.42 |
| 366 | bump | bump | 0.988 | 0.86 | 0.98 / 0.91 | bump | 0.457 | 0.95 | 0.92 / 0.42 |
| 374 | sigmoid | sigmoid, high side at frozen edge | 0.901 | 0.93 | 1.45 / 2.90 | sigmoid, high side at frozen edge | 0.274 | 0.97 | 1.69 / 2.90 |
| 375 | flat | flat | 0.231 | none | 0.26 / 0.34 | flat | 0.512 | none | 0.44 / 0.34 |
| 377 | bump | bump | 0.353 | -0.17 | 1.41 / 1.21 | bump | 0.287 | -0.73 | 1.89 / 1.11 |
| 387 | sigmoid | sigmoid, low side at frozen edge | 0.425 | 0.94 | 2.39 / 1.32 | sigmoid, low side at frozen edge | 0.144 | 0.94 | 2.18 / 1.32 |
| 390 | bump | bump | 0.968 | 0.77 | 0.54 / 0.15 | bump | 0.670 | 0.69 | 0.40 / 0.15 |
| 392 | bump | bump | 0.488 | 0.03 | 15.26 / 12.40 | bump | 0.493 | -0.37 | 15.42 / 11.96 |
| 396 | sigmoid | sigmoid, low side at frozen edge | 0.663 | 0.97 | 1.39 / 0.43 | sigmoid, low side at frozen edge | 0.307 | 0.99 | 1.52 / 0.42 |
| 398 | sigmoid | sigmoid, low side at frozen edge | 0.653 | 0.95 | 8.86 / 2.92 | sigmoid, low side at frozen edge | 0.236 | 0.95 | 8.07 / 2.92 |

## Time per fit

| Device | Half 0 | Half 1 | Both halves |
|---|---|---|---|
| CPU | 2727 s (76 trials, 40100 spikes) | 2492 s (75 trials, 39392 spikes) | 5219 s (87.0 min) |

Seconds per epoch on the CPU, from NeuralFlow's own timestamps. The line search on D runs at the start of the epochs it is scheduled for.

| Half | Epochs timed | Median | Slowest three |
|---|---|---|---|
| 0 | 149 | 16.8 s | 141.4, 122.8, 53.6 s |
| 1 | 149 | 13.4 s | 200.0, 164.9, 53.3 s |

## Known limits

- Route B fits the store only. NeuralFlow cannot fit the constrained rivals without a change to its code, so Route B is compared with Route A's single_well and cue_driven fits on the same trials (D-91).
- NeuralFlow at commit 508cf7b cannot save a fit to disk. In neuralflow/optimization.py, Optimization._save_results (lines 472 to 533) creates save_res['results'] at line 508 and writes to save_res['result'] at lines 513 to 526, so the first save raises a KeyError, and lines 520 and 524 read the saved parameters from the dict being built. Route B passes no save path and logs each epoch itself (T-T05, issue #117).
- NeuralFlow at commit 508cf7b takes no seed for its minibatch order. In neuralflow/optimization.py, Optimization.run_optimization (lines 303 to 314) shuffles the trials with NumPy's global generator. Route B seeds that generator once per half-fit from the grid seed and records the seed (T-T06, issue #117).
- NeuralFlow at commit 508cf7b clips the noise D at 0.01 after every gradient step (settings.MINIMUM_D, applied in neuralflow/optimization.py lines 635 to 639), and no option sets that floor. In Route B's timed fit D reached it by epoch 8 in both halves, against about 0.021 for the truth, so Route B cannot measure the noise or the lifetime at these settings, and lifetimes come from Route A's noise estimate (T-T07). In a diagnostic with the floor lowered to 0.001 at runtime, D fell to that floor at the same epoch, so the floor is not what keeps the fit from the truth (D-97). Over 150 epochs D left the floor after about epoch 60 and wandered between 0.010 and 0.133 without settling near the truth.
- NeuralFlow's feature-consistency check, at its example's settings, gave no usable stopping epoch for two_wells at 100 cells (D-95). At 50 epochs it selected epoch 19, just before the divergence between the halves rose above its threshold at epochs 20 to 30 and fell back. At 150 epochs its mirror check flipped half 1, because it compares where each half's p0 peaks and p0 had two nearly equal peaks, although both halves' decoded maps had the same sign. The curve then compared half 0 with a flipped half 1, and the check selected epoch 3. The loss was still falling slowly at 150 epochs, by 0.4% of its total change over the last 10.
