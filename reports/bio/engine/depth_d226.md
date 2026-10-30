# D-226: the shape of the error curve against delay, and the law's lifetime

Built by `scripts/bio/engine_depth_d226.py` at ad8775f, on unlocked data: Inagaki's undisturbed trials and Chen's fitted store. Intervals are 95% over 1,000 resamples of sessions.

## The shape of the error curve

On 34 random-delay sessions, 250 session-and-delay cells, each session's error rate a + (1 - a) F(d), a its own share of errors no switch makes. Constant hazard, F(d) = 1 - exp(-lambda d), against a Weibull hazard, F(d) = 1 - exp(-(lambda d)^k), nested at k = 1.

| form | lambda per second | k | negative log-likelihood |
|---|---|---|---|
| constant hazard | 0.0238 | 1 | 4723.08 |
| Weibull hazard, falling when k is below 1 and rising above it | 0.0995 | 2.460 (1.254 to 33.912) | 4719.62 |

The likelihood ratio is 6.92, p = 0.009 on one degree of freedom, and over resamples of sessions it runs from 0.24 to 22.18, with k below 1 in 1.1% of them. A k below 1 is a hazard that falls through the hold. A mixture of trials or sessions with different constant hazards also gives a falling hazard in the pool, without any store deepening, and each session's own baseline answers only the part of that mixture that lies between sessions.

## The law's lifetime

Chen's shared store at one pooled sigma, 1.513 (1.271 to 1.742), the square root of the 58 sessions' read variances weighted by their drift trials, against a median sigma of 1.038. Its median escape time between the plan wells is 5.8 s (4.6 to 7.8), and the error slope that lifetime predicts on Inagaki's delays, within session as D-198 takes it, is 9.41 points per second (7.49 to 11.34), against the observed 1.83 (0.88 to 2.75).

| sigma | 1.070 | 1.159 | 1.254 | 1.358 | 1.470 | 1.513 | 1.592 | 1.723 | 1.865 | 2.020 |
|---|---|---|---|---|---|---|---|---|---|---|
| lifetime (s) | 11.3 | 9.6 | 7.9 | 7.0 | 6.2 | 5.8 | 5.4 | 4.6 | 4.0 | 3.6 |
