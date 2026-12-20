# Phase 1, the fly datasets, from documents and metadata only

Written by a reviewer with fresh context on 11 December 2026 under D-377 phase 1. Nothing under
the data root was opened beyond ls and find, plus four JSON record files and five markdown READMEs
that are metadata. No .mat, .h5, .csv, .xlsx, .json.gz or zip member was read. Every fact names its
source by a key from the list that follows.

## Source files

| key | path |
|---|---|
| S1 | `docs/bio/unread_inventory.md` |
| S2 | `docs/bio/scouting_fly_central_complex.md` |
| S3 | `docs/bio/scouting_kim2017.md` |
| S4 | `docs/bio/scouting_fly_kim2017.md` |
| S5 | `docs/bio/scouting_kim2019.md` |
| S6 | `docs/bio/scouting_mussellspires2024.md` |
| S7 | `docs/bio/scouting_dan2024.md` |
| S8 | `docs/bio/2026-11-26_d273_kim2017_scout_spec.md` |
| S9 | `docs/bio/2026-11-26_d274_kim2019_scout_spec.md` |
| S10 | `docs/bio/2026-11-25_d266_mussellspires2024_scout_spec.md` |
| S11 | `docs/bio/2026-12-08_d317_split_inventory.md` |
| S12 | `docs/bio/2026-12-08_d320_split_lists.md` |
| S13 | `reports/bio/fly_unread_subsets.md` |
| S14 | `docs/bio/2026-11-30_fly_unread_subsets.md` |
| S15 | `data/registry.yaml` |
| S16 | `docs/decisions.md`, rows D-265 to D-377, read by grep only |
| S17 | `docs/bio/2026-12-11_d374_hold_drive_law_spec.md` |
| S18 | `prereg/bio_fly_prediction.md` |
| S19 | `prereg/bio_fly_dark_holding.md` |
| S20 | `prereg/bio_fly_k_measurement.md` |
| S21 | `prereg/bio_split_prediction.tsv` |
| S22 | `docs/bio/2026-12-08_d319_exposure_unseen_twins.md` |
| S23 | `reports/bio/kim2017_scout/sessions_table.md` |
| S24 | the data root, `kim2017_scout/records_2026-11-26/collections_3924055.json` |
| S25 | the data root, `kim2019_scout/record/articles_12106824.json` |
| S26 | the data root, `kim2019_scout/extracted/plasticity_pub/README.md` |
| S27 | the data root, `mussellspires2024_scout/zenodo_10145317/README.md` |
| S28 | the data root, `mussellspires2024_scout/shared_data_FC2_stimulation_README/README.md` |
| S29 | the data root, `mussellspires2024_scout/shared_data_EPG_FC2_imaging_README/README.md` |
| S30 | the data root, the Maimon lab code archive's README under `zenodo_10232698` |
| S31 | the data root, `dan2024_scout/record/articles_25655817.json` |
| S32 | the data root, directory listing by ls and find only |

## Two findings about the holdings themselves

1. The registry lists no fly deposit. `data/registry.yaml` (S15) holds five entries, all mouse, and
   `data/manifest.json` has no kim2017, kim2019, mussellspires or dan2024 entry. The fly holdings
   exist only as the four scout folders under the data root (S32) and are described by the
   scouting notes, not by the registry.
2. What sits in the data root now (S32, sizes by du): kim2017_scout 16 GB (the four processed
   zips, 9 single session files fetched in the October and November scouts, the code zip, the
   records), kim2019_scout 22 GB (the tar and its extraction, 303 .mat files),
   mussellspires2024_scout 452 MB (the two imaging folders extracted, 181 .h5 files, the xlsx,
   the code, the READMEs, the
   27 GB processed zip deleted on 26 November 2026 by her ruling, S6), dan2024_scout 16 KB (one
   record JSON, nothing downloaded, S7).

A note on the waiting period. No fly dataset here has a delay period. The D-374 spec (S17)
defines the fly's wait as the dark or undisturbed stretch, and every "during the wait" statement
below uses that reading: for Kim 2017 the darkness after the bar goes off, for Kim 2019 the 15 s
dark periods and the closed loop scene trials, for Mussells Pires the closed loop walking between
jumps or lights.

