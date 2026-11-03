# D-252, the shared hill against the sessions' own

Exploratory, built by `scripts/bio/chen_persession_d252.py` at 867ce9f. Section 10's per-session fits of prereg-bio1-v2, run as registered for the first time: each of the 58 standard-task sessions with a fit, its own three shapes through the filter, scored on its own score half. No outcome of a silenced trial is read. Intervals are 95% over 1,000 resamples of sessions.

## The hills

| | hill height, mean of its two sides | from the left well | from the right well | lifetime at the pooled read sigma |
|---|---|---|---|---|
| the shared store | 0.463 | 0.325 | 0.600 | 5.8 s |
| the sessions' median, 46 with a hill | 1.305 (1.150 to 1.804) | | | 5.8 s (5.7 to 6.4) |

The ratio of the sessions' median to the shared hill is 2.821 (2.487 to 3.900), the sessions' heights running 0.890, 1.305 and 2.325 at their quartiles. Sessions whose own fit has no hill: 12, BAYLORGC12_2018_04_06, BAYLORGC13_2018_04_23, BAYLORGC15_2018_05_07, BAYLORGC22_2018_07_25, BAYLORGC4_2018_03_22, BAYLORGC4_2018_03_23, BAYLORGC50_2018_12_07, BAYLORGC72_2019_05_14, BAYLORGC75_2019_06_10, BAYLORGC86_2019_07_26, BAYLORGC95_2019_12_13, BAYLORGC95_2019_12_19. Sessions whose fit failed: none.

Each session's coordinate is rescaled so that its training trials end at plus and minus one (decision 9), which lines the sessions' wells up by construction, so pooling may lower the hill less than wells at different places would.

## The scores, section 10

Over the 58 sessions scored on their own score half, the store's held-out path log-likelihood less single_well's sums to 909.8 raw and 544.8 penalised, and less cue_driven's to 677.2 and 559.2. The store's penalised margin is above zero against both rivals in 28 of them. Sessions not scored: none.
