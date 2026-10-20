# Route B: 150 epochs

Draft for Aarushi. This is the toy mouse, not a result about any mouse. The run fits NeuralFlow to two_wells at 100 cells under D-92 and D-93: a grid of 16 elements, no line search on C, C out of Adam's update, the line search on D at the package example's epochs and 150 epochs, with each half's result taken by the stopping rule and feature consistency as a diagnostic (D-98). Both halves run one after the other in one process, with 2 fits running at once on the machine, so its times are not a clean timing.

Input: landscape=two_wells trials=400 sigma=0.3 grid_seed=0 k=100. revision=d9a3bda config_hash=aab70fa2b78d259e. Seeds: session=789687700 cells=2744794161 subsample=3943522603 split=3011236523 minibatch=[1062175658, 4013098096]. Report built at 43a1584. NeuralFlow at 508cf7b.

## (1) Loss by epoch and the stopping rule

The stopping rule, proposed for Charlie's review and not yet fixed (D-98), takes each half's result at the first epoch where its loss moved by less than 0.5% of its change since epoch 0 over the last 10 epochs, with a cap of 200 epochs. NeuralFlow's loop has no stop hook, so the fit runs to the epochs given and the rule picks the epoch.

- Half 0: epoch 82. Over epochs 72 to 82 the loss moved by -10.0, 0.44% of its change of -2253.0.
- Half 1: epoch 105. Over epochs 95 to 105 the loss moved by -9.6, 0.43% of its change of -2226.2.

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

## (2) Feature consistency, as a diagnostic

Under D-98 the package's feature-consistency check is computed and reported but selects nothing. It compares each saved model of half 0 with the half-1 models of nearby feature complexity (stride 5) and keeps the smallest Jensen-Shannon divergence between them, smoothed over 10 models, against a threshold of 0.0015. Settings are the package example's, with terminal time 1.0. The package's smoothing leaves the last 5 values unsmoothed (fc_base.py, moving_average).

Our script decides the mirror before the comparison, from the signs of the halves' decoded maps onto the true z at their stopping epochs, and the comparison runs without the package's own mirror check (D-98, T-T09). Map slopes 1.452 and 1.479 at epochs 82 and 105, so half 1 is not flipped. The package's check, which compares where each half's p0 peaks at saved model 149, would have flipped it. There p0's left and right peaks are 1.240 and 1.259 in half 0 and 1.292 and 1.219 in half 1.

The smoothed divergence was above the threshold at epochs 0 to 30, 63 to 124, 126 to 147 and at or below it at every other epoch up to 150. The package's own rule would pick epoch 3 for half 0 and 88 for half 1, which is reported and not used. The comparison pairs models of similar feature complexity, which assumes it grows through the run. Half 0's feature complexity at epochs 0: 0.307, 30: 0.167, 60: 0.213, 90: 0.521, 120: 0.380, 150: 0.477.

The full curve, one row per saved epoch:

