# Candidates for unseen trials, D-319

Written by `scripts/bio/split_inventory.py`. Unseen trials are whole sessions or whole conditions never opened, in partly read animals, kept apart from unseen animals and never pooled with them (D-319). This lists the candidates and opens nothing. M5's and K's declared subsets stay untouched.

## DANDI 000363

Every mouse here is one of M5's 28 and partly read, and M5's declared subset, the score half's undisturbed trials, stays untouched. The candidates are the score half's silenced trials. The counts come from the lock build's trial labels and the v3 list's halves (`reports/bio/map2024/lock_build.json.gz`, `prereg/bio_phase1_v3_map_heldout.tsv`), which hold no outcome and no spike.

They sit in sessions already opened. Each of the 168 processed sessions was streamed for its trials table, its light events and its ALM units' spikes on every trial of both halves (`intention.bio.data.map2024.read_alm`), and the spikes were stored. The score half's outcomes and actual lick sides were written locked, and the outcome and early-lick columns were read at the fit half's undisturbed rows alone (loader decision M2). No position was decoded and no outcome tallied on the silenced trials below, but they entered counts and labels elsewhere. The toy v3 twins' silenced counts took both halves, D-259's SC043 control is weighted by its 107 score-half light trials, and D-264's scoring path decoded the outcome of every score-half row of its 46 sessions in memory and tallied its 2,707 alone, so one trial below had its outcome decoded. `docs/bio/2026-12-08_d320_split_lists.md` lists every quantity that included them (D-321).

| sessions | count | score-half silenced trials |
|---|---|---|
| early light | 46 | 2,892 |
| late light, not scored | 76 | 3,849 |
| late light, scored by D-264 | 46 | 2,708 |
| no processing record | 6 | 0 |

The 46 sessions D-264 scored hold 2,708 score-half silenced trials by the lock, and D-264 read 2,707 of them, so one is unread there. Which one is not shown here, since only the score record's session names are read. The 6 sessions with no processing record hold no silenced trial, so they offer no push. Their score halves are M5's, and their fit halves hold undisturbed trials only.

