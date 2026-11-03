# Curvature in the read sigma's variance against lag, exploratory

Built at commit 452af60 by `scripts/bio/noise_curvature_exploratory.py` under D-182 (#202). Exploratory and not registered. Per session, on undisturbed trials only, the variance of the tuned decode's position change against lag, lags 1 to 8 over the drift trials' last 600 ms as the nuisance tables read it, is refitted as an intercept, a linear and a quadratic term, the quadratic term with a 95% interval over 1,000 resamples of the session's drift trials. A spread of ramps from trial to trial grows as the square of the lag and shows as a quadratic term above zero, while the ball's own noise grows with the lag itself. The decode's smoothing correlates its error across neighbouring bins, which bends the curve the other way, below zero (D-125). The straight line is the registered read sigma (D-123). No landscape is fitted and no silenced trial is read.

| dataset | sessions | quadratic interval excludes zero | above zero | below zero | quadratic share of the variance at lag 8, median (middle half) | sigma, straight line, median | sigma, linear term, median | linear term over straight line, median |
|---|---|---|---|---|---|---|---|---|
| Finkelstein, ALM | 51 | 5 | 3 | 2 | 0.017 (-0.175 to 0.248) | 1.025 | 1.322 | 1.265 |
| Chen, standard task | 59 | 9 | 3 | 6 | -0.001 (-0.195 to 0.153) | 1.166 | 1.328 | 1.162 |
| Inagaki | 21 | 1 | 1 | 0 | 0.061 (-0.304 to 0.110) | 1.865 | 2.011 | 1.342 |

The sigma columns take the sessions where both are defined. Finkelstein, ALM: 31 of 51, the linear term not positive in 19. Chen, standard task: 45 of 59, the linear term not positive in 14. Inagaki: 15 of 21, the linear term not positive in 5. Sessions without a fit: Finkelstein, ALM, 21, Chen, standard task, 0, Inagaki, 33. The straight line's sigma equals the nuisance tables' read sigma on every session compared, 49 on Finkelstein, ALM, 58 on Chen, standard task, 18 on Inagaki, so the same trials and bins are read.

| dataset | session | trials | quadratic | 95% interval | share at lag 8 | sigma, straight line | sigma, linear term |
|---|---|---|---|---|---|---|---|
| Finkelstein, ALM | sub-353936_ses-20170519 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-353936_ses-20170608 | 128 | -0.00139 | -0.00659 to 0.00326 | -0.158 | 0.646 | 0.818 |
| Finkelstein, ALM | sub-353936_ses-20170609 | 100 | 0.00619 | -0.00527 to 0.01648 | 0.221 | 1.104 | 0.325 |
| Finkelstein, ALM | sub-353936_ses-20170610 | 65 | 0.00567 | -0.00544 to 0.01661 | 0.265 | 0.722 | none |
| Finkelstein, ALM | sub-353936_ses-20170611 | 50 | 0.01324 | -0.00346 to 0.02940 | 0.544 | 0.695 | none |
| Finkelstein, ALM | sub-353936_ses-20170612 | 44 | 0.00633 | -0.01040 to 0.02393 | 0.182 | none | none |
| Finkelstein, ALM | sub-353936_ses-20170617 | 57 | -0.01079 | -0.07543 to 0.04331 | -0.113 | 2.144 | 2.557 |
| Finkelstein, ALM | sub-353936_ses-20170618 | 65 | 0.00354 | -0.02477 to 0.03140 | 0.061 | 1.601 | 1.388 |
| Finkelstein, ALM | sub-353936_ses-20170619 | 56 | 0.02162 | -0.04261 to 0.07345 | 0.231 | 1.370 | none |
| Finkelstein, ALM | sub-353938_ses-20170612 | 93 | 0.00225 | -0.00154 to 0.00607 | 0.229 | 0.914 | 0.655 |
| Finkelstein, ALM | sub-353938_ses-20170614 | 33 | -0.00374 | -0.03008 to 0.02199 | -0.121 | 1.354 | 1.583 |
| Finkelstein, ALM | sub-353938_ses-20170615 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-353938_ses-20170616 | 46 | -0.00012 | -0.00950 to 0.00526 | -0.017 | 0.764 | 0.778 |
| Finkelstein, ALM | sub-353938_ses-20170617 | 45 | 0.00272 | -0.00805 to 0.01313 | 0.177 | 0.231 | none |
| Finkelstein, ALM | sub-353938_ses-20170618 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-353938_ses-20170619 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-353938_ses-20170621 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-353938_ses-20170622 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-353938_ses-20170623 | 22 | -0.02158 | -0.06036 to 0.00563 | -1.868 | 0.873 | 2.156 |
| Finkelstein, ALM | sub-353938_ses-20170624 | 56 | -0.00428 | -0.01107 to 0.00153 | -0.574 | 0.726 | 1.139 |
| Finkelstein, ALM | sub-353938_ses-20170625 | 46 | 0.00429 | -0.00054 to 0.00993 | 0.505 | 0.771 | none |
| Finkelstein, ALM | sub-353938_ses-20170626 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-353939_ses-20170112 | 24 | 0.01046 | -0.02437 to 0.03957 | 0.281 | 0.621 | none |
| Finkelstein, ALM | sub-353939_ses-20170113 | 18 | -0.03071 | -0.08027 to 0.00669 | -0.589 | 1.228 | 2.652 |
| Finkelstein, ALM | sub-353939_ses-20170114 | 46 | 0.00017 | -0.00393 to 0.00414 | 0.030 | 0.347 | 0.299 |
| Finkelstein, ALM | sub-353939_ses-20170115 | 14 | 0.00010 | -0.01229 to 0.00953 | 0.012 | 0.376 | 0.352 |
| Finkelstein, ALM | sub-353939_ses-20170116 | 33 | 0.00610 | 0.00005 to 0.01248 | 0.680 | 0.682 | none |
| Finkelstein, ALM | sub-359855_ses-20161220 | 46 | 0.01013 | -0.02154 to 0.04211 | 0.205 | 1.299 | none |
| Finkelstein, ALM | sub-359855_ses-20161221 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-359855_ses-20161222 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-359856_ses-20170218 | 32 | -0.00759 | -0.08235 to 0.05736 | -0.081 | 2.297 | 2.577 |
| Finkelstein, ALM | sub-359856_ses-20170219 | 37 | -0.00402 | -0.00834 to -0.00004 | -0.528 | 0.502 | 0.988 |
| Finkelstein, ALM | sub-359856_ses-20170220 | 39 | 0.00421 | -0.00468 to 0.01275 | 0.347 | 0.560 | none |
| Finkelstein, ALM | sub-359856_ses-20170221 | 15 | 0.00865 | -0.01089 to 0.02873 | 0.325 | 1.239 | none |
| Finkelstein, ALM | sub-359856_ses-20170222 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-359856_ses-20170223 | 13 | -0.00059 | -0.01609 to 0.01372 | -0.057 | 0.333 | 0.467 |
| Finkelstein, ALM | sub-359856_ses-20170224 | 28 | 0.01588 | -0.01860 to 0.04680 | 0.454 | 1.492 | none |
| Finkelstein, ALM | sub-359856_ses-20170227 | 32 | 0.00043 | -0.01361 to 0.01202 | 0.017 | 1.505 | 1.480 |
| Finkelstein, ALM | sub-359856_ses-20170228 | 30 | -0.01774 | -0.04906 to 0.00630 | -0.504 | 1.760 | 2.508 |
| Finkelstein, ALM | sub-359856_ses-20170301 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-359856_ses-20170302 | 17 | 0.00601 | -0.00006 to 0.01220 | 0.496 | 0.987 | none |
| Finkelstein, ALM | sub-359856_ses-20170303 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-365938_ses-20171017 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-365938_ses-20171019 | 26 | 0.03906 | -0.00049 to 0.07998 | 0.694 | 0.842 | none |
| Finkelstein, ALM | sub-365938_ses-20171020 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-365938_ses-20171021 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-365938_ses-20171024 | 72 | -0.04421 | -0.12299 to 0.04054 | -0.246 | 1.720 | 3.304 |
| Finkelstein, ALM | sub-365938_ses-20171025 | 56 | -0.00971 | -0.05647 to 0.03385 | -0.107 | 1.197 | 1.783 |
| Finkelstein, ALM | sub-365938_ses-20171027 | 5 | too few trials | | | | |
| Finkelstein, ALM | sub-365939_ses-20171017 | 43 | 0.01379 | -0.03977 to 0.06404 | 0.187 | 0.541 | none |
| Finkelstein, ALM | sub-365939_ses-20171018 | 66 | -0.00001 | -0.00707 to 0.00709 | -0.000 | 0.732 | 0.732 |
| Finkelstein, ALM | sub-365939_ses-20171019 | 1 | too few trials | | | | |
| Finkelstein, ALM | sub-365939_ses-20171020 | 37 | -0.08518 | -0.14536 to -0.03548 | -0.798 | 3.819 | 5.470 |
| Finkelstein, ALM | sub-365939_ses-20171021 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-365942_ses-20170708 | 31 | -0.01171 | -0.02784 to 0.00716 | -0.720 | none | 1.214 |
| Finkelstein, ALM | sub-365942_ses-20170709 | 39 | 0.00647 | -0.01339 to 0.02755 | 0.210 | 1.103 | 0.231 |
| Finkelstein, ALM | sub-365942_ses-20170710 | 51 | 0.00356 | -0.01136 to 0.01785 | 0.158 | 1.107 | 0.765 |
| Finkelstein, ALM | sub-365942_ses-20170711 | 31 | 0.01681 | 0.00021 to 0.03500 | 0.584 | 0.321 | none |
| Finkelstein, ALM | sub-365942_ses-20170712 | 21 | 0.00403 | -0.00601 to 0.01561 | 0.222 | 0.650 | none |
| Finkelstein, ALM | sub-365942_ses-20170713 | 22 | 0.00954 | -0.00670 to 0.02543 | 0.661 | 0.611 | none |
| Finkelstein, ALM | sub-365942_ses-20170714 | 24 | -0.00516 | -0.02672 to 0.01208 | -0.337 | 0.407 | 1.046 |
| Finkelstein, ALM | sub-365942_ses-20170715 | 31 | -0.00300 | -0.02006 to 0.01079 | -0.166 | 0.687 | 1.006 |
| Finkelstein, ALM | sub-365942_ses-20170717 | 44 | -0.00385 | -0.02410 to 0.01375 | -0.118 | 1.277 | 1.524 |
| Finkelstein, ALM | sub-365942_ses-20170718 | 32 | -0.01884 | -0.04724 to 0.00908 | -0.526 | 0.795 | 2.006 |
| Finkelstein, ALM | sub-365942_ses-20170719 | 29 | -0.00815 | -0.07400 to 0.05505 | -0.145 | 0.530 | 1.322 |
| Finkelstein, ALM | sub-365942_ses-20170720 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-365943_ses-20170708 | 25 | 0.02131 | 0.00840 to 0.03355 | 0.772 | 0.534 | none |
| Finkelstein, ALM | sub-365943_ses-20170711 | 23 | -0.02759 | -0.10067 to 0.04232 | -0.312 | 1.025 | 2.453 |
| Finkelstein, ALM | sub-365943_ses-20170712 | 17 | too few trials | | | | |
| Finkelstein, ALM | sub-365943_ses-20170713 | 0 | too few trials | | | | |
| Finkelstein, ALM | sub-365943_ses-20170719 | 24 | -0.00549 | -0.02852 to 0.01575 | -0.184 | 1.289 | 1.628 |
| Finkelstein, ALM | sub-365943_ses-20170720 | 12 | -0.00642 | -0.02267 to 0.00945 | -0.578 | 0.542 | 1.204 |
| Chen, standard task | BAYLORGC12_2018_04_03 | 166 | 0.00688 | -0.00797 to 0.02186 | 0.142 | none | none |
| Chen, standard task | BAYLORGC12_2018_04_04 | 139 | 0.00434 | -0.00565 to 0.01341 | 0.153 | 1.113 | 0.676 |
| Chen, standard task | BAYLORGC12_2018_04_05 | 136 | 0.00703 | -0.00716 to 0.02129 | 0.162 | 0.125 | none |
| Chen, standard task | BAYLORGC12_2018_04_06 | 184 | -0.00718 | -0.09646 to 0.07776 | -0.028 | 2.617 | 2.853 |
| Chen, standard task | BAYLORGC13_2018_04_23 | 89 | 0.01187 | 0.00037 to 0.02140 | 0.541 | 0.523 | none |
| Chen, standard task | BAYLORGC13_2018_04_25 | 68 | -0.00423 | -0.01867 to 0.00996 | -0.234 | 0.501 | 1.006 |
| Chen, standard task | BAYLORGC15_2018_05_07 | 117 | -0.02211 | -0.09747 to 0.05392 | -0.139 | 2.686 | 3.345 |
| Chen, standard task | BAYLORGC15_2018_05_08 | 125 | -0.00685 | -0.11400 to 0.10910 | -0.022 | 3.910 | 4.065 |
| Chen, standard task | BAYLORGC15_2018_05_09 | 125 | -0.01377 | -0.03323 to 0.00345 | -0.254 | 1.784 | 2.379 |
| Chen, standard task | BAYLORGC15_2018_05_10 | 100 | -0.05802 | -0.19210 to 0.06167 | -0.238 | 3.056 | 4.448 |
| Chen, standard task | BAYLORGC15_2018_05_11 | 182 | -0.00611 | -0.02083 to 0.00762 | -0.161 | 0.796 | 1.316 |
| Chen, standard task | BAYLORGC17_2018_06_08 | 142 | 0.00370 | -0.00684 to 0.01369 | 0.142 | 1.278 | 0.984 |
| Chen, standard task | BAYLORGC17_2018_06_11 | 107 | -0.00717 | -0.03023 to 0.01429 | -0.144 | 1.026 | 1.531 |
| Chen, standard task | BAYLORGC18_2018_05_31 | 114 | -0.01044 | -0.01994 to -0.00243 | -0.623 | 0.762 | 1.568 |
| Chen, standard task | BAYLORGC19_2018_06_20 | 127 | -0.04477 | -0.07584 to -0.01626 | -1.022 | 1.887 | 3.409 |
| Chen, standard task | BAYLORGC19_2018_06_21 | 84 | -0.00529 | -0.02154 to 0.00911 | -0.136 | 1.823 | 2.068 |
| Chen, standard task | BAYLORGC19_2018_06_22 | 158 | -0.05206 | -0.08118 to -0.02336 | -0.693 | 2.520 | 3.965 |
| Chen, standard task | BAYLORGC21_2018_07_18 | 166 | -0.00515 | -0.01974 to 0.00952 | -0.139 | 0.716 | 1.199 |
| Chen, standard task | BAYLORGC21_2018_07_19 | 161 | -0.10537 | -0.19556 to -0.01984 | -0.439 | 2.949 | 5.260 |
| Chen, standard task | BAYLORGC21_2018_07_20 | 177 | 0.01081 | -0.00321 to 0.02687 | 0.210 | 1.609 | 0.802 |
| Chen, standard task | BAYLORGC22_2018_07_25 | 133 | -0.03534 | -0.07851 to 0.00219 | -0.438 | 1.950 | 3.188 |
| Chen, standard task | BAYLORGC22_2018_07_27 | 135 | -0.00933 | -0.04587 to 0.02381 | -0.079 | 2.766 | 3.055 |
| Chen, standard task | BAYLORGC22_2018_07_28 | 153 | 0.01173 | -0.00316 to 0.02465 | 0.290 | 0.985 | none |
| Chen, standard task | BAYLORGC25_2018_09_17 | 169 | 0.01214 | -0.00012 to 0.02484 | 0.312 | 1.050 | none |
| Chen, standard task | BAYLORGC25_2018_09_21 | 99 | -0.00081 | -0.01110 to 0.00976 | -0.037 | 1.125 | 1.188 |
| Chen, standard task | BAYLORGC26_2018_10_24 | 162 | 0.00272 | -0.00767 to 0.01269 | 0.073 | 1.468 | 1.291 |
| Chen, standard task | BAYLORGC26_2018_10_25 | 145 | -0.00917 | -0.02511 to 0.00558 | -0.184 | 2.171 | 2.522 |
| Chen, standard task | BAYLORGC26_2018_10_26 | 141 | 0.00617 | -0.00376 to 0.01584 | 0.186 | 1.695 | 1.328 |
| Chen, standard task | BAYLORGC4_2018_03_20 | 155 | 0.00251 | -0.00413 to 0.00887 | 0.135 | 0.583 | none |
| Chen, standard task | BAYLORGC4_2018_03_21 | 155 | 0.00268 | -0.00079 to 0.00633 | 0.249 | 0.679 | none |
| Chen, standard task | BAYLORGC4_2018_03_22 | 153 | 0.00077 | -0.00841 to 0.00894 | 0.047 | 0.623 | 0.500 |
| Chen, standard task | BAYLORGC4_2018_03_23 | 170 | 0.00098 | -0.00632 to 0.00846 | 0.042 | 1.009 | 0.917 |
| Chen, standard task | BAYLORGC4_2018_03_25 | 160 | 0.00183 | -0.00219 to 0.00612 | 0.130 | 0.611 | 0.210 |
| Chen, standard task | BAYLORGC50_2018_12_06 | 153 | 0.00276 | -0.00454 to 0.01007 | 0.151 | 0.750 | 0.258 |
| Chen, standard task | BAYLORGC50_2018_12_07 | 159 | 0.00078 | -0.00070 to 0.00220 | 0.178 | 0.585 | 0.448 |
| Chen, standard task | BAYLORGC50_2018_12_11 | 268 | -0.01072 | -0.01867 to -0.00297 | -0.428 | 1.310 | 1.910 |
| Chen, standard task | BAYLORGC50_2018_12_13 | 192 | 0.00050 | -0.00187 to 0.00301 | 0.073 | 0.641 | 0.566 |
| Chen, standard task | BAYLORGC72_2019_05_10 | 130 | 0.02446 | -0.08513 to 0.13983 | 0.092 | 2.229 | 0.751 |
| Chen, standard task | BAYLORGC72_2019_05_14 | 198 | 0.00560 | -0.00527 to 0.01635 | 0.153 | 1.055 | 0.324 |
| Chen, standard task | BAYLORGC72_2019_05_15 | 184 | 0.01074 | 0.00267 to 0.01866 | 0.329 | 0.846 | none |
| Chen, standard task | BAYLORGC75_2019_06_08 | 127 | 0.00389 | -0.00326 to 0.01031 | 0.230 | 0.728 | none |
| Chen, standard task | BAYLORGC75_2019_06_09 | 112 | -0.01017 | -0.02468 to 0.00204 | -0.322 | 1.100 | 1.744 |
| Chen, standard task | BAYLORGC75_2019_06_10 | 123 | -0.00747 | -0.04846 to 0.02907 | -0.068 | 1.650 | 2.017 |
| Chen, standard task | BAYLORGC86_2019_07_25 | 128 | 0.00293 | -0.00124 to 0.00677 | 0.257 | 0.547 | none |
| Chen, standard task | BAYLORGC86_2019_07_26 | 93 | -0.00339 | -0.00903 to 0.00241 | -0.223 | 0.812 | 1.126 |
| Chen, standard task | BAYLORGC86_2019_07_27 | 84 | -0.00271 | -0.01374 to 0.00826 | -0.138 | 0.743 | 1.019 |
| Chen, standard task | BAYLORGC86_2019_07_31 | 147 | 0.00168 | -0.00304 to 0.00630 | 0.147 | 0.593 | 0.221 |
| Chen, standard task | BAYLORGC86_2019_08_01 | 145 | 0.00276 | -0.00138 to 0.00682 | 0.263 | 0.641 | none |
| Chen, standard task | BAYLORGC87_2019_09_09 | 123 | 0.00810 | 0.00045 to 0.01616 | 0.382 | 0.913 | none |
| Chen, standard task | BAYLORGC87_2019_09_10 | 211 | -0.00002 | -0.00703 to 0.00650 | -0.001 | 0.537 | 0.540 |
| Chen, standard task | BAYLORGC87_2019_09_12 | 178 | -0.01060 | -0.02135 to -0.00214 | -0.486 | 1.166 | 1.807 |
| Chen, standard task | BAYLORGC87_2019_09_13 | 172 | -0.00395 | -0.01101 to 0.00152 | -0.245 | 1.277 | 1.531 |
| Chen, standard task | BAYLORGC93_2019_11_27 | 161 | -0.00127 | -0.00861 to 0.00639 | -0.052 | 0.660 | 0.815 |
| Chen, standard task | BAYLORGC93_2019_11_28 | 133 | -0.00686 | -0.01796 to 0.00292 | -0.342 | 1.053 | 1.530 |
| Chen, standard task | BAYLORGC93_2019_11_29 | 193 | 0.00938 | -0.01134 to 0.02877 | 0.103 | 2.608 | 2.261 |
| Chen, standard task | BAYLORGC93_2019_12_02 | 96 | -0.00587 | -0.01956 to 0.00530 | -0.207 | 1.456 | 1.782 |
| Chen, standard task | BAYLORGC95_2019_12_13 | 74 | 0.00218 | -0.00612 to 0.01073 | 0.128 | 0.548 | none |
| Chen, standard task | BAYLORGC95_2019_12_16 | 46 | 0.00555 | -0.00398 to 0.01529 | 0.369 | 0.859 | none |
| Chen, standard task | BAYLORGC95_2019_12_19 | 57 | -0.00008 | -0.00364 to 0.00285 | -0.016 | 0.575 | 0.587 |
| Inagaki | HI102_082216 | 0 | too few trials | | | | |
| Inagaki | HI102_082316 | 0 | too few trials | | | | |
| Inagaki | HI102_082416 | 0 | too few trials | | | | |
| Inagaki | HI107_083016 | 0 | too few trials | | | | |
| Inagaki | HI107_083116 | 0 | too few trials | | | | |
| Inagaki | HI124_020617 | 0 | too few trials | | | | |
| Inagaki | HI124_020717 | 0 | too few trials | | | | |
| Inagaki | HI124_020817 | 0 | too few trials | | | | |
| Inagaki | HI124_020917 | 0 | too few trials | | | | |
| Inagaki | HI125_022817 | 0 | too few trials | | | | |
| Inagaki | HI125_030117 | 0 | too few trials | | | | |
| Inagaki | HI125_030217 | 0 | too few trials | | | | |
| Inagaki | HI125_030317 | 0 | too few trials | | | | |
| Inagaki | HI126_032117 | 0 | too few trials | | | | |
| Inagaki | HI127_031317 | 0 | too few trials | | | | |
| Inagaki | HI127_031417 | 0 | too few trials | | | | |
| Inagaki | HI127_031517 | 0 | too few trials | | | | |
| Inagaki | HI127_031617 | 0 | too few trials | | | | |
| Inagaki | HI129_040417 | 154 | 0.00723 | -0.01955 to 0.03302 | 0.090 | 2.312 | 2.011 |
| Inagaki | HI129_040517 | 171 | 0.00164 | -0.00552 to 0.00844 | 0.095 | 0.804 | 0.592 |
| Inagaki | HI129_040617 | 132 | 0.00177 | -0.00489 to 0.00787 | 0.106 | 0.672 | 0.364 |
| Inagaki | HI129_040717 | 125 | -0.00780 | -0.03505 to 0.01634 | -0.121 | 1.137 | 1.642 |
| Inagaki | HI130_050817 | 152 | 0.00745 | 0.00133 to 0.01319 | 0.384 | 0.866 | none |
| Inagaki | HI130_050917 | 0 | too few trials | | | | |
| Inagaki | HI130_051217 | 0 | too few trials | | | | |
| Inagaki | HI134_062017 | 0 | too few trials | | | | |
| Inagaki | HI134_062117 | 0 | too few trials | | | | |
| Inagaki | HI134_062217 | 0 | too few trials | | | | |
| Inagaki | HI134_062317 | 0 | too few trials | | | | |
| Inagaki | HI134_062417 | 0 | too few trials | | | | |
| Inagaki | HI147_051518 | 46 | 0.02301 | -0.09723 to 0.15215 | 0.104 | 2.100 | 0.520 |
| Inagaki | HI147_051618 | 51 | -0.03616 | -0.10174 to 0.03340 | -0.304 | 1.865 | 3.160 |
| Inagaki | HI147_051718 | 17 | 0.28261 | -0.05076 to 0.59658 | 0.784 | 4.899 | none |
| Inagaki | HI147_051818 | 54 | -0.04850 | -0.13854 to 0.04446 | -0.265 | 3.299 | 4.429 |
| Inagaki | HI147_051918 | 46 | -0.04313 | -0.12275 to 0.03302 | -0.378 | 1.322 | 3.084 |
| Inagaki | HI147_052018 | 0 | too few trials | | | | |
| Inagaki | HI147_052118 | 40 | -0.07214 | -0.30985 to 0.16183 | -0.292 | 3.567 | 5.071 |
| Inagaki | HI148_051718 | 28 | -0.00734 | -0.10143 to 0.08169 | -0.059 | 2.879 | 3.100 |
| Inagaki | HI149_050818 | 50 | 0.00748 | -0.05925 to 0.07254 | 0.061 | 1.445 | 0.861 |
| Inagaki | HI151_061518 | 53 | -0.04834 | -0.12386 to 0.02281 | -0.305 | 1.977 | 3.551 |
| Inagaki | HI151_061618 | 56 | -0.03391 | -0.08083 to 0.01080 | -0.460 | 2.390 | 3.437 |
| Inagaki | HI151_061718 | 0 | too few trials | | | | |
| Inagaki | HI151_061818 | 65 | -0.00547 | -0.01777 to 0.00540 | -0.313 | none | 0.707 |
| Inagaki | HI151_061918 | 61 | 0.01296 | -0.02435 to 0.04638 | 0.222 | none | none |
| Inagaki | HI151_062018 | 0 | too few trials | | | | |
| Inagaki | HI152_060218 | 0 | too few trials | | | | |
| Inagaki | HI152_060318 | 73 | 0.00334 | -0.00287 to 0.00931 | 0.435 | 0.513 | none |
| Inagaki | HI152_060418 | 0 | too few trials | | | | |
| Inagaki | HI152_060518 | 60 | 0.00209 | -0.00841 to 0.01134 | 0.110 | 0.776 | 0.476 |
| Inagaki | HI152_060618 | 0 | too few trials | | | | |
| Inagaki | HI152_060718 | 60 | 0.00519 | -0.00324 to 0.01353 | 0.429 | none | none |
| Inagaki | HI152_060818 | 64 | -0.00855 | -0.02757 to 0.00519 | -0.628 | 0.710 | 1.430 |
| Inagaki | HI152_060918 | 0 | too few trials | | | | |
| Inagaki | MI7_101616 | 0 | too few trials | | | | |

## Closed as found (D-183)

D-182 closes as found. The quadratic term does not go ahead and the registered estimator is unchanged. No ramp-sign curvature shows on real data beyond chance: the sessions whose interval lies above zero are 3 of 51 on Finkelstein, ALM, against 1.3 by chance and a tail of 0.14, 3 of 59 on Chen, standard task, against 1.5 by chance and a tail of 0.18, 1 of 21 on Inagaki, against 0.5 by chance and a tail of 0.41. And the diagnostic is weak through a decode: on the Finkelstein toy twins at h 1 static a spread of ramps of stated size shows above zero in 30 of 49 twins on the positions before the decode and in 5 of 49 after it (`reports/toy/toy_finkelstein_decompose.md`). So the null here is weak.
