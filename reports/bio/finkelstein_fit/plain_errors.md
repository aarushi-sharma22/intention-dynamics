# The plan on plain error trials (D-194)

Built at commit afca726 by `scripts/bio/finkelstein_plain_errors.py` under D-194, before the tag, from D-192's endpoints at e8d841e. Over the 49 ALM sessions with a sigma, each plain drift trial's endpoint, its mean decoded position over the last 100 ms of the delay, is read against the side of the lick made: beyond zero for a right lick and below it for a left. On an incorrect trial the lick made is the other side from the instruction, so a coordinate that tracks the plan puts its endpoint on the lick's side, and one that holds the instruction puts it on the other. The training trials, which set the coordinate, are left out. Only plain trials' outcomes are read, which the lock does not hold.

| plain trials | sessions | trials | endpoint on the side of the lick made, pooled | 95% interval over sessions | sessions above half |
|---|---|---|---|---|---|
| incorrect | 46 | 493 | 57.2% | 50.4% to 63.8% | 27 |
| correct | 49 | 1501 | 84.5% | 80.7% to 88.1% | 49 |

S5, sub-353936_ses-20170617: incorrect 20 trials, 25.0% on the lick's side, correct 37, 64.9%.

| session | incorrect trials | on the lick's side | correct trials | on the lick's side |
|---|---|---|---|---|
| sub-353936_ses-20170608 | 30 | 60.0% | 98 | 94.9% |
| sub-353936_ses-20170609 | 13 | 53.8% | 87 | 85.1% |
| sub-353936_ses-20170610 | 16 | 43.8% | 49 | 95.9% |
| sub-353936_ses-20170611 | 19 | 36.8% | 31 | 83.9% |
| sub-353936_ses-20170617 | 20 | 25.0% | 37 | 64.9% |
| sub-353936_ses-20170618 | 17 | 52.9% | 48 | 70.8% |
| sub-353936_ses-20170619 | 16 | 37.5% | 40 | 52.5% |
| sub-353938_ses-20170612 | 48 | 75.0% | 45 | 91.1% |
| sub-353938_ses-20170614 | 7 | 42.9% | 26 | 76.9% |
| sub-353938_ses-20170616 | 14 | 71.4% | 32 | 96.9% |
| sub-353938_ses-20170617 | 13 | 61.5% | 32 | 93.8% |
| sub-353938_ses-20170623 | 6 | 83.3% | 16 | 87.5% |
| sub-353938_ses-20170624 | 14 | 78.6% | 42 | 90.5% |
| sub-353938_ses-20170625 | 12 | 91.7% | 34 | 97.1% |
| sub-353939_ses-20170112 | 3 | 66.7% | 21 | 81.0% |
| sub-353939_ses-20170113 | 1 | 0.0% | 17 | 64.7% |
| sub-353939_ses-20170114 | 12 | 66.7% | 34 | 94.1% |
| sub-353939_ses-20170115 | 2 | 100.0% | 12 | 75.0% |
| sub-353939_ses-20170116 | 5 | 80.0% | 28 | 92.9% |
| sub-359855_ses-20161220 | 12 | 66.7% | 34 | 91.2% |
| sub-359856_ses-20170218 | 7 | 42.9% | 25 | 72.0% |
| sub-359856_ses-20170219 | 6 | 50.0% | 31 | 100.0% |
| sub-359856_ses-20170220 | 11 | 54.5% | 28 | 96.4% |
| sub-359856_ses-20170221 | 0 | none | 15 | 93.3% |
| sub-359856_ses-20170223 | 0 | none | 13 | 92.3% |
| sub-359856_ses-20170224 | 1 | 100.0% | 27 | 88.9% |
| sub-359856_ses-20170227 | 2 | 100.0% | 30 | 86.7% |
| sub-359856_ses-20170228 | 0 | none | 30 | 83.3% |
| sub-359856_ses-20170302 | 1 | 100.0% | 16 | 81.2% |
| sub-365938_ses-20171019 | 7 | 14.3% | 19 | 78.9% |
| sub-365938_ses-20171024 | 33 | 51.5% | 39 | 59.0% |
| sub-365938_ses-20171025 | 22 | 72.7% | 34 | 82.4% |
| sub-365939_ses-20171017 | 17 | 64.7% | 26 | 73.1% |
| sub-365939_ses-20171018 | 21 | 85.7% | 45 | 91.1% |
| sub-365939_ses-20171020 | 13 | 53.8% | 24 | 58.3% |
| sub-365942_ses-20170709 | 7 | 85.7% | 32 | 100.0% |
| sub-365942_ses-20170710 | 5 | 40.0% | 46 | 87.0% |
| sub-365942_ses-20170711 | 3 | 0.0% | 28 | 89.3% |
| sub-365942_ses-20170712 | 2 | 100.0% | 19 | 100.0% |
| sub-365942_ses-20170713 | 3 | 100.0% | 19 | 94.7% |
| sub-365942_ses-20170714 | 2 | 100.0% | 22 | 90.9% |
| sub-365942_ses-20170715 | 7 | 14.3% | 24 | 79.2% |
| sub-365942_ses-20170717 | 7 | 42.9% | 37 | 86.5% |
| sub-365942_ses-20170718 | 5 | 40.0% | 27 | 70.4% |
| sub-365942_ses-20170719 | 4 | 0.0% | 25 | 68.0% |
| sub-365943_ses-20170708 | 14 | 28.6% | 11 | 63.6% |
| sub-365943_ses-20170711 | 9 | 44.4% | 14 | 85.7% |
| sub-365943_ses-20170719 | 2 | 0.0% | 22 | 81.8% |
| sub-365943_ses-20170720 | 2 | 0.0% | 10 | 80.0% |
