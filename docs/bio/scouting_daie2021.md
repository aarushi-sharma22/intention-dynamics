# Scouting note: Daie, Svoboda and Druckmann 2021, figshare 13546157

Written on 25 November 2026 on Aarushi's brief of the same day, and closed the same day (D-265).
Nothing is sent, no store is fitted, and no engine parameter, tag or prediction row is touched.
Steps 1 to 3 of the brief are the licence, the download and the inventory, counts and positions
only, outcomes as counts per condition and never against a position. Step 4, the one question,
ran under its spec, D-265, approved at Aarushi's second reading
(`docs/bio/2026-11-25_d265_daie2021_scout_spec.md`).

Sources read:

- the figshare record through its public API, `api.figshare.com/v2/articles/13546157`, version 1,
  published 13 January 2021, saved with the download,
- the dataset's own description, `data_structure_description.txt`,
- the data file, `Daie_et_al_2020_targeted_photostim.mat`, read lazily through h5py by
  `scripts/bio/scout_daie2021.py` and summarised by `scripts/bio/scout_daie2021_summary.py`, with
  the records in `reports/bio/daie2021_scout/`,
- the paper's Methods, as Aarushi supplied them in chat on 25 November 2026. The paper could not
  be read here: Nature's page asks for a sign-in, PubMed Central holds no copy, Europe PMC and
  bioRxiv refused automated reads, and the preprint's full text on bioRxiv (10.1101/623785, its
  licence given as no Creative Commons licence) was refused with a rate limit.

Every number is the file's unless it is marked as the Methods'. Section 3a sets the file beside
the Methods.

## 1. The licence

The record's licence, verbatim, read on 25 November 2026: "CC BY 4.0",
https://creativecommons.org/licenses/by/4.0/. The gate is passed, and the scout continues.

## 2. The download

Into `data/raw/daie2021_scout/` under the data root the other scouts used, outside git. Two files,
6,251,694,550 bytes in all, under the brief's 20 GB stop, so both were fetched, in 503 s:

| file | bytes | MD5, figshare's and ours | SHA-256 |
|---|---|---|---|
| `Daie_et_al_2020_targeted_photostim.mat` | 6,251,693,153 | 1a43e7164bcaba775f8fa48c911a8f02, matching | 3d652c8c551450a41ae14dad6dbbe0f7d6d2021d94899d82b4b89950528681c2 |
| `data_structure_description.txt` | 1,397 | 3fe2974d28070eb034b19362a5bbbd82, matching | 81f75ee22b36b7e38eba3179e5fbf66cbcf3257e3c01efcfa09abcc5e73ce4de |

The description says the file holds one structure of 84 entries, one per session, with these
fields: R and L, the activity on lick-right and lick-left trials as time by neuron by trial, the
first entry for trials without photostimulation and one entry per photostimulation group after it,
CR and CL, each trial's outcome as correct or incorrect, distance, each neuron's distance in
micrometres to the nearest target of each group, epochs, the times of the sample, the
photostimulation and the go cue, file, the source file's name, with the animal's number, dt_si,
the time step, stimXY, the targets' positions, and XY, every neuron's position. Further metadata
is "available upon request".

The file differs from the description in three places. It is a MATLAB 7.3 file, HDF5 underneath,
its arrays stored transposed. CR and CL carry an entry for the control trials as well as one per
group. And a group listed with no trials is stored as an empty array.

## 3. The inventory

### Mice, sessions and neurons

84 sessions from 8 mice: st13 14 sessions, st24 15, st25 4, st29 14, st42 11, st51 6, st53 8 and
st58 12. A median of 180 neurons is imaged in a session, from 74 to 373, beside the 127 units
recording a Chen trial and 48 an Inagaki trial (`reports/bio/nuisance_table.md`).

### The signal

The signal is dF/F. In every session its minimum sits near minus one, a median of -1.00, its
median at -0.06 and its 99th percentile at 1.6, with no zero and no missing value, so it is
neither raw fluorescence nor deconvolved events. The indicator is not named in the file. The frame
step is 45.2 ms in 32 sessions, 41.4 ms in 22 and 33.3 ms in 30, so a frame is shorter than the
filter's 50 ms bin, but the signal is a calcium signal, whose decay, which the file does not give,
blurs each frame across the frames after it.

### The task

The sample lasts a median of 1.19 s and the delay 3.10 s, to the go cue, in trial windows of 133
to 210 frames. The cue is not named in the file. Session 15 records its sample as ending at the go
cue, which leaves it no delay, a fault in its epochs.

### The photostimulation groups

302 groups are listed, 215 with trials. The 87 others have targets and no trials. A group has 8
targets in 282 cases, 6 in 15, 7 in 3 and 16 in 2, and a median of 8 imaged cells lie within
10 µm of its targets, from 4 to 28.

The power is not in the file, its field names or its source files' names, and the description
puts further metadata on request. Section 3a gives the Methods' account.

