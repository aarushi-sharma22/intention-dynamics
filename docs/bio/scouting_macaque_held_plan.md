# Scouting note: macaque datasets for a held plan

Written on 2026-10-31 on the pattern of the Finkelstein and Guo notes, for the monkey slot, after
the fly note. No public macaque deposit was found that joins a held plan, a graded perturbation
with a recovery window and population recordings. The closest design, the optogenetic and
microstimulation work of O'Shea, Duncker et al. in premotor and motor cortex, is a preprint with
no deposit found, and it is scouted from its text in part C. Two public deposits are scouted in
full for what they do give: DANDI 000121, a held reach plan recorded on Utah arrays with no
perturbation, and CRCNS pfc-3, prefrontal neurons in the same monkeys before and after training,
recorded one electrode at a time. Metadata were read through the DANDI, Figshare, bioRxiv and
NCBI E-utilities APIs and the CRCNS pages. One NWB file was read in part by range requests and not
downloaded. Nothing was registered and nothing was fitted. Each item says which source states it,
or that it is not stated.

Sources read:

- S1. DANDI 000121, "Structure and variability of delay activity in premotor cortex", read
  through DANDI's API: the published version 0.220124.2156 and its asset listing of 12 files with
  sizes, digests and per-file metadata, and the draft's summary.
- S2. One file of S1, `sub-JenkinsC/sub-JenkinsC_ses-20151015T151424_behavior+ecephys.nwb`,
  2,297,971,237 B, the smallest of the 12, read with h5py through 60 HTTP range requests over two
  passes, 14,713,930 B in all, and not downloaded. Its units, electrodes and trials tables were
  read. No other file was opened.
- S3. Even-Chen, Sheffer, Vyas, Ryu and Shenoy, PLoS Computational Biology (2019),
  10.1371/journal.pcbi.1006808, full text as PMC6402694 through E-utilities.
- S4. CRCNS pfc-3: the dataset page, its "About pfc-3" page, and the public data description PDF
  `crcns_pfc-3_data_description.pdf`, 54,013 B, version 0.8 of May 9, 2016, read without an
  account. The data themselves need a CRCNS account, which was not created, so no data file was
  read.
- S5. The PubMed abstracts of Meyer, Qi, Stanford and Constantinidis, J Neurosci 31, 6266 (2011),
  and Qi, Meyer, Stanford and Constantinidis, Cereb Cortex 21, 2722 (2011), the two papers behind
  S4. Their full texts were not served: E-utilities returned the front matter only and Europe
  PMC's full-text service returned HTTP 500 for both.
- S6. O'Shea, Duncker, Goo, Sun, Vyas, Trautmann, Diester, Ramakrishnan, Deisseroth, Sahani and
  Shenoy, bioRxiv 10.1101/2022.12.16.520768 version 1 (2022). Its record and abstract through
  bioRxiv's API, and its PDF, 17,305,551 B, fetched once from biorxiv.org with no account and read
  by decoding its text in Python from the PDF's own character maps, nothing in it being run. A
  later request for the preprint's HTML page was refused with HTTP 429 and the body "error code:
  1015", and was not repeated. Europe PMC's full text of the preprint returned HTTP 500.
- S7. The PubMed abstract of Peixoto, Verhein, Kiani et al., Nature 591, 604 (2021). The
  publisher's page redirected to its login service at idp.nature.com, which was not followed, so
  its data statement was not read.
- S8. The data statement of Panichello and Buschman, Nature (2021), PMC8223505.
- S9. DANDI searches for macaque, monkey, rhesus, microstimulation, optogenetic, muscimol,
  inactivation, cooling, delayed reach, memory-guided saccade, working memory, premotor,
  prefrontal, frontal eye field, distractor, Utah array, perturbation and the names of several
  labs and authors, and the metadata of 000620, 000128, 000070, 000127, 000959, 001838 and 001756.
- S10. CRCNS's listings for prefrontal, frontal, parietal and motor cortex, and Figshare dataset
  searches for macaque working memory, delayed saccades and optogenetics, which returned nothing
  relevant.

## A. DANDI 000121, Even-Chen et al. 2019

### 1. Availability

