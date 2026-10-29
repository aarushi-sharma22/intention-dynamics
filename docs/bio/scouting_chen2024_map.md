# Scouting note: Chen et al. 2024, DANDI 000363

Written on 2026-10-29 on the pattern of the Finkelstein note. One session file was read by HTTP
range requests and not downloaded, and the other 173 files were read by range requests only for
their light events, go cues, light sites and mouse names. Nothing was registered and nothing was
fitted. Each item says which source states it, or that it is not stated. Where the sources
disagree with each other the row says so, and where they disagree with the brief that asked for
this note the list after the sources says so.

Sources read:

- S1. DANDI 000363, "Mesoscale Activity Map Dataset", read through DANDI's API with no account:
  the dandiset's record, the metadata of the most recent published version 0.231012.2129 and of
  version 0.230822.0128, the one S3 cites, and both versions' asset listings of 174 files with
  their sizes, digests and per-file metadata.
- S2. One session's file, `sub-455219/sub-455219_ses-20190807T134913_behavior+ecephys+ogen.nwb`,
  304,820,059 B, DANDI's SHA-256 digest
  c980c7e70c4bdc03efb3666210dfd4fe266f77499456e8b3f76760a3daac6225, the same blob in both
  versions. It was opened with h5py over a read-only file object that sends HTTP range requests
  to the file's S3 address through an in-memory block cache. Nothing from it was written to disk,
  so its digest was not checked. Nine runs read 63,408,691 B in 791 requests, each run reading
  the file's metadata again. What they read was the metadata, the trials table, the behavioural
  events, the units table's small columns, its observation intervals of 11.5 MB, the spike times
  of 79 ALM units, 5.5 MB, and the first and last spike of 397 units.
- S3. The paper, Chen, Liu, Wang, Colonell, Liu, Hou, Tien, Wang, Harris, Druckmann, Li and
  Svoboda, "Brain-wide neural activity underlying memory-guided movement", Cell 187, 676 (2024),
  10.1016/j.cell.2023.12.035, read as the NIH author manuscript in PubMed Central, PMC11492138, in
  full text: the main text, the STAR Methods, the key resources table, Tables 1 to 3 and the
  legends of the figures and supplementary figures. The quotes below were checked against it. The
  publisher's typeset version and the supplementary PDF were not read.
- S4. The bioRxiv preprint, 10.1101/2023.03.01.530520 version 1 of 2 March 2023, same title and
  the same twelve authors, read as bioRxiv's full-text XML. The quotes below were checked against
  it.
- S5. The other 173 files, read by range requests of 256 KiB for their light events
  (`photostim_start_times`, with power and a site code), their go cue times, their light sites
  in `general/optogenetics`, and the mouse name and session identifier. 1,752 requests read
  458,194,218 B, a median of 10 requests and 2.5 MB a file and at most 15. Two of these files were
  also read in tests of the reader before the count, 32 requests and 27,437,760 B more. No trials
  table, outcome, lick or spike was read from them.

S2 was chosen from S1's listing and S3's Table 2. It is one of the 5 files whose content is the
same in both versions, without the raw voltage that version 0.231012.2129 added to the other 169,
and Table 2 lists for its session insertions into left ALM, right ALM and right midbrain. A first
look by range requests showed its trials table holding 127 trials with light at 5.5 mW on three
sites, so no other file was opened in full. That its light falls at the start of the delay and not
at the end was found only afterwards (section 2).

Against the brief:

- The published version 0.231012.2129 holds 174 files from 28 subjects under "spdx:CC0-1.0",
  with its own DOI, 10.48324/dandi.000363/0.231012.2129, and status Valid (S1). This agrees. Its
  65,700,262,850,745 B are 65.7 TB, because 169 of its files carry raw voltage. S3 cites version
  0.230822.0128, also CC0 with 174 files and 28 subjects, at 53,585,631,708 B.
- The title and the authors agree with S3 and S4. S1 lists other contributors, Susu Chen, Thinh
  Nguyen, Nuo Li and Karel Svoboda, under the title "Mesoscale Activity Map Dataset", and does not
  link the paper.
- 173 sessions agrees with S3 and S4, "69,943 good units recorded across 173 behavioral sessions"
  (S3). S1 holds 174 files. The extra one is SC017's of 2019-02-16, which S3's Table 2 does not
  list.
- The median of 376 units a session is S4's, "hundreds of neurons (median = 376)". S3 gives
  "hundreds of neurons (median = 393)". Both count good units over all areas. S2 holds 463 good
  units among 1,427. The median across files was not counted.
