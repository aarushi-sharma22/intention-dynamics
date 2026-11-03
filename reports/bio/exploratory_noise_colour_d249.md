# D-249, the colour of the noise with the read error read where the curve is read

Exploratory, built by `scripts/bio/noise_colour_d249.py` at 76dd8fb, on undisturbed trials only, positions only. D-248's run with one change: each session's read error R is half the multi-lag intercept over the whole delay's bins, the bins the curve uses. Intervals are 95% over 1,000 resamples of sessions.

## The lag-1 level check

| dataset | sessions | twice R, whole delay | twice R, last 600 ms | data at lag 1 | simulation at lag 1, read sigma | within the data's interval |
|---|---|---|---|---|---|---|
| Chen | 58 | 2.217 | 2.610 | 2.314 (1.507 to 3.233) | 2.293 | yes |
| Inagaki | 18 | 3.088 | 3.507 | 3.294 (2.124 to 5.042) | 3.186 | yes |

## The factors

| dataset | long lags | short-lag factor | long-lag factor | ratio | pooled read sigma | sigma the long lags imply |
|---|---|---|---|---|---|---|
| Chen | 16 to 30 | 1.089 (0.990 to 1.199) | 0.928 (0.865 to 0.983) | 0.852 (0.779 to 0.914) | 1.513 | 1.405 (1.166 to 1.610) |
| Inagaki | 16 to 36 | 1.371 (1.238 to 1.509) | 1.055 (0.922 to 1.176) | 0.769 (0.647 to 0.909) | 1.747 | 1.843 (1.367 to 2.331) |

Behaviour asks for 0.453 of the read sigma, 0.341 to 0.614 (D-247).

## Chen

| lag (bins) | data | white ball at the read sigma | at the short-lag factor | at the long-lag factor |
|---|---|---|---|---|
| 1 | 2.3145 | 2.2932 | 2.3063 | 2.2837 |
| 2 | 2.4152 | 2.3964 | 2.4280 | 2.3734 |
| 4 | 2.6723 | 2.5905 | 2.6552 | 2.5431 |
| 8 | 3.0521 | 2.9429 | 3.0629 | 2.8543 |
| 12 | 3.2713 | 3.2530 | 3.4156 | 3.1317 |
| 16 | 3.4794 | 3.5265 | 3.7214 | 3.3793 |
| 20 | 3.6317 | 3.7615 | 3.9790 | 3.5954 |
| 24 | 3.7930 | 3.9650 | 4.1969 | 3.7857 |
| 30 | 3.8102 | 4.2317 | 4.4706 | 4.0432 |

Each session on its own: the ratio's quartiles are 0.836, 0.894 and 1.028. Sessions left out: none.

The reading fixed before the run: the ratio's interval holds 1 or lies wholly above 0.614, so coloured noise and missed confinement are both ruled out and the misfit stays open.

## Inagaki

| lag (bins) | data | white ball at the read sigma | at the short-lag factor | at the long-lag factor |
|---|---|---|---|---|
| 1 | 3.2941 | 3.1864 | 3.2660 | 3.1970 |
| 2 | 3.4630 | 3.3296 | 3.5210 | 3.3552 |
| 4 | 3.9420 | 3.5896 | 3.9771 | 3.6422 |
| 8 | 4.6923 | 4.0424 | 4.7310 | 4.1379 |
| 12 | 5.0447 | 4.4191 | 5.3280 | 4.5472 |
| 16 | 5.2621 | 4.7636 | 5.8259 | 4.9155 |
| 20 | 5.3450 | 5.0673 | 6.2353 | 5.2363 |
| 24 | 5.5369 | 5.3331 | 6.5626 | 5.5130 |
| 30 | 5.7928 | 5.6681 | 6.9164 | 5.8539 |
| 36 | 6.1162 | 5.9868 | 7.1778 | 6.1692 |

Each session on its own: the ratio's quartiles are 0.686, 0.777 and 0.856. Sessions left out: none.

The reading fixed before the run: the ratio's interval holds 1 or lies wholly above 0.614, so coloured noise and missed confinement are both ruled out and the misfit stays open.

Stated with the reading, as in D-248: the decode is trained on the delay's last 600 ms and Chen's early and late decoders correlate at 0.84 (D-225), so early-delay positions carry an error of axis the simulation lacks, which adds long-lag variance to the data alone.
