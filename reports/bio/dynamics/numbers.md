# The wait-period dynamics, every number (D-399 items b and c)

Written by `scripts/bio/dynamics_render.py` from `planted.json`, `fit_mouse.json.gz` and
`fit_fly.json.gz` beside it. Item b's clock 5594.5 s.

## Item b, the mouse twins

Base: 200 trials, 60 units, a push of 0.5 of the gap and a removal of 0.5. Each row is 1,000 twins.
The truth is two stable points at -1 and +1 with slope -2 per second, one at 0 with slope -1 per
second, or none on the flat floor. Found counts are fit halves finding 0, 1, 2, and 3 or more stable
points. The width error is the mean basin width over the gap less 0.5. The switch column counts
twins whose push is told from noise.

### Truth: two

| varied | trials | units | push | removal | right count, fit half | right count, both halves | found 0, 1, 2, 3+ | slope error, per second | width error | switch told |
|---|---|---|---|---|---|---|---|---|---|---|
| trials | 50 | 60 | 0.5 | 0.5 | 358 (32.8% to 38.9%) | 170 (14.7% to 19.5%) | 25, 614, 358, 3 | -14.33 (-30.78 to -2.63) | 0.00 (-0.00 to 0.00) | 987 (97.8% to 99.3%) |
| trials | 100 | 60 | 0.5 | 0.5 | 500 (46.9% to 53.1%) | 346 (31.7% to 37.6%) | 0, 498, 500, 2 | -11.30 (-19.51 to -1.47) | 0.00 (-0.00 to 0.00) | 1000 (99.6% to 100.0%) |
| base | 200 | 60 | 0.5 | 0.5 | 459 (42.8% to 49.0%) | 356 (32.6% to 38.7%) | 0, 540, 459, 1 | -11.23 (-18.21 to -2.74) | 0.00 (-0.00 to 0.00) | 1000 (99.6% to 100.0%) |
| trials | 400 | 60 | 0.5 | 0.5 | 539 (50.8% to 57.0%) | 458 (42.7% to 48.9%) | 0, 461, 539, 0 | -11.29 (-17.04 to -3.40) | 0.00 (-0.00 to 0.00) | 1000 (99.6% to 100.0%) |
| trials | 800 | 60 | 0.5 | 0.5 | 589 (55.8% to 62.0%) | 514 (48.3% to 54.5%) | 0, 411, 589, 0 | -11.63 (-16.41 to -4.07) | 0.00 (-0.00 to 0.00) | 1000 (99.6% to 100.0%) |
| units | 200 | 10 | 0.5 | 0.5 | 37 (2.6% to 5.1%) | 13 (0.7% to 2.2%) | 0, 958, 37, 5 | -15.05 (-141.02 to -4.16) | 0.00 (-0.00 to 0.00) | 1000 (99.6% to 100.0%) |
| units | 200 | 20 | 0.5 | 0.5 | 63 (4.9% to 8.0%) | 28 (1.9% to 4.0%) | 0, 933, 63, 4 | -11.41 (-44.28 to -2.45) | 0.00 (-0.00 to 0.00) | 1000 (99.6% to 100.0%) |
| units | 200 | 40 | 0.5 | 0.5 | 213 (18.8% to 24.0%) | 139 (11.8% to 16.2%) | 0, 787, 213, 0 | -9.81 (-16.45 to -2.89) | 0.00 (-0.00 to 0.00) | 1000 (99.6% to 100.0%) |
| units | 200 | 80 | 0.5 | 0.5 | 713 (68.4% to 74.1%) | 628 (59.7% to 65.8%) | 0, 287, 713, 0 | -11.60 (-18.21 to -4.08) | 0.00 (-0.00 to 0.00) | 1000 (99.6% to 100.0%) |
| units | 200 | 160 | 0.5 | 0.5 | 992 (98.4% to 99.7%) | 984 (97.4% to 99.1%) | 0, 7, 992, 1 | -13.61 (-18.60 to -7.33) | 0.00 (-0.00 to 0.00) | 1000 (99.6% to 100.0%) |
| push, removal | 200 | 60 | 0.0 | 0.0 | 806 (78.0% to 83.0%) | 736 (70.8% to 76.3%) | 0, 194, 806, 0 | -17.69 (-22.78 to -4.50) | 0.00 (-0.00 to 0.00) | 0 (0.0% to 0.4%) |
| push, removal | 200 | 60 | 0.1 | 0.0 | 807 (78.1% to 83.1%) | 749 (72.1% to 77.6%) | 0, 193, 807, 0 | -17.50 (-22.10 to -6.58) | 0.00 (-0.00 to 0.00) | 2 (0.0% to 0.7%) |
| push, removal | 200 | 60 | 0.2 | 0.0 | 757 (72.9% to 78.3%) | 703 (67.4% to 73.1%) | 0, 243, 757, 0 | -17.07 (-21.72 to -5.64) | 0.00 (-0.00 to 0.00) | 100 (8.2% to 12.0%) |
| push, removal | 200 | 60 | 0.3 | 0.0 | 687 (65.7% to 71.6%) | 608 (57.7% to 63.8%) | 0, 313, 687, 0 | -15.07 (-20.52 to -4.95) | 0.00 (-0.00 to 0.00) | 778 (75.1% to 80.3%) |
| removal | 200 | 60 | 0.5 | 0.0 | 515 (48.4% to 54.6%) | 401 (37.0% to 43.2%) | 0, 484, 515, 1 | -12.03 (-19.08 to -3.25) | 0.00 (-0.00 to 0.00) | 1000 (99.6% to 100.0%) |
| push, removal | 200 | 60 | 0.75 | 0.0 | 763 (73.5% to 78.9%) | 695 (66.5% to 72.3%) | 0, 237, 763, 0 | -16.38 (-21.67 to -5.17) | 0.00 (-0.00 to 0.00) | 1000 (99.6% to 100.0%) |
| push, removal | 200 | 60 | 0.0 | 0.25 | 802 (77.6% to 82.6%) | 733 (70.4% to 76.0%) | 0, 197, 802, 1 | -17.34 (-22.74 to -6.18) | 0.00 (-0.00 to 0.00) | 0 (0.0% to 0.4%) |
| push | 200 | 60 | 0.0 | 0.5 | 783 (75.6% to 80.8%) | 728 (69.9% to 75.5%) | 0, 217, 783, 0 | -16.95 (-21.95 to -4.75) | 0.00 (-0.00 to 0.00) | 0 (0.0% to 0.4%) |
| push, removal | 200 | 60 | 0.0 | 0.75 | 668 (63.8% to 69.7%) | 588 (55.7% to 61.9%) | 0, 332, 668, 0 | -14.73 (-19.92 to -4.61) | 0.00 (-0.00 to 0.00) | 0 (0.0% to 0.4%) |
| push, removal | 200 | 60 | 0.0 | 0.99 | 517 (48.6% to 54.8%) | 415 (38.4% to 44.6%) | 0, 482, 517, 1 | -11.81 (-19.03 to -3.10) | 0.00 (-0.00 to 0.00) | 0 (0.0% to 0.4%) |