| session | mouse | light | opened | spikes streamed | scored by D-264 | score-half silenced, left / right / both | fit-half silenced | undisturbed, fit / score |
|---|---|---|---|---|---|---|---|---|
| sub-440956_ses-20190207T120657 | 440956 | early light | fit half read D-205 to D-211 | yes | no | 14 / 0 / 26 | 38 | 145 / 145 |
| sub-440956_ses-20190208T133600 | 440956 | early light | fit half read D-205 to D-211 | yes | no | 22 / 0 / 42 | 62 | 177 / 177 |
| sub-440956_ses-20190209T150135 | 440956 | early light | fit half read D-205 to D-211 | yes | no | 21 / 0 / 46 | 65 | 192 / 194 |
| sub-440956_ses-20190210T155629 | 440956 | early light | fit half read D-205 to D-211 | yes | no | 28 / 0 / 58 | 85 | 205 / 206 |
| sub-440957_ses-20190211T143614 | 440957 | early light | fit half read D-205 to D-211 | yes | no | 0 / 39 / 0 | 38 | 221 / 222 |
| sub-440957_ses-20190212T153751 | 440957 | early light | fit half read D-205 to D-211 | yes | no | 0 / 45 / 0 | 44 | 221 / 221 |
| sub-440957_ses-20190213T145027 | 440957 | early light | fit half read D-205 to D-211 | yes | no | 0 / 44 / 0 | 44 | 206 / 207 |
| sub-440957_ses-20190214T144611 | 440957 | early light | fit half read D-205 to D-211 | yes | no | 35 / 0 / 52 | 85 | 244 / 244 |
| sub-440958_ses-20190213T115547 | 440958 | early light | fit half read D-205 to D-211 | yes | no | 0 / 37 / 0 | 37 | 223 / 224 |
| sub-440958_ses-20190214T123412 | 440958 | early light | fit half read D-205 to D-211 | yes | no | 0 / 41 / 0 | 40 | 219 / 220 |
| sub-440958_ses-20190215T141028 | 440958 | early light | fit half read D-205 to D-211 | yes | no | 16 / 0 / 49 | 63 | 201 / 201 |
| sub-440958_ses-20190216T162508 | 440958 | early light | fit half read D-205 to D-211 | yes | no | 23 / 0 / 51 | 73 | 236 / 237 |
| sub-440958_ses-20190217T154414 | 440958 | early light | fit half read D-205 to D-211 | yes | no | 23 / 0 / 50 | 72 | 222 / 223 |
| sub-440959_ses-20190219T121506 | 440959 | early light | fit half read D-205 to D-211 | yes | no | 20 / 0 / 27 | 45 | 172 / 173 |
| sub-440959_ses-20190220T134256 | 440959 | early light | fit half read D-205 to D-211 | yes | no | 70 / 0 / 0 | 69 | 192 / 194 |
| sub-440959_ses-20190221T140717 | 440959 | early light | fit half read D-205 to D-211 | yes | no | 0 / 43 / 0 | 43 | 217 / 218 |
| sub-440959_ses-20190222T130111 | 440959 | none | no, trial labels and light events only, in the lock build | no | no | 0 / 0 / 0 | 0 | 285 / 286 |
| sub-440959_ses-20190223T173853 | 440959 | early light | fit half read D-205 to D-211 | yes | no | 13 / 0 / 35 | 47 | 176 / 177 |
| sub-440959_ses-20190224T133648 | 440959 | early light | fit half read D-205 to D-211 | yes | no | 15 / 0 / 39 | 51 | 169 / 170 |
| sub-440959_ses-20190225T142613 | 440959 | early light | fit half read D-205 to D-211 | yes | no | 18 / 0 / 36 | 52 | 187 / 188 |
| sub-440959_ses-20190226T140636 | 440959 | early light | fit half read D-205 to D-211 | yes | no | 19 / 0 / 35 | 51 | 167 / 168 |
| sub-441666_ses-20190513T144253 | 441666 | early light | fit half read D-205 to D-211 | yes | no | 22 / 25 / 15 | 59 | 206 / 207 |
| sub-441666_ses-20190514T154424 | 441666 | early light | fit half read D-205 to D-211 | yes | no | 21 / 24 / 20 | 62 | 227 / 227 |
| sub-441666_ses-20190515T153723 | 441666 | early light | fit half read D-205 to D-211 | yes | no | 22 / 22 / 21 | 64 | 236 / 237 |
| sub-441666_ses-20190516T152922 | 441666 | early light | fit half read D-205 to D-211 | yes | no | 17 / 19 / 23 | 57 | 161 / 162 |
| sub-441666_ses-20190517T150543 | 441666 | early light | fit half read D-205 to D-211 | yes | no | 34 / 24 / 30 | 85 | 255 / 256 |
| sub-442571_ses-20190227T134351 | 442571 | early light | fit half read D-205 to D-211 | yes | no | 23 / 0 / 46 | 68 | 201 / 202 |
| sub-442571_ses-20190228T140832 | 442571 | early light | fit half read D-205 to D-211 | yes | no | 22 / 0 / 41 | 61 | 168 / 168 |
| sub-442571_ses-20190301T140324 | 442571 | early light | fit half read D-205 to D-211 | yes | no | 19 / 0 / 41 | 58 | 191 / 192 |
| sub-442571_ses-20190302T150148 | 442571 | early light | fit half read D-205 to D-211 | yes | no | 17 / 0 / 40 | 55 | 194 / 195 |
| sub-442571_ses-20190303T144606 | 442571 | early light | fit half read D-205 to D-211 | yes | no | 32 / 0 / 47 | 77 | 268 / 268 |
| sub-449141_ses-20190530T173316 | 449141 | early light | fit half read D-205 to D-211 | yes | no | 25 / 24 / 27 | 74 | 254 / 256 |
| sub-449141_ses-20190531T161406 | 449141 | early light | fit half read D-205 to D-211 | yes | no | 28 / 32 / 35 | 93 | 306 / 306 |
| sub-449141_ses-20190601T175411 | 449141 | early light | fit half read D-205 to D-211 | yes | no | 32 / 26 / 32 | 87 | 241 / 242 |
| sub-449141_ses-20190602T155210 | 449141 | early light | fit half read D-205 to D-211 | yes | no | 31 / 28 / 31 | 87 | 256 / 257 |
| sub-449141_ses-20190603T160047 | 449141 | early light | fit half read D-205 to D-211 | yes | no | 19 / 19 / 16 | 50 | 163 / 163 |
| sub-449141_ses-20190604T152447 | 449141 | early light | fit half read D-205 to D-211 | yes | no | 23 / 27 / 25 | 73 | 256 / 257 |
| sub-455219_ses-20190805T152117 | 455219 | early light | fit half read D-205 to D-211 | yes | no | 21 / 23 / 25 | 66 | 212 / 214 |
| sub-455219_ses-20190806T143015 | 455219 | early light | fit half read D-205 to D-211 | yes | no | 24 / 24 / 22 | 67 | 237 / 237 |
| sub-455219_ses-20190807T134913 | 455219 | early light | fit half read D-205 to D-211 | yes | no | 0 / 0 / 0 | 127 | 503 / 0 |
| sub-455219_ses-20190808T140448 | 455219 | early light | fit half read D-205 to D-211 | yes | no | 27 / 34 / 25 | 82 | 291 / 291 |
| sub-455220_ses-20190729T145044 | 455220 | early light | fit half read D-205 to D-211 | yes | no | 24 / 21 / 30 | 71 | 216 / 218 |
| sub-455220_ses-20190730T154125 | 455220 | early light | fit half read D-205 to D-211 | yes | no | 18 / 16 / 25 | 57 | 216 / 218 |
| sub-455220_ses-20190731T151805 | 455220 | early light | fit half read D-205 to D-211 | yes | no | 20 / 29 / 21 | 66 | 193 / 195 |
| sub-455220_ses-20190801T135056 | 455220 | early light | fit half read D-205 to D-211 | yes | no | 18 / 20 / 20 | 54 | 228 / 229 |
| sub-455220_ses-20190803T150200 | 455220 | early light | fit half read D-205 to D-211 | yes | no | 18 / 22 / 22 | 57 | 211 / 212 |
| sub-455220_ses-20190804T152922 | 455220 | early light | fit half read D-205 to D-211 | yes | no | 20 / 24 / 20 | 62 | 193 / 194 |
| sub-456772_ses-20191119T115109 | 456772 | late light | fit half read D-259 | yes | yes | 17 / 15 / 17 | 45 | 178 / 178 |
| sub-456772_ses-20191119T130822 | 456772 | late light | fit half read D-259 | yes | no | 9 / 20 / 12 | 39 | 160 / 160 |
| sub-456772_ses-20191120T115527 | 456772 | late light | fit half read D-259 | yes | yes | 12 / 16 / 14 | 37 | 162 / 163 |
| sub-456772_ses-20191120T130334 | 456772 | late light | fit half read D-259 | yes | yes | 14 / 17 / 20 | 49 | 176 / 178 |
| sub-456772_ses-20191121T113844 | 456772 | late light | fit half read D-259 | yes | no | 18 / 17 / 13 | 46 | 172 / 174 |
| sub-456772_ses-20191121T124405 | 456772 | late light | fit half read D-259 | yes | no | 17 / 17 / 18 | 51 | 188 / 189 |
| sub-456772_ses-20191122T134226 | 456772 | late light | fit half read D-259 | yes | yes | 15 / 16 / 20 | 50 | 184 / 185 |
| sub-456772_ses-20191122T144855 | 456772 | late light | fit half read D-259 | yes | yes | 17 / 17 / 17 | 48 | 157 / 159 |
| sub-456772_ses-20191123T135013 | 456772 | late light | fit half read D-259 | yes | yes | 13 / 17 / 18 | 43 | 165 / 165 |
| sub-456772_ses-20191123T145127 | 456772 | late light | fit half read D-259 | yes | yes | 19 / 21 / 26 | 64 | 235 / 235 |
| sub-456773_ses-20191002T143533 | 456773 | late light | fit half read D-259 | yes | no | 17 / 17 / 20 | 51 | 237 / 239 |
| sub-456773_ses-20191003T153548 | 456773 | late light | fit half read D-259 | yes | no | 18 / 15 / 14 | 43 | 208 / 209 |
| sub-456773_ses-20191004T143720 | 456773 | late light | fit half read D-259 | yes | no | 16 / 21 / 15 | 49 | 195 / 195 |
| sub-456773_ses-20191005T142316 | 456773 | late light | fit half read D-259 | yes | no | 22 / 23 / 34 | 74 | 273 / 274 |
| sub-456774_ses-20191021T142044 | 456774 | late light | fit half read D-259 | yes | no | 16 / 19 / 15 | 46 | 171 / 173 |
| sub-456774_ses-20191022T133136 | 456774 | late light | fit half read D-259 | yes | no | 23 / 14 / 21 | 54 | 228 / 230 |
| sub-456774_ses-20191023T142402 | 456774 | late light | fit half read D-259 | yes | no | 24 / 19 / 20 | 61 | 202 / 204 |
| sub-460432_ses-20191217T123303 | 460432 | late light | fit half read D-259 | yes | yes | 15 / 16 / 13 | 44 | 180 / 182 |
| sub-460432_ses-20191218T111453 | 460432 | late light | fit half read D-259 | yes | no | 20 / 22 / 13 | 52 | 206 / 207 |
| sub-460432_ses-20191219T134919 | 460432 | late light | fit half read D-259 | yes | no | 15 / 18 / 17 | 47 | 176 / 177 |
| sub-460432_ses-20191220T140433 | 460432 | late light | fit half read D-259 | yes | no | 15 / 19 / 17 | 48 | 195 / 196 |
| sub-460434_ses-20191112T114755 | 460434 | late light | fit half read D-259 | yes | yes | 17 / 12 / 14 | 39 | 198 / 200 |
| sub-460434_ses-20191113T135640 | 460434 | late light | fit half read D-259 | yes | yes | 13 / 15 / 18 | 42 | 167 / 168 |
| sub-460434_ses-20191114T142520 | 460434 | late light | fit half read D-259 | yes | no | 24 / 16 / 22 | 60 | 190 / 191 |
| sub-460434_ses-20191115T135939 | 460434 | late light | fit half read D-259 | yes | no | 19 / 21 / 22 | 60 | 271 / 272 |
| sub-460436_ses-20200107T111633 | 460436 | late light | fit half read D-259 | yes | yes | 22 / 18 / 20 | 55 | 212 / 214 |
| sub-460436_ses-20200108T105741 | 460436 | late light | fit half read D-259 | yes | no | 23 / 22 / 23 | 67 | 252 / 253 |
| sub-460436_ses-20200109T111437 | 460436 | late light | fit half read D-259 | yes | yes | 16 / 21 / 16 | 49 | 207 / 208 |
| sub-460436_ses-20200110T142717 | 460436 | late light | fit half read D-259 | yes | yes | 18 / 16 / 24 | 54 | 194 / 194 |
| sub-479121_ses-20200921T162104 | 479121 | late light | fit half read D-259 | yes | no | 9 / 12 / 12 | 31 | 128 / 128 |
| sub-479121_ses-20200922T135318 | 479121 | late light | fit half read D-259 | yes | no | 16 / 23 / 19 | 54 | 207 / 208 |
| sub-479121_ses-20200923T151145 | 479121 | late light | fit half read D-259 | yes | no | 17 / 24 / 21 | 59 | 204 / 205 |
| sub-479121_ses-20200924T134307 | 479121 | late light | fit half read D-259 | yes | no | 29 / 25 / 21 | 72 | 241 / 241 |
| sub-479121_ses-20200925T153348 | 479121 | late light | fit half read D-259 | yes | no | 15 / 14 / 16 | 43 | 186 / 187 |
| sub-479121_ses-20200928T141416 | 479121 | late light | fit half read D-259 | yes | no | 15 / 21 / 17 | 49 | 214 / 214 |
| sub-479149_ses-20201209T115448 | 479149 | none | no, trial labels and light events only, in the lock build | no | no | 0 / 0 / 0 | 0 | 290 / 290 |
| sub-479149_ses-20201210T113111 | 479149 | late light | fit half read D-259 | yes | no | 19 / 15 / 26 | 58 | 260 / 262 |
| sub-479149_ses-20201211T110651 | 479149 | none | no, trial labels and light events only, in the lock build | no | no | 0 / 0 / 0 | 0 | 204 / 206 |
| sub-479149_ses-20201214T120340 | 479149 | none | no, trial labels and light events only, in the lock build | no | no | 0 / 0 / 0 | 0 | 224 / 226 |
| sub-479149_ses-20201216T120333 | 479149 | late light | fit half read D-259 | yes | no | 3 / 4 / 3 | 7 | 123 / 124 |
| sub-479149_ses-20201217T120512 | 479149 | late light | fit half read D-259 | yes | no | 0 / 25 / 0 | 24 | 195 / 196 |
| sub-479149_ses-20201218T113815 | 479149 | late light | fit half read D-259 | yes | no | 0 / 18 / 0 | 18 | 242 / 242 |
| sub-480133_ses-20201224T122322 | 480133 | none | no, trial labels and light events only, in the lock build | no | no | 0 / 0 / 0 | 0 | 234 / 236 |
| sub-480133_ses-20201225T114244 | 480133 | late light | fit half read D-259 | yes | no | 21 / 25 / 28 | 69 | 261 / 262 |
| sub-480133_ses-20201226T121710 | 480133 | late light | fit half read D-259 | yes | yes | 25 / 23 / 23 | 67 | 281 / 281 |
| sub-480133_ses-20201229T125330 | 480133 | none | no, trial labels and light events only, in the lock build | no | no | 0 / 0 / 0 | 0 | 264 / 266 |
| sub-480133_ses-20201230T112558 | 480133 | late light | fit half read D-259 | yes | yes | 21 / 25 / 24 | 66 | 201 / 203 |
| sub-480133_ses-20201231T114638 | 480133 | late light | fit half read D-259 | yes | no | 15 / 16 / 18 | 46 | 197 / 198 |
| sub-480133_ses-20210101T123136 | 480133 | late light | fit half read D-259 | yes | no | 22 / 17 / 17 | 53 | 195 / 196 |
| sub-480133_ses-20210103T133044 | 480133 | late light | fit half read D-259 | yes | no | 19 / 23 / 23 | 64 | 205 / 206 |
| sub-480133_ses-20210104T131503 | 480133 | late light | fit half read D-259 | yes | no | 17 / 23 / 21 | 57 | 245 / 247 |
| sub-480134_ses-20210106T125834 | 480134 | late light | fit half read D-259 | yes | no | 20 / 14 / 17 | 48 | 230 / 231 |
| sub-480134_ses-20210107T120825 | 480134 | late light | fit half read D-259 | yes | no | 20 / 18 / 20 | 53 | 194 / 195 |
| sub-480134_ses-20210108T135220 | 480134 | late light | fit half read D-259 | yes | no | 19 / 17 / 17 | 50 | 208 / 209 |
| sub-480134_ses-20210110T134005 | 480134 | late light | fit half read D-259 | yes | yes | 27 / 24 / 26 | 75 | 283 / 285 |
| sub-480134_ses-20210111T122809 | 480134 | late light | fit half read D-259 | yes | yes | 16 / 17 / 17 | 49 | 220 / 221 |
| sub-480134_ses-20210112T130202 | 480134 | late light | fit half read D-259 | yes | no | 21 / 27 / 22 | 66 | 243 / 245 |
| sub-480134_ses-20210113T125455 | 480134 | late light | fit half read D-259 | yes | yes | 30 / 18 / 24 | 69 | 269 / 270 |
| sub-480135_ses-20210225T155426 | 480135 | late light | fit half read D-259 | yes | yes | 13 / 14 / 17 | 41 | 227 / 228 |
| sub-480135_ses-20210226T161028 | 480135 | late light | fit half read D-259 | yes | yes | 15 / 16 / 16 | 43 | 204 / 206 |
| sub-480135_ses-20210227T131716 | 480135 | late light | fit half read D-259 | yes | yes | 24 / 22 / 18 | 61 | 197 / 198 |
| sub-480135_ses-20210301T144130 | 480135 | late light | fit half read D-259 | yes | yes | 18 / 17 / 13 | 46 | 203 / 203 |
| sub-480135_ses-20210302T140243 | 480135 | late light | fit half read D-259 | yes | yes | 17 / 21 / 17 | 52 | 221 / 222 |
| sub-480135_ses-20210303T161010 | 480135 | late light | fit half read D-259 | yes | yes | 21 / 14 / 17 | 47 | 200 / 201 |
| sub-480135_ses-20210304T163309 | 480135 | late light | fit half read D-259 | yes | no | 38 / 0 / 0 | 38 | 242 / 242 |
| sub-480927_ses-20210218T122535 | 480927 | late light | fit half read D-259 | yes | no | 4 / 0 / 0 | 4 | 161 / 161 |
| sub-480927_ses-20210219T132453 | 480927 | late light | fit half read D-259 | yes | no | 30 / 0 / 0 | 28 | 200 / 202 |
| sub-480927_ses-20210220T124834 | 480927 | late light | fit half read D-259 | yes | no | 3 / 4 / 2 | 9 | 181 / 182 |
| sub-480927_ses-20210221T130859 | 480927 | late light | fit half read D-259 | yes | yes | 22 / 17 / 22 | 59 | 240 / 240 |
| sub-480927_ses-20210222T130313 | 480927 | late light | fit half read D-259 | yes | no | 19 / 21 / 22 | 57 | 230 / 231 |
| sub-480927_ses-20210223T135753 | 480927 | late light | fit half read D-259 | yes | no | 27 / 16 / 18 | 56 | 231 / 232 |
| sub-480927_ses-20210224T133042 | 480927 | late light | fit half read D-259 | yes | no | 22 / 22 / 20 | 59 | 198 / 199 |
| sub-480927_ses-20210225T115002 | 480927 | late light | fit half read D-259 | yes | yes | 20 / 20 / 15 | 52 | 227 / 227 |
| sub-480927_ses-20210226T133429 | 480927 | late light | fit half read D-259 | yes | no | 22 / 21 / 13 | 51 | 231 / 232 |
| sub-480927_ses-20210228T131818 | 480927 | late light | fit half read D-259 | yes | no | 27 / 21 / 20 | 68 | 257 / 257 |
| sub-480928_ses-20210121T153333 | 480928 | late light | fit half read D-259 | yes | no | 20 / 21 / 16 | 54 | 204 / 205 |
| sub-480928_ses-20210122T131850 | 480928 | late light | fit half read D-259 | yes | no | 17 / 16 / 19 | 50 | 261 / 262 |
| sub-480928_ses-20210123T132015 | 480928 | late light | fit half read D-259 | yes | no | 21 / 22 / 19 | 59 | 239 / 240 |
| sub-480928_ses-20210125T124258 | 480928 | late light | fit half read D-259 | yes | no | 24 / 21 / 20 | 62 | 237 / 237 |
| sub-480928_ses-20210126T134951 | 480928 | late light | fit half read D-259 | yes | yes | 14 / 19 / 25 | 54 | 214 / 214 |
| sub-480928_ses-20210127T140737 | 480928 | late light | fit half read D-259 | yes | yes | 19 / 22 / 21 | 58 | 191 / 193 |
| sub-480928_ses-20210128T133949 | 480928 | late light | fit half read D-259 | yes | yes | 48 / 0 / 0 | 48 | 261 / 263 |
| sub-480928_ses-20210129T132207 | 480928 | late light | fit half read D-259 | yes | yes | 25 / 22 / 22 | 65 | 282 / 284 |
| sub-480928_ses-20210130T135022 | 480928 | late light | fit half read D-259 | yes | no | 20 / 14 / 22 | 55 | 234 / 235 |
| sub-484672_ses-20210318T171131 | 484672 | late light | fit half read D-259 | yes | no | 12 / 12 / 15 | 37 | 194 / 195 |
| sub-484672_ses-20210319T144211 | 484672 | late light | fit half read D-259 | yes | no | 21 / 0 / 0 | 20 | 279 / 280 |
| sub-484672_ses-20210321T131204 | 484672 | late light | fit half read D-259 | yes | no | 9 / 6 / 9 | 21 | 227 / 228 |
| sub-484672_ses-20210322T122309 | 484672 | late light | fit half read D-259 | yes | no | 10 / 10 / 9 | 27 | 257 / 257 |
| sub-484672_ses-20210323T121231 | 484672 | late light | fit half read D-259 | yes | no | 12 / 14 / 13 | 35 | 197 / 199 |
| sub-484672_ses-20210324T143423 | 484672 | late light | fit half read D-259 | yes | yes | 23 / 20 / 29 | 71 | 249 / 250 |
| sub-484673_ses-20210427T145157 | 484673 | late light | fit half read D-259 | yes | no | 16 / 0 / 0 | 16 | 204 / 204 |
| sub-484673_ses-20210428T133442 | 484673 | late light | fit half read D-259 | yes | yes | 27 / 22 / 21 | 65 | 212 / 213 |
| sub-484673_ses-20210429T131158 | 484673 | late light | fit half read D-259 | yes | yes | 15 / 23 / 12 | 48 | 215 / 217 |
| sub-484673_ses-20210430T132651 | 484673 | late light | fit half read D-259 | yes | no | 19 / 0 / 0 | 18 | 231 / 232 |
| sub-484673_ses-20210504T121957 | 484673 | late light | fit half read D-259 | yes | yes | 25 / 28 / 24 | 74 | 254 / 255 |
| sub-484673_ses-20210505T131153 | 484673 | late light | fit half read D-259 | yes | no | 31 / 23 / 18 | 71 | 273 / 274 |
| sub-484673_ses-20210506T134206 | 484673 | late light | fit half read D-259 | yes | no | 27 / 15 / 24 | 63 | 275 / 276 |
| sub-484673_ses-20210507T135524 | 484673 | late light | fit half read D-259 | yes | no | 20 / 28 / 21 | 67 | 297 / 297 |
| sub-484673_ses-20210508T132858 | 484673 | late light | fit half read D-259 | yes | yes | 30 / 27 / 21 | 76 | 253 / 253 |
| sub-484674_ses-20210504T155124 | 484674 | late light | fit half read D-259 | yes | no | 19 / 19 / 26 | 60 | 248 / 248 |
| sub-484674_ses-20210505T170309 | 484674 | late light | fit half read D-259 | yes | no | 25 / 27 / 24 | 71 | 256 / 257 |
| sub-484674_ses-20210506T174036 | 484674 | late light | fit half read D-259 | yes | yes | 21 / 25 / 19 | 60 | 210 / 210 |
| sub-484674_ses-20210507T172825 | 484674 | late light | fit half read D-259 | yes | no | 24 / 21 / 21 | 63 | 200 / 201 |
| sub-484674_ses-20210509T131820 | 484674 | late light | fit half read D-259 | yes | no | 15 / 22 / 10 | 46 | 208 / 209 |
| sub-484674_ses-20210510T162815 | 484674 | late light | fit half read D-259 | yes | no | 13 / 11 / 16 | 38 | 170 / 172 |
| sub-484674_ses-20210511T140555 | 484674 | late light | fit half read D-259 | yes | no | 19 / 14 / 17 | 48 | 201 / 201 |
| sub-484674_ses-20210513T120445 | 484674 | late light | fit half read D-259 | yes | no | 20 / 17 / 13 | 47 | 231 / 232 |
| sub-484674_ses-20210514T111526 | 484674 | late light | fit half read D-259 | yes | no | 27 / 0 / 0 | 27 | 272 / 274 |
| sub-484675_ses-20210318T122039 | 484675 | late light | fit half read D-259 | yes | no | 12 / 13 / 10 | 32 | 179 / 179 |
| sub-484675_ses-20210319T121514 | 484675 | late light | fit half read D-259 | yes | no | 16 / 16 / 16 | 46 | 233 / 234 |
| sub-484675_ses-20210320T130513 | 484675 | late light | fit half read D-259 | yes | no | 14 / 13 / 18 | 41 | 239 / 240 |
| sub-484675_ses-20210322T164725 | 484675 | late light | fit half read D-259 | yes | no | 17 / 17 / 20 | 53 | 196 / 197 |
| sub-484675_ses-20210323T164459 | 484675 | late light | fit half read D-259 | yes | yes | 27 / 17 / 28 | 68 | 269 / 271 |
| sub-484675_ses-20210324T182545 | 484675 | late light | fit half read D-259 | yes | no | 17 / 12 / 16 | 42 | 209 / 209 |
| sub-484676_ses-20210413T112028 | 484676 | late light | fit half read D-259 | yes | yes | 18 / 17 / 21 | 52 | 220 / 222 |
| sub-484676_ses-20210414T121243 | 484676 | late light | fit half read D-259 | yes | yes | 21 / 17 / 23 | 57 | 250 / 252 |
| sub-484676_ses-20210415T121842 | 484676 | late light | fit half read D-259 | yes | yes | 21 / 22 / 16 | 57 | 216 / 218 |
| sub-484676_ses-20210416T140326 | 484676 | late light | fit half read D-259 | yes | yes | 25 / 20 / 23 | 65 | 273 / 274 |
| sub-484676_ses-20210419T130102 | 484676 | late light | fit half read D-259 | yes | yes | 21 / 18 / 26 | 62 | 236 / 237 |
| sub-484676_ses-20210420T130906 | 484676 | late light | fit half read D-259 | yes | yes | 16 / 19 / 13 | 47 | 219 / 220 |
| sub-484676_ses-20210421T141806 | 484676 | late light | fit half read D-259 | yes | yes | 24 / 22 / 21 | 62 | 255 / 256 |
| sub-484677_ses-20210413T150250 | 484677 | late light | fit half read D-259 | yes | no | 27 / 27 / 29 | 81 | 267 / 269 |
| sub-484677_ses-20210414T153241 | 484677 | late light | fit half read D-259 | yes | yes | 21 / 21 / 17 | 56 | 232 / 233 |
| sub-484677_ses-20210415T161621 | 484677 | late light | fit half read D-259 | yes | no | 16 / 17 / 19 | 48 | 210 / 210 |
| sub-484677_ses-20210418T132006 | 484677 | late light | fit half read D-259 | yes | yes | 26 / 24 / 26 | 73 | 285 / 286 |
| sub-484677_ses-20210419T161140 | 484677 | late light | fit half read D-259 | yes | no | 21 / 14 / 17 | 49 | 189 / 190 |
| sub-484677_ses-20210420T170516 | 484677 | late light | fit half read D-259 | yes | no | 30 / 20 / 19 | 66 | 257 / 258 |