- Silencing in the final 0.5 s of the delay is what S3 and S4 state, "late (final 0.5 s, N = 17)
  in the delay epoch", for 17 of the 25 VGAT-ChR2-EYFP mice. The files start the light 0.5 s
  before the go cue in 122 sessions of 19 mice. In the other 46 sessions with light, from 9 mice,
  S2 among them, it starts with the delay, 1.2 s before the go cue, and in S2 it ends 0.7 s before
  the go cue. Neither S3 nor S4 states this timing (S2, S5).
- About a quarter of trials agrees in round terms. S3 gives "typically 25%" and "~25%". S2 holds
  127 light trials of 630, 20.2%. Across the 168 files with light the median file holds 20.0% with
  late light and 23.1% with early light, from 2.4% to 29.4% (S5).

## 1. Availability

| Item | What the sources say | Status |
|---|---|---|
| Deposit | S3's key resources table gives "Raw and analyzed data, including electrophysiological and behavioral data, as well as related metadata in NWB format." at dx.doi.org/10.48324/dandi.000363/0.230822.0128. S4 says "Aligned electrophysiological and behavioral data, including metadata, has been deposited on dandiarchive.org in the NWB2 format." Only this deposit was found. | Stated by S3, S4, S1 |
| Licence | "spdx:CC0-1.0" on both versions, each with a DOI and status Valid (S1). | Stated by S1. No blocker |
| Size and access | Version 0.230822.0128 holds 53,585,631,708 B, from 133,774,838 B to 866,683,542 B a file, median 288,225,012 B. Version 0.231012.2129 holds 169 files of 130.5 GB to 684.1 GB, with raw voltage, and the same 5 small files of 133.8 MB to 304.8 MB. Open access with no account (S1). Either version is far over the 5 GB that needs Aarushi's approval in one go, so only streaming was used. | Stated by S1 |
| Format | NWB 2.6.0 in S2, one file per session. In version 0.231012.2129 the names end `behavior+ecephys+ogen.nwb` (98), `behavior+ecephys+image+ogen.nwb` (70), `behavior+ecephys.nwb` (5) or `behavior+ecephys+image.nwb` (1). In version 0.230822.0128, 168 end in `+ogen` and 6 do not (S1). | Stated by S1, read in S2 |
| Mice | S1's subject IDs are six-digit numbers. Every file names its mouse in `general/subject/description` and its session in `identifier` with S3's Table 1 names, `SC026` and `SC026_20190807_134913_s20` in S2, and the 28 names map one to one onto S1's 28 subject IDs by Table 2's dates (S2, S3, S5). | Read in S2 and S5 |
| Overlap with Chen 2021 | None found. The 135 Chen 2021 sessions scored under v2 are named `BAYLORGC` with a mouse number and date. Every one of the 174 files names one of S3's 28 mice, SC011 to SC067, and none names a BAYLORGC mouse (S5). S3 states "All procedures were in accordance with protocols approved by the Janelia Research Campus Institutional Animal Care and Use Committee.", and S2's `institution` is Janelia Research Campus. 14 dates hold a session in both sets, fewer than the 18.5 expected if the two sets' dates fell at random over the 358 days they share, and they pair mice inconsistently, SC027 sharing dates with both BAYLORGC85 and BAYLORGC86. | Confident, not proven. The two sets share no identifier, so the check rests on names, institution and dates |

## 2. What the task gives us