### Truth: one

| varied | trials | units | push | removal | right count, fit half | right count, both halves | found 0, 1, 2, 3+ | slope error, per second | width error | switch told |
|---|---|---|---|---|---|---|---|---|---|---|
| trials | 50 | 60 | 0.5 | 0.5 | 974 (96.2% to 98.3%) | 947 (93.1% to 96.0%) | 6, 974, 20, 0 | -13.32 (-26.00 to -3.69) | none | 957 (94.3% to 96.9%) |
| trials | 100 | 60 | 0.5 | 0.5 | 992 (98.4% to 99.7%) | 982 (97.2% to 98.9%) | 0, 992, 8, 0 | -10.55 (-19.33 to -2.06) | none | 1000 (99.6% to 100.0%) |
| base | 200 | 60 | 0.5 | 0.5 | 996 (99.0% to 99.9%) | 994 (98.7% to 99.8%) | 0, 996, 4, 0 | -9.31 (-17.13 to -2.47) | none | 1000 (99.6% to 100.0%) |
| trials | 400 | 60 | 0.5 | 0.5 | 997 (99.1% to 99.9%) | 993 (98.6% to 99.7%) | 0, 997, 3, 0 | -8.76 (-15.67 to -2.56) | none | 1000 (99.6% to 100.0%) |
| trials | 800 | 60 | 0.5 | 0.5 | 995 (98.8% to 99.8%) | 992 (98.4% to 99.7%) | 0, 995, 5, 0 | -8.53 (-14.39 to -2.65) | none | 1000 (99.6% to 100.0%) |
| units | 200 | 10 | 0.5 | 0.5 | 998 (99.3% to 100.0%) | 996 (99.0% to 99.9%) | 0, 998, 2, 0 | -16.62 (-22.75 to -8.29) | none | 1000 (99.6% to 100.0%) |
| units | 200 | 20 | 0.5 | 0.5 | 998 (99.3% to 100.0%) | 996 (99.0% to 99.9%) | 0, 998, 2, 0 | -14.81 (-20.67 to -6.19) | none | 1000 (99.6% to 100.0%) |
| units | 200 | 40 | 0.5 | 0.5 | 999 (99.4% to 100.0%) | 999 (99.4% to 100.0%) | 0, 999, 1, 0 | -11.37 (-18.28 to -3.73) | none | 1000 (99.6% to 100.0%) |
| units | 200 | 80 | 0.5 | 0.5 | 990 (98.2% to 99.5%) | 982 (97.2% to 98.9%) | 0, 990, 10, 0 | -7.79 (-15.74 to -1.98) | none | 1000 (99.6% to 100.0%) |
| units | 200 | 160 | 0.5 | 0.5 | 943 (92.7% to 95.7%) | 895 (87.4% to 91.3%) | 0, 943, 57, 0 | -4.83 (-12.33 to -0.44) | none | 1000 (99.6% to 100.0%) |
| push, removal | 200 | 60 | 0.0 | 0.0 | 991 (98.3% to 99.6%) | 984 (97.4% to 99.1%) | 0, 991, 9, 0 | -8.79 (-15.87 to -2.53) | none | 0 (0.0% to 0.4%) |
| push, removal | 200 | 60 | 0.1 | 0.0 | 1000 (99.6% to 100.0%) | 999 (99.4% to 100.0%) | 0, 1000, 0, 0 | -10.39 (-17.12 to -3.36) | none | 449 (41.8% to 48.0%) |
| push, removal | 200 | 60 | 0.2 | 0.0 | 997 (99.1% to 99.9%) | 994 (98.7% to 99.8%) | 0, 997, 3, 0 | -10.12 (-17.08 to -3.44) | none | 961 (94.7% to 97.2%) |
| push, removal | 200 | 60 | 0.3 | 0.0 | 997 (99.1% to 99.9%) | 992 (98.4% to 99.7%) | 0, 997, 3, 0 | -9.23 (-16.87 to -2.36) | none | 998 (99.3% to 100.0%) |
| removal | 200 | 60 | 0.5 | 0.0 | 983 (97.3% to 99.0%) | 971 (95.9% to 98.0%) | 0, 983, 17, 0 | -8.07 (-15.84 to -1.87) | none | 1000 (99.6% to 100.0%) |
| push, removal | 200 | 60 | 0.75 | 0.0 | 967 (95.4% to 97.7%) | 935 (91.8% to 94.9%) | 0, 967, 33, 0 | -7.49 (-15.51 to -1.39) | none | 1000 (99.6% to 100.0%) |
| push, removal | 200 | 60 | 0.0 | 0.25 | 997 (99.1% to 99.9%) | 995 (98.8% to 99.8%) | 0, 997, 3, 0 | -9.90 (-17.07 to -3.22) | none | 0 (0.0% to 0.4%) |
| push | 200 | 60 | 0.0 | 0.5 | 999 (99.4% to 100.0%) | 998 (99.3% to 100.0%) | 0, 999, 1, 0 | -10.05 (-17.29 to -3.28) | none | 0 (0.0% to 0.4%) |
| push, removal | 200 | 60 | 0.0 | 0.75 | 1000 (99.6% to 100.0%) | 999 (99.4% to 100.0%) | 0, 1000, 0, 0 | -10.19 (-17.50 to -3.61) | none | 0 (0.0% to 0.4%) |
| push, removal | 200 | 60 | 0.0 | 0.99 | 997 (99.1% to 99.9%) | 996 (99.0% to 99.9%) | 0, 997, 3, 0 | -10.56 (-17.22 to -4.03) | none | 0 (0.0% to 0.4%) |