| Item | What the sources say | Status |
|---|---|---|
| Deposit | DANDI 000121, related to the paper as "dcite:IsDescribedBy" (S1). The paper's Data Availability statement points to a web address that the PMC text cuts off after "http://www." (S3). | Stated by S1 |
| Licence | "spdx:CC-BY-4.0" on the published version, which has the DOI 10.48324/dandi.000121/0.220124.2156 (S1). DANDI marks the draft "Invalid". | Stated by S1. No blocker for the published version |
| Size and access | Published version: 12 files, 39,481,256,665 B, from 2,297,971,237 to 5,285,815,979 B a file, median 3,093,619,802 B, open with no account (S1). The draft lists 15 files and 187,534,957,634 B (S1). Every file is over the 200 MB download limit, so files are read by range requests, as in S2. | Stated by S1 |
| Format | NWB, one file per session, `_behavior+ecephys.nwb`, 5 sessions of subject JenkinsC and 7 of Reggie (S1). The description: "The data contains hand, eye and cursor position data, LFP, sorted spikes and other task related trialized data" (S1). | Stated by S1, read in S2 |

### 2. What the task gives us

| Item | What the sources say | Status |
|---|---|---|
| Task | "we used multielectrode array recordings from monkeys during an instructed-delay reaching task with a dense target configuration" (S3). Four target layouts: a dense ring, "24 targets for J" and "36 for R", a horizontal line, a vertical line and "3-rings" (S3). | Stated by S3 |
| Delay in S2 | Target shown to go cue: 0 to 0.70 s over 2,642 trials with both times, median 0, 75th percentile 0.44 s, 95th 0.653 s. More than half the trials in this file have no delay (S2). | Read in S2 |
| Analysis window | Activity "binned during the 200 ms prior to the go cue" (S3). | Stated by S3 |
| Perturbation | None. The paper names it as future work: "future studies could perturb delay activity along specific dimensions in the neural state (Fig 2a) and observe whether the following reach is similarly perturbed" (S3). | Stated by S3. Not present |
| Per-trial labels | `start_time`, `stop_time`, `target_shown_time`, `go_cue_time`, `reach_time`, `target_acquire_time`, `target_held_time`, `target_pos`, `target_size`, `barrier_points`, `is_successful`, `fail_time` and `task_id` (S2). In S2 every trial has `task_id` 2. | Read in S2 |
| Behaviour | Hand, eye and cursor position (S1). In S2, 2,639 of 2,654 trials are successful (S2). | Read in S2 |

### 3. What the recordings give us

| Item | What the sources say | Status |
|---|---|---|
| Arrays | "Monkeys J and R were each implanted with two 96-electrodes Utah arrays", "in the dorsal premotor cortex (PMd) and primary motor cortex (M1)", left hemisphere (S3). "At the time of the study, monkey R’s M1 array was too poor to use" (S3). | Stated by S3 |
| Units in S2 | 192 units, each on its own electrode, 96 on electrodes located "Pre-Motor Cortex, dorsal" and 96 on "M1 Motor Cortex", with recording spans stored as `obs_intervals` (S2). One unit to an electrode fits the paper's "Threshold crossings recorded on the array’s 96 electrodes" (S3), while S1 describes the files as holding "sorted spikes". Which they are is not labelled in the file. | Read in S2 |
| Simultaneity | All units of a session are recorded together on the arrays (S2, S3), so a plane can be built per trial from 96 PMd channels. | Read in S2 |

### 4. Trial counts

| Item | What the sources say | Status |
|---|---|---|
| In the paper | Monkey J: 6,161 trials in 4 sessions of the dense layout, 5,017 horizontal, 6,110 vertical and 7,722 in 3-rings. Monkey R: 3,577, 3,699, 4,040 and 912 (S3). That is 16 sessions for J and 7 for R. | Stated by S3 |
| In the deposit | 12 files, 5 for J and 7 for R (S1). R's 7 dates match the paper's 7. J's 5 dates are 5 of the paper's 16. S2 holds 2,654 trials (S2). | Read in S1, S2 |
| Two-choice trials | The horizontal layout puts targets on a line, the nearest to a two-choice task. The paper gives 5,017 such trials for J and 3,699 for R (S3). By date, R's two horizontal sessions, 2017-01-17 and 2017-01-18, are deposited, and none of J's four, the J files carrying the dates of vertical, dense and 3-ring sessions (S1, S3). | Read in S1 against S3 |

### 5. What the test would be

A proposal, and only part of one. A choice mode comes from two opposite targets, the mean rate on
one less the other over the last 200 ms before the go cue, and the activity level from the mean
z-scored rate over the 96 PMd channels, so the plane can be built per trial. What it can then read
is the undisturbed spread of delay states for each target and how far a state sits from its
target's mean, which the paper measures as on-axis and off-axis deviations (S3). With no
perturbation, no recovery window and delays of at most 0.70 s in the file read, it cannot test a
push, a margin or a lifetime.