## 1. Kim, Rouault, Druckmann and Jayaraman 2017 (Janelia figshare collection 3924055)

Licence CC BY-NC 4.0 on every record, with the code archive's data agreement asking that any
redistribution carry its terms, ruled a notice requirement (S3).

### Recorded states

| state | what the documents say | source |
|---|---|---|
| compass bump, one state only | 16 ROIs a session, the wedges of the ellipsoid body ring, each the mean fluorescence of its pixels, not dF/F, with odd line and even line series since the light shares the scan. Volumes of 0.070 to 0.133 s by protocol. The deposit's Bayesian files add per frame the bump count, position, amplitude and kappa | S3, S4 |
| cell type | the driver is named only ss96x3 or ss96xop6f in file names and the deposit does not state the cell type (S3, S4). The collection record's tags list "E-PG", "calcium imaging", "optogenetics" (S24), and later papers cite it for E-PG neurons (S2) | S3, S4, S24, S2 |
| indicator | unknown from the documents. The only hint is the line name ss96xop6f in the visual environment files' fly_info | S3 |
| behaviour | `behavior_original` at 1 kHz: time, panel pattern index, panel x (1 to 88 around the arena) and y (bar or blank), left and right wing beat amplitudes, their difference, wing beat frequency and an air puff channel, plus the same downsampled to each imaging frame. A second ROI whose frame to frame change the code stores as leg movement. Head fixed tethered flight | S3, S4 |
| goal cells | none imaged | S3 |

### The task and its goal

Head fixed flying flies in closed loop with a bar, and no goal. The held sentences: the collection
record's abstract, "We combined two-photon calcium imaging in head-fixed flying flies with
optogenetics to overwrite the existing population representation with an artificial one, which was
then maintained by the circuit with naturalistic dynamics" (S24, quoted also in S2). The methods,
as quoted in S18 from the paper's text extracted locally: "a visual bar was presented to engage
the fly in closed-loop control" before the light and "removed at the onset of the optogenetic
stimulation". No sentence defines a goal, and the scouting notes say so: "a held heading, a
continuous angle, and no instruction or outcome" (S3). The K protocol takes the pre-light heading
as the goal by its own rule, not the task's (S20).

### Conflicting inputs held

| subset | the input, timing, size, trials | status | source |
|---|---|---|---|
| visual shifting, archive 01 | closed loop with a bar, jumps of 60°, 90°, 120° and 150° either way, with 10 s dark periods (`da_02_jump_vs_flow.m`). 10 sessions, 840 trials, 18 to 20 July 2016. Timing of the jump within a trial: unknown from the documents | unread, M1's declared subset, outside the split, stays unopened until M1 is scored (D-349) | S3, S14, S16 |
| two sites lit at once, archive 04 | the supplement as quoted in S18: "Fixed laser power (18.4 mW) was used for one position, and 18 different laser powers (evenly divided from 0 to 83 mW, 3 repetitions for each) were used for the other", the light on for 100 frames (1.842 s). 10 sessions, 610 trials of 9 or 90 s. Per session 61 trials, 60 lit of 9 s and one 90 s trial with no light, lights on frames 101 to 200 or 201 to 300 | unread, in the 11 fly reserve, closed | S3, S18, S13 |
| bump shifting lights | the bar holds the bump until about 0.13 s after the light's onset, then the panel goes blank. The conflict between bar and light lasts 0.13 s, so this is a replacement, not a conflicting input design | read | S3, S4 |

### Removals and replacements held