| Half 0 epoch | Matched half 1 epoch | Divergence (smoothed) |
|---|---|---|
| 0 | 0 | 0.009355 |
| 1 | 1 | 0.014290 |
| 2 | 88 | 0.018493 |
| 3 | 88 | 0.021769 |
| 4 | 4 | 0.021771 |
| 5 | 80 | 0.028574 |
| 6 | 80 | 0.034804 |
| 7 | 68 | 0.040367 |
| 8 | 8 | 0.040694 |
| 9 | 69 | 0.040751 |
| 10 | 67 | 0.044956 |
| 11 | 64 | 0.043748 |
| 12 | 62 | 0.042830 |
| 13 | 61 | 0.042535 |
| 14 | 59 | 0.045099 |
| 15 | 57 | 0.040587 |
| 16 | 55 | 0.036279 |
| 17 | 54 | 0.032398 |
| 18 | 52 | 0.028708 |
| 19 | 51 | 0.025173 |
| 20 | 49 | 0.021840 |
| 21 | 48 | 0.018819 |
| 22 | 46 | 0.016089 |
| 23 | 45 | 0.013474 |
| 24 | 43 | 0.011169 |
| 25 | 42 | 0.008880 |
| 26 | 41 | 0.006962 |
| 27 | 39 | 0.005310 |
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
| 46 | 46 | 0.000243 |
| 47 | 46 | 0.000215 |
| 48 | 48 | 0.000154 |
| 49 | 48 | 0.000044 |
| 50 | 49 | 0.000044 |
| 51 | 50 | 0.000042 |
| 52 | 51 | 0.000042 |
| 53 | 52 | 0.000043 |
| 54 | 54 | 0.000042 |
| 55 | 54 | 0.000043 |
| 56 | 55 | 0.000082 |
| 57 | 56 | 0.000082 |
| 58 | 58 | 0.000085 |
| 59 | 58 | 0.000129 |
| 60 | 59 | 0.000131 |
| 61 | 59 | 0.000507 |
| 62 | 61 | 0.000507 |
| 63 | 64 | 0.003861 |
| 64 | 63 | 0.003896 |
| 65 | 88 | 0.004096 |
| 66 | 66 | 0.006738 |
| 67 | 5 | 0.006741 |
| 68 | 73 | 0.006740 |
| 69 | 80 | 0.010861 |
| 70 | 0 | 0.011090 |
| 71 | 71 | 0.011551 |
| 72 | 72 | 0.011937 |
| 73 | 5 | 0.008586 |
| 74 | 94 | 0.009492 |
| 75 | 126 | 0.009584 |
| 76 | 106 | 0.006907 |
| 77 | 76 | 0.007601 |
| 78 | 139 | 0.008470 |
| 79 | 105 | 0.004783 |
| 80 | 78 | 0.005074 |
| 81 | 133 | 0.004671 |
| 82 | 147 | 0.004371 |
| 83 | 114 | 0.004775 |
| 84 | 128 | 0.003991 |
| 85 | 123 | 0.003727 |
| 86 | 100 | 0.003837 |
| 87 | 126 | 0.003143 |
| 88 | 105 | 0.002809 |
| 89 | 90 | 0.002864 |
| 90 | 105 | 0.007362 |
| 91 | 91 | 0.007389 |
| 92 | 147 | 0.007356 |
| 93 | 143 | 0.007146 |
| 94 | 0 | 0.007409 |
| 95 | 147 | 0.007553 |
| 96 | 85 | 0.007802 |
| 97 | 123 | 0.007928 |
| 98 | 147 | 0.007422 |
| 99 | 126 | 0.007001 |
| 100 | 147 | 0.002288 |
| 101 | 123 | 0.001937 |
| 102 | 103 | 0.002320 |
| 103 | 115 | 0.002312 |
| 104 | 147 | 0.002092 |
| 105 | 93 | 0.002178 |
| 106 | 147 | 0.001892 |
| 107 | 139 | 0.001927 |
| 108 | 139 | 0.002243 |
| 109 | 147 | 0.002339 |
| 110 | 123 | 0.002226 |
| 111 | 143 | 0.002308 |
| 112 | 147 | 0.001881 |
| 113 | 147 | 0.002144 |
| 114 | 147 | 0.002031 |
| 115 | 147 | 0.001959 |
| 116 | 115 | 0.001905 |
| 117 | 147 | 0.001848 |
| 118 | 105 | 0.001643 |
| 119 | 147 | 0.001624 |
| 120 | 113 | 0.001732 |
| 121 | 105 | 0.001685 |
| 122 | 149 | 0.001924 |
| 123 | 147 | 0.001610 |
| 124 | 147 | 0.001539 |
| 125 | 149 | 0.001476 |
| 126 | 147 | 0.001983 |
| 127 | 147 | 0.002107 |
| 128 | 132 | 0.002156 |
| 129 | 147 | 0.002021 |
| 130 | 147 | 0.002150 |
| 131 | 98 | 0.002058 |
| 132 | 147 | 0.001866 |
| 133 | 133 | 0.001847 |
| 134 | 147 | 0.002082 |
| 135 | 128 | 0.002162 |
| 136 | 133 | 0.001854 |
| 137 | 147 | 0.002080 |
| 138 | 104 | 0.001985 |
| 139 | 147 | 0.002150 |
| 140 | 147 | 0.002138 |
| 141 | 147 | 0.002517 |
| 142 | 149 | 0.003024 |
| 143 | 107 | 0.003312 |
| 144 | 147 | 0.003082 |
| 145 | 147 | 0.003016 |
| 146 | 91 | 0.005681 |
| 147 | 147 | 0.004103 |
| 148 | 145 | 0.000263 |
| 149 | 147 | 0.001407 |
| 150 | 136 | 0.000709 |