### Truth: flat

| varied | trials | units | push | removal | right count, fit half | right count, both halves | found 0, 1, 2, 3+ | slope error, per second | width error | switch told |
|---|---|---|---|---|---|---|---|---|---|---|
| trials | 50 | 60 | 0.5 | 0.5 | 29 (2.0% to 4.1%) | 1 (0.0% to 0.6%) | 29, 754, 214, 3 | none | none | 998 (99.3% to 100.0%) |
| trials | 100 | 60 | 0.5 | 0.5 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 745, 254, 1 | none | none | 1000 (99.6% to 100.0%) |
| base | 200 | 60 | 0.5 | 0.5 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 773, 226, 1 | none | none | 1000 (99.6% to 100.0%) |
| trials | 400 | 60 | 0.5 | 0.5 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 769, 230, 1 | none | none | 1000 (99.6% to 100.0%) |
| trials | 800 | 60 | 0.5 | 0.5 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 710, 290, 0 | none | none | 1000 (99.6% to 100.0%) |
| units | 200 | 10 | 0.5 | 0.5 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 983, 16, 1 | none | none | 1000 (99.6% to 100.0%) |
| units | 200 | 20 | 0.5 | 0.5 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 968, 30, 2 | none | none | 1000 (99.6% to 100.0%) |
| units | 200 | 40 | 0.5 | 0.5 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 916, 84, 0 | none | none | 1000 (99.6% to 100.0%) |
| units | 200 | 80 | 0.5 | 0.5 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 627, 371, 2 | none | none | 1000 (99.6% to 100.0%) |
| units | 200 | 160 | 0.5 | 0.5 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 118, 877, 5 | none | none | 1000 (99.6% to 100.0%) |
| push, removal | 200 | 60 | 0.0 | 0.0 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 330, 669, 1 | none | none | 0 (0.0% to 0.4%) |
| push, removal | 200 | 60 | 0.1 | 0.0 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 369, 631, 0 | none | none | 280 (25.2% to 30.9%) |
| push, removal | 200 | 60 | 0.2 | 0.0 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 485, 515, 0 | none | none | 848 (82.4% to 87.0%) |
| push, removal | 200 | 60 | 0.3 | 0.0 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 547, 452, 1 | none | none | 998 (99.3% to 100.0%) |
| removal | 200 | 60 | 0.5 | 0.0 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 623, 377, 0 | none | none | 1000 (99.6% to 100.0%) |
| push, removal | 200 | 60 | 0.75 | 0.0 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 330, 670, 0 | none | none | 1000 (99.6% to 100.0%) |
| push, removal | 200 | 60 | 0.0 | 0.25 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 357, 643, 0 | none | none | 0 (0.0% to 0.4%) |
| push | 200 | 60 | 0.0 | 0.5 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 510, 490, 0 | none | none | 0 (0.0% to 0.4%) |
| push, removal | 200 | 60 | 0.0 | 0.75 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 619, 381, 0 | none | none | 0 (0.0% to 0.4%) |
| push, removal | 200 | 60 | 0.0 | 0.99 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0, 684, 316, 0 | none | none | 0 (0.0% to 0.4%) |