| subset | what is done | population, moves or removes | repair from another store | status | source |
|---|---|---|---|---|---|
| bump shifting, archive 04 | 13 sessions, 480 lights, one a trial of 6.5 s, 0.99 s at setting 35 ("35% stimulation", no milliwatt stated, 2.3 mW a setting given only in the two site power script) at one of 4 to 9 sites, 4.4 to 4.6 s imaged in darkness after | compass, moved to the lit site in 58% to 89% of readable landings by distance | the bar is gone, so no repair from the scene. The paper says the bump's movement "was, on average, uncorrelated to the animal's turning movements in darkness" (S18 quoting the paper), and the scout found correlations of 0.09 either way with the wings (S4). The bump still drifts back toward the bar set place, 24 of 43 trials by 3.5 to 4.0 s (S4), the mean share falling from 0.90 to about 0.3 to 0.5 by 4 s (S3), its origin unresolved | read, D-273 | S3, S4, S8 |
| control without CsChrimson | 10 sessions, 400 lights of 8.5 s trials, same setting | no CsChrimson, the light's artefact only, 1% to 3% at site | none needed | read, D-273 | S3 |
| two site power and three site power, archive 10 | 11 and 10 sessions, 734 and 781 lights, panel blank throughout, a reference light of 2.9 to 3.2 s at a fixed wedge then a second light of 3.05 to 3.13 s at a stepped setting (3 to 31), 3.4 to 4.2 s imaged after, at least 6.25 s dark before the next | compass, the second light moves it from the reference site, 88% to 96% at site in three site power | no bar at any time. Same return question as above | read, D-273, read again in the D-358 rehearsal (S19) | S3, S8 |
| behaviour under bump shifting, archive 12 | 10 sessions, one continuous 600 s trial each, the bar in closed loop, lights of 2.5 s, the authors kept 47 trials from 10 flies, fig. S2E | compass moved while the fly steers, the turning read 1 to 2.5 s after onset | the bar is in closed loop during the session (S20, D-278). Whether the bar stays on through the light: unknown from the documents | unread, under the K lock prereg-fly-k-v1 (D-279), 40 files hashed, no file opened, D-350 asks a leak note before "score" | S14, S20, S16 |
| dose-response, archive 04 | 9 sessions, 549 trials. The supplement as quoted in S18: 19 levels of laser power "evenly divided from 0 to 83 mW", each three times, lights on frames 101 to 200 (1.8 to 3.6 s) of 9 s trials, one 90 s trial with no light a session. The code calls it a control comparing the light's fluorescence with the bump's (S3) | a push scale, fluorescence against power | none | unread, in the 11 fly reserve, closed | S3, S18, S13 |
| visual environments, archive 01 | 10 sessions, 450 trials, 100 each in darkness, with a bar and in a complex scene, no light | no push | none | read, D-273 (dark trials for the read noise, every volume's phase for the floor) and D-365 (k fitted on the dark trials), the positive control in D-372 | S13, S19 |

### Animals, sessions, trials

93 sessions, 85 flies inferred from date and letter, the deposit counting no flies (S3). Per
subset: bump shifting 13 sessions, control 10, two site power 11, three site power 10,
dose-response 9, two sites lit at once 10, behaviour 10, visual environments 10, visual shifting 10
(S3, S23). The dose-response and two sites subsets together hold 11 flies, 8 of them in both (S1,
S11). The split inventory counts 85 animals, 54 read, 31 unread, 20 in M5 or K, 11 eligible (S11).

### Read status and the reserve

| subset | status | by | source |
|---|---|---|---|
| bump shifting, control, two site power, three site power | read | D-273 step 4, every session, and the note of 2 November on 4, 1, 1 and 1 sessions. The 21 power flies read again, in sample, in the D-358 rehearsal | S13, S19 |
| visual environments | read | D-273 (dark trials and floor), D-365 (dark k), D-372's positive control | S13, S19 |
| visual shifting, 10 flies, 40 files | unread, M1's declared subset, outside the split, unopened until M1 is scored | D-349, L-06 | S13, S16, S12 |
| behaviour under bump shifting, 10 flies, 40 files | unread under the K lock | D-279, D-350 | S13, S20 |
| dose-response and two sites lit at once, 19 sessions, 57 files | the 11 unseen flies, the reserve | D-320, D-371, D-375 | S12, S18, S19 |

The 11 reserve flies are 20160613a, 20160613b, 20160614a to 20160614f, 20160615a, 20160615b and
20160615d, in 19 sessions of `04._powerbox_bump_shifting.zip`, named in S21 and S18. Their subsets
are the dose-response protocol (9 sessions) and the two sites lit at once protocol (10 sessions).
What was seen of them: trial counts, kinds, light settings, ROI counts, frame windows and frame
intervals, no signal (S12, S21, S22). D-371 made their dark trials the one use and their lit trials
a reserve, D-372's dark holding design failed its verdict on 11 December 2026 with none of the 11
opened, and D-374 and D-375 keep them closed until her "score".

### Can the two numbers be computed on Kim 2017

Hold share for the compass. On the read subsets, no: the only input delivered while another input
holds the bump is the bar's 0.13 s overlap with the light, and the power protocols' lights are
sequential, not concurrent (S3, S4). In form, yes on two unopened subsets: visual shifting, where
the bar jumps 60° to 150° during closed loop with the bar as the original input of the same kind
(S14), and two sites lit at once, where a fixed 18.4 mW light and a stepped light at a second site
are on together, the like for like design the hold share asks for (S18). Both stay closed, the
first under M1, the second in the reserve.

Drive share for the compass. No, as the law defines it: the task defines no goal and no goal
matching action (S3, S20). The nearest is the K locked behaviour subset, where the light replaces
the compass with the bar in closed loop and the turning is read, the K protocol taking the
pre-light heading as the goal by its own rule (S20). That could give a replacement form drive share
with a stand in goal, under the lock, and the compass could be repaired from the bar, so it would
be a lower bound at best.

## 2. Kim, Hermundstad, Romani, Abbott and Jayaraman 2019 (Janelia figshare 12106824)

Licence CC BY-NC 4.0, no data agreement in the archive, whose README carries only code licences
(S5, S26).

### Recorded states

| state | what the documents say | source |
|---|---|---|
| compass bump, one state only | 16 ROIs, the wedges of the ellipsoid body, 6 planes a volume at 0.017 s a frame, about 0.10 s a volume, series per frame in `TP_data` plus a second single series `TP_data2`. No bump position stored. The record's tags name "E-PG neurons", "two-photon calcium imaging", "CsChrimson" | S5, S25 |
| lines | ss96xop-3-C, ss96xop6f and ss96x3 from file names. Indicator: unknown from the documents | S5 |
| behaviour | about 1 kHz: time, panel pattern index, x and y, left and right wing beat amplitudes, their difference, wing beat frequency, air puff, the same channels as Kim 2017. Tethered flight | S5 |
| goal cells | none imaged | S5 |

### The task and its goal

Tethered flight in closed loop with bars, scenes or objects. The record's description: "Here we
combine two-photon calcium imaging and optogenetics in tethered flying flies with circuit
modelling, and show how the correlated activity of compass and visual neurons drives plasticity"
(S25). No goal is defined by the task: "a held heading and its mapping to a scene, a continuous
angle, with no instruction or outcome" (S5).

### Conflicting inputs held

| group | the input | status | source |
|---|---|---|---|
| OFFSET04 training, in the six CsChrimson groups | two 300 s training trials a session in which CsChrimson drives the bump while the scene holds still at 9 places in turn, so the light and the scene are on together. The light's place, timing and power are not in the deposit, and the light is read from the bump itself. 60 s scene trials with 15 s of darkness before each | read, D-274 | S5, S9 |
| partial mapping half map trials | the scene shown over 60° or 180° of the ring, apparently under the light too, an inference from the raw values | read, D-274 | S5 |
| OFFSET08v3 inverse mapping | "a scene that moves the wrong way with the fly's turns", a scene rotation against self motion, 8 flies, 8 trials each (dark, one bar, inverse) | unread, measure set, M4 drafted on it | S5, S12, S1 |
| scene jumps | none in the documents. OFFSET10 and OFFSET12 form a mapping with no remapping, scenes shown after darkness | OFFSET10's two groups unread under M3, OFFSET12 read | S5, S14 |

### Removals and replacements held

The training light replaces the compass position while the scene is on. The compass can be
repaired from the scene, and what the data show is the reverse: the scene's mapping re-forms
around the lit position, the actual shift 0.84 to 0.89 of the attempted, with 0.79 to 0.91 kept at
120 s and 195 s (S5). Controls: 10 flies without CsChrimson, 10 with CsChrimson and the panel blank
through training, 10 with two bars and no training (S5, S9). No behavioural goal readout exists in
any group (S5).

### Animals, sessions, trials

142 sessions, one fly each, 14 to 27 minutes (S5). Groups and trials a session: OFFSET04 natural
scene 10 flies 22 trials, one bar 8 and 22, opposite rotation 6 and 22, control no CsChrimson 10
and 22, control no visual stimulus 10 and 22, two bars 10 and 22 (one with 17), inverse mapping 8
and 8, OFFSET10 Janelia scenes 10 and 18, OFFSET10 unreliable scenes 10 and 18, four objects
elevation over time 10 and 18, OFFSET12 10 and 26, OFFSET07 and its v2, v4, v5 10 each with 18, 16,
16 and 18 (S5). Split inventory: 142 animals, 104 read, 38 unread, 20 in M5, 18 eligible, all 18
whole in the measure set (S11, S12).

### Read status

| group | status | source |
|---|---|---|
| six CsChrimson groups, 54 flies, and four partial mapping groups, 40 flies | read, D-274 step 4, OFFSET04's and OFFSET07's offsets in the inventory, and 49 flies scored again as D-372's negative control | S13, S19 |
| OFFSET12, 10 flies | read, D-274 step 3 recorded the authors' deposited offsets from `OFFSET10_data.mat`, which holds OFFSET12's flies | S13, S1 |
| OFFSET10 Janelia scenes and OFFSET10 unreliable scenes, 10 flies each, 40 files | unread, M3's declared subset, outside the split, unopened until M3 is scored | S13, S16 (D-349) |
| four objects with elevation over time, 10 flies, 20 files | unread, measure set, any use needs a logged decision | S13, S16 (D-349) |
| OFFSET08v3 inverse mapping, 8 flies, 16 files | unread, measure set, M4 drafted on it | S13, S1 |

### Can the two numbers be computed on Kim 2019

Hold share for the compass. No for a scene jump, since the documents record none. The training
light against the scene is a conflicting input in form, and D-274 read the compass following the
light nearly fully during training, but the light's strength is not recorded, so the like for like
denominator is missing and the read is taken under light evoked fluorescence, threat 4 in S17. The
inverse mapping group holds a scene rotation against the fly's own turning and could give a follow
share of the scene against self motion, unread.

Drive share for the compass. No: no behavioural goal readout and no goal defined by the task (S5,
S11).

## 3. Mussells Pires, Zhang, Parache, Abbott and Maimon 2024 (Zenodo 10145317, code 10232698)

Licence CC BY 4.0 on both records, the code MIT, raw data on request (S6, S27, S30).

### Recorded states

| state | what the documents say | source |
|---|---|---|
| FC2 goal bump, no light | 16 fan-shaped body column ROIs, raw F "(mean pixel value)" in a GCaMP channel `c1` and a tdTomato channel `c2`, line VT065306-AD-VT029306-DBD, 9 flies with sytGCaMP7f and 6 with GCaMP7f, 5.03 Hz, 7,600 frames over 1,535.5 s | S6, S29 |
| FC2 goal bump under stimulation | the same ROIs, sytGCaMP7f with CsChrimson (16 flies) and without (10 control flies), 3.36 Hz, 3,200 frames over 962.7 s, plus `fb_roi_X_photostim` and `stim_pos` A, B or inter-trial | S6, S28 |
| EPG compass bump | 60D05, 16 protocerebral bridge glomeruli 2 to 17, "roi 1 and 18 for EPG recordings are absent", 9 flies, 5.03 Hz, in different flies from FC2. Indicator: unknown from the documents beyond "GCaMP channel" | S6, S29 |
| PFL3 and PEG electrophysiology | 31 cells, PFL3 15 left and 6 right, PEG 7 left and 3 right, VT000355-AD-VT037220-DBD, 50 Hz behaviour with Vm and spike rate and 10 kHz Vm with spikes | not extracted, zip deleted, S6 |
| PFL3 LAL imaging | 57C10-AD-VT037220-DBD, 10 flies, 18 recordings | not extracted, S6 |
| PFL3 LAL stimulation | PFL3 CsChrimson 10 flies, control 7, PFL1 CsChrimson 7 | not extracted, S6 |
| wind task | behaviour only, 332 flies, TNT and shibire silencing in several lines | not extracted, S6 |
| behaviour | 50 Hz `_abf.h5`: t, heading (ball yaw), side, forw, xstim (bar position on the arena), stimid (open loop voltage), temp. Head fixed walking on a ball | S28, S29, S6 |

### The task and its goal

Menotaxis, the fly's own goal, not trained. The held quotes from the paper (in S2): "we
co-expressed the red-shifted channelrhodopsin CsChrimson40 and sytGCaMP7f4 in FC2 neurons and used
a two-photon laser to repeatedly reposition the FC2 bump at one of two locations" and "the
behavioural angles flies stabilized for the two stimulation locations differed by 166°, on
average". The scout's task line: "Head-fixed flies walk on a ball and hold an arbitrary heading to
a bar in closed loop, called menotaxis (S7). The goal is the fly's own, not trained" (S2). No
sentence defines a task goal. The authors' goal per bout is behavioural, the circular mean of the
bar position over a bout's walking samples, 169 bouts in 17 flies (S6). The paper's full text is
not held in the repository, only these quotes.

### Conflicting inputs held

Bar jumps of 90° either way, 1.99 s in open loop, 5 of each sign in every one of the 43 unlit
recordings: 270 jumps in the FC2 flies and 160 in the EPG flies, none in the stimulation set (S6).
Read in D-266 and D-267: the EPG phase moves on 91% of readable jumps, "the compass following 62°
of a 90° jump on the Fourier phase", 0.69 (S1, S6), and the FC2 phase on 75%, a median 11° per fly
in the jump's direction, a gain of 0.12 (0.03 to 0.14) entered as a measured row under D-275 (S6,
S16). Sham onset rates 54% and 56% (S6).

