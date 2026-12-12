# The drive test on held-out trials, scored

Written for Aarushi under D-392 item 4, to be read without the repository. It sets out the readings
of the registered drive test of `prereg/bio_mouse_drive.md`, tagged `prereg-bio-mouse-drive-v2`, as
the score stage computed them. No sentence here interprets a result beyond those readings, apart
from the last section, a proposal recorded post hoc under D-400 item 3. Every number comes from the
score record, `reports/bio/mouse_drive/score_stage/score.json.gz`, or from the twins' record where
it says so.

## When it ran, and what else was running (D-392 item 3)

The score stage ran between 2026-12-12 15:12:14 GMT and 2026-12-12 15:20:20 GMT, taking 483.6 s
inside the stage.

Just before the stage, at 2026-12-12 15:12:14 GMT, on AC Power, other Python processes:
a_teacher_same_people.py, 5 processes (1 running, 4 sleeping), an unnamed Python process, 1
processes (1 sleeping), fly_hold_drive_twins.py, 5 processes (5 stopped).

Just after the stage, at 2026-12-12 15:20:20 GMT, on AC Power, other Python processes: an unnamed
Python process, 1 processes (1 sleeping), fly_hold_drive_twins.py, 5 processes (5 stopped).

The frozen check: unchanged since prereg-bio-mouse-drive-v2 at
e4f4c03f373d86fffa9113aa66949e8e63184e20. The checks before decoding: the cells match the twins'
record, True. 000363's sessions match the bookkeeping, 107 of 107. Declared trials that are not
silenced, 0. Declared Inagaki trials that D-131 read, 0. Chen's raw files verified, 270. Decoded:
17,941 silenced trials of 17,941 declared, over 14 cells.

## What the readings are

The drive share is the control share less the silenced share, over the control share less 0.5, each
share the mean of the two instructed sides' goal-matching shares on responded trials. The registered
interval is the t interval over mice. A cell's verdict (D-391 item 4): a hit when its interval lies
wholly above 0, a miss when it does not and its twins powered the cell at the spread of 0.388
between mice, and a miss that is not informative when they did not. A cell is full removal or a
lower bound by the strength of removal, blind when its prediction was written with no part of its
outcome reported in the paper or read here, and powered when its twins passed at 0.388.

## The primary readings (D-392 item 4a)

1. 000363 early, both ALM: drive share 0.045, t interval over mice -0.104 to 0.194, miss, not
   informative.
2. 000363 late, not scored, both ALM: drive share 0.269, t interval over mice 0.133 to 0.404, hit.
3. Chen, standard mapping, both ALM: drive share 0.503, t interval over mice 0.350 to 0.656, hit.
4. Chen, reversed mappings, both ALM: drive share 0.442, t interval over mice 0.289 to 0.594, hit.
5. 000363 early, both ALM, the rivals: the interval covers neither rival, a registered reading, its
   chances at 0.388 0.836 under rival A and 0.814 under rival B.

Flagged apart, an interval wholly below 0: none.

## Every cell, with its labels (D-392 item 4b)