## Li 2016

No session or condition of Li's was left unopened. All 91 sessions were converted (D-83), and the data card took per session the outcome counts by instructed side over all trials, silenced trials included, the trial counts by silencing code, the authors' performing flag by code and by site, the units recording each trial, and the laser trace's timing and power on every silenced trial. The nearest candidate is the phase 1 list's score half: its silenced trials were never scored, no position was decoded on them, and their outcomes are known only inside each session's totals. It is listed here for the intact mice, outside the callosotomy sessions that D-68 excludes. The site columns are the card's silenced trials over both halves, all / analysable, since the list holds no site.

| session | mouse | silencing | score half, silenced trials | fit half | left | right | both |
|---|---|---|---|---|---|---|---|
| ANM255200_20140910 | ANM255200 | silencing on excluded codes only (E6, D-62) | 54 | 48 | 0 / 0 | 0 / 0 | 0 / 0 |
| ANM255200_20140911 | ANM255200 | silencing on excluded codes only (E6, D-62) | 58 | 54 | 0 / 0 | 0 / 0 | 0 / 0 |
| ANM255200_20140912 | ANM255200 | silencing on excluded codes only (E6, D-62) | 61 | 56 | 0 / 0 | 0 / 0 | 0 / 0 |
| ANM255200_20140913 | ANM255200 | one-sided silencing | 80 | 77 | 157 / 153 | 0 / 0 | 0 / 0 |
| ANM255200_20140914 | ANM255200 | one-sided silencing | 78 | 73 | 151 / 148 | 0 / 0 | 0 / 0 |
| ANM255200_20140915 | ANM255200 | one-sided silencing | 53 | 47 | 100 / 97 | 0 / 0 | 0 / 0 |
| ANM255200_20140916 | ANM255200 | one-sided silencing | 79 | 75 | 154 / 151 | 0 / 0 | 0 / 0 |
| ANM255201_20141120 | ANM255201 | one-sided silencing | 73 | 67 | 140 / 129 | 0 / 0 | 0 / 0 |
| ANM255201_20141121 | ANM255201 | one-sided and bilateral silencing | 48 | 44 | 38 / 37 | 27 / 27 | 27 / 27 |
| ANM255201_20141122 | ANM255201 | one-sided silencing | 69 | 67 | 136 / 132 | 0 / 0 | 0 / 0 |
| ANM255201_20141123 | ANM255201 | one-sided and bilateral silencing | 42 | 38 | 21 / 21 | 18 / 16 | 41 / 39 |
| ANM255201_20141124 | ANM255201 | one-sided silencing | 61 | 58 | 119 / 110 | 0 / 0 | 0 / 0 |
| ANM255201_20141125 | ANM255201 | one-sided silencing | 40 | 34 | 74 / 70 | 0 / 0 | 0 / 0 |
| ANM255203_20141112 | ANM255203 | one-sided silencing | 34 | 31 | 65 / 53 | 0 / 0 | 0 / 0 |
| ANM255203_20141113 | ANM255203 | one-sided silencing | 27 | 21 | 48 / 30 | 0 / 0 | 0 / 0 |
| ANM255203_20141114 | ANM255203 | one-sided silencing | 61 | 57 | 118 / 102 | 0 / 0 | 0 / 0 |
| ANM255203_20141115 | ANM255203 | one-sided silencing | 54 | 50 | 104 / 72 | 0 / 0 | 0 / 0 |
| ANM255203_20141116 | ANM255203 | one-sided silencing | 61 | 56 | 117 / 104 | 0 / 0 | 0 / 0 |
| ANM257636_20150330 | ANM257636 | one-sided and bilateral silencing | 47 | 42 | 29 / 24 | 33 / 27 | 27 / 21 |
| ANM257636_20150331 | ANM257636 | one-sided and bilateral silencing | 50 | 47 | 38 / 36 | 31 / 31 | 28 / 28 |
| ANM257636_20150401 | ANM257636 | one-sided and bilateral silencing | 43 | 39 | 29 / 27 | 24 / 22 | 29 / 27 |
| ANM257636_20150403 | ANM257636 | one-sided and bilateral silencing | 58 | 52 | 40 / 38 | 28 / 28 | 42 / 41 |
| ANM257636_20150404 | ANM257636 | one-sided and bilateral silencing | 56 | 49 | 41 / 38 | 31 / 29 | 33 / 30 |
| ANM257637_20141222 | ANM257637 | one-sided and bilateral silencing | 54 | 52 | 29 / 29 | 40 / 38 | 37 / 36 |
| ANM257637_20141223 | ANM257637 | one-sided and bilateral silencing | 39 | 36 | 20 / 18 | 21 / 19 | 34 / 32 |
| ANM257637_20141224 | ANM257637 | one-sided and bilateral silencing | 60 | 56 | 29 / 29 | 20 / 19 | 67 / 65 |
| ANM257772_20141120 | ANM257772 | one-sided silencing | 69 | 66 | 135 / 132 | 0 / 0 | 0 / 0 |
| ANM257772_20141121 | ANM257772 | one-sided and bilateral silencing | 71 | 69 | 42 / 42 | 53 / 51 | 45 / 43 |
| ANM257772_20141122 | ANM257772 | one-sided silencing | 70 | 68 | 138 / 125 | 0 / 0 | 0 / 0 |
| ANM257772_20141123 | ANM257772 | one-sided and bilateral silencing | 74 | 70 | 30 / 29 | 44 / 44 | 70 / 68 |
| ANM257772_20141124 | ANM257772 | one-sided silencing | 57 | 52 | 109 / 102 | 0 / 0 | 0 / 0 |
| ANM257772_20141125 | ANM257772 | one-sided silencing | 62 | 58 | 120 / 113 | 0 / 0 | 0 / 0 |
| ANM258250_20141201 | ANM258250 | one-sided and bilateral silencing | 61 | 59 | 39 / 38 | 34 / 32 | 47 / 42 |
| ANM258250_20141202 | ANM258250 | one-sided and bilateral silencing | 53 | 48 | 40 / 36 | 37 / 33 | 24 / 21 |
| ANM258250_20141203 | ANM258250 | one-sided and bilateral silencing | 56 | 54 | 31 / 30 | 30 / 28 | 49 / 45 |
| ANM258250_20141205 | ANM258250 | one-sided and bilateral silencing | 55 | 52 | 35 / 35 | 31 / 31 | 41 / 39 |
| ANM263808_20150121 | ANM263808 | one-sided and bilateral silencing | 56 | 54 | 24 / 18 | 31 / 25 | 55 / 45 |
| ANM263808_20150122 | ANM263808 | one-sided and bilateral silencing | 47 | 43 | 20 / 17 | 22 / 19 | 48 / 38 |
| ANM263808_20150123 | ANM263808 | one-sided and bilateral silencing | 65 | 60 | 33 / 31 | 35 / 33 | 57 / 52 |
| ANM263808_20150124 | ANM263808 | one-sided and bilateral silencing | 61 | 59 | 30 / 30 | 33 / 32 | 57 / 55 |
| ANM263808_20150125 | ANM263808 | one-sided and bilateral silencing | 50 | 45 | 24 / 24 | 24 / 23 | 47 / 45 |
| ANM263808_20150126 | ANM263808 | one-sided and bilateral silencing | 55 | 50 | 29 / 28 | 24 / 22 | 52 / 47 |
| ANM263810_20150121 | ANM263810 | one-sided and bilateral silencing | 68 | 65 | 38 / 35 | 27 / 26 | 68 / 64 |
| ANM263810_20150122 | ANM263810 | one-sided and bilateral silencing | 61 | 57 | 26 / 24 | 31 / 30 | 61 / 59 |
| ANM263810_20150123 | ANM263810 | one-sided and bilateral silencing | 41 | 36 | 21 / 21 | 17 / 16 | 39 / 39 |
| ANM263810_20150124 | ANM263810 | one-sided and bilateral silencing | 70 | 62 | 35 / 34 | 41 / 40 | 56 / 55 |
| ANM263810_20150125 | ANM263810 | one-sided and bilateral silencing | 68 | 65 | 26 / 26 | 41 / 40 | 66 / 66 |
| ANM263810_20150126 | ANM263810 | one-sided and bilateral silencing | 54 | 47 | 23 / 22 | 24 / 23 | 54 / 51 |
| ANM264411_20141222 | ANM264411 | one-sided and bilateral silencing | 66 | 61 | 37 / 37 | 30 / 29 | 60 / 57 |
| ANM264411_20141223 | ANM264411 | one-sided and bilateral silencing | 48 | 43 | 25 / 23 | 11 / 10 | 55 / 48 |
| ANM264411_20141224 | ANM264411 | one-sided and bilateral silencing | 77 | 73 | 44 / 44 | 32 / 29 | 74 / 70 |
| ANM270337_20150303 | ANM270337 | one-sided and bilateral silencing | 73 | 70 | 31 / 30 | 45 / 43 | 67 / 67 |
| ANM270337_20150304 | ANM270337 | one-sided and bilateral silencing | 54 | 52 | 28 / 28 | 24 / 22 | 54 / 52 |
| ANM270337_20150306 | ANM270337 | one-sided and bilateral silencing | 70 | 64 | 38 / 34 | 46 / 45 | 50 / 48 |
| ANM273657_20150321 | ANM273657 | one-sided and bilateral silencing | 66 | 62 | 41 / 38 | 42 / 38 | 45 / 43 |
| ANM273657_20150322 | ANM273657 | one-sided and bilateral silencing | 65 | 61 | 49 / 45 | 31 / 29 | 46 / 45 |
| ANM273657_20150323 | ANM273657 | one-sided and bilateral silencing | 50 | 47 | 34 / 33 | 24 / 24 | 39 / 38 |
| ANM273657_20150325 | ANM273657 | one-sided and bilateral silencing | 59 | 53 | 35 / 33 | 29 / 24 | 48 / 43 |

