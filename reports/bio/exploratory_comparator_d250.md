# D-250, what the comparator reads

Exploratory, built by `scripts/bio/comparator_d250.py` at 5f269de, on undisturbed trials only, their outcomes unlocked, positions from the decode on the drift trials with a lick. Intervals are 95% over 1,000 resamples of sessions.

## The lick against four readings of the plan

Held-out log-likelihood per trial, every session held out in turn, and each reading's shortfall from the best.

| dataset | sessions, trials | reading | held-out log-likelihood per trial | behind the best |
|---|---|---|---|---|
| Chen | 58, 8118 | go cue | -0.6144 (-0.6517 to -0.5816) | 0.0740 (0.0544 to 0.0915) |
| Chen | 58, 8118 | last 600 ms | -0.5424 (-0.5930 to -0.4978) | 0.0020 (-0.0011 to 0.0049) |
| Chen | 58, 8118 | whole delay | -0.5917 (-0.6386 to -0.5539) | 0.0513 (0.0293 to 0.0690) |
| Chen | 58, 8118 | leaky | -0.5404 (-0.5934 to -0.4937) | best |
| Inagaki | 18, 1372 | go cue | -0.6127 (-0.6745 to -0.5742) | 0.0843 (0.0257 to 0.1298) |
| Inagaki | 18, 1372 | last 600 ms | -0.5382 (-0.6236 to -0.4837) | 0.0098 (-0.0113 to 0.0262) |
| Inagaki | 18, 1372 | whole delay | -0.5678 (-0.6605 to -0.5041) | 0.0395 (0.0027 to 0.0758) |
| Inagaki | 18, 1372 | leaky | -0.5284 (-0.6323 to -0.4690) | best |

Chen: the leaky integral's tau on all sessions is 0.349 s, and over the held-out folds its quartiles are 0.349, 0.349 and 0.349 s. Sessions left out: none.

Inagaki: the leaky integral's tau on all sessions is 0.593 s, and over the held-out folds its quartiles are 0.497, 0.593 and 0.593 s. Sessions left out: none.

The decode's axis is fitted on the delay's last 600 ms and its last 100 ms set to plus and minus one, so the go-cue and last-600 ms readings sit on the axis built for them and the whole-delay and leaky readings include early positions read on a turned axis (D-225). The bias cuts one way: an integrating reading that wins does so against it, and one that loses leaves the comparison unable to tell.

## The twins' switch curve under each readout

D-247's comparison under each readout: the factor on every session's read sigma at which the twins' switch curve, with each Inagaki session's own share of errors no switch makes, best fits Inagaki's cells, and its negative log-likelihood beside D-226's constant hazard, 4723.08, and Weibull, 4719.62.

| readout | factor | negative log-likelihood | delays inside the mice's interval |
|---|---|---|---|
| go cue | 0.453 (0.341 to 0.614) | 4724.98 | 12 of 13 |
| last 600 ms | 0.456 (0.349 to 0.623) | 4724.39 | 12 of 13 |
| whole delay | 0.696 (0.491 to 0.944) | 4724.44 | 13 of 13 |
| leaky, Chen's tau | 0.473 (0.354 to 0.642) | 4724.04 | 13 of 13 |
| leaky, Inagaki's tau | 0.499 (0.376 to 0.671) | 4723.43 | 13 of 13 |

The go-cue readout gives back D-247's factor, 0.453 against 0.453.

The mice's curve from D-226 beside the fitted curve under each readout, each session's own share of errors no switch makes.

| delay (s) | mice, D-226 | go cue | last 600 ms | whole delay | leaky, Chen's tau | leaky, Inagaki's tau |
|---|---|---|---|---|---|---|
| 0.3 | 17.0% (13.7 to 20.1) | 16.3% | 16.7% | 16.3% | 16.5% | 16.6% |
| 0.5 | 17.0% (13.9 to 20.1) | 16.7% | 16.7% | 16.7% | 16.7% | 16.7% |
| 0.6 | 17.1% (14.1 to 20.2) | 17.0% | 16.8% | 16.9% | 16.8% | 16.9% |
| 0.7 | 17.1% (14.3 to 20.2) | 17.2% | 17.0% | 17.1% | 17.0% | 17.0% |
| 0.9 | 17.2% (14.4 to 20.3) | 17.6% | 17.4% | 17.5% | 17.4% | 17.4% |
| 1.2 | 17.4% (14.9 to 20.4) | 18.2% | 18.0% | 18.2% | 18.0% | 17.9% |
| 1.8 | 18.2% (15.6 to 21.1) | 19.3% | 19.2% | 19.3% | 19.2% | 19.1% |
| 2 | 18.5% (15.9 to 21.4) | 19.6% | 19.6% | 19.7% | 19.6% | 19.5% |
| 2.4 | 19.4% (16.4 to 22.3) | 20.2% | 20.3% | 20.4% | 20.3% | 20.3% |
| 3.2 | 21.8% (17.6 to 24.8) | 21.5% | 21.5% | 21.5% | 21.7% | 21.7% |
| 3.6 | 23.4% (18.0 to 26.5) | 22.0% | 22.1% | 22.1% | 22.3% | 22.4% |
| 4 | 25.2% (19.0 to 28.6) | 22.4% | 22.6% | 22.6% | 22.8% | 23.0% |
| 5 | 30.6% (23.8 to 37.2) | 23.4% | 23.6% | 23.8% | 23.8% | 24.2% |

The twins at the read sigma with their 2.2% lapses, under each readout.

| delay (s) | go cue | last 600 ms | whole delay | leaky, Chen's tau | leaky, Inagaki's tau |
|---|---|---|---|---|---|
| 0.3 | 6.0% | 3.2% | 3.2% | 3.5% | 3.4% |
| 0.5 | 8.4% | 4.2% | 4.2% | 5.2% | 4.8% |
| 0.6 | 9.4% | 4.8% | 4.8% | 6.1% | 5.6% |
| 0.7 | 10.1% | 6.2% | 5.3% | 7.0% | 6.3% |
| 0.9 | 11.7% | 8.4% | 6.3% | 8.5% | 7.7% |
| 1.2 | 13.9% | 10.9% | 7.5% | 10.6% | 9.6% |
| 1.8 | 17.2% | 15.1% | 9.6% | 14.6% | 13.3% |
| 2 | 18.2% | 16.2% | 10.2% | 15.7% | 14.3% |
| 2.4 | 20.1% | 18.3% | 11.4% | 17.9% | 16.5% |
| 3.2 | 23.0% | 21.8% | 13.5% | 21.5% | 20.3% |
| 3.6 | 24.1% | 22.9% | 14.5% | 22.6% | 21.7% |
| 4 | 25.1% | 24.0% | 15.4% | 23.8% | 22.8% |
| 5 | 27.4% | 26.6% | 17.2% | 26.3% | 25.5% |

## The reading

Chen's best reading gives the readout leaky, Chen's tau: its curve does not fit the mice's at least as well as the constant hazard, and its factor's interval does not hold 1.

Inagaki's best reading gives the readout leaky, Inagaki's tau: its curve does not fit the mice's at least as well as the constant hazard, and its factor's interval does not hold 1.

The reading fixed before the run: the misfit is not resolved, and it stays open with the readout ruled out beside the rest.