| cell | label | blind | at 0.388 | sessions | mice | control share | silenced share | drive share | t interval over mice | interval over sessions | prediction | no response, control | no response, silenced | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 000363 early, both ALM | full removal | blind | not powered | 33 | 8 | 0.823 | 0.808 | 0.045 | -0.104 to 0.194 | -0.052 to 0.158 | 0.85 not covered, 0.3 not covered | 0.057 | 0.061 | miss, not informative |
| 000363 early, left ALM | lower bound | blind | no number to power | 34 | 8 | 0.821 | 0.781 | 0.126 | -0.065 to 0.317 | 0.031 to 0.224 | no number | 0.057 | 0.055 | read for its ordering |
| 000363 early, right ALM | lower bound | blind | no number to power | 21 | 6 | 0.805 | 0.811 | -0.020 | -0.174 to 0.135 | -0.131 to 0.105 | no number | 0.053 | 0.047 | read for its ordering |
| 000363 late, not scored, both ALM | full removal | not blind | not powered | 59 | 15 | 0.826 | 0.738 | 0.269 | 0.133 to 0.404 | 0.170 to 0.367 | 0.3 covered | 0.209 | 0.239 | hit |
| 000363 late, not scored, left ALM | lower bound | not blind | no number to power | 66 | 16 | 0.831 | 0.786 | 0.136 | 0.033 to 0.240 | 0.050 to 0.236 | no number | 0.212 | 0.194 | read for its ordering |
| 000363 late, not scored, right ALM | lower bound | not blind | no number to power | 59 | 15 | 0.826 | 0.776 | 0.154 | 0.015 to 0.293 | 0.028 to 0.286 | no number | 0.209 | 0.205 | read for its ordering |
| Inagaki, unread, both ALM 0.2 mW | lower bound | not blind | not powered | 16 | 5 | 0.891 | 0.843 | 0.124 | -0.158 to 0.407 | -0.018 to 0.317 | 0.2 covered | 0.051 | 0.045 | miss, not informative |
| Inagaki, unread, both ALM 0.3 mW | lower bound | not blind | not powered | 14 | 5 | 0.883 | 0.838 | 0.117 | -0.035 to 0.269 | 0.036 to 0.197 | 0.3 not covered | 0.049 | 0.048 | miss, not informative |
| Chen, standard mapping, both ALM | full removal | blind | powered | 80 | 24 | 0.820 | 0.659 | 0.503 | 0.350 to 0.656 | 0.411 to 0.598 | 0.85 not covered | 0.089 | 0.045 | hit |
| Chen, standard mapping, left ALM | lower bound | not blind | not powered | 80 | 24 | 0.820 | 0.748 | 0.224 | 0.164 to 0.284 | 0.155 to 0.288 | 0.2 covered | 0.089 | 0.064 | hit |
| Chen, standard mapping, right ALM | lower bound | not blind | not powered | 80 | 24 | 0.820 | 0.779 | 0.128 | 0.052 to 0.204 | 0.070 to 0.189 | 0.2 covered | 0.089 | 0.054 | hit |
| Chen, reversed mappings, both ALM | full removal | blind | powered | 55 | 15 | 0.805 | 0.670 | 0.442 | 0.289 to 0.594 | 0.343 to 0.538 | 0.85 not covered | 0.038 | 0.024 | hit |
| Chen, reversed mappings, left ALM | lower bound | not blind | not powered | 55 | 15 | 0.805 | 0.773 | 0.105 | 0.022 to 0.187 | 0.034 to 0.186 | 0.2 not covered | 0.038 | 0.029 | hit |
| Chen, reversed mappings, right ALM | lower bound | not blind | not powered | 55 | 15 | 0.805 | 0.740 | 0.211 | 0.117 to 0.305 | 0.144 to 0.282 | 0.2 covered | 0.038 | 0.028 | hit |

Covering a prediction is a consistency check, not a test, and covering one that is not blind is
never counted as support.

## The chance of at least one false hit (D-392 item 4c)

Derived: if all four two sided cells had a drive share of 0, the chance that at least one reads as a
hit is 0.089 at the spread of 0.388 between mice (0.087 at 0.168 and 0.095 with no spread), one less
the product of one less each cell's false alarm in its 1,000 twins, taking the four cells as
independent since no two of them share a mouse.

## The orderings, secondary readings

Each one sided cell against its two sided cell on the paired interval. A violation is the interval
of the two sided less the one sided lying wholly below 0.

| ordering | difference | t interval | mice | violation |
|---|---|---|---|---|
| Chen, reversed mappings, both ALM less Chen, reversed mappings, left ALM | 0.337 | 0.176 to 0.498 | 15 | no |
| Chen, reversed mappings, both ALM less Chen, reversed mappings, right ALM | 0.231 | 0.037 to 0.425 | 15 | no |
| Chen, standard mapping, both ALM less Chen, standard mapping, left ALM | 0.279 | 0.153 to 0.404 | 24 | no |
| Chen, standard mapping, both ALM less Chen, standard mapping, right ALM | 0.375 | 0.222 to 0.528 | 24 | no |
| 000363 early, both ALM less 000363 early, left ALM | -0.081 | -0.285 to 0.123 | 8 | no |
| 000363 early, both ALM less 000363 early, right ALM | 0.065 | -0.101 to 0.230 | 8 | no |
| 000363 late, not scored, both ALM less 000363 late, not scored, left ALM | 0.133 | -0.028 to 0.293 | 16 | no |
| 000363 late, not scored, both ALM less 000363 late, not scored, right ALM | 0.114 | -0.071 to 0.300 | 15 | no |

## Described lines (D-392 item 4d)

The sham was removed before any outcome was decoded (D-397 item 3). Its cells, SC043's late-light
trials, held all 107 of SC043's score-half light trials that the reserve's record marks for D-259
(section 4), which no other protocol may use until D-259 is scored or withdrawn by a logged
decision. Those 107 trials stay with D-259, and D-389 item 8 and D-390 item 2 are superseded for
this protocol.

The units check, from open control outcomes, the control share with its t interval over sessions:

| group | 40 units or more: sessions, mice | control share | fewer than 40: sessions, mice | control share | 40 or more less fewer |
|---|---|---|---|---|---|
| 000363 early | 22, 7 | 0.810 (0.772 to 0.849) | 19, 7 | 0.843 (0.810 to 0.876) | -0.033 (-0.082 to 0.017) |
| 000363 late | 3, 2 | 0.824 (0.704 to 0.943) | 63, 16 | 0.831 (0.803 to 0.859) | -0.007 (-0.103 to 0.089) |
| Chen | 135, 39 | 0.813 (0.799 to 0.827) | 0, 0 | none (none) | none |
| Inagaki | 5, 2 | 0.789 (0.751 to 0.827) | 15, 5 | 0.900 (0.854 to 0.945) | -0.111 (-0.164 to -0.058) |