### Removals and replacements held

| intervention | detail | moves or removes | repair | status | source |
|---|---|---|---|---|---|
| light on FC2, the goal cells | about 50 mW (paper), 30 s at site A or B, 10 lights a recording alternating, 60 s between, the light covering 4 to 7 columns, 300 lights in 16 CsChrimson flies and 170 in 10 control flies. Power not in the files | moves the goal: the landing a share 0.69 of the way to the site against 0.03 the other way in controls | after the light the phase returns to the pre-light goal on 94% of classed lights. The scout gives two readings, "a wall at the old goal" or "a reset by the ongoing heading, the fly still steering on its old goal and the heading channel writing that heading back into the goal", and says neural positions alone cannot tell them apart (S6, verdict). So repair from the compass store is possible and unresolved | read, D-266, D-267, D-275, D-276 | S6, S2, S16 |
| light on PFL3 or PFL1 | PFL3 LAL stimulation, Fig. 5e to h | unknown from the documents beyond the folder names | unknown | not extracted, never read | S6 |
| light on EPG | none in the deposit | none | none | none | S6 |
| the imaging laser | the paper suspects it drives CsChrimson at low intensity, falling on every inter-trial window of the stimulated flies | a trap | a trap | a trap | S2, S6 |

Behavioural readout under the goal replacement: the heading channel at 50 Hz, the paper's 166°
difference between the two sites, `Fig_2g` per fly in `source_data.xlsx` (held, not opened) and
`ED_Fig_4h` one row per light with its mean phase and heading (S6). The scout read no position
against behaviour by rule (S10), and the stimulation set's behaviour was used for bouts only.

