# Exploratory: do Chen's two hemispheres cover for each other? (D-243)

Exploratory, not registered. Built by `scripts/bio/chen_hemispheres_d243.py` at 68602c1 on 58 sessions of the v2 fit at 650ea8e, their undisturbed drift trials alone, positions and licks. Each hemisphere is read by its own one-line instrument from its own units, and a hemisphere has crossed on a trial when its mean position over the delay's last 100 ms sits beyond its hill from the instructed side. Shares are pooled over sessions with 95% intervals over 1,000 resamples of sessions, each correct drift trial weighted to stand for the correct trials the instrument trained on too, as D-213 weighted them.

| hemisphere | sessions in the fit | hill | from |
|---|---|---|---|
| left | 55 | +0.000 | zero, the fit holding no two wells |
| right | 56 | +0.000 | zero, the fit holding no two wells |

| quantity | share |
|---|---|
| trials the mice got wrong | 17.2% (15.2 to 19.2), weight 2,385 of 13,846 |
| left ALM crossed | 29.6% (27.1 to 32.4), weight 4,101 of 13,846 |
| right ALM crossed | 31.4% (28.6 to 34.0), weight 4,352 of 13,846 |
| the two disagree, one crossed | 34.4% (31.4 to 37.1), weight 4,757 of 13,846 |
| both crossed | 13.3% (11.8 to 15.0), weight 1,848 of 13,846 |

## Where the lick goes

| trials | the lick |
|---|---|
| the two disagree: the lick follows left ALM | 51.7% (46.7 to 55.9), weight 2,460 of 4,757 |
| the two disagree: the lick follows the one that crossed | 20.6% (18.2 to 22.7), weight 978 of 4,757 |
| only left ALM crossed: the lick goes to the wrong side | 20.7% (17.2 to 23.9), weight 467 of 2,253 |
| only right ALM crossed: the lick goes to the wrong side | 20.4% (17.4 to 23.6), weight 511 of 2,504 |
| both crossed: the lick goes to the side they crossed to | 48.9% (44.8 to 53.5), weight 903 of 1,848 |
| neither crossed: the lick goes to the wrong side | 7.0% (5.5 to 8.4), weight 504 of 7,241 |

What the test cannot tell apart: each hemisphere's read has about half the session's units, so a crossing seen in one hemisphere alone can be its read's error, and the same pattern, the lick following both together more than either alone, is what one store read through two noisy windows would give as well as a store spread across nodes that cover for each other.

Sessions left out: none.
