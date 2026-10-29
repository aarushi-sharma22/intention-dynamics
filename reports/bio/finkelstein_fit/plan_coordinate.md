# The plan coordinate on Finkelstein (D-195)

Built at commit c267ac7 by `scripts/bio/finkelstein_plan_coordinate.py` under D-195, before any tag. The coordinate is trained on half of the plain correct and incorrect trials, labelled by the lick made and drawn equal by lick side with each session's seed, and read on the other half, the drift trials. Each held-out plain trial's endpoint, its mean decoded position over the last 100 ms of the delay, is read against the side of the lick made. D-194's figures, under the coordinate trained on the instructed side of the correct trials, stand beside them. Only plain trials' outcomes are read. 44 ALM sessions have a sigma under the plan coordinate.

| coordinate | plain trials | sessions | trials | endpoint on the side of the lick made | 95% interval over sessions | sessions above half |
|---|---|---|---|---|---|---|
| instruction, D-194 | incorrect | 46 | 493 | 57.2% | 50.4% to 63.8% | 27 |
| instruction, D-194 | correct | 49 | 1501 | 84.5% | 80.7% to 88.1% | 49 |
| plan, D-195 | incorrect | 37 | 225 | 57.3% | 48.3% to 64.2% | 21 |
| plan, D-195 | correct | 44 | 1401 | 83.4% | 78.8% to 87.4% | 43 |

The plan coordinate is not adopted: its incorrect trials' share, 57.3%, interval 48.3% to 64.2%, is not above D-194's 57.2% with an interval clear of it (D-195).

S5, sub-353936_ses-20170617: incorrect 10 held-out trials, 70.0% on the lick's side, correct 38, 50.0%.

| session | sigma | incorrect trials | on the lick's side | correct trials | on the lick's side |
|---|---|---|---|---|---|
| sub-353936_ses-20170608 | 0.795 | 12 | 50.0% | 101 | 97.0% |
| sub-353936_ses-20170609 | 1.108 | 8 | 62.5% | 86 | 83.7% |
| sub-353936_ses-20170610 | 0.771 | 6 | 66.7% | 51 | 94.1% |
| sub-353936_ses-20170611 | 0.524 | 7 | 42.9% | 34 | 73.5% |
| sub-353936_ses-20170617 | 2.878 | 10 | 70.0% | 38 | 50.0% |
| sub-353936_ses-20170618 | 0.703 | 4 | 50.0% | 53 | 75.5% |
| sub-353936_ses-20170619 | 1.636 | 10 | 40.0% | 39 | 61.5% |
| sub-353938_ses-20170612 | 0.902 | 27 | 70.4% | 41 | 87.8% |
| sub-353938_ses-20170614 | 0.680 | 4 | 0.0% | 26 | 65.4% |
| sub-353938_ses-20170616 | 0.623 | 10 | 70.0% | 28 | 100.0% |
| sub-353938_ses-20170623 | 1.246 | 3 | 100.0% | 17 | 94.1% |
| sub-353938_ses-20170624 | 1.009 | 6 | 50.0% | 44 | 97.7% |
| sub-353938_ses-20170625 | 0.446 | 5 | 60.0% | 35 | 97.1% |
| sub-353939_ses-20170112 | 0.470 | 2 | 50.0% | 21 | 85.7% |
| sub-353939_ses-20170113 | 0.628 | 1 | 100.0% | 17 | 58.8% |
| sub-353939_ses-20170114 | 0.548 | 8 | 87.5% | 32 | 90.6% |
| sub-353939_ses-20170115 | 0.857 | 0 | none | 13 | 69.2% |
| sub-353939_ses-20170116 | 0.718 | 1 | 0.0% | 29 | 93.1% |
| sub-359855_ses-20161220 | 1.397 | 6 | 33.3% | 34 | 64.7% |
| sub-359856_ses-20170218 | 2.689 | 3 | 66.7% | 25 | 52.0% |
| sub-359856_ses-20170219 | 0.621 | 4 | 25.0% | 30 | 100.0% |
| sub-359856_ses-20170220 | 0.673 | 5 | 60.0% | 28 | 92.9% |
| sub-359856_ses-20170221 | 1.239 | 0 | none | 15 | 93.3% |
| sub-359856_ses-20170223 | 0.333 | 0 | none | 13 | 92.3% |
| sub-359856_ses-20170224 | 1.419 | 0 | none | 28 | 85.7% |
| sub-359856_ses-20170227 | 1.236 | 1 | 100.0% | 30 | 90.0% |
| sub-359856_ses-20170228 | 1.760 | 0 | none | 30 | 83.3% |
| sub-359856_ses-20170302 | 0.958 | 1 | 100.0% | 16 | 87.5% |
| sub-365938_ses-20171019 | 1.072 | 4 | 25.0% | 18 | 72.2% |
| sub-365938_ses-20171024 | 1.860 | 19 | 78.9% | 36 | 80.6% |
| sub-365938_ses-20171025 | 0.223 | 9 | 66.7% | 37 | 70.3% |
| sub-365939_ses-20171017 | 1.203 | 7 | 57.1% | 27 | 88.9% |
| sub-365939_ses-20171018 | 0.674 | 9 | 55.6% | 46 | 93.5% |
| sub-365939_ses-20171020 | 7.150 | 6 | 16.7% | 24 | 66.7% |
| sub-365942_ses-20170709 | 1.442 | 2 | 100.0% | 34 | 97.1% |
| sub-365942_ses-20170710 | 0.981 | 3 | 66.7% | 46 | 89.1% |
| sub-365942_ses-20170714 | 0.594 | 0 | none | 24 | 91.7% |
| sub-365942_ses-20170715 | 0.752 | 4 | 0.0% | 24 | 79.2% |
| sub-365942_ses-20170717 | 1.110 | 4 | 75.0% | 36 | 91.7% |
| sub-365942_ses-20170718 | 0.799 | 3 | 33.3% | 27 | 81.5% |
| sub-365942_ses-20170719 | 0.662 | 3 | 0.0% | 23 | 60.9% |
| sub-365943_ses-20170708 | 1.024 | 6 | 66.7% | 12 | 75.0% |
| sub-365943_ses-20170719 | 1.035 | 2 | 0.0% | 21 | 76.2% |
| sub-365943_ses-20170720 | 1.422 | 0 | none | 12 | 75.0% |