### Animals, sessions, trials

FC2 unlit 15 flies in 27 recordings, EPG 9 flies in 16, FC2 CsChrimson 16 flies in 30, control 10
flies in 17: 50 flies, 90 recordings (S6, S11). Bouts 54, 115, 72 and 15 (S6).

### Read status

Read in full before L-06, no half left for a lock (D-275), outside the split (S1, S11, S12).
Further reads on the same data: fly v1.1's goal change scan (D-282, D-283) and B1's goal dwell,
median 10.9 s per fly (D-286, D-287) (S16). The PFL3 and wind folders were never held locally
beyond the zip's central directory and `summary.csv`, and the zip was deleted on 26 November 2026
(S6).

### Can the two numbers be computed on Mussells Pires

Hold share for the FC2 goal: yes on read data, the follow share 0.12 with the 90° jump as the
denominator and the hold share about 0.88 (S6, S16), derived. Caveat for threat 2 in S17: the goal
is the fly's own, no input of matched strength writes it, so the strict denominator "the change the
original input of the same strength caused in that state" is not defined by the task and the
jump's size stands in for it.

Hold share for the EPG compass: yes on read data, follow 0.69, hold about 0.31 (S1, S6), derived,
in different flies from FC2.

Drive share for the FC2 goal: yes in the replacement form, the share of heading that follows the
new site rescaled so chance is 0, from the heading channel and the light labels, on read flies. Two
caveats: the compass is intact and may rebuild the goal from the heading after the light (S6), so
rule 4 of S17 is not met and the number is a lower bound, and the fly walks through the light, the
"wait" being closed loop walking.

