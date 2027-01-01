# Unread data for the registered measurements, the inventory

Section 1 of the brief of 1 December 2026, registered measurements on unread bio data. Written from
the data registry (`data/registry.yaml`), the manifest, file listings of the git-ignored data root,
the ledger, the scouting notes, the held-out lists in `prereg/` and the L-06 listing
(`reports/bio/fly_unread_subsets.md`). No data file was opened, hashed or parsed for it. One record
was opened afterwards on Aarushi's word, 000363's lock build, for trial counts by condition only, as
its section says. A part of a dataset counts as read when any step read its positions or its
outcomes, and the step is named by its D-row. Where only a data file could answer, the entry says
unknown from the listings.

## The mouse

| dataset | held here | licence | lock | read, by D-row | unread |
|---|---|---|---|---|---|
| Inagaki 2019 | 54 sessions, figshare 7489253 v3, SiliconProbeData only | CC BY 4.0 | phase 1 list, 4,293 silenced trials in 49 sessions, 2,049 fit and 2,244 score | fit and positions (D-105, D-115 to D-131), the score half scored once (D-131), undisturbed outcomes (D-200), the 34 random-delay sessions (D-197, D-198) | WholeCellData, not fetched. Score-half outcomes beyond D-131's 503 scored trials: unknown from the listings |
| Li 2016 | 91 sessions as CRCNS alm-3 structure files, 3 of 91 DANDI 000011 files | CRCNS terms for alm-3, CC BY 4.0 for DANDI 000011 | phase 1 list, 9,719 silenced trials in 90 sessions, 4,662 fit and 5,057 score, never scored | per-session outcome counts and laser traces in the data card (D-83, D-85) | every decoded position, and the silenced trials' per-trial outcomes. No D-row fits or decodes Li |
| Chen 2021 | 135 sessions, Zenodo 6713616 | CC BY 4.0 | v2 list, 24,642 silenced trials in 135 sessions, 12,028 fit and 12,614 score | fit (D-157 to D-164), the score half scored once (D-165), undisturbed outcomes (D-200), the reproduction (D-225) and the engine rows after it | none found at the level of trials |
| Finkelstein 2021 | 98 sessions, DANDI 000060 draft | none, DANDI marks the version invalid for want of one (T-F01) | D-188 list, distractor trials, 10,955 fit in 72 sessions and 10,738 score in 71 | fit half and plain trials (D-188 to D-194), the fit-half push for D-215, S5's own table (D-227) | the score half, unseen (D-227), D-215's gate having failed on the fit half |
| DANDI 000363 | streamed only, 168 of 174 sessions processed and blinded at load | CC0 1.0 | D-204 list, 94,990 trials in 174 sessions, 47,506 fit and 47,484 score | the early-light fit half (D-205 to D-211), the late set's fit half (D-259), the late-light silenced score-half trials of 46 model-based sessions (D-264), the spikes in striatum, thalamus, midbrain and medulla on the fit half's undisturbed trials of 77 sessions (D-451) | every score-half undisturbed trial, the early-light score half, and the late-light score half outside D-264's trials |
| Daie 2021 | one 6.25 GB file, figshare 13546157, 84 sessions | CC BY 4.0 | none, scouted before L-06 | positions on 82 sessions (D-265) | sessions 15 and 57, left out by D-265's spec, inside the same file the scout loaded |
| Guo 2017 | 1 of 173 files of DANDI 000009 | CC BY 4.0 | none | one session file read (S2 of the note), a second read by range requests (S5) | 171 files, not fetched |
| Gao 2018 | nothing | CRCNS terms for alm-4, an account needed | none | the alm-4 file list only (D-201, D-202) | all 54 ALM sessions, inside archives of 4.8 to 7.4 GB |

Inagaki 2019. D-131 scored 503 trials in 19 sessions, the sessions with a sigma. Whether its
scoring path opened the outcomes of the other score-half trials is unknown from the listings. Their
positions were decoded with the fit, since the lock protects outcomes and not positions.

