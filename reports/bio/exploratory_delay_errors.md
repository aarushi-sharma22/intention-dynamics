# Exploratory: the error rate against delay on Inagaki's random-delay sessions

Exploratory, not registered, at Aarushi's request of 29 October (D-197). Built by `scripts/bio/inagaki_delay_errors_exploratory.py` at 00a9dd2. On the 34 random-delay sessions of Inagaki 2019, the undisturbed trials that ended correct or incorrect, grouped by their programmed delay from the `_dd_` of their trial type (T-I17). The error rate at each delay is pooled over sessions with a 95% interval over 1,000 resamples of sessions. Beside it, a static store with Chen's fitted lifetime, 27.7 s, interval 19.5 to 36.0 s (`reports/bio/chen_fit/exploratory_lifetime.md`), predicts the share switched by the delay's end as 1 - 2^(-delay / lifetime). That prediction holds no error made for any other reason, so the slopes are what compare.

| delay (s) | sessions | trials | error rate | 95% interval | predicted at 27.7 s | predicted over 19.5 to 36.0 s |
|---|---|---|---|---|---|---|
| 0.3 | 34 | 1611 | 16.8% | 12.8% to 21.6% | 0.7% | 0.6% to 1.1% |
| 0.5 | 23 | 951 | 21.8% | 18.3% to 25.6% | 1.2% | 1.0% to 1.8% |
| 0.6 | 11 | 1028 | 6.8% | 5.0% to 8.9% | 1.5% | 1.1% to 2.1% |
| 0.7 | 23 | 779 | 18.4% | 14.8% to 21.6% | 1.7% | 1.3% to 2.5% |
| 0.9 | 23 | 683 | 21.2% | 17.2% to 25.2% | 2.2% | 1.7% to 3.1% |
| 1.2 | 34 | 1233 | 15.3% | 11.9% to 19.0% | 3.0% | 2.3% to 4.2% |
| 1.8 | 11 | 366 | 11.7% | 7.7% to 16.8% | 4.4% | 3.4% to 6.2% |
| 2.0 | 23 | 2199 | 22.5% | 19.8% to 25.6% | 4.9% | 3.8% to 6.9% |
| 2.4 | 11 | 294 | 11.6% | 7.0% to 16.0% | 5.8% | 4.5% to 8.2% |
| 3.2 | 23 | 642 | 24.5% | 21.4% to 28.0% | 7.7% | 6.0% to 10.8% |
| 3.6 | 11 | 246 | 16.3% | 8.1% to 26.5% | 8.6% | 6.7% to 12.0% |
| 4.0 | 14 | 235 | 27.2% | 20.7% to 34.3% | 9.5% | 7.4% to 13.3% |
| 5.0 | 9 | 228 | 33.3% | 28.2% to 38.3% | 11.8% | 9.2% to 16.3% |

The observed error rate rises 2.72 points per second of delay, 95% interval 1.69 to 3.61, a least-squares line over the delays each weighted by its trials. The static store predicts 2.38 points per second at 27.7 s, 1.85 to 3.30 over the lifetime's interval, on the same weights.

## Within session (D-198)

The pooled slope mixes groups of sessions that ran different delays at different baselines. Within each session, its own error rate against its own delays, weighted by its trials, gives a slope, and over the 34 sessions the mean slope weighted by their trials is 1.83 points per second, 95% interval 0.88 to 2.75 over the same resamples of sessions. The static store's prediction taken the same way, at each session's own delays, is 2.38 points per second at 27.7 s, 1.85 to 3.31 over the lifetime's interval.