The rule by which a group was chosen is not in the file either, and section 3a gives the Methods'.
Read from the targeted cells' own
selectivity on the session's control trials in the delay, a group's targets share one sign of
selectivity, 75% of them or more, in 96 of the 213 groups with a delay, 48 preferring right and 48
left, and are mixed in 117. On that reading the direction of most groups' push along the plan axis
is not fixed by their targets.

Each push lasts 0.24 to 0.33 s, a median of 0.32 s. The pushes start at three moments of the
delay: 0.1 s after its start for 59 groups, 1.0 to 1.1 s for 138, and 1.8 to 2.6 s for 16. Session
15's two start 3.0 s before its recorded delay, in its faulty epochs. Session 57 records no
stimulation times. A group receives a median of 43 trials, from 16 to 140, split near evenly by
instructed side.

### Trials and outcomes, counts only

A session has a median of 190 control trials, from 62 to 420. Over all sessions:

| trials | correct | incorrect |
|---|---|---|
| control, lick-right instructed | 5,423 | 2,842 |
| control, lick-left instructed | 5,428 | 2,957 |
| photostimulated, lick-right instructed | 3,507 | 1,748 |
| photostimulated, lick-left instructed | 3,368 | 1,857 |

The outcome is binary, and whether a trial without a response is counted as incorrect is not
stated.

### The traces under the pulse

The targeted cells' traces are not blanked: no frame of any trial is missing. They are
contaminated, and so is every other cell's. During the pulse, dF/F on photostimulated trials
exceeds the control trials' at the same frames by a median of +1.81 in cells within 10 µm of a
target, +1.39 in cells 10 to 30 µm away and +1.47 in cells 100 µm or more away, over 72 groups in
every third session. From the first 0.2 s after the pulse the distant cells sit at -0.01 while the
targets stay at +0.42, easing to +0.28 one to two seconds later, and the cells 10 to 30 µm away at
+0.18, easing to +0.12. So the frames under the pulse carry an artifact across the whole field
and cannot be read, the frames after it can, and a plan axis has to leave out the targets and
every cell within 30 µm of one, as the Methods' coupling analysis does. Over all of a session's
groups that leaves out a median of 19.2% of its cells, from 8.0% to 47.4%.

### Recurring groups

114 of the 302 listed groups repeat, at the same pixel positions, the targets of a group in an
earlier session of the same mouse, so a group recurs across days in the same field of view. No
group recurs across mice.

### 3a. The file beside the paper's Methods

The Methods confirm the file in most things and correct the brief in one.

- Mice and sessions. The Methods report two rounds of photostimulation during behaviour, 3 mice in
  33 sessions with 4 or 5 groups each and 5 mice in 51 sessions with 2 groups each, which are the
  file's 8 mice and 84 sessions. They also say 12 mice were used for photostimulation during
  behaviour, which the two rounds do not account for.
- The indicator is GCaMP6s, in CamK2a-tTA by Ai94 mice, and dF/F is computed with F0 the mean
  fluorescence before the sample over all trials. The slow kinetics of GCaMP6s are named in the
  Methods.
- The frame rates follow the field of view, 30, 24 or 22 Hz, the file's 33.3, 41.4 and 45.2 ms.
- The cue is auditory: 3 kHz against 12 kHz tones for half of the mice, white noise against a mix
  of tones for the other half, over a 1.25 s sample. The lickports arrive 3 s after the delay's
  start, which is the go cue.
- The groups are eight neurons chosen by their selectivity in the last 0.5 s of the delay or the
  first 0.5 s of the response, from the session's first 30 to 70 trials or the day before, with
  less selective or nonselective neurons added where fewer than eight were selective. That is why
  most groups' targets read as mixed in the file.
- Each target is stimulated for 3 ms in turn, ten times over, 320 ms in all, at 100 to 150 mW at
  the sample, on 33% or 40% of trials.
- The onsets: 1 s after the delay's start for 138 of 215 groups, 1 s earlier for 61 and 1 s later
  for 16, the file's three classes, session 15's two groups falling in the earlier one.
- The three powers of the brief, 50, 100 and 150 mW, are those of the cell-attached recordings in
  a lightly anaesthetised mouse, not of the photostimulation during behaviour. The behavioural data
  hold no series graded by power by design, and push size there varies only with the group and
  its onset time.
- The Methods discard every imaging frame acquired during the photostimulation, since the power
  excites GCaMP fluorescence. The deposited traces keep those frames, which is the artifact found
  above.
- Directly photostimulated neurons are those within 20 µm of a target whose fluorescence changes
  significantly, and coupling is read in neurons more than 30 µm from any target. The 30 µm
  exclusion here is the Methods' own distance.

### The sessions

The targets' selectivity is the inferred reading above, right or left when 75% of the targets
share its sign and mixed otherwise. The power is not in the file for any session.