000363 late, not scored, both ALM, on its 40-unit sessions alone, described with no pass or fail: 3
sessions of 2 mice, control share 0.824, silenced share 0.750, drive share 0.228, t interval over
mice -0.893 to 1.349, interval over sessions 0.077 to 0.345.

## The differences, reported and not registered (D-392 item 4e)

| difference | point | t interval | twins at 0.388 | standing |
|---|---|---|---|---|
| 000363 early less 000363 late, both ALM | -0.224 | -0.410 to -0.037 | fail | reported, not registered |
| Chen standard less 000363 late, both ALM | 0.234 | 0.039 to 0.430 | pass | reported, not registered |
| Inagaki 0.3 mW less 000363 late, both ALM | -0.152 | -0.328 to 0.024 | fail | reported, not registered |

## Exposure (D-398)

The exposure before this stage is set out in the protocol's section on what was read and in its
quote of section 3 of the reserve's record.

1. Chen's processing pass of October (CH2, #136) read every trial's trialTypeMat rows from each raw
   session file, looked up each silenced trial's outcome row in memory to take its instructed side,
   and wrote that side, with the outcome and the actual lick side as locked, into the processed
   files, writing or tallying no silenced outcome, and it does not run at score.
2. How trialTypeMat is stored, read from the layout metadata of the 135 Chen sessions the stage
   decoded (D-398 item 1): chunked in 135. A chunk holds 207 to 870 trials, in 135 sessions every
   trial of the session, and the compression is gzip in 135. In each layout the library may read raw
   bytes beside the declared columns into its own buffer, and none of them is decoded (D-397, D-398
   item 1).

## The frozen text (D-392 item 2)

The protocol is frozen at the tag `prereg-bio-mouse-drive-v2` (D-397). v1, at the tag
`prereg-bio-mouse-drive-v1`, was superseded before any outcome was decoded, for three reasons:
Chen's raw reader decoded every trial of a session in memory and kept the declared ones, and now
decodes the declared trials alone, the protocol did not quote section 3 of the reserve's record in
full, and the sham cells held SC043's 107 trials marked for D-259. No other cell, prediction,
interval, twin or reading changed.

Two flaws in v1's frozen text are noted here, as D-392 item 2 rules, and a third found after it
beside them. v2 keeps all three, since D-397 limits its diff from v1 to its own items.

1. The dry run's table in the protocol gives the frozen check as failing, since the tag did not
   exist yet, and the rehearsal's table says the same of its refusal before the tag. Both were true
   when those runs were made. The tag was made after them, and the frozen check of this run is given
   above.
2. A blank line is missing before the protocol's paragraph on the rehearsal, so in a rendered view
   that paragraph joins the one on the units check.
3. The protocol says the stage decodes only when nothing untracked sits in the repository. The code
   checks for untracked files among the frozen files alone. At this run nothing untracked sat in the
   repository.

## A proposal, post hoc (D-400 item 3)

Recorded under D-400 item 3, after the readings above were committed. It is a proposal, post hoc,
drawn from three datasets after their numbers were seen, and no test is run on it.

The proposal: the drive share grows with the length of the light from the delay's start. 0.5 s of
light reads near 0, 000363 early, both ALM at 0.045. 0.8 s reads near 0.5, Chen's both ALM cells at
0.503 under the standard mapping and 0.442 under the reversed ones. Li 2016's 0.8 to 1.3 s reads
0.76 to 0.96 by its published numbers on Chen's control (the protocol's section on the strength of
removal).

What the record holds beside it, each from a committed record:

1. The 000363 early light's 0.5 s and 5.5 mW are constants that the ingest code writes for every
   light trial, and its start at the delay's start is a label the code sets by recording rig and
   protocol type. One session's spikes show the light early (D-400 item 2,
   `docs/bio/2026-12-12_d400_early_light_and_li_durations.md`).
2. The 000363 late light also lasts 0.5 s and reads 0.269, so the pattern is for light from the
   delay's start alone.
3. Inagaki's light from the delay's start, 0.6 s with a 0.4 s ramp at 0.2 and 0.3 mW a spot, a
   partial removal by the authors' description, reads 0.124 and 0.117, and is left out of the
   pattern.
4. Li's 0.76 and 0.96 differ by the number of spots a hemisphere, not by the light's length, and
   Li's files hold lights of 0.5 s and 0.8 s by the laser trace, none of 1.3 s (the Li 2016 data
   card, section 3).
5. All three papers list Li and Druckmann among their authors, and Li 2016 and the 000363 paper list
   Svoboda too, so the three datasets come from overlapping groups, not from three separate
   laboratories.