Li 2016. The data card counted each session's correct and incorrect trials by side, silenced trials
included, before the phase 1 list was built, so the silenced outcomes are known in aggregate. No
step decoded a position on Li. D-68 keeps the callosotomy sessions out of every analysis set. D-73
gives a median under 20 units recording a trial in most sessions, 19 sessions reaching 20. Checked
on Aarushi's instruction against D-222, D-225 and D-227, the reproductions: none of the three names
Li 2016 or reads its neural data. Of the seventeen rows that name Li, the two nearest to its neural
data are D-83, which converted its 91 sessions to the common format, and D-73, which counted the
units recording on each trial. Neither decoded a position or read activity, so Li stays admissible
for M6 by Aarushi's rule.

Finkelstein 2021. Its licence is still missing, so it stays out of any measurement, as the brief
rules.

DANDI 000363. The lock's list carries the dataset, session, trial and half, and not the condition.
The lock build's record (`reports/bio/map2024/lock_build.json.gz`) was opened on 1 December 2026 on
Aarushi's word, to size M5 and M6, for trial counts by condition only. It holds each session's trial
ids, instructed side and light site, with no outcome, lick or correct field, and its trials matched
the lock's list one for one, all 94,990 of them.

| half | no light | both ALM | left ALM | right ALM |
|---|---|---|---|---|
| fit, 47,506 trials | 38,367 in 174 sessions | 3,254 in 151 | 3,138 in 160 | 2,747 in 141 |
| score, 47,484 trials | 38,035 in 173 sessions | 3,345 in 150 | 3,254 in 159 | 2,850 in 140 |

The silenced trials total 18,588 and the undisturbed 76,402, the ledger's totals. Within each cell
the two instructed sides are close to even, the right side ahead by 1% to 8%. The record does not
say which sessions ran the early light and which the late, so the score half's early-light trials
cannot be counted apart from it. The ledger gives 46 early-light and 122 late-light sessions, and
D-264 read the late-light silenced score-half trials. Whether any step decoded score-half positions
is unknown from the listings. The processed files are blinded at load for outcomes (D-203).

## The fly

Kim 2017 (D-273) and Kim 2019 (D-274) are CC BY-NC 4.0, and Kim 2017's data agreement asks that any
redistribution carry its terms. The L-06 listing's rows, checked against the ledger:

| dataset | subset | sessions | files | listing | ledger |
|---|---|---|---|---|---|
| Kim 2017 | visual shifting | 10 | 40 | unread | agrees, D-273 names no read of it |
| Kim 2017 | behaviour under bump shifting | 10 | 40 | unread, under the K lock | agrees, D-279 froze K's protocol on it. Its format check read session 20160330b, which is not among the 40 files |
| Kim 2017 | two sites lit at once | 10 | 30 | unread | agrees |
| Kim 2017 | dose-response | 9 | 27 | unread | agrees. 8 of its flies are the two-site group's |
| Kim 2017 | bump shifting, control, two-site and three-site power, visual environments | 54 | 0 | read | agrees with D-273 step 4. The note of 2 November names no session ids, so its sessions are confirmed through the listing's record only |
| Kim 2019 | Janelia natural scenes, OFFSET10 | 10 | 20 | unread | agrees |
| Kim 2019 | scenes that are not reliable, OFFSET10 | 10 | 20 | unread | agrees |
| Kim 2019 | four objects with elevation varying over time | 10 | 20 | unread | agrees |
| Kim 2019 | inverse mapping, OFFSET08v3 | 8 | 16 | unread | agrees |
| Kim 2019 | the CsChrimson, partial-mapping and control groups | 94 | 0 | read | agrees with D-274 step 4 |
| Kim 2019 | four objects at different elevations, OFFSET12 | 10 | 0 | read | agrees with D-274 step 3 |

One name needs care. The file `OFFSET10_data.mat` holds OFFSET12's flies, not OFFSET10's. The Kim
2019 note gives it 26 trials a fly, OFFSET12's count, against OFFSET10's 18. It sits outside both
OFFSET10 subsets' file lists, so neither subset is touched by D-274 step 3's read of it.

Mussells Pires 2024 (D-266, D-267) has no unread subset. It was read before L-06, and D-275 found
no half left for a lock.