| Item | What the sources say | Status |
|---|---|---|
| Epochs | "The sample epoch was followed by a 1.2 s delay epoch." with three tones of 150 ms, 100 ms apart, as the sample, a 0.1 s go cue and a 1.5 s answer period (S3, Behavior and video tracking). In S2 the sample lasts 0.650 s and the delay 1.200 s on all 630 trials, taking each trial's last sample and delay before its go cue. | Stated by S3, measured in S2 |
| Delay | One length, 1.2 s, in S3 and S4. "Licking early during the sample/delay epoch triggered a replay of the epoch." (S3). S2 stores 692 delay starts for 630 trials, 2 to 5 on 35 trials, and the last delay before the go cue is 1.200 s on every trial. Other files' delays were not read. | Stated by S3, S4, measured in S2. One delay, within and across sessions as far as stated |
| Rule | High tone for lick left and low tone for lick right, one rule (S3). S2's `task` is `audio delay` and `task_protocol` is 1 on every trial. Other files' task fields were not read. | Stated by S3, read in S2 |
| Silencing in S3 and S4 | "Photoinhibition of the left-, right-ALM hemisphere, or both hemispheres was deployed on a subset of ~25% randomly interleaved trials (N = 17 VGAT-ChR2-EYFP mice)". "We used 40 Hz photostimulation with a sinusoidal temporal profile (5 mW average power per hemisphere) and a 100 ms linear ramping down during the laser offset to reduce rebound neuronal activity." "We silenced ALM activity during the late delay epoch (last 0.5 s), including the 100 ms ramp-down. Thus, photoinhibition always ended before the 'Go' cue." (S3, Photoinhibition, the same in S4). The Results name one hemisphere only, "one of the ALM hemispheres was transiently inactivated" (S3). | Stated by S3, S4, in conflict with the files on timing and power |
| Silencing in S2 | 127 trials with light, all at 5.5 mW and 0.5 s: 39 on left ALM, 38 on right ALM and 50 on both, the sites `OBIS470_4` at ML -1500, `OBIS470_5` at ML 1500 and `OBIS470_6` at both, AP 2500, 473 nm. On the 119 light trials without an early lick the light comes on at the delay's start, 1.200 s before the go cue to within 0.5 ms, and goes off 0.700 s before it. On the 8 with an early lick it came on at an earlier delay start, 1.20 to 3.26 s before the go cue. | Read in S2, in conflict with S3 on timing and power |
| Light seen in S2's spikes | Among S2's 79 good units in secondary motor area, from 0.1 to 0.4 s into the delay, the median unit fires at 0 to 0.03 of its undisturbed rate on light trials covering its hemisphere, 24 of 28 left units under left light and 46 of 51 right units under right light falling below half, while 4 and 5 units more than double. The summed rate of the unlit hemisphere falls to 0.45 and 0.63 of undisturbed in the light's first 100 ms. In the last 100 ms of the delay the median unit is back at 0.71 to 1.46 of its undisturbed rate. So the light acts where S2's events put it, early in the delay. | Measured in S2, descriptive only |
| Silencing across files | 168 of the 174 files hold light trials, 18,588 in all, every one at 5.5 mW, and the 6 files without `ogen` in their names hold none. In 122 files from 19 mice, every light session from 2019-10-02 on, the light comes on 0.5 s before the go cue. In 46 files from 9 mice, every light session up to 2019-08-08, it comes on at the delay's start, 1.2 s before the go cue (S5). Light-off times were read only in S2. The late group is 17 VGAT-ChR2-EYFP mice, matching S3's N = 17, with the C57BL/6 mouse SC043 and the Emx1-Cre x GtACR1 mouse SC045. The early group is 8 VGAT-ChR2-EYFP mice and the Sst-Cre x Ai32 mouse SC013. | Read in S2 and S5, early timing not stated by S3 or S4 |
| Share of trials | "typically 25%" (S3). S2 holds 127 of 630, 20.2%. Late-light files hold 2.4% to 25.2%, median 20.0%, and early-light files 14.2% to 29.4%, median 23.1% (S5). | Stated by S3, counted in S2 and S5 |
| Per-trial labels | The trials table holds `trial_instruction` (left, right), `outcome` (hit, miss, ignore), `early_lick` (early, no early), `task`, `task_protocol`, `auto_water`, `free_water`, and `photostim_onset`, `photostim_power` and `photostim_duration`, which read `N/A` without light. `photostim_onset` counts from the trial's start, not from the delay. The go cue is not in the trials table. It, the sample and delay starts and stops, the trial end and every left and right lick are event times in `acquisition/BehavioralEvents`. The light's site is not in the trials table either, only as the code in `photostim_start_times/control`, 4, 5 or 6, read against the sites' names (S2). | Read in S2 |
| Laser trace | None. Each light trial stores its start and stop time and its power, but no trace, so the 40 Hz waveform, the ramp and the masking flash are known from S3 alone. `BehavioralTimeSeries` holds only video tracking of the jaw, nose, tongue and whisker, and `stimulus` is empty (S2). | Read in S2. Per-trial timing stored, trace not stored |
| Behaviour | "Bilateral ALM photostimulation reduced behavior performance from 83.2% to 71.7% (N = 17 VGAT-ChR2-EYFP mice, n = 93 sessions)." (S3). In S2, without light and without an early lick, 386 of 461 trials are correct, 83.7%. S2's counts by light site are in section 5. | Stated by S3, counted in S2 |

## 3. What the recordings give us