## (3) The ridge against the data

The fitted ridge is the interior maximum of the potential nearest zero, mapped onto the true z. The data range is the 1st to 99th percentile of the half's decoded positions on the same axis. The true ridge is at 0. Visits count the share of decoded positions within 0.1 of the fitted ridge, and of true positions within 0.1 of the true ridge. My reading of the ridge being off, for Aarushi to change: not within 0.25 of the truth, or outside the data range.

| Half | Data range (z) | Fitted ridge (z) | Inside | Error | Decoded visits | True visits | Off |
|---|---|---|---|---|---|---|---|
| 0 | -0.937 to 1.241 | -0.029 | yes | 0.029 | 0.000 | 0.000 | no |
| 1 | -1.130 to 1.274 | -0.009 | yes | 0.009 | 0.000 | 0.000 | no |

## Recovery of two_wells

Each half's latent is mapped onto the true z by the least-squares line from the decoded latent to the true z at the decoded times. The stable points and ridges are the interior minima and maxima of the fitted potential, mapped the same way. The truth has stable points at -1, 1 and a ridge at 0.

| Half | Epoch | Map z = a + b x | R squared | Stable points (z) | Ridges (z) | Within 0.15 | Within 0.25 | Within 0.35 |
|---|---|---|---|---|---|---|---|---|
| 0 | 82 (stop) | -0.029 + 1.452 x | 0.956 | -0.925 | -0.029 | bottoms 1 of 2, ridge 1 of 1, invented 0 | bottoms 1 of 2, ridge 1 of 1, invented 0 | bottoms 1 of 2, ridge 1 of 1, invented 0 |
| 0 | 150 (last) | -0.060 + 1.437 x | 0.929 | -0.921 | -0.023 | bottoms 1 of 2, ridge 1 of 1, invented 0 | bottoms 1 of 2, ridge 1 of 1, invented 0 | bottoms 1 of 2, ridge 1 of 1, invented 0 |
| 1 | 105 (stop) | -0.021 + 1.479 x | 0.935 | -0.908 | -0.009 | bottoms 1 of 2, ridge 1 of 1, invented 0 | bottoms 1 of 2, ridge 1 of 1, invented 0 | bottoms 1 of 2, ridge 1 of 1, invented 0 |
| 1 | 150 (last) | -0.034 + 1.479 x | 0.923 | -0.921, 0.852 | -0.023, 0.963 | bottoms 2 of 2, ridge 1 of 1, invented 1 | bottoms 2 of 2, ridge 1 of 1, invented 1 | bottoms 2 of 2, ridge 1 of 1, invented 1 |

## Noise

NeuralFlow's latent moves as dx = D F(x) dt + sqrt(2 D) dW, and the toy's ball as dz = drift dt + sigma dW with sigma 0.3. Through a half's map z = a + b x, the truth's noise corresponds to D = (sigma / b) squared / 2. NeuralFlow clips D at 0.01 (its settings.MINIMUM_D).

| Half | D at the selected epoch | First epoch at the floor | Truth's equivalent D |
|---|---|---|---|
| 0 | 0.1070 | 8 | 0.0214 |
| 1 | 0.0372 | 8 | 0.0206 |

D's path, after each epoch:

- Half 0: epoch 0 1.0000, epoch 1 0.4309, epoch 2 0.2989, epoch 3 0.2783, epoch 4 0.2522, epoch 5 0.1469, epoch 6 0.2184, epoch 7 0.1857, epoch 8 0.0100, epoch 9 0.0100, epoch 10 0.0100, epoch 20 0.0100, epoch 30 0.0100, epoch 40 0.0100, epoch 50 0.0100, epoch 60 0.0138, epoch 70 0.0261, epoch 80 0.0100, epoch 90 0.0507, epoch 100 0.0587, epoch 110 0.0392, epoch 120 0.0111, epoch 130 0.1329, epoch 140 0.0784, epoch 150 0.0155.
- Half 1: epoch 0 1.0000, epoch 1 0.3882, epoch 2 0.2621, epoch 3 0.2148, epoch 4 0.2333, epoch 5 0.2144, epoch 6 0.1394, epoch 7 0.0381, epoch 8 0.0100, epoch 9 0.0100, epoch 10 0.0100, epoch 20 0.0100, epoch 30 0.0100, epoch 40 0.0100, epoch 50 0.0100, epoch 60 0.0100, epoch 70 0.0201, epoch 80 0.0189, epoch 90 0.0386, epoch 100 0.0189, epoch 110 0.0100, epoch 120 0.0100, epoch 130 0.0100, epoch 140 0.0116, epoch 150 0.0100.