Drive share for the EPG compass: no, the deposit has no light on EPG (S6).

PFL3 states: not held, nothing computable, their contents unknown from the documents beyond folder
names and counts.

## 4. Dan, Hulse, Kappagantula, Jayaraman and Hermundstad 2024 (Janelia figshare 25655817)

Licence CC BY-NC 4.0. Nothing downloaded, the scout stopped by her ruling (D-272) after the
record's descriptors showed the premise failure (S7, S16). Only the record JSON is held (S31, S32).

### Recorded states, from the record only

| state | what the record says | source |
|---|---|---|
| compass bump, 60D05 flies | `bgsubF` "background-subtracted fluorescence (only for 60D05 flies)", and jump files with "fluorescence for 32 wedges in the ellipsoid body", the PVA with and without offset correction and its strength. Indicator: unknown from the documents | S31 |
| behaviour | x (scene position 0 to 95), wba (left less right wing beat amplitude), wbf, time, laser and puff binaries, trialType "'naive', 'train', or 'probe'", and segmented saccades, fixations, drift, PI, residency and setpoint. Tethered flight | S31 |
| silenced lines | SS00090 and SS00096 "KirSilenced" with parental controls, under Laser, behaviour only. Which cells these lines label: unknown from the documents | S31, S7 |

### The task and its goal