### 6. Traps

- More than half the trials in S2 have no delay (S2), so delay trials must be selected by the go
  cue and target times.
- The deposit holds 12 of the paper's 23 sessions, and none of J's horizontal sessions by date (S1,
  S3). The draft lists 15 files (S1).
- S1 says "sorted spikes" and the paper analyses threshold crossings, with one unit an electrode in
  S2.
- Monkey R's M1 array was unusable (S3).
- The paper's data statement is cut off in the PMC text (S3).
- The draft is marked invalid by DANDI, the published version is not (S1).

## B. CRCNS pfc-3, Constantinidis lab

### 1. Availability

| Item | What the sources say | Status |
|---|---|---|
| Deposit | CRCNS pfc-3, "Single-neuron spike train recordings from macaque prefrontal cortex during a visual working memory task before and after training", DOI 10.6080/K0ZW1HVD (S4). | Stated by S4 |
| Access | "The data must be downloaded from: https://download.crcns.org/pfc-3 A CRCNS.org account is required" (S4). No account was created, so no data file was read. | Stated by S4. Behind an account |
| Licence | Not stated on the pages read. The citation terms: "Publications created through usage of the data should cite the papers referenced above (Meyer et al. 2011, Qi et al. 2011) and also cite the data set" (S4). | Licence not stated |
| Size and format | "The data folder contains 8041 .mat files, each corresponding to one neuron. Two additional files are SummaryDatabase.xlsx and FeatureSpatialClass.xlsx" (S4). Bytes not stated. | Stated by S4, size not stated |

### 2. What the task gives us

| Item | What the sources say | Status |
|---|---|---|
| Tasks | "It encompasses two tasks (spatial task and feature task) and both pre-training and post-training recordings" (S4). A cue, a delay and a second stimulus that matches or not, with fields "'Cue_onT', 'Sample_onT', 'Reward_onT', 'Target_onT'", and "The latter parameter (Target_onT) is not present in the passive tasks" (S4). | Stated by S4 |
| Stimuli | Nine spatial locations and eight shapes as cues (S4). "When the first target was not in the centre, it was always followed by a diametric one" (S4). | Stated by S4 |
| Delays | Not stated in what was read. | Not stated |
| Perturbation | None in what was read. The second stimulus is the test of the memory, not a distractor. | Not present |
| Training | "we recorded from neurons in the two regions, before and at multiple stages of training monkeys on visual working memory tasks" (S5, Meyer). "we recorded neuronal activity in monkeys before and after training on a task that required visual working memory" (S5, Qi). | Stated by S5 |

### 3. What the recordings give us

| Item | What the sources say | Status |
|---|---|---|
| Monkeys | "four monkeys, ADR, BEN, ELV, and SCR" (S4). | Stated by S4 |
| Areas | Dorsal and ventral lateral prefrontal cortex (S5, Meyer). | Stated by S5 |
| Simultaneity | Files are named so that "The set of first 8 characters represents a single electrode recording session", and the last four digits name the neurons sorted from it (S4). So each session is one electrode and holds only the few neurons sorted from it. How many is not stated. | Stated by S4, count not stated |
| Spikes | "The TS field contains the spike time series in a single trial, for times around the task events" (S4). | Stated by S4 |

### 4. Trial counts

| Item | What the sources say | Status |
|---|---|---|
| Per neuron | "Within a file you find 8 or 9 blocks of 12 trials. Trials are organized in “classes”, organized based on the identity of the cue (first stimulus)" (S4). | Stated by S4 |
| Neurons | 8,041 files, one a neuron (S4), split by monkey, task and stage in `SummaryDatabase.xlsx`, which was not read. | Stated by S4, split not read |

### 5. What the test would be

A proposal for question three only. With the same four monkeys recorded before and after training,
a pseudo-population per stage, neurons pooled across sessions, gives a choice-like mode from two
diametric cue locations and an activity level from the mean z-scored rate, and the delay's
separation and spread along that mode can be compared between stages. That reads how the valleys
change with training on averages, not on single trials, since no session records a population.
There is no push, so the depth can be read only from undisturbed spread.

### 6. Traps

- An account is required, and the licence is not stated on the pages read (S4).
- One electrode a session, so no single-trial plane (S4).
- File numbers "do not refer to the date of recording!" (S4), so the order through training must
  come from `SummaryDatabase.xlsx`.
- Passive and active stages have different events, the passive ones lacking `Target_onT` (S4).
- The training effect runs against expectation: "the selectivity of neurons for stimulus
  properties and the ability of neurons to discriminate between stimuli decreased" after training
  (S5, Qi).