| session | mouse | date | depth (um) | neurons | frame (ms) | groups run, of listed | targets per group | push onsets after the delay's start and durations (s) | trials per group, right and left | targets' selectivity, inferred | control trials, right and left: correct, incorrect | stimulated trials, right and left: correct, incorrect |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | st13 | 061117 | 155 | 193 | 45.2 | 3 of 3 | 7,7,7 | +0.10 to +0.13, lasting 0.28 to 0.28 | 15/17, 13/22, 15/18 | mixed, right, mixed | 45, 11 and 31, 18 | 30, 13 and 27, 30 |
| 2 | st13 | 070517 | 150 | 179 | 45.2 | 4 of 4 | 8,8,8,8 | +0.12 to +2.13, lasting 0.32 to 0.32 | 20/20, 18/19, 23/15, 16/21 | mixed, mixed, mixed, mixed | 111, 37 and 108, 58 | 54, 23 and 54, 21 |
| 3 | st13 | 070617 | 140 | 193 | 45.2 | 4 of 4 | 8,8,8,8 | +0.11 to +2.12, lasting 0.32 to 0.32 | 17/20, 15/22, 16/21, 20/18 | mixed, mixed, mixed, mixed | 77, 50 and 65, 42 | 48, 20 and 54, 27 |
| 4 | st13 | 071017 |  | 74 | 45.2 | 4 of 4 | 8,8,8,8 | +0.11 to +0.14, lasting 0.32 to 0.32 | 12/14, 18/10, 20/7, 11/16 | left, mixed, mixed, mixed | 72, 31 and 66, 42 | 44, 17 and 30, 17 |
| 5 | st13 | 071117 | 150 | 170 | 45.2 | 4 of 4 | 8,8,8,8 | +0.10 to +0.13, lasting 0.32 to 0.32 | 24/13, 19/18, 19/18, 24/14 | mixed, left, mixed, left | 97, 40 and 118, 37 | 58, 28 and 52, 11 |
| 6 | st13 | 071217 | 135 | 149 | 45.2 | 4 of 4 | 8,8,8,8 | +0.12 to +0.15, lasting 0.32 to 0.32 | 19/23, 26/16, 20/23, 17/27 | left, right, left, mixed | 124, 70 and 124, 59 | 61, 21 and 65, 24 |
| 7 | st13 | 071417 | 150 | 164 | 45.2 | 4 of 4 | 8,8,8,8 | +0.10 to +0.14, lasting 0.32 to 0.32 | 17/21, 21/17, 17/21, 21/16 | left, right, mixed, mixed | 121, 58 and 113, 53 | 55, 21 and 60, 15 |
| 8 | st13 | 071517 | 130 | 168 | 45.2 | 4 of 4 | 8,8,8,8 | +0.12 to +0.14, lasting 0.32 to 0.32 | 9/17, 16/6, 16/10, 10/16 | left, mixed, left, mixed | 94, 47 and 99, 23 | 34, 17 and 33, 16 |
| 9 | st13 | 071717 | 150 | 137 | 45.2 | 4 of 4 | 8,8,8,8 | +0.11 to +2.11, lasting 0.32 to 0.32 | 22/26, 24/25, 23/24, 23/23 | left, right, mixed, right | 82, 32 and 100, 50 | 72, 20 and 64, 34 |
| 10 | st13 | 072017 | 140 | 147 | 45.2 | 4 of 4 | 6,6,6,6 | +0.11 to +0.14, lasting 0.24 to 0.24 | 20/16, 17/18, 20/17, 16/21 | left, right, mixed, mixed | 68, 47 and 86, 26 | 43, 30 and 61, 11 |
| 11 | st13 | 072117 | 150 | 150 | 45.2 | 5 of 5 | 8,8,8,8,8 | +0.11 to +0.14, lasting 0.29 to 0.32 | 12/9, 12/9, 10/11, 9/12, 15/7 | mixed, mixed, mixed, mixed, mixed | 46, 14 and 42, 14 | 39, 19 and 42, 6 |
| 12 | st13 | 072817 | 140 | 159 | 33.3 | 4 of 4 | 8,8,8,8 | +0.10 to +0.13, lasting 0.31 to 0.32 | 17/18, 21/17, 21/16, 15/21 | mixed, mixed, mixed, mixed | 62, 33 and 69, 24 | 53, 21 and 47, 25 |
| 13 | st13 | 080117 | 146 | 212 | 45.2 | 4 of 4 | 6,6,6,6 | +0.11 to +0.13, lasting 0.24 to 0.24 | 14/21, 16/18, 19/17, 13/23 | left, mixed, left, mixed | 78, 29 and 93, 21 | 39, 23 and 62, 17 |
| 14 | st13 | 080817 | 140 | 222 | 45.2 | 4 of 4 | 8,8,8,8 | +0.13 to +1.84, lasting 0.32 to 0.32 | 19/28, 25/22, 19/27, 27/21 | mixed, mixed, mixed, mixed | 86, 62 and 87, 53 | 49, 41 and 67, 31 |
| 15 | st24 | 080317 | 180 | 236 | 45.2 | 2 of 2 | 6,6 | -3.00 to -2.97, lasting 0.24 to 0.24 | 23/25, 24/24 | none, none | 40, 17 and 50, 28 | 31, 16 and 30, 19 |
| 16 | st24 | 080717 | 163 | 210 | 45.2 | 2 of 2 | 6,6 | +0.10 to +0.10, lasting 0.24 to 0.24 | 21/15, 21/17 | left, mixed | 29, 19 and 33, 20 | 22, 20 and 19, 13 |
| 17 | st24 | 081017 | 150 | 189 | 45.2 | 2 of 2 | 8,8 | +1.11 to +1.13, lasting 0.32 to 0.32 | 30/30, 24/35 | mixed, right | 63, 19 and 54, 35 | 33, 21 and 41, 24 |
| 18 | st24 | 081117 | 150 | 186 | 45.2 | 3 of 3 | 8,8,8 | +1.11 to +1.14, lasting 0.32 to 0.32 | 13/15, 12/14, 11/17 | left, mixed, left | 43, 20 and 36, 16 | 22, 14 and 30, 16 |
| 19 | st24 | 081217 | 170 | 227 | 45.2 | 3 of 3 | 8,8,8 | +1.11 to +1.15, lasting 0.32 to 0.32 | 13/19, 17/15, 20/10 | mixed, right, mixed | 51, 33 and 46, 36 | 32, 18 and 26, 18 |
| 20 | st24 | 081417 | 170 | 227 | 45.2 | 4 of 4 | 8,8,8,8 | +0.10 to +1.84, lasting 0.32 to 0.32 | 13/6, 9/9, 11/8, 9/9 | mixed, right, mixed, right | 36, 20 and 28, 18 | 25, 17 and 21, 11 |
| 21 | st24 | 081716 | 156 | 232 | 45.2 | 4 of 4 | 8,8,8,8 | +1.11 to +1.14, lasting 0.32 to 0.32 | 13/23, 19/18, 17/21, 14/23 | mixed, right, mixed, right | 123, 64 and 109, 71 | 38, 25 and 56, 29 |
| 22 | st24 | 081917 | 156 | 169 | 45.2 | 4 of 4 | 8,8,8,8 | +0.11 to +1.83, lasting 0.32 to 0.32 | 10/9, 10/9, 13/3, 9/10 | left, mixed, left, mixed | 43, 29 and 50, 32 | 30, 12 and 16, 15 |
| 23 | st24 | 082117 | 156 | 180 | 45.2 | 3 of 3 | 6,6,6 | +0.10 to +0.14, lasting 0.24 to 0.24 | 17/11, 13/14, 15/12 | mixed, right, mixed | 47, 13 and 44, 21 | 32, 13 and 23, 14 |
| 24 | st24 | 082217 | 156 | 265 | 45.2 | 4 of 4 | 8,8,8,8 | +1.10 to +1.14, lasting 0.32 to 0.32 | 12/15, 14/14, 14/14, 12/15 | mixed, right, mixed, right | 52, 31 and 53, 24 | 43, 9 and 39, 19 |
| 25 | st24 | 082317 | 186 | 237 | 45.2 | 3 of 3 | 8,8,8 | +1.11 to +1.14, lasting 0.32 to 0.32 | 16/28, 27/17, 17/28 | left, mixed, left | 72, 50 and 58, 41 | 35, 25 and 53, 20 |
| 26 | st24 | 082817 | 180 | 187 | 45.2 | 3 of 3 | 8,8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 12/17, 13/15, 13/14 | mixed, right, right | 68, 43 and 77, 33 | 20, 18 and 29, 17 |
| 27 | st24 | 082917 | 135 | 190 | 45.2 | 3 of 3 | 8,8,8 | +1.11 to +1.12, lasting 0.32 to 0.32 | 22/14, 15/22, 18/18 | mixed, right, mixed | 57, 26 and 56, 36 | 35, 20 and 36, 18 |
| 28 | st24 | 083017 | 180 | 140 | 45.2 | 2 of 2 | 8,8 | +1.10 to +1.12, lasting 0.32 to 0.32 | 10/16, 16/10 | mixed, right | 17, 20 and 27, 12 | 18, 8 and 17, 9 |
| 29 | st24 | 090117 | 150 | 116 | 45.2 | 3 of 3 | 8,8,8 | +1.11 to +1.14, lasting 0.32 to 0.32 | 26/16, 27/16, 21/25 | right, right, right | 61, 33 and 61, 37 | 45, 29 and 32, 25 |
| 30 | st25 | 081117 |  | 195 | 45.2 | 3 of 3 | 8,8,8 | +1.10 to +1.14, lasting 0.32 to 0.32 | 17/15, 22/10, 14/16 | left, left, left | 39, 34 and 45, 27 | 31, 22 and 29, 12 |
| 31 | st25 | 082117 | 170 | 205 | 45.2 | 5 of 5 | 8,8,8,8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 20/16, 14/18, 20/14, 18/16, 15/19 | left, mixed, left, left, mixed | 80, 46 and 87, 57 | 51, 36 and 47, 36 |
| 32 | st25 | 082317 | 140 | 248 | 45.2 | 4 of 4 | 8,8,8,8 | +0.12 to +1.84, lasting 0.32 to 0.32 | 17/19, 14/21, 16/21, 20/19 | mixed, right, mixed, right | 83, 59 and 72, 44 | 37, 30 and 43, 37 |
| 33 | st25 | 082817 | 180 | 165 | 45.2 | 2 of 2 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 18/23, 23/16 | mixed, mixed | 56, 24 and 41, 38 | 33, 8 and 22, 17 |
| 34 | st29 | 010118 | 240 | 214 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 34/38, 34/37 | right, mixed | 56, 56 and 57, 41 | 42, 26 and 41, 34 |
| 35 | st29 | 010218 | 240 | 180 | 33.3 | 2 of 2 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 17/17, 21/11 | left, mixed | 37, 24 and 31, 13 | 23, 15 and 15, 13 |
| 36 | st29 | 010617 | 220 | 171 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 38/32, 38/28 | mixed, mixed | 58, 43 and 67, 37 | 49, 27 and 40, 20 |
| 37 | st29 | 010718 | 170 | 119 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 28/40, 36/30 | mixed, right | 73, 24 and 69, 48 | 52, 12 and 49, 21 |
| 38 | st29 | 010818 | 200 | 166 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 30/37, 34/33 | right, mixed | 69, 35 and 71, 34 | 51, 13 and 42, 28 |
| 39 | st29 | 010918 | 190 | 149 | 33.3 | 2 of 2 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 37/36, 34/34 | left, right | 62, 30 and 73, 32 | 44, 27 and 31, 39 |
| 40 | st29 | 011018 | 210 | 171 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 35/41, 31/43 | left, mixed | 69, 34 and 66, 49 | 43, 23 and 49, 35 |
| 41 | st29 | 011118 | 210 | 207 | 33.3 | 2 of 2 | 16,16 | +1.10 to +1.10, lasting 0.32 to 0.32 | 39/41, 39/40 | mixed, mixed | 75, 35 and 80, 43 | 57, 21 and 48, 33 |
| 42 | st29 | 011218 | 185 | 140 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 20/32, 26/30 | mixed, left | 42, 33 and 41, 53 | 30, 16 and 36, 26 |
| 43 | st29 | 011418 | 225 | 175 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 24/31, 36/28 | mixed, mixed | 51, 41 and 50, 38 | 43, 17 and 30, 29 |
| 44 | st29 | 011818 | 212 | 147 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 25/27, 15/43 | mixed, right | 55, 23 and 48, 41 | 25, 15 and 42, 28 |
| 45 | st29 | 012018 | 200 | 138 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 74/62, 60/80 | mixed, mixed | 120, 84 and 132, 84 | 91, 43 and 80, 62 |
| 46 | st29 | 012218 | 233 | 121 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 34/43, 41/32 | left, mixed | 61, 40 and 66, 65 | 48, 27 and 32, 43 |
| 47 | st29 | 123117 | 210 | 187 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 28/32, 25/33 | left, mixed | 57, 29 and 59, 31 | 32, 21 and 43, 22 |
| 48 | st42 | 032218 | 120 | 141 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 28/25, 28/20 | mixed, mixed | 43, 42 and 41, 32 | 29, 27 and 30, 15 |
| 49 | st42 | 032418 | 120 | 165 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 10/11, 14/8 | mixed, mixed | 20, 7 and 19, 16 | 14, 10 and 10, 9 |
| 50 | st42 | 032518 | 120 | 173 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 25/24, 25/28 | mixed, right | 39, 45 and 46, 33 | 28, 22 and 31, 21 |
| 51 | st42 | 032618 | 120 | 134 | 33.3 | 2 of 4 | 8,8 | +1.00 to +1.00, lasting 0.32 to 0.32 | 24/24, 21/24 | mixed, mixed | 39, 30 and 36, 33 | 25, 20 and 23, 25 |
| 52 | st42 | 040118 | 130 | 103 | 33.3 | 2 of 4 | 8,8 | +1.00 to +1.00, lasting 0.32 to 0.32 | 26/34, 36/28 | mixed, left | 52, 37 and 56, 43 | 33, 29 and 30, 32 |
| 53 | st42 | 040218 | 130 | 127 | 33.3 | 2 of 4 | 8,8 | +1.00 to +1.00, lasting 0.32 to 0.32 | 25/30, 24/33 | mixed, mixed | 41, 52 and 47, 40 | 20, 29 and 37, 26 |
| 54 | st42 | 040318 | 130 | 132 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 26/43, 33/42 | mixed, mixed | 65, 36 and 74, 55 | 42, 17 and 44, 41 |
| 55 | st42 | 040418 | 130 | 145 | 33.3 | 2 of 2 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 37/34, 30/38 | mixed, mixed | 58, 36 and 61, 46 | 44, 23 and 41, 31 |
| 56 | st42 | 040518 | 130 | 158 | 33.3 | 2 of 4 | 8,8 | +1.00 to +1.00, lasting 0.32 to 0.32 | 22/34, 25/17 | mixed, right | 42, 53 and 53, 46 | 21, 26 and 24, 27 |
| 57 | st42 | 041318 | 110 | 126 | 41.4 | 0 of 1 | none | not recorded | none | none | 47, 18 and 47, 41 | 0, 0 and 0, 0 |
| 58 | st42 | 041418 | 110 | 163 | 41.4 | 2 of 4 | 8,8 | +1.00 to +1.00, lasting 0.32 to 0.32 | 36/26, 31/30 | right, right | 47, 49 and 56, 35 | 40, 27 and 33, 23 |
| 59 | st51 | 042618 | 135 | 134 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 31/22, 28/31 | right, mixed | 38, 41 and 42, 33 | 33, 26 and 34, 19 |
| 60 | st51 | 050418 | 140 | 160 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 30/34, 36/36 | left, mixed | 62, 31 and 47, 21 | 40, 26 and 45, 25 |
| 61 | st51 | 050518 | 140 | 133 | 33.3 | 2 of 4 | 8,8 | +1.00 to +1.00, lasting 0.32 to 0.32 | 48/45, 47/45 | mixed, mixed | 62, 38 and 50, 36 | 50, 45 and 57, 33 |
| 62 | st51 | 050618 | 140 | 115 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 64/41, 53/53 | mixed, right | 88, 61 and 75, 53 | 82, 35 and 58, 36 |
| 63 | st51 | 050718 | 140 | 102 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 35/33, 28/42 | right, right | 57, 27 and 58, 62 | 43, 20 and 48, 27 |
| 64 | st51 | 050818 | 170 | 91 | 33.3 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 23/25, 27/26 | right, right | 39, 27 and 56, 22 | 28, 22 and 43, 8 |
| 65 | st53 | 041618 | 110 | 269 | 41.4 | 2 of 2 | 8,8 | +1.00 to +1.00, lasting 0.32 to 0.32 | 19/19, 14/27 | left, mixed | 37, 20 and 45, 24 | 20, 13 and 30, 16 |
| 66 | st53 | 041718 | 110 | 264 | 41.4 | 2 of 4 | 8,8 | +1.00 to +1.00, lasting 0.32 to 0.32 | 22/30, 20/32 | left, mixed | 59, 19 and 55, 44 | 32, 10 and 42, 20 |
| 67 | st53 | 041818 | 110 | 281 | 41.4 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 40/33, 38/37 | mixed, right | 71, 22 and 75, 56 | 57, 21 and 46, 24 |
| 68 | st53 | 041918 | 110 | 285 | 41.4 | 2 of 4 | 8,8 | +1.00 to +1.00, lasting 0.33 to 0.33 | 31/27, 25/25 | mixed, right | 57, 26 and 66, 33 | 38, 18 and 25, 27 |
| 69 | st53 | 042018 | 110 | 289 | 41.4 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.33 | 26/29, 21/37 | right, right | 47, 28 and 39, 55 | 32, 15 and 33, 33 |
| 70 | st53 | 042118 | 110 | 232 | 41.4 | 2 of 4 | 8,8 | +1.00 to +1.00, lasting 0.32 to 0.32 | 40/37, 39/39 | mixed, right | 70, 51 and 69, 46 | 44, 35 and 48, 28 |
| 71 | st53 | 042318 | 110 | 256 | 41.4 | 2 of 4 | 8,8 | +1.00 to +1.00, lasting 0.32 to 0.32 | 38/33, 33/37 | left, mixed | 74, 33 and 69, 37 | 57, 14 and 46, 24 |
| 72 | st53 | 042418 | 130 | 246 | 41.4 | 2 of 2 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 39/30, 34/38 | mixed, mixed | 61, 39 and 69, 43 | 42, 31 and 39, 29 |
| 73 | st58 | 041118 | 111 | 254 | 41.4 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.33 | 27/33, 34/26 | left, right | 78, 10 and 65, 21 | 42, 19 and 36, 23 |
| 74 | st58 | 041218 | 111 | 274 | 41.4 | 2 of 2 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 28/40, 47/15 | left, right | 91, 17 and 70, 16 | 58, 17 and 43, 12 |
| 75 | st58 | 041318 | 111 | 133 | 41.4 | 2 of 4 | 8,8 | +1.00 to +1.00, lasting 0.32 to 0.32 | 45/23, 38/29 | left, mixed | 73, 34 and 73, 26 | 64, 19 and 43, 9 |
| 76 | st58 | 041418 | 111 | 234 | 41.4 | 2 of 4 | 8,8 | +1.00 to +1.00, lasting 0.32 to 0.32 | 50/35, 45/45 | left, mixed | 107, 29 and 105, 19 | 63, 32 and 57, 23 |
| 77 | st58 | 041518 | 180 | 336 | 41.4 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 48/51, 59/41 | left, mixed | 128, 23 and 117, 38 | 88, 19 and 72, 20 |
| 78 | st58 | 041618 | 180 | 344 | 41.4 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 38/31, 37/39 | left, right | 79, 38 and 86, 20 | 55, 20 and 51, 19 |
| 79 | st58 | 041718 | 180 | 278 | 41.4 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 26/15, 30/19 | left, mixed | 53, 25 and 36, 6 | 35, 21 and 26, 8 |
| 80 | st58 | 041818 | 180 | 327 | 41.4 | 2 of 4 | 8,8 | +1.00 to +1.00, lasting 0.32 to 0.32 | 32/28, 30/33 | left, mixed | 79, 15 and 73, 19 | 55, 7 and 44, 17 |
| 81 | st58 | 041918 | 180 | 373 | 41.4 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 55/27, 53/32 | left, mixed | 108, 26 and 94, 19 | 83, 25 and 47, 12 |
| 82 | st58 | 042018 | 140 | 312 | 41.4 | 2 of 4 | 8,8 | +1.00 to +1.00, lasting 0.32 to 0.32 | 20/18, 23/14 | left, mixed | 42, 27 and 42, 5 | 33, 10 and 29, 3 |
| 83 | st58 | 042119 | 140 | 330 | 41.4 | 2 of 4 | 8,8 | +1.10 to +1.10, lasting 0.32 to 0.32 | 42/37, 41/39 | left, right | 98, 22 and 103, 17 | 68, 15 and 69, 7 |
| 84 | st58 | 042418 | 140 | 294 | 41.4 | 2 of 4 | 8,8 | +1.90 to +2.60, lasting 0.32 to 0.32 | 25/32, 27/35 | left, mixed | 64, 16 and 75, 11 | 47, 5 and 49, 18 |