A learned goal heading. The held sentences: the record's Punishment field, Laser or NoLaser,
"indicates whether or not flies underwent laser training", "setpoint: preferred arena heading,
defined from 0 to 95 pixels" and "PI: performance score for trial" (S31), with the title "A neural
circuit architecture for rapid learning in goal-directed navigation" (S31). The scout's own
sentence: "Tethered flying flies learn a goal heading under laser punishment in a visual arena"
(S7). The paper's text is not
held.

### Conflicting inputs and removals

The jump files track "jumps in the compass heading over time" and "bumpjumps: structure
containing properties of offset between the compass bump and the visual scene" (S31). Whether the
scene was jumped, with what size, timing or trial count: unknown from the documents. The removal is
chronic Kir silencing in two lines under laser training, behaviour only, not during any wait (S31,
S7). The imaged flies are all NoLaser, never trained, so no goal exists in the imaged flies and no
imaging exists in the trained flies (S7).

### Animals and computability

Animals per file: unknown from the documents, the record giving sizes only (S7, S31). Hold share:
no, the compass is imaged only in untrained flies and nothing is held. Drive share: no, the only
removal is chronic, behaviour only, and nothing is held.

## 5. Other fly deposits named in the notes, none held

Westeinde et al. 2024 (PFL3 and PFL2 imaging and patch clamp, cue jumps "every 60 s by ±90° or
180°", PFL2 activated by ATP on P2X2) has no public deposit (S2). Noorman et al. 2024 (E-PG in
darkness, no push), DANDI 000289 Basnak et al. 2025 (E-PG with cues of varying reliability, no
optogenetic push) and Turner-Evans et al. 2020 (chronic Kir and shibire) are set aside and not in
the data root (S2, S32). None appears in the registry (S15).

