# Step 2b's lists, built by rule with no draw (D-320, D-321, D-324, D-325)

Written by `scripts/bio/build_split_lists.py` at `5f4705ae080a96b4a94724cc3ce1aed7d0f913b6` from committed records only, under D-313, D-317, D-319, D-320, D-321, D-324, D-325. Draw: none, every group whole to one list (D-320). The seed 20261208 is kept.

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
| gao2018 |  |  |  |  | 1 |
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
| unseen-trials reserve | `prereg/bio_split_trials_reserve.tsv` | 9 | 3 | 9 | 0 | `5480c4e14f2709b6ab594d5db9e11478b4fa6be6eafd89af3b7021017629f725` |
| unseen-trials reserve | `prereg/bio_split_trials_reserve_map_early.tsv` | 2892 | 9 | 45 | 2892 | `5955d2ee4f0dd9f6706694e537d3180e8662f993a76a9e8b86671b464402bec4` |
| unseen-trials reserve | `prereg/bio_split_trials_reserve_map_late.tsv` | 3850 | 18 | 77 | 3850 | `0a70dca7db830e47cad24fab192a21255f85c1644e8a93c1bb635b7fe0b649af` |
| measure | `prereg/bio_split_measure.tsv` | 476 | 130 | 473 | 0 | `864c6ef6cc4070349637bb22548f43bb93a6bb0ca838288c66ae984002fe838c` |
| outside | `prereg/bio_split_outside.tsv` | 1049 | 350 | 836 | 0 | `21b08a51cf1108df22e0e20bb3bac00c73dbd77bb9fd44129e23695509ccdaa3` |
