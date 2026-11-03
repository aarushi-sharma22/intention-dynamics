# D-247, the lifetime the error curve defines

Built by `scripts/bio/toy_lifetime_curve_d247.py` at 4b2a7df. Nothing here is a result about mice except the mice's column, D-226's Weibull fit of Inagaki's undisturbed trials, refitted here. The twins are D-246's one-store twins of Chen's 58 standard-task sessions, the ball at each session's multi-lag read sigma on Chen's fitted store, lapses on 2.2% of trials, 500 runs from each stable point to 5.0 s read at each of Inagaki's thirteen delays. Intervals are 95% over 1,000 resamples of Inagaki's sessions for the mice and of twins for the twins.

## The curves

The mice's curve is each session's a + (1 - a) F(d) under D-226's Weibull fit, averaged over sessions weighted by their trials. The twins at the read sigma carry their lapses, which are Chen's mice's. The last column is the mice's curve as the factor's fit gives it, each session's own a with the twins' wrong-side share at the curve's factor.

| delay (s) | Inagaki's trials | mice, D-226 | twins at the read sigma | fit at the curve's factor |
|---|---|---|---|---|
| 0.3 | 1611 | 17.0% (13.7% to 20.1%) | 6.0% (4.6% to 7.7%) | 16.3% |
| 0.5 | 951 | 17.0% (13.9% to 20.1%) | 8.4% (6.4% to 10.7%) | 16.7% |
| 0.6 | 1028 | 17.1% (14.1% to 20.2%) | 9.4% (7.2% to 11.9%) | 17.0% |
| 0.7 | 779 | 17.1% (14.3% to 20.2%) | 10.1% (7.8% to 12.7%) | 17.2% |
| 0.9 | 683 | 17.2% (14.4% to 20.3%) | 11.7% (9.1% to 14.6%) | 17.6% |
| 1.2 | 1233 | 17.4% (14.9% to 20.4%) | 13.9% (11.0% to 17.1%) | 18.2% |
| 1.8 | 366 | 18.2% (15.6% to 21.1%) | 17.2% (13.9% to 20.8%) | 19.3% |
| 2 | 2199 | 18.5% (15.9% to 21.4%) | 18.2% (14.9% to 21.9%) | 19.6% |
| 2.4 | 294 | 19.4% (16.4% to 22.3%) | 20.1% (16.5% to 24.0%) | 20.2% |
| 3.2 | 642 | 21.8% (17.6% to 24.8%) | 23.0% (19.2% to 27.2%) | 21.5% |
| 3.6 | 246 | 23.4% (18.0% to 26.5%) | 24.1% (20.2% to 28.3%) | 22.0% |
| 4 | 235 | 25.2% (19.0% to 28.6%) | 25.1% (21.2% to 29.3%) | 22.4% |
| 5 | 228 | 30.6% (23.8% to 37.2%) | 27.4% (23.5% to 31.7%) | 23.4% |

## The shape

D-226's Weibull fit on the twins' errors, each twin its own a: k = 1.17 (1.10 to 1.23) at the read sigma and 1.37 (1.23 to 1.48) at the curve's factor, against the mice's 2.46 (1.25 to 33.91), D-226's interval 1.25 to 33.91.

## The lifetime the curve defines

The shared factor on every session's sigma at which the twins' curve best fits the mice's is 0.453 (0.341 to 0.614), the pooled read sigma 1.513 becoming 0.685. The store's first-passage lifetime there is 36.1 s (18.9 to 95.5), against 5.8 s at the read sigma (D-226) and the 36.5 s the slope gave through a constant hazard (D-239). On Inagaki's cells, each session with its own a, the twins' curve has a negative log-likelihood of 4724.98 at the factor and 4808.81 at the read sigma, against 4719.62 for D-226's Weibull and 4723.08 for its constant hazard, the twins' curve and the constant hazard each with one shape parameter and the Weibull with two.

## The reading

The reading fixed before the run: k does not tell the shapes apart and the factor's interval does not hold 1, so the curve asks for a store with a different noise than the read sigma: the misfit is real in level, restated at the curve's lifetime.