## Item b, the push told from noise, state only

Twins told of 1,000, a one-sided Fisher test at 5% of the pushed trials' switches against the
undisturbed trials'. The smallest push is the first whose share reaches 80%. The false alarm is the
share at push 0.

| truth | trials | push 0.0 | push 0.05 | push 0.1 | push 0.15 | push 0.2 | push 0.3 | push 0.5 | push 0.75 | smallest push at 80% | false alarm |
|---|---|---|---|---|---|---|---|---|---|---|---|
| two | 50 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 6 (0.2% to 1.3%) | 69 (5.4% to 8.7%) | 988 (97.9% to 99.4%) | 1000 (99.6% to 100.0%) | 0.5 | 0 (0.0% to 0.4%) |
| two | 100 | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 0 (0.0% to 0.4%) | 3 (0.1% to 0.9%) | 12 (0.6% to 2.1%) | 297 (26.9% to 32.6%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 0.5 | 0 (0.0% to 0.4%) |
| two | 200 | 0 (0.0% to 0.4%) | 3 (0.1% to 0.9%) | 5 (0.2% to 1.2%) | 18 (1.1% to 2.8%) | 103 (8.5% to 12.4%) | 768 (74.1% to 79.4%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 0.5 | 0 (0.0% to 0.4%) |
| two | 400 | 0 (0.0% to 0.4%) | 4 (0.1% to 1.0%) | 16 (0.9% to 2.6%) | 115 (9.6% to 13.6%) | 365 (33.5% to 39.6%) | 990 (98.2% to 99.5%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 0.3 | 0 (0.0% to 0.4%) |
| two | 800 | 0 (0.0% to 0.4%) | 16 (0.9% to 2.6%) | 80 (6.4% to 9.9%) | 283 (25.5% to 31.2%) | 691 (66.1% to 72.0%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 0.3 | 0 (0.0% to 0.4%) |
| one | 50 | 0 (0.0% to 0.4%) | 67 (5.2% to 8.4%) | 149 (12.7% to 17.3%) | 271 (24.4% to 30.0%) | 441 (41.0% to 47.2%) | 719 (69.0% to 74.7%) | 987 (97.8% to 99.3%) | 1000 (99.6% to 100.0%) | 0.5 | 0 (0.0% to 0.4%) |
| one | 100 | 0 (0.0% to 0.4%) | 92 (7.5% to 11.2%) | 227 (20.1% to 25.4%) | 470 (43.9% to 50.1%) | 661 (63.1% to 69.0%) | 952 (93.7% to 96.4%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 0.3 | 0 (0.0% to 0.4%) |
| one | 200 | 0 (0.0% to 0.4%) | 172 (14.9% to 19.7%) | 469 (43.8% to 50.0%) | 803 (77.7% to 82.7%) | 935 (91.8% to 94.9%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 0.15 | 0 (0.0% to 0.4%) |
| one | 400 | 0 (0.0% to 0.4%) | 287 (25.9% to 31.6%) | 761 (73.3% to 78.7%) | 972 (96.0% to 98.1%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 0.15 | 0 (0.0% to 0.4%) |
| one | 800 | 0 (0.0% to 0.4%) | 479 (44.8% to 51.0%) | 959 (94.5% to 97.0%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 0.1 | 0 (0.0% to 0.4%) |
| flat | 50 | 0 (0.0% to 0.4%) | 8 (0.3% to 1.6%) | 42 (3.0% to 5.6%) | 103 (8.5% to 12.4%) | 229 (20.3% to 25.6%) | 667 (63.7% to 69.6%) | 999 (99.4% to 100.0%) | 1000 (99.6% to 100.0%) | 0.5 | 0 (0.0% to 0.4%) |
| flat | 100 | 0 (0.0% to 0.4%) | 34 (2.4% to 4.7%) | 132 (11.2% to 15.5%) | 294 (26.6% to 32.3%) | 508 (47.7% to 53.9%) | 923 (90.5% to 93.9%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 0.3 | 0 (0.0% to 0.4%) |
| flat | 200 | 0 (0.0% to 0.4%) | 98 (8.0% to 11.8%) | 294 (26.6% to 32.3%) | 596 (56.5% to 62.7%) | 878 (85.6% to 89.8%) | 997 (99.1% to 99.9%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 0.2 | 0 (0.0% to 0.4%) |
| flat | 400 | 0 (0.0% to 0.4%) | 130 (11.0% to 15.2%) | 480 (44.9% to 51.1%) | 856 (83.3% to 87.7%) | 993 (98.6% to 99.7%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 0.15 | 0 (0.0% to 0.4%) |
| flat | 800 | 0 (0.0% to 0.4%) | 281 (25.3% to 31.0%) | 761 (73.3% to 78.7%) | 991 (98.3% to 99.6%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 1000 (99.6% to 100.0%) | 0.15 | 0 (0.0% to 0.4%) |

## Item b, the fly twins

Base: 16 stretches of 100 frames at 5 Hz and a push of 0.3 of the gap. Each row is 1,000 twins. The
truth is two stable points at 0 and 180 degrees, one at 0, or none, with slope -0.5 per second at
each stable point. The width error is the mean basin width over the gap less the truth, 0.5 for two
and 1.0 for one. Failed twins had too few bins.

| truth | stretches | push | failed | right count, fit half | right count, both halves | found 0, 1, 2, 3+ | slope error, per second | width error | switch told |
|---|---|---|---|---|---|---|---|---|---|
| two | 4 | 0.3 | 977 | 1 (0.0% to 0.6%) | 0 (0.0% to 0.4%) | 4, 18, 1, 0 | -2.50 (-2.50 to -2.50) | -0.00 (-0.00 to -0.00) | 0 (0.0% to 0.4%) |
| two | 8 | 0.3 | 26 | 306 (27.8% to 33.6%) | 98 (8.0% to 11.8%) | 29, 618, 306, 21 | -1.88 (-3.57 to -0.42) | -0.01 (-0.17 to 0.00) | 5 (0.2% to 1.2%) |
| two | 16 | 0.0 | 0 | 759 (73.1% to 78.5%) | 607 (57.6% to 63.7%) | 2, 171, 759, 68 | -2.37 (-3.67 to -0.97) | -0.01 (-0.10 to 0.00) | 0 (0.0% to 0.4%) |
| two | 16 | 0.1 | 0 | 780 (75.3% to 80.5%) | 603 (57.2% to 63.3%) | 2, 129, 780, 89 | -2.37 (-3.71 to -0.94) | -0.00 (-0.10 to 0.00) | 0 (0.0% to 0.4%) |
| two | 16 | 0.2 | 0 | 783 (75.6% to 80.8%) | 601 (57.0% to 63.2%) | 6, 148, 783, 63 | -2.30 (-3.63 to -0.91) | -0.01 (-0.09 to 0.00) | 2 (0.0% to 0.7%) |
| two | 16 | 0.3 | 0 | 775 (74.8% to 80.1%) | 577 (54.6% to 60.8%) | 2, 161, 775, 62 | -2.21 (-3.56 to -0.72) | -0.01 (-0.10 to 0.00) | 22 (1.4% to 3.3%) |
| two | 16 | 0.5 | 0 | 752 (72.4% to 77.8%) | 568 (53.7% to 59.9%) | 2, 170, 752, 76 | -2.19 (-3.45 to -0.65) | -0.00 (-0.09 to 0.00) | 351 (32.1% to 38.1%) |
| two | 32 | 0.3 | 0 | 881 (85.9% to 90.0%) | 779 (75.2% to 80.4%) | 0, 72, 881, 47 | -2.22 (-3.12 to -1.07) | -0.00 (-0.06 to 0.00) | 118 (9.9% to 14.0%) |
| two | 64 | 0.3 | 0 | 890 (86.9% to 90.9%) | 804 (77.8% to 82.8%) | 0, 61, 890, 49 | -2.27 (-2.91 to -1.50) | -0.00 (-0.04 to 0.00) | 325 (29.6% to 35.5%) |
| one | 4 | 0.3 | 986 | 12 (0.6% to 2.1%) | 0 (0.0% to 0.4%) | 2, 12, 0, 0 | -1.01 (-2.16 to 0.02) | -0.14 (-0.44 to -0.01) | 0 (0.0% to 0.4%) |
| one | 8 | 0.3 | 111 | 889 (86.8% to 90.8%) | 796 (77.0% to 82.1%) | 0, 889, 0, 0 | -1.90 (-3.24 to -0.49) | -0.07 (-0.36 to 0.00) | 0 (0.0% to 0.4%) |
| one | 16 | 0.0 | 0 | 994 (98.7% to 99.8%) | 991 (98.3% to 99.6%) | 0, 994, 6, 0 | -2.17 (-3.10 to -1.32) | -0.05 (-0.25 to 0.00) | 0 (0.0% to 0.4%) |
| one | 16 | 0.1 | 0 | 998 (99.3% to 100.0%) | 998 (99.3% to 100.0%) | 0, 998, 2, 0 | -2.20 (-2.94 to -1.39) | -0.04 (-0.24 to 0.00) | 0 (0.0% to 0.4%) |
| one | 16 | 0.2 | 0 | 995 (98.8% to 99.8%) | 992 (98.4% to 99.7%) | 0, 995, 5, 0 | -2.17 (-3.00 to -1.26) | -0.04 (-0.23 to 0.00) | 0 (0.0% to 0.4%) |
| one | 16 | 0.3 | 0 | 999 (99.4% to 100.0%) | 996 (99.0% to 99.9%) | 0, 999, 1, 0 | -2.18 (-3.01 to -1.31) | -0.04 (-0.27 to 0.00) | 0 (0.0% to 0.4%) |
| one | 16 | 0.5 | 0 | 999 (99.4% to 100.0%) | 997 (99.1% to 99.9%) | 0, 999, 1, 0 | -2.02 (-2.94 to -1.19) | -0.04 (-0.26 to 0.00) | 0 (0.0% to 0.4%) |
| one | 32 | 0.3 | 0 | 990 (98.2% to 99.5%) | 975 (96.3% to 98.4%) | 0, 990, 10, 0 | -2.11 (-2.77 to -1.50) | -0.02 (-0.22 to 0.00) | 2 (0.0% to 0.7%) |
| one | 64 | 0.3 | 0 | 984 (97.4% to 99.1%) | 959 (94.5% to 97.0%) | 0, 984, 15, 1 | -2.10 (-2.57 to -1.62) | -0.02 (-0.21 to 0.00) | 0 (0.0% to 0.4%) |
| flat | 4 | 0.3 | 946 | 16 (0.9% to 2.6%) | 2 (0.0% to 0.7%) | 16, 38, 0, 0 | none | none | 0 (0.0% to 0.4%) |
| flat | 8 | 0.3 | 2 | 171 (14.8% to 19.6%) | 42 (3.0% to 5.6%) | 171, 634, 186, 7 | none | none | 8 (0.3% to 1.6%) |
| flat | 16 | 0.0 | 0 | 71 (5.6% to 8.9%) | 6 (0.2% to 1.3%) | 71, 547, 343, 39 | none | none | 0 (0.0% to 0.4%) |
| flat | 16 | 0.1 | 0 | 64 (5.0% to 8.1%) | 4 (0.1% to 1.0%) | 64, 513, 383, 40 | none | none | 15 (0.8% to 2.5%) |
| flat | 16 | 0.2 | 0 | 76 (6.0% to 9.4%) | 5 (0.2% to 1.2%) | 76, 555, 331, 38 | none | none | 26 (1.7% to 3.8%) |
| flat | 16 | 0.3 | 0 | 73 (5.8% to 9.1%) | 4 (0.1% to 1.0%) | 73, 580, 300, 47 | none | none | 32 (2.2% to 4.5%) |
| flat | 16 | 0.5 | 0 | 77 (6.1% to 9.5%) | 7 (0.3% to 1.4%) | 77, 553, 328, 42 | none | none | 65 (5.1% to 8.2%) |
| flat | 32 | 0.3 | 0 | 80 (6.4% to 9.9%) | 6 (0.2% to 1.3%) | 80, 561, 314, 45 | none | none | 49 (3.6% to 6.4%) |
| flat | 64 | 0.3 | 0 | 74 (5.9% to 9.2%) | 8 (0.3% to 1.6%) | 74, 576, 315, 35 | none | none | 119 (10.0% to 14.1%) |

## Item c, the mouse fits on read data

Clock 55.5 s. A session is read when it has at least 20 undisturbed trials in the rows the earlier
fits read. Counts are fit halves and test halves finding 0, 1, 2, and 3 or more stable points.
Slopes are per second, at the stable points, averaged over a half's stable points, in the session's
rescaled projection. Widths are over the gap, the gap being 2 where there is one stable point.

### Inagaki 2019, fixed delay

| reading | value |
|---|---|
| sessions, read | 54, 21 |
| sessions not read | 33 fewer than 20 undisturbed trials |
| animals read | 7 |
| units, median (range) | 48 (40 to 87) |
| drift trials | 60 (17 to 171) |
| recovery trials | 23 (8 to 45) |
| fit half, failed, 0, 1, 2, 3+ | 0, 0, 21, 0, 0 |
| test half, failed, 0, 1, 2, 3+ | 0, 0, 19, 2, 0 |
| test half finds the fit half's count | 19 of 21 |
| share of sessions with two stable points, fit half | 0.00 (0.00 to 0.00), 7 animals |
| share with one | 1.00 (1.00 to 1.00), 7 animals |
| slope, fit half, over animals | -9.94 (-13.06 to -6.81), 7 animals |
| slope, fit half, sessions, median (quartiles) | -9.90 (-11.56 to -6.13) |
| slope, fit half less test half, median (quartiles) | 0.02 (-2.47 to 3.86) |
| width over the gap, fit half, over animals | 1.29 (0.91 to 1.68), 7 animals |

### 000363, fit halves

| reading | value |
|---|---|
| sessions, read | 168, 80 |
| sessions not read | 88 fewer than 20 undisturbed trials |
| animals read | 25 |
| units, median (range) | 71 (40 to 196) |
| drift trials | 90 (18 to 210) |
| recovery trials | 0 (0 to 0) |
| fit half, failed, 0, 1, 2, 3+ | 5, 0, 61, 14, 0 |
| test half, failed, 0, 1, 2, 3+ | 6, 2, 60, 12, 0 |
| test half finds the fit half's count | 57 of 74 |
| share of sessions with two stable points, fit half | 0.20 (0.08 to 0.32), 24 animals |
| share with one | 0.80 (0.68 to 0.92), 24 animals |
| slope, fit half, over animals | -13.12 (-15.66 to -10.59), 24 animals |
| slope, fit half, sessions, median (quartiles) | -9.63 (-14.79 to -6.56) |
| slope, fit half less test half, median (quartiles) | -0.53 (-3.85 to 2.47) |
| width over the gap, fit half, over animals | 1.07 (0.90 to 1.24), 24 animals |

### Chen 2021

| reading | value |
|---|---|
| sessions, read | 135, 135 |
| sessions not read | none |
| animals read | 39 |
| units, median (range) | 145 (52 to 293) |
| drift trials | 146 (43 to 284) |
| recovery trials | 0 (0 to 0) |
| fit half, failed, 0, 1, 2, 3+ | 0, 0, 122, 11, 2 |
| test half, failed, 0, 1, 2, 3+ | 0, 0, 120, 13, 2 |
| test half finds the fit half's count | 116 of 135 |
| share of sessions with two stable points, fit half | 0.07 (0.03 to 0.11), 39 animals |
| share with one | 0.92 (0.86 to 0.97), 39 animals |
| slope, fit half, over animals | -9.90 (-10.74 to -9.06), 39 animals |
| slope, fit half, sessions, median (quartiles) | -8.82 (-11.48 to -6.90) |
| slope, fit half less test half, median (quartiles) | 0.13 (-1.86 to 3.11) |
| width over the gap, fit half, over animals | 0.99 (0.87 to 1.12), 39 animals |

## Item c, the fly fits on read data

Clock 2.7 s. Every EPG and FC2 recording of the bar-jump set. Usable frames are readable, walking,
inside one of the authors' goal-directed bouts and outside each jump's open loop and the 2 s after
it. A recording with no bout has no behaviourally defined goal and no usable frame. Positions are
the phase less the goal, in degrees. Slopes are per second.

| state | recordings | with usable frames | flies | fit half, failed, 0, 1, 2, 3+ | test half, failed, 0, 1, 2, 3+ | test finds the fit half's count | stable point, fit half, degrees, median (range) | slope, fit half, over flies | slope, test half, over flies | width over the gap, fit half, over flies |
|---|---|---|---|---|---|---|---|---|---|---|
| EPG | 16 | 13 | 9 | 6, 2, 8, 0, 0 | 6, 2, 8, 0, 0 | 10 of 10 | 3 (-6 to 17) | -0.92 (-1.30 to -0.55), 5 animals | -0.82 (-1.21 to -0.44), 5 animals | 0.86 (0.75 to 0.98), 5 animals |
| FC2 | 27 | 15 | 15 | 19, 0, 8, 0, 0 | 20, 2, 5, 0, 0 | 4 of 6 | 1 (-28 to 14) | -0.33 (-0.48 to -0.18), 7 animals | -0.22 (-0.49 to 0.06), 4 animals | 0.83 (0.68 to 0.99), 7 animals |

Each recording:

| state | fly | recording | usable frames | runs | fit half: count, position, slope | test half: count, position, slope |
|---|---|---|---|---|---|---|
| FC2 | 1 | 2022_06_10_0006 | 0 | 0 | too few bins | too few bins |
| FC2 | 1 | 2022_06_10_0009 | 221 | 6 | too few bins | too few bins |
| FC2 | 2 | 2022_06_12_0002 | 1446 | 132 | 1, 12, -0.54 | too few bins |
| FC2 | 2 | 2022_06_12_0001 | 0 | 0 | too few bins | too few bins |
| FC2 | 3 | 2022_06_12_0003 | 0 | 0 | too few bins | too few bins |
| FC2 | 4 | 2022_06_12_0005 | 0 | 0 | too few bins | too few bins |
| FC2 | 4 | 2022_06_12_0004 | 0 | 0 | too few bins | too few bins |
| FC2 | 5 | 2022_06_13_0002 | 637 | 69 | too few bins | too few bins |
| FC2 | 5 | 2022_06_13_0001 | 722 | 114 | 1, 14, -0.15 | too few bins |
| FC2 | 6 | 2022_06_13_0008 | 2629 | 189 | 1, -10, -0.29 | 1, -5, -0.14 |
| FC2 | 6 | 2022_06_13_0007 | 548 | 107 | too few bins | 1, 23, -0.10 |
| FC2 | 7 | 2022_06_14_0003 | 0 | 0 | too few bins | too few bins |
| FC2 | 7 | 2022_06_14_0002 | 0 | 0 | too few bins | too few bins |
| FC2 | 8 | 2023_04_26_0003 | 0 | 0 | too few bins | too few bins |
| FC2 | 9 | 2023_04_26_0006 | 0 | 0 | too few bins | too few bins |
| FC2 | 9 | 2023_04_26_0005 | 0 | 0 | too few bins | too few bins |
| FC2 | 10 | 2022_08_29_0006 | 2621 | 231 | 1, 3, -0.53 | 1, -2, -0.10 |
| FC2 | 10 | 2022_08_29_0005 | 1933 | 261 | 1, -4, -0.40 | 0, none, none |
| FC2 | 11 | 2022_08_30_0004 | 0 | 0 | too few bins | too few bins |
| FC2 | 11 | 2022_08_30_0003 | 138 | 12 | too few bins | too few bins |
| FC2 | 12 | 2022_08_30_0006 | 2179 | 196 | 1, -2, -0.30 | 1, -6, -0.47 |
| FC2 | 12 | 2022_08_30_0005 | 0 | 0 | too few bins | too few bins |
| FC2 | 13 | 2022_08_30_0008 | 2085 | 363 | 1, 9, -0.45 | 1, -17, -0.18 |
| FC2 | 13 | 2022_08_30_0007 | 596 | 74 | too few bins | too few bins |
| FC2 | 14 | 2022_09_01_0004 | 364 | 62 | too few bins | too few bins |
| FC2 | 14 | 2022_09_01_0003 | 426 | 82 | too few bins | too few bins |
| FC2 | 15 | 2022_09_04_0007 | 1559 | 216 | 1, -28, -0.11 | 0, none, none |
| EPG | 1 | 2019_07_22_0002 | 0 | 0 | too few bins | too few bins |
| EPG | 2 | 2019_07_22_0003 | 313 | 33 | too few bins | too few bins |
| EPG | 2 | 2019_07_22_0004 | 2136 | 95 | 1, 13, -1.28 | 1, 10, -0.61 |
| EPG | 3 | 2019_07_22_0005 | 357 | 64 | too few bins | too few bins |
| EPG | 3 | 2019_07_22_0006 | 902 | 130 | 0, none, none | 0, none, none |
| EPG | 4 | 2022_08_29_0001 | 0 | 0 | too few bins | too few bins |
| EPG | 4 | 2022_08_29_0002 | 907 | 66 | 0, none, none | 0, none, none |
| EPG | 5 | 2022_08_29_0003 | 463 | 53 | too few bins | too few bins |
| EPG | 5 | 2022_08_29_0004 | 1478 | 271 | 1, 17, -0.85 | 1, 18, -0.53 |
| EPG | 6 | 2022_08_30_0009 | 3870 | 168 | 1, -2, -0.69 | 1, -1, -0.86 |
| EPG | 6 | 2022_08_30_0010 | 4689 | 200 | 1, 2, -0.79 | 1, -0, -1.50 |
| EPG | 7 | 2022_09_01_0001 | 3635 | 121 | 1, -6, -1.08 | 1, 9, -1.07 |
| EPG | 7 | 2022_09_01_0002 | 3093 | 120 | 1, 4, -1.29 | 1, -10, -1.19 |
| EPG | 8 | 2022_09_01_0007 | 2707 | 144 | 1, 3, -0.65 | 1, 7, -0.85 |
| EPG | 8 | 2022_09_01_0008 | 2498 | 204 | 1, -2, -0.47 | 1, -23, -0.47 |
| EPG | 9 | 2022_09_02_0003 | 0 | 0 | too few bins | too few bins |
