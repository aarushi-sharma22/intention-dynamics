# The unread subsets of Kim 2017 and Kim 2019, and one claim for each

Read by Aarushi on 30 November 2026, under the engine fly v1 brief's section 6 as she rewrote it.
From the inventories alone: no position was read. A subset counts as read when any step read its
positions, the inventories, the note of 2 November 2026 and the deposited offsets included, and the
step is named. Each unread subset's files are listed with their bytes and SHA-256, hashed as bytes
without being parsed, in `reports/bio/fly_unread_subsets.md`, written by
`scripts/bio/fly_unread_subsets.py`, so that a lock has a fixed list to score on (L-06). Corrected
on 30 November 2026, before any of these files was read: the first listing hashed only each Kim 2017
session's compact and Bayesian files, its name match missing the authors' own files of the same
sessions, the behaviour, image stack, `_for_R` and session files. Every file carrying an unread
session's id is now hashed, the earlier hashes unchanged, and no file of a read session among them.

## The subsets

| dataset | subset | sessions, flies | status |
|---|---|---|---|
| Kim 2017 | bump shifting | 13, 13 | read, D-273 step 4, and four sessions in the note of 2 November |
| Kim 2017 | control, no CsChrimson | 10, 10 | read, D-273 step 4, and one session in that note |
| Kim 2017 | two-site and three-site power | 21, 21 | read, D-273 step 4, and one session each in that note |
| Kim 2017 | visual environments | 10, 10 | read, D-273 step 4: the dark trials for the read noise, and every volume's phase computed in memory for the floor, the bar and scene trials recorded nowhere |
| Kim 2017 | visual shifting | 10, 10 | unread, 40 files, 1,360 MB: each session's compact, Bayesian, `_for_R` and own session file |
| Kim 2017 | behaviour under bump shifting | 10, 10 | unread, 40 files, 2,045 MB: each session's compact, Bayesian, behaviour and image stack files |
| Kim 2017 | two sites lit at once | 10, 10 | unread, 30 files, 1,616 MB: compact, behaviour and image stack files |
| Kim 2017 | dose-response | 9, 9 | unread, 27 files, 1,418 MB: compact, behaviour and image stack files, 8 of its flies the same as two sites lit at once |
| Kim 2019 | the six CsChrimson groups | 54 | read, D-274 step 4, and OFFSET04's offsets in the inventory |
| Kim 2019 | the four partial-mapping groups | 40 | read, D-274 step 4, and OFFSET07's offsets in the inventory |
| Kim 2019 | four objects at different elevations, OFFSET12 | 10 | read, the inventory recorded the authors' offsets of its 10 flies from `OFFSET10_data.mat` |
| Kim 2019 | Janelia natural scenes, OFFSET10 | 10 | unread, 20 files, 647 MB |
| Kim 2019 | scenes that are not reliable, dense forest and bush | 10 | unread, 20 files, 955 MB |
| Kim 2019 | four objects with elevation varying over time | 10 | unread, 20 files, 945 MB |
| Kim 2019 | inverse mapping, OFFSET08v3 | 8 | unread, 16 files, 620 MB |

## One claim for each unread subset, as a prediction onto it

- Kim 2017, visual shifting. Closed loop with a bar, jumps of ±60°, ±90°, ±120° and ±150°, with
  10 s dark periods (`da_02_jump_vs_flow.m`). The claim, the engine's own, that two channels meet one
  landscape: the compass landscape fitted on the light pushes, with the scene's pull of 0.69, predicts
  for each jump size the share of the bar's jump the compass has followed at a fixed time after it.
  The rival: the compass follows the bar fully at every size, the scene's input overriding the
  landscape.
- Kim 2017, behaviour under bump shifting. The light runs through 600 s while the wing beats are
  recorded. The claim, the comparator: after the light moves the compass, the fly's turning, its left
  less right wing beat, takes the sign of the sine of the goal less the compass, which measures K. The
  rival: the turning is unrelated to the compass's displacement. A behaviour read, allowed in a
  registered test only.
- Kim 2017, two sites lit at once. v1 has no two bumps competing, so v1 predicts nothing here. A
  later version's claim: the bump lands at one site, against the rival of a landing at the two
  sites' mean.
- Kim 2017, dose-response. The code calls it a control comparing the light's fluorescence with the
  bump's. No claim on positions. It could give the light's strength a physical scale.
- Kim 2019, Janelia natural scenes. Forest and open space, each shown again after darkness. The
  claim: the mapping's offset is held, each scene's offset on its second showing returning to its
  first within the read noise and the drift, the engine's offset as a held parameter. The rival: a
  new offset forms at each showing.
- Kim 2019, scenes that are not reliable. The same test with dense forest and bush. v1 has no
  scene's reliability, so its prediction is the same held offset. The rival, which the authors'
  label suggests, is a new offset at each showing.
- Kim 2019, four objects with elevation varying over time. The same objects flat and raised in
  turn. The claim: the offset is the same for both arrangements, the mapping keyed to the objects'
  azimuth. The rival: changing the elevation sets a new offset.
- Kim 2019, inverse mapping. The scene turns the wrong way with the fly's turns. The claim: the
  compass follows the scene, so its offset to the scene holds and its offset to the fly's own turning
  runs. The rival: the compass follows the fly's turning and its offset to the scene runs. v1 needs a
  row for the compass's gain on the fly's own turning before it can predict the size.