| Item | What the sources say | Status |
|---|---|---|
| Probes and areas | Up to five Neuropixels 1.0 or 2.0 probes a session, aimed at ALM, striatum, thalamus, midbrain, medulla and other areas (S3, Table 2). S2 has three Neuropixels 1.0 probes, insertion 1 in left ALM, 2 in right ALM and 3 in right midbrain, matching Table 2 and each electrode's `location`, which reads `left ALM`, `right ALM` or `right Midbrain` (S2). | Stated by S3, read in S2 |
| Units in S2 | 1,427 sorted units with spike times, 409 on the left ALM probe, 676 on the right ALM probe and 342 in midbrain. `classification` marks 463 as good, 151, 246 and 66 on the three probes, and the other 964 as unlabelled. S3 analyses only units the classifier labels good. A separate `unit_quality` column marks 884 good and 543 multi. | Read in S2 |
| Areas in S2 | `anno_name`, "brain region annotation of the classified unit", holds a CCF area for each good unit and is empty for every unlabelled one. The left ALM probe's good units lie in orbital area (94), secondary motor area (28), frontal pole (21) and olfactory areas (8). The right ALM probe's lie in orbital area (174), secondary motor area (51) and frontal pole (21). The midbrain probe's lie in superior colliculus (28), pontine reticular nucleus (21), pedunculopontine nucleus (9) and midbrain reticular nucleus (8). | Read in S2 |
| Selecting ALM | Two fields. The probe's target comes from `electrode_group`, whose description gives the insertion number, read against Table 2 or the electrodes' `location`. The CCF area comes from `anno_name`. S3 divides ALM "into a medial part in secondary motor cortex, containing high levels of choice-related activity, and a lateral part in primary motor cortex". S2 holds no unit in primary motor area, so its ALM units in that sense are the 79 good units in secondary motor area, 28 left and 51 right. S3's "This method yielded 8717 good units from ALM" over Table 2's 209 ALM insertions is 41.7 an insertion, computed here and close to S2's 28 and 51, not to its 151 and 246, so S3's ALM is probably the motor-cortex part. | Stated by S3 in part, read in S2, S3's selection inferred |
| Units per trial | Not stated by S3 or S4, which give a median of good units a session over all areas. By the Chen card's count, the median over the trials used of the units recording a trial, S2 holds 79 ALM units on its 364 undisturbed correct and incorrect trials without an early lick that fall in the recording, 28 in left ALM and 51 in right ALM. Counting every good unit on the two ALM probes gives 397, 151 left and 246 right, and every sorted unit there 1,085. The 96 light trials of the same kind give the same medians. S2 stores `obs_intervals`, "the observation intervals for each unit", but they are the same 505 trial windows for every unit, trials 126 to 630, and `is_good_trials` is true for every unit and trial, so they mark the recording's span, not each unit's. Counting by a unit's first and last spike, as the Guo note did, gives the same medians, 79 and 397, with first spikes from 1679.6 to 1780.5 s and last spikes from 5135.9 to 5167.7 s. The ALM units hold no spike in trials 1 to 125. Beside Chen's 127 and Inagaki's 48. | Not stated by S3 or S4. Computed in S2 |
| Units in total | "Overall, the data set consisted of 69,943 good units recorded across 173 behavioral sessions, from which 655 probe insertions were made." (S3). S4 gives 66,002 good units, 8456 of them in ALM against S3's 8717. S3's Figure 1J legend says 660 penetrations, and its Table 2 lists 655 insertions. | Stated by S3, S4, in conflict by five insertions and between versions |
| Units a session | Median 393 good units a session in S3, 376 in S4, over all areas. S2 holds 463. Not counted across files, since that would need each file's units table. | Stated by S3, S4, one session read |
| Hemispheres | Table 2 lists ALM insertions on 145 of its 168 mouse-days, both hemispheres on 59, left only on 45 and right only on 41, counted here. S2 has both (S3, S2). | Stated by S3, read in S2 |
| Outcomes and side | Per trial, `trial_instruction` and `outcome`. The first stored lick after the go cue agrees with them on all 573 of S2's trials with a response and no early lick (S2). | Read in S2 |

## 4. Trial counts

