# D-256, production refitted by the gap's shape

Exploratory, built by `scripts/bio/production_fit_gap_d256.py` at 324c73c, a change made after the first fit's result for the reason its docstring states: each side's share of its go-cue value is free of scale only when the path starts at zero, and it does not. The target is the gap between the sides as a share of its go-cue value. The first fit stays in the record (`reports/bio/engine/production_fit_d256.md`). Intervals are 95% over 1,000 resamples of sessions.

| dataset | sessions | k0 per second | tau in s | at the grid's edge | misfit, gap, left and right | half the gap, measured and engine | 90%, measured and engine |
|---|---|---|---|---|---|---|---|
| Chen | 58 | 0.344 (0.344 to 0.344) | 10.000 (10.000 to 10.000) | 100.0% | 0.177, 0.076 and 0.150 | +0.29 and -0.29 s | +0.97 and +1.14 s |
| Inagaki | 18 | 0.609 (0.344 to 1.184) | 10.000 (1.100 to 10.000) | 91.7% | 0.166, 0.177 and 0.213 | -0.23 and -0.31 s | +0.61 and +1.17 s |
| Finkelstein | 49 | 0.133 (0.110 to 0.235) | 10.000 (10.000 to 10.000) | 99.8% | 0.101, 0.374 and 0.608 | +0.83 and +0.60 s | +1.60 and +1.63 s |

Times are from the delay's start, negative in the sample. Each side's misfit compares its movement from the cue's onset as a share of the go-cue gap. The measured offset at the cue's onset, near -0.4 on Chen and -0.9 on Finkelstein for both sides, is the coordinate's doing, an axis built on the delay's last 600 ms read before the plan exists, and what the fit reproduces is the gap and not the level.