- The papers' full texts were not read, so delays and recording details beyond S4 are not stated.

## C. O'Shea, Duncker et al. 2022, the closest design, no deposit found

| Item | What the sources say | Status |
|---|---|---|
| Status | A preprint, version 1 of 2022-12-16 on bioRxiv's record, licence "cc_by_nc_nd", with "published" given as "NA" (S6). | Stated by S6 |
| Deposit | No data or code availability statement was found in the decoded text, and DANDI searches by the first two authors returned nothing (S6, S9). | Not found |
| Task | "a center-out reaching task with an instructed delay period" (S6), with "delay periods of 0, 300, 400, 600, or 800 ms" on trials without light (S6). | Stated by S6 |
| Optogenetic push | "we delivered 200 ms continuous pulses of optogenetic stimulation on randomly interleaved trials at a discrete set of salient timepoints within the task" (S6), at 3 mW total power at the optrode in monkeys O and Q (S6). | Stated by S6 |
| Microstimulation | In monkeys P and V, "we delivered high-frequency ICMS through a stimulating electrode while recording nearby spiking activity with a Neuropixels probe" (S6), with the amplitude varied from 20 to 160 µA across sessions (S6). "A total of 11 Neuropixels penetration sites were recorded, with 21 experimental sessions demarcated by a constant stimulating electrode depth, ICMS amplitude, and ICMS duration" (S6). | Stated by S6. Graded across sessions |
| Recovery | The model was "predictive of the time-courses of recovery from both perturbation modalities" (S6), so activity after each pulse is recorded and analysed. | Stated by S6 |
| Behaviour | "We observed a modest slowing of reaction time when stimulation was delivered to PMd coincident with the visual go cue, indicating a disruption of motor preparation" (S6). | Stated by S6 |
| Recordings | "a Neuropixels phase 3a probe (IMEC) with 374 recording channels", of which typically 350 to 374 were usable, inserted "typically between" 2 and 6 mm from the stimulating electrode (S6). | Stated by S6 |
| For this project | Pushes at set times in the delay and graded ICMS amplitudes with the recovery recorded, the design the slot asks for, in premotor and motor cortex. It can be used only if the data are released. | Set aside until deposited |

## Set aside

- Peixoto et al. 2021, decision states decoded from monkey motor cortex in real time and probed
  "with weak stimulus pulses" (S7). No DANDI deposit under its first three authors or its last,
  and the data statement sits behind the publisher's login (S7, S9).
- Panichello and Buschman 2021, working memory and attention in macaque cortex: "Raw
  electrophysiological and behavioral data are available from the corresponding author upon
  reasonable request" (S8).
- DANDI 000620, multi-object working memory in frontal cortex, 5,490,107,572,879 B, 2 subjects,
  CC-BY-4.0, with no perturbation named in its metadata (S9).
- DANDI 000128 (MC_Maze, 694,004,935 B, 1 subject) and 000070 (53,340,156,657 B, 2 subjects),
  delayed reaching on Utah arrays in M1 and PMd, with no perturbation (S9).
- DANDI 000127, Area2_Bump: "the manipulandum applied a bump during the center hold prior to the
  reach", recorded in somatosensory area 2, so the push is on the arm and not on a held plan in
  premotor cortex (S9).
- DANDI 000959, orbitofrontal microstimulation during social gaze, gaze and pupil only, with no
  neural recordings (S9).
- DANDI 001838, a passive oddball task across areas (S9).
- DANDI 001756, "Experience reorganizes content-specific memory traces in macaques", a draft with
  no files (S9).
- CRCNS pfc-4 and pfc-7, prefrontal recordings in somatosensory working memory and in an
  information search task, with no perturbation in their listings (S10).

## The three questions

1. Graded perturbation with a recovery window: no public deposit found (S1 to S10). The design
   exists in O'Shea, Duncker et al. 2022, with optogenetic pulses at set times in the delay, ICMS
   graded from 20 to 160 µA across sessions and recovery time courses analysed, but no deposit
   was found (S6, S9). DANDI 000121 has no perturbation (S3), and CRCNS pfc-3 none in what was
   read (S4).
2. Choice axis and activity axis: yes in form for DANDI 000121, 96 PMd channels recorded together
   with M1's 96, many reach targets and per-trial target positions, though the delay runs at most
   0.70 s with its median at 0 in the file read (S2, S3). No for CRCNS pfc-3, one electrode a
   session, so only a pseudo-population (S4). O'Shea's Neuropixels sessions would allow it but are
   not deposited (S6).
