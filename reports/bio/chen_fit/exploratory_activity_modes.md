# Exploratory: the one-line axis's loading on four activity axes on Chen (D-237)

Exploratory, not registered. Built by `scripts/bio/chen_activity_modes_exploratory.py` at ba47cbf on 58 sessions of the v2 fit at 650ea8e, their undisturbed trials alone, positions only. Each axis is built per hemisphere on the instrument's training trials and read on its drift trials. The authors' three are made orthogonal to the hemisphere's choice mode, the choice mode first. The share is the part of the one-line decoded positions' variance, or of their steps' at the lag given in 50 ms bins, that both hemispheres' projections account for within each side and bin in the delay's last 600 ms, the median over sessions with the quartiles.

| axis | share of the positions | steps, lag 1 | steps, lag 4 | steps, lag 8 |
|---|---|---|---|---|
| equal | 0.027 (0.013 to 0.064) | 0.009 (0.003 to 0.019) | 0.014 (0.007 to 0.030) | 0.017 (0.008 to 0.039) |
| ramping | 0.062 (0.023 to 0.114) | 0.021 (0.006 to 0.038) | 0.034 (0.011 to 0.055) | 0.047 (0.016 to 0.088) |
| svd | 0.038 (0.014 to 0.079) | 0.008 (0.004 to 0.023) | 0.022 (0.009 to 0.058) | 0.030 (0.012 to 0.087) |
| svd, centred | 0.075 (0.037 to 0.163) | 0.023 (0.008 to 0.046) | 0.051 (0.016 to 0.116) | 0.055 (0.027 to 0.146) |

## Against the read sigma

The rank correlation over sessions of each axis's share of the steps at lag 8 with the session's read sigma, and the read sigma, pooled over sessions weighted by drift trials and at the median, before and after each session's read variance loses that share in full.

| axis | rank correlation with sigma | pooled sigma | median sigma |
|---|---|---|---|
| equal | 0.35 (p = 0.007) | 1.513 to 1.487 | 1.038 to 1.011 |
| ramping | 0.58 (p = 0.000) | 1.513 to 1.429 | 1.038 to 1.004 |
| svd | 0.55 (p = 0.000) | 1.513 to 1.437 | 1.038 to 1.019 |
| svd, centred | 0.58 (p = 0.000) | 1.513 to 1.401 | 1.038 to 0.984 |

Sessions left out: none.
