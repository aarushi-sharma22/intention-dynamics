# D-239's shared factor for the two-axis twins' true sigma of c

Built by `scripts/bio/two_axis_sigma_factor.py` at 14404f8, from D-226's computations on Chen's committed fit record and Inagaki's undisturbed random-delay trials. Nothing here is a result about mice.

Inagaki's within-session error slope is 1.83 points per second (0.88 to 2.75), and a static store gives it at a lifetime of 36.5 s by D-226's computation. Chen's shared store has that median escape time between the plan wells at a pooled sigma of 0.682, interpolated over the grid below, against the pooled read sigma of 1.513. The factor is 0.451: each twin's true sigma of c is its session's read sigma times 0.451, the median 0.468 against the read 1.038. Run once more at 0.682, the store's lifetime is 36.2 s and its predicted slope 1.84 points per second.

| sigma | 0.600 | 0.647 | 0.698 | 0.753 | 0.812 | 0.876 | 0.945 | 1.020 | 1.100 |
|---|---|---|---|---|---|---|---|---|---|
| lifetime (s) | 61.6 | 43.8 | 33.7 | 26.4 | 20.4 | 17.3 | 15.1 | 12.3 | 10.5 |
