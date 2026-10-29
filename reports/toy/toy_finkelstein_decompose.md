# The Finkelstein toy twins: the read sigma taken apart (D-182)

Nothing here is a result about mice. Built by `scripts/bio/run_toy_finkelstein.py` at cba99ee under D-182 (#202), on every twin at h 1 static, its true sigma and knob as D-180's calibration set them. Every line is the multi-lag line on the drift trials' last 600 ms, lags 1 to 8, beside D-182's quadratic fit, in the decode's rescaled units. The read is the decode's line, the registered read sigma. The ball is the same line on the ball's own binned positions, rescaled as the decode is. Inside a well is the ball's line on the drift trials that keep one sign through the window, so crossings are the ball's variance less that, and decode error the read's less the ball's, each a difference of slopes and not a clean split, since the trials that stay are the calmer ones. 49 twins.

## Without a ramp

The median true sigma in rescaled units is 1.286, and the median share of drift trials that cross the barrier in the window is 17%. The median read variance per second, sigma squared, is 0.647, and as a share of each twin's read: inside a well 0.777, crossings 0.517, decode error -0.359 (medians, so they need not sum to 1). sub-359856_ses-20170218 has no drift trial that stays inside one well through the window and is left out of the parts. The decode's read is below the ball's own line, so decode error takes variance away rather than adding it.

## With a spread of ramps

Each trial's cells read the ball plus a ramp from the window's start, its velocity drawn from a normal whose standard deviation is the twin's true sigma over the square root of 0.4 s, so that at lag 8 the ramp adds as much variance as the noise driving the ball. The ball itself is unchanged. Seen is the line on the positions the cells read, the ball plus its ramp, before the decode. The quadratic term the ramp puts there is known, median 0.01088 per lag squared.

| line | sigma, straight line, median | sigma, linear term, median | quadratic, median | quadratic above zero | below zero | linear term not positive |
|---|---|---|---|---|---|---|
| ball, no ramp | 0.971 | 1.090 | -0.00097 | 0 | 15 | 1 |
| read, no ramp | 0.804 | 1.065 | -0.00148 | 1 | 3 | 11 |
| seen, ramp | 1.639 | 1.090 | 0.00703 | 30 | 0 | 1 |
| read, ramp | 1.940 | 2.459 | 0.00187 | 5 | 4 | 11 |
