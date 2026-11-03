# D-258's read repaired, every reset point as a share of the undisturbed gap

Exploratory, built by `scripts/bio/reset_points_share_d258.py` at 953abb4, a change made after a result for the reason its docstring states: the coordinate's level drifts through the trial, so a raw position read early in the delay is not a place between the engine's wells. Each reset point is a share of the gap between the undisturbed sides in the same bins, 0 at the left-instructed mean and 1 at the right-instructed, placed between the engine's wells at -1.509 and +1.491, the rate as the first read gave it. The first read stays in the record (`reports/bio/engine/reset_points_d258.md`). Intervals are 95% over 1,000 resamples of sessions.

| dataset | condition | sessions | share, both sides | right and left | on the engine's coordinate | the first read's raw position | rate g per second |
|---|---|---|---|---|---|---|---|
| Chen | alm_both, 13.7 mW | 58 | +0.736 (+0.082 to +1.362) | +0.776 and +0.682 | +0.700 (-1.264 to +2.577) | -0.159 | 200.00 (5.84 to 200.00) |
| Chen | alm_left, 4.4 mW | 58 | +0.497 (+0.083 to +0.906) | +0.527 and +0.441 | -0.019 (-1.259 to +1.209) | -0.375 | 3.62 (0.05 to 37.14) |
| Chen | alm_right, 4.4 mW | 58 | +0.446 (+0.149 to +0.708) | +0.545 and +0.347 | -0.171 (-1.063 to +0.615) | -0.338 | 10.02 (1.75 to 200.00) |
| Inagaki | alm_both, 0.2 mW | 18 | -0.113 (-0.897 to +0.688) | +0.050 and -0.123 | -1.847 (-4.200 to +0.556) | -0.515 | 200.00 (0.05 to 200.00) |
| Inagaki | alm_both, 0.3 mW | 18 | +0.069 (-0.885 to +0.926) | +0.109 and +0.017 | -1.303 (-4.164 to +1.269) | -0.287 | 47.66 (15.19 to 200.00) |
| 000363, early light | alm_both, 5.5 mW | 18 | +1.974 (+0.253 to +6.982) | +1.983 and +1.989 | +4.413 (-0.749 to +19.437) | -0.122 | 200.00 (81.58 to 200.00) |
| 000363, early light | alm_left, 5.5 mW | 18 | +0.676 (-0.366 to +2.356) | +0.714 and +0.633 | +0.520 (-2.606 to +5.558) | -0.708 | 200.00 (0.34 to 200.00) |
| 000363, early light | alm_right, 5.5 mW | 10 | +0.667 (+0.170 to +1.611) | +1.006 and +0.392 | +0.491 (-0.998 to +3.323) | -0.878 | 200.00 (0.05 to 200.00) |