| Item | What the sources say | Status |
|---|---|---|
| Per session | S3 gives a mean of 476 trials a session, from 130 to 785. The files hold 264 to 800 go cues, mean 545.9 and median 534 (S2, S5). S2 holds 630 trials, 505 of them in the recording, with 513 hits, 109 misses, 8 with no response and 50 with an early lick. | Stated by S3, counted in S2 and S5, in conflict on the range |
| Training trials | S2 holds 308 undisturbed correct trials without an early lick in the recording, 130 lick-left and 178 lick-right, half of which would train a decode. S3 selects sessions with "at least 50 correct lick left and lick right trials each". | One session read |
| Light and error trials in S2 | 116 light trials with a response and no early lick, 96 of them in the recording, and 71 undisturbed incorrect trials without an early lick, 56 in the recording. | One session read |
| Sessions with light | 168 of 174 files (S5). Late light: 122 files, 12,773 light trials, 8 to 164 a file, median 107. 112 files hold left, right and both, 8 left only and 2 right only. Early light: 46 files, 5,815 light trials, 74 to 188 a file, median 126.5. 21 hold left, right and both, 18 left and both, 6 right only and 1 left only. | Counted from S5's light events, outcomes not read |
| Beside the v2 toy | The 46 early-light sessions hold 5,815 light trials. At S2's share, 96 usable of 127, that is about 4,400 light trials with a response, no early lick and units recording, and 41 of the 46 sessions are in VGAT-ChR2-EYFP mice. S3's n = 93 sessions of bilateral late light sit beside S5's 104 VGAT-ChR2-EYFP files with late bilateral light. | An estimate from one session and S5's counts |

## 5. What the test would be

The push here is ALM silenced on itself, as in Inagaki 2019 and Chen 2021, at three sites and one
power. On the 46 sessions with early light the light starts with the 1.2 s delay (S5), and in S2 it
lasts 0.5 s and leaves 0.7 s of delay before the go cue, so the last 100 ms of the delay read where
activity returned, which A and C ask. On the 122 sessions with late light the 0.5 s ends at the go
cue and includes the 100 ms ramp (S3), so the last 100 ms of the delay read the light itself, and
those sessions give only the flip share from outcomes. Each claim is taken model-based and pooled.

| Claim | Model-based | Pooled |
|---|---|---|
| A, more than one resting state along the plan axis | Not yet. The grid forward filter needs a decoded position on each trial. S2 holds 79 ALM units a trial, between Inagaki's 48, where v1 was blind and the pooled reading error R was 1.83, and Chen's 127, where it was 0.542 (`reports/bio/nuisance_table.md`). Counting all 397 good units on the ALM probes passes Chen's count, but most lie in orbital cortex, and whether they carry the plan axis is not known. R has not been measured on this data. | Yes, on the 46 early-light sessions. The endpoints over the last 100 ms of the delay come 0.6 s after the light ends, where S2's median ALM unit is back at 0.71 to 1.46 of its undisturbed rate. Not on the 122 late-light sessions, where that window is the ramp. |
| B, the state follows the plan and not the cue | No. A cue-indexed and a lick-indexed well differ by session only under a changed rule, and S3 describes one rule. S2's task and protocol are the same on every trial, and other files' were not read. | Yes in form, on any session. On undisturbed incorrect trials the lick's side follows from `trial_instruction` and `outcome`, and the coding direction comes from correct trials. S2 holds 56 such error trials and 308 correct ones in the recording. |
| C, a push past the margin flips and a push short of it recovers to one of the two states | Not yet, for the reason given under A. The light-off gate could be read per trial from `photostim_stop_times`. | Yes on the early-light sessions, with three site-and-power conditions at most, left ALM, right ALM and both, all at 5.5 mW. 21 of the 46 hold all three. Flip share by condition from outcomes alone, on all 168 sessions with light. The pooled flip share of the design reads endpoints over the last 100 ms of the delay, so it is readable on the 46 early-light sessions only, since on the 122 late-light sessions the light covers that window. No file holds a second power, so the push varies only by site. |
| D, errors grow with the delay at the rate the store's lifetime sets | No. | No. S3 and S4 give one delay, 1.2 s, and S2's is 1.200 s on every trial. Other files' delays were not read. |

A push on one hemisphere should drive the state toward one well, so its flips should fall on the
trials whose plan was the other side. S2's outcomes are counted from the stored outcomes with no
fitting, on trials with a response and no early lick. Under left and bilateral light the extra
errors fall on lick-right trials, the mouse licking left. Under right light they do not rise on
lick-left trials.