## The cost of freezing C

D-93 keeps each cell's rate at the left edge of the latent (x = -1) at its data-based start. Each cell's fitted rate curve is compared with its true tuning function on the stretch of z the half's trials visit (1st to 99th percentile of the true z at the decoded times). The relative error is the root mean square of the difference divided by the cell's mean true rate there. Which side of a sigmoid lies at the frozen edge depends on the sign of each half's map.

| Group | Half 0 cells | Half 0 relative error, median (quartiles) | Half 1 cells | Half 1 relative error, median (quartiles) |
|---|---|---|---|---|
| sigmoid, low side at frozen edge | 25 | 0.239 (0.155 to 0.349) | 25 | 0.240 (0.130 to 0.383) |
| sigmoid, high side at frozen edge | 13 | 0.240 (0.211 to 0.291) | 13 | 0.205 (0.177 to 0.267) |
| bump | 30 | 0.329 (0.197 to 0.618) | 30 | 0.326 (0.170 to 0.518) |
| flat | 32 | 0.098 (0.045 to 0.180) | 32 | 0.110 (0.068 to 0.160) |

Ratio of the median relative error of sigmoids with their low side at the frozen edge to the median of each comparison group, half 0 then half 1:

- other sigmoids: 1.00, 1.17
- all other tuned cells: 0.90, 0.99

Working criterion for markedly worse, for Aarushi to change: a ratio of 1.5 or more in either half. Not flagged by that criterion.

### Per cell

Relative error, the correlation of the fitted with the true curve (none for flat cells), and the rate at the frozen edge, fitted against true.