## 4. The one question

Run on 25 November 2026 under D-265 as approved at Aarushi's second reading
(`docs/bio/2026-11-25_d265_daie2021_scout_spec.md`), positions only, by
`scripts/bio/scout_daie2021_step4.py`, `scripts/bio/scout_daie2021_blur.py` and
`scripts/bio/scout_daie2021_results.py`, the records in `reports/bio/daie2021_scout/`. Sessions 15
and 57 are left out as the spec names them, so 82 sessions enter. The axis leaves out a median of
19.8% of a session's cells, from 8.0% to 47.4%. Intervals are 95% over 1,000 resamples of
sessions.

### 4a. The plan axis and its blur

| row | frame or bin | sessions | held-out trials on their instructed side at the go cue | half the gap reached, seconds into the delay | drift or held-out trials whose lick matches the instruction |
|---|---|---|---|---|---|
| Daie 2021, unfiltered | 33.3, 41.4 or 45.2 ms | 82 | 0.574 (0.567 to 0.593) | 0.06 (-0.48 to 0.59) | 0.651, the control trials' count |
| Chen 2021, unfiltered | 50 ms | 58 | 0.666 (0.617 to 0.710) | 0.02 (-0.05 to 0.12) | 0.706 |
| Chen 2021, filtered | 50 ms | 58 | 0.710 (0.675 to 0.740) | 0.52 (0.38 to 0.62), the record's 0.56 | 0.706 |
| Inagaki 2019, unfiltered | 50 ms | 18 | 0.590 (0.543 to 0.652) | -0.80 (-1.10 to -0.62) | 0.652 |
| Inagaki 2019, filtered | 50 ms | 18 | 0.640 (0.609 to 0.679) | -0.45 (-1.02 to 0.12), the record's 0.22 | 0.652 |