| Condition, one session (S2), no fitting | Instructed side | Trials | Right licks | Share |
|---|---|---|---|---|
| No light | left | 203 | 34 | 17% |
| No light | right | 254 | 217 | 85% |
| Left ALM, 5.5 mW | left | 19 | 2 | 11% |
| Left ALM, 5.5 mW | right | 15 | 9 | 60% |
| Right ALM, 5.5 mW | left | 14 | 1 | 7% |
| Right ALM, 5.5 mW | right | 21 | 16 | 76% |
| Both ALM, 5.5 mW as stored | left | 28 | 1 | 4% |
| Both ALM, 5.5 mW as stored | right | 19 | 9 | 47% |

## 6. Traps

- The light's timing changed between 2019-08-08 and 2019-10-02. S3 and S4 state only the late
  timing, and S2 and 45 other sessions have the light at the delay's start (S5).
- `photostim_onset` counts from the trial's start, so the light's place in the delay must be read
  from the events, the go cue and the delay starts (S2).
- The stored power is 5.5 mW on every light trial against S3's 5 mW average per hemisphere, and
  whether the one stored number is per hemisphere on bilateral trials is not stated.
- One power in all 18,588 light trials, so push strength varies only between one site and both.
- SC043 is a C57BL/6 mouse with no opsin, and its 6 files hold 634 light trials, which are light
  without silencing. SC045 is an Emx1-Cre x GtACR1 mouse and SC013 an Sst-Cre x Ai32 mouse, so 3
  of the 28 mice carry no opsin or another one than the VGAT-ChR2-EYFP mice (S3, Table 1).
- No laser trace and no masking flash are stored, only each light trial's start, stop and power.
- Every good unit on S2's ALM probes is an ALM unit by probe, but only 79 of its 397 are in
  secondary motor area by CCF, and 268 are in orbital area.
- `obs_intervals` and `is_good_trials` are the same for every unit in S2, so neither tells when a
  unit was recorded. By first and last spike the 397 units span the whole recording.
- S2's first 125 trials hold outcomes and light but no ALM spike. The units' observation
  intervals begin at trial 126, 1679.6 s into the session.
- `classification` (good, unlabelled) and `unit_quality` (good, multi) are different labels, and
  `anno_name` is empty for every unlabelled unit (S2).
- Early licks replay the sample or delay, and on S2's 8 early-lick light trials the light came on
  at an earlier delay start, up to 3.26 s before the go cue.
- After the light ends in S2 the summed motor-cortex rate on a lit side runs 1.1 to 1.6 times
  undisturbed through most of the 0.7 s left, and 0.99 to 1.16 times in the last 100 ms.
- Under right light in S2 errors on lick-left trials fall to 1 of 14, against 34 of 203 without
  light, so that site's push does not show in the outcomes of this session.
- 174 files against 173 sessions, the extra file SC017's of 2019-02-16, not in Table 2.
- 655 insertions in S3's Methods and Table 2 against 660 penetrations in its Figure 1J legend.
- S3 and S4 differ on the units, 69,943 against 66,002 good units and a median of 393 against
  376 a session, so the deposit and the paper's counts may come from different sortings. S2 was
  read from a file the same in both of S1's versions, while the other 169 were replaced in
  0.231012.2129, and whether their units changed was not checked.
- S1's subject IDs differ from S3's mouse names, and only the files and Table 2's dates join them.

## Can this data test the store?

Model-based tests: not yet. S2's ALM holds 79 units a trial in motor cortex, 397 counting every
good unit on its two ALM probes, beside Chen 2021's 127 and Inagaki's 48. The model-based
instrument decodes a position on every trial and was blind at Inagaki's 48, and its reading error
at 79 units has not been measured.

Pooled tests: yes. They average along the coding direction and need fewer units, and 79 a trial
is enough to build one. The 46 sessions with light at the delay's start leave, as in S2, 0.7 s of
delay after the light, at three sites and one power, and every session holds undisturbed error
trials.

- A: pooled, on the 46 early-light sessions.
- B: pooled, on undisturbed error trials of any session.
- C: pooled, recovery and the endpoint flip share by site on the 46 early-light sessions, three
  conditions at one power, 21 of the 46 holding all three. On the 122 late-light sessions the
  light covers the last 100 ms, so only the flip share from outcomes can be read there.
- D: neither, with one delay of 1.2 s.

Nothing was fitted. S2's outcomes, the licks on its 127 light trials among them, and the spike
times of its 79 motor-cortex ALM units were read for this note. If this dataset is ever scored,
S2 belongs to the fit half by rule, as Finkelstein's S5 did (D-188). The other 173 files were read
only for their light events, go cues, light sites and mouse names.