3. The same animals through learning: yes for CRCNS pfc-3, four monkeys recorded "before and at
   multiple stages of training" (S4, S5), but one electrode at a time, behind an account and with
   no perturbation. No for DANDI 000121 (S1, S3). Not stated for O'Shea (S6).

## Addendum, 2 November: the pfc-3 listing through the project's account

On Aarushi's word, the project's CRCNS account was used for the pfc-3 listing only. The client
logged in (`intention.bio.data.crcns`) and fetched the dataset's listing file, `filelist.txt`,
and nothing else. No data file was downloaded, and the credentials were not printed.

| file | bytes |
|---|---|
| `data.tar.gz` | 223,928,197 (213.5 MB) |
| `SummaryDatabase.xlsx` | 142,098 |
| `FeatureSpatialClass.xlsx` | 7,538 |
| `docs/crcns_pfc-3_data_description.doc` | 37,376 |
| `docs/crcns_pfc-3_data_description.pdf` | 54,013 |
| `checksums.md5` | 351 |

Six files, 224,169,573 B in all. The 8,041 files of one neuron each that the description names
(S4) sit inside `data.tar.gz`, so their names, and with them the monkeys, tasks and stages of
training, cannot be listed without downloading the archive. The split by monkey, task and stage is
in `SummaryDatabase.xlsx` by the description (S4), 142,098 B.

Against the three questions, with the listing beside S4 and S5:

1. Graded perturbation with a recovery window: no. The listing holds no file of a perturbation,
   and the description names none (S4).
2. Choice axis and activity axis: not from units recorded together. The archive holds one file a
   neuron from sessions of one electrode each (S4), so a plane can be built only on a
   pseudo-population pooled across sessions.
3. The same animals through learning: yes by the description, four monkeys recorded before and at
   several stages of training (S4, S5). The listing confirms the data are one archive of 213.5 MB,
   and the stage of each neuron would be read from `SummaryDatabase.xlsx`, 142,098 B, if a download
   of it is approved.

## Addendum, 2 November: pfc-3's summary spreadsheet

On Aarushi's word, `SummaryDatabase.xlsx` alone was downloaded through the project's CRCNS account,
142,098 B as the listing gives, SHA-256
f3a8dc9b5d3389d76683681818a12597163d5dc75951baec59fc6d42a21a4da5, into its own new directory,
`data/raw/crcns_pfc3_scout/`, outside git. CRCNS's checksum file was not fetched, so the file is
checked by its size alone. It was read read-only under `python -I` with the standard library's
zip and XML readers. Nothing else of pfc-3 was downloaded.

It holds seven sheets. Five list neurons, one a row, with the electrode session's file name, the
neuron's number, the task, the stage of training and the area. One lists cue and delay entries,
and one holds notes dated, as spreadsheet serials, 31 March to 30 April 2011, among them "Pre
Training ELV ADR BEN SCR", "Post Training (after CONJ training) ELV ADR", "Duplicates Removed" and
"Added ADR sets from SPATIAL training".

| sheet | monkey | stage | neurons, dorsal and ventral | electrode sessions, dorsal and ventral |
|---|---|---|---|---|
| Pre_SpatialSet | ADR | before | 65 and 48 | 9 and 7 |
| Pre_SpatialSet | BEN | before | 209 and 210 | 25 and 17 |
| Pre_SpatialSet | ELV | before | 385 and 222 | 42 and 22 |
| Pre_SpatialSet | SCR | before | 37 and none | 16 and none |
| Post_SpatialSet | ADR | after | 137 and 77 | 18 and 12 |
| Post_SpatialSet | ELV | after | 298 and 294 | 56 and 50 |
| Post_SpatialSet | Elv | after | 187 and 35 | 20 and 7 |
| SPtrain_SpatialSet | ADR | during spatial training | 48 and 25 | 5 and 6 |

The feature task's sheets hold the same monkeys at the same stages, 1,291 neurons before and 1,020
after. "ELV" and "Elv" are written apart in the file, and whether they are one monkey is not
stated.

So the third question sharpens. Two monkeys, ELV and ADR, are recorded before training and after it,
and ADR also during spatial training, in the same prefrontal areas, 1,821 spatial-task neurons
across their stages counting Elv with ELV, each from sessions of one electrode. The stage of every
neuron is labelled, so a pseudo-population per monkey and stage can be built from the archive, at
the price of downloading it, 213.5 MB, which waits for Aarushi.
