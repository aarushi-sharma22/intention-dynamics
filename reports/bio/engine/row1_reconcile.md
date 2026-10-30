# Row 1 reconciled: the error slope against delay computed three ways (D-221)

Built by `scripts/bio/engine_row1_reconcile.py` at ce8b32b. Inagaki 2019's 34 random-delay sessions, thirteen delays from 0.3 to 5.0 s. Every slope is in points per second, taken within session as the observed one is (D-198): each session's own line over its delays weighted by its trials, the mean over sessions weighted by their trials. The observed within-session slope is 1.83 (0.88 to 2.75), and the pooled one 2.72 (1.69 to 3.61).

| computation | within session | 95% interval | inside the observed interval | pooled over sessions |
|---|---|---|---|---|
| from the mean lifetime, 27.7 s | 2.38 | 1.85 to 3.31 | yes | 2.38 |
| from each session's lifetime, pooled as the engine pools them | 6.90 | 5.39 to 8.61 | no | 6.81 |
| from the engine, the thirteen-delay preset's computation | 5.46 | 4.56 to 6.30 | no | 5.35 |

The first interval is over the mean lifetime's own interval, 19.5 to 36.0 s, as D-198 took it, and the second and third over 1,000 resamples of Chen's sessions. The engine's slope as its preset reads it, one equal-weight line over the thirteen delays, is 4.72. The harmonic mean of the 58 sessions' lifetimes is 6.5 s.

| delay (s) | 0.3 | 0.5 | 0.6 | 0.7 | 0.9 | 1.2 | 1.8 | 2 | 2.4 | 3.2 | 3.6 | 4 | 5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| each session's lifetime, wrong side | 3.1% | 5.0% | 5.9% | 6.8% | 8.6% | 11.1% | 15.5% | 16.9% | 19.5% | 24.0% | 26.1% | 28.0% | 32.2% |
| the engine, wrong side | 3.8% | 6.3% | 7.2% | 8.1% | 9.7% | 11.8% | 15.3% | 16.3% | 18.1% | 21.2% | 22.4% | 23.6% | 26.1% |