| Cell | Shape | Half 0 group | Half 0 error | Half 0 r | Half 0 edge Hz, fitted / true | Half 1 group | Half 1 error | Half 1 r | Half 1 edge Hz, fitted / true |
|---|---|---|---|---|---|---|---|---|---|
| 0 | bump | bump | 0.041 | -0.55 | 79.76 / 69.90 | bump | 0.029 | -0.35 | 78.65 / 69.79 |
| 3 | flat | flat | 0.145 | none | 0.35 / 0.38 | flat | 0.121 | none | 0.40 / 0.38 |
| 8 | sigmoid | sigmoid, high side at frozen edge | 0.188 | 0.96 | 5.21 / 8.74 | sigmoid, high side at frozen edge | 0.144 | 0.98 | 5.26 / 8.74 |
| 9 | flat | flat | 0.393 | none | 0.96 / 1.55 | flat | 0.206 | none | 1.80 / 1.55 |
| 11 | flat | flat | 0.037 | none | 2.19 / 2.25 | flat | 0.057 | none | 2.20 / 2.25 |
| 12 | bump | bump | 0.096 | 0.90 | 8.12 / 6.55 | bump | 0.103 | 0.91 | 7.44 / 6.52 |
| 14 | flat | flat | 0.028 | none | 17.35 / 17.51 | flat | 0.019 | none | 17.47 / 17.51 |
| 19 | flat | flat | 0.633 | none | 1.13 / 0.70 | flat | 0.340 | none | 0.44 / 0.70 |
| 25 | bump | bump | 0.600 | 0.17 | 1.50 / 1.57 | bump | 0.576 | -0.41 | 1.80 / 1.57 |
| 26 | sigmoid | sigmoid, low side at frozen edge | 0.463 | 0.73 | 4.23 / 0.54 | sigmoid, low side at frozen edge | 0.484 | 0.70 | 4.55 / 0.54 |
| 28 | flat | flat | 0.471 | none | 0.30 / 0.21 | flat | 0.115 | none | 0.20 / 0.21 |
| 31 | flat | flat | 0.075 | none | 3.73 / 3.97 | flat | 0.065 | none | 3.76 / 3.97 |
| 48 | sigmoid | sigmoid, high side at frozen edge | 0.335 | 0.87 | 12.74 / 21.27 | sigmoid, high side at frozen edge | 0.374 | 0.86 | 12.19 / 21.27 |
| 57 | bump | bump | 0.204 | 0.75 | 2.93 / 2.34 | bump | 0.071 | 0.94 | 3.12 / 2.34 |
| 58 | sigmoid | sigmoid, low side at frozen edge | 0.088 | 0.12 | 74.55 / 65.08 | sigmoid, low side at frozen edge | 0.037 | 0.55 | 75.66 / 65.03 |
| 59 | sigmoid | sigmoid, high side at frozen edge | 0.291 | 0.97 | 1.30 / 2.88 | sigmoid, high side at frozen edge | 0.213 | 0.98 | 1.36 / 2.88 |
| 60 | bump | bump | 0.784 | 0.58 | 0.67 / 0.46 | bump | 0.688 | 0.62 | 0.81 / 0.46 |
| 65 | bump | bump | 0.192 | 0.89 | 0.50 / 0.35 | bump | 0.381 | 0.27 | 0.53 / 0.35 |
| 70 | flat | flat | 0.063 | none | 2.93 / 2.82 | flat | 0.128 | none | 2.64 / 2.82 |
| 72 | bump | bump | 0.231 | 0.81 | 5.67 / 3.83 | bump | 0.172 | 0.88 | 5.26 / 3.83 |
| 75 | flat | flat | 0.032 | none | 23.84 / 24.36 | flat | 0.034 | none | 24.71 / 24.36 |
| 76 | flat | flat | 0.030 | none | 26.68 / 27.82 | flat | 0.069 | none | 26.31 / 27.82 |
| 91 | flat | flat | 0.045 | none | 1.26 / 1.28 | flat | 0.210 | none | 1.34 / 1.28 |
| 94 | flat | flat | 0.106 | none | 3.30 / 3.04 | flat | 0.066 | none | 2.82 / 3.04 |
| 97 | sigmoid | sigmoid, low side at frozen edge | 0.076 | 0.94 | 4.43 / 3.03 | sigmoid, low side at frozen edge | 0.087 | 0.94 | 4.25 / 3.02 |
| 102 | bump | bump | 0.049 | 0.95 | 69.47 / 59.27 | bump | 0.080 | 0.89 | 67.10 / 59.27 |
| 104 | sigmoid | sigmoid, low side at frozen edge | 0.153 | 0.91 | 53.89 / 35.84 | sigmoid, low side at frozen edge | 0.130 | 0.93 | 54.25 / 35.83 |
| 106 | flat | flat | 0.096 | none | 0.20 / 0.18 | flat | 0.839 | none | 0.31 / 0.18 |
| 107 | bump | bump | 0.191 | 0.97 | 1.52 / 1.69 | bump | 0.165 | 0.98 | 1.50 / 1.64 |
| 108 | sigmoid | sigmoid, low side at frozen edge | 0.349 | 0.74 | 3.56 / 1.20 | sigmoid, low side at frozen edge | 0.411 | 0.75 | 3.10 / 1.20 |
| 111 | flat | flat | 0.083 | none | 2.39 / 2.41 | flat | 0.132 | none | 2.40 / 2.41 |
| 113 | sigmoid | sigmoid, low side at frozen edge | 0.386 | 0.89 | 2.54 / 0.49 | sigmoid, low side at frozen edge | 0.286 | 0.91 | 2.95 / 0.49 |
| 114 | flat | flat | 0.101 | none | 16.41 / 15.50 | flat | 0.113 | none | 14.34 / 15.50 |
| 116 | flat | flat | 0.125 | none | 4.21 / 4.71 | flat | 0.071 | none | 4.40 / 4.71 |
| 121 | sigmoid | sigmoid, low side at frozen edge | 0.167 | 0.78 | 1.78 / 1.07 | sigmoid, low side at frozen edge | 0.120 | 0.88 | 1.76 / 1.07 |
| 122 | sigmoid | sigmoid, high side at frozen edge | 0.237 | 0.90 | 4.93 / 7.70 | sigmoid, high side at frozen edge | 0.178 | 0.95 | 5.04 / 7.70 |
| 130 | flat | flat | 0.249 | none | 0.52 / 0.48 | flat | 0.145 | none | 0.53 / 0.48 |
| 131 | flat | flat | 0.265 | none | 0.09 / 0.12 | flat | 0.866 | none | 0.02 / 0.12 |
| 134 | flat | flat | 0.155 | none | 3.89 / 3.44 | flat | 0.122 | none | 3.50 / 3.44 |
| 137 | flat | flat | 0.171 | none | 3.91 / 4.16 | flat | 0.090 | none | 3.94 / 4.16 |
| 139 | sigmoid | sigmoid, high side at frozen edge | 0.229 | 0.98 | 3.30 / 7.53 | sigmoid, high side at frozen edge | 0.152 | 0.99 | 3.52 / 7.54 |
| 142 | sigmoid | sigmoid, low side at frozen edge | 0.374 | 0.74 | 35.13 / 12.27 | sigmoid, low side at frozen edge | 0.383 | 0.75 | 34.03 / 12.27 |
| 143 | flat | flat | 0.130 | none | 5.54 / 5.30 | flat | 0.073 | none | 4.95 / 5.30 |
| 144 | sigmoid | sigmoid, high side at frozen edge | 0.382 | 0.90 | 0.78 / 1.48 | sigmoid, high side at frozen edge | 0.233 | 0.92 | 0.97 / 1.48 |
| 145 | bump | bump | 0.033 | none | 78.18 / 80.00 | bump | 0.032 | none | 76.91 / 80.00 |
| 146 | sigmoid | sigmoid, high side at frozen edge | 0.211 | 0.95 | 17.15 / 29.56 | sigmoid, high side at frozen edge | 0.205 | 0.95 | 17.62 / 29.56 |
| 148 | sigmoid | sigmoid, low side at frozen edge | 0.335 | 0.83 | 0.89 / 0.42 | sigmoid, low side at frozen edge | 0.331 | 0.91 | 0.84 / 0.42 |
| 152 | bump | bump | 0.195 | 0.98 | 4.82 / 1.56 | bump | 0.178 | 0.98 | 5.04 / 1.56 |
| 155 | sigmoid | sigmoid, low side at frozen edge | 0.456 | 0.96 | 1.35 / 0.43 | sigmoid, low side at frozen edge | 0.462 | 0.92 | 0.95 / 0.43 |
| 157 | flat | flat | 0.046 | none | 2.19 / 2.27 | flat | 0.127 | none | 2.55 / 2.27 |
| 173 | flat | flat | 0.209 | none | 0.78 / 1.01 | flat | 0.060 | none | 0.97 / 1.01 |
| 175 | sigmoid | sigmoid, high side at frozen edge | 0.240 | 0.98 | 1.02 / 2.05 | sigmoid, high side at frozen edge | 0.267 | 0.98 | 1.32 / 2.05 |
| 178 | sigmoid | sigmoid, high side at frozen edge | 0.254 | 0.97 | 0.67 / 1.26 | sigmoid, high side at frozen edge | 0.704 | 0.96 | 0.37 / 1.26 |
| 185 | sigmoid | sigmoid, low side at frozen edge | 0.155 | 0.92 | 23.38 / 15.38 | sigmoid, low side at frozen edge | 0.107 | 0.97 | 23.52 / 15.37 |
| 192 | flat | flat | 0.038 | none | 28.77 / 28.11 | flat | 0.079 | none | 28.95 / 28.11 |
| 193 | flat | flat | 0.074 | none | 5.21 / 5.74 | flat | 0.070 | none | 5.32 / 5.74 |
| 208 | flat | flat | 0.058 | none | 9.12 / 8.73 | flat | 0.053 | none | 8.25 / 8.73 |
| 210 | sigmoid | sigmoid, low side at frozen edge | 0.146 | 0.88 | 0.83 / 0.41 | sigmoid, low side at frozen edge | 0.524 | 0.45 | 0.48 / 0.41 |
| 212 | bump | bump | 0.682 | 0.31 | 0.13 / 0.22 | bump | 0.403 | 0.34 | 0.26 / 0.22 |
| 218 | bump | bump | 0.222 | 0.01 | 5.02 / 5.06 | bump | 0.239 | -0.73 | 6.16 / 5.06 |
| 224 | flat | flat | 0.026 | none | 0.54 / 0.54 | flat | 0.331 | none | 0.70 / 0.54 |
| 226 | bump | bump | 0.185 | 0.95 | 1.54 / 0.97 | bump | 0.170 | 0.94 | 1.43 / 0.97 |
| 229 | bump | bump | 0.876 | 0.45 | 1.48 / 0.65 | bump | 0.798 | 0.58 | 1.69 / 0.65 |
| 231 | flat | flat | 0.042 | none | 4.71 / 4.64 | flat | 0.088 | none | 4.29 / 4.64 |
| 233 | sigmoid | sigmoid, low side at frozen edge | 0.485 | 0.96 | 0.24 / 0.08 | sigmoid, low side at frozen edge | 0.484 | 0.95 | 0.26 / 0.08 |
| 235 | sigmoid | sigmoid, low side at frozen edge | 0.546 | 0.96 | 0.15 / 0.02 | sigmoid, low side at frozen edge | 1.080 | 0.96 | 0.02 / 0.02 |
| 241 | bump | bump | 0.809 | -0.19 | 2.21 / 0.88 | bump | 0.817 | -0.62 | 2.29 / 0.88 |
| 243 | flat | flat | 0.133 | none | 2.76 / 2.60 | flat | 0.106 | none | 2.57 / 2.60 |
| 247 | bump | bump | 0.275 | 0.84 | 0.89 / 0.66 | bump | 0.343 | 0.51 | 0.92 / 0.66 |
| 256 | sigmoid | sigmoid, low side at frozen edge | 0.236 | 0.94 | 1.95 / 1.34 | sigmoid, low side at frozen edge | 0.225 | 0.94 | 2.82 / 1.34 |
| 268 | bump | bump | 0.266 | 0.85 | 2.82 / 1.77 | bump | 0.526 | 0.85 | 3.61 / 1.76 |
| 271 | sigmoid | sigmoid, high side at frozen edge | 0.180 | 0.95 | 1.58 / 2.46 | sigmoid, high side at frozen edge | 0.177 | 0.93 | 1.69 / 2.46 |
| 275 | bump | bump | 0.377 | -0.37 | 3.65 / 3.39 | bump | 0.377 | -0.58 | 3.98 / 3.39 |
| 289 | bump | bump | 0.514 | 0.80 | 1.09 / 0.49 | bump | 0.365 | 0.82 | 0.79 / 0.49 |
| 292 | bump | bump | 0.325 | -0.36 | 7.60 / 7.80 | bump | 0.242 | 0.65 | 8.27 / 7.80 |
| 307 | sigmoid | sigmoid, low side at frozen edge | 0.338 | 0.81 | 0.76 / 0.17 | sigmoid, low side at frozen edge | 0.320 | 0.86 | 0.59 / 0.17 |
| 309 | flat | flat | 0.309 | none | 0.35 / 0.49 | flat | 0.248 | none | 0.59 / 0.49 |
| 315 | bump | bump | 0.624 | 0.95 | 0.07 / 0.16 | bump | 0.131 | 0.94 | 0.15 / 0.15 |
| 320 | sigmoid | sigmoid, low side at frozen edge | 0.189 | 0.85 | 1.37 / 1.03 | sigmoid, low side at frozen edge | 0.101 | 0.98 | 1.17 / 1.03 |
| 323 | bump | bump | 0.839 | 0.63 | 3.30 / 1.25 | bump | 0.874 | 0.50 | 3.39 / 1.25 |
| 325 | sigmoid | sigmoid, low side at frozen edge | 0.239 | 0.84 | 4.65 / 1.74 | sigmoid, low side at frozen edge | 0.243 | 0.84 | 4.58 / 1.74 |
| 326 | bump | bump | 0.779 | 0.43 | 1.56 / 1.40 | bump | 0.780 | 0.30 | 1.76 / 1.40 |
| 330 | sigmoid | sigmoid, low side at frozen edge | 0.272 | 0.99 | 2.91 / 0.85 | sigmoid, low side at frozen edge | 0.240 | 0.96 | 2.93 / 0.85 |
| 335 | sigmoid | sigmoid, low side at frozen edge | 0.074 | 0.99 | 12.29 / 3.39 | sigmoid, low side at frozen edge | 0.120 | 0.98 | 12.43 / 3.38 |
| 338 | sigmoid | sigmoid, low side at frozen edge | 0.132 | 0.97 | 49.70 / 24.16 | sigmoid, low side at frozen edge | 0.145 | 0.96 | 47.94 / 24.16 |
| 340 | sigmoid | sigmoid, low side at frozen edge | 0.201 | 0.90 | 1.65 / 0.88 | sigmoid, low side at frozen edge | 0.193 | 0.86 | 1.65 / 0.88 |
| 348 | bump | bump | 0.257 | 0.82 | 3.02 / 2.64 | bump | 0.221 | 0.80 | 3.50 / 2.64 |
| 349 | sigmoid | sigmoid, high side at frozen edge | 0.080 | 0.96 | 15.59 / 23.08 | sigmoid, high side at frozen edge | 0.177 | 0.89 | 16.17 / 23.10 |
| 351 | bump | bump | 0.333 | 0.74 | 3.65 / 2.90 | bump | 0.310 | 0.75 | 3.87 / 2.87 |
| 353 | flat | flat | 0.048 | none | 23.79 / 24.18 | flat | 0.015 | none | 24.13 / 24.18 |
| 355 | sigmoid | sigmoid, high side at frozen edge | 0.453 | 0.96 | 1.00 / 1.42 | sigmoid, high side at frozen edge | 0.153 | 0.98 | 0.79 / 1.42 |
| 366 | bump | bump | 0.426 | 0.96 | 0.98 / 0.47 | bump | 0.442 | 0.95 | 0.92 / 0.43 |
| 374 | sigmoid | sigmoid, high side at frozen edge | 0.265 | 0.97 | 1.45 / 2.90 | sigmoid, high side at frozen edge | 0.273 | 0.97 | 1.69 / 2.90 |
| 375 | flat | flat | 0.275 | none | 0.26 / 0.34 | flat | 0.541 | none | 0.44 / 0.34 |
| 377 | bump | bump | 0.373 | -0.27 | 1.41 / 1.12 | bump | 0.297 | -0.74 | 1.89 / 1.11 |
| 387 | sigmoid | sigmoid, low side at frozen edge | 0.255 | 0.96 | 2.39 / 1.32 | sigmoid, low side at frozen edge | 0.143 | 0.93 | 2.18 / 1.32 |
| 390 | bump | bump | 0.754 | 0.84 | 0.54 / 0.15 | bump | 0.666 | 0.67 | 0.40 / 0.15 |
| 392 | bump | bump | 0.472 | 0.50 | 15.26 / 11.99 | bump | 0.492 | -0.38 | 15.42 / 11.96 |
| 396 | sigmoid | sigmoid, low side at frozen edge | 0.260 | 0.97 | 1.39 / 0.42 | sigmoid, low side at frozen edge | 0.308 | 0.99 | 1.52 / 0.42 |
| 398 | sigmoid | sigmoid, low side at frozen edge | 0.221 | 0.96 | 8.86 / 2.92 | sigmoid, low side at frozen edge | 0.240 | 0.95 | 8.07 / 2.92 |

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
- Route B supplies the landscape only. D is not identifiable at these sizes with NeuralFlow at commit 508cf7b, which clips D at 0.01 after every gradient step (settings.MINIMUM_D, applied in neuralflow/optimization.py lines 635 to 639), and no option sets that floor. In Route B's timed fit D reached it by epoch 8 in both halves, against about 0.021 for the truth. With the floor lowered to 0.001 at runtime, D fell to that floor at the same epoch (D-97), and over 150 epochs D wandered between 0.010 and 0.133 without settling. Noise and lifetime come from Route A's estimate, which the toy validates (T-T07, D-98).
- NeuralFlow's feature-consistency check gave no usable stopping epoch for two_wells at 100 cells. At 50 epochs it selected epoch 19, just before a transient divergence at epochs 20 to 30. At 150 epochs its mirror check flipped half 1 on p0's two nearly equal peaks (T-T09), and feature complexity fell and then rose again through the run, so models from different stages were compared. Route B therefore takes each half's result by a loss-convergence rule with a cap of 200 epochs, proposed for Charlie's review and not yet fixed, and reports feature consistency as a diagnostic (D-98). On the toy the rule stopped two_wells at 100 cells at epochs 82 and 105.
