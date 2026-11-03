# D-256, production fitted to the measured mean path by shape

Exploratory, built by `scripts/bio/production_fit_d256.py` at 250ae72, on undisturbed drift trials, Finkelstein's plain trials only, positions only. The mean decoded path per side with no filter, its shape as a share of its go-cue value, and the engine's pull toward the instructed well, k0 exp(-t / tau), fitted to it by least squares at the behavioural sigma. Intervals are 95% over 1,000 resamples of sessions.

| dataset | sessions | k0 per second | tau in s | misfit, left and right | start, left and right, mean and spread | R | half the gap, measured and engine | 90%, measured and engine |
|---|---|---|---|---|---|---|---|---|
| Chen | 58 | 0.177 (0.133 to 0.503) | 10.000 (7.024 to 10.000) | 0.207 and 0.325 | -0.436, 1.246 and -0.398, 1.248 | 0.985 | +0.29 and +0.02 s | +0.97 and +1.23 s |
| Inagaki | 18 | 0.214 (0.100 to 2.533) | 9.155 (1.309 to 10.000) | 0.187 and 0.283 | -0.395, 1.436 and -0.307, 1.511 | 1.471 | -0.23 and -0.32 s | +0.61 and +1.29 s |
| Finkelstein | 49 | 0.177 (0.177 to 0.416) | 10.000 (5.887 to 10.000) | 0.222 and 0.364 | -0.847, 1.425 and -0.983, 1.185 | 0.795 | +0.83 and +0.57 s | +1.60 and +1.65 s |

Times are from the delay's start, negative in the sample. The misfit is the root mean square of each side's residual shape over the bins. The share of resamples whose fit sits at the grid's edge: Chen 92.5%, Inagaki 76.1%, Finkelstein 49.4%. Sessions left out: Chen none, Inagaki none, Finkelstein none.