## What each unread subset could measure

| subset | row of the law | quantity and unit |
|---|---|---|
| Kim 2017 visual shifting | 4, later inputs through a gate | the share of a bar jump the compass has followed at fixed times, per jump size, a share. Its 10 s dark periods also give M5 |
| Kim 2017 behaviour | 7, the comparator | K, radians per second (M2, locked) |
| Kim 2017 two sites lit at once | 1, resting places | the landing's distance from each site, degrees |
| Kim 2017 dose-response | 5, a direct push | the light's strength against the bump's fluorescence, a physical scale for the push |
| Kim 2019 Janelia natural scenes | 8, experience rewrites the landscape | each scene's offset on its second showing less its first, degrees, and the share kept |
| Kim 2019 scenes that are not reliable | 8 | the same, on scenes the authors call unreliable |
| Kim 2019 four objects, elevation over time | 8 | the offset under the two elevations, degrees |
| Kim 2019 inverse mapping | the heading row, now grade E | the compass's gain on the fly's own turning, a ratio |
| 000363 score half | 5, 6 | push response at light off as a share of the two sides' gap, the wrong-lick share, and M5's ratio |
| Li 2016, positions | 5, 6 | the same quantities, if the twins at Li's unit counts reach a useful width |
| Guo 2017 | 5 | push response with ALM recorded while the thalamus or ALM is silenced, after a fetch |

## The brief's candidates against the listing

- M1, Kim 2017 visual shifting: 40 files, as the brief counts. Its reference is D-267's 0.69, the
  compass following 62° of a 90° jump on the Fourier phase. The brief cited D-266, whose own 0.69
  is the light's landing share on the goal ring, and Aarushi corrected the citation.
- M2: unchanged, the behaviour subset of 40 files under prereg-fly-k-v1.
- M3, OFFSET10: one protocol with two conditions, the Janelia natural scenes as the primary and the
  scenes that are not reliable as the second, 20 files each. Each condition has its own precision
  target checked on twins, and the difference between them is reported descriptively, with no test.
  The reference, 0.79 to 0.91 kept at 120 s and 195 s, is D-274's, as the brief states. The file
  named `OFFSET10_data.mat`, which holds OFFSET12's flies, is recorded and excluded, OFFSET12 having
  been read.
- M4, OFFSET08v3: 16 files of 8 flies, as the brief counts. It would replace the grade E row.
- M5: possible on M1's, M3's and M4's subsets, and on 000363's score half, and on Li's positions if
  the twins allow. The K-locked behaviour subset is out of M5's registered set. It may enter a later
  M5 addendum only after K is scored.
- M6: the first candidate is 000363's score half, its 38,035 undisturbed trials for the lifetime
  and M5, and its early-light silenced trials for push response. Li 2016 is admissible, its
  positions unread, since M6 measures neural quantities and no hypothesis rests on its outcomes,
  whose aggregate counts are known. Guo 2017 is a later candidate, for a push from outside the
  store. Gao 2018 needs a CRCNS archive of up to 7.4 GB.

## Aarushi's answers, 1 December 2026

1. M1's reference is D-267's 0.69, the compass following 62° of a 90° jump on the Fourier phase.
   The brief's citation of D-266 was her error.
2. M3 has two conditions in one protocol, the Janelia natural scenes as the primary and the scenes
   that are not reliable as the second, each with its own precision target on twins, their
   difference reported descriptively with no test. The file holding OFFSET12's flies is excluded.
3. The K-locked behaviour subset is out of M5's registered set, and may enter a later M5 addendum
   only after K is scored.
4. 000363's lock-build record may be opened for trial counts by condition only, its opening
   recorded with its reason. It was opened, and its counts are in the 000363 section above.
5. Knowing Li 2016's outcome counts does not rule Li out for M6, which measures neural quantities
   with no hypothesis resting on the outcomes. Li is admitted only if no step read its neural data,
   checked first against D-222, D-225 and D-227. None of the three reads it, so Li is admissible.
   M6's first candidate is 000363's score half, and Guo 2017 a later one.
