# Chen 2021: the audit before any exclusion

Built at commit 9c9de76 by `scripts/bio/audit_chen2021.py` from the processed sessions, blinded at load (CH2, #136). No exclusion rule is applied. Every silenced trial's outcome reads locked in the processed files, and the audit reads outcomes of undisturbed trials only.

135 sessions from 39 mice, 67,655 trials, 24,642 silenced. Tasks: Fully reversed task 41, Reversed contingency task 14, Reversed tactile stimulus task 21, Standard task 59. Units: 9,785 left, 9,953 right, 0 without a hemisphere. Cell types: FS 1,025, pyramidal 18,057, unclassified 656.

## Draft exclusion rules, not applied

- CE5, from Li's E5: non-performing trials, GoodTrials 0. 8,080 trials.
- CE6, from Li's E6: a PhotostimulationType the description lists only as NaN and others. 52 trials.
- CE7, from Li's E7: performing silenced trials with no light measured in the trace. 1 trials.
- CE8, from Li's E8: silenced trials whose trace ends before the light is off. 58 trials.

## The site check

24,590 of 24,642 silenced trials name their hemisphere, left, right or both, from the code's line in the file's description. The others carry a code the description lists only as NaN and others.

## Silencing by site, the median of each session's median measured peak in mW

| site | sessions | median peak (mW) |
|---|---|---|
| alm_left | 135 | 4.43 |
| alm_right | 135 | 4.43 |
| alm_both | 135 | 13.70 |
| other | 0 | none |

## EphusVars, field by field, as the first session holds it

Channels ['aom_input_trace', 'laser_power'] (['voltage input to AOM', 'laser power delivered to tissue (mW)']), sampled every 0.05 ms. Fields and shapes: id [2, 1], idStr [2, 1], idStrDetailed [2, 1], time [130000, 525], timeUnit [1, 1], trial [130000, 525], valueMatrix [260000, 525]. Sessions whose fields differ from the first's: 0.

## Units whose waveform count differs from their spike count (T-C16)

9,209 units in 61 sessions. Every unit is named, with its counts, in `reports/bio/runs/chen_audit.json.gz`, under each session's waveform_mismatch. Per session:

| session | units | units mismatched |
|---|---|---|
| BAYLORGC89_2019_09_26 | 200 | 182 |
| BAYLORGC89_2019_09_27 | 256 | 231 |
| BAYLORGC89_2019_09_30 | 278 | 243 |
| BAYLORGC90_2019_11_18 | 235 | 234 |
| BAYLORGC90_2019_11_20 | 190 | 172 |
| BAYLORGC90_2019_11_21 | 260 | 221 |
| BAYLORGC94_2019_12_04 | 133 | 116 |
| BAYLORGC94_2019_12_05 | 162 | 139 |
| BAYLORGC94_2019_12_06 | 106 | 95 |
| BAYLORGC95_2019_12_13 | 139 | 125 |
| BAYLORGC95_2019_12_16 | 169 | 143 |
| BAYLORGC95_2019_12_19 | 157 | 146 |
| BAYLORGC75_2019_06_08 | 101 | 94 |
| BAYLORGC75_2019_06_09 | 143 | 134 |
| BAYLORGC75_2019_06_10 | 54 | 52 |
| BAYLORGC86_2019_07_25 | 196 | 188 |
| BAYLORGC86_2019_07_26 | 162 | 153 |
| BAYLORGC86_2019_07_27 | 138 | 127 |
| BAYLORGC86_2019_07_31 | 184 | 171 |
| BAYLORGC86_2019_08_01 | 181 | 166 |
| BAYLORGC87_2019_09_09 | 199 | 175 |
| BAYLORGC87_2019_09_10 | 154 | 144 |
| BAYLORGC87_2019_09_12 | 293 | 257 |
| BAYLORGC87_2019_09_13 | 239 | 218 |
| BAYLORGC81_2019_09_18 | 186 | 171 |
| BAYLORGC81_2019_09_20 | 213 | 199 |
| BAYLORGC83_2019_08_19 | 94 | 88 |
| BAYLORGC83_2019_08_22 | 100 | 92 |
| BAYLORGC84_2019_07_23 | 248 | 217 |
| BAYLORGC84_2019_07_24 | 238 | 210 |
| BAYLORGC93_2019_11_27 | 112 | 105 |
| BAYLORGC93_2019_11_28 | 129 | 117 |
| BAYLORGC93_2019_11_29 | 133 | 127 |
| BAYLORGC93_2019_12_02 | 145 | 127 |
| BAYLORGC74_2019_06_20 | 186 | 186 |
| BAYLORGC74_2019_06_21 | 135 | 135 |
| BAYLORGC74_2019_06_22 | 172 | 172 |
| BAYLORGC74_2019_06_25 | 182 | 182 |
| BAYLORGC74_2019_06_26 | 162 | 162 |
| BAYLORGC100_2020_01_14 | 153 | 138 |
| BAYLORGC100_2020_01_15 | 100 | 89 |
| BAYLORGC100_2020_01_17 | 146 | 127 |
| BAYLORGC100_2020_01_20 | 136 | 136 |
| BAYLORGC100_2020_01_21 | 104 | 104 |
| BAYLORGC78_2019_07_01 | 52 | 52 |
| BAYLORGC78_2019_07_03 | 87 | 87 |
| BAYLORGC78_2019_07_04 | 118 | 118 |
| BAYLORGC92_2019_11_05 | 248 | 233 |
| BAYLORGC92_2019_11_06 | 151 | 151 |
| BAYLORGC96_2020_01_23 | 181 | 181 |
| BAYLORGC96_2020_01_24 | 159 | 159 |
| BAYLORGC96_2020_01_27 | 156 | 156 |
| BAYLORGC96_2020_01_28 | 108 | 108 |
| BAYLORGC96_2020_01_30 | 153 | 153 |
| BAYLORGC98_2019_12_23 | 148 | 129 |
| BAYLORGC98_2019_12_25 | 207 | 188 |
| BAYLORGC98_2019_12_26 | 151 | 130 |
| BAYLORGC99_2019_12_26 | 177 | 157 |
| BAYLORGC99_2019_12_27 | 146 | 136 |
| BAYLORGC99_2019_12_31 | 173 | 155 |
| BAYLORGC99_2020_01_01 | 122 | 106 |

## CueTime

t_go is CueTime's first column where it is set. The second column is set on every trial and equals the first wherever the first is set, a duplicate. Trials where only the second is set: 8,080. Trials where the two differ: 0 (T-C15).

## Photostimulation location, as the metadata states it

- left ALM right ALM

## Per session

Units are left / right / without a hemisphere. Silenced by site is left / right / both / other. The training pool is the undisturbed correct performing trials. Draft rules are CE5 / CE6 / CE7 / CE8. StimTrials disagrees counts the trials whose StimTrials row disagrees with a nonzero code.

| session | mouse | task | units | trials | silenced | silenced by site | site readable | training pool | draft rules | StimTrials disagrees |
|---|---|---|---|---|---|---|---|---|---|---|
| BAYLORGC85_2019_08_02 | BAYLORGC85 | Fully reversed task | 57 / 99 / 0 | 525 | 195 | 61 / 60 / 74 / 0 | 195 | 243 | 52 / 0 / 0 / 1 | 0 |
| BAYLORGC85_2019_08_03 | BAYLORGC85 | Fully reversed task | 83 / 30 / 0 | 641 | 243 | 77 / 89 / 77 / 0 | 243 | 317 | 32 / 0 / 0 / 1 | 0 |
| BAYLORGC85_2019_08_05 | BAYLORGC85 | Fully reversed task | 101 / 48 / 0 | 511 | 198 | 60 / 67 / 70 / 1 | 197 | 267 | 13 / 1 / 1 / 2 | 1 |
| BAYLORGC85_2019_08_08 | BAYLORGC85 | Fully reversed task | 75 / 68 / 0 | 511 | 204 | 65 / 76 / 63 / 0 | 204 | 267 | 21 / 0 / 0 / 1 | 0 |
| BAYLORGC88_2019_08_26 | BAYLORGC88 | Fully reversed task | 74 / 68 / 0 | 548 | 199 | 68 / 67 / 64 / 0 | 199 | 224 | 59 / 0 / 0 / 1 | 0 |
| BAYLORGC88_2019_08_27 | BAYLORGC88 | Fully reversed task | 66 / 58 / 0 | 590 | 208 | 62 / 79 / 67 / 0 | 208 | 247 | 50 / 0 / 0 / 1 | 0 |
| BAYLORGC89_2019_09_26 | BAYLORGC89 | Fully reversed task | 82 / 118 / 0 | 531 | 195 | 59 / 64 / 72 / 0 | 195 | 221 | 50 / 0 / 0 / 1 | 0 |
| BAYLORGC89_2019_09_27 | BAYLORGC89 | Fully reversed task | 119 / 137 / 0 | 476 | 169 | 48 / 61 / 60 / 0 | 169 | 205 | 57 / 0 / 0 / 1 | 0 |
| BAYLORGC89_2019_09_30 | BAYLORGC89 | Fully reversed task | 137 / 141 / 0 | 571 | 217 | 73 / 70 / 74 / 0 | 217 | 276 | 36 / 0 / 0 / 0 | 0 |
| BAYLORGC90_2019_11_18 | BAYLORGC90 | Fully reversed task | 98 / 137 / 0 | 813 | 288 | 100 / 89 / 99 / 0 | 288 | 316 | 68 / 0 / 0 / 0 | 0 |
| BAYLORGC90_2019_11_20 | BAYLORGC90 | Fully reversed task | 123 / 67 / 0 | 730 | 274 | 86 / 92 / 96 / 0 | 274 | 304 | 74 / 0 / 0 / 0 | 0 |
| BAYLORGC90_2019_11_21 | BAYLORGC90 | Fully reversed task | 124 / 136 / 0 | 639 | 250 | 65 / 68 / 66 / 51 | 199 | 202 | 162 / 51 / 0 / 0 | 0 |
| BAYLORGC94_2019_12_04 | BAYLORGC94 | Fully reversed task | 55 / 78 / 0 | 467 | 154 | 50 / 49 / 55 / 0 | 154 | 152 | 87 / 0 / 0 / 0 | 0 |
| BAYLORGC94_2019_12_05 | BAYLORGC94 | Fully reversed task | 78 / 84 / 0 | 277 | 95 | 31 / 34 / 30 / 0 | 95 | 97 | 43 / 0 / 0 / 0 | 0 |
| BAYLORGC94_2019_12_06 | BAYLORGC94 | Fully reversed task | 41 / 65 / 0 | 529 | 177 | 61 / 64 / 52 / 0 | 177 | 149 | 102 / 0 / 0 / 0 | 0 |
| BAYLORGC95_2019_12_13 | BAYLORGC95 | Standard task | 88 / 51 / 0 | 369 | 142 | 42 / 50 / 50 / 0 | 142 | 116 | 16 / 0 / 0 / 0 | 0 |
| BAYLORGC95_2019_12_16 | BAYLORGC95 | Standard task | 100 / 69 / 0 | 260 | 86 | 27 / 32 / 27 / 0 | 86 | 75 | 48 / 0 / 0 / 0 | 0 |
| BAYLORGC95_2019_12_19 | BAYLORGC95 | Standard task | 76 / 81 / 0 | 207 | 81 | 24 / 30 / 27 / 0 | 81 | 58 | 17 / 0 / 0 / 0 | 0 |
| BAYLORGC12_2018_04_03 | BAYLORGC12 | Standard task | 58 / 50 / 0 | 534 | 192 | 55 / 73 / 64 / 0 | 192 | 239 | 45 / 0 / 0 / 0 | 0 |
| BAYLORGC12_2018_04_04 | BAYLORGC12 | Standard task | 72 / 35 / 0 | 559 | 208 | 64 / 71 / 73 / 0 | 208 | 180 | 176 / 0 / 0 / 0 | 0 |
| BAYLORGC12_2018_04_05 | BAYLORGC12 | Standard task | 34 / 55 / 0 | 408 | 157 | 51 / 52 / 54 / 0 | 157 | 173 | 18 / 0 / 0 / 0 | 0 |
| BAYLORGC12_2018_04_06 | BAYLORGC12 | Standard task | 42 / 15 / 0 | 557 | 227 | 78 / 81 / 68 / 0 | 227 | 242 | 14 / 0 / 0 / 0 | 0 |
| BAYLORGC15_2018_05_07 | BAYLORGC15 | Standard task | 48 / 44 / 0 | 491 | 164 | 55 / 54 / 55 / 0 | 164 | 186 | 116 / 0 / 0 / 0 | 0 |
| BAYLORGC15_2018_05_08 | BAYLORGC15 | Standard task | 54 / 67 / 0 | 560 | 203 | 69 / 72 / 62 / 0 | 203 | 145 | 165 / 0 / 0 / 1 | 0 |
| BAYLORGC15_2018_05_09 | BAYLORGC15 | Standard task | 62 / 64 / 0 | 518 | 179 | 58 / 58 / 63 / 0 | 179 | 161 | 169 / 0 / 0 / 0 | 0 |
| BAYLORGC15_2018_05_10 | BAYLORGC15 | Standard task | 63 / 53 / 0 | 488 | 165 | 54 / 53 / 58 / 0 | 165 | 147 | 169 / 0 / 0 / 0 | 0 |
| BAYLORGC15_2018_05_11 | BAYLORGC15 | Standard task | 65 / 54 / 0 | 532 | 199 | 58 / 75 / 66 / 0 | 199 | 235 | 25 / 0 / 0 / 0 | 0 |
| BAYLORGC17_2018_06_08 | BAYLORGC17 | Standard task | 78 / 65 / 0 | 470 | 185 | 56 / 61 / 68 / 0 | 185 | 198 | 30 / 0 / 0 / 0 | 0 |
| BAYLORGC17_2018_06_11 | BAYLORGC17 | Standard task | 94 / 78 / 0 | 476 | 183 | 50 / 71 / 62 / 0 | 183 | 120 | 180 / 0 / 0 / 1 | 0 |
| BAYLORGC18_2018_05_31 | BAYLORGC18 | Standard task | 80 / 80 / 0 | 541 | 208 | 65 / 72 / 71 / 0 | 208 | 193 | 129 / 0 / 0 / 0 | 0 |
| BAYLORGC19_2018_06_20 | BAYLORGC19 | Standard task | 59 / 63 / 0 | 470 | 174 | 57 / 58 / 59 / 0 | 174 | 170 | 106 / 0 / 0 / 0 | 0 |
| BAYLORGC19_2018_06_21 | BAYLORGC19 | Standard task | 37 / 55 / 0 | 370 | 114 | 32 / 43 / 39 / 0 | 114 | 93 | 146 / 0 / 0 / 2 | 0 |
| BAYLORGC19_2018_06_22 | BAYLORGC19 | Standard task | 49 / 52 / 0 | 523 | 210 | 68 / 78 / 64 / 0 | 210 | 201 | 19 / 0 / 0 / 0 | 0 |
| BAYLORGC4_2018_03_20 | BAYLORGC4 | Standard task | 63 / 56 / 0 | 530 | 199 | 56 / 75 / 68 / 0 | 199 | 236 | 27 / 0 / 0 / 0 | 0 |
| BAYLORGC4_2018_03_21 | BAYLORGC4 | Standard task | 43 / 53 / 0 | 557 | 221 | 71 / 83 / 67 / 0 | 221 | 240 | 30 / 0 / 0 / 1 | 0 |
| BAYLORGC4_2018_03_22 | BAYLORGC4 | Standard task | 66 / 38 / 0 | 552 | 217 | 71 / 73 / 73 / 0 | 217 | 266 | 19 / 0 / 0 / 1 | 0 |
| BAYLORGC4_2018_03_23 | BAYLORGC4 | Standard task | 43 / 59 / 0 | 569 | 217 | 66 / 76 / 75 / 0 | 217 | 279 | 20 / 0 / 0 / 1 | 0 |
| BAYLORGC4_2018_03_25 | BAYLORGC4 | Standard task | 36 / 21 / 0 | 527 | 203 | 59 / 78 / 66 / 0 | 203 | 271 | 9 / 0 / 0 / 1 | 0 |
| BAYLORGC21_2018_07_18 | BAYLORGC21 | Standard task | 98 / 104 / 0 | 531 | 195 | 55 / 74 / 66 / 0 | 195 | 231 | 36 / 0 / 0 / 0 | 0 |
| BAYLORGC21_2018_07_19 | BAYLORGC21 | Standard task | 87 / 84 / 0 | 519 | 196 | 67 / 63 / 66 / 0 | 196 | 185 | 73 / 0 / 0 / 0 | 0 |
| BAYLORGC21_2018_07_20 | BAYLORGC21 | Standard task | 58 / 72 / 0 | 544 | 206 | 64 / 70 / 72 / 0 | 206 | 269 | 24 / 0 / 0 / 0 | 0 |
| BAYLORGC22_2018_07_25 | BAYLORGC22 | Standard task | 71 / 74 / 0 | 444 | 165 | 55 / 54 / 56 / 0 | 165 | 193 | 34 / 0 / 0 / 0 | 0 |
| BAYLORGC22_2018_07_27 | BAYLORGC22 | Standard task | 46 / 39 / 0 | 472 | 179 | 59 / 60 / 60 / 0 | 179 | 206 | 36 / 0 / 0 / 0 | 0 |
| BAYLORGC22_2018_07_28 | BAYLORGC22 | Standard task | 45 / 96 / 0 | 527 | 198 | 64 / 69 / 65 / 0 | 198 | 218 | 62 / 0 / 0 / 0 | 0 |
| BAYLORGC26_2018_10_24 | BAYLORGC26 | Standard task | 88 / 108 / 0 | 493 | 188 | 62 / 62 / 64 / 0 | 188 | 206 | 29 / 0 / 0 / 0 | 0 |
| BAYLORGC26_2018_10_25 | BAYLORGC26 | Standard task | 80 / 77 / 0 | 477 | 169 | 53 / 59 / 57 / 0 | 169 | 184 | 71 / 0 / 0 / 0 | 0 |
| BAYLORGC26_2018_10_26 | BAYLORGC26 | Standard task | 89 / 60 / 0 | 527 | 161 | 49 / 59 / 53 / 0 | 161 | 157 | 137 / 0 / 0 / 1 | 0 |
| BAYLORGC50_2018_12_06 | BAYLORGC50 | Standard task | 78 / 61 / 0 | 531 | 190 | 54 / 72 / 64 / 0 | 190 | 236 | 65 / 0 / 0 / 0 | 0 |
| BAYLORGC50_2018_12_07 | BAYLORGC50 | Standard task | 106 / 115 / 0 | 688 | 256 | 87 / 89 / 80 / 0 | 256 | 226 | 107 / 0 / 0 / 0 | 0 |
| BAYLORGC50_2018_12_11 | BAYLORGC50 | Standard task | 85 / 86 / 0 | 870 | 348 | 113 / 116 / 119 / 0 | 348 | 412 | 19 / 0 / 0 / 2 | 0 |
| BAYLORGC50_2018_12_13 | BAYLORGC50 | Standard task | 82 / 86 / 0 | 648 | 253 | 77 / 89 / 87 / 0 | 253 | 332 | 23 / 0 / 0 / 0 | 0 |
| BAYLORGC13_2018_04_23 | BAYLORGC13 | Standard task | 71 / 43 / 0 | 450 | 178 | 60 / 66 / 52 / 0 | 178 | 142 | 176 / 0 / 0 / 0 | 0 |
| BAYLORGC13_2018_04_25 | BAYLORGC13 | Standard task | 44 / 27 / 0 | 538 | 197 | 67 / 63 / 67 / 0 | 197 | 112 | 327 / 0 / 0 / 0 | 0 |
| BAYLORGC25_2018_09_17 | BAYLORGC25 | Standard task | 82 / 101 / 0 | 520 | 190 | 60 / 68 / 62 / 0 | 190 | 196 | 16 / 0 / 0 / 0 | 0 |
| BAYLORGC25_2018_09_21 | BAYLORGC25 | Standard task | 24 / 92 / 0 | 419 | 159 | 54 / 49 / 56 / 0 | 159 | 116 | 128 / 0 / 0 / 1 | 0 |
| BAYLORGC72_2019_05_10 | BAYLORGC72 | Standard task | 46 / 70 / 0 | 427 | 150 | 49 / 56 / 45 / 0 | 150 | 159 | 62 / 0 / 0 / 0 | 0 |
| BAYLORGC72_2019_05_14 | BAYLORGC72 | Standard task | 41 / 56 / 0 | 581 | 213 | 64 / 67 / 82 / 0 | 213 | 236 | 45 / 0 / 0 / 0 | 0 |
| BAYLORGC72_2019_05_15 | BAYLORGC72 | Standard task | 35 / 47 / 0 | 528 | 186 | 68 / 58 / 60 / 0 | 186 | 191 | 48 / 0 / 0 / 0 | 0 |
| BAYLORGC75_2019_06_08 | BAYLORGC75 | Standard task | 51 / 50 / 0 | 478 | 170 | 53 / 58 / 59 / 0 | 170 | 153 | 45 / 0 / 0 / 0 | 0 |
| BAYLORGC75_2019_06_09 | BAYLORGC75 | Standard task | 66 / 77 / 0 | 446 | 165 | 53 / 60 / 52 / 0 | 165 | 117 | 68 / 0 / 0 / 1 | 0 |
| BAYLORGC75_2019_06_10 | BAYLORGC75 | Standard task | 25 / 29 / 0 | 485 | 165 | 55 / 56 / 54 / 0 | 165 | 143 | 77 / 0 / 0 / 0 | 0 |
| BAYLORGC86_2019_07_25 | BAYLORGC86 | Standard task | 137 / 59 / 0 | 460 | 185 | 58 / 60 / 67 / 0 | 185 | 204 | 20 / 0 / 0 / 0 | 0 |
| BAYLORGC86_2019_07_26 | BAYLORGC86 | Standard task | 104 / 58 / 0 | 362 | 139 | 42 / 53 / 44 / 0 | 139 | 163 | 33 / 0 / 0 / 0 | 0 |
| BAYLORGC86_2019_07_27 | BAYLORGC86 | Standard task | 74 / 64 / 0 | 284 | 91 | 32 / 29 / 30 / 0 | 91 | 127 | 20 / 0 / 0 / 0 | 0 |
| BAYLORGC86_2019_07_31 | BAYLORGC86 | Standard task | 80 / 104 / 0 | 478 | 181 | 61 / 60 / 60 / 0 | 181 | 240 | 20 / 0 / 0 / 1 | 0 |
| BAYLORGC86_2019_08_01 | BAYLORGC86 | Standard task | 95 / 86 / 0 | 480 | 182 | 51 / 69 / 62 / 0 | 182 | 256 | 17 / 0 / 0 / 0 | 0 |
| BAYLORGC87_2019_09_09 | BAYLORGC87 | Standard task | 97 / 102 / 0 | 453 | 153 | 57 / 48 / 48 / 0 | 153 | 181 | 62 / 0 / 0 / 0 | 0 |
| BAYLORGC87_2019_09_10 | BAYLORGC87 | Standard task | 64 / 90 / 0 | 790 | 255 | 80 / 89 / 86 / 0 | 255 | 333 | 51 / 0 / 0 / 1 | 0 |
| BAYLORGC87_2019_09_12 | BAYLORGC87 | Standard task | 134 / 159 / 0 | 568 | 204 | 65 / 74 / 65 / 0 | 204 | 300 | 21 / 0 / 0 / 1 | 0 |
| BAYLORGC87_2019_09_13 | BAYLORGC87 | Standard task | 128 / 111 / 0 | 569 | 196 | 63 / 70 / 63 / 0 | 196 | 296 | 36 / 0 / 0 / 1 | 0 |
| BAYLORGC79_2019_06_12 | BAYLORGC79 | Fully reversed task | 78 / 84 / 0 | 521 | 193 | 55 / 74 / 64 / 0 | 193 | 226 | 98 / 0 / 0 / 0 | 0 |
| BAYLORGC79_2019_06_14 | BAYLORGC79 | Fully reversed task | 65 / 88 / 0 | 548 | 195 | 61 / 72 / 62 / 0 | 195 | 233 | 22 / 0 / 0 / 0 | 0 |
| BAYLORGC79_2019_06_15 | BAYLORGC79 | Fully reversed task | 68 / 79 / 0 | 473 | 177 | 60 / 58 / 59 / 0 | 177 | 168 | 72 / 0 / 0 / 1 | 0 |
| BAYLORGC79_2019_06_18 | BAYLORGC79 | Fully reversed task | 81 / 73 / 0 | 545 | 195 | 61 / 67 / 67 / 0 | 195 | 195 | 48 / 0 / 0 / 2 | 0 |
| BAYLORGC79_2019_06_20 | BAYLORGC79 | Fully reversed task | 105 / 71 / 0 | 493 | 191 | 57 / 66 / 68 / 0 | 191 | 172 | 54 / 0 / 0 / 1 | 0 |
| BAYLORGC80_2019_07_07 | BAYLORGC80 | Fully reversed task | 89 / 72 / 0 | 591 | 221 | 67 / 77 / 77 / 0 | 221 | 233 | 41 / 0 / 0 / 0 | 0 |
| BAYLORGC80_2019_07_08 | BAYLORGC80 | Fully reversed task | 70 / 67 / 0 | 529 | 199 | 60 / 64 / 75 / 0 | 199 | 227 | 27 / 0 / 0 / 1 | 0 |
| BAYLORGC80_2019_07_10 | BAYLORGC80 | Fully reversed task | 75 / 81 / 0 | 629 | 221 | 70 / 78 / 73 / 0 | 221 | 243 | 49 / 0 / 0 / 3 | 0 |
| BAYLORGC80_2019_07_11 | BAYLORGC80 | Fully reversed task | 85 / 48 / 0 | 602 | 226 | 71 / 78 / 77 / 0 | 226 | 234 | 62 / 0 / 0 / 0 | 0 |
| BAYLORGC80_2019_07_12 | BAYLORGC80 | Fully reversed task | 43 / 22 / 0 | 514 | 182 | 60 / 61 / 61 / 0 | 182 | 189 | 91 / 0 / 0 / 0 | 0 |
| BAYLORGC80_2019_07_13 | BAYLORGC80 | Fully reversed task | 86 / 42 / 0 | 573 | 205 | 61 / 65 / 79 / 0 | 205 | 208 | 80 / 0 / 0 / 0 | 0 |
| BAYLORGC81_2019_09_16 | BAYLORGC81 | Fully reversed task | 80 / 72 / 0 | 552 | 173 | 56 / 59 / 58 / 0 | 173 | 209 | 99 / 0 / 0 / 0 | 0 |
| BAYLORGC81_2019_09_17 | BAYLORGC81 | Fully reversed task | 64 / 95 / 0 | 425 | 156 | 57 / 50 / 49 / 0 | 156 | 152 | 126 / 0 / 0 / 1 | 0 |
| BAYLORGC81_2019_09_18 | BAYLORGC81 | Fully reversed task | 56 / 130 / 0 | 407 | 140 | 46 / 46 / 48 / 0 | 140 | 158 | 55 / 0 / 0 / 0 | 0 |
| BAYLORGC81_2019_09_20 | BAYLORGC81 | Fully reversed task | 80 / 133 / 0 | 445 | 131 | 44 / 48 / 39 / 0 | 131 | 143 | 120 / 0 / 0 / 0 | 0 |
| BAYLORGC83_2019_08_14 | BAYLORGC83 | Fully reversed task | 70 / 57 / 0 | 749 | 278 | 91 / 91 / 96 / 0 | 278 | 361 | 71 / 0 / 0 / 1 | 0 |
| BAYLORGC83_2019_08_15 | BAYLORGC83 | Fully reversed task | 48 / 71 / 0 | 586 | 204 | 79 / 62 / 63 / 0 | 204 | 277 | 71 / 0 / 0 / 0 | 0 |
| BAYLORGC83_2019_08_16 | BAYLORGC83 | Fully reversed task | 62 / 54 / 0 | 761 | 272 | 90 / 89 / 93 / 0 | 272 | 323 | 60 / 0 / 0 / 0 | 0 |
| BAYLORGC83_2019_08_19 | BAYLORGC83 | Fully reversed task | 64 / 30 / 0 | 693 | 278 | 86 / 104 / 88 / 0 | 278 | 318 | 16 / 0 / 0 / 0 | 0 |
| BAYLORGC83_2019_08_22 | BAYLORGC83 | Fully reversed task | 49 / 51 / 0 | 635 | 234 | 70 / 73 / 91 / 0 | 234 | 303 | 39 / 0 / 0 / 0 | 0 |
| BAYLORGC84_2019_07_16 | BAYLORGC84 | Fully reversed task | 89 / 87 / 0 | 596 | 222 | 89 / 65 / 68 / 0 | 222 | 278 | 63 / 0 / 0 / 2 | 0 |
| BAYLORGC84_2019_07_17 | BAYLORGC84 | Fully reversed task | 80 / 83 / 0 | 494 | 198 | 66 / 73 / 59 / 0 | 198 | 247 | 19 / 0 / 0 / 1 | 0 |
| BAYLORGC84_2019_07_18 | BAYLORGC84 | Fully reversed task | 102 / 68 / 0 | 544 | 193 | 61 / 69 / 63 / 0 | 193 | 290 | 19 / 0 / 0 / 0 | 0 |
| BAYLORGC84_2019_07_19 | BAYLORGC84 | Fully reversed task | 83 / 80 / 0 | 571 | 218 | 86 / 65 / 67 / 0 | 218 | 294 | 22 / 0 / 0 / 0 | 0 |
| BAYLORGC84_2019_07_23 | BAYLORGC84 | Fully reversed task | 127 / 121 / 0 | 563 | 207 | 73 / 64 / 70 / 0 | 207 | 265 | 32 / 0 / 0 / 0 | 0 |
| BAYLORGC84_2019_07_24 | BAYLORGC84 | Fully reversed task | 118 / 120 / 0 | 659 | 262 | 82 / 87 / 93 / 0 | 262 | 318 | 18 / 0 / 0 / 0 | 0 |
| BAYLORGC93_2019_11_27 | BAYLORGC93 | Standard task | 57 / 55 / 0 | 586 | 208 | 66 / 72 / 70 / 0 | 208 | 204 | 40 / 0 / 0 / 0 | 0 |
| BAYLORGC93_2019_11_28 | BAYLORGC93 | Standard task | 51 / 78 / 0 | 489 | 192 | 60 / 61 / 71 / 0 | 192 | 175 | 24 / 0 / 0 / 0 | 0 |
| BAYLORGC93_2019_11_29 | BAYLORGC93 | Standard task | 43 / 90 / 0 | 695 | 236 | 81 / 74 / 81 / 0 | 236 | 240 | 101 / 0 / 0 / 0 | 0 |
| BAYLORGC93_2019_12_02 | BAYLORGC93 | Standard task | 67 / 78 / 0 | 436 | 148 | 42 / 53 / 53 / 0 | 148 | 137 | 77 / 0 / 0 / 0 | 0 |
| BAYLORGC61_2019_02_21 | BAYLORGC61 | Reversed contingency task | 44 / 51 / 0 | 373 | 137 | 42 / 50 / 45 / 0 | 137 | 109 | 23 / 0 / 0 / 0 | 0 |
| BAYLORGC61_2019_02_23 | BAYLORGC61 | Reversed contingency task | 57 / 80 / 0 | 312 | 111 | 35 / 37 / 39 / 0 | 111 | 106 | 35 / 0 / 0 / 1 | 0 |
| BAYLORGC69_2019_04_22 | BAYLORGC69 | Reversed contingency task | 42 / 39 / 0 | 508 | 178 | 53 / 67 / 58 / 0 | 178 | 113 | 116 / 0 / 0 / 1 | 0 |
| BAYLORGC71_2019_04_26 | BAYLORGC71 | Reversed contingency task | 76 / 88 / 0 | 482 | 180 | 62 / 59 / 59 / 0 | 180 | 188 | 19 / 0 / 0 / 1 | 0 |
| BAYLORGC71_2019_04_29 | BAYLORGC71 | Reversed contingency task | 98 / 80 / 0 | 645 | 223 | 71 / 79 / 73 / 0 | 223 | 275 | 54 / 0 / 0 / 1 | 0 |
| BAYLORGC71_2019_05_01 | BAYLORGC71 | Reversed contingency task | 47 / 60 / 0 | 529 | 200 | 59 / 63 / 78 / 0 | 200 | 168 | 19 / 0 / 0 / 2 | 0 |
| BAYLORGC74_2019_06_20 | BAYLORGC74 | Reversed contingency task | 81 / 105 / 0 | 579 | 191 | 62 / 68 / 61 / 0 | 191 | 206 | 96 / 0 / 0 / 0 | 0 |
| BAYLORGC74_2019_06_21 | BAYLORGC74 | Reversed contingency task | 56 / 79 / 0 | 502 | 153 | 51 / 48 / 54 / 0 | 153 | 129 | 205 / 0 / 0 / 0 | 0 |
| BAYLORGC74_2019_06_22 | BAYLORGC74 | Reversed contingency task | 95 / 77 / 0 | 519 | 181 | 60 / 58 / 63 / 0 | 181 | 167 | 114 / 0 / 0 / 1 | 0 |
| BAYLORGC74_2019_06_25 | BAYLORGC74 | Reversed contingency task | 122 / 60 / 0 | 704 | 272 | 89 / 88 / 95 / 0 | 272 | 288 | 55 / 0 / 0 / 2 | 0 |
| BAYLORGC74_2019_06_26 | BAYLORGC74 | Reversed contingency task | 66 / 96 / 0 | 540 | 174 | 54 / 62 / 58 / 0 | 174 | 130 | 188 / 0 / 0 / 0 | 0 |
| BAYLORGC100_2020_01_14 | BAYLORGC100 | Reversed tactile stimulus task | 62 / 91 / 0 | 291 | 101 | 28 / 37 / 36 / 0 | 101 | 134 | 31 / 0 / 0 / 0 | 0 |
| BAYLORGC100_2020_01_15 | BAYLORGC100 | Reversed tactile stimulus task | 43 / 57 / 0 | 351 | 129 | 39 / 44 / 46 / 0 | 129 | 167 | 29 / 0 / 0 / 0 | 0 |
| BAYLORGC100_2020_01_17 | BAYLORGC100 | Reversed tactile stimulus task | 49 / 97 / 0 | 330 | 122 | 35 / 47 / 40 / 0 | 122 | 160 | 16 / 0 / 0 / 0 | 0 |
| BAYLORGC100_2020_01_20 | BAYLORGC100 | Reversed tactile stimulus task | 56 / 80 / 0 | 329 | 122 | 34 / 47 / 41 / 0 | 122 | 154 | 20 / 0 / 0 / 0 | 0 |
| BAYLORGC100_2020_01_21 | BAYLORGC100 | Reversed tactile stimulus task | 51 / 53 / 0 | 376 | 140 | 39 / 51 / 50 / 0 | 140 | 167 | 30 / 0 / 0 / 0 | 0 |
| BAYLORGC78_2019_07_01 | BAYLORGC78 | Reversed contingency task | 24 / 28 / 0 | 258 | 91 | 34 / 30 / 27 / 0 | 91 | 107 | 24 / 0 / 0 / 0 | 0 |
| BAYLORGC78_2019_07_03 | BAYLORGC78 | Reversed contingency task | 51 / 36 / 0 | 247 | 88 | 28 / 33 / 27 / 0 | 88 | 87 | 45 / 0 / 0 / 1 | 0 |
| BAYLORGC78_2019_07_04 | BAYLORGC78 | Reversed contingency task | 59 / 59 / 0 | 218 | 77 | 21 / 26 / 30 / 0 | 77 | 83 | 28 / 0 / 0 / 0 | 0 |
| BAYLORGC91_2019_10_02 | BAYLORGC91 | Reversed tactile stimulus task | 67 / 44 / 0 | 592 | 206 | 60 / 78 / 68 / 0 | 206 | 285 | 65 / 0 / 0 / 0 | 0 |
| BAYLORGC91_2019_10_03 | BAYLORGC91 | Reversed tactile stimulus task | 48 / 76 / 0 | 611 | 226 | 67 / 86 / 73 / 0 | 226 | 307 | 41 / 0 / 0 / 1 | 0 |
| BAYLORGC92_2019_11_05 | BAYLORGC92 | Reversed tactile stimulus task | 72 / 176 / 0 | 708 | 263 | 85 / 89 / 89 / 0 | 263 | 275 | 29 / 0 / 0 / 0 | 0 |
| BAYLORGC92_2019_11_06 | BAYLORGC92 | Reversed tactile stimulus task | 85 / 66 / 0 | 637 | 217 | 72 / 78 / 67 / 0 | 217 | 281 | 43 / 0 / 0 / 2 | 0 |
| BAYLORGC96_2020_01_23 | BAYLORGC96 | Reversed tactile stimulus task | 92 / 89 / 0 | 363 | 124 | 39 / 43 / 42 / 0 | 124 | 100 | 57 / 0 / 0 / 0 | 0 |
| BAYLORGC96_2020_01_24 | BAYLORGC96 | Reversed tactile stimulus task | 72 / 87 / 0 | 345 | 115 | 34 / 43 / 38 / 0 | 115 | 119 | 48 / 0 / 0 / 0 | 0 |
| BAYLORGC96_2020_01_27 | BAYLORGC96 | Reversed tactile stimulus task | 81 / 75 / 0 | 295 | 96 | 30 / 36 / 30 / 0 | 96 | 105 | 27 / 0 / 0 / 0 | 0 |
| BAYLORGC96_2020_01_28 | BAYLORGC96 | Reversed tactile stimulus task | 66 / 42 / 0 | 325 | 122 | 40 / 47 / 35 / 0 | 122 | 48 | 28 / 0 / 0 / 0 | 0 |
| BAYLORGC96_2020_01_30 | BAYLORGC96 | Reversed tactile stimulus task | 81 / 72 / 0 | 267 | 94 | 22 / 37 / 35 / 0 | 94 | 82 | 26 / 0 / 0 / 1 | 0 |
| BAYLORGC98_2019_12_23 | BAYLORGC98 | Reversed tactile stimulus task | 90 / 58 / 0 | 328 | 126 | 41 / 47 / 38 / 0 | 126 | 115 | 17 / 0 / 0 / 0 | 0 |
| BAYLORGC98_2019_12_25 | BAYLORGC98 | Reversed tactile stimulus task | 91 / 116 / 0 | 375 | 119 | 36 / 44 / 39 / 0 | 119 | 103 | 87 / 0 / 0 / 0 | 0 |
| BAYLORGC98_2019_12_26 | BAYLORGC98 | Reversed tactile stimulus task | 79 / 72 / 0 | 314 | 95 | 31 / 34 / 30 / 0 | 95 | 103 | 40 / 0 / 0 / 0 | 0 |
| BAYLORGC99_2019_12_26 | BAYLORGC99 | Reversed tactile stimulus task | 82 / 95 / 0 | 384 | 156 | 49 / 52 / 55 / 0 | 156 | 156 | 23 / 0 / 0 / 1 | 0 |
| BAYLORGC99_2019_12_27 | BAYLORGC99 | Reversed tactile stimulus task | 98 / 48 / 0 | 400 | 149 | 49 / 48 / 52 / 0 | 149 | 142 | 23 / 0 / 0 / 1 | 0 |
| BAYLORGC99_2019_12_31 | BAYLORGC99 | Reversed tactile stimulus task | 106 / 67 / 0 | 375 | 129 | 44 / 46 / 39 / 0 | 129 | 102 | 57 / 0 / 0 / 1 | 0 |
| BAYLORGC99_2020_01_01 | BAYLORGC99 | Reversed tactile stimulus task | 27 / 95 / 0 | 325 | 117 | 36 / 42 / 39 / 0 | 117 | 111 | 19 / 0 / 0 / 2 | 0 |
