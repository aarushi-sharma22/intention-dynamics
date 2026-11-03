# D-248, the colour of the noise

Exploratory, built by `scripts/bio/noise_colour_d248.py` at bf19f1a, on undisturbed trials only, positions only. Each session's decode is rebuilt as its fit built it and read over the whole delay in 50 ms bins on its drift trials. The simulation is a white-noise ball on the dataset's fitted store from each trial's own start, 20 runs a trial, with the session's read error R added, at every session's read sigma times one factor. The short-lag and long-lag factors are those whose simulated curve is nearest the data's over each range, so the store's confinement is in both. Intervals are 95% over 1,000 resamples of sessions.

| dataset | sessions | long lags | short-lag factor | long-lag factor | ratio | pooled read sigma | sigma the long lags imply |
|---|---|---|---|---|---|---|---|
| Chen | 58 | 16 to 30 | 0.616 (0.360 to 0.833) | 0.756 (0.687 to 0.833) | 1.227 (0.956 to 1.971) | 1.513 | 1.145 (0.948 to 1.342) |
| Inagaki | 18 | 16 to 36 | 1.069 (0.761 to 1.286) | 0.922 (0.776 to 1.055) | 0.863 (0.677 to 1.174) | 1.747 | 1.611 (1.113 to 2.120) |

Behaviour asks for 0.453 of the read sigma, 0.341 to 0.614 (D-247), on Chen 0.685 against the pooled read sigma 1.513.

## Chen

The pooled variance of the change in position against lag, the data beside the simulated ball at the read sigma and at the two fitted factors.

| lag (bins) | data | white ball at the read sigma | at the short-lag factor | at the long-lag factor |
|---|---|---|---|---|
| 1 | 2.3145 | 2.6865 | 2.6424 | 2.6562 |
| 2 | 2.4152 | 2.7898 | 2.6829 | 2.7165 |
| 4 | 2.6723 | 2.9831 | 2.7608 | 2.8311 |
| 8 | 3.0521 | 3.3353 | 2.9140 | 3.0490 |
| 12 | 3.2713 | 3.6462 | 3.0622 | 3.2516 |
| 16 | 3.4794 | 3.9191 | 3.2002 | 3.4366 |
| 20 | 3.6317 | 4.1547 | 3.3314 | 3.6055 |
| 24 | 3.7930 | 4.3572 | 3.4537 | 3.7592 |
| 30 | 3.8102 | 4.6244 | 3.6486 | 3.9863 |

Each session on its own: the ratio's quartiles are 1.048, 1.702 and 2.468. Sessions left out: none.

The reading fixed before the run: the ratio's interval holds 1 or lies wholly above 0.614, so coloured noise and missed confinement are both ruled out and the misfit stays open.

## Inagaki

The pooled variance of the change in position against lag, the data beside the simulated ball at the read sigma and at the two fitted factors.

| lag (bins) | data | white ball at the read sigma | at the short-lag factor | at the long-lag factor |
|---|---|---|---|---|
| 1 | 3.2941 | 3.6065 | 3.6197 | 3.5929 |
| 2 | 3.4630 | 3.7490 | 3.7807 | 3.7160 |
| 4 | 3.9420 | 4.0093 | 4.0744 | 3.9412 |
| 8 | 4.6923 | 4.4623 | 4.5805 | 4.3373 |
| 12 | 5.0447 | 4.8380 | 4.9967 | 4.6686 |
| 16 | 5.2621 | 5.1829 | 5.3710 | 4.9801 |
| 20 | 5.3450 | 5.4872 | 5.6965 | 5.2594 |
| 24 | 5.5369 | 5.7524 | 5.9754 | 5.5075 |
| 30 | 5.7928 | 6.0850 | 6.3150 | 5.8290 |
| 36 | 6.1162 | 6.4122 | 6.6380 | 6.1585 |

Each session on its own: the ratio's quartiles are 0.672, 0.975 and 1.196. Sessions left out: none.

The reading fixed before the run: the ratio's interval holds 1 or lies wholly above 0.614, so coloured noise and missed confinement are both ruled out and the misfit stays open.

Stated with the reading: the decode is trained on the delay's last 600 ms and Chen's coding direction turns through the delay, its early and late decoders correlating at 0.84 (D-225), so early-delay positions carry an error of axis the simulation lacks, which adds long-lag variance to the data alone and works against a ratio below 1. R is read off the line through lags 1 to 8, whose intercept the store's confinement bends.