The Daie row is compared with the unfiltered rows, as Aarushi ruled, and the filtered rows stand
as the record of what the instrument has. A trial is read by its instruction alone, so the share
on the instructed side cannot much exceed the share of trials the mouse got right, given in the
last column: Chen's filtered read reaches its 0.706, and Daie's falls 8 points short of its 0.651.
Daie's half-gap time is not separable, its interval spanning the delay's first half second either
way. The rerun's half-gap times for Chen and Inagaki differ from the record's because the record
weights the correct drift trials to stand for all of a session's trials, and the rerun counts
every drift trial once, by its instruction. The held-out sides separate weakly on this axis: their gap at the go cue is a median 0.65
against the trained 2, below zero in some sessions, and at each push's first clean frame it is a
median 23% of the trained gap, quartiles 10% and 31%. The figure is
`reports/bio/daie2021_scout/figures/d265_fig1_single_frame_read.png`, seen by Aarushi (D-37).

### 4b. Where the pushes land

Per onset class, the 96 clear groups' pushed sides first, then their same-side pushes, then the
117 mixed groups apart. The landing is the share of the gap at the first clean frame under
D-260's rule. A count in the band is by point, and by an interval over 1,000 resamples of the
group's trials lying wholly between 0.25 and 0.75.

| groups, side | onset into the delay | group-sides, sessions | landing quartiles | in the band, by point and by interval | pooled share (interval) | photostimulated trials per group, quartiles and range |
|---|---|---|---|---|---|---|
| clear, pushed | 0.1 s | 22, 14 | -0.61, 0.13, 0.36 | 4 and 0 | 0.31 (-4.73 to 4.86) | 29, 36, 38, from 18 to 49 |
| clear, pushed | 1.0 to 1.1 s | 69, 49 | -0.18, 0.19, 0.60 | 14 and 0 | -0.35 (-7.46 to 7.07) | 37, 56, 68, from 26 to 106 |
| clear, pushed | 1.8 to 2.6 s | 5, 5 | -0.26, 0.07, 0.22 | 0 and 0 | 1.33 (-2.88 to 7.45) | 18, 39, 46, from 16 to 57 |
| clear, same side | 0.1 s | 22, 14 | -0.66, 0.02, 0.79 | 1 and 0 | -0.96 (-13.57 to 10.45) | as above |
| clear, same side | 1.0 to 1.1 s | 69, 49 | -0.60, -0.01, 0.66 | 11 and 0 | 0.89 (-7.44 to 10.99) | as above |
| clear, same side | 1.8 to 2.6 s | 5, 5 | -0.04, 0.26, 0.40 | 2 and 0 | -2.11 (-6.57 to 6.83) | as above |
| mixed, from the landing | 0.1 s | 37, 18 | 0.37, 0.92, 1.90 | 10 and 0 | 1.17 (-4.39 to 7.90) | 27, 36, 37, from 19 to 47 |
| mixed, from the landing | 1.0 to 1.1 s | 69, 51 | 0.29, 0.67, 1.39 | 21 and 0 | 0.37 (-10.02 to 8.23) | 39, 58, 71, from 21 to 140 |
| mixed, from the landing | 1.8 to 2.6 s | 11, 8 | 0.24, 0.44, 0.68 | 6 and 0 | 4.24 (-3.14 to 12.70) | 37, 38, 46, from 19 to 62 |

