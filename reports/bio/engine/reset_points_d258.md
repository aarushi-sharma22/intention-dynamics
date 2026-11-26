# D-258, every reset point and its rate on the engine's coordinate

Exploratory, built by `scripts/bio/reset_points_d258.py` at 7759970, on each dataset's fit half, positions only. The reset point is the mean position over the light's last 300 ms at full power, both sides together, and the rate the pull g at which each side's mean closes on it over the light's first 200 ms. Intervals are 95% over 1,000 resamples of sessions.

| dataset | condition | sessions, trials | reset point | right-instructed | left-instructed | rate g per second |
|---|---|---|---|---|---|---|
| Chen | alm_both, 13.7 mW | 58, 1575 | -0.159 (-0.648 to +0.276) | -0.177 | -0.141 | 200.00 (5.84 to 200.00) |
| Chen | alm_left, 4.4 mW | 58, 1543 | -0.375 (-0.717 to -0.030) | -0.355 | -0.396 | 3.62 (0.05 to 37.14) |
| Chen | alm_right, 4.4 mW | 58, 1645 | -0.338 (-0.692 to -0.011) | -0.277 | -0.399 | 10.02 (1.75 to 200.00) |
| Inagaki | alm_both, 0.2 mW | 18, 147 | -0.515 (-1.221 to +0.129) | -0.529 | -0.501 | 200.00 (0.05 to 200.00) |
| Inagaki | alm_both, 0.3 mW | 18, 278 | -0.287 (-1.011 to +0.360) | -0.265 | -0.306 | 47.66 (15.19 to 200.00) |
| 000363, early light | alm_both, 5.5 mW | 18, 610 | -0.122 (-0.766 to +0.541) | -0.071 | -0.165 | 200.00 (81.58 to 200.00) |
| 000363, early light | alm_left, 5.5 mW | 18, 348 | -0.708 (-1.516 to +0.066) | -0.685 | -0.727 | 200.00 (0.34 to 200.00) |
| 000363, early light | alm_right, 5.5 mW | 10, 341 | -0.878 (-1.341 to -0.534) | -0.695 | -1.054 | 200.00 (0.05 to 200.00) |