## 6. The one table

Read status terms follow S13 and S1: read names the D-row, unread names the lock or set, reserve
means the 11 flies closed under D-371 and D-375.

| dataset | state | hold share computable, with reason | drive share computable, with reason | read status | number of animals |
|---|---|---|---|---|---|
| Kim 2017 | compass bump (ss96 line, E-PG by the record's tags, cell type not stated in the deposit) | no on the read subsets, since the bar goes off 0.13 s after light onset and the power lights are sequential, no input conflicts with another during the wait. Yes in form on two unopened subsets: visual shifting (bar jumps 60° to 150° in closed loop, 10 s dark periods, M1's subset) and two sites lit at once (18.4 mW fixed against 0 to 83 mW stepped, concurrent, reserve) | no as defined, the task sets no goal and no goal matching action. A stand in replacement form exists on the behaviour subset only (light moves the compass, turning read, pre-light heading as the K protocol's goal), under the K lock, and the bar in closed loop could repair the compass, so a lower bound at best | bump shifting, control, two and three site power, visual environments read (D-273, D-358, D-365). Visual shifting unread under M1 (outside the split). Behaviour unread under the K lock (D-279). Dose-response and two sites lit at once are the 11 fly reserve, closed (D-371, D-375) | 85 flies inferred, 93 sessions: 54 flies read, 10 under M1, 10 under K, 11 in the reserve |
| Kim 2019 | compass bump (ss96 lines, E-PG by the record's tags) | no for a scene jump, none is recorded. The training light against the standing scene was read (D-274) but the light's strength is not in the deposit, so no like for like denominator, and the read is under light evoked fluorescence. Inverse mapping (scene rotating against self motion) could give a follow share of scene against self motion, unread | no, no goal defined and no behavioural goal readout | 104 flies read (D-274, 49 reread as D-372's negative control). OFFSET10's two groups unread under M3 (outside the split). Four objects elevation over time and OFFSET08v3 unread in the measure set | 142 flies, one session each: 104 read, 20 under M3, 18 in the measure set |
| Mussells Pires 2024 | FC2 goal bump (sytGCaMP7f or GCaMP7f, with CsChrimson in the stimulation set) | yes on read data: bar jumps of 90°, follow 0.12 of the jump (gain 0.12, D-275), hold about 0.88 (derived), with the caveat that the goal is the fly's own and no matched strength input writes it, so the jump's size stands in for the denominator | yes in the replacement form on read data: light on FC2 moves the goal and the heading follows (166° between sites), from the 50 Hz heading channel and the light labels. A lower bound, since the compass is intact and the return after the light may be the heading rewriting the goal (repair not excluded) | read in full, D-266, D-267, D-275 (no lock), D-282, D-283, D-286, D-287. Outside the split | 15 unlit flies (27 recordings), 16 CsChrimson flies (30), 10 control flies (17) |
| Mussells Pires 2024 | EPG compass bump (60D05) | yes on read data: bar jumps of 90°, follow 0.69 (62° of 90°, D-267), hold about 0.31 (derived), in different flies from FC2 | no, the deposit has no light on EPG and the fly has no task goal | read in full, D-266, D-267 | 9 flies, 16 recordings |
| Mussells Pires 2024 | PFL3 and PEG (electrophysiology, LAL imaging, LAL stimulation) | unknown from the documents, the folders were never extracted and the zip is deleted | unknown from the documents, PFL3 and PFL1 lights exist by folder name only | not held locally, never read | 31 cells, 10 flies, and 10 plus 7 plus 7 flies, by the zip's summary files as the scout recorded them |
| Dan 2024 | compass bump (60D05, NoLaser flies only) | no, the imaged flies were never trained and nothing is held, and whether the scene was jumped is unknown from the documents | no, the only removal is chronic Kir silencing in behaviour only flies, not during a wait, and nothing is held | not held, stopped at D-272 with nothing downloaded | unknown from the documents |