Total: 3,392 score-half silenced trials in 58 sessions of 12 intact mice.

## Whole sessions never opened, in the other datasets

Sessions whose recorded signal was never opened, in animals partly read elsewhere, outside M5's and K's declared subsets. The behaviour column shows whether the session's outcomes were read or counted, and the exposure column gives the session's own label.

| dataset | animal | session | type | area | behaviour | exposure | animal holds P1 / P2 | note |
|---|---|---|---|---|---|---|---|---|
| Daie 2021 | st24 | 15 | targeted photostimulation before the delay |  | read | partly read | share only / yes | left out by D-265's spec, outcome counts in the scout's table |
| Daie 2021 | st42 | 57 | no photostimulation run |  | read | partly read | share only / yes | left out by D-265's spec, outcome counts in the scout's table |
| Guo 2017 | anm00322807 | sub-anm00322807_ses-20170627T094245_ecephys+ogen.nwb | extracellular with light, thalamic silencing by genotype, VGAT-ChR2-EYFP | ALM | unread | clean | share only / moves only | electrode metadata only, by range requests (S5, then D-319), no signal |
| Guo 2017 | anm00322807 | sub-anm00322807_ses-20170627T094249_ecephys+ogen.nwb | extracellular with light, thalamic silencing by genotype, VGAT-ChR2-EYFP | ALM | unread | clean | share only / moves only | electrode metadata only, by range requests (S5, then D-319), no signal |
| Guo 2017 | anm00322807 | sub-anm00322807_ses-20170627T094251_ecephys+ogen.nwb | extracellular with light, thalamic silencing by genotype, VGAT-ChR2-EYFP | ALM | unread | clean | share only / moves only | electrode metadata only, by range requests (S5, then D-319), no signal |
| Guo 2017 | anm00322807 | sub-anm00322807_ses-20170627T094255_ecephys+ogen.nwb | extracellular with light, thalamic silencing by genotype, VGAT-ChR2-EYFP | ALM | unread | clean | share only / moves only | electrode metadata only, by range requests (S5, then D-319), no signal |
| Guo 2017 | anm00322807 | sub-anm00322807_ses-20170627T094257_ecephys+ogen.nwb | extracellular with light, thalamic silencing by genotype, VGAT-ChR2-EYFP | ALM | unread | clean | share only / moves only | electrode metadata only, by range requests (S5, then D-319), no signal |
| Guo 2017 | anm00322807 | sub-anm00322807_ses-20170627T094307_ecephys+ogen.nwb | extracellular with light, thalamic silencing by genotype, VGAT-ChR2-EYFP | ALM | unread | clean | share only / moves only | electrode metadata only, by range requests (S5, then D-319), no signal |
| Guo 2017 | anm00322807 | sub-anm00322807_ses-20170627T094308_ecephys+ogen.nwb | extracellular with light, thalamic silencing by genotype, VGAT-ChR2-EYFP | ALM | unread | clean | share only / moves only | electrode metadata only, by range requests (S5, then D-319), no signal |
| Even-Chen 2019, DANDI 000121 | JenkinsC | sub-JenkinsC_ses-20151001T150307_behavior+ecephys.nwb | not named in the listing |  | unread | clean | no / no |  |
| Even-Chen 2019, DANDI 000121 | JenkinsC | sub-JenkinsC_ses-20151002T143706_behavior+ecephys.nwb | not named in the listing |  | unread | clean | no / no |  |
| Even-Chen 2019, DANDI 000121 | JenkinsC | sub-JenkinsC_ses-20160127T110630_behavior+ecephys.nwb | not named in the listing |  | unread | clean | no / no |  |
| Even-Chen 2019, DANDI 000121 | JenkinsC | sub-JenkinsC_ses-20160128T160749_behavior+ecephys.nwb | not named in the listing |  | unread | clean | no / no |  |

Inagaki 2019 offers no candidate: every session was converted, and the score half's positions were decoded with the fit, since the lock protects outcomes and not positions (`docs/bio/unread_inventory.md`). Chen 2021 and Mussells Pires 2024 were read in full. Finkelstein 2021 has no licence.
