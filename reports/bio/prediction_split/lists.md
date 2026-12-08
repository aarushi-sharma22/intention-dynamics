# Step 2b's lists, built by rule with no draw (D-320, D-321)

Written by `scripts/bio/build_split_lists.py` at `05aab58f534fa0ba52e3230fdf4099ed85c37550` from committed records only, under D-313, D-317, D-319, D-320, D-321. Draw: none, every group whole to one list (D-320). The seed 20261208 is kept.

Checks: duplicate_rows 0, sessions_unplaced 0, kim2017_prediction_flies 11, guo2017_reserve_mice 17, map2024_reserve_trials 6742.

Animals by dataset and list. An animal can sit in more than one list when its parts differ, as the rows of each list show.

| dataset | prediction | prediction reserve | unseen-trials reserve | measure | outside |
|---|---|---|---|---|---|
| chen2021 |  |  |  |  | 39 |
| daie2021 |  |  | 2 |  | 8 |
| dandi000121 |  |  |  | 2 | 1 |
| dandi001037 |  |  |  | 12 |  |
| dandi001097 |  |  |  | 26 |  |
| dandi001131 |  |  |  | 10 |  |
| finkelstein2021 |  |  |  | 9 | 9 |
| gao2018 |  |  |  | 1 |  |
| guo2017 |  | 17 | 1 | 13 | 1 |
| inagaki2019 |  |  |  | 14 | 15 |
| kim2017 | 11 |  |  |  | 74 |
| kim2019 |  |  |  | 18 | 124 |
| li2016 |  |  |  | 19 |  |
| map2024 |  |  | 27 | 3 | 28 |
| mussellspires2024 |  |  |  |  | 50 |
| pfc3 |  |  |  | 4 |  |

| list | file | rows | animals | sessions | trials named | SHA-256 |
|---|---|---|---|---|---|---|
| prediction | `prereg/bio_split_prediction.tsv` | 19 | 11 | 19 | 0 | `35457511d571d7db95161323fbdab1ab19262d90d63c74419e50b860b97e3a0f` |
| prediction reserve | `prereg/bio_split_prediction_reserve.tsv` | 97 | 17 | 97 | 0 | `eec5c3473b4f5d8b3e42e47bc86ff50c5b5d1c48efc72405fa1e7c614f1fde00` |
| unseen-trials reserve | `prereg/bio_split_trials_reserve.tsv` | 6751 | 30 | 131 | 6742 | `276868c73596c162a4d0e45cb066fbbdc6773d1a58c802c5d886a2088869f332` |
| measure | `prereg/bio_split_measure.tsv` | 479 | 131 | 476 | 0 | `28e4cf3065037933028fcfe594a7cd62b37d28d4cbdfc61c7b0614b5559fdfaa` |
| outside | `prereg/bio_split_outside.tsv` | 1046 | 349 | 833 | 0 | `dd6d7734fcf33fcc7defeb1c4294b765a9e70bdd70bb37ecdaa3f6251660bf24` |
