# Inagaki fit, stage 1: the analysis set

Built on 2026-10-22 at commit d199a0f by `scripts/bio/run_inagaki_fit.py`, through `intention.bio.fit.analysis_set`, on the plan tagged prereg-bio1-v1 as Amendment 1 amends it (D-128, D-129, #128). Every session is read through `format.read_session`, so every silenced trial's outcome reads locked.

Each column from E1 to decision 7 counts the trials a step removes that no earlier step removed, so a session's counts sum to its trials. The last four columns are the trials left: the undisturbed correct and incorrect trials, and the silenced trials at 0.2 and 0.3 mW in the fit half and the score half of the held-out list.

- E1: outcome unknown (T-I08).
- E2: stimulus label _no_sound (T-I10).
- E3: 0.05 mW (T-I25).
- E4: sample-period stimulation (T-I10).
- E5 to E8, S1: Li's rules, none here.
- not behaved: undisturbed, neither correct nor incorrect (D-89).
- early lick: silenced, early lick, so no inferred light off (D-82).
- no light off: silenced, no inferred light off for another reason (D-38).
- delay: delay not 2 s (section 2, T-I17).
- decision 5: fewer than 40 units recording.
- decision 7: silenced at 0.1 mW, the sensitivity set.

| session | trials | E1 | E2 | E3 | E4 | E5 to E8, S1 | not behaved | early lick | no light off | delay | decision 5 | decision 7 | correct | incorrect | fit half | score half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HI102_082216 | 369 | 0 | 34 | 0 | 26 | 0 | 104 | 0 | 0 | 205 | 0 | 0 | 0 | 0 | 0 | 0 |
| HI102_082316 | 466 | 0 | 35 | 0 | 42 | 0 | 112 | 0 | 0 | 277 | 0 | 0 | 0 | 0 | 0 | 0 |
| HI102_082416 | 537 | 0 | 45 | 0 | 43 | 0 | 127 | 0 | 0 | 322 | 0 | 0 | 0 | 0 | 0 | 0 |
| HI107_083016 | 218 | 11 | 18 | 0 | 18 | 0 | 47 | 0 | 0 | 124 | 0 | 0 | 0 | 0 | 0 | 0 |
| HI107_083116 | 326 | 1 | 28 | 0 | 27 | 0 | 21 | 0 | 0 | 249 | 0 | 0 | 0 | 0 | 0 | 0 |
| HI124_020617 | 489 | 0 | 0 | 35 | 0 | 0 | 47 | 5 | 0 | 1 | 401 | 0 | 0 | 0 | 0 | 0 |
| HI124_020717 | 360 | 0 | 0 | 15 | 0 | 0 | 38 | 2 | 0 | 0 | 305 | 0 | 0 | 0 | 0 | 0 |
| HI124_020817 | 489 | 0 | 0 | 0 | 0 | 0 | 58 | 13 | 0 | 0 | 418 | 0 | 0 | 0 | 0 | 0 |
| HI124_020917 | 366 | 0 | 0 | 0 | 0 | 0 | 51 | 2 | 0 | 0 | 313 | 0 | 0 | 0 | 0 | 0 |
| HI125_022817 | 525 | 0 | 0 | 0 | 0 | 0 | 28 | 4 | 0 | 0 | 493 | 0 | 0 | 0 | 0 | 0 |
| HI125_030117 | 477 | 1 | 0 | 0 | 0 | 0 | 32 | 2 | 0 | 0 | 442 | 0 | 0 | 0 | 0 | 0 |
| HI125_030217 | 481 | 0 | 0 | 0 | 0 | 0 | 15 | 4 | 0 | 0 | 462 | 0 | 0 | 0 | 0 | 0 |
| HI125_030317 | 482 | 0 | 0 | 0 | 0 | 0 | 17 | 3 | 0 | 0 | 462 | 0 | 0 | 0 | 0 | 0 |
| HI126_032117 | 379 | 0 | 0 | 0 | 0 | 0 | 19 | 4 | 0 | 0 | 356 | 0 | 0 | 0 | 0 | 0 |
| HI127_031317 | 436 | 0 | 0 | 1 | 0 | 0 | 41 | 5 | 0 | 0 | 389 | 0 | 0 | 0 | 0 | 0 |
| HI127_031417 | 420 | 0 | 0 | 0 | 0 | 0 | 56 | 2 | 0 | 0 | 362 | 0 | 0 | 0 | 0 | 0 |
| HI127_031517 | 471 | 0 | 0 | 0 | 0 | 0 | 38 | 4 | 0 | 0 | 429 | 0 | 0 | 0 | 0 | 0 |
| HI127_031617 | 319 | 0 | 0 | 0 | 0 | 0 | 42 | 4 | 0 | 0 | 273 | 0 | 0 | 0 | 0 | 0 |
| HI129_040417 | 374 | 0 | 0 | 0 | 0 | 0 | 11 | 9 | 0 | 0 | 0 | 28 | 209 | 49 | 33 | 35 |
| HI129_040517 | 436 | 0 | 0 | 0 | 0 | 0 | 15 | 9 | 0 | 0 | 0 | 28 | 236 | 53 | 45 | 50 |
| HI129_040617 | 321 | 0 | 0 | 0 | 0 | 0 | 13 | 3 | 0 | 0 | 0 | 13 | 167 | 49 | 36 | 40 |
| HI129_040717 | 281 | 0 | 0 | 0 | 0 | 0 | 16 | 8 | 0 | 0 | 0 | 16 | 163 | 43 | 15 | 20 |
| HI130_050817 | 375 | 1 | 0 | 0 | 0 | 0 | 21 | 4 | 0 | 0 | 8 | 24 | 179 | 63 | 36 | 39 |
| HI130_050917 | 342 | 0 | 0 | 0 | 0 | 0 | 14 | 5 | 0 | 0 | 323 | 0 | 0 | 0 | 0 | 0 |
| HI130_051217 | 540 | 0 | 0 | 0 | 0 | 0 | 17 | 4 | 0 | 0 | 519 | 0 | 0 | 0 | 0 | 0 |
| HI134_062017 | 435 | 0 | 0 | 0 | 0 | 0 | 60 | 0 | 0 | 375 | 0 | 0 | 0 | 0 | 0 | 0 |
| HI134_062117 | 303 | 0 | 0 | 0 | 0 | 0 | 43 | 0 | 0 | 260 | 0 | 0 | 0 | 0 | 0 | 0 |
| HI134_062217 | 325 | 0 | 0 | 0 | 0 | 0 | 34 | 0 | 0 | 291 | 0 | 0 | 0 | 0 | 0 | 0 |
| HI134_062317 | 398 | 0 | 0 | 0 | 0 | 0 | 38 | 0 | 0 | 360 | 0 | 0 | 0 | 0 | 0 | 0 |
| HI134_062417 | 494 | 0 | 0 | 0 | 0 | 0 | 47 | 0 | 0 | 447 | 0 | 0 | 0 | 0 | 0 | 0 |
| HI147_051518 | 442 | 0 | 0 | 0 | 0 | 0 | 13 | 3 | 0 | 256 | 34 | 15 | 71 | 11 | 19 | 20 |
| HI147_051618 | 343 | 0 | 0 | 0 | 0 | 0 | 34 | 1 | 0 | 175 | 0 | 10 | 66 | 19 | 17 | 21 |
| HI147_051718 | 343 | 0 | 0 | 0 | 0 | 0 | 30 | 3 | 0 | 167 | 86 | 8 | 29 | 2 | 10 | 8 |
| HI147_051818 | 407 | 0 | 0 | 0 | 0 | 0 | 17 | 0 | 0 | 218 | 0 | 22 | 80 | 14 | 27 | 29 |
| HI147_051918 | 506 | 0 | 0 | 0 | 0 | 0 | 18 | 2 | 0 | 280 | 40 | 15 | 75 | 8 | 34 | 34 |
| HI147_052018 | 352 | 0 | 0 | 0 | 0 | 0 | 11 | 2 | 0 | 193 | 146 | 0 | 0 | 0 | 0 | 0 |
| HI147_052118 | 467 | 0 | 0 | 0 | 0 | 0 | 24 | 1 | 0 | 258 | 46 | 20 | 56 | 12 | 23 | 27 |
| HI148_051718 | 292 | 0 | 0 | 0 | 0 | 0 | 102 | 3 | 4 | 120 | 0 | 2 | 31 | 13 | 8 | 9 |
| HI149_050818 | 343 | 0 | 0 | 0 | 0 | 0 | 37 | 3 | 0 | 186 | 0 | 10 | 64 | 18 | 13 | 12 |
| HI151_061518 | 426 | 0 | 0 | 0 | 0 | 0 | 53 | 19 | 0 | 221 | 0 | 16 | 59 | 23 | 15 | 20 |
| HI151_061618 | 462 | 0 | 0 | 0 | 0 | 0 | 48 | 24 | 0 | 245 | 0 | 18 | 60 | 26 | 17 | 24 |
| HI151_061718 | 274 | 0 | 0 | 0 | 0 | 0 | 41 | 4 | 0 | 133 | 96 | 0 | 0 | 0 | 0 | 0 |
| HI151_061818 | 519 | 0 | 0 | 0 | 0 | 0 | 76 | 47 | 0 | 235 | 0 | 21 | 74 | 29 | 22 | 15 |
| HI151_061918 | 423 | 0 | 0 | 0 | 0 | 0 | 72 | 12 | 0 | 190 | 0 | 22 | 59 | 31 | 18 | 19 |
| HI151_062018 | 507 | 0 | 0 | 0 | 0 | 0 | 79 | 34 | 0 | 246 | 148 | 0 | 0 | 0 | 0 | 0 |
| HI152_060218 | 470 | 0 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 249 | 209 | 0 | 0 | 0 | 0 | 0 |
| HI152_060318 | 463 | 0 | 0 | 0 | 0 | 0 | 15 | 3 | 0 | 259 | 0 | 21 | 85 | 30 | 24 | 26 |
| HI152_060418 | 419 | 0 | 0 | 0 | 0 | 0 | 40 | 0 | 0 | 226 | 153 | 0 | 0 | 0 | 0 | 0 |
| HI152_060518 | 546 | 0 | 0 | 0 | 0 | 0 | 43 | 8 | 0 | 262 | 59 | 21 | 78 | 20 | 28 | 27 |
| HI152_060618 | 490 | 0 | 0 | 0 | 0 | 0 | 19 | 1 | 0 | 263 | 207 | 0 | 0 | 0 | 0 | 0 |
| HI152_060718 | 512 | 0 | 0 | 0 | 0 | 0 | 17 | 2 | 0 | 287 | 11 | 19 | 85 | 18 | 36 | 37 |
| HI152_060818 | 412 | 0 | 0 | 0 | 0 | 0 | 34 | 2 | 0 | 206 | 0 | 16 | 80 | 24 | 25 | 25 |
| HI152_060918 | 393 | 0 | 0 | 0 | 0 | 0 | 20 | 7 | 0 | 209 | 157 | 0 | 0 | 0 | 0 | 0 |
| MI7_101616 | 408 | 0 | 0 | 0 | 0 | 0 | 32 | 0 | 70 | 306 | 0 | 0 | 0 | 0 | 0 | 0 |
| all | 22453 | 14 | 160 | 51 | 156 | 0 | 2109 | 277 | 74 | 8301 | 7347 | 365 | 2006 | 555 | 501 | 537 |

Scored silenced trials, the score half at 0.2 and 0.3 mW: 537, against the minimum of section 9, 250. The primary path score sums over the full-power conditions, each under its own push, and the count of each condition is below, a condition under the minimum marked as below it on its own (section 7).

| condition | scored silenced trials | against the minimum on its own |
|---|---|---|
| alm_both 0.2 mW | 192 | below the minimum |
| alm_both 0.3 mW | 345 | at or above it |

E1 reads the outcome, which is locked on listed trials, so it removes 14 of its 18 trials here. The other 4, the HI148_051718 tag trials of T-I08, are listed and leave at the second light-off step, since no source describes their protocol. The early-lick step reads the reason code of the blank inferred timing, which names the class and not the lick side (section 4).