No group-side of any kind has a landing whose interval lies wholly in the band. The pooled shares'
intervals span several gaps at every onset, because the share divides by the held-out gap at the
first clean frame, which is small where the pushes land. The same-side pushes show no consistent
move deeper into the held valley, their medians near zero. The mixed groups' landings run higher,
as taking their direction from the landing makes them, and are not independent of the reading.
Beside the counts, the records' intermediate conditions: Chen 4, Inagaki 2 and 000363 1. One mixed
group's first clean frame falls after the go cue. The figure is
`reports/bio/daie2021_scout/figures/d265_fig2_landings.png`, seen by Aarushi (D-37).

### 4c. Recovery

Every group-side whose landing lies outside the band, pushed or same side, clear or mixed, already
sits within one read sigma of a resting mean at its first clean frame, so the return reads zero
frames throughout. At this blur a push's mean is never more than one trial's spread from a
resting place, and the rule cannot see a return.

## 5. The verdict

- Margin test by the filter: no. On held-out control trials the axis puts 0.574 (0.567 to 0.593)
  on their instructed side at the go cue, 8 points short of the 0.651 their behaviour allows,
  against Chen's 0.666 unfiltered, and where the pushes land the two sides' gap is a median 23%
  of the trained gap. Frames of 33 to 45 ms of GCaMP6s dF/F, with the frames under each push
  discarded, do not place a single state relative to the ridge.
- Margin test by pooled displacement along the axis, no per-trial decode: no. Of the 96 clear
  groups' pushed sides, none has a landing interval wholly in the band at any onset, 4 of 22, 14
  of 69 and 0 of 5 by point, and the pooled shares' intervals span several gaps at every onset.
  Push size here varies only with the group and its onset, and the axis does not carry it
  measurably.
- A limit of the deposit: the mice were 65% correct on control trials, so about a third of the
  trials ended in an error, and that limits how many trials carried a firm plan for any read by
  instruction to find, whatever the instrument.
- The lock: none, since neither test is yes. A future lock on these data would need an axis that
  separates held-out trials early in the delay, which this one built late does not, the
  time-resolved plan axis of D-257's first requirement.

The paper's report of 12 mice photostimulated during behaviour against the 8 its two rounds and
the deposit hold is recorded here as a discrepancy with the paper and not chased.

The scout is closed on Aarushi's ruling of 25 November 2026, after her look at the two figures:
no lock and no further runs on these data (D-265).
